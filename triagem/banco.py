"""SQLite: estado e auditoria na mesma transação, sem ORM."""

import json
import sqlite3
from contextlib import contextmanager
from dataclasses import asdict
from pathlib import Path

from triagem.modelos import Paciente


class BancoDados:
    def __init__(self, caminho: str | Path):
        self.caminho = str(caminho)
        Path(caminho).parent.mkdir(parents=True, exist_ok=True)
        with self.conectar() as conexao:
            schema = Path(__file__).resolve().parents[1] / "sql" / "schema.sql"
            conexao.executescript(schema.read_text(encoding="utf-8"))

    @contextmanager
    def conectar(self):
        conexao = sqlite3.connect(self.caminho, timeout=10)
        conexao.row_factory = sqlite3.Row
        conexao.execute("PRAGMA foreign_keys = ON")
        try:
            yield conexao
        finally:
            conexao.close()

    @contextmanager
    def transacao(self):
        with self.conectar() as conexao:
            try:
                # Serializa operações de escrita, inclusive entre sessões Streamlit.
                conexao.execute("BEGIN IMMEDIATE")
                yield conexao
                conexao.commit()
            except Exception:
                conexao.rollback()
                raise

    def converter(self, linha) -> Paciente:
        dados = dict(linha)
        dados["protocolo"] = json.loads(dados["protocolo"])
        dados["pulseira"] = bool(dados["pulseira"])
        dados["reavaliacao_pendente"] = bool(dados["reavaliacao_pendente"])
        return Paciente(**dados)

    def obter(self, conexao, paciente_id: int) -> Paciente:
        linha = conexao.execute("SELECT * FROM pacientes WHERE id = ?",
                                (paciente_id,)).fetchone()
        if linha is None:
            raise ValueError("Paciente não encontrado.")
        return self.converter(linha)

    def listar(self, conexao) -> list[Paciente]:
        return [self.converter(linha) for linha in conexao.execute(
            "SELECT * FROM pacientes ORDER BY chegada, id")]

    def salvar(self, conexao, paciente: Paciente) -> None:
        dados = asdict(paciente)
        dados.pop("id")
        dados["protocolo"] = json.dumps(dados["protocolo"], ensure_ascii=False)
        colunas = list(dados)
        valores = list(dados.values())
        # Nomes de colunas vêm da classe, nunca da entrada do usuário.
        if paciente.id == 0:
            marcadores = ", ".join("?" for _ in colunas)
            cursor = conexao.execute(
                f"INSERT INTO pacientes ({', '.join(colunas)}) VALUES ({marcadores})",
                valores)
            paciente.id = cursor.lastrowid
        else:
            atribuicoes = ", ".join(f"{coluna} = ?" for coluna in colunas)
            conexao.execute(f"UPDATE pacientes SET {atribuicoes} WHERE id = ?",
                            valores + [paciente.id])

    def retrato_fila(self, conexao) -> str:
        linhas = conexao.execute(
            "SELECT id, prioridade, chegada, estado, elegivel_em FROM pacientes "
            "WHERE estado IN ('AGUARDANDO', 'CHAMADO') "
            "ORDER BY prioridade, chegada, id")
        return json.dumps([dict(linha) for linha in linhas], ensure_ascii=False)

    def registrar(self, conexao, paciente: Paciente, instante: float,
                  tipo: str, detalhe: dict, antes: str) -> None:
        conexao.execute(
            "INSERT INTO eventos (paciente_id, instante, tipo, detalhe, "
            "fila_antes, fila_depois) VALUES (?, ?, ?, ?, ?, ?)",
            (paciente.id, instante, tipo, json.dumps(detalhe, ensure_ascii=False),
             antes, self.retrato_fila(conexao)))

    def contador(self, conexao) -> int:
        return conexao.execute(
            "SELECT valor FROM controle WHERE chave = 'regulares_seguidos'"
        ).fetchone()[0]

    def salas_ocupadas(self, conexao) -> dict[str, int]:
        """A última chamada informa a sala; encerrar ou ausentar libera a vaga."""
        ocupadas = {}
        for paciente in self.listar(conexao):
            if paciente.prioridade == 1 or paciente.estado not in ("CHAMADO", "EM_ATENDIMENTO"):
                continue
            evento = conexao.execute(
                "SELECT detalhe FROM eventos WHERE paciente_id = ? AND tipo = 'CHAMADA' "
                "ORDER BY id DESC LIMIT 1", (paciente.id,)).fetchone()
            detalhe = json.loads(evento[0]) if evento else {}
            # Registros anteriores usavam uma única vaga, equivalente ao consultório 1.
            sala = detalhe.get("sala", "Consultório 1")
            ocupadas[sala] = paciente.id
        return ocupadas

    def definir_contador(self, conexao, valor: int) -> None:
        conexao.execute("UPDATE controle SET valor = ? "
                        "WHERE chave = 'regulares_seguidos'", (valor,))

    def historico(self, paciente_id: int | None = None) -> list[dict]:
        with self.conectar() as conexao:
            if paciente_id is None:
                linhas = conexao.execute("SELECT * FROM eventos ORDER BY id")
            else:
                linhas = conexao.execute("SELECT * FROM eventos WHERE paciente_id = ? "
                                        "ORDER BY id", (paciente_id,))
            return [dict(linha) for linha in linhas]

    def exportar_sql(self) -> str:
        with self.conectar() as conexao:
            # Uma fotografia consistente, mesmo havendo outra sessão aberta.
            conexao.execute("BEGIN")
            return "-- Dados fictícios do simulador A3. Restaurar em banco vazio.\n" + (
                "\n".join(conexao.iterdump())) + "\n"
