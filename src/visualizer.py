"""可视化模块：把统计结果画成图表。"""

# SPDX-FileCopyrightText: 2026 Lynn-Alice
# SPDX-License-Identifier: GPL-3.0-only

from datetime import datetime, timezone

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from matplotlib import font_manager

import config


def _pick_chinese_font():
    """从候选字体里选第一个系统中存在的。"""
    candidates = [
        "Arial Unicode MS",
        "Heiti TC",
        "Hiragino Sans GB",
        "PingFang SC",
        "Microsoft YaHei",
        "SimHei",
        "Noto Sans CJK SC",
    ]
    installed = {font.name for font in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in installed:
            return name
    return None


_font = _pick_chinese_font()
if _font:
    plt.rcParams["font.sans-serif"] = [_font]
else:
    print("警告：没有找到中文字体，图里的中文可能显示为方框")
plt.rcParams["axes.unicode_minus"] = False


def _load_names():
    """从映射表读取：分类代码 -> 图例里显示的方向名称。"""
    mapping = pd.read_csv(config.CATEGORY_MAP_CSV)
    return {
        row.category: f"{row.name_zh} ({row.category})"
        for row in mapping.itertuples()
    }


def _save_figure(fig, save_name):
    """统一排版、添加 UTC 生成时间戳并保存图表。"""
    fig.tight_layout(rect=(0, 0.04, 1, 1))

    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    fig.text(
        0.995,
        0.012,
        f"生成于 {generated_at}",
        ha="right",
        va="bottom",
        fontsize=8,
        color="#777777",
        alpha=0.85,
    )

    config.FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    try:
        fig.savefig(
            config.FIGURES_DIR / save_name,
            dpi=200,
            bbox_inches="tight",
            pad_inches=0.08,
        )
    finally:
        plt.close(fig)


def plot_share_trends(shares, save_name="share_trends.png", as_of=None):
    """画各方向占比的年度趋势折线图，并保存到 outputs/figures。"""
    names = _load_names()
    fig, ax = plt.subplots(figsize=(12, 6))

    for column in shares.columns:
        style = "--" if column == "cs.AI" else "-"
        ax.plot(
            shares.index,
            shares[column] * 100,
            style,
            marker="o",
            markersize=4,
            label=names.get(column, column),
        )

    last_year = shares.index.max()
    ax.axvline(last_year, color="gray", linestyle=":", alpha=0.6)

    if as_of is None:
        as_of = pd.Timestamp.now().date()
    if hasattr(as_of, "strftime"):
        as_of_label = as_of.strftime("%Y-%m-%d")
    else:
        as_of_label = str(as_of)

    ax.annotate(
        f"截至 {as_of_label}",
        xy=(last_year, ax.get_ylim()[1] * 0.97),
        ha="right",
        color="gray",
    )

    ax.set_xlabel("年份")
    ax.set_ylabel("占 AI 相关论文总数的比例 (%)")
    ax.set_title("arXiv 各 AI 研究方向的占比趋势")
    ax.set_xticks(shares.index)
    ax.grid(alpha=0.3)
    ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5))

    _save_figure(fig, save_name)


def plot_confusion_matrix(cm, save_name="confusion_matrix.png"):
    """画混淆矩阵热力图：对角线是判对的篇数，其余是被弄混的篇数。"""
    fig, ax = plt.subplots(figsize=(7, 6))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax)
    ax.set_xlabel("模型预测的方向")
    ax.set_ylabel("论文真实的方向")
    ax.set_title("方向识别模型的混淆矩阵（逻辑回归）")

    _save_figure(fig, save_name)


def plot_correlation_heatmap(
    corr,
    save_name="share_correlation.png",
    period=None,
):
    """画各方向占比的相关系数热力图。"""
    fig, ax = plt.subplots(figsize=(7, 6))
    sns.heatmap(
        corr,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        vmin=-1,
        vmax=1,
        center=0,
        square=True,
        ax=ax,
    )
    ax.set_xlabel("")
    ax.set_ylabel("")

    title = "各方向年度占比的相关系数"
    if period is not None:
        start_year, end_year = period
        title += f"（{start_year}—{end_year}）"
    ax.set_title(title)

    _save_figure(fig, save_name)
