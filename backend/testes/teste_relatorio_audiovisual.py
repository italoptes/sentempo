import csv
import io
import uuid
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import select

from app.entidades.estudo_audiovisual import RespostaBlocoAudiovisual, SessaoAudiovisual
from app.entidades.participante import Participante
from app.esquemas.estudo import ResultadoEstudo, SessaoCriacao
from app.servicos.estudo_audiovisual_servico import EstudoAudiovisualServico, VERSAO
from app.servicos.estudo_servico import EstudoServico
from testes.conftest import _FabricaSessaoTestes

URL = "/api/administracao/estudo-audiovisual"
DADOS = SessaoCriacao(consentimento=True, audio_testado=True, dispositivo="COMPUTADOR", usa_fones=True, volume="0.5")


def criar_amostra(nome, erro, quantidade=36, completa=True, comentario=None):
    with _FabricaSessaoTestes() as banco:
        participante = Participante(nome=nome, nome_normalizado=nome.casefold(), codigo="0042")
        banco.add(participante)
        banco.commit()
        sessao = EstudoAudiovisualServico(banco).criar(participante.id, DADOS)
        agora = datetime.now(timezone.utc)
        for indice, t in enumerate(sessao.tentativas[:quantidade]):
            t.resultado_ms = Decimal(t.tempo_alvo_ms) + Decimal(erro)
            t.erro_ms = Decimal(erro)
            t.erro_absoluto_ms = abs(t.erro_ms)
            t.erro_relativo_percentual = (100 * t.erro_ms / t.tempo_alvo_ms).quantize(Decimal("0.000001"))
            t.erro_absoluto_relativo_percentual = abs(t.erro_relativo_percentual)
            t.concluida_em = agora
            if completa or indice == 0:
                t.respondida_em = agora
                t.confianca = None if indice == 0 else 6
        if completa:
            sessao.bloco_liberado = 3
            sessao.concluida_em = agora
            for bloco in (1, 2, 3):
                sessao.respostas_blocos.append(RespostaBlocoAudiovisual(
                    bloco=bloco, agradabilidade=None if bloco == 1 else 5, ansiedade=2,
                    respondida_em=agora,
                ))
        sessao.comentario = comentario
        banco.commit()
        primeira = sessao.tentativas[0]
        return participante.id, sessao.id, (primeira.condicao_sonora, primeira.condicao_visual, primeira.tempo_alvo_ms)


def cabecalho(token):
    return {"Authorization": f"Bearer {token}"}


def test_painel_e_csv_exigem_administrador(cliente):
    for url in (URL, URL + "/exportacao.csv"):
        assert cliente.get(url).status_code in (401, 403)
        assert cliente.get(url, headers=cabecalho("invalido")).status_code in (401, 403)


def test_painel_vazio_nao_inventa_medias(cliente, token_administrativo):
    p = cliente.get(URL, headers=cabecalho(token_administrativo)).json()
    assert p["versao_protocolo"] == VERSAO
    assert p["sessoes_total"] == p["sessoes_completas"] == p["sessoes_em_andamento"] == p["tentativas_confirmadas"] == 0
    assert p["sessoes"] == [] and p["total_paginas"] == 0
    for origem in (p["analise"], p["acompanhamento"]):
        assert len(origem["estatisticas"]) == 36
        assert all(e["quantidade"] == 0 and e["erro_medio_ms"] is None for e in origem["estatisticas"])
    resposta = cliente.get(URL + "/exportacao.csv", headers=cabecalho(token_administrativo))
    assert resposta.text.startswith("\ufeff")
    assert list(csv.DictReader(io.StringIO(resposta.text.lstrip("\ufeff")), delimiter=";")) == []


def test_medias_completas_acompanhamento_parcial_e_paginacao(cliente, token_administrativo):
    criar_amostra("Completa Um", 100)
    criar_amostra("Completa Dois", 300)
    pid, sid, chave = criar_amostra("Parcial", 900, quantidade=1, completa=False)
    h = cabecalho(token_administrativo)
    primeira = cliente.get(URL + "?pagina=1&tamanho=1", headers=h).json()
    segunda = cliente.get(URL + "?pagina=2&tamanho=1", headers=h).json()
    assert primeira["sessoes_total"] == 3 and primeira["sessoes_completas"] == 2
    assert primeira["sessoes_em_andamento"] == 1 and primeira["tentativas_confirmadas"] == 73
    assert primeira["total_paginas"] == 3 and len(primeira["sessoes"]) == 1
    assert primeira["analise"] == segunda["analise"]
    assert primeira["acompanhamento"] == segunda["acompanhamento"]
    assert primeira["analise"]["criterio_inclusao"] == "SESSOES_CONCLUIDAS"
    assert primeira["analise"]["participantes"] == 2
    principal = next(e for e in primeira["analise"]["estatisticas"] if (e["condicao_sonora"], e["condicao_visual"], e["tempo_alvo_ms"]) == chave)
    parcial = next(e for e in primeira["acompanhamento"]["estatisticas"] if (e["condicao_sonora"], e["condicao_visual"], e["tempo_alvo_ms"]) == chave)
    assert principal["quantidade"] == principal["participantes"] == 2
    assert principal["erro_medio_ms"] == principal["erro_absoluto_medio_ms"] == 200
    assert parcial["quantidade"] == parcial["participantes"] == 3
    assert abs(parcial["erro_medio_ms"] - 1300 / 3) < 0.0001
    painel = cliente.get(URL, headers=h).json()
    sessao = next(s for s in painel["sessoes"] if s["id"] == str(sid))
    assert sessao["codigo_participante"] == str(pid) and sessao["nome_participante"] == "Parcial"
    assert sessao["tentativas"][0]["erro_ms"] == 900
    assert sessao["tentativas"][0]["questionario_respondido"] is True
    assert sessao["tentativas"][1]["resultado_ms"] is None
    publica = cliente.get(f"/api/participantes/{pid}/estudo-audiovisual").json()
    assert all(t["resultado_ms"] is None for t in publica["tentativas"])
    assert cliente.get(URL + "?pagina=4&tamanho=1", headers=h).json()["sessoes"] == []
    for consulta in ("pagina=0", "tamanho=0", "tamanho=101"):
        assert cliente.get(URL + "?" + consulta, headers=h).status_code == 422


def test_csv_tem_identificadores_estados_questionarios_e_protecao_de_formula(cliente, token_administrativo):
    pid, sid, _ = criar_amostra("Nome Privado Completo", -100, comentario="  =SUM(1;2)\nsegunda linha")
    parcial_id, _, _ = criar_amostra("Nome Privado Parcial", 200, quantidade=2, completa=False)
    resposta = cliente.get(URL + "/exportacao.csv", headers=cabecalho(token_administrativo))
    assert resposta.status_code == 200 and "attachment" in resposta.headers["content-disposition"]
    linhas = list(csv.DictReader(io.StringIO(resposta.text.lstrip("\ufeff")), delimiter=";"))
    assert len(linhas) == 38
    assert {l["origem"] for l in linhas} == {"ESTUDO_AUDIOVISUAL"}
    assert {l["versao_protocolo"] for l in linhas} == {VERSAO}
    assert "Nome Privado" not in resposta.text
    assert "nome" not in linhas[0] and "codigo" not in linhas[0]
    primeira = next(l for l in linhas if l["sessao_id"] == str(sid) and l["ordem"] == "1")
    assert primeira["codigo_participante"] == str(pid)
    assert primeira["situacao_sessao"] == "CONCLUIDA" and primeira["sessao_concluida_em"]
    assert primeira["erro_ms"] == "-100.000"
    assert primeira["confianca"] == "" and primeira["confianca_respondida_em"]
    assert primeira["comentario"] == "'  =SUM(1;2)\nsegunda linha"
    assert primeira["rotacao_imagens"] == "0"
    assert all(l["imagem_id"] == "" for l in linhas if l["condicao_visual"] == "SEM_IMAGEM")
    assert all(l["imagem_id"].startswith("I") for l in linhas if l["condicao_visual"] != "SEM_IMAGEM")
    parciais = [l for l in linhas if l["codigo_participante"] == str(parcial_id)]
    assert all(l["situacao_sessao"] == "EM_ANDAMENTO" and l["sessao_concluida_em"] == "" for l in parciais)
    assert parciais[0]["confianca_respondida_em"] and not parciais[1]["confianca_respondida_em"]
    with _FabricaSessaoTestes() as banco:
        assert banco.get(SessaoAudiovisual, sid).comentario == "  =SUM(1;2)\nsegunda linha"


def test_relatorios_antigos_nao_mudam_quando_audiovisual_recebe_dados(cliente, token_administrativo):
    pid, _, _ = criar_amostra("Independente", 100, quantidade=1, completa=False)
    with _FabricaSessaoTestes() as banco:
        servico = EstudoServico(banco)
        simples = servico.criar(pid, DADOS)
        servico.salvar(pid, simples.tentativas[0].id, ResultadoEstudo(resultado_ms="5123.456"))
    h = cabecalho(token_administrativo)
    urls = ["/api/administracao/estudo-a", "/api/administracao/modo-livre", "/api/administracao/exportacao.csv?origem=ESTUDO_A"]
    antes = [cliente.get(url, headers=h).text for url in urls]
    criar_amostra("Somente Audiovisual", 500)
    assert [cliente.get(url, headers=h).text for url in urls] == antes
    painel = cliente.get(URL, headers=h).json()
    assert painel["sessoes_total"] == 2 and painel["tentativas_confirmadas"] == 37
