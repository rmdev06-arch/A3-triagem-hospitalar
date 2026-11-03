"""Gera uma demonstração auditada sem abrir navegador."""

import argparse
import json
import tempfile
from pathlib import Path

from triagem.banco import BancoDados
from triagem.cenarios import atender_simulado, carregar_cenario
from triagem.modelos import RelogioSimulado
from triagem.servico import ServicoTriagem


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", default="output/sql/logs.sql")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temporario:
        servico = ServicoTriagem(BancoDados(Path(temporario) / "demo.db"), RelogioSimulado())
        carregar_cenario(servico, "Justiça sob fluxo P3")
        ordem = []
        for _ in range(4):
            ordem.append(atender_simulado(servico).id)
        destino = Path(args.saida)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(servico.banco.exportar_sql(), encoding="utf-8")
        print(json.dumps({"ordem_atendida": ordem, "metricas": servico.metricas(),
                          "sql": str(destino)}, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
