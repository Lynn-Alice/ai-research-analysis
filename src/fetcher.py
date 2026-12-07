"""提取模块：从 arXiv 接口分页抓取论文元数据"""

# SPDX-FileCopyrightText: 2026 Lynn-Alice
# SPDX-License-Identifier: GPL-3.0-only

import time
from datetime import datetime

import pandas as pd
import xml.etree.ElementTree as ET

import requests

import config
from src import cleaner

NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "opensearch": "http://a9.com/-/spec/opensearch/1.1/",
    "arxiv": "http://arxiv.org/schemas/atom",
}

_session = requests.Session()  # 复用同一个连接
_session.headers["User-Agent"] = "ai-research-analysis/0.1 (university course project)"
_last_request_time = 0.0


def _wait_for_turn():
    """限速：保证两次请求之间至少间隔 REQUEST_INTERVAL 秒"""
    global _last_request_time
    elapsed = time.time() - _last_request_time
    if elapsed < config.REQUEST_INTERVAL:
        time.sleep(config.REQUEST_INTERVAL - elapsed)
    _last_request_time = time.time()


def _retry_after(resp, default):
    """读取服务器建议的等待秒数；没有或格式不认识时用默认值"""
    value = resp.headers.get("Retry-After", "")
    return int(value) if value.isdigit() else default


def _request(params):
    """发送请求；遇到限流、服务器错误或网络异常时自动重试"""
    for attempt in range(1, config.MAX_RETRIES + 1):
        _wait_for_turn()
        wait = 5 * attempt  # 失败后的默认等待时间，越等越久
        try:
            resp = _session.get(config.ARXIV_API_URL, params=params,
                                timeout=config.TIMEOUT)
            if resp.status_code == 200:
                return resp.text
            if resp.status_code == 429:
                wait = _retry_after(resp, 30 * attempt)  # 被限流：多等一会儿
                print(f"第 {attempt} 次尝试被限流 (429)")
            else:
                print(f"第 {attempt} 次尝试失败，服务器返回 {resp.status_code}")
        except requests.RequestException as e:
            print(f"第 {attempt} 次尝试失败：{e}")
        if attempt < config.MAX_RETRIES:  # 还有机会才等待，最后一次失败不再白等
            print(f"等待 {wait} 秒后重试...")
            time.sleep(wait)
    raise RuntimeError("多次尝试后仍然失败，请检查网络或稍后再试")


def _parse(xml_text):
    """解析 Atom XML，返回（总条数, 论文列表）"""
    root = ET.fromstring(xml_text)
    total = int(root.find("opensearch:totalResults", NS).text)
    papers = []
    for entry in root.findall("atom:entry", NS):
        entry_id = entry.find("atom:id", NS).text
        if "/api/errors" in entry_id:  # arXiv 有时会把错误信息包装成一条 entry
            raise RuntimeError(entry.find("atom:summary", NS).text)
        papers.append({
            "arxiv_id": entry_id.rsplit("/abs/", 1)[-1],
            "title": entry.find("atom:title", NS).text,
            "abstract": entry.find("atom:summary", NS).text,
            "published": entry.find("atom:published", NS).text,
            "primary_category": entry.find("arxiv:primary_category", NS).attrib["term"],
            "categories": ";".join(
                c.attrib["term"] for c in entry.findall("atom:category", NS)),
        })
    return total, papers


def fetch_papers(search_query, max_results=100, stop_at=None):
    """按查询条件分页抓取（从新到旧）。
    stop_at：增量更新用，翻到不晚于该时间的论文就停止翻页"""
    papers, start = [], 0
    while len(papers) < max_results:
        size = min(config.PAGE_SIZE, max_results - len(papers))
        xml_text = _request({
            "search_query": search_query,
            "start": start,
            "max_results": size,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        })
        total, page = _parse(xml_text)
        if not page:
            break
        papers.extend(page)
        start += len(page)
        if start >= total:
            break
        # 已经翻到缓存里最新那篇之前的内容，后面都是旧的，不用再请求了
        if stop_at is not None and page[-1]["published"] <= stop_at:
            break
    return papers


def save_raw(papers, tag):
    """把原始采集结果原样保存到 data/raw，文件名带采集时间，只存不改"""
    config.DATA_RAW.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = config.DATA_RAW / f"{tag}_{stamp}.csv"
    pd.DataFrame(papers).to_csv(path, index=False)
    return path


def update_history(category, max_new=1000):
    """增量更新：读本地缓存，只补抓该分类中比缓存更新的论文，
    清洗后与缓存合并去重，再写回 history.csv"""
    config.DATA_CACHE.mkdir(parents=True, exist_ok=True)

    old, stop_at = None, None
    if config.HISTORY_CSV.exists():
        old = pd.read_csv(config.HISTORY_CSV, dtype={"arxiv_id": str})
        old["published"] = pd.to_datetime(old["published"], utc=True)
        same = old[old["categories"].str.contains(category, regex=False)]
        if not same.empty:
            stop_at = same["published"].max().strftime("%Y-%m-%dT%H:%M:%SZ")

    max_results = max_new if stop_at else 100  # 没有缓存时先取最新 100 篇
    papers = fetch_papers(f"cat:{category}", max_results=max_results, stop_at=stop_at)
    if not papers:
        print(f"[{category}] 没有抓到论文")
        return old
    new = cleaner.clean_papers(pd.DataFrame(papers))

    before = 0 if old is None else len(old)
    merged = new if old is None else pd.concat([old, new], ignore_index=True)
    merged = (merged.drop_duplicates(subset="arxiv_id", keep="last")
                    .sort_values("published", ascending=False)
                    .reset_index(drop=True))
    merged.to_csv(config.HISTORY_CSV, index=False)

    added = len(merged) - before
    print(f"[{category}] 本次抓取 {len(new)} 篇，新增 {added} 篇，"
          f"重复 {len(new) - added} 篇，缓存共 {len(merged)} 篇")
    return merged


def count_papers(category, year):
    """查询某分类某年的论文总数（只读总条数）。
    category 为 "UNION" 时，统计所有方向分类的并集（每篇论文只算一次）"""
    if category == "UNION":
        cat_part = "(" + " OR ".join(f"cat:{c}" for c in config.DIRECTION_CATEGORIES) + ")"
    else:
        cat_part = f"cat:{category}"
    query = f"{cat_part} AND submittedDate:[{year}01010000 TO {year}12312359]"
    xml_text = _request({"search_query": query, "start": 0, "max_results": 1})
    total, _ = _parse(xml_text)
    return total


def update_counts(categories, years):
    """批量统计"分类×年份"的论文数，结果缓存到 counts.csv。
    已统计过的组合直接跳过；今年的数据还在增长，所以每次都重新统计"""
    config.DATA_CACHE.mkdir(parents=True, exist_ok=True)
    if config.COUNTS_CSV.exists():
        rows = pd.read_csv(config.COUNTS_CSV).to_dict("records")
    else:
        rows = []

    this_year = datetime.now().year
    done = {(r["category"], r["year"]) for r in rows if r["year"] != this_year}

    for category in categories:
        for year in years:
            if (category, year) in done:
                continue
            n = count_papers(category, year)
            rows = [r for r in rows
                    if not (r["category"] == category and r["year"] == year)]
            rows.append({"category": category, "year": year, "count": n,
                         "fetched_at": datetime.now().strftime("%Y-%m-%d")})
            # 每查完一个就存一次，中途中断也不会丢进度
            pd.DataFrame(rows).to_csv(config.COUNTS_CSV, index=False)
            print(f"{category} {year}: {n}")

    return (pd.DataFrame(rows)
              .sort_values(["category", "year"])
              .reset_index(drop=True))


def collect_samples(categories, years, per_query=150):
    """为分类模型采集带摘要的论文样本：每个（方向×年份）取一批，
    只保留主分类等于该方向的论文；结果缓存到 samples.csv，已采过的组合会跳过"""
    config.DATA_CACHE.mkdir(parents=True, exist_ok=True)
    if config.SAMPLES_CSV.exists():
        data = pd.read_csv(config.SAMPLES_CSV, dtype={"arxiv_id": str})
        data["published"] = pd.to_datetime(data["published"], utc=True)
        done = set(zip(data["primary_category"], data["published"].dt.year))
    else:
        data, done = None, set()

    for category in categories:
        for year in years:
            if (category, year) in done:
                continue
            query = (f"cat:{category} AND submittedDate:"
                     f"[{year}01010000 TO {year}12312359]")
            papers = fetch_papers(query, max_results=per_query)
            if not papers:
                continue
            batch = cleaner.clean_papers(pd.DataFrame(papers))
            batch = batch[batch["primary_category"] == category]
            data = batch if data is None else pd.concat([data, batch], ignore_index=True)
            data = data.drop_duplicates(subset="arxiv_id", keep="last")
            data.to_csv(config.SAMPLES_CSV, index=False)  # 每批存一次，中断不丢进度
            print(f"{category} {year}: 抓取 {len(papers)} 篇，主分类匹配 {len(batch)} 篇")
    return data