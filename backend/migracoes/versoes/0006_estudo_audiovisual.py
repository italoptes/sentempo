"""Cria a parte 3 em tabelas próprias, preservando os protocolos existentes."""
from alembic import op
import sqlalchemy as sa

revision = "0006_estudo_audiovisual"
down_revision = "0005_estudo_a_nove"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "sessoes_audiovisuais",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("participante_id", sa.Uuid(), nullable=False),
        sa.Column("versao_protocolo", sa.String(40), nullable=False),
        sa.Column("sequencia", sa.Integer(), nullable=False),
        sa.Column("rotacao_imagens", sa.Integer(), nullable=False),
        sa.Column("bloco_liberado", sa.Integer(), nullable=False),
        sa.Column("dispositivo", sa.String(20), nullable=False),
        sa.Column("usa_fones", sa.Boolean(), nullable=False),
        sa.Column("volume", sa.Numeric(3, 2), nullable=False),
        sa.Column("consentido_em", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("concluida_em", sa.DateTime(timezone=True)),
        sa.Column("estrategia", sa.String(30)),
        sa.Column("comentario", sa.String(300)),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["participante_id"], ["participantes.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("participante_id", "versao_protocolo", name="uq_audiovisual_participante_versao"),
        sa.CheckConstraint("sequencia BETWEEN 0 AND 5", name="ck_audiovisual_sequencia"),
        sa.CheckConstraint("rotacao_imagens BETWEEN 0 AND 2", name="ck_audiovisual_rotacao"),
        sa.CheckConstraint("bloco_liberado BETWEEN 1 AND 3", name="ck_audiovisual_bloco"),
        sa.CheckConstraint("volume BETWEEN 0.1 AND 1", name="ck_audiovisual_volume"),
        sa.CheckConstraint("dispositivo IN ('COMPUTADOR', 'CELULAR', 'TABLET', 'OUTRO')", name="ck_audiovisual_dispositivo"),
    )
    op.create_index("ix_sessoes_audiovisuais_participante_id", "sessoes_audiovisuais", ["participante_id"])
    op.create_table(
        "tentativas_audiovisuais",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("sessao_id", sa.Uuid(), nullable=False),
        sa.Column("ordem", sa.Integer(), nullable=False),
        sa.Column("bloco", sa.Integer(), nullable=False),
        sa.Column("condicao_sonora", sa.String(20), nullable=False),
        sa.Column("condicao_visual", sa.String(20), nullable=False),
        sa.Column("tempo_alvo_ms", sa.Integer(), nullable=False),
        sa.Column("imagem_id", sa.String(8)),
        sa.Column("resultado_ms", sa.Numeric(18, 3)),
        sa.Column("erro_ms", sa.Numeric(18, 3)),
        sa.Column("erro_absoluto_ms", sa.Numeric(18, 3)),
        sa.Column("erro_relativo_percentual", sa.Numeric(20, 6)),
        sa.Column("erro_absoluto_relativo_percentual", sa.Numeric(20, 6)),
        sa.Column("concluida_em", sa.DateTime(timezone=True)),
        sa.Column("confianca", sa.Integer()),
        sa.Column("respondida_em", sa.DateTime(timezone=True)),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["sessao_id"], ["sessoes_audiovisuais.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("sessao_id", "ordem", name="uq_audiovisual_sessao_ordem"),
        sa.UniqueConstraint("sessao_id", "condicao_sonora", "condicao_visual", "tempo_alvo_ms", name="uq_audiovisual_combinacao"),
        sa.CheckConstraint("bloco BETWEEN 1 AND 3 AND ordem BETWEEN (bloco - 1) * 12 + 1 AND bloco * 12", name="ck_audiovisual_posicao"),
        sa.CheckConstraint("tempo_alvo_ms IN (5000, 10000, 15000)", name="ck_audiovisual_tempo"),
        sa.CheckConstraint("condicao_sonora IN ('SEM_ESTIMULO', 'LENTO', 'RAPIDO')", name="ck_audiovisual_som"),
        sa.CheckConstraint(
            "(condicao_visual = 'SEM_IMAGEM' AND imagem_id IS NULL) OR "
            "(imagem_id IS NOT NULL AND ((condicao_visual = 'BAIXA' AND imagem_id IN ('I460', 'I774', 'I803')) OR "
            "(condicao_visual = 'MEDIA' AND imagem_id IN ('I112', 'I124', 'I618')) OR "
            "(condicao_visual = 'ALTA' AND imagem_id IN ('I704', 'I662', 'I476'))))",
            name="ck_audiovisual_imagem",
        ),
        sa.CheckConstraint("confianca IS NULL OR confianca BETWEEN 1 AND 7", name="ck_audiovisual_confianca"),
        sa.CheckConstraint(
            "(resultado_ms IS NULL AND erro_ms IS NULL AND erro_absoluto_ms IS NULL "
            "AND erro_relativo_percentual IS NULL AND erro_absoluto_relativo_percentual IS NULL AND concluida_em IS NULL) OR "
            "(resultado_ms IS NOT NULL AND resultado_ms > 0 AND erro_ms IS NOT NULL "
            "AND erro_ms = round(resultado_ms - tempo_alvo_ms, 3) "
            "AND erro_absoluto_ms IS NOT NULL AND erro_absoluto_ms = abs(erro_ms) "
            "AND erro_relativo_percentual IS NOT NULL AND erro_absoluto_relativo_percentual IS NOT NULL "
            "AND erro_absoluto_relativo_percentual = abs(erro_relativo_percentual) AND concluida_em IS NOT NULL)",
            name="ck_audiovisual_resultado",
        ),
    )
    op.create_index("ix_tentativas_audiovisuais_sessao_id", "tentativas_audiovisuais", ["sessao_id"])
    op.create_table(
        "respostas_blocos_audiovisuais",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("sessao_id", sa.Uuid(), nullable=False),
        sa.Column("bloco", sa.Integer(), nullable=False),
        sa.Column("agradabilidade", sa.Integer()),
        sa.Column("ansiedade", sa.Integer()),
        sa.Column("respondida_em", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["sessao_id"], ["sessoes_audiovisuais.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("sessao_id", "bloco", name="uq_audiovisual_resposta_bloco"),
        sa.CheckConstraint("bloco BETWEEN 1 AND 3", name="ck_audiovisual_resposta_bloco"),
        sa.CheckConstraint("agradabilidade IS NULL OR agradabilidade BETWEEN 1 AND 7", name="ck_audiovisual_agradabilidade"),
        sa.CheckConstraint("ansiedade IS NULL OR ansiedade BETWEEN 1 AND 7", name="ck_audiovisual_ansiedade"),
    )
    op.bulk_insert(sa.table("distribuicoes_protocolos", sa.column("versao", sa.String), sa.column("proxima", sa.Integer)),
                   [{"versao": "ESTUDO_AUDIOVISUAL_V1", "proxima": 0}])


def downgrade() -> None:
    if op.get_bind().scalar(sa.text("SELECT count(*) FROM sessoes_audiovisuais")):
        raise RuntimeError("Downgrade recusado: existem sessões audiovisuais. Preserve os dados e mantenha a migração.")
    op.drop_table("respostas_blocos_audiovisuais")
    op.drop_index("ix_tentativas_audiovisuais_sessao_id", table_name="tentativas_audiovisuais")
    op.drop_table("tentativas_audiovisuais")
    op.drop_index("ix_sessoes_audiovisuais_participante_id", table_name="sessoes_audiovisuais")
    op.drop_table("sessoes_audiovisuais")
    op.execute(sa.text("DELETE FROM distribuicoes_protocolos WHERE versao = 'ESTUDO_AUDIOVISUAL_V1'"))
