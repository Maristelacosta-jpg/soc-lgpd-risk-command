import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="RBVM & LGPD Risk Command",
    page_icon="🛡️",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container {padding-top: 1.5rem; padding-bottom: 1.5rem;}
    div[data-testid="stMetric"] {
        background-color: #131722;
        border: 1px solid #262d3d;
        padding: 14px 18px;
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def gerar_dados():
    rng = np.random.default_rng(42)
    datas = pd.date_range("2026-01-01", "2026-12-10", freq="D")
    areas = ["IAM & Acessos", "Cloud & APIs", "Endpoints", "Dados Pessoais (LGPD)"]
    severidades = ["Baixa", "Média", "Alta", "Crítica"]
    ativos = ["Servidor Web", "Base de Clientes", "API Pagamentos", "Portal Interno"]

    n = 1000
    df = pd.DataFrame({
        "Data": rng.choice(datas, size=n),
        "Area": rng.choice(areas, size=n, p=[0.25, 0.30, 0.20, 0.25]),
        "Severidade": rng.choice(severidades, size=n, p=[0.25, 0.35, 0.25, 0.15]),
        "Ativo": rng.choice(ativos, size=n),
        "Risco_Financeiro": np.round(rng.uniform(3000, 85000, size=n), 2),
        "Dias_Aberto": rng.integers(1, 65, size=n),
        "Hora": rng.integers(0, 24, size=n),
    })

    ordem_dias = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    mapa_dias = {0: "Seg", 1: "Ter", 2: "Qua", 3: "Qui", 4: "Sex", 5: "Sáb", 6: "Dom"}
    df["Dia_Semana"] = pd.Categorical(
        df["Data"].dt.dayofweek.map(mapa_dias),
        categories=ordem_dias,
        ordered=True,
    )
    # Timestamp do início do mês evita erro de JSON com Period no Plotly
    df["Mes"] = df["Data"].dt.to_period("M").dt.to_timestamp()

    pesos = {"Baixa": 25, "Média": 50, "Alta": 78, "Crítica": 96}
    df["Score_Risco"] = (df["Severidade"].map(pesos) + rng.integers(-6, 5, size=n)).clip(5, 100)
    return df


df = gerar_dados()

st.sidebar.header("🎛️ Filtros")
areas_sel = st.sidebar.multiselect(
    "Área / Domínio",
    sorted(df["Area"].unique()),
    default=sorted(df["Area"].unique()),
)
sev_sel = st.sidebar.multiselect(
    "Severidade",
    ["Baixa", "Média", "Alta", "Crítica"],
    default=["Baixa", "Média", "Alta", "Crítica"],
)

df_f = df[df["Area"].isin(areas_sel) & df["Severidade"].isin(sev_sel)]

st.title("🛡️ RBVM & LGPD Risk Command")
st.caption("Visão executiva de vulnerabilidades, exposição a risco, tempo de remediação e concentração por horário")

if df_f.empty:
    st.warning("Selecione pelo menos uma área e uma severidade na barra lateral.")
    st.stop()

# 1. KPIs no topo
k1, k2, k3, k4 = st.columns(4)
crit_pct = df_f["Severidade"].eq("Crítica").mean() * 100
k1.metric("Achados Monitorados", f"{len(df_f):,}".replace(",", "."), "+9,4%")
k2.metric("Exposição Estimada", f"R$ {df_f['Risco_Financeiro'].sum():,.0f}".replace(",", "."), "-5,2%", delta_color="inverse")
k3.metric("Score Médio de Risco", f"{df_f['Score_Risco'].mean():.1f} / 100", "-2,8 pts", delta_color="inverse")
k4.metric("Vulnerabilidades Críticas", f"{crit_pct:.1f}%", "-1,9 p.p.", delta_color="inverse")

# 2. Gráfico de Área (Evolução Mensal) + Gráfico de Rosca (Severidade)
c1, c2 = st.columns([2, 1])

with c1:
    df_mes = df_f.groupby(["Mes", "Area"], as_index=False)["Risco_Financeiro"].sum().sort_values("Mes")
    fig_area = px.area(
        df_mes,
        x="Mes",
        y="Risco_Financeiro",
        color="Area",
        template="plotly_dark",
        title="Evolução Mensal da Exposição por Área (R$)",
        labels={"Risco_Financeiro": "Exposição (R$)", "Mes": "Mês"},
    )
    fig_area.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", hovermode="x unified")
    st.plotly_chart(fig_area, use_container_width=True)

with c2:
    fig_rosca = px.pie(
        df_f,
        names="Severidade",
        values="Risco_Financeiro",
        hole=0.58,
        template="plotly_dark",
        title="Peso Financeiro por Severidade",
        color="Severidade",
        color_discrete_map={
            "Baixa": "#2ecc71",
            "Média": "#f1c40f",
            "Alta": "#e67e22",
            "Crítica": "#e74c3c",
        },
    )
    fig_rosca.update_layout(paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_rosca, use_container_width=True)

# 3. Dispersão (Dias em Aberto vs Score) + Barras Horizontais (Risco por Ativo)
c3, c4 = st.columns(2)

with c3:
    amostra = df_f.sample(min(220, len(df_f)), random_state=42)
    fig_scatter = px.scatter(
        amostra,
        x="Dias_Aberto",
        y="Score_Risco",
        color="Severidade",
        size="Risco_Financeiro",
        hover_data=["Area", "Ativo"],
        template="plotly_dark",
        title="Tempo em Aberto (Dias) vs. Score de Risco",
        labels={"Dias_Aberto": "Dias em Aberto", "Score_Risco": "Score de Risco"},
    )
    fig_scatter.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_scatter, use_container_width=True)

with c4:
    df_ativo = df_f.groupby("Ativo", as_index=False)["Score_Risco"].mean().sort_values("Score_Risco")
    fig_bar = px.bar(
        df_ativo,
        x="Score_Risco",
        y="Ativo",
        orientation="h",
        text_auto=".1f",
        template="plotly_dark",
        title="Score Médio de Risco por Ativo",
        labels={"Score_Risco": "Score Médio", "Ativo": "Ativo"},
        color="Score_Risco",
        color_continuous_scale="Reds",
    )
    fig_bar.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", coloraxis_showscale=False)
    st.plotly_chart(fig_bar, use_container_width=True)

# 4. Mapa de Calor (Dia da Semana x Hora)
pivot = df_f.pivot_table(
    index="Dia_Semana",
    columns="Hora",
    values="Score_Risco",
    aggfunc="mean",
    observed=False,
)
fig_heat = px.imshow(
    pivot,
    aspect="auto",
    template="plotly_dark",
    title="Mapa de Calor: Score Médio por Dia da Semana e Hora",
    labels={"x": "Hora (0h–23h)", "y": "Dia da Semana", "color": "Score"},
    color_continuous_scale="YlOrRd",
)
fig_heat.update_layout(paper_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig_heat, use_container_width=True)
