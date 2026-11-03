# Fluxogramas e planejamento visual

Quadro editável no Miro: https://miro.com/app/board/uXjVHkZ_DIw=/

## Estado do planejamento — 03/11/2026

O quadro contém um fluxograma integrado da triagem hospitalar e diagramas anteriores preservados. O fluxo integrado contempla:

1. Entrada e verificação de emergência imediata.
2. Encaminhamento imediato quando há emergência, com identificação rápida.
3. Cadastro com identificador único, protocolo de segurança e classificação por profissional habilitado.
4. Prioridades P1 a P5, pulseira de identificação e tempo de referência (SLA).
5. Inclusão na fila, registro SQL, posição e estimativa de espera.
6. Monitoramento de espera conforme a prioridade, alerta de SLA e reavaliação clínica.
7. Atualização da fila se a prioridade clínica mudar; caso contrário, manutenção da prioridade com sinalização de espera prolongada.
8. Seleção por prioridade e ordem de chegada, chamada e registro de comparecimento.
9. Regra de uma nova tentativa de chamada e registro de ausência definitiva.
10. Atendimento, saída da fila, cálculo de espera real, métricas e encerramento.

### Tempos indicados no quadro
- P1: imediato
- P2: 10 minutos
- P3: 60 minutos
- P4: 120 minutos
- P5: 180 minutos

Esses valores reproduzem o quadro atual e ainda precisam de validação com o enunciado e a referência clínica adotada. **Não constituem orientação clínica de uso real.**

## Como versionar
- Exportar o fluxograma do Miro como PDF ou PNG e adicionar uma cópia datada nesta pasta.
- Manter o link do Miro como fonte editável; commits no GitHub não versionam automaticamente as mudanças feitas no Miro.
- Registrar alterações significativas em `docs/diario-de-desenvolvimento.md`.

> Nenhuma exportação foi adicionada ainda. O link não garante acesso a quem não tem permissão no Miro.

## Leitura para implementação — 03/11/2026

Foram lidos os 225 itens do quadro, sem alterar os diagramas existentes. O grupo `Fluxograma geral integrado` orientou a implementação. O arquivo `miro-snapshot-2026-11-03.svg` preserva a representação retornada pela ferramenta de leitura (IDs, textos e conexões); **não é uma exportação gráfica fiel**, nem substitui um PDF/PNG exportado pelo Miro. O registro acima continua correto quanto à ausência dessa exportação gráfica.

O UML e o modelo de dados adicionados ao repositório estão em `docs/arquitetura/`; não substituem nem removem os diagramas do quadro.

