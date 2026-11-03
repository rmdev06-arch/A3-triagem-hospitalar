"""Pequenos elementos visuais. Regras de atendimento continuam no serviço."""

from html import escape
from pathlib import Path

import streamlit as st

from triagem.modelos import PRIORIDADES


RAIZ = Path(__file__).resolve().parents[1]


def aplicar_estilo():
    st.html(RAIZ / "assets/interface.css")


def marca():
    st.html('''<div class="brand"><img src="app/static/marca.svg" width="42" height="42" alt="">
    <div><strong>Triagem Hospitalar</strong><small>Simulador acadêmico · A3</small></div></div>''')


def titulo(texto, descricao):
    etapas = {"Cadastro e risco": "01 / RECEPÇÃO", "Fila de espera": "02 / FILA",
              "Atendimentos": "03 / ASSISTÊNCIA", "Reavaliação": "04 / REAVALIAÇÃO",
              "Histórico": "05 / AUDITORIA", "Estudo e apresentação": "06 / MATERIAL DA A3"}
    st.html(f'<div class="page-heading"><div class="eyebrow">{etapas[texto]}</div>'
            f'<h1>{escape(texto)}</h1><p>{escape(descricao)}</p></div>')


def indicadores(itens):
    blocos = ''.join(f'<div class="stat {cor}"><span>{escape(nome)}</span>'
                     f'<strong>{escape(str(valor))}</strong></div>' for nome, valor, cor in itens)
    st.html('<div class="stats">' + blocos + '</div>')


def prioridade(numero):
    return f'<span class="badge p{numero}">P{numero} · {escape(PRIORIDADES[numero][0])}</span>'


def sla(situacao):
    nomes = {"EXCEDIDO": "SLA excedido", "EM_RISCO": "SLA em risco", "NO_PRAZO": "Dentro do SLA"}
    return f'<span class="badge {situacao.lower()}">{nomes[situacao]}</span>'


def legenda_prioridades():
    st.markdown("### Prioridades e SLA")
    itens = []
    for numero, (nome, _, minutos) in PRIORIDADES.items():
        tempo = "Imediato" if minutos == 0 else f"{minutos} min"
        itens.append(f'<div class="pulseira p{numero}"><span><b>P{numero}</b> {nome}<em>{tempo}</em></span></div>')
    st.html('<div aria-label="Referência de prioridades com pulseiras">' + ''.join(itens) + '</div>')
    st.caption("A cor acompanha o número e o nome da prioridade. Classificação definida pelo profissional.")


def vazio(titulo, descricao):
    st.html(f'<div class="empty-state"><strong>{escape(titulo)}</strong>{escape(descricao)}</div>')


def tabela_fila(linhas, pacientes, horario):
    por_id = {p.id: p for p in pacientes}
    corpo = []
    for linha in linhas:
        p = por_id[linha["ID"]]
        posicao = linha["Posição prevista"]
        posicao = f"{posicao:02d}" if posicao is not None else "—"
        estimativa = linha["Estimativa (min)"]
        estimativa = f"≈ {estimativa:g} min" if estimativa is not None else "Aguarda rechamada"
        sintoma = p.protocolo.get("sintomas", "Cadastro emergencial")
        motivo = " · cota de justiça" if linha["Critério"] == "COTA_JUSTICA" else ""
        corpo.append(f'''<tr><td>{posicao}</td><td><strong>{escape(p.nome)}</strong>
          <small>ID {p.id:04d} · {escape(sintoma)}</small></td>
          <td>{prioridade(p.prioridade)}</td><td>{escape(horario(p.chegada).split()[-1][:5])}</td>
          <td>{linha["Espera (min)"]:g} min</td><td>{sla(linha["SLA"])}</td>
          <td>{estimativa}<small>{escape(motivo)}</small></td></tr>''')
    st.html('''<div class="table-scroll"><table class="queue-table"><thead><tr>
    <th>POS.</th><th>PACIENTE</th><th>PRIORIDADE</th><th>ENTRADA</th><th>ESPERA</th><th>SLA</th><th>ESTIMATIVA</th>
    </tr></thead><tbody>''' + ''.join(corpo) + '</tbody></table></div>')
