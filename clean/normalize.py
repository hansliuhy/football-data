"""把 API 原始 JSON 转成与数据库表结构一一对应的 DataFrame。"""
import pandas as pd

TEAM_COLUMNS = ["id", "name", "short_name", "tla", "crest"]
STANDINGS_COLUMNS = [
    "competition_code", "season", "position", "team_id", "played",
    "won", "draw", "lost", "points", "goals_for", "goals_against", "goal_difference",
]
MATCH_COLUMNS = [
    "id", "competition_code", "season", "matchday", "utc_date", "status",
    "home_team_id", "away_team_id", "home_score", "away_score", "winner",
]


def _team_record(t: dict) -> dict:
    return {
        "id": t.get("id"),
        "name": t.get("name"),
        "short_name": t.get("shortName"),
        "tla": t.get("tla"),
        "crest": t.get("crest"),
    }


def teams_from_standings(rows: list[dict]) -> pd.DataFrame:
    records = [
        _team_record(r.get("team") or {})
        for r in rows
        if (r.get("team") or {}).get("id") is not None
    ]
    return pd.DataFrame(records, columns=TEAM_COLUMNS).drop_duplicates("id")


def teams_from_matches(matches: list[dict]) -> pd.DataFrame:
    records = []
    for m in matches:
        for side in ("homeTeam", "awayTeam"):
            t = m.get(side) or {}
            if t.get("id") is not None:
                records.append(_team_record(t))
    return pd.DataFrame(records, columns=TEAM_COLUMNS).drop_duplicates("id")


def standings_to_df(rows: list[dict], competition_code: str, season: str) -> pd.DataFrame:
    records = []
    for r in rows:
        t = r.get("team") or {}
        records.append({
            "competition_code": competition_code,
            "season": season,
            "position": r.get("position"),
            "team_id": t.get("id"),
            "played": r.get("playedGames"),
            "won": r.get("won"),
            "draw": r.get("draw"),
            "lost": r.get("lost"),
            "points": r.get("points"),
            "goals_for": r.get("goalsFor"),
            "goals_against": r.get("goalsAgainst"),
            "goal_difference": r.get("goalDifference"),
        })
    return pd.DataFrame(records, columns=STANDINGS_COLUMNS)


def matches_to_df(matches: list[dict], competition_code: str) -> pd.DataFrame:
    records = []
    for m in matches:
        season = m.get("season") or {}
        home = m.get("homeTeam") or {}
        away = m.get("awayTeam") or {}
        score = m.get("score") or {}
        ft = score.get("fullTime") or {}
        records.append({
            "id": m.get("id"),
            "competition_code": competition_code,
            "season": str(season.get("id") or ""),
            "matchday": m.get("matchday"),
            "utc_date": m.get("utcDate"),
            "status": m.get("status"),
            "home_team_id": home.get("id"),
            "away_team_id": away.get("id"),
            "home_score": ft.get("home"),
            "away_score": ft.get("away"),
            "winner": score.get("winner"),
        })
    df = pd.DataFrame(records, columns=MATCH_COLUMNS)
    if not df.empty:
        df["utc_date"] = pd.to_datetime(df["utc_date"], errors="coerce")
        for col in ("matchday", "home_score", "away_score"):
            df[col] = df[col].astype("Int64")
    return df
