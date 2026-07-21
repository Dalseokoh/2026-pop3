import json
from pathlib import Path

import pandas as pd
import streamlit as st
import altair as alt

st.set_page_config(page_title="도시별 연령 인구 순위", page_icon="📊", layout="wide")

DATA_PATH = Path(__file__).parent / "population_data.json"

@st.cache_data
def load_data():
    with open(DATA_PATH, encoding="utf-8") as f:
        raw = json.load(f)
    return raw

data = load_data()
cities = list(data.keys())

st.title("📊 2026년 6월 도시별 인구 최다 연령 TOP 10")
st.caption("서울특별시 · 부산광역시 · 대구광역시 · 광주광역시 · 대전광역시 — 행정안전부 주민등록 연령별 인구현황")

def age_label(age: int) -> str:
    return "100세 이상" if age == 100 else f"{age}세"

tabs = st.tabs(cities)

for tab, city in zip(tabs, cities):
    with tab:
        df = pd.DataFrame(data[city])
        df_sorted = df.sort_values("population", ascending=False).reset_index(drop=True)
        top10 = df_sorted.head(10).copy()
        top10.insert(0, "순위", range(1, 11))
        top10["연령"] = top10["age"].apply(age_label)
        top10["인구수"] = top10["population"].apply(lambda x: f"{x:,}명")

        col1, col2 = st.columns([1, 1.3])

        with col1:
            st.subheader(f"{city} TOP 10")
            st.dataframe(
                top10[["순위", "연령", "인구수"]],
                hide_index=True,
                use_container_width=True,
            )

        with col2:
            chart_df = top10.copy()
            chart_df["연령"] = pd.Categorical(chart_df["연령"], categories=chart_df["연령"], ordered=True)
            chart = (
                alt.Chart(chart_df)
                .mark_bar(color="#4C78A8")
                .encode(
                    x=alt.X("population:Q", title="인구수"),
                    y=alt.Y("연령:N", sort="-x", title="연령"),
                    tooltip=[alt.Tooltip("연령:N"), alt.Tooltip("population:Q", title="인구수", format=",")],
                )
                .properties(height=350)
            )
            st.altair_chart(chart, use_container_width=True)

st.divider()
st.markdown(
    "**참고**: 남녀 합계(계) 기준이며, 각 도시 전체(시 단위) 인구를 사용했습니다. "
    "데이터 출처: 행정안전부 주민등록 연령별 인구현황(2026년 6월)."
)
