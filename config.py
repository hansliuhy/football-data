"""全局配置：数据源 token、要追踪的联赛。"""
import os

from dotenv import load_dotenv

load_dotenv()

FOOTBALL_DATA_TOKEN = os.getenv("FOOTBALL_DATA_TOKEN", "")
FOOTBALL_DATA_BASE = "https://api.football-data.org/v4/"

# 要追踪的联赛：代码 -> 名称。
# 先从一个联赛开始跑通，再往上加。更多代码见 DATA_SOURCES.md。
COMPETITIONS = {
    "PL": "Premier League",   # 英超
    # "PD":  "La Liga",       # 西甲
    # "BL1": "Bundesliga",    # 德甲
    # "SA":  "Serie A",       # 意甲
    # "FL1": "Ligue 1",       # 法甲
    # "DED": "Eredivisie",    # 荷甲
    # "PPL": "Primeira Liga", # 葡超
    # "CL":  "Champions League",  # 欧冠
}
