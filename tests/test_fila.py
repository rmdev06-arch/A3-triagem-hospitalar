import unittest
from dataclasses import replace

from triagem.fila import FilaPrioridade
from triagem.modelos import Configuracao, Paciente, RelogioSimulado, validar_prioridade


def paciente(id=1, prioridade=3, chegada=0):
    sla = {1: 0, 2: 10, 3: 60, 4: 120, 5: 180}[prioridade]
    return Paciente(id, f"Paciente {id}", 30, prioridade, chegada, "Enf. teste",
                    prazo_sla=chegada + sla * 60)


class TestFila(unittest.TestCase):
    def setUp(self):
        self.fila = FilaPrioridade(Configuracao())

    def test_prioridade_chegada_e_id(self):
        ps = [paciente(4, 4), paciente(3, 3, 10), paciente(2, 3), paciente(1, 3)]
        self.assertEqual([p.id for p, _ in self.fila.ordem_prevista(ps, 20, 0)],
                         [1, 2, 3, 4])

    def test_vazia_e_inelegiveis(self):
        ps = [replace(paciente(), estado="CHAMADO"),
              replace(paciente(2), elegivel_em=100)]
        self.assertEqual(self.fila.selecionar(ps, 50, 0), (None, "SEM_ELEGIVEL"))

    def test_cota_atende_p5_antigo_sem_mudar_risco(self):
        antigo = paciente(1, 5)
        recentes = [paciente(i, 3, 10800) for i in range(2, 10)]
        ordem = self.fila.ordem_prevista([antigo] + recentes, 10800, 0)
        self.assertEqual([p.id for p, _ in ordem[:4]], [2, 3, 4, 1])
        self.assertEqual(ordem[3][1], "COTA_JUSTICA")
        self.assertEqual(antigo.prioridade, 5)

    def test_p2_e_p3_em_risco_sao_protegidos(self):
        antigo = paciente(1, 5)
        for protegido in [paciente(2, 2, 10800), paciente(3, 3, 7900)]:
            p, motivo = self.fila.selecionar([antigo, protegido], 10800, 3)
            self.assertEqual(p.id, protegido.id)
            self.assertEqual(motivo, "PRIORIDADE_FIFO")

    def test_justica_escolhe_mais_antigo(self):
        ps = [paciente(1, 4, 100), paciente(2, 5, 0), paciente(3, 3, 10800)]
        self.assertEqual(self.fila.selecionar(ps, 10800, 3)[0].id, 2)

    def test_limites_sla(self):
        p = paciente(prioridade=2)
        self.assertEqual(p.situacao_sla(479), "NO_PRAZO")
        self.assertEqual(p.situacao_sla(480), "EM_RISCO")
        self.assertEqual(p.situacao_sla(600), "EM_RISCO")
        self.assertEqual(p.situacao_sla(601), "EXCEDIDO")
        p.inicio = 600
        self.assertEqual(p.situacao_sla(900), "NO_PRAZO")
        self.assertEqual(p.espera_min(900), 10)

    def test_validacoes(self):
        for valor in [0, 6, True, 2.0, "P1"]:
            with self.assertRaises(ValueError):
                validar_prioridade(valor)
        for kwargs in [{"cota_regular": 0}, {"limiar_alerta": 1},
                       {"intervalo_rechamada_min": float("nan")}]:
            with self.assertRaises(ValueError):
                Configuracao(**kwargs)
        relogio = RelogioSimulado(0)
        relogio.avancar(2)
        self.assertEqual(relogio.agora(), 120)
        with self.assertRaises(ValueError):
            relogio.avancar(-1)


if __name__ == "__main__":
    unittest.main()
