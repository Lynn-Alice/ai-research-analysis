"""配置文件"""

# SPDX-FileCopyrightText: 2026 Lynn-Alice
# SPDX-License-Identifier: GPL-3.0-only

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_RAW = BASE_DIR / "data" / "raw"
DATA_CACHE = BASE_DIR / "data" / "cache"
DATA_PROCESSED = BASE_DIR / "data" / "processed"
HISTORY_CSV = DATA_CACHE / "history.csv"
COUNTS_CSV = DATA_CACHE / "counts.csv"
SAMPLES_CSV = DATA_CACHE / "samples.csv"
CATEGORY_MAP_CSV = BASE_DIR / "mapping" / "category_map.csv"
FIGURES_DIR = BASE_DIR / "outputs" / "figures"

# arXiv 接口与请求规则
ARXIV_API_URL = "https://export.arxiv.org/api/query"
REQUEST_INTERVAL = 3.5   # 官方要求每三秒最多一次请求，多留一点余量
PAGE_SIZE = 100          # 每页条数
MAX_RETRIES = 3          # 失败后最多重试次数
TIMEOUT = 60             # 单次请求超时（秒）

# 先放一批 AI 相关分类，之后设计映射表时再调整
CATEGORIES = ["cs.AI", "cs.CL", "cs.CV", "cs.LG", "cs.RO", "cs.IR", "cs.SD", "stat.ML"]

# 用于方向对比和并集统计的分类（stat.ML 统计口径中途突变，不参与对比）
DIRECTION_CATEGORIES = [c for c in CATEGORIES if c != "stat.ML"]