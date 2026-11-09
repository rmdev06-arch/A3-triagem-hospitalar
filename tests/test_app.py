"""Percursos reais do Streamlit via AppTest, com banco isolado por teste."""

import os
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


class TestApp(unittest.TestCase):
    def setUp(self):
        self.temporario = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporario.cleanup)
        self.ambiente = patch.dict(os.environ, {"A3_DATA_DIR": self.temporario.name})
        self.ambiente.start()
        self.addCleanup(self.ambiente.stop)
        self.app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),
                                    default_timeout=30).run()
        self.sem_erros()

    def elemento(self, tipo, label):
        return next(e for e in getattr(self.app, tipo) if e.label == label)

    def sem_erros(self):
        self.assertEqual(len(self.app.exception), 0, str(self.app.exception))

    def clicar(self, label):
        self.elemento("button", label).click().run()
        self.sem_erros()

    def navegar(self, tela):
        self.clicar(tela)

    def cenario(self, nome):
        self.elemento("selectbox", "Cenário").set_value(nome).run()
        self.clicar("Preparar cenário em nova base")

    def consultar(self, sql):
        caminho = Path(self.temporario.name) / f"demo-{self.app.session_state['demo_token']}.db"
        with closing(sqlite3.connect(caminho)) as conexao:
            return conexao.execute(sql).fetchall()

    def test_cadastro_chamada_inicio_fim_e_exportacao(self):
        self.navegar("Cadastro e risco")
        self.clicar("Iniciar cadastro regular")
        self.elemento("text_input", "Nome fictício").set_value("Ana fictícia")
        self.elemento("text_input", "Profissional responsável").set_value("Enf. teste")
        self.elemento("text_input", "Principal sintoma ou motivo da procura").set_value("Exemplo fictício")
        self.elemento("checkbox", "Avaliação humana e pulseira de identificação confirmadas").check()
        self.clicar("Cadastrar e inserir na fila")
        self.navegar("Fila de espera")
        self.clicar("Chamar próximo paciente")
        self.clicar("Compareceu: iniciar atendimento")
        self.clicar("Finalizar atendimento")
        self.elemento("text_area", "Descrição da finalização").set_value("Paciente consultado, atestado e laudo entregues")
        self.clicar("Confirmar finalização")
        self.assertEqual(self.consultar("SELECT estado FROM pacientes"), [("CONCLUIDO",)])
        self.assertEqual(self.consultar("SELECT json_extract(detalhe, '$.observacao') FROM eventos "
                                        "WHERE tipo='FIM_ATENDIMENTO'"),
                         [("Paciente consultado, atestado e laudo entregues",)])
        self.navegar("Histórico e SQL")
        self.assertEqual(len(self.app.get("download_button")), 1)
        self.assertEqual(self.consultar("SELECT count(*) FROM eventos"), [(4,)])

    def test_justica_ao_vivo(self):
        self.cenario("Justiça sob fluxo P3")
        for _ in range(4):
            self.clicar("Executar um atendimento simulado")
        ordem = self.consultar("SELECT paciente_id FROM eventos WHERE tipo='CHAMADA' ORDER BY id")
        self.assertEqual(ordem, [(2,), (3,), (4,), (1,)])
        self.assertEqual(self.consultar("SELECT prioridade FROM pacientes WHERE id=1"), [(5,)])

    def test_ausencia_rechamada(self):
        self.cenario("Ausência e rechamada")
        self.navegar("Atendimentos")
        self.clicar("Registrar ausência")
        self.navegar("Fila de espera")
        self.clicar("Chamar próximo paciente")
        self.assertEqual(self.consultar("SELECT chamadas FROM pacientes"), [(1,)])
        self.clicar("Avançar relógio")
        self.clicar("Chamar próximo paciente")
        self.clicar("Registrar ausência")
        self.assertEqual(self.consultar("SELECT estado, chamadas, ausencias FROM pacientes"),
                         [("AUSENTE", 2, 2)])

    def test_finalizacao_exige_descricao(self):
        self.cenario("Prioridades e emergência")
        self.navegar("Atendimentos")
        self.clicar("Finalizar atendimento")
        self.clicar("Confirmar finalização")
        self.assertGreater(len(self.app.error), 0)
        self.assertEqual(self.consultar("SELECT estado FROM pacientes WHERE prioridade=1"),
                         [("EM_ATENDIMENTO",)])
        self.assertEqual(self.consultar("SELECT count(*) FROM eventos WHERE tipo='FIM_ATENDIMENTO'"),
                         [(0,)])

    def test_alerta_reavaliacao_emergencia(self):
        self.cenario("SLA e reavaliação")
        self.assertGreater(len(self.app.warning), 0)
        self.navegar("Reavaliação")
        self.elemento("selectbox", "Prioridade após avaliação").set_value(1)
        self.elemento("text_input", "Profissional da reavaliação").set_value("Enf. teste")
        self.elemento("text_area", "Justificativa clínica informada").set_value("Dado fictício de agravamento")
        self.clicar("Registrar reavaliação")
        self.assertEqual(self.consultar("SELECT prioridade, estado FROM pacientes"),
                         [(1, "EM_ATENDIMENTO")])

    def test_estresse_200_pacientes(self):
        self.cenario("Estresse (200 pacientes)")
        self.assertEqual(self.consultar("SELECT count(*) FROM pacientes"), [(200,)])
        self.assertIn("200 de 200 paciente(s)", str([e.value for e in self.app.caption]))

    def test_emergencia_rapida_e_paginas_separadas(self):
        self.navegar("Cadastro e risco")
        self.clicar("Sim, emergência imediata")
        self.elemento("text_input", "Responsável pelo encaminhamento").set_value("Equipe fictícia")
        self.clicar("Encaminhar emergência agora")
        self.assertEqual(self.consultar("SELECT prioridade, estado, nome FROM pacientes"),
                         [(1, "EM_ATENDIMENTO", "Não identificado")])
        self.assertEqual(self.app.session_state["navegacao"], "Atendimentos")
        self.assertTrue(any(b.label == "Finalizar atendimento" for b in self.app.button))
        self.navegar("Fila de espera")
        self.assertFalse(any(b.label == "Finalizar atendimento" for b in self.app.button))

    def test_cancelar_finalizacao_preserva_atendimento(self):
        self.cenario("Prioridades e emergência")
        self.navegar("Atendimentos")
        self.clicar("Finalizar atendimento")
        self.elemento("text_area", "Descrição da finalização").set_value("Rascunho não confirmado")
        self.clicar("Cancelar")
        self.assertEqual(self.consultar("SELECT estado FROM pacientes WHERE prioridade=1"),
                         [("EM_ATENDIMENTO",)])
        self.assertEqual(self.consultar("SELECT count(*) FROM eventos WHERE tipo='FIM_ATENDIMENTO'"),
                         [(0,)])

    def test_link_proposta_prepara_cenario_sem_reiniciar_ao_navegar(self):
        self.app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),
                                    default_timeout=30)
        self.app.query_params["demonstracao"] = "proposta"
        self.app.run()
        self.sem_erros()
        token = self.app.session_state["demo_token"]
        self.assertEqual(self.app.session_state["navegacao"], "Fila de espera")
        self.assertEqual(self.consultar("SELECT count(*) FROM pacientes"), [(6,)])
        self.assertEqual(self.consultar("SELECT prioridade, estado FROM pacientes WHERE prioridade=1"),
                         [(1, "EM_ATENDIMENTO")])
        self.clicar("Chamar próximo paciente")
        self.assertEqual(self.app.session_state["demo_token"], token)
        self.assertEqual(self.consultar("SELECT prioridade FROM pacientes WHERE estado='CHAMADO'"), [(2,)])
        self.assertFalse(any(b.label == "Estudo e apresentação" for b in self.app.button))

    def test_sessao_antiga_redireciona_estudos_para_cadastro(self):
        token = self.app.session_state["demo_token"]
        self.app.session_state["navegacao"] = "Estudo e apresentação"
        self.app.run()
        self.sem_erros()
        self.assertEqual(self.app.session_state["navegacao"], "Cadastro e risco")
        self.assertEqual(self.app.session_state["demo_token"], token)
        self.assertFalse(any(b.label == "Estudo e apresentação" for b in self.app.button))


if __name__ == "__main__":
    unittest.main()
