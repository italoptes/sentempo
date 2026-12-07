"""Versiona as posições audiovisuais e habilita a coleta de nove tentativas."""
from alembic import op
import sqlalchemy as sa

revision = "0007_audiovisual_nove"
down_revision = "0006_estudo_audiovisual"
branch_labels = None
depends_on = None

POSICAO_V1 = "bloco BETWEEN 1 AND 3 AND ordem BETWEEN (bloco - 1) * 12 + 1 AND bloco * 12"
POSICAO_VERSIONADA = (
    "bloco BETWEEN 1 AND 3 AND ("
    "(versao_protocolo = 'ESTUDO_AUDIOVISUAL_V1' AND ordem BETWEEN (bloco - 1) * 12 + 1 AND bloco * 12) OR "
    "(versao_protocolo = 'ESTUDO_AUDIOVISUAL_V2' AND ordem BETWEEN (bloco - 1) * 3 + 1 AND bloco * 3 "
    "AND condicao_visual = 'ALTA' AND imagem_id IS NOT NULL))"
)


def upgrade() -> None:
    op.add_column("tentativas_audiovisuais", sa.Column(
        "versao_protocolo", sa.String(40), nullable=False, server_default="ESTUDO_AUDIOVISUAL_V1"))
    op.alter_column("tentativas_audiovisuais", "versao_protocolo", server_default=None)
    op.create_unique_constraint("uq_audiovisual_id_versao", "sessoes_audiovisuais", ["id", "versao_protocolo"])
    for fk in sa.inspect(op.get_bind()).get_foreign_keys("tentativas_audiovisuais"):
        if fk["constrained_columns"] == ["sessao_id"]:
            op.drop_constraint(fk["name"], "tentativas_audiovisuais", type_="foreignkey")
    op.create_foreign_key("fk_audiovisual_tentativa_versao", "tentativas_audiovisuais",
                          "sessoes_audiovisuais", ["sessao_id", "versao_protocolo"],
                          ["id", "versao_protocolo"], ondelete="CASCADE")
    op.drop_constraint("ck_audiovisual_posicao", "tentativas_audiovisuais", type_="check")
    op.create_check_constraint("ck_audiovisual_posicao", "tentativas_audiovisuais", POSICAO_VERSIONADA)
    op.execute(sa.text("INSERT INTO distribuicoes_protocolos (versao, proxima) VALUES ('ESTUDO_AUDIOVISUAL_V2', 0)"))


def downgrade() -> None:
    if op.get_bind().scalar(sa.text("SELECT count(*) FROM sessoes_audiovisuais WHERE versao_protocolo='ESTUDO_AUDIOVISUAL_V2'")):
        raise RuntimeError("Downgrade recusado: existem sessões audiovisuais V2. Preserve os dados.")
    op.drop_constraint("ck_audiovisual_posicao", "tentativas_audiovisuais", type_="check")
    op.create_check_constraint("ck_audiovisual_posicao", "tentativas_audiovisuais", POSICAO_V1)
    op.drop_constraint("fk_audiovisual_tentativa_versao", "tentativas_audiovisuais", type_="foreignkey")
    op.create_foreign_key("tentativas_audiovisuais_sessao_id_fkey", "tentativas_audiovisuais",
                          "sessoes_audiovisuais", ["sessao_id"], ["id"], ondelete="CASCADE")
    op.drop_constraint("uq_audiovisual_id_versao", "sessoes_audiovisuais", type_="unique")
    op.drop_column("tentativas_audiovisuais", "versao_protocolo")
    op.execute(sa.text("DELETE FROM distribuicoes_protocolos WHERE versao='ESTUDO_AUDIOVISUAL_V2'"))
