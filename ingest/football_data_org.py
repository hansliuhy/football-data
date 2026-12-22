"""Football-Data.org (v4) 客户端。"""
import requests

from config import FOOTBALL_DATA_BASE, FOOTBALL_DATA_TOKEN


class FootballDataOrgClient:
    def __init__(self, token: str = FOOTBALL_DATA_TOKEN):
        self.token = token
        self.headers = {"X-Auth-Token": token}

    def _get(self, path: str, params: dict | None = None) -> dict:
        resp = requests.get(
            FOOTBALL_DATA_BASE + path,
            headers=self.headers,
            params=params,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()

    def get_standings(self, competition_code: str) -> tuple[str, list[dict]]:
        """返回 (赛季字符串, 积分榜行列表)。"""
        data = self._get(f"competitions/{competition_code}/standings")
        season = (data.get("filters") or {}).get("season") or ""
        standings = data.get("standings") or []
        rows: list[dict] = []
        for s in standings:
            table = s.get("table") or []
            if s.get("type") == "TOTAL":
                rows.extend(table)
        return str(season), rows

    def get_matches(self, competition_code: str) -> list[dict]:
        """返回当前赛季的比赛列表。"""
        data = self._get(f"competitions/{competition_code}/matches")
        return data.get("matches") or []
