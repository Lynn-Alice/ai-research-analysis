"""提取模块：从 arXiv 接口分页抓取论文元数据"""
import time
from datetime import datetime

import pandas as pd
import xml.etree.ElementTree as ET

import requests

import config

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


def _request(params):
    """发送请求；遇到限流、服务器错误或网络异常时自动重试"""
    for attempt in range(1, config.MAX_RETRIES + 1):
        _wait_for_turn()
        try:
            resp = _session.get(config.ARXIV_API_URL, params=params,
                                timeout=config.TIMEOUT)
            if resp.status_code == 200:
                return resp.text
            print(f"服务器返回 {resp.status_code}，第 {attempt} 次重试...")
        except requests.RequestException as e:
            print(f"请求异常：{e}，第 {attempt} 次重试...")
        time.sleep(5 * attempt)  # 失败后等待，并且越等越久
    raise RuntimeError("多次重试后仍然失败，请检查网络或稍后再试")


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


def fetch_papers(search_query, max_results=100):
    """按查询条件分页抓取，最多 max_results 篇（按提交时间从新到旧）"""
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
    return papers


def save_raw(papers, tag):
    """把原始采集结果原样保存到 data/raw，文件名带采集时间，只存不改"""
    config.DATA_RAW.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = config.DATA_RAW / f"{tag}_{stamp}.csv"
    pd.DataFrame(papers).to_csv(path, index=False)
    return path