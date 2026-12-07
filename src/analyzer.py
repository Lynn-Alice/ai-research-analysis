"""分析模块：由年度统计数据计算各方向的占比"""

# SPDX-FileCopyrightText: 2026 Lynn-Alice
# SPDX-License-Identifier: GPL-3.0-only

import pandas as pd

import config


def load_counts():
    """读取"分类×年份"统计表，转成宽表：行是年份，列是分类"""
    df = pd.read_csv(config.COUNTS_CSV)
    return df.pivot(index="year", columns="category", values="count")


def share_table(wide):
    """各方向论文数 ÷ 当年并集总数 = 占比
    含义：涉及该方向的论文，占当年 AI 相关论文总数的比例"""
    return wide[config.DIRECTION_CATEGORIES].div(wide["UNION"], axis=0)


def share_correlation(shares, exclude=("cs.AI",)):
    """各方向年度占比之间的皮尔逊相关系数（cs.AI 是综合性大类，默认不参与）"""
    cols = [c for c in shares.columns if c not in exclude]
    return shares[cols].corr()