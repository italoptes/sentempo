from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from itertools import product
import uuid

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.entidades.estudo import DistribuicaoProtocolo
from app.entidades.estudo_audiovisual import SessaoAudiovisual, TentativaAudiovisual
from app.esquemas.estudo import SessaoCriacao
from app.servicos.estudo_audiovisual_servico import EstudoAudiovisualServico, VERSAO
from app.servicos.estudo_servico import VERSAO as VERSAO_SIMPLES
from testes.conftest import _FabricaSessaoTestes, _motor_testes

DADOS = {"consentimento": True, "audio_testado": True, "dispositivo": "COMPUTADOR", "usa_fones": True, "volume": "0.5"}


@pytest.fixture(autouse=True)
def protocolo_atual(cliente):
    cliente.headers["X-Protocolo-Audiovisual"] = VERSAO


def endereco(participante):
    return f"/api/participantes/{participante['id']}/estudo-audiovisual"


def responder_tentativa(cliente, url, sessao, confianca=None):
    resposta = cliente.post(url + "/questionario", json={
        "tipo": "TENTATIVA", "tentativa_id": sessao["questionario_pendente"]["tentativa_id"], "confianca": confianca,
    })
    assert resposta.status_code == 200, resposta.text
    return resposta.json()


def test_criacao_matriz_persistida_e_retomada_sem_nova_alocacao(cliente, participante):
    url = endereco(participante)
    assert cliente.get(url).json() is None
    sessao = cliente.post(url, json=DADOS).json()
    assert sessao["versao_protocolo"] == VERSAO
    assert sessao["total"] == 9 and sessao["concluidas"] == 0
    assert [t["ordem"] for t in sessao["tentativas"]] == list(range(1, 10))
    assert [b["total"] for b in sessao["blocos"]] == [3, 3, 3]
    assert Counter((t["condicao_sonora"], t["condicao_visual"], t["tempo_alvo_ms"]) for t in sessao["tentativas"]) == Counter(product(
        ("SEM_ESTIMULO", "LENTO", "RAPIDO"), ("ALTA",), (5000, 10000, 15000)))
    assert len({t["id"] for t in sessao["tentativas"]}) == 9
    assert Counter(t["imagem_id"] for t in sessao["tentativas"] if t["imagem_id"]) == {
        id: 3 for id in ("I704", "I662", "I476")}
    assert cliente.get(url).json() == sessao
    assert cliente.post(url, json={**DADOS, "volume": "0.8"}).json() == sessao
    with _FabricaSessaoTestes() as banco:
        assert banco.get(DistribuicaoProtocolo, VERSAO).proxima == 1
        assert len(banco.scalars(select(SessaoAudiovisual)).all()) == 1


def test_ciclo_de_18_alocacoes_e_contadores_independentes(cliente):
    pares = []
    for numero in range(19):
        p = cliente.post("/api/participantes/acessar", json={"nome": f"Visual {numero}", "codigo": "0042"}).json()
        sessao = cliente.post(endereco(p), json=DADOS).json()
        pares.append((sessao["sequencia"], sessao["rotacao_imagens"]))
    assert pares[:18] == [(sequencia, rotacao) for rotacao in range(3) for sequencia in range(6)]
    assert pares[18] == (0, 0)
    simples = cliente.post(f"/api/participantes/{p['id']}/estudo-a", json=DADOS).json()
    assert simples["sequencia"] == 0
    with _FabricaSessaoTestes() as banco:
        assert banco.get(DistribuicaoProtocolo, VERSAO).proxima == 19
        assert banco.get(DistribuicaoProtocolo, VERSAO_SIMPLES).proxima == 1


def test_fluxo_completo_pausas_recusas_metricas_e_resultados_ocultos(cliente, participante):
    url = endereco(participante)
    sessao = cliente.post(url, json=DADOS).json()
    assert cliente.post(url + "/continuar").status_code == 409
    assert cliente.post(url + "/tentativas/" + sessao["tentativas"][1]["id"], json={"resultado_ms": 5000}).status_code == 409
    for ordem in range(1, 10):
        tentativa = sessao["proxima"]
        resultado = Decimal(tentativa["tempo_alvo_ms"]) - Decimal("123.456")
        resposta = cliente.post(url + "/tentativas/" + tentativa["id"], json={"resultado_ms": str(resultado)})
        assert resposta.status_code == 200, resposta.text
        sessao = resposta.json()
        assert sessao["concluidas"] == ordem
        assert sessao["situacao"] == "QUESTIONARIO_TENTATIVA"
        assert all(t["resultado_ms"] is None and t["erro_absoluto_relativo_percentual"] is None for t in sessao["tentativas"])
        assert cliente.post(url + "/tentativas/" + tentativa["id"], json={"resultado_ms": 9999}).status_code == 409
        if ordem == 1:
            assert cliente.get(url).json() == sessao
            assert cliente.post(url + "/questionario", json={"tipo": "FINAL"}).status_code == 409
            assert cliente.post(url + "/questionario", json={"tipo": "TENTATIVA", "tentativa_id": str(uuid.uuid4())}).status_code == 409
        sessao = responder_tentativa(cliente, url, sessao, confianca=5 if ordem == 1 else None)
        if ordem % 3 == 0:
            assert sessao["situacao"] == "QUESTIONARIO_BLOCO"
            assert cliente.post(url + "/continuar").status_code == 409
            outro_bloco = tentativa["bloco"] % 3 + 1
            assert cliente.post(url + "/questionario", json={"tipo": "BLOCO", "bloco": outro_bloco}).status_code == 409
            sessao = cliente.post(url + "/questionario", json={"tipo": "BLOCO", "bloco": tentativa["bloco"]}).json()
            if ordem < 9:
                assert sessao["situacao"] == "INTERVALO"
                assert cliente.post(url + "/tentativas/" + sessao["proxima"]["id"], json={"resultado_ms": 5000}).status_code == 409
                assert cliente.get(url).json() == sessao
                sessao = cliente.post(url + "/continuar").json()
                assert sessao["situacao"] == "EM_ANDAMENTO"
    assert sessao["situacao"] == "QUESTIONARIO_FINAL"
    assert sessao["concluida_em"] is None
    sessao = cliente.post(url + "/questionario", json={"tipo": "FINAL"}).json()
    assert sessao["situacao"] == "CONCLUIDA" and sessao["concluida_em"]
    assert sessao["estrategia"] is None
    for t in sessao["tentativas"]:
        assert t["erro_ms"] == -123.456 and t["erro_absoluto_ms"] == 123.456
        relativo = float((Decimal("-123.456") * 100 / t["tempo_alvo_ms"]).quantize(Decimal("0.000001")))
        assert t["erro_relativo_percentual"] == relativo
        assert t["erro_absoluto_relativo_percentual"] == abs(relativo)
    assert cliente.get(url).json() == sessao
    assert cliente.post(url + "/questionario", json={"tipo": "FINAL"}).status_code == 409
    with _FabricaSessaoTestes() as banco:
        gravada = banco.get(SessaoAudiovisual, uuid.UUID(sessao["id"]))
        assert all(t.respondida_em for t in gravada.tentativas)
        assert sum(t.confianca is None for t in gravada.tentativas) == 8
        assert all(r.agradabilidade is None and r.ansiedade is None for r in gravada.respostas_blocos)
    # Concluir o audiovisual não libera o jogo nem cria uma sessão simples.
    assert cliente.get(f"/api/participantes/{participante['id']}/modo-livre").json()["desbloqueado"] is False
    assert cliente.get(f"/api/participantes/{participante['id']}/estudo-a").json() is None


def test_sessoes_dos_dois_estudos_e_participantes_nao_se_misturam(cliente, participante):
    simples_url = f"/api/participantes/{participante['id']}/estudo-a"
    simples = cliente.post(simples_url, json=DADOS).json()
    audiovisual = cliente.post(endereco(participante), json=DADOS).json()
    assert cliente.get(simples_url).json() == simples
    assert simples["id"] != audiovisual["id"]
    outra = cliente.post("/api/participantes/acessar", json={"nome": "Outra", "codigo": "0042"}).json()
    cliente.post(endereco(outra), json=DADOS)
    assert cliente.post(endereco(outra) + "/tentativas/" + audiovisual["proxima"]["id"], json={"resultado_ms": 5000}).status_code == 409
    assert cliente.post(endereco(participante) + "/tentativas/" + simples["proxima"]["id"], json={"resultado_ms": 5000}).status_code == 409
    assert cliente.get(endereco(participante)).json() == audiovisual


@pytest.mark.parametrize("alteracao", [{"consentimento": False}, {"audio_testado": False}, {"volume": "0"}, {"rotacao_imagens": 2}])
def test_nao_cria_sessao_sem_preparacao_valida_ou_com_alocacao_do_cliente(cliente, participante, alteracao):
    assert cliente.post(endereco(participante), json={**DADOS, **alteracao}).status_code == 422
    assert cliente.get(endereco(participante)).json() is None


@pytest.mark.parametrize("resultado", ["0", "-1", "NaN", "Infinity", "0.0001", "1000000000000000"])
def test_rejeita_duracoes_invalidas_sem_avancar(cliente, participante, resultado):
    url = endereco(participante)
    sessao = cliente.post(url, json=DADOS).json()
    assert cliente.post(url + "/tentativas/" + sessao["proxima"]["id"], json={"resultado_ms": resultado}).status_code == 422
    assert cliente.get(url).json() == sessao


def test_participante_ausente_e_sessao_ausente(cliente, participante):
    assert cliente.post(endereco({"id": str(uuid.uuid4())}), json=DADOS).status_code == 404
    assert cliente.post(endereco(participante) + "/continuar").status_code == 404


@pytest.mark.parametrize("alteracao", [
    {"imagem_id": "I999"}, {"condicao_visual": "BAIXA", "imagem_id": None},
    {"condicao_visual": "BAIXA", "imagem_id": "I476"},
    {"condicao_visual": "SEM_IMAGEM", "imagem_id": "I460"}, {"bloco": 2},
])
def test_banco_rejeita_categoria_imagem_e_posicao_incompativeis(cliente, participante, alteracao):
    sessao = cliente.post(endereco(participante), json=DADOS).json()
    with _FabricaSessaoTestes() as banco:
        tentativa = banco.get(TentativaAudiovisual, uuid.UUID(sessao["proxima"]["id"]))
        for campo, valor in alteracao.items():
            setattr(tentativa, campo, valor)
        with pytest.raises(IntegrityError):
            banco.commit()
        banco.rollback()


def test_rollback_da_criacao_nao_consume_alocacao(cliente, participante, monkeypatch):
    def falhar(**argumentos):
        raise RuntimeError("Falha simulada antes de persistir o plano")
    monkeypatch.setattr("app.servicos.estudo_audiovisual_servico.gerar_plano_visual", falhar)
    with _FabricaSessaoTestes() as banco:
        with pytest.raises(RuntimeError):
            EstudoAudiovisualServico(banco).criar(uuid.UUID(participante["id"]), SessaoCriacao(**DADOS))
        banco.rollback()
    with _FabricaSessaoTestes() as banco:
        contador = banco.get(DistribuicaoProtocolo, VERSAO)
        assert contador is None or contador.proxima == 0
        assert banco.scalar(select(SessaoAudiovisual)) is None


def test_banco_impede_combinacao_duplicada_e_resultado_parcial(cliente, participante):
    sessao = cliente.post(endereco(participante), json=DADOS).json()
    with _FabricaSessaoTestes() as banco:
        tentativa = banco.get(TentativaAudiovisual, uuid.UUID(sessao["proxima"]["id"]))
        duplicada = banco.scalar(select(TentativaAudiovisual).where(
            TentativaAudiovisual.sessao_id == tentativa.sessao_id,
            TentativaAudiovisual.ordem == 2,
        ))
        for campo in ("condicao_sonora", "condicao_visual", "tempo_alvo_ms", "imagem_id"):
            setattr(duplicada, campo, getattr(tentativa, campo))
        with pytest.raises(IntegrityError):
            banco.commit()
        banco.rollback()
        tentativa = banco.get(TentativaAudiovisual, uuid.UUID(sessao["proxima"]["id"]))
        tentativa.resultado_ms = Decimal("5000")
        with pytest.raises(IntegrityError):
            banco.commit()
        banco.rollback()


@pytest.mark.skipif(_motor_testes.dialect.name != "postgresql", reason="Concorrência exige PostgreSQL isolado")
def test_participantes_concorrentes_recebem_alocacoes_distintas(cliente):
    participantes = [cliente.post("/api/participantes/acessar", json={
        "nome": f"Concorrente {numero}", "codigo": "0042",
    }).json()["id"] for numero in range(6)]

    def criar(pid):
        with _FabricaSessaoTestes() as banco:
            sessao = EstudoAudiovisualServico(banco).criar(uuid.UUID(pid), SessaoCriacao(**DADOS))
            return sessao.sequencia, sessao.rotacao_imagens

    with ThreadPoolExecutor(max_workers=6) as executor:
        pares = list(executor.map(criar, participantes))
    assert sorted(pares) == [(sequencia, 0) for sequencia in range(6)]
    with _FabricaSessaoTestes() as banco:
        assert banco.get(DistribuicaoProtocolo, VERSAO).proxima == 6


@pytest.mark.skipif(_motor_testes.dialect.name != "postgresql", reason="Concorrência exige PostgreSQL isolado")
def test_criacao_e_resultado_concorrentes_nao_duplicam(cliente, participante):
    pid = uuid.UUID(participante["id"])
    def criar():
        with _FabricaSessaoTestes() as banco:
            return EstudoAudiovisualServico(banco).criar(pid, SessaoCriacao(**DADOS)).id
    with ThreadPoolExecutor(max_workers=4) as executor:
        ids = list(executor.map(lambda _: criar(), range(4)))
    assert len(set(ids)) == 1
    with _FabricaSessaoTestes() as banco:
        assert banco.get(DistribuicaoProtocolo, VERSAO).proxima == 1
    sessao = cliente.get(endereco(participante)).json()
    def salvar():
        with _FabricaSessaoTestes() as banco:
            from app.esquemas.estudo import ResultadoEstudo
            from app.servicos.estudo_servico import ErroEstudo
            try:
                EstudoAudiovisualServico(banco).salvar(pid, uuid.UUID(sessao["proxima"]["id"]), ResultadoEstudo(resultado_ms="5123.456"))
                return 200
            except ErroEstudo as erro:
                return erro.status
    with ThreadPoolExecutor(max_workers=2) as executor:
        assert sorted(executor.map(lambda _: salvar(), range(2))) == [200, 409]


def test_paginas_antigas_nao_criam_nem_alteram_sessoes(cliente, participante):
    url = endereco(participante)
    del cliente.headers["X-Protocolo-Audiovisual"]
    assert cliente.post(url, json=DADOS).status_code == 409
    assert cliente.get(url).json() is None
    cliente.headers["X-Protocolo-Audiovisual"] = VERSAO
    sessao = cliente.post(url, json=DADOS).json()
    cliente.headers["X-Protocolo-Audiovisual"] = "ESTUDO_AUDIOVISUAL_V1"
    for caminho, corpo in [("", DADOS), ("/continuar", None), ("/questionario", {"tipo": "FINAL"}),
                           ("/tentativas/" + sessao["proxima"]["id"], {"resultado_ms": 5000})]:
        assert cliente.post(url + caminho, json=corpo).status_code == 409
    assert cliente.get(url).json() == sessao
