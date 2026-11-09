# Entrega para o grupo

Este repositório reúne a versão preparada para a apresentação de 10/11 e para a entrega final de 24/11/2026.

## Duas formas de acessar

1. **Pelo GitHub privado.** O responsável pelo repositório precisa adicionar cada colega em **Settings → Collaborators → Add people**. Cada pessoa aceita o convite com sua própria conta GitHub e então pode abrir o repositório, os commits e toda a documentação.
2. **Pelo pacote ZIP.** Use o arquivo `A3-Triagem-Hospitalar-Grupo-2026-11-09.zip`. Ele contém o código, documentos, fluxogramas, exemplo SQL e scripts de abertura. Extraia todo o conteúdo antes de executar.

## Ordem recomendada de leitura

1. `README.md` explica como instalar e executar.
2. `docs/defesa-oral.md` explica a arquitetura, o código e as perguntas de arguição.
3. `docs/demonstracao-proposta.md` orienta a conversa com o professor em 10/11.
4. `docs/roteiro-apresentacao.md` orienta a apresentação de 24/11.
5. `docs/algoritmos.md`, `docs/arquitetura/classes.md` e `docs/dicionario.md` apoiam o estudo técnico.
6. `output/fluxograma/fluxograma-completo.png` é a imagem do fluxo integrado. O quadro editável está no Miro.

## Como abrir no Windows

Com Python instalado, na pasta extraída:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Depois, abra `Iniciar-demonstracao.cmd`. A demonstração abre em `http://localhost:8501/?demonstracao=proposta`.

Para estudar os materiais sem exibi-los na interface de apresentação, abra `Iniciar-estudos.cmd`. O ambiente de estudo usa `http://localhost:8502/`.

## Antes de apresentar

- Executar `.venv\Scripts\python.exe -m unittest discover -v`.
- Abrir o Miro, o código e a demonstração em abas separadas.
- Usar somente dados fictícios.
- Cada integrante precisa explicar pelo menos um percurso completo, uma regra de fila, uma transação SQL e um teste.

## Limites conhecidos

É um simulador acadêmico local. O endereço localhost só funciona no computador que executa o Streamlit. O repositório privado exige convite individual aos colaboradores.
