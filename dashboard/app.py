"""Streamlit 看板：`streamlit run dashboard/app.py`。"""
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import streamlit as st

DB = Path(__file__).resolve().parent.parent / "db" / "football.duckdb"

st.set_page_config(page_title="足球数据看板", page_icon="⚽", layout="wide")
st.title("⚽ 足球数据看板")

if not DB.exists():
    st.warning("数据库还没生成。先在项目根目录运行 `python main.py`（记得在 `.env` 填 token）。")
    st.stop()

con = duckdb.connect(str(DB), read_only=True)

comps = con.execute("SELECT code, name FROM competitions ORDER BY code").fetchall()
if not comps:
    st.info("还没有数据，先运行 `python main.py`。")
    st.stop()

code_to_name = {c: n for c, n in comps}
choice = st.sidebar.selectbox(
    "选择联赛", list(code_to_name.keys()), format_func=lambda c: code_to_name[c]
)

st.header(f"积分榜 · {code_to_name[choice]}")
standings = con.execute(
    """
    SELECT s.position AS 排名, t.name AS 球队, s.played AS 赛,
           s.won AS 胜, s.draw AS 平, s.lost AS 负,
           s.goals_for AS 进球, s.goals_against AS 失球,
           s.goal_difference AS 净胜, s.points AS 积分
    FROM standings s JOIN teams t ON t.id = s.team_id
    WHERE s.competition_code = ? ORDER BY s.position
    """,
    [choice],
).df()
st.dataframe(standings, hide_index=True)

st.header("最近两轮")
now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
matches = con.execute(
    """
    WITH recent_rounds AS (
        SELECT matchday
        FROM matches
        WHERE competition_code = ? AND utc_date <= ?
        GROUP BY matchday
        ORDER BY MAX(utc_date) DESC
        LIMIT 2
    )
    SELECT m.matchday AS 轮次, m.utc_date AS 时间, th.name AS 主队, m.home_score AS 主,
           m.away_score AS 客, ta.name AS 客队, m.status AS 状态
    FROM matches m
    JOIN teams th ON th.id = m.home_team_id
    JOIN teams ta ON ta.id = m.away_team_id
    WHERE m.competition_code = ? AND m.matchday IN (SELECT matchday FROM recent_rounds)
    ORDER BY m.matchday, m.utc_date
    LIMIT 20
    """,
    [choice, now_utc, choice],
).df()
st.dataframe(matches, hide_index=True)

st.header("最近一轮比赛结果")
latest_round = con.execute(
    """
    SELECT matchday
    FROM matches
    WHERE competition_code = ? AND utc_date <= ?
    GROUP BY matchday
    ORDER BY MAX(utc_date) DESC
    LIMIT 1
    """,
    [choice, now_utc],
).fetchone()

if latest_round is None:
    st.info("暂无已进行的比赛")
else:
    latest_md = latest_round[0]
    st.caption(f"第 {latest_md} 轮")
    results = con.execute(
        """
        SELECT th.name AS 主队,
               CONCAT(COALESCE(CAST(m.home_score AS VARCHAR), '-'), ' - ',
                      COALESCE(CAST(m.away_score AS VARCHAR), '-')) AS 比分,
               ta.name AS 客队, m.utc_date AS 时间, m.status AS 状态
        FROM matches m
        JOIN teams th ON th.id = m.home_team_id
        JOIN teams ta ON ta.id = m.away_team_id
        WHERE m.competition_code = ? AND m.matchday = ?
        ORDER BY m.utc_date
        """,
        [choice, latest_md],
    ).df()
    st.dataframe(results, hide_index=True)
