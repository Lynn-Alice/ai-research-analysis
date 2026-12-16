"""定时刷新 arXiv 研究趋势数据、图表与 README。"""

# SPDX-FileCopyrightText: 2026 Lynn-Alice
# SPDX-License-Identifier: GPL-3.0-only

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

STATE_PATH = PROJECT_ROOT / "data" / "cache" / "refresh_state.json"
README_PATH = PROJECT_ROOT / "README.md"
START_MARKER = "<!-- AUTO-REFRESH:START -->"
END_MARKER = "<!-- AUTO-REFRESH:END -->"
REFRESH_INTERVAL = timedelta(hours=48)


def should_skip_refresh(force=False):
    """定时触发时确保两次成功刷新至少间隔 48 小时。"""
    if force or not STATE_PATH.exists():
        return False

    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    previous = datetime.fromisoformat(state["last_successful_refresh_utc"])
    if previous.tzinfo is None:
        previous = previous.replace(tzinfo=timezone.utc)

    elapsed = datetime.now(timezone.utc) - previous
    if elapsed < REFRESH_INTERVAL:
        remaining = REFRESH_INTERVAL - elapsed
        print(f"距离上次成功刷新不足 48 小时，跳过。本次还需等待约 {remaining}.")
        return True
    return False


def update_readme(counts, history, category_map, refreshed_at):
    """更新 README 中由程序维护的数据快照区域。"""
    import pandas as pd

    year = refreshed_at.year
    current = counts[counts["year"].astype(int) == year].set_index("category")

    latest_submission = (
        pd.to_datetime(history["published"], utc=True).max().strftime("%Y-%m-%d")
    )
    fetched_dates = sorted(current["fetched_at"].dropna().astype(str).unique())
    fetched_date = fetched_dates[-1] if fetched_dates else refreshed_at.strftime("%Y-%m-%d")

    rows = []
    for category, name in category_map.items():
        if category in current.index and category != "stat.ML":
            count = int(current.loc[category, "count"])
            rows.append(f"| {name} | `{category}` | {count:,} |")

    union_count = int(current.loc["UNION", "count"])
    table = "\n".join(rows)

    section = f"""## 最新数据快照（Latest Data Snapshot）

- **最近成功刷新：** {refreshed_at.strftime("%Y-%m-%d %H:%M UTC")}
- **当前统计年份：** {year}（数据持续增长，尚未结束）
- **统计数据抓取日期：** {fetched_date}
- **cs.CL 增量缓存中最新论文提交日期：** {latest_submission}

| 研究方向 | arXiv 分类 | {year} 年论文数 |
| --- | --- | ---: |
{table}
| 所选方向并集（去重） | `UNION` | {union_count:,} |

趋势图会展示当前年度截至抓取日期的阶段性数据；相关性热力图只使用已经结束的完整年度。分类混淆矩阵属于独立的固定样本实验，不随趋势数据自动改变。

> 数据来自 arXiv 官方 API。当前年度数据会随论文提交持续增长；各分类可能交叉，一篇论文可同时属于多个方向。
"""

    readme = README_PATH.read_text(encoding="utf-8")
    if START_MARKER not in readme or END_MARKER not in readme:
        raise RuntimeError("README 缺少自动更新标记，拒绝覆盖文件。")

    before, remainder = readme.split(START_MARKER, 1)
    _, after = remainder.split(END_MARKER, 1)
    README_PATH.write_text(
        before + START_MARKER + "\n" + section + END_MARKER + after,
        encoding="utf-8",
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--force",
        action="store_true",
        help="忽略 48 小时限制，立即执行一次刷新",
    )
    args = parser.parse_args()

    if should_skip_refresh(force=args.force):
        return

    import pandas as pd
    import matplotlib

    matplotlib.use("Agg")

    import config
    from src import analyzer, fetcher, visualizer

    started_at = datetime.now(timezone.utc)
    year = started_at.year
    print(f"开始刷新 arXiv 数据：{started_at.isoformat()}")

    config.MAX_RETRIES = 3
    config.TIMEOUT = 60

    counts = fetcher.update_counts(
        config.CATEGORIES + ["UNION"],
        range(2015, year + 1),
    )

    current = counts[counts["year"].astype(int) == year]
    expected = set(config.CATEGORIES + ["UNION"])
    available = set(current["category"])
    missing = expected - available
    if missing:
        raise RuntimeError(f"本年度统计不完整，缺少分类：{sorted(missing)}")
    if (current.set_index("category").loc[list(expected), "count"] <= 0).any():
        raise RuntimeError("本年度统计出现非正数，拒绝发布。")

    history = fetcher.update_history("cs.CL")
    if history is None or history.empty:
        raise RuntimeError("cs.CL 增量缓存为空，拒绝发布。")

    wide = analyzer.load_counts()
    shares = analyzer.share_table(wide)
    if shares.empty or shares.isna().all().all():
        raise RuntimeError("研究方向占比计算失败，拒绝发布。")

    # 趋势图展示当前年度阶段性数据；相关性只使用已经结束的完整年份。
    complete_shares = shares[shares.index < year]
    if len(complete_shares) < 2:
        raise RuntimeError("完整年度样本不足，无法计算相关性。")

    correlation = analyzer.share_correlation(complete_shares)
    visualizer.plot_share_trends(shares, as_of=started_at.date())
    visualizer.plot_correlation_heatmap(
        correlation,
        period=(
            int(complete_shares.index.min()),
            int(complete_shares.index.max()),
        ),
    )

    category_map_df = pd.read_csv(config.CATEGORY_MAP_CSV)
    category_map = dict(zip(category_map_df["category"], category_map_df["name_zh"]))

    completed_at = datetime.now(timezone.utc)
    update_readme(counts, history, category_map, completed_at)

    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(
        json.dumps(
            {
                "last_successful_refresh_utc": completed_at.isoformat(),
                "statistics_year": completed_at.year,
                "latest_cs_cl_submission_date": (
                    pd.to_datetime(history["published"], utc=True)
                    .max()
                    .strftime("%Y-%m-%d")
                ),
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print(f"刷新完成：统计数据、趋势图、相关性热力图与 README 已更新。成功完成时间：{completed_at.isoformat()}")


if __name__ == "__main__":
    main()
