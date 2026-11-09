# Segurança e privacidade

Acesso privado por padrão. Manter somente colaboradores necessários, com a menor permissão que permita o trabalho. Confirmar a lista de colaboradores no GitHub antes do próximo envio.

## Arquivos e histórico

Excluir ambientes, credenciais, bases, backups, logs, exportações e dados de clientes. O .gitignore impede novos rastreamentos e não remove objetos antigos. Revisar todas as branches, tags, PRs, artefatos e históricos antes da divulgação. O scanner incluído verifica padrões comuns e nomes sensíveis, sem imprimir os valores encontrados. Ele não detecta todos os formatos de segredo ou dados pessoais e não faz OCR.

## Credencial exposta

Revogar ou rotacionar no serviço emissor, conferir acessos e depois planejar a limpeza coordenada do histórico. Uma mudança de visibilidade não remove clones, forks independentes ou cópias indexadas.

## Proteções no GitHub

Ativar secret scanning e push protection quando disponíveis no plano. Restringir Actions a contents: read e impedir que tokens sejam persistidos no checkout. Exigir revisão e checks na branch principal quando o plano oferecer essas regras. Esta revisão não comprou nem alterou plano e não afirma que essas proteções remotas estejam ativas.

## Material de portfólio

Aprovar os PDFs, imagens e site separadamente. Usar apenas demonstrações isoladas, com dados fictícios. A aprovação de um case não autoriza divulgar o código.

## Cobertura desta entrega

24 testes do núcleo e serviço passaram na cópia local. A execução completa com AppTest foi interrompida sem resultado conclusivo nesta sessão.

O relatório geral registra cobertura do histórico, exposições anteriores e limites de acesso. Não há garantia de risco zero.
