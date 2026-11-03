# Exemplos de execução

## Interface

Após instalar as dependências, execute:

```powershell
.venv\Scripts\python.exe -m streamlit run app.py
```

Abra o endereço mostrado no terminal. A barra lateral prepara cenários em novas bases fictícias. Em Fila de espera, o painel acompanha o relógio a cada cinco segundos. Em Demonstração ele avança pelos controles. Para concluir manualmente, abra Atendimentos, confirme a presença, clique em Finalizar atendimento, preencha a descrição e confirme. Em Histórico e SQL, selecione o paciente para ler o texto completo.

## Demonstração reproduzível sem navegador

```powershell
.venv\Scripts\python.exe -m exemplos.demonstracao --saida output/sql/logs.sql
```

Saída esperada, desconsiderando a forma da barra no caminho:

```json
{
  "ordem_atendida": [2, 3, 4, 1],
  "metricas": {
    "Cadastrados": 7,
    "Na fila": 3,
    "Concluídos": 4,
    "Ausências definitivas": 0,
    "Espera média (min)": 46.5,
    "SLA cumprido (%)": 75.0
  },
  "sql": "output/sql/logs.sql"
}
```

O código deste exemplo cria um banco temporário, usa os mesmos serviço e cenários da interface e exporta dados fictícios. O arquivo de exemplo entregue foi gerado por esse comando; não foi montado manualmente.

## Restaurar e verificar o SQL

O banco de destino deve ser vazio. O script abaixo usa memória e não sobrescreve arquivo algum:

```powershell
.venv\Scripts\python.exe -c "import sqlite3; from pathlib import Path; c=sqlite3.connect(':memory:'); c.executescript(Path('output/sql/logs.sql').read_text(encoding='utf-8')); print(c.execute('PRAGMA integrity_check').fetchone()); print(c.execute('PRAGMA foreign_key_check').fetchall()); print(c.execute('SELECT count(*) FROM eventos').fetchone())"
```

Resultado esperado: `('ok',)`, `[]`, `(21,)`.

Consultas para explicar a auditoria em um editor SQLite:

```sql
SELECT id, nome, prioridade, estado FROM pacientes ORDER BY id;

SELECT paciente_id, instante, detalhe
FROM eventos WHERE tipo = 'CHAMADA' ORDER BY id;

SELECT tipo, fila_antes, fila_depois
FROM eventos WHERE tipo IN ('ENTRADA_FILA', 'SAIDA_FILA_INICIO');
```

As chamadas devem mostrar IDs 2,3,4,1; o detalhe da última identifica COTA_JUSTICA. O paciente 1 deve continuar com prioridade 5.

## Ausência

1. Prepare `Ausência e rechamada`; a primeira chamada já está registrada.
2. Registre a ausência. Chamar imediatamente não encontra esse paciente elegível.
3. Avance dois minutos, chame novamente e registre ausência.
4. Confira `AUSENTE`, duas chamadas e duas ausências no histórico.

## Reavaliação e emergência

1. Prepare `SLA e reavaliação`: P2 já esperou 8 min e está em risco.
2. Avance três minutos: o SLA fica excedido.
3. Registre avaliação humana com prioridade mantida ou nova prioridade e justificativa.
4. Se escolher P1, o estado passa imediatamente a EM_ATENDIMENTO. A chegada original e os eventos anteriores continuam salvos.

## Reinício e dados

Em Operação local, cadastrar e reiniciar o Streamlit recupera os dados de `data/triagem.db`. A demonstração guarda a referência da base e o relógio em Session State; perder a sessão exige preparar novamente o cenário. As bases antigas permanecem em `data/`, ignorada pelo Git.
