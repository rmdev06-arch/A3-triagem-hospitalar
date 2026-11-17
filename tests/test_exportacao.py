"""Confere o arquivo que será aberto no Excel, inclusive texto semelhante a fórmula."""

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from openpyxl import load_workbook

from triagem.banco import BancoDados
from triagem.exportacao import exportar_excel
from triagem.modelos import RelogioSimulado
from triagem.servico import ServicoTriagem


class TestExportacao(unittest.TestCase):
    def test_planilha_vazia_e_atendimento_concluido(self):
        with TemporaryDirectory() as pasta:
            banco = BancoDados(Path(pasta) / "teste.db")
            relogio = RelogioSimulado()
            vazio = load_workbook(BytesIO(exportar_excel(banco, relogio.agora())))
            self.assertEqual(vazio.sheetnames, ["Pacientes", "Histórico"])
            self.assertEqual(vazio["Pacientes"].max_row, 1)
            servico = ServicoTriagem(banco, relogio)
            paciente = servico.cadastrar("=1+1", None, 1, "Equipe fictícia")
            relogio.avancar(1)
            servico.finalizar(paciente.id, "Paciente consultado, laudo entregue")
            arquivo = load_workbook(BytesIO(exportar_excel(banco, relogio.agora())))
            aba = arquivo["Pacientes"]
            self.assertEqual(aba["B2"].value, "=1+1")
            self.assertEqual(aba["B2"].data_type, "s")
            self.assertEqual(aba["E2"].value, "Concluído")
            self.assertEqual(aba["L2"].value, "Paciente consultado, laudo entregue")
            self.assertEqual(aba["G2"].value.year, 2026)
            self.assertEqual(aba.freeze_panes, "A2")
            self.assertEqual(arquivo["Histórico"].max_row, 3)
            for planilha in (vazio, arquivo):
                self.assertTrue(planilha.security.lockStructure)
                self.assertTrue(planilha.security.workbookPassword)
                for folha in planilha:
                    self.assertTrue(folha.protection.sheet)
                    self.assertTrue(folha.protection.password)
                    self.assertTrue(folha.protection.insertRows)
                    self.assertTrue(folha.protection.deleteColumns)
                    self.assertTrue(folha.protection.formatCells)
                    self.assertFalse(folha.protection.autoFilter)
                    self.assertTrue(all(c.protection.locked for linha in folha for c in linha))
