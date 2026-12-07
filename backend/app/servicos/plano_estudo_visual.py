"""Catálogo e geração do plano audiovisual, ainda sem iniciar uma coleta.

A camada de persistência deverá fornecer a ordem sonora e a rotação das
imagens, salvar o plano retornado e reutilizá-lo nas retomadas.
"""

import random
from dataclasses import dataclass
from itertools import product


CONDICOES_SONORAS = ("SEM_ESTIMULO", "LENTO", "RAPIDO")
CONDICOES_VISUAIS = ("SEM_IMAGEM", "BAIXA", "MEDIA", "ALTA")
TEMPOS_ALVO_MS = (5000, 10000, 15000)


@dataclass(frozen=True)
class ImagemEstudoVisual:
    id_oasis: str
    arquivo: str
    condicao_visual: str


# Fonte: estudo-parte-3/imagens-escolhidas/escolha-das-imagens.md. Preservar IDs e nomes originais.
IMAGENS = (
    ImagemEstudoVisual("I460", "Lake 6.jpg", "BAIXA"),
    ImagemEstudoVisual("I774", "Snow 2.jpg", "BAIXA"),
    ImagemEstudoVisual("I803", "Street 1.jpg", "BAIXA"),
    ImagemEstudoVisual("I112", "Camping 10.jpg", "MEDIA"),
    ImagemEstudoVisual("I124", "Car race 2.jpg", "MEDIA"),
    ImagemEstudoVisual("I618", "Performance 2.jpg", "MEDIA"),
    ImagemEstudoVisual("I704", "Sailing 1.jpg", "ALTA"),
    ImagemEstudoVisual("I662", "Research 1.jpg", "ALTA"),
    ImagemEstudoVisual("I476", "Lightning 3.jpg", "ALTA"),
)


@dataclass(frozen=True)
class PosicaoEstudoVisual:
    ordem: int
    bloco: int
    condicao_sonora: str
    condicao_visual: str
    tempo_alvo_ms: int
    imagem_id: str | None

    def __post_init__(self):
        if not 1 <= self.ordem <= 36 or self.bloco != 1 + (self.ordem - 1) // 12:
            raise ValueError("Ordem e bloco incompatíveis com o plano de 36 tentativas")
        if self.condicao_sonora not in CONDICOES_SONORAS:
            raise ValueError("Condição sonora inválida")
        if self.tempo_alvo_ms not in TEMPOS_ALVO_MS:
            raise ValueError("Tempo-alvo inválido")
        if self.condicao_visual not in CONDICOES_VISUAIS:
            raise ValueError("Condição visual inválida")
        if self.condicao_visual == "SEM_IMAGEM":
            if self.imagem_id is not None:
                raise ValueError("A condição sem imagem não pode receber uma fotografia")
        elif not any(
            imagem.id_oasis == self.imagem_id
            and imagem.condicao_visual == self.condicao_visual
            for imagem in IMAGENS
        ):
            raise ValueError("A imagem não pertence à condição visual informada")


def _ordenar_bloco(combinacoes: list, sorteador: random.Random) -> list:
    """Busca uma ordem válida sem relaxar as restrições quando há conflito."""
    def buscar(restantes, escolhidas):
        if not restantes:
            return escolhidas
        candidatas = list(restantes)
        sorteador.shuffle(candidatas)
        for candidata in candidatas:
            if len(escolhidas) >= 2 and any(
                candidata[campo] == escolhidas[-1][campo] == escolhidas[-2][campo]
                for campo in (0, 1)
            ):
                continue
            resultado = buscar(
                [item for item in restantes if item != candidata],
                escolhidas + [candidata],
            )
            if resultado is not None:
                return resultado
        return None

    resultado = buscar(combinacoes, [])
    if resultado is None:
        raise ValueError("Não foi possível ordenar o bloco respeitando as restrições")
    return resultado


def gerar_plano_visual(
    *,
    ordem_sonora: tuple[str, str, str],
    rotacao_imagens: int,
    sorteador: random.Random | None = None,
) -> tuple[PosicaoEstudoVisual, ...]:
    """Gera três blocos de 12 sem escolher a alocação entre participantes.

    Cada imagem aparece uma vez com cada som e uma vez com cada alvo.
    A rotação (0–2) muda a associação entre foto e combinação som/alvo.
    A ordem sonora e a rotação devem ser alocadas pela camada de sessões;
    esta função não deve ser chamada novamente ao retomar uma sessão.
    """
    if len(ordem_sonora) != 3 or set(ordem_sonora) != set(CONDICOES_SONORAS):
        raise ValueError("A ordem sonora deve conter as três condições, sem repetição")
    if type(rotacao_imagens) is not int or rotacao_imagens not in (0, 1, 2):
        raise ValueError("Rotação de imagens deve ser 0, 1 ou 2")
    sorteador = sorteador if sorteador is not None else random.SystemRandom()
    plano = []
    for bloco, som in enumerate(ordem_sonora, 1):
        indice_som = CONDICOES_SONORAS.index(som)
        combinacoes = []
        for visual, tempo in product(CONDICOES_VISUAIS, TEMPOS_ALVO_MS):
            imagem_id = None
            if visual != "SEM_IMAGEM":
                grupo = [imagem for imagem in IMAGENS if imagem.condicao_visual == visual]
                indice = (indice_som + TEMPOS_ALVO_MS.index(tempo) + rotacao_imagens) % 3
                imagem_id = grupo[indice].id_oasis
            combinacoes.append((visual, tempo, imagem_id))
        for visual, tempo, imagem_id in _ordenar_bloco(combinacoes, sorteador):
            plano.append(PosicaoEstudoVisual(
                ordem=len(plano) + 1,
                bloco=bloco,
                condicao_sonora=som,
                condicao_visual=visual,
                tempo_alvo_ms=tempo,
                imagem_id=imagem_id,
            ))
    return tuple(plano)
