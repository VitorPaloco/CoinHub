import streamlit as st
import pandas as pd
import requests

# Configuração da página
st.set_page_config(page_title="Coin Hub", page_icon="💰", layout="wide")

# Função para obter histórico das cotações
def obter_historico(par_moeda, dias=30):
    url = f"https://economia.awesomeapi.com.br/json/daily/{par_moeda}/{dias}"

    try:
        resposta = requests.get(url, timeout=10)

        if resposta.status_code != 200:
            return None

        dados = resposta.json()
        df = pd.DataFrame(dados)

        df["data"] = pd.to_datetime(df["timestamp"].astype(int), unit="s")
        df["bid"] = df["bid"].astype(float)

        return df.sort_values("data")

    except Exception:
        return None

# Cabeçalho
st.title("💰 Coin Hub")
st.caption("Consulta de cotações em tempo real utilizando AwesomeAPI")

# Filtros
col1, col2 = st.columns([4, 1], vertical_alignment="bottom")

with col1:
    dias = st.number_input("Dias", min_value=7, max_value=90, value=30)

with col2:
    consultar = st.button("Consultar")

# Moedas tradicionais
moedas = {
    "Dólar (USD)": "USD-BRL",
    "Euro (EUR)": "EUR-BRL",
    "Libra Esterlina (GBP)": "GBP-BRL",
    "Iene (JPY)": "JPY-BRL",
    "Franco Suíço (CHF)": "CHF-BRL",
    "Dólar Canadense (CAD)": "CAD-BRL",
    "Dólar Australiano (AUD)": "AUD-BRL",
    "Peso Argentino (ARS)": "ARS-BRL",
    "Yuan Chinês (CNY)": "CNY-BRL"
}

# Criptomoedas
criptos = {
    "Bitcoin (BTC)": "BTC-BRL",
    "Ethereum (ETH)": "ETH-BRL",
    "Litecoin (LTC)": "LTC-BRL",
    "Ripple (XRP)": "XRP-BRL"
}


# Seleção de moedas
selecionadas_moedas = st.multiselect(
    "Selecione as moedas",
    list(moedas.keys()),
    default=["Dólar (USD)", "Euro (EUR)"]
)

# Seleção de criptomoedas
selecionadas_criptos = st.multiselect(
    "Selecione as criptomoedas",
    list(criptos.keys()),
    default=["Bitcoin (BTC)"]
)

# Consulta
if consultar:

    # Validação
    if not selecionadas_moedas and not selecionadas_criptos:
        st.warning("Selecione ao menos uma moeda ou criptomoeda.")
        st.stop()

    # Montagem dos pares
    todos_pares = []
    todos_pares.extend([moedas[m] for m in selecionadas_moedas])
    todos_pares.extend([criptos[c] for c in selecionadas_criptos])
    pares = ",".join(todos_pares)

    url = (f"https://economia.awesomeapi.com.br/json/last/{pares}")

    try:
        resposta = requests.get(url, timeout=10)

        if resposta.status_code != 200:
            st.error("Erro ao consultar API.")
            st.stop()

        dados = resposta.json()

        # Cards de cotação
        st.success("Consulta realizada com sucesso!")
        st.subheader("📊 Cotações Atuais")

        cards = []
        cards.extend([(nome, moedas[nome]) for nome in selecionadas_moedas])
        cards.extend([(nome, criptos[nome])for nome in selecionadas_criptos])
        col1, col2 = st.columns(2)
        valores_atuais = {}

        for i, (nome, codigo) in enumerate(cards):
            coluna = col1 if i % 2 == 0 else col2

            with coluna:
                chave = codigo.replace("-", "")
                cotacao = dados[chave]

                valor = float(cotacao["bid"])
                valores_atuais[nome] = valor

                st.metric(
                    label=nome,
                    value=f"R$ {valor:.2f}",
                    delta=(f"Máx: R$ {float(cotacao['high']):.2f}")
                )

                st.caption(f"Mín: R$ {float(cotacao['low']):.2f}")
                st.caption(f"Atualizado em: {cotacao['create_date']}")

        st.divider()
        st.subheader(f"📈 Moedas Tradicionais - Últimos {dias} Dias")

        grafico_moedas = pd.DataFrame()
        datas_moedas = None

        for nome in selecionadas_moedas:
            historico = obter_historico(moedas[nome], dias)

            if historico is not None:
                grafico_moedas[nome] = (historico["bid"].values)

                if datas_moedas is None:
                    datas_moedas = (historico["data"].dt.date.values)

        if not grafico_moedas.empty:
            grafico_moedas.index = datas_moedas
            st.line_chart(grafico_moedas)

            with st.expander("Visualizar histórico das moedas"):
                st.dataframe(grafico_moedas, use_container_width=True)

        # Histórico de criptomoedas
        st.subheader(f"₿ Criptomoedas - Últimos {dias} Dias")

        grafico_criptos = pd.DataFrame()
        datas_criptos = None

        for nome in selecionadas_criptos:

            historico = obter_historico(criptos[nome], dias)

            if historico is not None:
                grafico_criptos[nome] = (historico["bid"].values)

                if datas_criptos is None:
                    datas_criptos = (historico["data"].dt.date.values)

        if not grafico_criptos.empty:
            grafico_criptos.index = datas_criptos
            st.line_chart(grafico_criptos)

            with st.expander("Visualizar histórico das criptomoedas"):
                st.dataframe(grafico_criptos, use_container_width=True)

        if (grafico_moedas.empty and grafico_criptos.empty):
            st.warning("Não foi possível obter os históricos.")

    except Exception as erro:
        st.error(f"Erro: {erro}")