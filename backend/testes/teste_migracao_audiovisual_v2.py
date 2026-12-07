"""Preservação integral dos planos e resultados V1 ao migrar para V2."""
import os
import subprocess
import sys
import uuid
from dataclasses import asdict

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.esquemas.estudo import SessaoCriacao
from app.servicos.estudo_audiovisual_servico import EstudoAudiovisualServico
from app.servicos.plano_estudo_visual import gerar_plano_visual, CONDICOES_SONORAS, VERSAO_HISTORICA


@pytest.mark.skipif(not os.getenv("BANCO_TESTES_POSTGRES"), reason="Migração exige PostgreSQL isolado")
def test_v2_preserva_v1_completa_parcial_e_contador():
    url = make_url(os.environ["BANCO_TESTES_POSTGRES"])
    motor = create_engine(url)
    esquema = "teste_av_v2_" + uuid.uuid4().hex
    with motor.begin() as banco:
        banco.execute(text(f'CREATE SCHEMA "{esquema}"'))
    url_isolada = url.update_query_dict({"options": f"-csearch_path={esquema}"})
    isolado = create_engine(url_isolada)
    ambiente = {**os.environ, "BANCO_URL": url_isolada.render_as_string(hide_password=False)}

    def migrar(*args, verificar=True):
        return subprocess.run([sys.executable, "-m", "alembic", *args], env=ambiente,
                              check=verificar, capture_output=True, text=True)

    def snapshot():
        with isolado.connect() as banco:
            dados = {}
            for tabela in ("sessoes_audiovisuais", "tentativas_audiovisuais", "respostas_blocos_audiovisuais"):
                # Só a tabela de tentativas recebe a coluna nova; os demais campos devem ser idênticos.
                expressao = "to_jsonb(t) - 'versao_protocolo'" if tabela == "tentativas_audiovisuais" else "to_jsonb(t)"
                dados[tabela] = banco.execute(text(f"SELECT {expressao} FROM {tabela} t ORDER BY id")).scalars().all()
            return dados

    try:
        migrar("upgrade", "0006_estudo_audiovisual")
        participantes = [uuid.uuid4(), uuid.uuid4()]
        with isolado.begin() as banco:
            for i, pid in enumerate(participantes):
                sid = uuid.uuid4()
                banco.execute(text("INSERT INTO participantes (id,nome,nome_normalizado,codigo) VALUES (:id,:nome,:nome,'0042')"),
                              {"id": pid, "nome": f"Historico {i}"})
                banco.execute(text("""INSERT INTO sessoes_audiovisuais
                    (id,participante_id,versao_protocolo,sequencia,rotacao_imagens,bloco_liberado,dispositivo,usa_fones,volume,concluida_em,comentario)
                    VALUES (:sid,:pid,'ESTUDO_AUDIOVISUAL_V1',0,0,:bloco,'COMPUTADOR',true,0.5,
                            CASE WHEN :completa THEN now() ELSE NULL END, 'preservar comentário')"""),
                    {"sid": sid, "pid": pid, "bloco": 3 if i == 0 else 1, "completa": i == 0})
                for p in gerar_plano_visual(ordem_sonora=CONDICOES_SONORAS, rotacao_imagens=0, versao_protocolo=VERSAO_HISTORICA):
                    valores = {**asdict(p), "id": uuid.uuid4(), "sid": sid, "confirmada": i == 0 or p.ordem == 1}
                    banco.execute(text("""INSERT INTO tentativas_audiovisuais
                        (id,sessao_id,ordem,bloco,condicao_sonora,condicao_visual,tempo_alvo_ms,imagem_id,
                         resultado_ms,erro_ms,erro_absoluto_ms,erro_relativo_percentual,erro_absoluto_relativo_percentual,concluida_em,confianca,respondida_em)
                        VALUES (:id,:sid,:ordem,:bloco,:condicao_sonora,:condicao_visual,:tempo_alvo_ms,:imagem_id,
                         CASE WHEN :confirmada THEN :tempo_alvo_ms + 100 ELSE NULL END,
                         CASE WHEN :confirmada THEN 100 ELSE NULL END, CASE WHEN :confirmada THEN 100 ELSE NULL END,
                         CASE WHEN :confirmada THEN round(10000.0 / :tempo_alvo_ms,6) ELSE NULL END,
                         CASE WHEN :confirmada THEN round(10000.0 / :tempo_alvo_ms,6) ELSE NULL END,
                         CASE WHEN :confirmada THEN now() ELSE NULL END,
                         CASE WHEN :confirmada THEN 5 ELSE NULL END, CASE WHEN :confirmada THEN now() ELSE NULL END)"""), valores)
                for bloco in range(1, 4) if i == 0 else ():
                    banco.execute(text("""INSERT INTO respostas_blocos_audiovisuais (id,sessao_id,bloco,agradabilidade,ansiedade)
                        VALUES (:id,:sid,:bloco,5,2)"""), {"id": uuid.uuid4(), "sid": sid, "bloco": bloco})
            banco.execute(text("UPDATE distribuicoes_protocolos SET proxima=2 WHERE versao='ESTUDO_AUDIOVISUAL_V1'"))
        antes = snapshot()
        migrar("upgrade", "head")
        assert snapshot() == antes
        with isolado.begin() as banco:
            assert banco.scalar(text("SELECT count(*) FROM tentativas_audiovisuais WHERE versao_protocolo='ESTUDO_AUDIOVISUAL_V1'")) == 72
            assert banco.scalar(text("SELECT proxima FROM distribuicoes_protocolos WHERE versao='ESTUDO_AUDIOVISUAL_V1'")) == 2
            assert banco.scalar(text("SELECT proxima FROM distribuicoes_protocolos WHERE versao='ESTUDO_AUDIOVISUAL_V2'")) == 0
        with Session(isolado) as banco:
            nova = EstudoAudiovisualServico(banco).criar(participantes[1], SessaoCriacao(
                consentimento=True, audio_testado=True, dispositivo="CELULAR", usa_fones=False, volume="0.5"))
            assert len(nova.tentativas) == 9
            assert all(t.condicao_visual == "ALTA" for t in nova.tentativas)
        with isolado.begin() as banco:
            with pytest.raises(IntegrityError):
                with banco.begin_nested():
                    banco.execute(text("UPDATE tentativas_audiovisuais SET condicao_visual='SEM_IMAGEM', imagem_id=NULL WHERE versao_protocolo='ESTUDO_AUDIOVISUAL_V2'"))
            with pytest.raises(IntegrityError):
                with banco.begin_nested():
                    banco.execute(text("UPDATE tentativas_audiovisuais SET versao_protocolo='ESTUDO_AUDIOVISUAL_V1', ordem=1,bloco=1 WHERE versao_protocolo='ESTUDO_AUDIOVISUAL_V2' AND ordem=1"))
        retorno = migrar("downgrade", "0006_estudo_audiovisual", verificar=False)
        assert retorno.returncode != 0 and "Downgrade recusado" in retorno.stderr
    finally:
        isolado.dispose()
        with motor.begin() as banco:
            banco.execute(text(f'DROP SCHEMA "{esquema}" CASCADE'))
        motor.dispose()
