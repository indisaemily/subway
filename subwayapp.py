from datetime import date
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
import streamlit as st

인증키 = st.secrets["seoulkey"]

plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False

st.set_page_config(
    page_title="서울시 지하철 승하차 인원 분석",
    page_icon="🚇",
    layout="wide",
)

st.markdown(
    """
    <style>
        .stApp {
            background-color: #f8fafc;
        }
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
        }
        .section-title {
            font-size: 1.15rem;
            font-weight: 700;
            color: #1e293b;
            margin-top: 1.2rem;
            margin-bottom: 0.8rem;
            display: flex;
            align-items: center;
            gap: 0.45rem;
        }
        div[data-testid="stMetric"] {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 18px 22px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }
        div[data-testid="stMetric"] label {
            color: #64748b !important;
            font-size: 0.85rem !important;
            font-weight: 500 !important;
        }
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
            color: #0f172a !important;
            font-size: 1.85rem !important;
            font-weight: 700 !important;
        }
        .rank-card {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 18px 22px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }
        .rank-1 {
            border-left: 4px solid #eab308;
        }
        .rank-2 {
            border-left: 4px solid #94a3b8;
        }
        .rank-3 {
            border-left: 4px solid #3b82f6;
        }
        .rank-badge {
            font-size: 0.85rem;
            font-weight: 700;
            color: #475569;
            margin-bottom: 6px;
        }
        .rank-station {
            font-size: 1.35rem;
            font-weight: 800;
            color: #0f172a;
            margin-bottom: 6px;
        }
        .rank-count {
            font-size: 1.05rem;
            font-weight: 700;
            color: #1e293b;
        }
        .chart-card {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 16px 18px 8px 18px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }
    </style>
    """,
    unsafe_allow_html=True,
)

if not 인증키:
    st.error(".env 파일에서 seoulkey를 찾을 수 없습니다. `.env` 파일 위치와 변수명을 확인해 주세요.")
    st.stop()

with st.sidebar:
    st.markdown("### 🗓️ 조회 설정")
    selected_date = st.date_input("사용일자 선택", value=date.today())

use_ymd = selected_date.strftime("%Y%m%d")

st.markdown(
    "<h1 style='text-align: center; color: #0f172a; margin-bottom: 0.5rem;'>서울시 지하철 역별 승하차 인원 분석</h1>",
    unsafe_allow_html=True,
)

with st.expander("프로젝트 설명서 보기(클릭해 보세요)"):
    st.write("1. 데이터 조회: 서울 열린데이터광장 CardSubwayStatsNew API로 선택한 일자의 역·노선별 승하차 인원을 불러옵니다.")
    st.write("2. 주요 분석: 수집 데이터 품질 확인, 총승객수 요약 통계, 상위 3개 역 순위를 한눈에 제공합니다.")
    st.write("3. 시각화 활용: 상위 10개 역(호선)의 승차·하차·총승객수를 이중축 그래프로 비교할 수 있습니다.")
    st.info("README.md 파일에서 더 자세한 설명을 볼 수 있습니다. (오른쪽 상단 깃허브 아이콘 클릭)")

st.divider()

formatted_date = f"{use_ymd[:4]}년 {int(use_ymd[4:6])}월 {int(use_ymd[6:8])}일"
st.markdown(f"### [ 사용일자 : {formatted_date} ]")

url = f"http://openapi.seoul.go.kr:8088/{인증키}/json/CardSubwayStatsNew/1/1000/{use_ymd}"
response = requests.get(url)
data = response.json()

if (
    "CardSubwayStatsNew" not in data
    or "row" not in data["CardSubwayStatsNew"]
    or len(data["CardSubwayStatsNew"]["row"]) == 0
):
    st.warning("해당 사용일자의 데이터가 없습니다. 다른 날짜를 선택해주세요.")
    st.stop()

rows = data["CardSubwayStatsNew"]["row"]

df = pd.DataFrame(rows)
df["GTON_TNOPE"] = pd.to_numeric(df["GTON_TNOPE"], errors="coerce")
df["GTOFF_TNOPE"] = pd.to_numeric(df["GTOFF_TNOPE"], errors="coerce")

# 1. 데이터 기본 정보
st.markdown('<div class="section-title">📊 데이터 기본 정보</div>', unsafe_allow_html=True)
col1, col2, col3 = st.columns(3)
col1.metric("총 수집된 역/노선 수", f"{len(df):,} 개")
col2.metric("결측치", f"{df.isnull().sum().sum():,} 개")
col3.metric("중복 행", f"{df.duplicated().sum():,} 개")

df["총승객수"] = df["GTON_TNOPE"] + df["GTOFF_TNOPE"]

# 2. 총승객수 통계 요약
st.markdown('<div class="section-title">📈 총승객수 통계 요약</div>', unsafe_allow_html=True)
col4, col5, col6 = st.columns(3)
col4.metric("최대 총승객수", f"{df['총승객수'].max():,.0f} 명")
col5.metric("최소 총승객수", f"{df['총승객수'].min():,.0f} 명")
col6.metric("평균 총승객수", f"{df['총승객수'].mean():,.0f} 명")

# 3. 역명별 총승객수 상위 3개 역
top3 = df.groupby("SBWY_STNS_NM")["총승객수"].sum().sort_values(ascending=False).head(3)
st.markdown('<div class="section-title">🏆 역명별 총승객수 상위 3개 역</div>', unsafe_allow_html=True)

medals = ["🥇", "🥈", "🥉"]
top3_cols = st.columns(3)
for idx, (station, total) in enumerate(top3.items()):
    rank_class = f"rank-{idx + 1}"
    medal = medals[idx] if idx < len(medals) else ""
    with top3_cols[idx]:
        st.markdown(
            f"""
            <div class="rank-card {rank_class}">
                <div class="rank-badge">{medal} {idx + 1}위</div>
                <div class="rank-station">{station}</div>
                <div class="rank-count">{total:,.0f}명</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# 4. 역명(호선명) 승하차 인원 상위 10개 시각화
st.markdown('<div class="section-title">📉 역명(호선명) 승하차 인원 상위 10개 시각화</div>', unsafe_allow_html=True)

df["역명(호선명)"] = df["SBWY_STNS_NM"] + "(" + df["SBWY_ROUT_LN_NM"] + ")"
grouped = df.groupby("역명(호선명)", as_index=False)[["GTON_TNOPE", "GTOFF_TNOPE", "총승객수"]].sum()
top10 = grouped.sort_values(by="총승객수", ascending=False).head(10)

fig, ax1 = plt.subplots(figsize=(14, 6.5))
fig.patch.set_facecolor("white")
ax1.set_facecolor("white")

x = np.arange(len(top10))
bars = ax1.bar(x, top10["총승객수"], width=0.72, color="#8ecae6", edgecolor="none", label="총승객수")
ax1.set_ylabel("총승객수", fontsize=11, fontweight="bold", color="#334155")
ax1.yaxis.grid(True, linestyle="--", alpha=0.45)
ax1.spines["top"].set_visible(False)

ax2 = ax1.twinx()
line1 = ax2.plot(x, top10["GTON_TNOPE"], marker="o", linewidth=2, markersize=6, color="#f59e0b", label="승차총승객수")
line2 = ax2.plot(x, top10["GTOFF_TNOPE"], marker="s", linewidth=2, markersize=6, color="#2563eb", label="하차총승객수")
ax2.set_ylabel("승하차 승객수", fontsize=11, fontweight="bold", color="#334155")
ax2.set_yticks(np.arange(0, 140001, 20000))
ax2.set_ylim(0, 140000)
ax2.spines["top"].set_visible(False)

ax1.set_xticks(x)
ax1.set_xticklabels(top10["역명(호선명)"], rotation=35, ha="right", fontsize=10)

handles1, labels1 = ax1.get_legend_handles_labels()
handles2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(
    handles1 + handles2,
    labels1 + labels2,
    loc="upper right",
    frameon=True,
    facecolor="white",
    edgecolor="#e2e8f0",
)

plt.title(f"[{formatted_date}] 지하철 역명(호선명) 기준 승하차 인원 상위 10개 항목", fontsize=13, fontweight="bold", pad=14)
plt.tight_layout()
st.pyplot(fig)
