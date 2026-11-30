from pathlib import Path
import sys
import streamlit as st

RAIZ = Path(__file__).resolve().parent.parent
PASTA_LISTA_07 = RAIZ / "Lista-Poo-07"
PASTA_LISTA_09 = RAIZ / "Lista-Poo-09"

for pasta in (PASTA_LISTA_07, PASTA_LISTA_09):
    if str(pasta) not in sys.path:
        sys.path.insert(0, str(pasta))

from index_ui_lista10 import IndexUILista10


def main():
    st.set_page_config(
        page_title="Comércio Eletrônico",
        page_icon="🛒",
        layout="wide",
    )
    IndexUILista10.Main()


if __name__ == "__main__":
    main()
