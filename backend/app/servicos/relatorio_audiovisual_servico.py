"""Consultas e exportação exclusivas do audiovisual, sem alterar relatórios antigos."""

import csv
import io
from itertools import product

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.entidades.estudo_audiovisual import SessaoAudiovisual, TentativaAudiovisual
from app.entidades.participante import Participante
from app.entidades.estudo import SessaoEstudo
from app.servicos.estudo_audiovisual_servico import EstudoAudiovisualServico, VERSAO
from app.servicos.exportacao_servico import celula_segura
from app.servicos.plano_estudo_visual import CONDICOES_SONORAS, TEMPOS_ALVO_MS, visuais_da_versao, tamanho_bloco

CABECALHO_AUDIOVISUAL = [
    "codigo_participante", "origem", "versao_protocolo", "sessao_id", "situacao_sessao",
    "sequencia", "rotacao_imagens", "bloco", "ordem", "condicao_sonora", "condicao_visual",
    "imagem_id", "tempo_alvo_ms", "resultado_ms", "erro_ms", "erro_absoluto_ms",
    "erro_relativo_percentual", "erro_absoluto_relativo_percentual", "concluida_em",
    "dispositivo", "usa_fones", "volume", "consentido_em", "sessao_concluida_em",
    "confianca", "confianca_respondida_em", "agradabilidade", "ansiedade",
    "bloco_respondido_em", "estrategia", "comentario", "arquivada", "controle_versao", "controle_sessao_id",
]


class RelatorioAudiovisualServico:
    def __init__(self, banco: Session, versao: str = VERSAO):
        visuais_da_versao(versao)
        self.banco = banco
        self.versao = versao

    def _controles(self):
        return select(SessaoEstudo).where(
            SessaoEstudo.versao_protocolo == "ESTUDO_A_V2",
            SessaoEstudo.concluida_em.is_not(None),
        )

    def _sessoes(self):
        return select(SessaoAudiovisual).where(SessaoAudiovisual.versao_protocolo == self.versao)

    def _estatisticas(self, somente_completas: bool) -> list[dict]:
        consulta = select(
            TentativaAudiovisual.condicao_sonora, TentativaAudiovisual.condicao_visual,
            TentativaAudiovisual.tempo_alvo_ms, func.count(TentativaAudiovisual.id),
            func.count(func.distinct(SessaoAudiovisual.participante_id)),
            func.avg(TentativaAudiovisual.erro_ms), func.avg(TentativaAudiovisual.erro_absoluto_ms),
            func.avg(TentativaAudiovisual.erro_relativo_percentual),
            func.avg(TentativaAudiovisual.erro_absoluto_relativo_percentual),
        ).join(SessaoAudiovisual).where(
            SessaoAudiovisual.versao_protocolo == self.versao,
            TentativaAudiovisual.resultado_ms.is_not(None),
        )
        if somente_completas:
            consulta = consulta.where(SessaoAudiovisual.concluida_em.is_not(None))
        linhas = self.banco.execute(consulta.group_by(
            TentativaAudiovisual.condicao_sonora, TentativaAudiovisual.condicao_visual,
            TentativaAudiovisual.tempo_alvo_ms,
        )).all()
        por_celula = {(l[0], l[1], l[2]): l for l in linhas}
        resultados = []
        for som, visual, tempo in product(CONDICOES_SONORAS, visuais_da_versao(self.versao), TEMPOS_ALVO_MS):
            linha = por_celula.get((som, visual, tempo))
            resultados.append({
                "condicao_sonora": som, "condicao_visual": visual, "tempo_alvo_ms": tempo,
                "quantidade": linha[3] if linha else 0, "participantes": linha[4] if linha else 0,
                **{campo: float(linha[indice]) if linha else None for indice, campo in enumerate((
                    "erro_medio_ms", "erro_absoluto_medio_ms", "erro_relativo_medio_percentual",
                    "erro_absoluto_relativo_medio_percentual",
                ), 5)},
            })
        return resultados

    def painel(self, pagina: int, tamanho: int) -> dict:
        total = self.banco.scalar(select(func.count()).select_from(self._sessoes().subquery())) or 0
        completas = self.banco.scalar(select(func.count()).select_from(
            self._sessoes().where(SessaoAudiovisual.concluida_em.is_not(None)).subquery())) or 0
        confirmadas = self.banco.scalar(select(func.count(TentativaAudiovisual.id)).join(SessaoAudiovisual).where(
            SessaoAudiovisual.versao_protocolo == self.versao,
            TentativaAudiovisual.resultado_ms.is_not(None),
        )) or 0
        linhas = self.banco.execute(select(SessaoAudiovisual, Participante.nome)
            .join(Participante, SessaoAudiovisual.participante_id == Participante.id)
            .where(SessaoAudiovisual.versao_protocolo == self.versao)
            .options(selectinload(SessaoAudiovisual.tentativas), selectinload(SessaoAudiovisual.respostas_blocos))
            .order_by(SessaoAudiovisual.consentido_em.desc(), SessaoAudiovisual.id)
            .offset((pagina - 1) * tamanho).limit(tamanho)).all()
        participantes_com_controle = select(SessaoEstudo.participante_id).where(
            SessaoEstudo.versao_protocolo == "ESTUDO_A_V2", SessaoEstudo.concluida_em.is_not(None))
        com_controle = self.banco.scalar(select(func.count()).select_from(self._sessoes().where(
            SessaoAudiovisual.participante_id.in_(participantes_com_controle)).subquery())) or 0
        completas_com_controle = self.banco.scalar(select(func.count()).select_from(self._sessoes().where(
            SessaoAudiovisual.participante_id.in_(participantes_com_controle),
            SessaoAudiovisual.concluida_em.is_not(None)).subquery())) or 0
        controles_pagina = set(self.banco.scalars(participantes_com_controle.where(
            SessaoEstudo.participante_id.in_([s.participante_id for s, _ in linhas]))))
        return {
            "versao_protocolo": self.versao,
            "arquivada": self.versao != VERSAO,
            "tentativas_por_sessao": 3 * tamanho_bloco(self.versao),
            "controle": {"versao_protocolo": "ESTUDO_A_V2", "com_referencia": com_controle,
                         "sem_referencia": total - com_controle, "ambas_concluidas": completas_com_controle},
            "sessoes_total": total, "sessoes_completas": completas,
            "sessoes_em_andamento": total - completas, "tentativas_confirmadas": confirmadas,
            "analise": {"criterio_inclusao": "SESSOES_CONCLUIDAS", "participantes": completas,
                        "estatisticas": self._estatisticas(somente_completas=True)},
            "acompanhamento": {"criterio_inclusao": "TODAS_TENTATIVAS_CONFIRMADAS",
                               "estatisticas": self._estatisticas(somente_completas=False)},
            "pagina": pagina, "tamanho": tamanho, "total_paginas": (total + tamanho - 1) // tamanho,
            "sessoes": [{
                **EstudoAudiovisualServico.resposta(s, administrativo=True).model_dump(mode="json"),
                "codigo_participante": str(s.participante_id), "nome_participante": nome,
                "controle_concluido": s.participante_id in controles_pagina,
            } for s, nome in linhas],
        }

    def gerar_csv(self) -> str:
        arquivo = io.StringIO()
        arquivo.write("\ufeff")
        escritor = csv.DictWriter(arquivo, fieldnames=CABECALHO_AUDIOVISUAL, delimiter=";", lineterminator="\n")
        escritor.writeheader()
        consulta = select(TentativaAudiovisual, SessaoAudiovisual).join(SessaoAudiovisual).where(
            SessaoAudiovisual.versao_protocolo == self.versao,
            TentativaAudiovisual.resultado_ms.is_not(None),
        ).options(selectinload(SessaoAudiovisual.respostas_blocos)).order_by(
            SessaoAudiovisual.consentido_em, SessaoAudiovisual.id, TentativaAudiovisual.ordem)
        # Uma consulta para os controles, sem consulta extra por tentativa exportada.
        participantes = self._sessoes().with_only_columns(SessaoAudiovisual.participante_id)
        controles = {c.participante_id: c.id for c in self.banco.scalars(
            self._controles().where(SessaoEstudo.participante_id.in_(participantes)))}
        for t, s in self.banco.execute(consulta):
            bloco = next((r for r in s.respostas_blocos if r.bloco == t.bloco), None)
            escritor.writerow({
                "codigo_participante": str(s.participante_id), "origem": "ESTUDO_AUDIOVISUAL",
                "versao_protocolo": s.versao_protocolo, "sessao_id": str(s.id),
                "situacao_sessao": "CONCLUIDA" if s.concluida_em else "ARQUIVADA_INCOMPLETA" if self.versao != VERSAO else "EM_ANDAMENTO",
                "arquivada": self.versao != VERSAO,
                "controle_versao": "ESTUDO_A_V2" if s.participante_id in controles else None,
                "controle_sessao_id": str(controles[s.participante_id]) if s.participante_id in controles else None,
                "sequencia": s.sequencia, "rotacao_imagens": s.rotacao_imagens,
                "bloco": t.bloco, "ordem": t.ordem,
                "condicao_sonora": t.condicao_sonora, "condicao_visual": t.condicao_visual,
                "imagem_id": t.imagem_id, "tempo_alvo_ms": t.tempo_alvo_ms,
                **{campo: format(getattr(t, campo), ".3f") for campo in ("resultado_ms", "erro_ms", "erro_absoluto_ms")},
                **{campo: format(getattr(t, campo), ".6f") for campo in ("erro_relativo_percentual", "erro_absoluto_relativo_percentual")},
                "concluida_em": t.concluida_em.isoformat(), "dispositivo": s.dispositivo,
                "usa_fones": s.usa_fones, "volume": s.volume, "consentido_em": s.consentido_em.isoformat(),
                "sessao_concluida_em": s.concluida_em.isoformat() if s.concluida_em else None,
                "confianca": t.confianca, "confianca_respondida_em": t.respondida_em.isoformat() if t.respondida_em else None,
                "agradabilidade": bloco.agradabilidade if bloco else None,
                "ansiedade": bloco.ansiedade if bloco else None,
                "bloco_respondido_em": bloco.respondida_em.isoformat() if bloco else None,
                "estrategia": s.estrategia, "comentario": celula_segura(s.comentario),
            })
        return arquivo.getvalue()
