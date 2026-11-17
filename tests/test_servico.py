import json
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from triagem.banco import BancoDados
from triagem.modelos import PERGUNTAS, RelogioSimulado
from triagem.servico import ServicoTriagem


class TestServico(unittest.TestCase):
    def setUp(self):
        self.temporario = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporario.cleanup)
        self.caminho = Path(self.temporario.name) / "teste.db"
        self.banco = BancoDados(self.caminho)
        self.relogio = RelogioSimulado(100000)
        self.servico = ServicoTriagem(self.banco, self.relogio)

    def cadastrar(self, prioridade=3, nome="Paciente fictício"):
        return self.servico.cadastrar(nome, 25, prioridade, "Enf. exemplo",
                                      {chave: "Não informado" for chave in PERGUNTAS})

    def atender(self):
        p = self.servico.chamar_proximo()
        self.servico.iniciar(p.id)
        self.relogio.avancar(1)
        return self.servico.finalizar(p.id, "Simulação concluída")

    def test_ciclo_auditado_e_metricas(self):
        p = self.cadastrar(2)
        self.relogio.avancar(5)
        self.assertEqual(self.servico.painel()[0]["Posição prevista"], 1)
        final = self.atender()
        self.assertEqual(final.estado, "CONCLUIDO")
        self.assertEqual(final.espera_min(self.relogio.agora()), 5)
        self.assertEqual(self.servico.metricas()["SLA cumprido (%)"], 100)
        eventos = self.banco.historico(p.id)
        self.assertEqual([e["tipo"] for e in eventos],
                         ["ENTRADA_FILA", "CHAMADA", "SAIDA_FILA_INICIO", "FIM_ATENDIMENTO"])
        self.assertEqual(json.loads(eventos[0]["fila_antes"]), [])
        self.assertEqual(json.loads(eventos[0]["fila_depois"])[0]["id"], p.id)
        self.assertEqual(json.loads(eventos[2]["fila_depois"]), [])

    def test_emergencia_imediata_sem_cadastro_completo(self):
        regular = self.cadastrar()
        self.servico.chamar_proximo()
        p = self.servico.cadastrar("", None, 1, "Equipe emergência")
        self.assertEqual(p.nome, "Não identificado")
        self.assertEqual(p.estado, "EM_ATENDIMENTO")
        self.assertEqual(p.inicio, p.chegada)
        self.assertEqual(p.espera_min(p.inicio), 0)
        self.assertEqual(self.servico.obter(regular.id).estado, "CHAMADO")
        self.servico.finalizar(p.id, "Encaminhamento simulado")

    def test_descricao_obrigatoria_e_preservada_na_auditoria(self):
        p = self.cadastrar()
        self.servico.chamar_proximo()
        self.servico.iniciar(p.id)
        for descricao in ["", "   "]:
            with self.assertRaises(ValueError):
                self.servico.finalizar(p.id, descricao)
        self.assertEqual(self.servico.obter(p.id).estado, "EM_ATENDIMENTO")
        descricao = "Paciente consultado, atestado e laudo entregues"
        self.servico.finalizar(p.id, descricao)
        evento = self.banco.historico(p.id)[-1]
        self.assertEqual(json.loads(evento["detalhe"])["observacao"], descricao)

    def test_disponibilidade_e_vaga_ocupada(self):
        self.cadastrar()
        self.cadastrar()
        self.assertIsNone(self.servico.chamar_proximo(False))
        self.assertEqual(len(self.banco.historico()), 2)
        self.servico.chamar_proximo()
        with self.assertRaises(ValueError):
            self.servico.chamar_proximo()

    def test_ausencia_duas_tentativas_e_intervalo(self):
        p = self.cadastrar()
        self.servico.chamar_proximo()
        primeira = self.servico.registrar_ausencia(p.id)
        self.assertEqual(primeira.estado, "AGUARDANDO")
        self.assertIsNone(self.servico.chamar_proximo())
        self.assertIsNone(self.servico.painel()[0]["Posição prevista"])
        self.relogio.avancar(2)
        segunda = self.servico.chamar_proximo()
        self.assertEqual(segunda.chamadas, 2)
        final = self.servico.registrar_ausencia(p.id)
        self.assertEqual(final.estado, "AUSENTE")
        self.assertEqual(final.chegada, p.chegada)
        self.assertIsNone(self.servico.chamar_proximo())
        self.assertEqual(self.servico.metricas()["Ausências definitivas"], 1)

    def test_outros_pacientes_durante_intervalo(self):
        p1 = self.cadastrar(2)
        p2 = self.cadastrar(3)
        self.servico.chamar_proximo()
        self.servico.registrar_ausencia(p1.id)
        self.assertEqual(self.servico.chamar_proximo().id, p2.id)

    def test_alerta_idempotente_escalada_e_reavaliacao(self):
        p = self.cadastrar(2)
        self.relogio.avancar(8)
        self.assertTrue(self.servico.monitorar()[0]["reavaliacao_pendente"])
        self.servico.monitorar()
        self.assertEqual(len(self.banco.historico(p.id)), 2)
        self.relogio.avancar(3)
        self.assertEqual(self.servico.monitorar()[0]["situacao"], "EXCEDIDO")
        self.assertEqual(len(self.banco.historico(p.id)), 3)
        self.servico.reavaliar(p.id, 2, "Enf. exemplo", "Risco mantido")
        self.assertFalse(self.servico.monitorar()[0]["reavaliacao_pendente"])
        self.relogio.avancar(5)
        self.assertTrue(self.servico.monitorar()[0]["reavaliacao_pendente"])

    def test_reavaliacao_preserva_chegada_e_prazo(self):
        p = self.cadastrar(4)
        self.relogio.avancar(10)
        novo = self.servico.reavaliar(p.id, 3, "Enf. outro", "Avaliação humana")
        self.assertEqual(novo.chegada, p.chegada)
        self.assertEqual(novo.prazo_sla, p.chegada + 60 * 60)
        reduzido = self.servico.reavaliar(p.id, 5, "Enf. outro", "Nova avaliação")
        self.assertEqual(reduzido.prazo_sla, novo.prazo_sla)
        self.assertEqual(reduzido.prioridade, 5)

    def test_reavaliacao_p1_encaminha_imediatamente(self):
        p = self.cadastrar(4)
        self.relogio.avancar(1)
        novo = self.servico.reavaliar(p.id, 1, "Enf. exemplo", "Emergência informada")
        self.assertEqual(novo.estado, "EM_ATENDIMENTO")
        self.assertEqual(novo.inicio, self.relogio.agora())
        self.assertEqual(self.servico.painel(), [])

    def test_justica_ativa_com_chegadas_p3(self):
        antigo = self.cadastrar(5)
        self.relogio.avancar(180)
        for _ in range(6):
            self.cadastrar(3)
        for _ in range(3):
            self.assertNotEqual(self.atender().id, antigo.id)
        proximo = self.servico.chamar_proximo()
        self.assertEqual(proximo.id, antigo.id)
        self.assertEqual(proximo.prioridade, 5)
        evento = self.banco.historico(antigo.id)[-1]
        self.assertEqual(json.loads(evento["detalhe"])["motivo"], "COTA_JUSTICA")

    def test_reinicio_recupera_fila_e_contador(self):
        p = self.cadastrar(4)
        nova = ServicoTriagem(BancoDados(self.caminho), self.relogio)
        self.assertEqual(nova.chamar_proximo().id, p.id)
        with nova.banco.conectar() as conexao:
            self.assertEqual(nova.banco.contador(conexao), 1)

    def test_rollback_se_auditoria_falha(self):
        with patch.object(self.banco, "registrar", side_effect=RuntimeError("Falha simulada")):
            with self.assertRaises(RuntimeError):
                self.cadastrar()
        self.assertEqual(self.servico.listar(), [])
        self.assertEqual(self.banco.historico(), [])

    def test_rollback_de_chamada_e_contador(self):
        p = self.cadastrar()
        with patch.object(self.banco, "registrar", side_effect=RuntimeError("Falha simulada")):
            with self.assertRaises(RuntimeError):
                self.servico.chamar_proximo()
        self.assertEqual(self.servico.obter(p.id).estado, "AGUARDANDO")
        with self.banco.conectar() as conexao:
            self.assertEqual(self.banco.contador(conexao), 0)

    def test_sql_exportado_restauravel_e_integridade(self):
        self.cadastrar(nome="D'Ávila; -- fictício")
        self.atender()
        self.cadastrar(1)
        with sqlite3.connect(":memory:") as restaurado:
            restaurado.executescript(self.banco.exportar_sql())
            self.assertEqual(restaurado.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(restaurado.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(restaurado.execute("SELECT count(*) FROM pacientes").fetchone()[0], 2)
            self.assertEqual(restaurado.execute("SELECT count(*) FROM eventos").fetchone()[0], 5)
            with self.assertRaises(sqlite3.IntegrityError):
                restaurado.execute("DELETE FROM eventos")

    def test_transicoes_invalidas_e_entradas(self):
        p = self.cadastrar()
        for operacao in [lambda: self.servico.iniciar(p.id),
                         lambda: self.servico.finalizar(p.id, "Fim"),
                         lambda: self.servico.registrar_ausencia(p.id),
                         lambda: self.servico.obter(999)]:
            with self.assertRaises(ValueError):
                operacao()
        for kwargs in [dict(nome=""), dict(idade=-1), dict(idade=True),
                       dict(profissional=""), dict(prioridade=6), dict(protocolo={})]:
            dados = dict(nome="Teste", idade=30, prioridade=3, profissional="Enf.",
                         protocolo={chave: "Não informado" for chave in PERGUNTAS})
            dados.update(kwargs)
            with self.assertRaises(ValueError):
                self.servico.cadastrar(**dados)

    def test_concorrencia_nao_duplica_chamada(self):
        self.cadastrar()
        self.cadastrar()

        def tentar_chamar(_):
            try:
                return ServicoTriagem(BancoDados(self.caminho), self.relogio).chamar_proximo().id
            except ValueError:
                return None

        with ThreadPoolExecutor(max_workers=2) as executor:
            resultados = list(executor.map(tentar_chamar, range(2)))
        self.assertEqual(sum(r is not None for r in resultados), 1)
        self.assertEqual(sum(e["tipo"] == "CHAMADA" for e in self.banco.historico()), 1)

    def test_estresse_200_pacientes(self):
        for i in range(200):
            self.cadastrar(2 + i % 4)
        fila = self.servico.painel()
        self.assertEqual(len(fila), 200)
        self.assertEqual(len({linha["ID"] for linha in fila}), 200)
        self.assertEqual(fila[0]["Prioridade"], "P2")
        self.assertEqual(len(self.banco.historico()), 200)

    def test_salas_independentes_persistem_e_liberam(self):
        antigo = self.cadastrar(4)
        urgente = self.cadastrar(2)
        self.assertEqual(self.servico.chamar_proximo(sala="Consultório 2").id, urgente.id)
        self.assertEqual(self.servico.chamar_proximo(sala="Consultório 1").id, antigo.id)
        novo = ServicoTriagem(BancoDados(self.caminho), self.relogio)
        self.assertEqual(novo.salas_ocupadas(), {"Consultório 1": antigo.id, "Consultório 2": urgente.id})
        with self.assertRaises(ValueError):
            novo.chamar_proximo(sala="Consultório 2")
        novo.iniciar(urgente.id)
        novo.finalizar(urgente.id, "Atendimento concluído")
        self.assertNotIn("Consultório 2", novo.salas_ocupadas())
        novo.registrar_ausencia(antigo.id)
        self.assertEqual(novo.salas_ocupadas(), {})

    def test_reavaliacao_nao_permite_furar_fila(self):
        p4 = self.cadastrar(4)
        p2 = self.cadastrar(2)
        with self.assertRaises(ValueError):
            self.servico.chamar_proximo(sala="Consultório 2", paciente_id=p4.id)
        self.assertEqual(self.servico.salas_ocupadas(), {})
        self.assertEqual(self.servico.chamar_proximo(sala="Consultório 2", paciente_id=p2.id).id, p2.id)
        self.servico.reavaliar(p2.id, 1, "Equipe", "Agravamento fictício")
        self.assertEqual(self.servico.salas_ocupadas(), {})

    def test_sala_rollback_e_validacao(self):
        self.cadastrar()
        with self.assertRaises(ValueError):
            self.servico.chamar_proximo(sala="Inexistente")
        with patch.object(self.banco, "registrar", side_effect=RuntimeError("Falha simulada")):
            with self.assertRaises(RuntimeError):
                self.servico.chamar_proximo(sala="Consultório 3")
        self.assertEqual(self.servico.salas_ocupadas(), {})
        self.assertEqual(self.servico.listar()[0].estado, "AGUARDANDO")

    def test_estimativa_considera_tres_salas(self):
        for _ in range(4):
            self.cadastrar()
        self.assertEqual([l["Estimativa (min)"] for l in self.servico.painel()], [0, 0, 0, 10])
        for sala in ("Consultório 1", "Consultório 2", "Consultório 3"):
            self.servico.chamar_proximo(sala=sala)
        esperando = next(l for l in self.servico.painel() if l["Estado"] == "AGUARDANDO")
        self.assertEqual(esperando["Estimativa (min)"], 10)


if __name__ == "__main__":
    unittest.main()
