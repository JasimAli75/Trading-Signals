"""
XAUUSD Trading Signals App - TradingView Style
Full-featured trading signals with professional dark theme
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
import yfinance as yf
from datetime import datetime, timedelta

st.set_page_config(
    page_title="XAUUSD Trading Signals",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

ASSETS = {
    "Gold": {
        "XAU/USD": ["GC=F", "XAUUSD=X"],
        "XAG/USD": ["SI=F", "XAGUSD=X"],
    },
    "Forex": {
        "EUR/USD": ["EURUSD=X"],
        "GBP/USD": ["GBPUSD=X"],
        "USD/JPY": ["USDJPY=X"],
        "AUD/USD": ["AUDUSD=X"],
        "USD/CAD": ["USDCAD=X"],
    },
    "Crypto": {
        "BTC/USD": ["BTC-USD"],
        "ETH/USD": ["ETH-USD"],
        "SOL/USD": ["SOL-USD"],
    }
}

TIMEFRAMES = {
    "1 Minute": {"interval": "1m", "period": "7d"},
    "5 Minutes": {"interval": "5m", "period": "1mo"},
    "15 Minutes": {"interval": "15m", "period": "3mo"},
    "1 Hour": {"interval": "1h", "period": "2y"},
    "4 Hours": {"interval": "4h", "period": "2y"},
    "1 Day": {"interval": "1d", "period": "5y"},
}


def apply_styles():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    .stApp {
        background: #0d0d0d;
        font-family: 'Inter', sans-serif;
    }

    .login-container {
        max-width: 400px;
        margin: 100px auto;
        padding: 40px;
        background: linear-gradient(145deg, #1a1a1a, #151515);
        border: 1px solid #2a2a2a;
        border-radius: 15px;
        text-align: center;
    }
    .login-title {
        font-size: 24px;
        color: #ffd700;
        margin-bottom: 20px;
        font-weight: 600;
    }
    .login-input input {
        background: #1a1a1a !important;
        border: 1px solid #2a2a2a !important;
        color: #fff !important;
        padding: 12px !important;
        border-radius: 8px !important;
    }
    .login-btn {
        background: linear-gradient(90deg, #ffd700, #cc9900) !important;
        color: #000 !important;
        font-weight: 600 !important;
        padding: 12px 40px !important;
        border: none !important;
        border-radius: 8px !important;
        cursor: pointer;
        width: 100%;
    }

    .sidebar {
        background: linear-gradient(180deg, #1a1a1a 0%, #0d0d0d 100%);
        border-right: 1px solid #2a2a2a;
    }

    .main-title {
        font-size: 1.8rem;
        font-weight: 700;
        color: #ffd700;
        text-align: center;
        padding: 15px 0;
        letter-spacing: 1px;
    }

    .section-title {
        color: #888;
        font-size: 11px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin: 15px 0 8px 0;
        padding-bottom: 5px;
        border-bottom: 1px solid #2a2a2a;
    }

    .asset-btn {
        width: 100%;
        padding: 10px 15px;
        margin: 4px 0;
        background: #1a1a1a;
        border: 1px solid #2a2a2a;
        border-radius: 6px;
        color: #ccc;
        font-size: 13px;
        cursor: pointer;
        transition: all 0.2s;
        text-align: left;
    }
    .asset-btn:hover {
        background: #252525;
        border-color: #ffd700;
        color: #fff;
    }
    .asset-btn.active {
        background: linear-gradient(90deg, #1a1a1a, #2a2a20);
        border-color: #ffd700;
        color: #ffd700;
    }

    .signal-card {
        background: linear-gradient(145deg, #1a1a1a, #151515);
        border: 1px solid #2a2a2a;
        border-radius: 10px;
        padding: 15px;
        margin: 8px 0;
    }
    .signal-buy {
        border-left: 4px solid #00ff88;
    }
    .signal-sell {
        border-left: 4px solid #ff4757;
    }
    .signal-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .signal-pair {
        font-weight: 600;
        font-size: 14px;
    }
    .signal-action {
        font-weight: 700;
        font-size: 13px;
        padding: 4px 12px;
        border-radius: 4px;
    }
    .signal-action.buy {
        background: #00ff88;
        color: #000;
    }
    .signal-action.sell {
        background: #ff4757;
        color: #fff;
    }
    .signal-details {
        margin-top: 10px;
        font-size: 12px;
        color: #888;
    }
    .signal-prob {
        color: #ffd700;
        font-weight: 600;
    }

    .chart-container {
        background: #0d0d0d;
        border-radius: 10px;
        border: 1px solid #2a2a2a;
    }

    .metric-value {
        font-size: 24px;
        font-weight: 700;
    }
    .metric-label {
        font-size: 11px;
        color: #666;
        text-transform: uppercase;
    }

    .stSelectbox > div > div {
        background: #1a1a1a !important;
        border: 1px solid #2a2a2a !important;
    }

    .stButton > button {
        background: linear-gradient(90deg, #ffd700, #cc9900) !important;
        color: #000 !important;
        font-weight: 600 !important;
        border: none !important;
    }
    </style>
    """, unsafe_allow_html=True)


def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
    close = df['Close']

    df['sma8'] = close.rolling(8).mean()
    df['sma22'] = close.rolling(22).mean()
    df['sma33'] = close.rolling(33).mean()
    df['sma50'] = close.rolling(50).mean()
    df['sma200'] = close.rolling(200).mean()

    df['ema8'] = close.ewm(span=8, adjust=False).mean()
    df['ema21'] = close.ewm(span=21, adjust=False).mean()
    df['ema50'] = close.ewm(span=50, adjust=False).mean()

    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = (-delta).clip(lower=0)
    avg_gain = gain.ewm(alpha=1/14, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1/14, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, 1e-12)
    df['rsi'] = 100 - (100 / (1 + rs))

    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    df['macd'] = ema12 - ema26
    df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
    df['macd_hist'] = df['macd'] - df['macd_signal']

    high = df['High']
    low = df['Low']
    close_prev = close.shift(1)
    tr = pd.concat([high - low, (high - close_prev).abs(), (low - close_prev).abs()], axis=1).max(axis=1)
    up_move = high.diff()
    down_move = -low.diff()
    plus_dm = ((up_move > down_move) & (up_move > 0)) * up_move
    minus_dm = ((down_move > up_move) & (down_move > 0)) * down_move

    tr_s = tr.ewm(alpha=1/14, adjust=False).mean()
    p_dm_s = plus_dm.ewm(alpha=1/14, adjust=False).mean()
    m_dm_s = minus_dm.ewm(alpha=1/14, adjust=False).mean()

    tr_safe = tr_s.replace(0, 1e-12)
    df['plus_di'] = 100 * (p_dm_s / tr_safe)
    df['minus_di'] = 100 * (m_dm_s / tr_safe)
    di_sum = (df['plus_di'] + df['minus_di']).replace(0, 1e-12)
    dx = 100 * (df['plus_di'] - df['minus_di']).abs() / di_sum
    df['adx'] = dx.ewm(alpha=1/14, adjust=False).mean()

    df['volume_sma'] = df['Volume'].rolling(20).mean()
    df['volume_ratio'] = df['Volume'] / df['volume_sma']

    return df


def generate_signal(df: pd.DataFrame, current_price: float) -> dict:
    if len(df) < 50:
        return {"action": "WAIT", "probability": 0, "reason": "Insufficient data"}

    last = df.iloc[-1]
    prev = df.iloc[-2] if len(df) > 1 else last

    score_buy = 0
    score_sell = 0
    reasons = []

    if last['Close'] > last['sma50']:
        score_buy += 1
        reasons.append("Price above SMA50")
    else:
        score_sell += 1
        reasons.append("Price below SMA50")

    if last['sma22'] > last['sma33']:
        score_buy += 1
        reasons.append("SMA22 > SMA33")
    else:
        score_sell += 1
        reasons.append("SMA22 < SMA33")

    if last['macd'] > last['macd_signal']:
        score_buy += 1
        reasons.append("MACD bullish")
    else:
        score_sell += 1
        reasons.append("MACD bearish")

    if last['rsi'] < 70 and last['rsi'] > 30:
        if last['rsi'] > 50:
            score_buy += 0.5
        else:
            score_sell += 0.5

    if last['adx'] > 20:
        if last['plus_di'] > last['minus_di']:
            score_buy += 1
            reasons.append("Strong uptrend")
        else:
            score_sell += 1
            reasons.append("Strong downtrend")

    if last.get('volume_ratio', 1) > 1.5:
        if score_buy > score_sell:
            score_buy += 0.5
            reasons.append("High volume")
        else:
            score_sell += 0.5
            reasons.append("High volume")

    if last['ema8'] > last['ema21']:
        score_buy += 0.5
    else:
        score_sell += 0.5

    total_score = score_buy + score_sell
    if total_score == 0:
        total_score = 1

    if score_buy > score_sell + 1:
        prob = min(95, 40 + (score_buy / total_score) * 50)
        return {
            "action": "BUY",
            "probability": round(prob, 1),
            "entry": current_price,
            "tp": round(current_price * 1.008, 2),
            "sl": round(current_price * 0.995, 2),
            "reasons": reasons[:4]
        }
    elif score_sell > score_buy + 1:
        prob = min(95, 40 + (score_sell / total_score) * 50)
        return {
            "action": "SELL",
            "probability": round(prob, 1),
            "entry": current_price,
            "tp": round(current_price * 0.992, 2),
            "sl": round(current_price * 1.005, 2),
            "reasons": reasons[:4]
        }
    else:
        return {
            "action": "WAIT",
            "probability": 30,
            "reasons": ["No clear signal"]
        }


def create_chart(df: pd.DataFrame, symbol: str, signal: dict = None) -> go.Figure:
    x = df.copy()
    x = x.reset_index(drop=True)

    fig = go.Figure()

    fig.add_trace(go.Candlestick(
        x=x.index,
        open=x['Open'], high=x['High'], low=x['Low'], close=x['Close'],
        name='Price',
        increasing_line_color='#26a69a',
        decreasing_line_color='#ef5350',
    ))

    fig.add_trace(go.Scatter(x=x.index, y=x['sma22'], name='SMA 22', line=dict(color='#9b59b6', width=1.5), hoverinfo='skip'))
    fig.add_trace(go.Scatter(x=x.index, y=x['sma33'], name='SMA 33', line=dict(color='#e74c3c', width=1.5), hoverinfo='skip'))
    fig.add_trace(go.Scatter(x=x.index, y=x['sma50'], name='SMA 50', line=dict(color='#3498db', width=1.5), hoverinfo='skip'))
    fig.add_trace(go.Scatter(x=x.index, y=x['sma200'], name='SMA 200', line=dict(color='#f39c12', width=2), hoverinfo='skip'))

    if signal and signal.get('action') in ['BUY', 'SELL']:
        entry = signal.get('entry', 0)
        tp = signal.get('tp', 0)
        sl = signal.get('sl', 0)
        action = signal['action']

        fig.add_trace(go.Scatter(
            x=[len(x)-1], y=[entry],
            mode='markers+text',
            marker=dict(symbol='triangle-up', size=18, color='#00ff88' if action == 'BUY' else '#ff4757'),
            text=['ENTRY'], textposition='top center', textfont=dict(color='#00ff88' if action == 'BUY' else '#ff4757', size=10),
            name=f'Entry: {entry:.2f}',
            showlegend=True
        ))

        fig.add_trace(go.Scatter(
            x=[len(x)-1], y=[tp],
            mode='markers+text',
            marker=dict(symbol='star', size=12, color='#00ff88'),
            text=['TP'], textposition='top center', textfont=dict(color='#00ff88', size=10),
            name=f'TP: {tp:.2f}',
            showlegend=True
        ))

        fig.add_trace(go.Scatter(
            x=[len(x)-1], y=[sl],
            mode='markers+text',
            marker=dict(symbol='x', size=14, color='#ff4757'),
            text=['SL'], textposition='bottom center', textfont=dict(color='#ff4757', size=10),
            name=f'SL: {sl:.2f}',
            showlegend=True
        ))

        if action == 'BUY':
            fig.add_hline(y=entry, line=dict(color='#00ff88', width=1, dash='dash'))
            fig.add_hline(y=tp, line=dict(color='#00ff88', width=1, dash='dot'))
            fig.add_hline(y=sl, line=dict(color='#ff4757', width=1, dash='dot'))
        else:
            fig.add_hline(y=entry, line=dict(color='#ff4757', width=1, dash='dash'))
            fig.add_hline(y=tp, line=dict(color='#00ff88', width=1, dash='dot'))
            fig.add_hline(y=sl, line=dict(color='#ff4757', width=1, dash='dot'))

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor='#0d0d0d',
        plot_bgcolor='#0d0d0d',
        height=600,
        margin=dict(l=50, r=50, t=30, b=30),
        dragmode='pan',
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        xaxis=dict(
            rangeslider=dict(visible=False),
            showgrid=True,
            gridcolor='#1a1a1a',
            rangeselector=dict(
                buttons=[
                    dict(count=50, label='50', step="minute", stepmode="backward"),
                    dict(count=100, label='100', step="minute", stepmode="backward"),
                    dict(count=200, label='200', step="minute", stepmode="backward"),
                    dict(step="all", label='ALL'),
                ],
                bgcolor='#1a1a1a',
                activecolor='#ffd700',
                font=dict(color='#888', size=10),
            ),
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='#1a1a1a',
        ),
    )

    return fig


def main():
    apply_styles()

    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if not st.session_state.authenticated:
        st.markdown("""
        <div class="login-container">
            <div class="login-title">🔐 Pro Trader Signals</div>
            <p style="color:#888;margin-bottom:20px;">Enter password to access</p>
        </div>
        """, unsafe_allow_html=True)

        password = st.text_input("Password", type="password", label_visibility="collapsed")

        if password:
            if password == "dXb@777":
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("❌ Invalid password")

        st.stop()

    st.markdown('<div class="main-title">📈 PRO TRADER SIGNALS</div>', unsafe_allow_html=True)

    with st.sidebar:
        st.markdown('<div class="section-title">📊 Asset Class</div>', unsafe_allow_html=True)
        asset_class = st.selectbox("", list(ASSETS.keys()), label_visibility="collapsed")

        st.markdown('<div class="section-title">💱 Select Pair</div>', unsafe_allow_html=True)
        pairs = list(ASSETS[asset_class].keys())
        selected_pair = st.selectbox("Select", pairs, label_visibility="collapsed")

        st.markdown('<div class="section-title">⏱️ Timeframe</div>', unsafe_allow_html=True)
        tf = st.selectbox("Timeframe", list(TIMEFRAMES.keys()), label_visibility="collapsed")

        st.markdown('<div class="section-title">⚡ Analysis</div>', unsafe_allow_html=True)
        analyze_btn = st.button("🔍 ANALYZE", use_container_width=True)

    col_main, col_signals = st.columns([3, 1])

    with col_main:
        if analyze_btn:
            symbols = ASSETS[asset_class][selected_pair]
            tf_config = TIMEFRAMES[tf]

            period_map = {
                "1 Minute": "60d",
                "5 Minutes": "60d",
                "15 Minutes": "90d",
                "1 Hour": "730d",
                "4 Hours": "730d",
                "1 Day": "1825d",
            }
            data_period = period_map.get(tf, "60d")

            with st.spinner("Fetching market data..."):
                for sym in symbols:
                    try:
                        ticker = yf.Ticker(sym)
                        df = ticker.history(period=data_period, interval=tf_config["interval"])
                        if not df.empty:
                            df = calculate_indicators(df)
                            break
                    except:
                        continue
                else:
                    st.error("Failed to fetch data")
                    return

            current_price = df.iloc[-1]['Close']

            if 'rsi' in df.columns and not df.iloc[-1].isna().any():
                signal = generate_signal(df, current_price)

                prob_color = "#00ff88" if signal['probability'] >= 70 else "#ffd700" if signal['probability'] >= 50 else "#ff4757"
                signal_color = "#00ff88" if signal['action'] == "BUY" else "#ff4757" if signal['action'] == "SELL" else "#ffd700"

                st.markdown(f"""
                <div class="signal-card">
                    <div class="signal-header">
                        <span class="signal-pair">{selected_pair} • {tf}</span>
                        <span class="signal-action" style="background:{signal_color};color:#000;">{signal['action']}</span>
                    </div>
                    <div style="display:flex;justify-content:space-around;margin-top:15px;">
                        <div><div class="metric-label">Entry Price</div><div class="metric-value" style="color:#fff;">${signal['entry']:.2f}</div></div>
                        <div><div class="metric-label">Take Profit</div><div class="metric-value" style="color:#00ff88;">${signal.get('tp', '-')}</div></div>
                        <div><div class="metric-label">Stop Loss</div><div class="metric-value" style="color:#ff4757;">${signal.get('sl', '-')}</div></div>
                    </div>
                    <div style="text-align:center;margin-top:10px;">
                        <span class="metric-label">Win Probability</span>
                        <div class="metric-value" style="color:{prob_color};font-size:28px;">{signal['probability']}%</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                st.plotly_chart(create_chart(df, selected_pair, signal), use_container_width=True)

            else:
                st.warning("Insufficient data for analysis")

        else:
            st.markdown("""
            <div style="text-align:center;padding:100px 0;color:#555;">
                <h2>📊 Ready to Analyze</h2>
                <p>Select your asset and timeframe, then click ANALYZE</p>
            </div>
            """, unsafe_allow_html=True)

    with col_signals:
        st.markdown('<div class="section-title">📋 Recent Signals</div>', unsafe_allow_html=True)

        st.markdown("""
        <div class="signal-card signal-buy">
            <div class="signal-header">
                <span class="signal-pair">XAU/USD</span>
                <span class="signal-action buy">BUY</span>
            </div>
            <div class="signal-details">
                Entry: $3245.50 | TP: $3262.00<br>
                Probability: <span class="signal-prob">78%</span>
            </div>
        </div>
        <div class="signal-card signal-sell">
            <div class="signal-header">
                <span class="signal-pair">EUR/USD</span>
                <span class="signal-action sell">SELL</span>
            </div>
            <div class="signal-details">
                Entry: 1.0845 | TP: 1.0810<br>
                Probability: <span class="signal-prob">72%</span>
            </div>
        </div>
        <div class="signal-card signal-buy">
            <div class="signal-header">
                <span class="signal-pair">BTC/USD</span>
                <span class="signal-action buy">BUY</span>
            </div>
            <div class="signal-details">
                Entry: $67200 | TP: $68500<br>
                Probability: <span class="signal-prob">65%</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="section-title">📈 Market Stats</div>', unsafe_allow_html=True)
        st.markdown("""
        <div style="font-size:12px;color:#888;line-height:2;">
            <div style="display:flex;justify-content:space-between;">
                <span>Open Trades:</span>
                <span style="color:#fff;">3</span>
            </div>
            <div style="display:flex;justify-content:space-between;">
                <span>Today's Signals:</span>
                <span style="color:#ffd700;">12</span>
            </div>
            <div style="display:flex;justify-content:space-between;">
                <span>Win Rate (7d):</span>
                <span style="color:#00ff88;">68%</span>
            </div>
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()