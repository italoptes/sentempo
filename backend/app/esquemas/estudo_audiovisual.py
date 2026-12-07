import uuid
from typing import Literal

from pydantic import BaseModel

from app.esquemas.estudo import SessaoResposta


class PosicaoAudiovisualResposta(BaseModel):
    id: uuid.UUID
    ordem: int
    bloco: int
    condicao_sonora: Literal["SEM_ESTIMULO", "LENTO", "RAPIDO"]
    condicao_visual: Literal["SEM_IMAGEM", "BAIXA", "MEDIA", "ALTA"]
    tempo_alvo_ms: int
    imagem_id: str | None
    concluida: bool
    confianca: int | None = None
    questionario_respondido: bool = False
    resultado_ms: float | None = None
    erro_ms: float | None = None
    erro_absoluto_ms: float | None = None
    erro_relativo_percentual: float | None = None
    erro_absoluto_relativo_percentual: float | None = None


class SessaoAudiovisualResposta(SessaoResposta):
    arquivada: bool = False
    rotacao_imagens: int
    proxima: PosicaoAudiovisualResposta | None
    tentativas: list[PosicaoAudiovisualResposta]
