"""Interface Streamlit. Execute: python -m streamlit run app.py."""

import os
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import streamlit as st

from triagem.banco import BancoDados
from triagem.cenarios import CENARIOS, atender_simulado, carregar_cenario
from triagem.modelos import PERGUNTAS, PRIORIDADES, Relogio, RelogioSimulado
from triagem.servico import ServicoTriagem


RAIZ = Path(__file__).resolve().parent
PASTA_DADOS = Path(os.environ.get("A3_DATA_DIR", str(RAIZ / "data")))


def horario(instante):
    if instante is None:
        return "-"
    return datetime.fromtimestamp(instante, ZoneInfo("America/Sao_Paulo")).strftime(
        "%d/%m/%Y %H:%M:%S")


def rotulo_prioridade(valor):
    nome, cor, minutos = PRIORIDADES[valor]
    tempo = "imediato" if minutos == 0 else f"{minutos} min"
    return f"P{valor} · {nome} · {cor} · SLA {tempo}"


def acao(operacao, mensagem, destino=None):
    try:
        resultado = operacao()
        if resultado is None:
            st.info("Não há paciente elegível ou o atendimento está indisponível.")
        else:
            st.session_state["mensagem"] = f"{mensagem} · ID {resultado.id:04d}"
            if destino:
                st.session_state["pagina_destino"] = destino
            st.rerun()
    except (ValueError, sqlite3.Error, OSError) as erro:
        st.error(str(erro))


def novo_demo(cenario):
    token = uuid.uuid4().hex
    relogio = RelogioSimulado()
    servico = ServicoTriagem(BancoDados(PASTA_DADOS / f"demo-{token}.db"), relogio)
    carregar_cenario(servico, cenario)
    st.session_state["demo_token"] = token
    st.session_state["relogio_demo"] = relogio


def preparar_servico():
    modo = st.sidebar.radio("Ambiente", ["Demonstração", "Operação local"])
    if modo == "Demonstração":
        if "demo_token" not in st.session_state:
            novo_demo("Vazia")
        cenario = st.sidebar.selectbox("Cenário", CENARIOS)
        if st.sidebar.button("Preparar cenário em nova base"):
            novo_demo(cenario)
            st.session_state["mensagem"] = f"Cenário preparado: {cenario}"
            st.rerun()
        minutos = st.sidebar.number_input("Avançar (min)", min_value=0.0,
                                          max_value=240.0, value=2.0, step=1.0)
        if st.sidebar.button("Avançar relógio"):
            st.session_state["relogio_demo"].avancar(minutos)
            st.rerun()
        banco = BancoDados(PASTA_DADOS / f"demo-{st.session_state['demo_token']}.db")
        relogio = st.session_state["relogio_demo"]
        st.sidebar.caption("Relógio controlado: avança somente pelos comandos de simulação.")
    else:
        banco = BancoDados(PASTA_DADOS / "triagem.db")
        relogio = Relogio()
        st.sidebar.caption("Relógio real. Dados locais persistem após reiniciar o aplicativo.")
    st.sidebar.write(f"Horário: {horario(relogio.agora())}")
    st.sidebar.caption("As bases da demonstração ficam separadas da operação local.")
    return ServicoTriagem(banco, relogio), modo


@st.fragment(run_every="5s")
def tela_fila(servico, modo):
    alertas = servico.monitorar()
    metricas = servico.metricas()
    colunas = st.columns(4)
    for coluna, chave in zip(colunas, ["Na fila", "Concluídos", "Espera média (min)",
                                      "SLA cumprido (%)"]):
        coluna.metric(chave, metricas[chave] if metricas[chave] is not None else "Sem amostra")
    st.subheader("Fila e monitoramento")
    st.caption("Atualização a cada 5 s com a sessão aberta. Posição é uma previsão; novas chegadas e reavaliações podem mudá-la.")
    linhas = servico.painel()
    if linhas:
        st.dataframe(linhas, hide_index=True, width="stretch")
    else:
        st.info("Fila vazia. Cadastre um paciente ou prepare um cenário na barra lateral.")
    st.caption("Estimativa: pessoas à frente × duração média observada (10 min enquanto não há amostra). SLA é o limite de referência, não uma previsão.")
    if alertas:
        st.warning(f"{len(alertas)} paciente(s) com SLA em risco ou excedido. Consulte a reavaliação.")
        st.dataframe(alertas, hide_index=True, width="stretch")
    disponivel = st.checkbox("Atendimento regular disponível", value=True)
    if st.button("Chamar próximo paciente", type="primary", disabled=not disponivel):
        acao(lambda: servico.chamar_proximo(disponivel), "Paciente chamado", "Atendimentos")

    if modo == "Demonstração":
        st.divider()
        if st.button("Executar um atendimento simulado"):
            acao(lambda: atender_simulado(servico), "Simulação concluída")
        st.caption("Atalho didático: chama, confirma presença, avança 1 minuto e conclui. Cada etapa gera seu próprio evento SQL.")


@st.fragment(run_every="5s")
def tela_atendimentos(servico):
    st.subheader("Atendimentos")
    st.caption("Confirme chamadas e registre o resultado de cada atendimento.")

    pacientes = servico.listar()
    chamados = [p for p in pacientes if p.estado == "CHAMADO"]
    for p in chamados:
        st.write(f"Chamada: **ID {p.id:04d} · {p.nome} · tentativa {p.chamadas}/2**")
        esquerda, direita = st.columns(2)
        if esquerda.button("Compareceu: iniciar atendimento", key=f"inicio-{p.id}"):
            acao(lambda: servico.iniciar(p.id), "Atendimento iniciado")
        if direita.button("Registrar ausência", key=f"ausencia-{p.id}"):
            acao(lambda: servico.registrar_ausencia(p.id), "Ausência registrada")

    ativos = [p for p in pacientes if p.estado == "EM_ATENDIMENTO"]
    if ativos:
        st.subheader("Em atendimento")
        selecionado = st.selectbox("Atendimento a concluir", [p.id for p in ativos],
                                    format_func=lambda id: f"{id:04d} · {servico.obter(id).nome}")
        with st.form("encerramento"):
            observacao = st.text_area("Descrição da finalização", max_chars=2000,
                                      placeholder="Ex.: Paciente consultado, atestado e laudo entregues.")
            if st.form_submit_button("Finalizar atendimento"):
                acao(lambda: servico.finalizar(selecionado, observacao), "Atendimento concluído")
    if not chamados and not ativos:
        st.info("Nenhuma chamada pendente ou atendimento em andamento.")


def tela_cadastro(servico):
    st.subheader("Emergência imediata · P1")
    st.caption("A emergência é informada pela avaliação humana. O cadastro rápido registra encaminhamento imediato e pulseira; os demais campos não bloqueiam esse fluxo.")
    with st.form("emergencia"):
        nome_rapido = st.text_input("Identificação rápida (opcional)", max_chars=2000)
        responsavel = st.text_input("Responsável pelo encaminhamento", max_chars=2000)
        if st.form_submit_button("Encaminhar emergência agora", type="primary"):
            acao(lambda: servico.cadastrar(nome_rapido, None, 1, responsavel),
                 "Encaminhamento imediato registrado; pulseira vinculada ao ID")
    st.divider()
    st.subheader("Cadastro e classificação de risco")
    st.caption("O profissional escolhe a classificação. O sistema não faz diagnóstico nem calcula risco a partir dos sintomas.")
    with st.form("cadastro"):
        nome = st.text_input("Nome fictício", max_chars=2000)
        idade = st.number_input("Idade", min_value=0, max_value=130, value=30)
        profissional = st.text_input("Profissional responsável", max_chars=2000)
        prioridade = st.selectbox("Classificação informada pelo profissional", [2, 3, 4, 5],
                                  index=1, format_func=rotulo_prioridade)
        st.markdown("**Protocolo de segurança**")
        protocolo = {}
        for chave, titulo in PERGUNTAS.items():
            protocolo[chave] = st.text_input(titulo, key=f"protocolo-{chave}",
                                             value="" if chave == "sintomas" else "Não informado",
                                             max_chars=2000)
        confirmado = st.checkbox("Avaliação humana e pulseira de identificação confirmadas")
        if st.form_submit_button("Cadastrar e inserir na fila"):
            if not confirmado:
                st.error("Confirme a avaliação e a pulseira antes de cadastrar.")
            else:
                acao(lambda: servico.cadastrar(nome, idade, prioridade, profissional, protocolo),
                     "Paciente inserido na fila; pulseira vinculada ao ID")


def tela_reavaliacao(servico):
    st.subheader("Reavaliação por profissional")
    candidatos = [p for p in servico.listar() if p.estado in ("AGUARDANDO", "CHAMADO")]
    if not candidatos:
        st.info("Não há pacientes aguardando reavaliação.")
        return
    id = st.selectbox("Paciente para reavaliar", [p.id for p in candidatos],
                      format_func=lambda id: f"{id:04d} · {servico.obter(id).nome}")
    p = servico.obter(id)
    st.write(f"Prioridade atual: **P{p.prioridade}** · Espera: **{p.espera_min(servico.relogio.agora()):.1f} min**")
    st.json(p.protocolo, expanded=False)
    with st.form("reavaliacao"):
        prioridade = st.selectbox("Prioridade após avaliação", [1, 2, 3, 4, 5],
                                   index=p.prioridade - 1, format_func=rotulo_prioridade)
        profissional = st.text_input("Profissional da reavaliação", max_chars=2000)
        motivo = st.text_area("Justificativa clínica informada", max_chars=2000)
        if st.form_submit_button("Registrar reavaliação"):
            acao(lambda: servico.reavaliar(id, prioridade, profissional, motivo),
                 "Reavaliação registrada")
    st.caption("Chegada e espera acumulada são preservadas. O prazo assumido não é ampliado. P1 encaminha imediatamente; prioridade mantida continua sinalizada quando necessário.")


def tela_historico(servico):
    st.subheader("Atendimentos e auditoria")
    pacientes = servico.listar()
    st.dataframe([{
        "ID": p.id, "Nome": p.nome, "Prioridade": f"P{p.prioridade}",
        "Estado": p.estado, "Chegada": horario(p.chegada), "Início": horario(p.inicio),
        "Fim": horario(p.fim), "Espera (min)": round(p.espera_min(servico.relogio.agora()), 2),
        "SLA": p.situacao_sla(servico.relogio.agora()), "Chamadas": p.chamadas,
        "Ausências": p.ausencias,
    } for p in pacientes], hide_index=True, width="stretch")
    id = st.selectbox("Filtrar eventos por paciente", [None] + [p.id for p in pacientes],
                      format_func=lambda id: "Todos" if id is None else f"ID {id:04d}")
    eventos = servico.banco.historico(id)
    st.dataframe(eventos, hide_index=True, width="stretch")
    st.download_button("Baixar auditoria SQL", servico.banco.exportar_sql(),
                        file_name="logs.sql", mime="text/plain")
    st.caption("O arquivo contém schema, pacientes, controle e eventos com fila antes/depois. Restaure em um banco vazio. Inclui apenas dados da base selecionada.")


def tela_estudo():
    st.subheader("Preparação para 24/11/2026")
    st.markdown("**20 minutos:** problema (3 min), demonstração (7 min), arguição individual (10 min).")
    st.markdown("[Fluxograma integrado no Miro](https://miro.com/app/board/uXjVHkZ_DIw=/) · [Repositório GitHub](https://github.com/rmdev06-arch/A3-triagem-hospitalar)")
    for titulo, arquivo in [("Roteiro da apresentação", "roteiro-apresentacao.md"),
                             ("Guia de estudos", "guia-de-estudos.md"),
                             ("Algoritmos e complexidade", "algoritmos.md")]:
        caminho = RAIZ / "docs" / arquivo
        if caminho.exists():
            with st.expander(titulo):
                st.markdown(caminho.read_text(encoding="utf-8"))


def main():
    st.set_page_config(page_title="A3 · Triagem hospitalar", page_icon="🏥", layout="wide")
    st.title("Triagem hospitalar")
    st.caption("A3 · Filas de prioridade · Simulador acadêmico com dados fictícios")
    servico, modo = preparar_servico()
    if "mensagem" in st.session_state:
        st.success(st.session_state.pop("mensagem"))
    if "pagina_destino" in st.session_state:
        st.session_state["navegacao"] = st.session_state.pop("pagina_destino")
    tela = st.radio("Navegação", ["Fila de espera", "Atendimentos", "Cadastro e risco", "Reavaliação",
                                  "Histórico e SQL", "Estudo e apresentação"], horizontal=True,
                    key="navegacao")
    if tela == "Fila de espera":
        tela_fila(servico, modo)
    elif tela == "Atendimentos":
        tela_atendimentos(servico)
    elif tela == "Cadastro e risco":
        tela_cadastro(servico)
    elif tela == "Reavaliação":
        tela_reavaliacao(servico)
    elif tela == "Histórico e SQL":
        tela_historico(servico)
    else:
        tela_estudo()


if __name__ == "__main__":
    main()
