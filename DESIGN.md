---
name: Triagem Hospitalar
description: Sistema visual do simulador acadêmico de triagem e atendimento.
colors:
  navy: "#15283f"
  muted: "#5f7289"
  line: "#dfe6ee"
  canvas: "#f5f7fa"
  surface: "#ffffff"
  teal: "#167a86"
  nav-selected: "#e7f4f0"
  nav-ink: "#124d51"
  nav-marker: "#197a70"
  focus: "#168b9c"
  emergency: "#b71037"
  emergency-hover: "#930928"
  emergency-surface: "#fff0f3"
  p1-ink: "#a6072a"
  p1-bg: "#fde7ec"
  p2-ink: "#9a4305"
  p2-bg: "#fff0e2"
  p3-ink: "#775800"
  p3-bg: "#fff4cf"
  p4-ink: "#17623e"
  p4-bg: "#e3f2ea"
  p5-ink: "#284d9c"
  p5-bg: "#e7ecfc"
  sla-within-ink: "#176747"
  sla-within-bg: "#e8f7f0"
  sla-risk-ink: "#805200"
  sla-risk-bg: "#fff4d8"
  sla-overdue-ink: "#b10c32"
typography:
  headline:
    fontFamily: "Inter, sans-serif"
    fontSize: "clamp(30px, 3.1vw, 43px)"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-.045em"
  body:
    fontFamily: "Inter, sans-serif"
    fontSize: "16px"
  badge:
    fontFamily: "Inter, sans-serif"
    fontSize: "12px"
    fontWeight: 650
rounded:
  nav: "9px"
  stat: "12px"
  panel: "14px"
  badge: "99px"
spacing:
  indicators: "12px"
  stack: "1rem"
  panel: "clamp(16px, 2vw, 28px)"
components:
  button-primary:
    backgroundColor: "{colors.navy}"
    textColor: "{colors.surface}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.navy}"
  button-emergency:
    backgroundColor: "{colors.emergency}"
    textColor: "{colors.surface}"
    width: "100%"
  nav-selected:
    backgroundColor: "{colors.nav-selected}"
    textColor: "{colors.nav-ink}"
    rounded: "{rounded.nav}"
    padding: "8px 14px"
  input-search:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.navy}"
  badge-priority:
    backgroundColor: "{colors.p1-bg}"
    textColor: "{colors.p1-ink}"
    rounded: "{rounded.badge}"
    padding: "4px 8px"
  badge-sla:
    backgroundColor: "{colors.sla-risk-bg}"
    textColor: "{colors.sla-risk-ink}"
    rounded: "{rounded.badge}"
    padding: "4px 8px"
  card-stat:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.navy}"
    rounded: "{rounded.stat}"
    padding: "14px 18px"
---

# Sistema visual da Triagem Hospitalar

## Overview

**Creative North Star: "Posto de triagem"**

A pessoa que demonstra o simulador precisa reconhecer a etapa atual, o paciente e a próxima ação. A navegação lateral mantém essas etapas à vista. No conteúdo, títulos em azul-marinho organizam o trabalho sobre um fundo claro.

No cadastro, o vermelho identifica o encaminhamento imediato. A fotografia das cinco pulseiras aproxima a legenda do objeto usado para explicar a classificação durante a apresentação.

**Key Characteristics:**

- Navegação lateral com seleção persistente e nomes por extenso.
- Prioridade e situação do prazo legíveis por texto e cor.
- Números de espera, posição e horário fáceis de comparar.

## Colors

O azul-marinho reúne títulos, números e ações regulares. O cinza-claro delimita a área de trabalho e o branco identifica painéis e formulários. As divisórias frias separam dados consecutivos. A lateral usa menta e uma faixa vertical petróleo para marcar a tela atual.

As prioridades P1–P5 seguem, em ordem, vermelho, laranja, amarelo, verde e azul. Os selos de prazo usam uma paleta separada para “Dentro do SLA”, “SLA em risco” e “SLA excedido”. O carmim saturado identifica a ação de emergência.

**Regra da dupla leitura.** Cada selo de risco traz o nível e seu nome. Cada selo de prazo informa a situação do SLA por escrito.

## Typography

A família Inter é servida localmente por `static/inter-latin.woff2`. O título da página tem peso 700, a etapa aparece acima dele em maiúsculas e a descrição ocupa até 70 caracteres de largura tipográfica. Relógio, espera e identificadores usam algarismos tabulares para facilitar a comparação entre linhas.

## Layout

No desktop, a navegação fica à esquerda e a área principal chega a 1.370 px. A página organiza etapa, título e instrução antes dos controles. Na fila, três indicadores precedem a chamada, os filtros e a lista de pacientes.

A partir de 800 px de largura para baixo, as margens laterais passam a 1 rem. Em até 740 px, cada paciente passa a ocupar um bloco de duas colunas, com o nome na primeira linha. A navegação recolhida possui um controle “Menu” para reabri-la.

## Elevation & Depth

As superfícies brancas usam bordas finas sobre o fundo cinza. O botão de emergência recebe sombra discreta. A faixa interna do item ativo mantém a navegação selecionada visível. A preferência por movimento reduzido desativa a rolagem suave e encurta as animações.

## Shapes

Painéis têm cantos suaves, indicadores são um pouco mais compactos e selos têm extremidades arredondadas. A marca `static/marca.svg` combina um pulso verde-claro e um quadrado azul escuro.

## Components

- **Navegação.** Cada destino traz ícone e texto. O fundo menta e a faixa à esquerda mostram a seleção. O contorno de foco visível acompanha a navegação por teclado.
- **Cadastro.** “Sim, emergência imediata” abre o formulário P1. “Encaminhar emergência agora” confirma a ação a partir do painel rosado. O cadastro regular usa um botão secundário.
- **Pulseiras.** Cinco faixas usam recortes verticais de `static/pulseiras.jpg`, uma por prioridade. Sobre cada recorte, uma faixa branca translúcida reúne nível, nome e prazo.
- **Fila e atendimentos.** A fila reúne posição, prioridade, espera, situação do SLA e estimativa. Chamadas pendentes, presença e descrição de finalização ficam em Atendimentos.
- **Campos e estados vazios.** Os campos mantêm o rótulo visível. Quando uma lista fica vazia, o título e o texto indicam como iniciar um cadastro ou ajustar o filtro.

## Do's and Don'ts

### Aplicar

- Mantenha o número, o nome e o prazo sobre cada pulseira da legenda.
- Dê ao encaminhamento P1 o botão vermelho e um rótulo de ação explícito.

### Evitar

- Evite depender apenas da cor para indicar a prioridade ou a situação do prazo.
- Evite preencher a fila com ações destinadas à tela de atendimentos.
