"""Data Pilot - Painel de vendas interativo com chat conectado ao OpenRouter."""

import pandas as pd
import plotly.express as px
import streamlit as st

from src.agent import ask_agent
from src.data_prep import load_clean_data
from src import metrics

st.set_page_config(
    page_title="Data Pilot | Painel de Vendas",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def carregar_dados() -> pd.DataFrame:
    return load_clean_data()


def fmt_brl(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


df = carregar_dados()

st.sidebar.title("🧭 Data Pilot")
menu = st.sidebar.radio("Navegação", ["Painel de Vendas", "Conversa com os Dados"])
st.sidebar.markdown("---")
st.sidebar.caption(
    "Regra do projeto: **o Python calcula, a IA só explica.** "
    "Os números do chat vêm diretamente das funções em `src/metrics.py`."
)

if menu == "Painel de Vendas":
    st.title("📊 Painel de Vendas")
    st.markdown("Visão consolidada de **pedidos concluídos**, com filtro por categoria.")

    categorias = ["Todas"] + sorted(df["category"].dropna().unique().tolist())
    categoria_sel = st.selectbox("Filtrar por categoria", categorias)
    cat_param = None if categoria_sel == "Todas" else categoria_sel

    rec = metrics.receita_total(df, categoria=cat_param)["valor"]
    ped = metrics.total_pedidos(df, categoria=cat_param)["valor"]
    tkt = metrics.ticket_medio(df, categoria=cat_param)["valor"]
    cli = metrics.clientes_unicos(df, categoria=cat_param)["valor"]
    arpu = metrics.receita_media_por_cliente(df, categoria=cat_param)["valor"]
    canc = metrics.taxa_cancelamento(df, categoria=cat_param)["valor"]

    col1, col2, col3 = st.columns(3)
    col1.metric("Receita Total", fmt_brl(rec))
    col2.metric("Pedidos Concluídos", f"{ped}")
    col3.metric("Ticket Médio", fmt_brl(tkt))

    col4, col5, col6 = st.columns(3)
    col4.metric("Clientes Únicos", f"{cli}")
    col5.metric("Receita Média / Cliente", fmt_brl(arpu))
    col6.metric("Taxa de Cancelamento", f"{canc:.2f}%".replace(".", ","))

    st.markdown("---")
    c_left, c_right = st.columns([3, 2])

    with c_left:
        st.subheader("Receita Mensal (Pedidos Concluídos)")
        mensal = metrics.receita_mensal(df, categoria=cat_param)
        fig_mes = px.bar(
            mensal,
            x="mes",
            y="revenue",
            labels={"mes": "Mês", "revenue": "Receita (R$)"},
            text_auto=".2s",
        )
        fig_mes.update_layout(xaxis_type="category", yaxis_title="Receita (R$)", xaxis_title="Mês")
        st.plotly_chart(fig_mes, use_container_width=True)

    with c_right:
        st.subheader("Top 5 Cidades por Receita")
        ranking = pd.DataFrame(metrics.top_cidades(df, limite=5, categoria=cat_param)["ranking"])
        if not ranking.empty:
            fig_cid = px.bar(
                ranking.sort_values("receita"),
                x="receita",
                y="cidade",
                orientation="h",
                labels={"receita": "Receita (R$)", "cidade": "Cidade"},
                text_auto=".2s",
            )
            st.plotly_chart(fig_cid, use_container_width=True)
        else:
            st.info("Sem dados suficientes para exibir o ranking.")

else:
    st.title("💬 Conversa com os Dados")
    st.markdown(
        "Pergunte em português sobre as vendas. O modelo no **OpenRouter** escolhe a ferramenta "
        "Python certa e explica o resultado sem inventar números."
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    with st.expander("Exemplos de perguntas", expanded=False):
        st.write(
            "- Qual foi a receita total de pedidos concluídos?
"
            "- Quantos pedidos foram feitos na categoria Eletrônicos?
"
            "- Qual é o ticket médio e a receita média por cliente?
"
            "- Quais são as 5 cidades que mais vendem?
"
            "- Qual foi a receita entre 2025-01-01 e 2025-03-31?
"
            "- Qual a taxa de cancelamento?"
        )

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
            if m.get("tools_used"):
                with st.expander("Ferramentas Python chamadas"):
                    st.json(m["tools_used"])

    prompt = st.chat_input("Ex: Qual foi a receita total em Eletrônicos?")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Consultando modelo e executando cálculos em Python..."):
                try:
                    result = ask_agent(prompt, df)
                    st.markdown(result["answer"])
                    if result["tools_used"]:
                        with st.expander("Ferramentas Python chamadas"):
                            st.json(result["tools_used"])
                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": result["answer"],
                            "tools_used": result["tools_used"],
                        }
                    )
                except Exception as exc:
                    err_msg = f"Erro ao consultar o OpenRouter: {exc}"
                    st.error(err_msg)
                    st.session_state.messages.append({"role": "assistant", "content": err_msg})
