import json
from pathlib import Path

import pandas as pd
import streamlit as st

from algoritmo import search_text


DATA_PATH = Path(__file__).parent / "pronomes.json"


@st.cache_data
def load_pronomes():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


st.set_page_config(page_title="Busca de Pronomes (Aho–Corasick)", layout="wide")
st.title("Busca de pronomes utilizando o algoritmo de Aho-Corasick")

data = load_pronomes()

col1, col2 = st.columns([1, 2], gap="large")

with col1:
    st.subheader("Configurações")

    categoria = st.selectbox(
        "Escolha a categoria de pronomes",
        options=list(data.keys()),
        index=list(data.keys()).index("interrogativos") if "interrogativos" in data else 0,
    )
    
    original_map = {k.lower(): k for k in data[categoria]}
    keywords = data[categoria]
    st.caption(f"{len(keywords)} termos na categoria **{categoria}**")

    with st.expander("Ver lista de termos", expanded=False):
        st.write(keywords)

with col2:
    st.subheader("Texto que você deseja efetuar a busca")

    with st.form("form_busca"):
        text = st.text_area(
            "Digite/cole o texto aqui",
            height=200,
            placeholder="Ex.: Quando você vem? Quem falou isso? ...",
        )

        submitted = st.form_submit_button(
            "Buscar",
            use_container_width=True
        )


st.divider()

if not submitted:
    st.info("Digite um texto e clique em **Buscar**.")
    st.stop()

if not text.strip():
    st.warning("O texto está vazio.")
    st.stop()

# normaliza o texto
text_norm = text.lower()

# Executa a busca
result = search_text(text_norm, keywords)

# Monta uma tabela “achatada” para visualização
rows = []
for termo, posicoes in result.items():
    if posicoes:
        rows.append(
            {
                "termo": termo,
                "ocorrencias": len(posicoes),
                "posicoes": ", ".join(map(str, posicoes)),
            }
        )

df = pd.DataFrame(rows).sort_values(["ocorrencias", "termo"], ascending=[False, True]) if rows else pd.DataFrame(
    columns=["termo", "ocorrencias", "posicoes"]
)

c1, c2 = st.columns([1, 1], gap="large")

with c1:
    st.subheader("Resultado (por termo)")
    st.dataframe(df, use_container_width=True)

with c2:
    st.subheader("Resumo")
    total_hits = int(df["ocorrencias"].sum()) if not df.empty else 0
    st.metric("Total de ocorrências", total_hits)
    st.metric("Termos encontrados", int(df.shape[0]))

st.divider()
st.subheader("Resultado bruto: ")
st.json(result)
