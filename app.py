from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Transporte Coletivo de Belo Horizonte",
    layout="wide",
)

st.title("Painel do Transporte Coletivo de Belo Horizonte")
st.caption(
    "Fonte: dados abertos da Prefeitura de Belo Horizonte — "
    "https://dados.pbh.gov.br/"
)


try:
    df = pd.read_csv("dados_transporte_bh.csv", sep=";", encoding="utf-8-sig")
except FileNotFoundError:
    st.error("Não foi encontrado o arquivo dados_transporte_bh.csv.")
    st.stop()

df.columns = df.columns.str.strip()

colunas_necessarias = {"LINHA", "TOTAL USUARIOS"}
if not colunas_necessarias.issubset(df.columns):
    st.error("O CSV precisa conter as colunas LINHA e TOTAL USUARIOS.")
    st.stop()


df["LINHA"] = (
    df["LINHA"]
    .astype("string")
    .str.replace(r"\s+", "", regex=True)
)


usuarios = df["TOTAL USUARIOS"].astype("string").str.strip()
usuarios = usuarios.str.replace(",", ".", regex=False)
df["TOTAL USUARIOS"] = pd.to_numeric(usuarios, errors="coerce").fillna(0)

df_tabela = (
    df.dropna(subset=["LINHA"])
    .loc[lambda dados: dados["LINHA"] != ""]
    .groupby("LINHA", as_index=False)["TOTAL USUARIOS"]
    .sum()
    .sort_values("LINHA")
)

st.sidebar.header("Controles")
opcao = st.sidebar.radio("Selecione a visualização:", ["Tabela", "Gráficos"])

st.header(f"Transporte coletivo de Belo Horizonte — {opcao}")

if opcao == "Tabela":
    st.dataframe(df_tabela, use_container_width=True, hide_index=True)

else:
    cinco_maiores = df_tabela.nlargest(5, "TOTAL USUARIOS")
    cinco_menores = df_tabela.nsmallest(5, "TOTAL USUARIOS")

    st.subheader("5 linhas que transportam mais usuários")
    fig_maiores = px.bar(
        cinco_maiores.sort_values("TOTAL USUARIOS", ascending=False),
        x="LINHA",
        y="TOTAL USUARIOS",
        labels={"LINHA": "Linha", "TOTAL USUARIOS": "Total de usuários"},
        title="Linhas com mais usuários",
    )
    st.plotly_chart(fig_maiores, use_container_width=True)

    st.subheader("5 linhas que transportam menos usuários")
    fig_menores = px.bar(
        cinco_menores.sort_values("TOTAL USUARIOS"),
        x="LINHA",
        y="TOTAL USUARIOS",
        labels={"LINHA": "Linha", "TOTAL USUARIOS": "Total de usuários"},
        title="Linhas com menos usuários",
    )
    st.plotly_chart(fig_menores, use_container_width=True)