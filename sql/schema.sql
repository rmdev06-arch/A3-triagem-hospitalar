PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS pacientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    idade INTEGER CHECK (idade BETWEEN 0 AND 130 OR idade IS NULL),
    prioridade INTEGER NOT NULL CHECK (prioridade BETWEEN 1 AND 5),
    chegada REAL NOT NULL,
    profissional TEXT NOT NULL,
    protocolo TEXT NOT NULL,
    estado TEXT NOT NULL CHECK (estado IN (
        'AGUARDANDO', 'CHAMADO', 'EM_ATENDIMENTO', 'CONCLUIDO', 'AUSENTE')),
    pulseira INTEGER NOT NULL CHECK (pulseira IN (0, 1)),
    chamadas INTEGER NOT NULL DEFAULT 0 CHECK (chamadas BETWEEN 0 AND 2),
    ausencias INTEGER NOT NULL DEFAULT 0 CHECK (ausencias BETWEEN 0 AND 2),
    elegivel_em REAL NOT NULL DEFAULT 0,
    chamado_em REAL,
    inicio REAL,
    fim REAL,
    prazo_sla REAL NOT NULL,
    reavaliacao_pendente INTEGER NOT NULL DEFAULT 0,
    ultima_reavaliacao REAL,
    ultimo_alerta TEXT NOT NULL DEFAULT '',
    revisao INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS eventos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    paciente_id INTEGER NOT NULL REFERENCES pacientes(id),
    instante REAL NOT NULL,
    tipo TEXT NOT NULL,
    detalhe TEXT NOT NULL,
    fila_antes TEXT NOT NULL,
    fila_depois TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS controle (
    chave TEXT PRIMARY KEY,
    valor INTEGER NOT NULL
);
INSERT OR IGNORE INTO controle VALUES ('regulares_seguidos', 0);

CREATE INDEX IF NOT EXISTS idx_fila ON pacientes(estado, prioridade, chegada, id);
CREATE INDEX IF NOT EXISTS idx_historico ON eventos(paciente_id, id);

-- Proteção contra alterações acidentais dos logs pelo aplicativo.
CREATE TRIGGER IF NOT EXISTS eventos_sem_update
BEFORE UPDATE ON eventos BEGIN
    SELECT RAISE(ABORT, 'Eventos de auditoria não podem ser alterados');
END;
CREATE TRIGGER IF NOT EXISTS eventos_sem_delete
BEFORE DELETE ON eventos BEGIN
    SELECT RAISE(ABORT, 'Eventos de auditoria não podem ser apagados');
END;
