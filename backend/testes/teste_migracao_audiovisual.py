"""Migração real em schema temporário de um PostgreSQL exclusivo de testes."""

import os
import subprocess
import sys
import uuid

import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.esquemas.estudo import SessaoCriacao
from app.servicos.estudo_audiovisual_servico import EstudoAudiovisualServico
from app.servicos.estudo_servico import EstudoServico


@pytest.mark.skipif(not os.getenv("BANCO_TESTES_POSTGRES"), reason="Migrações exigem PostgreSQL isolado")
def test_migracao_audiovisual_preserva_simples_e_impede_perda_de_sessoes():
    url = make_url(os.environ["BANCO_TESTES_POSTGRES"])
    motor = create_engine(url)
    esquema = "teste_audiovisual_" + uuid.uuid4().hex
    with motor.begin() as banco:
        banco.execute(text(f'CREATE SCHEMA "{esquema}"'))
    url_isolada = url.update_query_dict({"options": f"-csearch_path={esquema}"})
    ambiente = {**os.environ, "BANCO_URL": url_isolada.render_as_string(hide_password=False)}
    isolado = create_engine(url_isolada)

    def migrar(*argumentos, verificar=True):
        return subprocess.run([sys.executable, "-m", "alembic", *argumentos],
                              env=ambiente, check=verificar, capture_output=True, text=True)

    dados = SessaoCriacao(consentimento=True, audio_testado=True, dispositivo="COMPUTADOR", usa_fones=True, volume="0.5")
    try:
        migrar("upgrade", "0005_estudo_a_nove")
        pid = uuid.uuid4()
        with isolado.begin() as banco:
            banco.execute(text("INSERT INTO participantes (id,nome,nome_normalizado,codigo) VALUES (:id,'Piloto','piloto','0042')"), {"id": pid})
        with Session(isolado) as banco:
            simples = EstudoServico(banco).criar(pid, dados)
            antes = EstudoServico.resposta(simples).model_dump(mode="json")
        migrar("upgrade", "head")
        with Session(isolado) as banco:
            assert EstudoServico.resposta(EstudoServico(banco).obter(pid)).model_dump(mode="json") == antes
        # É possível desfazer a estrutura apenas enquanto não existem sessões.
        migrar("downgrade", "0005_estudo_a_nove")
        assert "sessoes_audiovisuais" not in inspect(isolado).get_table_names()
        migrar("upgrade", "head")
        with Session(isolado) as banco:
            sessao = EstudoAudiovisualServico(banco).criar(pid, dados)
            sid = sessao.id
            assert len(sessao.tentativas) == 36
        with isolado.begin() as banco:
            assert banco.scalar(text("SELECT proxima FROM distribuicoes_protocolos WHERE versao='ESTUDO_A_V2'")) == 1
            assert banco.scalar(text("SELECT proxima FROM distribuicoes_protocolos WHERE versao='ESTUDO_AUDIOVISUAL_V1'")) == 1
            assert banco.scalar(text("SELECT count(*) FROM pg_indexes WHERE schemaname=:esquema AND indexname='uq_audiovisual_combinacao'"), {"esquema": esquema}) == 1
            with pytest.raises(IntegrityError):
                with banco.begin_nested():
                    banco.execute(text("UPDATE tentativas_audiovisuais SET imagem_id=NULL WHERE condicao_visual='BAIXA'"))
        tentativa = migrar("downgrade", "0005_estudo_a_nove", verificar=False)
        assert tentativa.returncode != 0
        assert "Downgrade recusado" in tentativa.stderr
        with Session(isolado) as banco:
            assert EstudoServico.resposta(EstudoServico(banco).obter(pid)).model_dump(mode="json") == antes
            assert EstudoAudiovisualServico(banco).obter(pid).id == sid
            assert banco.scalar(text("SELECT version_num FROM alembic_version")) == "0006_estudo_audiovisual"
    finally:
        isolado.dispose()
        with motor.begin() as banco:
            banco.execute(text(f'DROP SCHEMA "{esquema}" CASCADE'))
        motor.dispose()
