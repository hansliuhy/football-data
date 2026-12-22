"""主入口：抓取 -> 清洗 -> 入库。运行 `python main.py`。"""
import sys

from config import COMPETITIONS, FOOTBALL_DATA_TOKEN
from db import connect, upsert
from ingest.football_data_org import FootballDataOrgClient
from clean.normalize import (
    TEAM_COLUMNS,
    STANDINGS_COLUMNS,
    MATCH_COLUMNS,
    standings_to_df,
    matches_to_df,
    teams_from_standings,
    teams_from_matches,
)


def main() -> None:
    if not FOOTBALL_DATA_TOKEN:
        print("❌ 缺少 FOOTBALL_DATA_TOKEN。")
        print("   1) 到 https://www.football-data.org 注册并复制 token")
        print("   2) 复制 .env.example 为 .env，把 token 填进去")
        sys.exit(1)

    client = FootballDataOrgClient()
    con = connect()

    for code, name in COMPETITIONS.items():
        try:
            con.execute(
                "INSERT OR REPLACE INTO competitions VALUES (?, ?)", [code, name]
            )

            season, standings_rows = client.get_standings(code)
            con_teams = teams_from_standings(standings_rows)
            standings_df = standings_to_df(standings_rows, code, season)
            upsert(con, "teams", con_teams[TEAM_COLUMNS])
            upsert(con, "standings", standings_df[STANDINGS_COLUMNS])

            matches = client.get_matches(code)
            match_teams = teams_from_matches(matches)
            matches_df = matches_to_df(matches, code)
            upsert(con, "teams", match_teams[TEAM_COLUMNS])
            upsert(con, "matches", matches_df[MATCH_COLUMNS])

            print(
                f"✅ {name} ({code})：积分榜 {len(standings_df)} 行，"
                f"比赛 {len(matches_df)} 场"
            )
        except Exception as e:  # 单个联赛失败不影响其他联赛
            print(f"⚠️ {name} ({code}) 更新失败：{e}")

    con.close()
    print("完成 ✅")


if __name__ == "__main__":
    main()
