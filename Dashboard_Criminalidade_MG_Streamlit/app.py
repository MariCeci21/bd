import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Criminalidade em Minas Gerais", page_icon="📊", layout="wide")
DATA = Path(__file__).parent / "crimes_violentos_2025_tratado.csv"

st.markdown("""
<style>
.stApp {background: #0b1220; color: #edf3fc}
[data-testid="stSidebar"] {background: #121d30}
div[data-testid="stMetric"] {background:#142238;border:1px solid #2a3b55;padding:16px;border-radius:14px}
h1,h2,h3 {color:#f2f6ff}
.small-note {color:#aab9ce;font-size:0.9rem}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    df = pd.read_csv(DATA, sep=";", encoding="utf-8-sig")
    df.columns = [str(c).strip() for c in df.columns]
    for c in ["Registros", "Registros_ajustado", "Mês"]:
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    return df

df = load_data()
required = ["Registros", "Registros_ajustado", "Mês", "Natureza", "Crime", "Tipo", "RISP", "Municipio"]
missing = [c for c in required if c not in df.columns]
if missing:
    st.error("A base não contém as colunas esperadas: " + ", ".join(missing))
    st.stop()

month_names = {1:"Janeiro",2:"Fevereiro",3:"Março",4:"Abril",5:"Maio",6:"Junho",7:"Julho",8:"Agosto",9:"Setembro",10:"Outubro",11:"Novembro",12:"Dezembro"}
df["Mês_nome"] = df["Mês"].astype(int).map(month_names).fillna("Não informado")

st.title("Criminalidade em Minas Gerais")
st.caption("Dashboard interativo • Registros de crimes violentos • Período de referência: janeiro a dezembro de 2025")

with st.sidebar:
    st.header("🔎 Filtros")
    month_options = sorted(df["Mês_nome"].dropna().unique(), key=lambda x: list(month_names.values()).index(x) if x in month_names.values() else 99)
    months = st.multiselect("Mês", month_options, default=month_options)
    nature_options = sorted(df["Natureza"].dropna().astype(str).unique())
    natures = st.multiselect("Natureza criminal", nature_options, default=nature_options)
    risp_options = sorted(df["RISP"].dropna().astype(str).unique())
    risps = st.multiselect("RISP", risp_options, default=risp_options)
    mun_options = sorted(df["Municipio"].dropna().astype(str).unique())
    municipalities = st.multiselect("Município", mun_options, default=[])
    types = sorted(df["Tipo"].dropna().astype(str).unique())
    selected_types = st.multiselect("Tipo", types, default=types)
    metric_label = st.radio("Indicador", ["Registros originais", "Registros ajustados"])
    metric = "Registros" if metric_label == "Registros originais" else "Registros_ajustado"
    st.caption("Deixe os filtros de município vazios para considerar todos os municípios.")

f = df[
    df["Mês_nome"].isin(months) &
    df["Natureza"].astype(str).isin(natures) &
    df["RISP"].astype(str).isin(risps) &
    df["Tipo"].astype(str).isin(selected_types)
].copy()
if municipalities:
    f = f[f["Municipio"].astype(str).isin(municipalities)]

total = int(f[metric].sum())
municipios_n = f["Municipio"].nunique()
risps_n = f["RISP"].nunique()
naturezas_n = f["Natureza"].nunique()
consumado = int(f.loc[f["Tipo"].astype(str).str.contains("consum", case=False, na=False), metric].sum())
tentado = int(f.loc[f["Tipo"].astype(str).str.contains("tent", case=False, na=False), metric].sum())

c1,c2,c3,c4 = st.columns(4)
c1.metric("Total de registros", f"{total:,}".replace(",", "."))
c2.metric("Municípios", f"{municipios_n:,}".replace(",", "."))
c3.metric("RISPs", f"{risps_n:,}".replace(",", "."))
c4.metric("Naturezas criminais", f"{naturezas_n:,}".replace(",", "."))

st.divider()
st.subheader("1 • Onde e quando há mais registros?")
left,right = st.columns(2)
monthly = f.groupby(["Mês","Mês_nome"], as_index=False)[metric].sum().sort_values("Mês")
with left:
    fig = px.line(monthly, x="Mês_nome", y=metric, markers=True, title="Registros por mês",
                  labels={"Mês_nome":"Mês",metric:"Registros"})
    fig.update_layout(template="plotly_dark", xaxis_title="", yaxis_title="Registros", margin=dict(l=10,r=10,t=45,b=10))
    st.plotly_chart(fig, use_container_width=True)
nature = f.groupby("Natureza", as_index=False)[metric].sum().sort_values(metric, ascending=False).head(10)
with right:
    fig = px.bar(nature.sort_values(metric), x=metric, y="Natureza", orientation="h",
                 title="10 naturezas criminais com mais registros", labels={metric:"Registros","Natureza":""})
    fig.update_layout(template="plotly_dark", margin=dict(l=10,r=10,t=45,b=10))
    st.plotly_chart(fig, use_container_width=True)

st.subheader("2 • Distribuição territorial")
left,right = st.columns(2)
by_risp = f.groupby("RISP", as_index=False)[metric].sum().sort_values(metric, ascending=False).head(10)
by_mun = f.groupby("Municipio", as_index=False)[metric].sum().sort_values(metric, ascending=False).head(10)
with left:
    fig = px.bar(by_risp.sort_values(metric), x=metric, y="RISP", orientation="h",
                 title="10 RISPs com mais registros", labels={metric:"Registros","RISP":""})
    fig.update_layout(template="plotly_dark", margin=dict(l=10,r=10,t=45,b=10))
    st.plotly_chart(fig, use_container_width=True)
with right:
    fig = px.bar(by_mun.sort_values(metric), x=metric, y="Municipio", orientation="h",
                 title="10 municípios com mais registros", labels={metric:"Registros","Municipio":""})
    fig.update_layout(template="plotly_dark", margin=dict(l=10,r=10,t=45,b=10))
    st.plotly_chart(fig, use_container_width=True)

st.subheader("3 • Consumados e tentados")
a,b = st.columns(2)
a.metric("Consumados", f"{consumado:,}".replace(",", "."))
b.metric("Tentados", f"{tentado:,}".replace(",", "."))
type_data = f.groupby("Tipo", as_index=False)[metric].sum().sort_values(metric, ascending=False)
fig = px.pie(type_data, names="Tipo", values=metric, hole=.55, title="Distribuição por tipo")
fig.update_layout(template="plotly_dark", margin=dict(l=10,r=10,t=45,b=10))
st.plotly_chart(fig, use_container_width=True)

st.subheader("4 • Dados detalhados")
detail = f.groupby(["Municipio","RISP","Natureza"], as_index=False)[metric].sum().sort_values(metric, ascending=False)
st.dataframe(detail, use_container_width=True, hide_index=True)
st.download_button("⬇️ Baixar dados filtrados (CSV)", f.to_csv(index=False, sep=";", encoding="utf-8-sig"),
                   file_name="dados_criminalidade_filtrados.csv", mime="text/csv")

with st.expander("Metodologia e limitações"):
    st.write("""
    - Fonte: base tratada disponibilizada pelo grupo, referente a 2025.
    - O indicador pode alternar entre `Registros` (original) e `Registros_ajustado` (ajustado).
    - Os totais representam registros contabilizados na base, não pessoas únicas, taxas por população ou risco individual.
    - A base cobre somente 2025; portanto, não permite comparação anual nem afirmar tendências de longo prazo.
    - Concentrações de registros indicam onde há maior volume observado, mas não explicam suas causas.
    - Antes de decisões públicas, é necessário complementar a análise com população, contexto local e outras fontes.
    """)
st.caption("Painel gerado a partir dos dados tratados do grupo. Atualização depende da substituição do arquivo CSV da base.")
