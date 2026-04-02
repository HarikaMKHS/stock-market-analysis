import streamlit as st
import sys
import os
import yfinance as yf
import numpy as np
import plotly.graph_objects as go

# Fix path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.train_predict import train_and_predict

st.set_page_config(page_title="Pro Stock Dashboard", layout="wide")

st.title("📈 AI Stock Prediction Dashboard")
st.markdown("### Predicting Target Price for Future Holding 🚀")

# ---------------- FUNCTIONS ----------------

def calculate_rsi(data, window=14):
    delta = data.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))


def calculate_macd(data):
    exp1 = data.ewm(span=12).mean()
    exp2 = data.ewm(span=26).mean()
    macd = exp1 - exp2
    signal = macd.ewm(span=9).mean()
    return macd, signal


def format_cr(value):
    return f"₹ {value/1e7:,.0f} Cr" if value else "N/A"


def format_percent(value):
    return f"{value*100:.2f}%" if value else "N/A"


# ---------------- INPUT ----------------

ticker = st.text_input("Enter Stock (AAPL / TCS.NS)", "TCS.NS")
days = st.selectbox("Select Holding Period (Days)", [1, 7, 14, 30], index=2)

if st.button("Analyze"):

    try:
        stock = yf.Ticker(ticker)

        # Intraday for chart
        df = stock.history(period="1d", interval="1m")

        if df.empty:
            st.error("Invalid ticker")
            st.stop()

        # Prediction
        predicted_price = train_and_predict(ticker, days)
        current_price = df['Close'].iloc[-1]

        diff = predicted_price - current_price
        percent = (diff / current_price) * 100

        signal = "🟢 BUY" if diff > 0 else "🔴 SELL"
        color = "#28a745" if diff > 0 else "#dc3545"

        # ---------------- METRICS ----------------
        c1, c2, c3 = st.columns(3)

        c1.markdown(f"""
        <div style="background:#1f77b4;padding:15px;border-radius:10px;color:white;text-align:center">
        <h4>Current Price</h4><h2>₹ {current_price:.2f}</h2></div>
        """, unsafe_allow_html=True)

        c2.markdown(f"""
        <div style="background:#6f42c1;padding:15px;border-radius:10px;color:white;text-align:center">
        <h4>Target Price ({days} Days)</h4>
        <h2>₹ {predicted_price:.2f}</h2></div>
        """, unsafe_allow_html=True)

        c3.markdown(f"""
        <div style="background:{color};padding:15px;border-radius:10px;color:white;text-align:center">
        <h4>Upside / Downside</h4>
        <h2>{percent:.2f}%</h2>
        <p>₹ {diff:.2f}</p></div>
        """, unsafe_allow_html=True)

        st.markdown(f"### 📢 Signal: {signal}")

        # ---------------- CANDLESTICK ----------------
        st.subheader("📊 Candlestick Chart")

        fig = go.Figure(data=[go.Candlestick(
            x=df.index,
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close']
        )])

        st.plotly_chart(fig, use_container_width=True)

        # ---------------- RSI ----------------
        st.subheader("📉 RSI")

        df['RSI'] = calculate_rsi(df['Close'])

        fig_rsi = go.Figure()
        fig_rsi.add_scatter(x=df.index, y=df['RSI'])
        fig_rsi.add_hline(y=70)
        fig_rsi.add_hline(y=30)

        st.plotly_chart(fig_rsi, use_container_width=True)

        # ---------------- MACD ----------------
        st.subheader("📊 MACD")

        df['MACD'], df['Signal'] = calculate_macd(df['Close'])

        fig_macd = go.Figure()
        fig_macd.add_scatter(x=df.index, y=df['MACD'])
        fig_macd.add_scatter(x=df.index, y=df['Signal'])

        st.plotly_chart(fig_macd, use_container_width=True)

        # ---------------- FUNDAMENTALS ----------------
        st.subheader("📊 Fundamentals")

        info = stock.info

        f1, f2, f3, f4 = st.columns(4)
        f1.metric("Market Cap", format_cr(info.get("marketCap")))
        f2.metric("P/E", info.get("trailingPE"))
        f3.metric("Book Value", info.get("bookValue"))
        f4.metric("Dividend Yield", format_percent(info.get("dividendYield")))

        f5, f6, f7, f8 = st.columns(4)
        f5.metric("ROE", format_percent(info.get("returnOnEquity")))
        f6.metric("ROA", format_percent(info.get("returnOnAssets")))
        f7.metric("52W High", info.get("fiftyTwoWeekHigh"))
        f8.metric("52W Low", info.get("fiftyTwoWeekLow"))

    except Exception as e:
        st.error(f"Error: {e}")