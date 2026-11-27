"""可视化模块：把统计结果画成图表"""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from matplotlib import font_manager
import config

def _pick_chinese_font():
    """从候选字体里选第一个系统中存在的（Mac 字体在前，所以 Mac 上效果不变；Windows 用后两个）"""
    candidates = ["Arial Unicode MS", "Heiti TC", "Hiragino Sans GB", "PingFang SC",
                  "Microsoft YaHei", "SimHei"]
    installed = {f.name for f in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in installed:
            return name
    return None


_font = _pick_chinese_font()
if _font:
    plt.rcParams["font.sans-serif"] = [_font]
else:
    print("警告：没有找到中文字体，图里的中文可能显示为方框")
plt.rcParams["axes.unicode_minus"] = False  # 让负号正常显示

def _load_names():
    """从映射表读取：分类代码 -> 图例里显示的方向名称"""
    m = pd.read_csv(config.CATEGORY_MAP_CSV)
    return {r.category: f"{r.name_zh} ({r.category})" for r in m.itertuples()}


def plot_share_trends(shares, save_name="share_trends.png"):
    """画各方向占比的年度趋势折线图，并保存到 outputs/figures"""
    names = _load_names()
    fig, ax = plt.subplots(figsize=(12, 6))
    for col in shares.columns:
        style = "--" if col == "cs.AI" else "-"  # cs.AI 是综合大类，用虚线区分
        ax.plot(shares.index, shares[col] * 100, style, marker="o", markersize=4,
                label=names.get(col, col))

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

def plot_correlation_heatmap(corr, save_name="share_correlation.png"):
    """画各方向占比的相关系数热力图：正值同向变化，负值此消彼长"""
    fig, ax = plt.subplots(figsize=(7, 6))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1,
                center=0, square=True, ax=ax)
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.set_title("各方向年度占比的相关系数（2015—2026）")
    fig.tight_layout()
    config.FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIGURES_DIR / save_name, dpi=200, bbox_inches="tight")
    plt.show()