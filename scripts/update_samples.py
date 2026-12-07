"""补足分类实验样本：每个主分类、每个指定年份最多保留 150 篇。"""

# SPDX-FileCopyrightText: 2026 Lynn-Alice
# SPDX-License-Identifier: GPL-3.0-only

import sys
from pathlib import Path

# 以脚本方式运行时，将项目根目录加入模块搜索路径。
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

import config
from src import fetcher


SAMPLE_YEARS = (2019, 2021, 2023, 2025)
SAMPLES_PER_CATEGORY_YEAR = 150


def main():
    categories = config.DIRECTION_CATEGORIES
    print(
        f"开始补足样本：{len(categories)} 个主分类 × "
        f"{len(SAMPLE_YEARS)} 个年份 × {SAMPLES_PER_CATEGORY_YEAR} 篇"
    )

    samples = fetcher.collect_samples(
        categories,
        SAMPLE_YEARS,
        per_query=SAMPLES_PER_CATEGORY_YEAR,
    )

    samples = samples.copy()
    samples["published"] = pd.to_datetime(samples["published"], utc=True)
    samples["year"] = samples["published"].dt.year
    counts = samples.groupby(["primary_category", "year"]).size()

    missing = []
    for category in categories:
        for year in SAMPLE_YEARS:
            actual = int(counts.get((category, year), 0))
            if actual < SAMPLES_PER_CATEGORY_YEAR:
                missing.append(
                    f"{category} {year}: {actual}/{SAMPLES_PER_CATEGORY_YEAR}"
                )

    if missing:
        details = "\n".join(missing)
        raise RuntimeError(
            "样本未能补足。缓存保留已成功获取的记录；请稍后重试：\n"
            + details
        )

    print("样本补足完成。")
    print(
        samples.groupby(["primary_category", "year"])
        .size()
        .unstack(fill_value=0)
        .to_string()
    )


if __name__ == "__main__":
    main()
