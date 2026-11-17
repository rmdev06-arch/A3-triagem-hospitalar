"""Pequenos elementos visuais. Regras de atendimento continuam no serviço."""

from html import escape
from pathlib import Path

import streamlit as st

from triagem.modelos import PERGUNTAS, PRIORIDADES


RAIZ = Path(__file__).resolve().parents[1]


def aplicar_estilo():
    st.html(RAIZ / "assets/interface.css")


def marca():
    st.html('''<div class="brand"><img src="app/static/marca.svg" width="42" height="42" alt="">
    <div><strong>Triagem Hospitalar</strong><small>Simulador acadêmico · A3</small></div></div>''')


def titulo(texto, descricao):
    etapas = {"Cadastro e risco": "01 / RECEPÇÃO", "Fila de espera": "02 / FILA",
              "Atendimentos": "03 / ASSISTÊNCIA", "Reavaliação": "04 / REAVALIAÇÃO",
              "Histórico": "05 / AUDITORIA"}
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
        estimativa = f"≈ {int(estimativa)} min" if estimativa is not None else "Aguarda rechamada"
        sintoma = p.protocolo.get("sintomas", "Cadastro emergencial")
        motivo = " · cota de justiça" if linha["Critério"] == "COTA_JUSTICA" else ""
        corpo.append(f'''<tr><td>{posicao}</td><td><strong>{escape(p.nome)}</strong>
          <small>ID {p.id:04d} · {escape(sintoma)}</small></td>
          <td>{pulseira_paciente(p)}</td><td>{escape(horario(p.chegada).split()[-1][:5])}</td>
          <td>{int(linha["Espera (min)"])} min</td><td>{sla(linha["SLA"])}</td>
          <td>{estimativa}<small>{escape(motivo)}</small></td></tr>''')
    st.html('''<div class="table-scroll"><table class="queue-table"><thead><tr>
    <th>POS.</th><th>PACIENTE</th><th>PRIORIDADE</th><th>ENTRADA</th><th>ESPERA</th><th>SLA</th><th>ESTIMATIVA</th>
    </tr></thead><tbody>''' + ''.join(corpo) + '</tbody></table></div>')


def pulseira_paciente(paciente):
    nome, cor, _ = PRIORIDADES[paciente.prioridade]
    return (f'<span class="patient-band p{paciente.prioridade}" '
            f'aria-label="Pulseira {cor}, paciente {paciente.id:04d}, prioridade {paciente.prioridade}">'
            f'<b>P{paciente.prioridade}</b><span>{escape(nome)}<small>ID {paciente.id:04d} · {cor}</small></span></span>')


def protocolo_paciente(protocolo):
    grupos = [
        ("Motivo e sinais de alerta", ["sintomas", "sinais_alerta"], "protocol-priority"),
        ("Alergias e reações", ["alergias_medicamentos", "outras_alergias", "reacoes_graves"], ""),
        ("Condições e cuidados recentes", ["doencas", "medicamentos_continuos", "medicamentos_24h",
                                         "procedimentos_recentes", "condicoes_especiais"], ""),
    ]
    blocos = []
    for titulo_grupo, chaves, classe in grupos:
        campos = "".join(f'<div class="protocol-field"><dt>{escape(PERGUNTAS[chave])}</dt>'
                         f'<dd>{escape(str(protocolo.get(chave, "Não informado")))}</dd></div>' for chave in chaves)
        blocos.append(f'<section class="protocol-group {classe}"><h4>{titulo_grupo}</h4>'
                      f'<dl class="protocol-grid">{campos}</dl></section>')
    st.html('<div class="protocol">' + ''.join(blocos) + '</div>')
