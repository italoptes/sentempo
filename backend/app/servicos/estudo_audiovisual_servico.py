"""Sessões e resultados da parte 3, independentes da pesquisa simples."""

import uuid
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from itertools import permutations

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert as inserir_postgres
from sqlalchemy.dialects.sqlite import insert as inserir_sqlite
from sqlalchemy.orm import Session, selectinload

from app.entidades.estudo import DistribuicaoProtocolo
from app.entidades.estudo_audiovisual import RespostaBlocoAudiovisual, SessaoAudiovisual, TentativaAudiovisual
from app.entidades.participante import Participante
from app.esquemas.estudo import BlocoResposta, RespostaQuestionario, ResultadoEstudo, SessaoCriacao
from app.esquemas.estudo_audiovisual import PosicaoAudiovisualResposta, SessaoAudiovisualResposta
from app.servicos.estudo_servico import ErroEstudo
from app.servicos.plano_estudo_visual import CONDICOES_SONORAS, gerar_plano_visual, tamanho_bloco, VERSAO_ATUAL

VERSAO = VERSAO_ATUAL
SEQUENCIAS = tuple(permutations(CONDICOES_SONORAS))
CAMPOS_METRICAS = (
    "resultado_ms", "erro_ms", "erro_absoluto_ms", "erro_relativo_percentual",
    "erro_absoluto_relativo_percentual",
)


class EstudoAudiovisualServico:
    def __init__(self, banco: Session):
        self.banco = banco

    def obter(self, participante_id: uuid.UUID, bloquear: bool = False) -> SessaoAudiovisual | None:
        consulta = select(SessaoAudiovisual).where(
            SessaoAudiovisual.participante_id == participante_id,
            SessaoAudiovisual.versao_protocolo == VERSAO,
        ).options(
            selectinload(SessaoAudiovisual.tentativas),
            selectinload(SessaoAudiovisual.respostas_blocos),
        ).execution_options(populate_existing=True)
        if bloquear:
            consulta = consulta.with_for_update()
        return self.banco.scalar(consulta)

    def criar(self, participante_id: uuid.UUID, dados: SessaoCriacao) -> SessaoAudiovisual:
        participante = self.banco.scalar(
            select(Participante).where(Participante.id == participante_id).with_for_update())
        if participante is None:
            raise ErroEstudo(404, "Participante não encontrado")
        existente = self.obter(participante_id)
        if existente:
            return existente

        inserir = inserir_postgres if self.banco.bind.dialect.name == "postgresql" else inserir_sqlite
        self.banco.execute(inserir(DistribuicaoProtocolo).values(
            versao=VERSAO, proxima=0).on_conflict_do_nothing())
        # Contador por versão, incrementado na mesma transação das nove posições.
        indice = self.banco.scalar(update(DistribuicaoProtocolo).where(
            DistribuicaoProtocolo.versao == VERSAO,
        ).values(proxima=DistribuicaoProtocolo.proxima + 1).returning(DistribuicaoProtocolo.proxima)) - 1

        # O lock do contador também serializa criação concorrente no SQLite.
        existente = self.obter(participante_id)
        if existente:
            self.banco.rollback()
            return self.obter(participante_id)
        sessao = SessaoAudiovisual(
            participante_id=participante_id, versao_protocolo=VERSAO,
            sequencia=indice % 6, rotacao_imagens=(indice // 6) % 3,
            bloco_liberado=1, dispositivo=dados.dispositivo,
            usa_fones=dados.usa_fones, volume=dados.volume,
        )
        plano = gerar_plano_visual(
            ordem_sonora=SEQUENCIAS[sessao.sequencia], rotacao_imagens=sessao.rotacao_imagens)
        for posicao in plano:
            sessao.tentativas.append(TentativaAudiovisual(
                ordem=posicao.ordem, bloco=posicao.bloco, versao_protocolo=VERSAO,
                condicao_sonora=posicao.condicao_sonora, condicao_visual=posicao.condicao_visual,
                tempo_alvo_ms=posicao.tempo_alvo_ms, imagem_id=posicao.imagem_id,
            ))
        self.banco.add(sessao)
        self.banco.commit()
        return self.obter(participante_id)

    def exigir(self, participante_id: uuid.UUID) -> SessaoAudiovisual:
        sessao = self.obter(participante_id, bloquear=True)
        if sessao is None:
            raise ErroEstudo(404, "Sessão audiovisual não encontrada")
        return sessao

    def salvar(self, participante_id: uuid.UUID, tentativa_id: uuid.UUID, dados: ResultadoEstudo) -> SessaoAudiovisual:
        sessao = self.exigir(participante_id)
        if self.pendente(sessao):
            raise ErroEstudo(409, "Responda ou pule o questionário pendente antes da próxima tentativa")
        proxima = next((t for t in sessao.tentativas if t.resultado_ms is None), None)
        if proxima is None or proxima.id != tentativa_id:
            raise ErroEstudo(409, "Tentativa já confirmada ou fora da sequência. Consulte a sessão.")
        if proxima.bloco > sessao.bloco_liberado:
            raise ErroEstudo(409, "Continue após o intervalo antes de iniciar o próximo bloco")
        resultado = dados.resultado_ms.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
        if resultado <= 0 or resultado >= Decimal("1000000000000000"):
            raise ErroEstudo(422, "Duração fora da precisão de armazenamento")
        erro = resultado - Decimal(proxima.tempo_alvo_ms)
        relativo = (100 * erro / proxima.tempo_alvo_ms).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)
        alteradas = self.banco.execute(update(TentativaAudiovisual).where(
            TentativaAudiovisual.id == tentativa_id,
            TentativaAudiovisual.sessao_id == sessao.id,
            TentativaAudiovisual.resultado_ms.is_(None),
        ).values(
            resultado_ms=resultado, erro_ms=erro, erro_absoluto_ms=abs(erro),
            erro_relativo_percentual=relativo, erro_absoluto_relativo_percentual=abs(relativo),
            concluida_em=datetime.now(timezone.utc),
        ).execution_options(synchronize_session=False)).rowcount
        if alteradas != 1:
            self.banco.rollback()
            raise ErroEstudo(409, "Tentativa já confirmada. Consulte a sessão.")
        self.banco.commit()
        return self.obter(participante_id)

    @staticmethod
    def pendente(sessao: SessaoAudiovisual) -> dict | None:
        blocos_respondidos = {r.bloco for r in sessao.respostas_blocos}
        for tentativa in sorted(sessao.tentativas, key=lambda t: t.ordem):
            if tentativa.resultado_ms is None:
                return None
            if tentativa.respondida_em is None:
                return {"tipo": "TENTATIVA", "tentativa_id": str(tentativa.id), "ordem": tentativa.ordem}
            if tentativa.ordem % tamanho_bloco(sessao.versao_protocolo) == 0 and tentativa.bloco not in blocos_respondidos:
                return {"tipo": "BLOCO", "bloco": tentativa.bloco}
        if sessao.concluida_em is None:
            return {"tipo": "FINAL"}
        return None

    def responder(self, participante_id: uuid.UUID, dados: RespostaQuestionario) -> SessaoAudiovisual:
        sessao = self.exigir(participante_id)
        pendente = self.pendente(sessao)
        if not pendente or pendente["tipo"] != dados.tipo:
            raise ErroEstudo(409, "Questionário já confirmado ou fora da sequência. Consulte a sessão.")
        agora = datetime.now(timezone.utc)
        if dados.tipo == "TENTATIVA":
            if str(dados.tentativa_id) != pendente["tentativa_id"]:
                raise ErroEstudo(409, "Esta pergunta pertence a outra tentativa")
            tentativa = next(t for t in sessao.tentativas if t.id == dados.tentativa_id)
            tentativa.confianca = dados.confianca
            tentativa.respondida_em = agora
        elif dados.tipo == "BLOCO":
            if dados.bloco != pendente["bloco"]:
                raise ErroEstudo(409, "Esta pergunta pertence a outro bloco")
            sessao.respostas_blocos.append(RespostaBlocoAudiovisual(
                bloco=dados.bloco, agradabilidade=dados.agradabilidade,
                ansiedade=dados.ansiedade, respondida_em=agora,
            ))
        else:
            sessao.estrategia = dados.estrategia
            sessao.comentario = dados.comentario.strip() if dados.comentario else None
            sessao.concluida_em = agora
        self.banco.commit()
        return self.obter(participante_id)

    def continuar(self, participante_id: uuid.UUID) -> SessaoAudiovisual:
        sessao = self.exigir(participante_id)
        if self.pendente(sessao):
            raise ErroEstudo(409, "Há um questionário pendente")
        proxima = next((t for t in sessao.tentativas if t.resultado_ms is None), None)
        if proxima is None or proxima.bloco != sessao.bloco_liberado + 1:
            raise ErroEstudo(409, "Não há próximo bloco aguardando continuação")
        sessao.bloco_liberado = proxima.bloco
        self.banco.commit()
        return self.obter(participante_id)

    @staticmethod
    def resposta(sessao: SessaoAudiovisual, administrativo: bool = False) -> SessaoAudiovisualResposta:
        revelar = administrativo or sessao.concluida_em is not None
        pendente = EstudoAudiovisualServico.pendente(sessao)
        posicoes = [PosicaoAudiovisualResposta(
            id=t.id, ordem=t.ordem, bloco=t.bloco,
            condicao_sonora=t.condicao_sonora, condicao_visual=t.condicao_visual,
            tempo_alvo_ms=t.tempo_alvo_ms, imagem_id=t.imagem_id,
            concluida=t.resultado_ms is not None, confianca=t.confianca,
            questionario_respondido=t.respondida_em is not None,
            **({campo: getattr(t, campo) for campo in CAMPOS_METRICAS} if revelar else {}),
        ) for t in sorted(sessao.tentativas, key=lambda t: t.ordem)]
        proxima = next((t for t in posicoes if not t.concluida), None)
        situacao = (
            "QUESTIONARIO_" + pendente["tipo"] if pendente else
            "CONCLUIDA" if proxima is None else
            "INTERVALO" if proxima.bloco > sessao.bloco_liberado else "EM_ANDAMENTO"
        )
        return SessaoAudiovisualResposta(
            id=sessao.id, versao_protocolo=sessao.versao_protocolo,
            arquivada=sessao.versao_protocolo != VERSAO,
            sequencia=sessao.sequencia, rotacao_imagens=sessao.rotacao_imagens,
            ordem_condicoes=list(SEQUENCIAS[sessao.sequencia]),
            dispositivo=sessao.dispositivo, usa_fones=sessao.usa_fones, volume=sessao.volume,
            consentido_em=sessao.consentido_em, concluida_em=sessao.concluida_em,
            bloco_liberado=sessao.bloco_liberado, concluidas=sum(t.concluida for t in posicoes),
            total=len(posicoes), situacao=situacao, proxima=proxima, tentativas=posicoes,
            blocos=[BlocoResposta(
                posicao=i, condicao=condicao, total=sum(t.bloco == i for t in posicoes),
                concluidas=sum(t.concluida and t.bloco == i for t in posicoes),
            ) for i, condicao in enumerate(SEQUENCIAS[sessao.sequencia], 1)],
            questionario_pendente=pendente,
            respostas_blocos=[{
                "bloco": r.bloco, "agradabilidade": r.agradabilidade, "ansiedade": r.ansiedade,
            } for r in sessao.respostas_blocos],
            estrategia=sessao.estrategia, comentario=sessao.comentario,
        )
