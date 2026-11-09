"""Interface Streamlit do simulador A3. Execute: python -m streamlit run app.py."""

import json
import os
import sqlite3
import uuid
from datetime import datetime
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

import streamlit as st

from triagem.banco import BancoDados
from triagem.cenarios import CENARIOS, atender_simulado, carregar_cenario
from triagem.interface import (
    aplicar_estilo, indicadores, legenda_prioridades, marca, prioridade as selo_prioridade,
    sla as selo_sla, tabela_fila, titulo, vazio,
)
from triagem.modelos import PERGUNTAS, PRIORIDADES, Relogio, RelogioSimulado
from triagem.servico import ServicoTriagem


RAIZ = Path(__file__).resolve().parent
PASTA_DADOS = Path(os.environ.get("A3_DATA_DIR", str(RAIZ / "data")))
PAGINAS = ["Cadastro e risco", "Fila de espera", "Atendimentos", "Reavaliação",
           "Histórico e SQL", "Estudo e apresentação"]
ESTADOS = {"AGUARDANDO": "Aguardando", "CHAMADO": "Chamado",
           "EM_ATENDIMENTO": "Em atendimento", "CONCLUIDO": "Concluído", "AUSENTE": "Ausente"}


def horario(instante):
    if instante is None:
        return "—"
    return datetime.fromtimestamp(instante, ZoneInfo("America/Sao_Paulo")).strftime("%d/%m/%Y %H:%M:%S")


def rotulo_prioridade(valor):
    nome, cor, minutos = PRIORIDADES[valor]
    marcador = {"Vermelho": "🔴", "Laranja": "🟠", "Amarelo": "🟡", "Verde": "🟢", "Azul": "🔵"}[cor]
    tempo = "imediato" if minutos == 0 else f"{minutos} min"
    return f"{marcador} P{valor} · {nome} · {cor} · SLA {tempo}"


def ir_para(pagina):
    st.session_state["pagina_destino"] = pagina
    st.rerun()


def acao(operacao, mensagem, destino=None):
    try:
        resultado = operacao()
        if resultado is None:
            st.info("Não há paciente elegível ou o atendimento está indisponível.")
        else:
            st.session_state["mensagem"] = f"{mensagem} · ID {resultado.id:04d}"
            if resultado.estado == "CONCLUIDO":
                st.session_state.pop("finalizando", None)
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
    st.session_state.pop("finalizando", None)


def preparar_servico():
    modo = st.radio("Ambiente", ["Demonstração", "Operação local"], horizontal=False)
    if modo == "Demonstração":
        if "demo_token" not in st.session_state:
            cenario_inicial = "Prioridades e emergência" if st.query_params.get("demonstracao") == "proposta" else "Vazia"
            novo_demo(cenario_inicial)
        with st.expander("Controles da demonstração", expanded=False):
            cenario = st.selectbox("Cenário", CENARIOS)
            if st.button("Preparar cenário em nova base", width="stretch"):
                novo_demo(cenario)
                st.session_state["mensagem"] = f"Cenário preparado: {cenario}"
                ir_para("Fila de espera")
            minutos = st.number_input("Avançar (min)", min_value=0.0, max_value=240.0,
                                       value=2.0, step=1.0)
            if st.button("Avançar relógio", width="stretch", icon=":material/schedule:"):
                st.session_state["relogio_demo"].avancar(minutos)
                st.rerun()
            st.caption("O relógio controlado avança somente pelos comandos de simulação.")
        banco = BancoDados(PASTA_DADOS / f"demo-{st.session_state['demo_token']}.db")
        relogio = st.session_state["relogio_demo"]
    else:
        banco = BancoDados(PASTA_DADOS / "triagem.db")
        relogio = Relogio()
        st.caption("Relógio real. Os registros locais permanecem após reiniciar.")
    st.html('<div class="sidebar-foot">Somente dados fictícios.<br>As demonstrações ficam separadas da base local.</div>')
    return ServicoTriagem(banco, relogio), modo


def cartao_paciente(p, agora, extra=""):
    st.html(f'''<div class="patient-line"><h3>{escape(p.nome)}</h3>{selo_prioridade(p.prioridade)}</div>
    <div class="patient-meta">ID {p.id:04d} · {escape(ESTADOS[p.estado])} ·
    chegada {escape(horario(p.chegada))} {escape(extra)}</div>''')


@st.fragment(run_every="5s")
def tela_fila(servico, modo):
    alertas = servico.monitorar()
    pacientes = servico.listar()
    aguardando = [p for p in pacientes if p.estado == "AGUARDANDO"]
    linhas = [linha for linha in servico.painel() if linha["Estado"] == "AGUARDANDO"]
    titulo("Fila de espera", "Prioridade, posição e tempo de espera. As chamadas consideram a classificação e as regras de justiça do simulador.")
    indicadores([("Na fila", len(aguardando), "teal"),
                 ("SLA em risco", sum(a["situacao"] == "EM_RISCO" for a in alertas), "amber"),
                 ("SLA excedido", sum(a["situacao"] == "EXCEDIDO" for a in alertas), "red")])
    if alertas:
        alerta, botao = st.columns([4, 1.3], vertical_alignment="center")
        alerta.warning(f"{len(alertas)} paciente(s) com SLA em risco ou excedido. Reavaliação clínica necessária.")
        if botao.button("Abrir reavaliação", width="stretch"):
            ir_para("Reavaliação")
    ocupada = any(p.prioridade != 1 and p.estado in ("CHAMADO", "EM_ATENDIMENTO") for p in pacientes)
    esquerda, direita = st.columns([3, 1.4], vertical_alignment="center")
    disponivel = esquerda.checkbox("Atendimento regular disponível", value=True)
    if ocupada:
        esquerda.caption("A vaga regular está ocupada ou há uma chamada pendente. Continue em Atendimentos.")
    if direita.button("Chamar próximo paciente", type="primary", width="stretch",
                       icon=":material/campaign:", disabled=ocupada or not disponivel or not linhas):
        acao(lambda: servico.chamar_proximo(disponivel), "Paciente chamado", "Atendimentos")
    if ocupada and st.button("Abrir atendimentos", icon=":material/medical_services:"):
        ir_para("Atendimentos")
    with st.container(border=True, key="fila_card"):
        st.markdown("### Pacientes aguardando")
        busca, filtro = "", "Todas"
        if linhas:
            filtro_nome, filtro_prioridade = st.columns([3, 1])
            busca = filtro_nome.text_input("Buscar paciente", placeholder="Nome ou número de identificação")
            filtro = filtro_prioridade.selectbox("Prioridade na fila", ["Todas", "P2", "P3", "P4", "P5"])
        exibidas = [linha for linha in linhas if (filtro == "Todas" or linha["Prioridade"] == filtro)
                    and (not busca or busca.casefold() in linha["Nome"].casefold()
                         or busca.strip() in str(linha["ID"]).zfill(4))]
        if exibidas:
            tabela_fila(exibidas, pacientes, horario)
        elif linhas:
            vazio("Nenhum paciente encontrado", "Ajuste o nome, o ID ou a prioridade do filtro.")
        else:
            vazio("Fila vazia", "A próxima entrada começa no cadastro.")
            if st.button("Abrir cadastro", icon=":material/person_add:"):
                ir_para("Cadastro e risco")
        st.caption(f"{len(exibidas)} de {len(linhas)} paciente(s) · Atualização a cada 5 segundos com a sessão aberta.")
    st.caption("Espera: tempo desde a chegada. SLA: prazo de referência. Estimativa: previsão sujeita a novas chegadas e reavaliações.")
    if modo == "Demonstração":
        with st.expander("Atalho de apresentação"):
            if st.button("Executar um atendimento simulado", icon=":material/play_arrow:"):
                acao(lambda: atender_simulado(servico), "Simulação concluída")
            st.caption("Chama, confirma presença, avança um minuto fictício e conclui. As quatro ações ficam registradas no SQL.")


def tela_atendimentos(servico):
    servico.monitorar()
    agora = servico.relogio.agora()
    pacientes = servico.listar()
    chamados = [p for p in pacientes if p.estado == "CHAMADO"]
    ativos = [p for p in pacientes if p.estado == "EM_ATENDIMENTO"]
    titulo("Atendimentos", "Confirme a presença de quem foi chamado e registre a conclusão dos atendimentos em andamento.")
    indicadores([("Chamados", len(chamados), "amber"), ("Em atendimento", len(ativos), "teal"),
                 ("Concluídos", sum(p.estado == "CONCLUIDO" for p in pacientes), "navy")])
    if chamados:
        with st.container(border=True, key="chamadas"):
            st.markdown("### Aguardando confirmação de presença")
            for p in chamados:
                cartao_paciente(p, agora, f"· tentativa {p.chamadas} de 2")
                esquerda, direita = st.columns(2)
                if esquerda.button("Compareceu: iniciar atendimento", key=f"inicio-{p.id}",
                                    type="primary", width="stretch", icon=":material/check:"):
                    acao(lambda: servico.iniciar(p.id), "Atendimento iniciado")
                if direita.button("Registrar ausência", key=f"ausencia-{p.id}", width="stretch"):
                    acao(lambda: servico.registrar_ausencia(p.id), "Ausência registrada")
                st.caption("Uma rechamada é permitida após dois minutos. A segunda ausência encerra como Ausente.")
    if ativos:
        with st.container(border=True, key="em_atendimento"):
            st.markdown("### Em atendimento")
            for p in ativos:
                cartao_paciente(p, agora, f"· início {horario(p.inicio).split()[-1]} · {(agora-p.inicio)/60:.1f} min de atendimento")
                if st.button("Finalizar atendimento", key=f"finalizar-{p.id}", icon=":material/task_alt:"):
                    st.session_state["finalizando"] = p.id
                if st.session_state.get("finalizando") == p.id:
                    with st.form(f"encerramento-{p.id}"):
                        st.markdown("#### Descrição da finalização")
                        st.caption("Registre o que foi realizado e os documentos ou orientações entregues. A descrição ficará no histórico.")
                        descricao = st.text_area("Descrição da finalização", key=f"descricao-{p.id}",
                                                 max_chars=2000, height=110,
                                                 placeholder="Ex.: Paciente consultado, atestado e laudo entregues.")
                        confirmar, cancelar = st.columns(2)
                        if confirmar.form_submit_button("Confirmar finalização", type="primary", width="stretch"):
                            acao(lambda: servico.finalizar(p.id, descricao), "Atendimento concluído")
                        if cancelar.form_submit_button("Cancelar", width="stretch"):
                            st.session_state.pop("finalizando", None)
                            st.rerun()
                st.divider()
    if not chamados and not ativos:
        vazio("Nenhum atendimento em andamento", "Faça a próxima chamada na página Fila de espera.")
    if st.button("Voltar para a fila", icon=":material/format_list_numbered:"):
        ir_para("Fila de espera")


def tela_cadastro(servico):
    titulo("Cadastro e risco", "Na chegada, verifique se há sinais de emergência imediata. Escolha o fluxo para este paciente.")
    principal, apoio = st.columns([1.7, 1], gap="medium")
    with apoio:
        with st.container(border=True, key="legenda"):
            legenda_prioridades()
    with principal:
        with st.container(border=True, key="decisao"):
            st.markdown("### Como o paciente chega?")
            st.caption("A equipe define o risco. O sistema registra a decisão.")
            with st.container(key="escolha_p1"):
                if st.button("Sim, emergência imediata", type="primary", width="stretch",
                             icon=":material/emergency_home:"):
                    st.session_state["fluxo_cadastro"] = "P1"
            st.caption("P1 · Identificação rápida e atendimento imediato.")
            if st.button("Iniciar cadastro regular", width="stretch", icon=":material/person_add:"):
                st.session_state["fluxo_cadastro"] = "regular"
            st.caption("P2–P5 · Identificação, protocolo de segurança e classificação.")
    fluxo = st.session_state.get("fluxo_cadastro")
    if fluxo is None:
        return
    if fluxo == "P1":
      with st.container(key="emergencia"):
        st.markdown("### Encaminhamento imediato · P1")
        with st.form("emergencia", border=False):
            nome_col, responsavel_col = st.columns(2)
            nome = nome_col.text_input("Identificação rápida (opcional)", max_chars=2000)
            responsavel = responsavel_col.text_input("Responsável pelo encaminhamento", max_chars=2000)
            if st.form_submit_button("Encaminhar emergência agora", type="primary", width="stretch", icon=":material/emergency:"):
                acao(lambda: servico.cadastrar(nome, None, 1, responsavel),
                     "Encaminhamento imediato registrado; pulseira vinculada ao ID", "Atendimentos")
      return
    with st.container(key="cadastro_regular"):
        with st.form("cadastro"):
            st.markdown("### Identificação do paciente")
            col_nome, col_idade = st.columns([3, 1])
            nome = col_nome.text_input("Nome fictício", max_chars=2000)
            idade = col_idade.number_input("Idade", min_value=0, max_value=130, value=30)
            st.markdown("### Protocolo de segurança")
            protocolo = {}
            protocolo["sintomas"] = st.text_input(PERGUNTAS["sintomas"], max_chars=2000,
                                                  key="protocolo-sintomas", placeholder="Descreva o motivo da procura")
            grupos = [("Condições e alergias", ["doencas", "alergias_medicamentos", "outras_alergias", "reacoes_graves"]),
                      ("Medicamentos e cuidados recentes", ["medicamentos_continuos", "medicamentos_24h", "procedimentos_recentes", "sinais_alerta"])]
            for titulo_grupo, chaves in grupos:
                st.markdown(f"**{titulo_grupo}**")
                for inicio in range(0, len(chaves), 2):
                    colunas = st.columns(2)
                    for coluna, chave in zip(colunas, chaves[inicio:inicio+2]):
                        protocolo[chave] = coluna.text_input(PERGUNTAS[chave], value="Não informado",
                                                             key=f"protocolo-{chave}", max_chars=2000)
            protocolo["condicoes_especiais"] = st.text_input(PERGUNTAS["condicoes_especiais"],
                                                            value="Não informado", max_chars=2000,
                                                            key="protocolo-condicoes_especiais")
            st.markdown("### Classificação humana e pulseira")
            profissional = st.text_input("Profissional responsável", max_chars=2000)
            prioridade = st.selectbox("Classificação informada pelo profissional", [2, 3, 4, 5],
                                       index=1, format_func=rotulo_prioridade)
            confirmado = st.checkbox("Avaliação humana e pulseira de identificação confirmadas")
            if st.form_submit_button("Cadastrar e inserir na fila", type="primary", width="stretch"):
                if not confirmado:
                    st.error("Confirme a avaliação e a pulseira antes de cadastrar.")
                else:
                    acao(lambda: servico.cadastrar(nome, idade, prioridade, profissional, protocolo),
                         "Paciente inserido na fila; pulseira vinculada ao ID", "Fila de espera")


def tela_reavaliacao(servico):
    servico.monitorar()
    titulo("Reavaliação", "Registre a decisão do profissional. A chegada e a espera acumulada permanecem no histórico.")
    candidatos = [p for p in servico.listar() if p.estado in ("AGUARDANDO", "CHAMADO")]
    if not candidatos:
        vazio("Nenhum paciente aguardando", "Os pacientes elegíveis para reavaliação aparecerão aqui.")
        return
    id = st.selectbox("Paciente para reavaliar", [p.id for p in candidatos],
                      format_func=lambda id: f"{id:04d} · {servico.obter(id).nome}")
    p = servico.obter(id)
    agora = servico.relogio.agora()
    with st.container(border=True, key="resumo_paciente"):
        cartao_paciente(p, agora)
        st.html(selo_sla(p.situacao_sla(agora)))
        st.caption(f"Espera acumulada: {p.espera_min(agora):.1f} min · Prazo assumido: {horario(p.prazo_sla)}")
    principal, apoio = st.columns([2.2, 1], gap="large")
    with principal:
        with st.form("reavaliacao"):
            st.markdown("### Nova avaliação clínica")
            prioridade = st.selectbox("Prioridade após avaliação", [1, 2, 3, 4, 5],
                                       index=p.prioridade-1, format_func=rotulo_prioridade)
            profissional = st.text_input("Profissional da reavaliação", max_chars=2000)
            motivo = st.text_area("Justificativa clínica informada", max_chars=2000, height=110)
            if st.form_submit_button("Registrar reavaliação", type="primary", width="stretch"):
                acao(lambda: servico.reavaliar(id, prioridade, profissional, motivo),
                     "Reavaliação registrada", "Atendimentos" if prioridade == 1 else None)
        with st.expander("Consultar protocolo de segurança"):
            for chave, resposta in p.protocolo.items():
                st.text(f"{PERGUNTAS.get(chave, chave)}: {resposta}")
    with apoio:
        with st.container(border=True, key="reavaliacao_form"):
            st.markdown("### Regras de segurança")
            st.write("A prioridade muda somente após avaliação humana. Se mantida, o paciente continua monitorado.")
            st.caption("O prazo já assumido não é ampliado. Uma classificação P1 encaminha imediatamente ao atendimento.")
            legenda_prioridades()


def tela_historico(servico):
    titulo("Histórico", "Consulte atendimentos, descrições de finalização e os eventos registrados na auditoria.")
    pacientes = servico.listar()
    eventos = servico.banco.historico()
    descricoes = {}
    for evento in eventos:
        if evento["tipo"] == "FIM_ATENDIMENTO":
            descricoes[evento["paciente_id"]] = json.loads(evento["detalhe"]).get("observacao", "")
    metricas = servico.metricas()
    cols = st.columns(3)
    for coluna, chave in zip(cols, ["Concluídos", "Ausências definitivas", "SLA cumprido (%)"]):
        coluna.metric(chave, metricas[chave] if metricas[chave] is not None else "Sem amostra")
    registros, auditoria = st.tabs(["Atendimentos e descrições", "Eventos de auditoria"])
    with registros:
        if pacientes:
            st.dataframe([{
                "ID": p.id, "Nome": p.nome, "Prioridade": f"P{p.prioridade}",
                "Estado": ESTADOS[p.estado], "Chegada": horario(p.chegada), "Início": horario(p.inicio),
                "Fim": horario(p.fim), "Espera (min)": round(p.espera_min(servico.relogio.agora()), 2),
                "SLA": p.situacao_sla(servico.relogio.agora()),
                "Descrição da finalização": descricoes.get(p.id, "—"),
            } for p in pacientes], hide_index=True, width="stretch")
        else:
            vazio("Nenhum registro nesta base", "Os atendimentos aparecerão aqui após o primeiro cadastro.")
        concluidos = [p for p in pacientes if p.id in descricoes]
        if concluidos:
            id_concluido = st.selectbox("Ler descrição completa", [p.id for p in concluidos],
                                        format_func=lambda id: f"ID {id:04d} · {servico.obter(id).nome}")
            with st.container(border=True, key="encerramento"):
                st.markdown("### Descrição da finalização")
                st.text(descricoes[id_concluido])
    with auditoria:
        id = st.selectbox("Filtrar eventos por paciente", [None] + [p.id for p in pacientes],
                          format_func=lambda id: "Todos" if id is None else f"ID {id:04d}")
        st.dataframe(servico.banco.historico(id), hide_index=True, width="stretch")
    st.download_button("Baixar auditoria SQL", servico.banco.exportar_sql(), file_name="logs.sql",
                        mime="text/plain", icon=":material/download:", type="primary")
    st.caption("Exportação da base selecionada, com schema, pacientes, controle e eventos. Restaure em banco vazio.")


def tela_estudo():
    titulo("Estudo e apresentação", "Materiais do projeto e roteiro de demonstração para 24/11/2026.")
    st.markdown("**20 minutos:** problema (3 min), demonstração (7 min), arguição individual (10 min).")
    st.markdown("[Fluxograma no Miro](https://miro.com/app/board/uXjVHkZ_DIw=/) · [Repositório no GitHub](https://github.com/rmdev06-arch/A3-triagem-hospitalar)")
    for rotulo, arquivo in [("Proposta ao professor · 10/11", "demonstracao-proposta.md"),
                             ("Roteiro da apresentação", "roteiro-apresentacao.md"),
                             ("Guia de estudos", "guia-de-estudos.md"),
                             ("Algoritmos e complexidade", "algoritmos.md")]:
        caminho = RAIZ / "docs" / arquivo
        if caminho.exists():
            with st.expander(rotulo):
                st.markdown(caminho.read_text(encoding="utf-8"))


def main():
    st.set_page_config(page_title="A3 · Triagem hospitalar", page_icon=":material/ecg_heart:", layout="wide")
    aplicar_estilo()
    if "pagina_destino" in st.session_state:
        st.session_state["navegacao"] = st.session_state.pop("pagina_destino")
    pagina_inicial = "Fila de espera" if st.query_params.get("demonstracao") == "proposta" else "Cadastro e risco"
    st.session_state.setdefault("navegacao", pagina_inicial)
    with st.sidebar:
        marca()
        with st.container(key="menu"):
            tela = st.session_state["navegacao"]
            st.html('<div class="rail-label">ÁREA DE TRABALHO</div>')
            icones = ["person_add", "format_list_numbered", "medical_services", "monitor_heart", "history", "school"]
            for pagina, icone in zip(PAGINAS, icones):
                if st.button(pagina, key=f"menu_{icone}", icon=f":material/{icone}:", width="stretch",
                             type="primary" if tela == pagina else "tertiary"):
                    ir_para(pagina)
        st.divider()
        servico, modo = preparar_servico()
    st.html(f'''<div class="topbar"><span><span class="status-dot"></span>{escape(modo)} · dados fictícios</span>
    <time>{escape(horario(servico.relogio.agora()))}</time></div>''')
    if "mensagem" in st.session_state:
        st.success(st.session_state.pop("mensagem"))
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
    st.html('<div class="footer"><span>A3 · Triagem Hospitalar</span><span>Simulador acadêmico · Sem uso clínico real</span></div>')


if __name__ == "__main__":
    main()
