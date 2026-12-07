"""清洗模块：把原始采集数据整理成可分析的规范格式"""

# SPDX-FileCopyrightText: 2026 Lynn-Alice
# SPDX-License-Identifier: GPL-3.0-only

import pandas as pd


def clean_papers(df):
    """清洗原始数据，返回新的 DataFrame（不修改原数据）"""
    df = df.copy()

    # 1. 论文编号去掉版本号：2611.21608v1 -> 2611.21608
    df["arxiv_id"] = df["arxiv_id"].str.replace(r"v\d+$", "", regex=True)

    # 2. 标题、摘要里的换行和连续空格合并成一个空格
    for col in ["title", "abstract"]:
        df[col] = df[col].str.replace(r"\s+", " ", regex=True).str.strip()

    # 3. 发布时间转成时间类型，并拆出年、月
    df["published"] = pd.to_datetime(df["published"], utc=True)
    df["year"] = df["published"].dt.year
    df["month"] = df["published"].dt.month

    # 4. 同一篇论文只保留一条，并去掉标题或摘要缺失的记录
    df = df.drop_duplicates(subset="arxiv_id", keep="first")
    df = df.dropna(subset=["title", "abstract"])

    return df.reset_index(drop=True)