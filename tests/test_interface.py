"""Conteúdo do paciente deve permanecer texto na tabela visual."""

import unittest
from unittest.mock import patch

from triagem.interface import tabela_fila
from triagem.modelos import Paciente


class TestConteudoVisual(unittest.TestCase):
    def test_tabela_escapa_nome_e_sintoma_informados(self):
        p = Paciente(1, '<script>alert("nome")</script>', 30, 3, 100, "Equipe",
                     protocolo={"sintomas": '<img src=x onerror="alert(1)">'})
        linhas = [{"ID": 1, "Posição prevista": 1, "Estimativa (min)": 0,
                   "Critério": "PRIORIDADE_FIFO", "Espera (min)": 1, "SLA": "NO_PRAZO"}]
        with patch("triagem.interface.st.html") as renderizar:
            tabela_fila(linhas, [p], lambda _: "03/11/2026 10:00:00")
        conteudo = renderizar.call_args.args[0]
        self.assertNotIn("<script>", conteudo)
        self.assertNotIn("<img ", conteudo)
        self.assertIn("&lt;script&gt;", conteudo)
        self.assertIn("&lt;img", conteudo)
        self.assertIn("P3", conteudo)
