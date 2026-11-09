# A3 — Sistema de Triagem Hospitalar

Simulador acadêmico em **Python, orientação a objetos, Streamlit e SQLite**. Apresentação em **24/11/2026**.

> Simulador acadêmico com 36 testes automatizados. Use somente dados fictícios.

## Atualização da interface — 03/11/2026

A tela inicial é **Cadastro e risco**. O botão vermelho abre a identificação rápida para P1. O cadastro regular abre o protocolo completo. As cinco pulseiras fotografadas identificam as prioridades e os prazos. **Menu** reabre a navegação quando a lateral está fechada.

**Fila de espera** reúne previsão de chamada e alertas. A chamada leva a **Atendimentos**, onde a equipe confirma presença ou ausência. Para concluir, escreva a descrição e confirme. Em **Histórico e SQL**, leia o texto salvo e baixe a auditoria.

## Executar no Windows

Ambiente validado: Python 3.14.7 e Streamlit 1.66.1. Utilize preferencialmente a mesma versão de Python para reproduzir os testes.

```powershell
git clone https://github.com/rmdev06-arch/A3-triagem-hospitalar.git
cd A3-triagem-hospitalar
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

Abra o endereço indicado, normalmente [localhost:8501](http://localhost:8501). Não é preciso ativar o ambiente com esses caminhos. Se necessário, substitua `python` por `py` na criação do ambiente. No Linux/macOS, use `.venv/bin/python` no lugar de `.venv\Scripts\python.exe`.

## Como demonstrar

O aplicativo de apresentação tem cinco telas operacionais. Os roteiros e as explicações ficam no aplicativo de estudos do grupo, executado separadamente.

Para a proposta de **terça-feira, 10/11**, use o [roteiro curto](docs/demonstracao-proposta.md) e o [link com cenário preparado](http://localhost:8501/?demonstracao=proposta). Se o aplicativo estiver desligado, abra `Iniciar-demonstracao.cmd`. O link funciona no computador que está executando o Streamlit. Uma nova sessão prepara seis pacientes fictícios e abre a fila.

1. Escolha **Demonstração**, abra **Controles da demonstração**, selecione um cenário e clique **Preparar cenário em nova base**.
2. Navegue por cadastro, fila, reavaliação e histórico.
3. Em **Justiça sob fluxo P3**, execute quatro atendimentos simulados: ordem **2, 3, 4, 1**, mantendo o paciente 1 em P5.
4. Em **Histórico e SQL**, baixe `logs.sql`, com schema, dados e auditoria executável.

O [roteiro](docs/roteiro-apresentacao.md) orienta os 20 minutos (3+7+10). **Operação local** usa relógio real e `data/triagem.db`. Demonstrações usam bases separadas e relógio controlado; preparar outro cenário não apaga as bases anteriores. Após perder a sessão, prepare novamente o cenário.

## Estudos do grupo

Abra `Iniciar-estudos.cmd` e acesse [localhost:8502](http://localhost:8502/). Também pode executar `python -m streamlit run estudar.py --server.port 8502`. O aplicativo lê os materiais de `docs/`. Durante a apresentação, use a aplicação operacional na porta 8501.

Comece pela [defesa oral e explicação do código](docs/defesa-oral.md), com arquitetura, tecnologias, POO, heap, cota, SLA, SQL, testes, limitações e perguntas de treino. Depois use o guia por módulo e ensaie o roteiro.

## Compartilhar com o grupo

Leia [ENTREGAR-AO-GRUPO.md](ENTREGAR-AO-GRUPO.md). O arquivo `A3-Triagem-Hospitalar-Grupo-2026-11-09.zip`, gerado localmente, reúne o projeto e os materiais para envio direto ao grupo. No GitHub privado, cada colega precisa receber e aceitar um convite de colaborador.

## Funcionalidades

- ID por passagem, pulseira registrada, protocolo de segurança e classificação humana P1–P5.
- P1 com identificação rápida e encaminhamento imediato; fila regular P2–P5.
- Heap por prioridade/chegada/ID e cota administrativa de justiça sem promoção automática do risco.
- SLAs de 0/10/60/120/180 min, alerta aos 80% e reavaliação por profissional.
- Vaga regular única, chamada, comparecimento, início/fim, uma rechamada após 2 min e ausência definitiva.
- Painel a cada 5 s com sessão aberta, espera, posição, estimativa e métricas.
- SQLite transacional, fotografias da fila antes/depois, histórico e SQL restaurável.
- Cenários de emergência, justiça, SLA, ausência e carga com 200 pacientes.

## Regras essenciais

Após três chamadas regulares, a cota pode escolher o P4/P5 mais antigo que atingiu seu prazo, se não houver P2 elegível nem P3 em risco. P1 segue encaminhamento separado. A classificação clínica permanece humana. Sob sobrecarga crítica contínua não há garantia de espera finita para todos; os atrasos ficam registrados.

A posição é previsão do instante atual. A estimativa usa pessoas à frente e duração média, com dez minutos didáticos quando não há amostra. **Estimativa e SLA são diferentes.** Reavaliação e ausência não reiniciam a espera nem ampliam o prazo assumido.

## Testar e gerar exemplo

```powershell
.venv\Scripts\python.exe -m unittest discover -v
.venv\Scripts\python.exe -m exemplos.demonstracao --saida output/sql/logs.sql
```

São 7 testes de domínio/fila, 17 de serviço/SQL, 10 percursos Streamlit AppTest, 1 de representação segura de dados na tabela e 1 de abertura dos materiais de estudo. O exemplo gera ordem 2,3,4,1 e SQL com 21 eventos fictícios. Veja [execução/restauração](docs/exemplos-de-execucao.md) e [evidências](docs/evidencias/validacao.md).

Sem Streamlit, o núcleo pode ser testado com `python -m unittest tests.test_fila tests.test_servico -v`. Se a pasta temporária do Windows estiver restrita, aponte TEMP/TMP para uma pasta gravável.

Para repetir o teste do menu no navegador e o percurso de emergência até o histórico, veja as [instruções de verificação](docs/evidencias/validacao.md). Ele usa Playwright apenas no ambiente de testes.

## Estrutura

| Arquivo/pasta | Responsabilidade |
|---|---|
| app.py | Interface Streamlit |
| triagem/interface.py, assets/, static/ | Componentes visuais, CSS, foto das pulseiras e fonte local |
| triagem/modelos.py | Paciente, configuração, SLA e relógios |
| triagem/fila.py | Heap, FIFO e cota de justiça |
| triagem/banco.py | SQL e transações |
| triagem/servico.py | Casos de uso e transições |
| triagem/cenarios.py | Simulações reproduzíveis |
| sql/schema.sql | Esquema executável |
| output/sql/logs.sql | Exemplo gerado, somente dados fictícios |
| exemplos/ | Demonstração sem navegador |
| tests/ | Domínio, integração e interface |
| docs/ | Relatório, UML, estudos e apresentação |
| data/ | Bases locais ignoradas pelo Git |

## Documentação

- [Enunciado, decisões e pendências](docs/enunciado-e-decisoes.md)
- [Requisitos e rastreabilidade](docs/requisitos.md)
- [Relatório técnico](docs/relatorio-tecnico.md)
- [Arquitetura e modelo SQL](docs/arquitetura/README.md)
- [UML de classes](docs/arquitetura/classes.md)
- [Dicionário de classes, métodos e estruturas](docs/dicionario.md)
- [Algoritmos e complexidade](docs/algoritmos.md)
- [Guia de estudos](docs/guia-de-estudos.md)
- [Exemplos de execução](docs/exemplos-de-execucao.md)
- [Roteiro para 24/11](docs/roteiro-apresentacao.md)
- [Diário de desenvolvimento](docs/diario-de-desenvolvimento.md)
- [Fluxograma integrado e diagramas preservados no Miro](https://miro.com/app/board/uXjVHkZ_DIw=/)

O planejamento original está em `docs/historico/` e nos commits anteriores. O snapshot de leitura do Miro não é uma exportação gráfica fiel; o quadro é a fonte visual editável.

## Pendências do grupo

Preencher nomes e responsabilidades, validar política/tempos com o professor, produzir contribuições próprias e ensaiar a arguição. O enunciado exige GitHub público; o repositório estava privado na consulta inicial de 03/11. Revisar o conteúdo e ajustar a visibilidade antes da entrega. Não foram inventadas autorias ou contribuições dos integrantes.

## Limites

Sem autenticação, diagnóstico automático, integração hospitalar ou monitor permanente com painel fechado. Uma vaga regular, P1 separado e previsão completa O(n²). A auditoria protege contra alterações acidentais; o administrador do arquivo pode modificá-lo. Escolhas didáticas e limites estão no relatório.

