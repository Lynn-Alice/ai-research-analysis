"""分类模块：用 sklearn 训练论文研究方向识别模型"""

# SPDX-FileCopyrightText: 2026 Lynn-Alice
# SPDX-License-Identifier: GPL-3.0-only

import pandas as pd
import numpy as np
import config
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.tree import DecisionTreeClassifier


def load_balanced_samples(categories, random_state=42):
    """读取样本，只保留指定方向，并让每个方向的篇数相等（向最少的方向看齐）"""
    df = pd.read_csv(config.SAMPLES_CSV, dtype={"arxiv_id": str})
    df = df[df["primary_category"].isin(categories)]
    n = df["primary_category"].value_counts().min()
    balanced = (df.groupby("primary_category", group_keys=False)
                  .sample(n=n, random_state=random_state))
    balanced = balanced.reset_index(drop=True)
    balanced["text"] = balanced["title"] + ". " + balanced["abstract"]  # 标题加摘要当作模型输入
    return balanced


def split_data(data, test_size=0.2, random_state=42):
    """划分训练集和测试集，按方向分层，保证两边各方向的比例一致"""
    return train_test_split(data["text"], data["primary_category"],
                            test_size=test_size, random_state=random_state,
                            stratify=data["primary_category"])


def build_model(estimator):
    """TF-IDF 特征提取 + 分类器，打包成一个流程。
    放进同一个流程里，TF-IDF 就只会在训练集上学习词表，不会偷看测试集"""
    return make_pipeline(
        TfidfVectorizer(stop_words="english", max_features=20000, min_df=2),
        estimator,
    )


def candidate_models():
    """候选模型：同一套 TF-IDF 特征，换不同的分类器"""
    return {
        "逻辑回归": LogisticRegression(max_iter=1000),
        "朴素贝叶斯": MultinomialNB(),
        "决策树": DecisionTreeClassifier(random_state=42),
    }


def compare_models(data, X_train, X_test, y_train, y_test):
    """用同一份划分比较各模型的测试集准确率，并加做 5 折交叉验证"""
    rows = []
    for name, estimator in candidate_models().items():
        model = build_model(estimator)
        model.fit(X_train, y_train)
        test_acc = accuracy_score(y_test, model.predict(X_test))
        folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        cv = cross_val_score(
            build_model(estimator),
            data["text"],
            data["primary_category"],
            cv=folds,
        )
        rows.append({"模型": name, "测试集准确率": test_acc,
                     "5折交叉验证均值": cv.mean(), "5折标准差": cv.std()})
    return pd.DataFrame(rows).round(3)


def evaluate(model, X_test, y_test):
    """返回混淆矩阵（行=真实方向，列=预测方向）和各方向的分类报告"""
    pred = model.predict(X_test)
    labels = sorted(y_test.unique())
    cm = pd.DataFrame(confusion_matrix(y_test, pred, labels=labels),
                      index=labels, columns=labels)
    report = classification_report(y_test, pred, labels=labels, digits=3)
    return cm, report


def top_words(model, n=10):
    """取逻辑回归里各方向权重最大的词，看模型靠哪些词判断方向"""
    vec = model.named_steps["tfidfvectorizer"]
    clf = model.named_steps["logisticregression"]
    words = np.array(vec.get_feature_names_out())
    result = {}
    for i, label in enumerate(clf.classes_):
        idx = clf.coef_[i].argsort()[::-1][:n]
        result[label] = list(words[idx])
    return result


def leave_one_year_out(data):
    """留一年验证：每次用其余年份训练，拿留出的那一年当测试，
    检验模型能否推广到没见过的年份"""
    rows = []
    for year in sorted(data["year"].unique()):
        train = data[data["year"] != year]
        test = data[data["year"] == year]
        model = build_model(LogisticRegression(max_iter=1000))
        model.fit(train["text"], train["primary_category"])
        acc = accuracy_score(test["primary_category"], model.predict(test["text"]))
        rows.append({"留出年份": year, "训练篇数": len(train),
                     "测试篇数": len(test), "准确率": acc})
    return pd.DataFrame(rows).round(3)