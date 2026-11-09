"""Material do grupo. Execute em porta separada: streamlit run estudar.py --server.port 8502."""

from pathlib import Path

import streamlit as st

from triagem.interface import aplicar_estilo


DOCUMENTOS = {
    "Defesa oral e explicação do código": "defesa-oral.md",
    "Proposta ao professor · 10/11": "demonstracao-proposta.md",
    "Roteiro final · 24/11": "roteiro-apresentacao.md",
    "Guia de estudos dos módulos": "guia-de-estudos.md",
    "Algoritmos e complexidade": "algoritmos.md",
    "Enunciado e decisões": "enunciado-e-decisoes.md",
    "Dicionário de classes e métodos": "dicionario.md",
    "UML de classes": "arquitetura/classes.md",
}


def main():
    st.set_page_config(page_title="A3 · Estudos do grupo", page_icon="📚", layout="wide")
    aplicar_estilo()
    with st.sidebar:
        st.title("Estudos do grupo")
        escolha = st.selectbox("Material de estudo", list(DOCUMENTOS))
        st.caption("Abra a demonstração na porta 8501 ao apresentar ao professor.")
    documento = Path(__file__).resolve().parent / "docs" / DOCUMENTOS[escolha]
    st.markdown(documento.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
