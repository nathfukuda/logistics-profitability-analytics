import os
from pathlib import Path
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from sqlalchemy import create_engine

# Configuracao da aplicacao

st.set_page_config(
    page_title="Vértice Logistics",
    page_icon="🚚",
    layout="wide"
)

NAVY = "#174665"
GREEN = "#168568"
RED = "#C65C53"
GOLD = "#D6A044"

px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = [
    NAVY, GREEN, GOLD, RED
]


# Ajustes visuais do dashboard

st.markdown("""
<style>

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1600px;
}

[data-testid="stMetric"] {
    padding: 18px;
    border-radius: 12px;
    background-color: #FFFFFF;
}

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] > div {
    font-size: clamp(1.1rem, 1.6vw, 1.6rem) !important;
    font-weight: 600 !important;
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    font-size: 0.85rem !important;
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
}

h1 {
    font-size: 2.2rem !important;
    letter-spacing: -0.025em;
}

h2 {
    font-size: 1.5rem !important;
}

</style>
""", unsafe_allow_html=True)


# Funcoes auxiliares

def moeda(valor):

    return "R$ " + (
        f"{valor:,.2f}"
        .translate(str.maketrans(",.", ".,"))
    )


def moeda_compacta(valor):

    if abs(valor) >= 1_000_000:

        numero = f"{valor / 1_000_000:.2f}"
        return "R$ " + numero.replace(".", ",") + " mi"

    if abs(valor) >= 1_000:

        numero = f"{valor / 1_000:.2f}"
        return "R$ " + numero.replace(".", ",") + " mil"

    return moeda(valor)


def percentual(valor):

    return f"{valor:.2f}%".replace(".", ",")


def divisao(numerador, denominador):

    return (
        numerador / denominador
        if denominador else 0
    )


def grafico(fig):

    fig.update_layout(
        margin=dict(
            l=15, r=15, t=50, b=15
        ),
        height=360
    )

    st.plotly_chart(
        fig,
        width="stretch",
        config={"displaylogo": False}
    )


# Conexao com banco de dados

@st.cache_resource
def get_engine():

    return create_engine(
        os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg2:///vertice_logistics"
        ),
        pool_pre_ping=True
    )


@st.cache_data(ttl=120)
def carregar_dados():

    modo = os.getenv(
        "DATA_SOURCE", "postgres"
    ).lower()

    if modo == "demo":

        pasta = (
            Path(__file__).resolve().parent
            / "demo_data"
        )

        entregas = pd.read_parquet(
            pasta / "entregas.parquet"
        )

        viagens = pd.read_parquet(
            pasta / "viagens.parquet"
        )

        manutencoes = pd.read_parquet(
            pasta / "manutencoes.parquet"
        )

        for df in [
            entregas, viagens, manutencoes
        ]:

            df["data"] = pd.to_datetime(df["data"])

        return entregas, viagens, manutencoes

    engine = get_engine()

    with engine.connect() as connection:

        entregas = pd.read_sql_query("""
            SELECT
                f.*,
                c.nome_empresa,
                c.segmento,
                r.nome_rota,
                v.tipo_veiculo
            FROM dw.fato_entregas f
            JOIN dw.dim_cliente c USING (cliente_id)
            JOIN dw.dim_rota r USING (rota_id)
            JOIN dw.dim_veiculo v USING (veiculo_id)
        """, connection)

        viagens = pd.read_sql_query("""
            SELECT
                f.*,
                v.tipo_veiculo,
                r.nome_rota
            FROM dw.fato_viagens f
            JOIN dw.dim_veiculo v USING (veiculo_id)
            JOIN dw.dim_rota r USING (rota_id)
        """, connection)

        manutencoes = pd.read_sql_query("""
            SELECT
                f.*,
                v.tipo_veiculo,
                v.ano_fabricacao
            FROM dw.fato_manutencoes f
            JOIN dw.dim_veiculo v USING (veiculo_id)
        """, connection)

    for df in [entregas, viagens, manutencoes]:
        df["data"] = pd.to_datetime(df["data"])

    return entregas, viagens, manutencoes


try:

    entregas, viagens, manutencoes = carregar_dados()

except Exception:

    st.error(
        "Nao foi possivel conectar ao PostgreSQL. "
        "Verifique se o servico esta ativo."
    )

    st.stop()


# Navegação e filtros

st.sidebar.title("Vértice Logistics")
st.sidebar.caption("Logistics Intelligence")

pagina = st.sidebar.radio(
    "Navegação",
    [
        "Visão executiva",
        "Clientes",
        "Rotas",
        "Frota",
        "Simulações"
    ]
)

st.sidebar.divider()
st.sidebar.subheader("Filtros")

periodo = st.sidebar.date_input(
    "Período",
    value=(date(2025, 1, 1), date(2025, 12, 31)),
    min_value=date(2025, 1, 1),
    max_value=date(2025, 12, 31),
    format="DD/MM/YYYY"
)

if len(periodo) != 2:

    st.info("Selecione as datas inicial e final.")
    st.stop()

ufs = sorted(entregas["uf_origem"].unique())

ufs_selecionadas = st.sidebar.multiselect(
    "UF de origem",
    ufs,
    default=ufs
)

tipos = sorted(entregas["tipo_veiculo"].unique())

tipos_selecionados = st.sidebar.multiselect(
    "Tipo de veículo",
    tipos,
    default=tipos
)

inicio = pd.Timestamp(periodo[0])
fim = pd.Timestamp(periodo[1])

e = entregas[
    entregas["data"].between(inicio, fim)
    & entregas["uf_origem"].isin(ufs_selecionadas)
    & entregas["tipo_veiculo"].isin(
        tipos_selecionados
    )
].copy()

v = viagens[
    viagens["data"].between(inicio, fim)
    & viagens["uf_origem"].isin(ufs_selecionadas)
    & viagens["tipo_veiculo"].isin(
        tipos_selecionados
    )
].copy()

m = manutencoes[
    manutencoes["data"].between(inicio, fim)
    & manutencoes["tipo_veiculo"].isin(
        tipos_selecionados
    )
].copy()

st.sidebar.divider()

st.sidebar.caption(
    "Empresa fictícia. Dados operacionais "
    "sintéticos e referências públicas da ANP."
)

st.title("Logistics Intelligence")

if os.getenv("DATA_SOURCE", "postgres").lower() == "demo":

    st.caption(
        "Demonstração pública | Dados analíticos de 2025"
    )
st.caption(
    "Vértice Logistics | Rentabilidade e eficiência operacional"
)

if e.empty or v.empty:

    st.warning("Nenhuma operacao para os filtros selecionados.")
    st.stop()

receita = e["receita_liquida_estimada"].sum()
custo = e["custo_rateado"].sum()
margem = e["margem_contribuicao"].sum()

margem_pct = divisao(margem, receita) * 100

elegiveis = e[e["elegivel_sla"] == 1]

otif = (
    elegiveis["otif"].mean() * 100
    if not elegiveis.empty else None
)

no_prazo = (
    elegiveis["entrega_no_prazo"].mean() * 100
    if not elegiveis.empty else None
)

reentrega = e["necessita_reentrega"].mean() * 100


# ==========================================
# PAGINA 1 — VISAO EXECUTIVA
# ==========================================

if pagina == "Visão executiva":

    st.header("Visão executiva")

    a, b, c, d = st.columns(4)

    a.metric("Receita estimada", moeda_compacta(receita), help=moeda(receita), border=True)
    b.metric("Custo direto", moeda_compacta(custo), help=moeda(custo), border=True)
    c.metric("Margem de contribuição", moeda_compacta(margem), help=moeda(margem), border=True)
    d.metric("Margem (%)", percentual(margem_pct), border=True)

    a, b, c, d = st.columns(4)

    a.metric("Entregas", f"{len(e):,}".replace(",", "."), border=True)
    b.metric("Viagens", f"{len(v):,}".replace(",", "."), border=True)
    c.metric("OTIF", percentual(otif) if otif is not None else "N/D", border=True)
    d.metric("No prazo", percentual(no_prazo) if no_prazo is not None else "N/D", border=True)

    st.divider()

    e["mes"] = e["data"].dt.to_period("M").astype(str)

    mensal = e.groupby("mes", as_index=False).agg(
        Receita=("receita_liquida_estimada", "sum"),
        Custo=("custo_rateado", "sum"),
        Margem=("margem_contribuicao", "sum")
    )

    fig = px.bar(
        mensal,
        x="mes",
        y=["Receita", "Custo", "Margem"],
        barmode="group",
        title="Evolução financeira mensal",
        labels={
            "mes": "Mês de partida",
            "value": "Valor (R$)",
            "variable": "Indicador"
        }
    )

    grafico(fig)

    left, right = st.columns(2)

    with left:

        composicao = pd.DataFrame({
            "Categoria": [
                "Combustível", "Pedágio", "Operação"
            ],
            "Valor": [
                v["custo_combustivel"].sum(),
                v["custo_pedagio"].sum(),
                v["custo_operacao"].sum()
            ]
        })

        grafico(px.pie(
            composicao,
            names="Categoria",
            values="Valor",
            hole=0.55,
            title="Composição dos custos diretos"
        ))

    with right:

        mensal_otif = (
            e[e["elegivel_sla"] == 1]
            .groupby("mes", as_index=False)["otif"]
            .mean()
        )

        mensal_otif["otif"] *= 100

        grafico(px.line(
            mensal_otif,
            x="mes",
            y="otif",
            markers=True,
            title="Evolução do OTIF",
            labels={"mes": "Mes", "otif": "OTIF (%)"}
        ))

    negativas = e[e["margem_contribuicao"] < 0]

    a, b, c = st.columns(3)

    a.metric(
        "Entregas deficitárias",
        len(negativas)
    )

    b.metric(
        "Margens negativas acumuladas",
        moeda(negativas["margem_contribuicao"].sum())
    )

    c.metric(
        "Necessidade de reentrega",
        percentual(reentrega)
    )


# ==========================================
# PAGINA 2 — CLIENTES
# ==========================================

elif pagina == "Clientes":

    st.header("Rentabilidade de clientes")

    clientes = e.groupby(
        ["cliente_id", "nome_empresa", "segmento"],
        as_index=False
    ).agg(
        Entregas=("entrega_id", "count"),
        Receita=("receita_liquida_estimada", "sum"),
        Custo=("custo_rateado", "sum"),
        Margem=("margem_contribuicao", "sum")
    )

    clientes["Margem_pct"] = (
        clientes["Margem"]
        / clientes["Receita"].replace(0, float("nan"))
        * 100
    )

    deficitarios = clientes[clientes["Margem"] < 0]

    a, b, c = st.columns(3)

    a.metric("Clientes", len(clientes))

    b.metric(
        "Clientes deficitários",
        len(deficitarios)
    )

    c.metric(
        "Margem dos deficitários",
        moeda(deficitarios["Margem"].sum())
    )

    ranking = clientes.nsmallest(10, "Margem").copy()

    ranking["Resultado"] = ranking["Margem"].apply(
        lambda x: "Negativo" if x < 0 else "Positivo"
    )

    grafico(px.bar(
        ranking.sort_values("Margem", ascending=False),
        x="Margem",
        y="nome_empresa",
        orientation="h",
        color="Resultado",
        color_discrete_map={
            "Negativo": RED,
            "Positivo": NAVY
        },
        title="10 clientes com menor margem absoluta",
        labels={
            "nome_empresa": "Cliente",
            "Margem": "Margem (R$)"
        }
    ))

    st.subheader("Detalhamento por cliente")

    st.dataframe(
        clientes.sort_values("Margem").round(2),
        hide_index=True,
        width="stretch"
    )


# ==========================================
# PAGINA 3 — ROTAS
# ==========================================

elif pagina == "Rotas":

    st.header("Rentabilidade e qualidade das rotas")

    rotas = e.groupby(
        ["rota_id", "nome_rota"],
        as_index=False
    ).agg(
        Entregas=("entrega_id", "count"),
        Receita=("receita_liquida_estimada", "sum"),
        Custo=("custo_rateado", "sum"),
        Margem=("margem_contribuicao", "sum")
    )

    rotas["Margem_pct"] = (
        rotas["Margem"]
        / rotas["Receita"].replace(0, float("nan"))
        * 100
    )

    otif_rotas = elegiveis.groupby(
        "rota_id",
        as_index=False
    )["otif"].mean()

    otif_rotas["OTIF_pct"] = otif_rotas["otif"] * 100

    rotas = rotas.merge(
        otif_rotas[["rota_id", "OTIF_pct"]],
        on="rota_id",
        how="left"
    )

    ranking = rotas.nsmallest(10, "Margem")

    grafico(px.bar(
        ranking.sort_values("Margem", ascending=False),
        x="Margem",
        y="nome_rota",
        orientation="h",
        title="10 rotas com menor margem absoluta",
        labels={
            "nome_rota": "Rota",
            "Margem": "Margem (R$)"
        }
    ))

    grafico(px.scatter(
        rotas.dropna(subset=["OTIF_pct", "Margem_pct"]),
        x="OTIF_pct",
        y="Margem_pct",
        size="Entregas",
        hover_name="nome_rota",
        title="Rentabilidade versus nível de serviço"
    ))

    st.dataframe(
        rotas.sort_values("Margem").round(2),
        hide_index=True,
        width="stretch"
    )


# ==========================================
# PAGINA 4 — FROTA
# ==========================================

elif pagina == "Frota":

    st.header("Eficiência da frota")

    a, b, c = st.columns(3)

    a.metric(
        "Custo por km",
        moeda(divisao(
            v["custo_total"].sum(),
            v["distancia_real_km"].sum()
        ))
    )

    b.metric(
        "Consumo médio",
        f'{divisao(v["distancia_real_km"].sum(), v["litros_consumidos"].sum()):.2f} km/l'
    )

    c.metric(
        "Ocupação",
        percentual(
            divisao(
                v["peso_transportado_kg"].sum(),
                v["capacidade_kg"].sum()
            ) * 100
        )
    )

    frota = v.groupby(
        "tipo_veiculo",
        as_index=False
    ).agg(
        Distancia=("distancia_real_km", "sum"),
        Litros=("litros_consumidos", "sum"),
        Custo=("custo_total", "sum")
    )

    frota["Custo_km"] = (
        frota["Custo"] / frota["Distancia"]
    )

    frota["Consumo_km_l"] = (
        frota["Distancia"] / frota["Litros"]
    )

    left, right = st.columns(2)

    with left:

        grafico(px.bar(
            frota,
            x="tipo_veiculo",
            y="Custo_km",
            title="Custo por km por tipo de veiculo"
        ))

    with right:

        grafico(px.bar(
            frota,
            x="tipo_veiculo",
            y="Consumo_km_l",
            title="Consumo por tipo de veiculo"
        ))

    st.subheader("Manutenção")

    st.caption(
        "Esta secao utiliza os filtros de periodo "
        "e tipo de veiculo, mas nao o filtro de UF."
    )

    a, b = st.columns(2)

    a.metric(
        "Custo de manutenção",
        moeda_compacta(m["valor_manutencao"].sum())
    )

    b.metric(
        "Horas de indisponibilidade",
        f'{m["horas_indisponibilidade"].sum():.1f} h'
    )

    manut = m.groupby(
        "veiculo_id",
        as_index=False
    ).agg(
        Custo=("valor_manutencao", "sum"),
        Horas=("horas_indisponibilidade", "sum")
    ).nlargest(10, "Custo")

    manut["Veiculo"] = (
        manut["veiculo_id"].astype(str)
    )

    if not manut.empty:

        grafico(px.bar(
            manut,
            x="Veiculo",
            y="Custo",
            title="10 maiores custos de manutenção"
        ))


# ==========================================
# PAGINA 5 — SIMULACOES
# ==========================================

elif pagina == "Simulações":

    st.header("Simulador de impacto financeiro")

    combustivel = v["custo_combustivel"].sum()

    reducao = st.slider(
        "Redução hipotética dos custos de combustivel (%)",
        min_value=0,
        max_value=15,
        value=5
    )

    economia = combustivel * reducao / 100

    nova_margem = margem + economia

    nova_margem_pct = (
        divisao(nova_margem, receita) * 100
    )

    a, b, c = st.columns(3)

    a.metric(
        "Economia no periodo",
        moeda_compacta(economia)
    )

    b.metric(
        "Nova margem",
        moeda_compacta(nova_margem)
    )

    c.metric(
        "Nova margem percentual",
        percentual(nova_margem_pct),
        delta=(
            f"{nova_margem_pct - margem_pct:.2f} p.p."
        )
    )

    comparacao = pd.DataFrame({
        "Cenario": ["Atual", "Simulado"],
        "Margem_pct": [
            margem_pct,
            nova_margem_pct
        ]
    })

    grafico(px.bar(
        comparacao,
        x="Cenario",
        y="Margem_pct",
        color="Cenario",
        color_discrete_map={
            "Atual": NAVY,
            "Simulado": GREEN
        },
        title="Comparativo da margem de contribuicao"
    ))

    st.info(
        "Simulação hipotética: considera receitas, "
        "volumes e demais custos constantes. "
        "Nao inclui custos de implementacao."
    )

st.divider()

st.caption(
    "Projeto de Business Analytics | "
    "Desenvolvido por Nathalia Costa Fukuda | "
    "Dados operacionais simulados."
)
