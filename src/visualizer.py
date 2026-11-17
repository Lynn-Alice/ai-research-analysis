"""可视化模块：把统计结果画成图表"""
import matplotlib.pyplot as plt
import seaborn as sns

import config

# 中文字体：按顺序查找，用系统里第一个存在的（Mac 常见字体）
plt.rcParams["font.sans-serif"] = ["Arial Unicode MS", "Heiti TC", "Hiragino Sans GB", "PingFang SC"]
plt.rcParams["axes.unicode_minus"] = False  # 让负号正常显示

# 分类代码 -> 图例名称（临时放在这里，之后整理进 mapping 映射表）
DIRECTION_NAMES = {
    "cs.AI": "人工智能综合 (cs.AI)",
    "cs.CL": "自然语言处理 (cs.CL)",
    "cs.CV": "计算机视觉 (cs.CV)",
    "cs.LG": "机器学习 (cs.LG)",
    "cs.RO": "机器人 (cs.RO)",
    "cs.IR": "信息检索 (cs.IR)",
    "cs.SD": "声音与语音 (cs.SD)",
}


def plot_share_trends(shares, save_name="share_trends.png"):
    """画各方向占比的年度趋势折线图，并保存到 outputs/figures"""
    fig, ax = plt.subplots(figsize=(12, 6))
    for col in shares.columns:
        style = "--" if col == "cs.AI" else "-"  # cs.AI 是综合大类，用虚线区分
        ax.plot(shares.index, shares[col] * 100, style, marker="o", markersize=4,
                label=DIRECTION_NAMES.get(col, col))

    last_year = shares.index.max()
    ax.axvline(last_year, color="gray", linestyle=":", alpha=0.6)
    ax.annotate("2026 截至 11 月", xy=(last_year, ax.get_ylim()[1] * 0.97), ha="right", color="gray")

    ax.set_xlabel("年份")
    ax.set_ylabel("占 AI 相关论文总数的比例 (%)")
    ax.set_title("arXiv 各 AI 研究方向的占比趋势")
    ax.set_xticks(shares.index)
    ax.grid(alpha=0.3)
    ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5))
    fig.tight_layout()

    config.FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIGURES_DIR / save_name, dpi=200, bbox_inches="tight")
    plt.show()


def plot_confusion_matrix(cm, save_name="confusion_matrix.png"):
    """画混淆矩阵热力图：对角线是判对的篇数，其余是被弄混的篇数"""
    fig, ax = plt.subplots(figsize=(7, 6))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax)
    ax.set_xlabel("模型预测的方向")
    ax.set_ylabel("论文真实的方向")
    ax.set_title("方向识别模型的混淆矩阵（逻辑回归）")
    fig.tight_layout()
    config.FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIGURES_DIR / save_name, dpi=200, bbox_inches="tight")
    plt.show()