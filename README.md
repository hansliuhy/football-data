# 足球数据平台（MVP）

个人足球数据分析平台的最小可运行版本：Football-Data.org 抓取 → DuckDB 存储 → Streamlit 看板。

## 目录结构

```
football-data/
├── config.py            # token 与联赛配置
├── db.py                # DuckDB 建表 + 幂等写入
├── main.py              # 主入口：抓取 -> 清洗 -> 入库
├── ingest/              # 数据采集层（每个数据源一个模块）
├── clean/               # 清洗标准化层
├── dashboard/app.py     # Streamlit 看板
├── .github/workflows/   # 定时任务
├── .env                 # 你的 token（已 gitignore，不要提交）
└── DATA_SOURCES.md      # 数据源合规台账
```

## 快速开始（首次）

```bash
cd football-data
python3 -m venv .venv                 # 创建虚拟环境（首次）
source .venv/bin/activate             # 激活
pip install -r requirements.txt       # 安装依赖（首次）
cp .env.example .env                  # 复制配置文件
# 编辑 .env，填入你的 FOOTBALL_DATA_TOKEN
python main.py                        # 抓取并入库
streamlit run dashboard/app.py        # 打开看板
```

## 每天更新

```bash
source .venv/bin/activate
python main.py
```

## 自动更新（可选）

把仓库推到 GitHub，在 Settings → Secrets and variables → Actions 里新建
`FOOTBALL_DATA_TOKEN`，然后推送到 `main` 分支，`.github/workflows/update.yml`
会每天定时运行。注意：GitHub Actions 每次是全新环境，`db/` 不跨运行持久化，
如需长期积累历史数据，见下文"历史数据积累"。

## 历史数据积累

积分榜和当前赛季比赛每次都是全量刷新，所以每次全新运行也不丢数据。
要长期累积跨赛季历史，两种做法：

1. **本地为主**：每天在自己电脑上跑 `python main.py`，DuckDB 文件持续累积，最简单。
2. **云端累积**：在 workflow 里加一步把 `db/football.duckdb` 提交回仓库（需 PAT + 关闭
   分支保护），或用对象存储（如 S3/R2）保存 DB 文件。

## 下一步（进阶方向）

- 在 `config.py` 里加更多联赛代码（见 DATA_SOURCES.md）。
- 接入 StatsBomb Open Data 做事件级分析（xG、传球网络）。
- 在 `analysis/` 目录写分析 notebook，产出可复现的结论与图表。
