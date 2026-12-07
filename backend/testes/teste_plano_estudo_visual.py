"""Regras experimentais independentes do banco e das rotas existentes."""

import random
import unittest
from collections import Counter
from dataclasses import replace
from itertools import permutations, product
from pathlib import Path

from app.servicos.plano_estudo_visual import (
    CONDICOES_SONORAS,
    CONDICOES_VISUAIS,
    IMAGENS,
    TEMPOS_ALVO_MS,
    gerar_plano_visual,
)


class TestePlanoEstudoVisual(unittest.TestCase):
    def gerar(self, ordem=CONDICOES_SONORAS, rotacao=0, semente=0):
        return gerar_plano_visual(
            ordem_sonora=ordem,
            rotacao_imagens=rotacao,
            sorteador=random.Random(semente),
        )

    def test_matriz_completa_blocos_e_imagens_equilibradas(self):
        for ordem in permutations(CONDICOES_SONORAS):
            for rotacao in range(3):
                with self.subTest(ordem=ordem, rotacao=rotacao):
                    plano = self.gerar(ordem, rotacao)
                    self.assertEqual([p.ordem for p in plano], list(range(1, 37)))
                    self.assertEqual(
                        Counter((p.condicao_sonora, p.condicao_visual, p.tempo_alvo_ms) for p in plano),
                        Counter(product(CONDICOES_SONORAS, CONDICOES_VISUAIS, TEMPOS_ALVO_MS)),
                    )
                    for bloco, som in enumerate(ordem, 1):
                        itens = [p for p in plano if p.bloco == bloco]
                        self.assertEqual(len(itens), 12)
                        self.assertEqual({p.condicao_sonora for p in itens}, {som})
                    for imagem in IMAGENS:
                        itens = [p for p in plano if p.imagem_id == imagem.id_oasis]
                        self.assertEqual(len(itens), 3)
                        self.assertEqual({p.condicao_sonora for p in itens}, set(CONDICOES_SONORAS))
                        self.assertEqual({p.tempo_alvo_ms for p in itens}, set(TEMPOS_ALVO_MS))
                    self.assertEqual(sum(p.imagem_id is None for p in plano), 9)

    def test_nunca_ha_tres_categorias_ou_tempos_iguais_seguidos_no_bloco(self):
        for semente in range(200):
            plano = self.gerar(semente=semente)
            for a, b, c in zip(plano, plano[1:], plano[2:]):
                if a.bloco == c.bloco:
                    self.assertFalse(a.condicao_visual == b.condicao_visual == c.condicao_visual)
                    self.assertFalse(a.tempo_alvo_ms == b.tempo_alvo_ms == c.tempo_alvo_ms)

    def test_rotacoes_alternam_as_tres_imagens_de_cada_combinacao(self):
        planos = [self.gerar(rotacao=r) for r in range(3)]
        for som, visual, tempo in product(CONDICOES_SONORAS, CONDICOES_VISUAIS[1:], TEMPOS_ALVO_MS):
            ids = {
                next(p.imagem_id for p in plano if
                     (p.condicao_sonora, p.condicao_visual, p.tempo_alvo_ms) == (som, visual, tempo))
                for plano in planos
            }
            self.assertEqual(ids, {i.id_oasis for i in IMAGENS if i.condicao_visual == visual})

    def test_imagens_escolhidas_existem_e_ids_sao_unicos(self):
        pasta = Path(__file__).resolve().parents[2] / "estudo-parte-3" / "imagens-escolhidas"
        self.assertEqual(len({i.id_oasis for i in IMAGENS}), 9)
        for imagem in IMAGENS:
            self.assertTrue((pasta / imagem.arquivo).is_file(), imagem.arquivo)

    def test_ordem_e_rotacao_invalidas_sao_rejeitadas(self):
        for ordem in [("LENTO",) * 3, (), ("LENTO", "RAPIDO", "OUTRO")]:
            with self.assertRaises(ValueError):
                self.gerar(ordem=ordem)
        for rotacao in [-1, 3, True, 1.0]:
            with self.assertRaises(ValueError):
                self.gerar(rotacao=rotacao)

    def test_rejeita_imagem_ausente_desconhecida_ou_de_outra_categoria(self):
        plano = self.gerar()
        sem_imagem = next(p for p in plano if p.condicao_visual == "SEM_IMAGEM")
        baixa = next(p for p in plano if p.condicao_visual == "BAIXA")
        for original, imagem_id in [(sem_imagem, "I460"), (baixa, None), (baixa, "I476"), (baixa, "I999")]:
            with self.assertRaises(ValueError):
                replace(original, imagem_id=imagem_id)

    def test_sorteio_muda_ordem_sem_mutar_plano_anterior(self):
        primeiro = self.gerar(semente=1)
        copia = tuple(primeiro)
        segundo = self.gerar(semente=2)
        self.assertNotEqual(primeiro, segundo)
        self.assertEqual(primeiro, copia)


if __name__ == "__main__":
    unittest.main()
