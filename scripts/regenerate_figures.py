"""仅使用仓库缓存重新生成全部研究图表，不访问 arXiv API。"""

# SPDX-FileCopyrightText: 2026 Lynn-Alice
# SPDX-License-Identifier: GPL-3.0-only

import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib

matplotlib.use("Agg")

import pandas as pd
from sklearn.linear_model import LogisticRegression

import config
from src import analyzer, classifier, visualizer


def _require_cache_files():
    """确认离线重绘所需缓存已经存在。"""
    required = {
        "年度统计缓存": config.COUNTS_CSV,
        "分类实验样本": config.SAMPLES_CSV,
        "分类名称映射表": config.CATEGORY_MAP_CSV,
    }
    missing = [
        f"{label}：{path}"
        for label, path in required.items()
        if not path.is_file()
    ]
    if missing:
        details = "\n".join(f"- {item}" for item in missing)
        raise FileNotFoundError(
            "无法离线重新生成图表，以下缓存文件不存在：\n"
            f"{details}\n"
            "请先运行常规数据刷新流程，或补齐对应缓存。"
        )


def _latest_fetch_date(counts, year):
    """读取指定统计年份实际记录的数据抓取日期。"""
    year_rows = counts.loc[counts["year"].astype(int) == year, "fetched_at"]
    fetched_dates = pd.to_datetime(
        year_rows,
        utc=True,
        errors="coerce",
    ).dropna()

    if fetched_dates.empty:
        raise RuntimeError(
            f"{year} 年统计缓存缺少有效的 fetched_at 日期，"
            "为避免展示误导性日期，已停止生成趋势图。"
        )

    return fetched_dates.max().date()


def regenerate_figures():
    """从本地缓存重绘趋势图、相关性热力图和分类混淆矩阵。"""
    _require_cache_files()

    cached_counts = pd.read_csv(config.COUNTS_CSV)
    wide_counts = analyzer.load_counts()
    shares = analyzer.share_table(wide_counts)

    if shares.empty or shares.isna().all().all():
        raise RuntimeError("年度占比缓存为空或无有效数据，无法生成趋势图。")

    current_year = datetime.now(timezone.utc).year
    complete_shares = shares[shares.index < current_year]
    if len(complete_shares) < 2:
        raise RuntimeError("完整年度样本不足，无法计算相关性热力图。")

    latest_year = int(shares.index.max())
    as_of = _latest_fetch_date(cached_counts, latest_year)
    correlation = analyzer.share_correlation(complete_shares)

    # 沿用主 Notebook 的样本筛选、随机划分和逻辑回归配置。
    directions = [
        category
        for category in config.DIRECTION_CATEGORIES
        if category != "cs.AI"
    ]
    data = classifier.load_balanced_samples(directions)

    if data.empty:
        raise RuntimeError("分类实验样本为空，无法生成混淆矩阵。")

    available_directions = set(data["primary_category"].unique())
    missing_directions = set(directions) - available_directions
    if missing_directions:
        raise RuntimeError(
            "分类实验样本缺少以下研究方向："
            f"{sorted(missing_directions)}"
        )

    sample_counts = data["primary_category"].value_counts()
    if sample_counts.min() < 5:
        raise RuntimeError(
            "每个研究方向至少需要 5 篇样本，"
            "才能进行原定的 80/20 分层划分。"
        )

    X_train, X_test, y_train, y_test = classifier.split_data(data)
    model = classifier.build_model(LogisticRegression(max_iter=1000))
    model.fit(X_train, y_train)
    confusion_matrix, _ = classifier.evaluate(model, X_test, y_test)

    # 所有输入准备成功后再写入图表，避免数据准备阶段失败造成半套输出。
    visualizer.plot_share_trends(shares, as_of=as_of)
    visualizer.plot_correlation_heatmap(
        correlation,
        period=(
            int(complete_shares.index.min()),
            int(complete_shares.index.max()),
        ),
    )
    visualizer.plot_confusion_matrix(confusion_matrix)

    print("三张研究图表已根据本地缓存重新生成。")
    print("本次操作未访问 arXiv API，也未更新数据缓存。")


if __name__ == "__main__":
    regenerate_figures()
