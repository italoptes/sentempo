"""Persistência exclusiva da parte 3, sem converter sessões do Estudo A."""

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint, Integer, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.banco.base import Base


class SessaoAudiovisual(Base):
    __tablename__ = "sessoes_audiovisuais"
    __table_args__ = (
        UniqueConstraint("participante_id", "versao_protocolo", name="uq_audiovisual_participante_versao"),
        UniqueConstraint("id", "versao_protocolo", name="uq_audiovisual_id_versao"),
        CheckConstraint("sequencia BETWEEN 0 AND 5", name="ck_audiovisual_sequencia"),
        CheckConstraint("rotacao_imagens BETWEEN 0 AND 2", name="ck_audiovisual_rotacao"),
        CheckConstraint("bloco_liberado BETWEEN 1 AND 3", name="ck_audiovisual_bloco"),
        CheckConstraint("volume BETWEEN 0.1 AND 1", name="ck_audiovisual_volume"),
        CheckConstraint("dispositivo IN ('COMPUTADOR', 'CELULAR', 'TABLET', 'OUTRO')", name="ck_audiovisual_dispositivo"),
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    participante_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("participantes.id", ondelete="CASCADE"), index=True)
    versao_protocolo: Mapped[str] = mapped_column(String(40), nullable=False)
    sequencia: Mapped[int] = mapped_column(Integer, nullable=False)
    rotacao_imagens: Mapped[int] = mapped_column(Integer, nullable=False)
    bloco_liberado: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    dispositivo: Mapped[str] = mapped_column(String(20), nullable=False)
    usa_fones: Mapped[bool] = mapped_column(Boolean, nullable=False)
    volume: Mapped[Decimal] = mapped_column(Numeric(3, 2), nullable=False)
    consentido_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    concluida_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    estrategia: Mapped[str | None] = mapped_column(String(30))
    comentario: Mapped[str | None] = mapped_column(String(300))
    tentativas: Mapped[list["TentativaAudiovisual"]] = relationship(
        cascade="all, delete-orphan", order_by="TentativaAudiovisual.ordem")
    respostas_blocos: Mapped[list["RespostaBlocoAudiovisual"]] = relationship(
        cascade="all, delete-orphan", order_by="RespostaBlocoAudiovisual.bloco")


class TentativaAudiovisual(Base):
    __tablename__ = "tentativas_audiovisuais"
    __table_args__ = (
        UniqueConstraint("sessao_id", "ordem", name="uq_audiovisual_sessao_ordem"),
        UniqueConstraint("sessao_id", "condicao_sonora", "condicao_visual", "tempo_alvo_ms", name="uq_audiovisual_combinacao"),
        ForeignKeyConstraint(["sessao_id", "versao_protocolo"],
                             ["sessoes_audiovisuais.id", "sessoes_audiovisuais.versao_protocolo"],
                             ondelete="CASCADE", name="fk_audiovisual_tentativa_versao"),
        CheckConstraint(
            "bloco BETWEEN 1 AND 3 AND ("
            "(versao_protocolo = 'ESTUDO_AUDIOVISUAL_V1' AND ordem BETWEEN (bloco - 1) * 12 + 1 AND bloco * 12) OR "
            "(versao_protocolo = 'ESTUDO_AUDIOVISUAL_V2' AND ordem BETWEEN (bloco - 1) * 3 + 1 AND bloco * 3 "
            "AND condicao_visual = 'ALTA' AND imagem_id IS NOT NULL))", name="ck_audiovisual_posicao"),
        CheckConstraint("tempo_alvo_ms IN (5000, 10000, 15000)", name="ck_audiovisual_tempo"),
        CheckConstraint("condicao_sonora IN ('SEM_ESTIMULO', 'LENTO', 'RAPIDO')", name="ck_audiovisual_som"),
        CheckConstraint(
            "(condicao_visual = 'SEM_IMAGEM' AND imagem_id IS NULL) OR "
            "(imagem_id IS NOT NULL AND ((condicao_visual = 'BAIXA' AND imagem_id IN ('I460', 'I774', 'I803')) OR "
            "(condicao_visual = 'MEDIA' AND imagem_id IN ('I112', 'I124', 'I618')) OR "
            "(condicao_visual = 'ALTA' AND imagem_id IN ('I704', 'I662', 'I476'))))",
            name="ck_audiovisual_imagem",
        ),
        CheckConstraint("confianca IS NULL OR confianca BETWEEN 1 AND 7", name="ck_audiovisual_confianca"),
        CheckConstraint(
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
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    sessao_id: Mapped[uuid.UUID] = mapped_column(index=True)
    versao_protocolo: Mapped[str] = mapped_column(String(40), nullable=False, default="ESTUDO_AUDIOVISUAL_V2")
    ordem: Mapped[int] = mapped_column(Integer, nullable=False)
    bloco: Mapped[int] = mapped_column(Integer, nullable=False)
    condicao_sonora: Mapped[str] = mapped_column(String(20), nullable=False)
    condicao_visual: Mapped[str] = mapped_column(String(20), nullable=False)
    tempo_alvo_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    imagem_id: Mapped[str | None] = mapped_column(String(8))
    resultado_ms: Mapped[Decimal | None] = mapped_column(Numeric(18, 3))
    erro_ms: Mapped[Decimal | None] = mapped_column(Numeric(18, 3))
    erro_absoluto_ms: Mapped[Decimal | None] = mapped_column(Numeric(18, 3))
    erro_relativo_percentual: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    erro_absoluto_relativo_percentual: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    concluida_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    confianca: Mapped[int | None] = mapped_column(Integer)
    respondida_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class RespostaBlocoAudiovisual(Base):
    __tablename__ = "respostas_blocos_audiovisuais"
    __table_args__ = (
        UniqueConstraint("sessao_id", "bloco", name="uq_audiovisual_resposta_bloco"),
        CheckConstraint("bloco BETWEEN 1 AND 3", name="ck_audiovisual_resposta_bloco"),
        CheckConstraint("agradabilidade IS NULL OR agradabilidade BETWEEN 1 AND 7", name="ck_audiovisual_agradabilidade"),
        CheckConstraint("ansiedade IS NULL OR ansiedade BETWEEN 1 AND 7", name="ck_audiovisual_ansiedade"),
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    sessao_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("sessoes_audiovisuais.id", ondelete="CASCADE"), nullable=False)
    bloco: Mapped[int] = mapped_column(Integer, nullable=False)
    agradabilidade: Mapped[int | None] = mapped_column(Integer)
    ansiedade: Mapped[int | None] = mapped_column(Integer)
    respondida_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
