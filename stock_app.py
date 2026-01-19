import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

# --- 페이지 설정 ---
st.set_page_config(page_title="전박사의 투자 대시보드", layout="wide", page_icon="📈")

# --- 사이드바 ---
with st.sidebar:
    st.header("⚙️ 분석 설정")
    st.markdown("---")
    period_option = st.selectbox(
        "차트 조회 기간", 
        ("1개월", "3개월", "6개월", "1년", "3년", "5년", "전체")
    )
    period_map = {
        "1개월": "1mo", "3개월": "3mo", "6개월": "6mo", 
        "1년": "1y", "3년": "3y", "5년": "5y", "전체": "max"
    }
    selected_period = period_map[period_option]
    st.info("💡 **전박사의 팁:** \n단타는 3개월, 장투는 3년 이상 흐름을 보세요.")

# --- 메인 타이틀 ---
st.title("📈 전박사의 글로벌 마켓 & AI 리포트")
st.markdown("### 데이터로 분석하는 미래 가치 (Wall Street Consensus)")

# --- 탭 구성 ---
tab1, tab2, tab3 = st.tabs(["🇺🇸 미국 주식 분석", "🇰🇷 한국 주식 분석", "🪙 코인 시세"])

# ==========================================
# [핵심] 미래 가치 분석 함수
# ==========================================
def analyze_stock(ticker, name, is_crypto=False):
    try:
        stock = yf.Ticker(ticker)
        
        # 1. 차트 데이터 로딩
        df = stock.history(period=selected_period)
        
        # 정보 가져오기 (에러 방지 처리)
        info = stock.info
        current_price = df['Close'].iloc[-1]
        
        # 전일 대비 등락
        if len(df) >= 2:
            prev_close = df['Close'].iloc[-2]
            change = current_price - prev_close
            pct_change = (change / prev_close) * 100
        else:
            change = 0; pct_change = 0

        # --- [섹션 1] 시세 브리핑 ---
        col1, col2, col3 = st.columns([1, 2, 1])
        with col1:
            st.metric(
                label="현재가",
                value=f"{current_price:,.2f}",
                delta=f"{change:,.2f} ({pct_change:.2f}%)"
            )
        
        # 차트 그리기
        fig = go.Figure(data=[go.Candlestick(
            x=df.index, open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'],
            increasing_line_color='red', decreasing_line_color='blue'
        )])
        fig.update_layout(height=400, margin=dict(t=20, b=20), xaxis_rangeslider_visible=False)
        st.plotly_chart(fig, use_container_width=True)

        # --- [섹션 2] 전박사의 미래 가치 분석 (핵심!) ---
        st.markdown("### 📊 전박사의 종목 심층 분석 리포트")
        st.divider()

        if is_crypto:
            st.warning("⚠️ 암호화폐는 변동성이 매우 크며, 기관의 목표 주가 데이터가 제공되지 않습니다.")
            # 코인용 간단 정보만 표시
            c1, c2 = st.columns(2)
            with c1:
                vol_24h = info.get('volume24Hr', 'N/A')
                st.write(f"**24시간 거래량:** {vol_24h}")
            with c2:
                circ_supply = info.get('circulatingSupply', 'N/A')
                st.write(f"**유통 공급량:** {circ_supply}")
                
        else:
            # 주식 전용 분석 (미국/한국)
            col_a, col_b, col_c = st.columns(3)
            
            # 1. 월가 투자의견 (Recommendation)
            with col_a:
                st.markdown("#### 1. 전문가 투자의견")
                recommendation = info.get('recommendationKey', 'none').upper()
                target_mean = info.get('targetMeanPrice', 0)
                
                if recommendation in ['STRONG_BUY', 'BUY']:
                    st.success(f"🟢 {recommendation} (매수 추천)")
                elif recommendation == 'HOLD':
                    st.warning(f"🟡 {recommendation} (보유/관망)")
                elif recommendation in ['SELL', 'UNDERPERFORM']:
                    st.error(f"🔴 {recommendation} (매도 의견)")
                else:
                    st.info("⚪ 의견 없음")
                
                num_analysts = info.get('numberOfAnalystOpinions', 0)
                st.caption(f"참여 애널리스트: {num_analysts}명")

            # 2. 상승 여력 분석 (Upside Potential)
            with col_b:
                st.markdown("#### 2. 목표 주가 괴리율")
                if target_mean > 0:
                    upside = ((target_mean - current_price) / current_price) * 100
                    st.metric("월가 평균 목표가", f"{target_mean:,.2f}", f"{upside:.2f}% 예상")
                    if upside > 0:
                        st.write("🚀 추가 상승 여력이 있습니다.")
                    else:
                        st.write("📉 현재가보다 목표가가 낮습니다.")
                else:
                    st.write("목표가 데이터가 없습니다.")

            # 3. 기업 체력 (Fundamentals)
            with col_c:
                st.markdown("#### 3. 기업 펀더멘털")
                rev_growth = info.get('revenueGrowth', 0)
                margins = info.get('profitMargins', 0)
                
                st.write(f"**매출 성장률:** {rev_growth*100:.1f}%")
                st.write(f"**순이익률:** {margins*100:.1f}%")
                
                if rev_growth > 0.1:
                    st.caption("✨ 고성장 중인 기업입니다.")
                elif rev_growth < 0:
                    st.caption("⚠️ 역성장 주의 필요")

            # 추가 정보 (사업 개요)
            with st.expander(f"📖 {name} 사업 개요 및 요약 읽기"):
                summary = info.get('longBusinessSummary', "정보가 없습니다.")
                st.write(summary)

    except Exception as e:
        st.error(f"데이터 분석 중 오류가 발생했습니다. 티커를 확인해주세요. ({e})")

# ==========================================
# [탭 1] 미국 주식
# ==========================================
with tab1:
    col1, col2 = st.columns([1, 4])
    with col1:
        us_ticker = st.text_input("티커 (예: TSLA, AAPL, NVDA)", value="TSLA").upper()
    
    if us_ticker:
        analyze_stock(us_ticker, us_ticker, is_crypto=False)

# ==========================================
# [탭 2] 한국 주식
# ==========================================
with tab2:
    col1, col2 = st.columns([1, 4])
    with col1:
        kr_input = st.text_input("종목코드 (예: 005930.KS)", value="005930.KS").upper()
        st.caption("코스피: .KS / 코스닥: .KQ")
    
    if kr_input:
        analyze_stock(kr_input, "한국주식", is_crypto=False)

# ==========================================
# [탭 3] 코인
# ==========================================
with tab3:
    coin = st.selectbox("코인 선택", ["BTC-USD", "ETH-USD", "XRP-USD", "SOL-USD", "DOGE-USD"])
    analyze_stock(coin, coin.split("-")[0], is_crypto=True)

# --- 푸터 ---
st.divider()
st.markdown("<p style='text-align: center; color: grey;'>ⓒ 2026 Developed by <b>Dr. Jeon</b> | Powered by Yahoo Finance</p>", unsafe_allow_html=True)
