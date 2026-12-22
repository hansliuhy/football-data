"""DuckDB 连接、建表、幂等写入。"""
import duckdb
from pathlib import Path

DB_PATH = Path(__file__).parent / "db" / "football.duckdb"

SCHEMA = """
CREATE TABLE IF NOT EXISTS competitions (
    code TEXT PRIMARY KEY,
    name TEXT
);
CREATE TABLE IF NOT EXISTS teams (
    id BIGINT PRIMARY KEY,
    name TEXT,
    short_name TEXT,
    tla TEXT,
    crest TEXT
);
CREATE TABLE IF NOT EXISTS standings (
    competition_code TEXT,
    season TEXT,
    position INTEGER,
    team_id BIGINT,
    played INTEGER,
    won INTEGER,
    draw INTEGER,
    lost INTEGER,
    points INTEGER,
    goals_for INTEGER,
    goals_against INTEGER,
    goal_difference INTEGER,
    PRIMARY KEY (competition_code, season, team_id)
);
CREATE TABLE IF NOT EXISTS matches (
    id BIGINT PRIMARY KEY,
    competition_code TEXT,
    season TEXT,
    matchday INTEGER,
    utc_date TIMESTAMP,
    status TEXT,
    home_team_id BIGINT,
    away_team_id BIGINT,
    home_score INTEGER,
    away_score INTEGER,
    winner TEXT
);
"""


def connect() -> duckdb.DuckDBPyConnection:
    """打开（或创建）数据库并确保表结构存在。"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_PATH))
    con.execute(SCHEMA)
    return con


def upsert(con: duckdb.DuckDBPyConnection, table: str, df) -> None:
    """按主键幂等写入：同一条记录重复运行只覆盖、不重复。"""
    con.register("new_rows", df)
    try:
        con.execute(f"INSERT OR REPLACE INTO {table} SELECT * FROM new_rows")
    finally:
        con.unregister("new_rows")
