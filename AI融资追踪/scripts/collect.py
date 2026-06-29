"""
AI 融资追踪 — 文章采集脚本（仅采集，不做提取）

只负责：从 Google News RSS（美/欧/全球/中文）+ TechCrunch + Crunchbase 抓取
最近 N 天的融资相关新闻，去重 + 正则粗筛，导出 funding_articles.json。

"提取结构化信息 + 查国别 + 查人数 + 写详细介绍" 这一步交给 Claude（用 web 搜索
和调研员完成），不在本脚本内。因此本脚本不需要任何 API key。

用法：
    python3 collect.py                # 默认抓 10 天
    LOOKBACK_DAYS=7 python3 collect.py  # 抓 7 天
输出：同目录下 funding_articles.json
"""

import os
import re
import time
import json
import hashlib
import logging
from datetime import datetime, timedelta
from html import unescape

import feedparser
import requests

# ─── CONFIG ───────────────────────────────────────────────────
OUT_PATH = os.environ.get("OUT_PATH", os.path.join(os.path.dirname(__file__), "funding_articles.json"))
LOOKBACK_DAYS = int(os.environ.get("LOOKBACK_DAYS", "10"))

# 英文融资查询词
GOOGLE_NEWS_QUERIES = [
    "AI startup funding round",
    "generative AI seed funding",
    "AI company raises million",
    "LLM startup funding",
    "AI infrastructure funding round",
    "AI agent startup raised",
    "AI company series A 2026",
    "foundation model startup raised",
]

# 中文融资查询词（覆盖国产，弥补英文媒体抓不到的国内项目）
CHINESE_QUERIES = [
    "AI 创业公司 融资",
    "人工智能 公司 完成融资",
    "大模型 公司 融资 亿元",
    "AI 初创 天使轮 A轮",
]

# 检索地区：美 / 英 / 全球 / 中文
GOOGLE_NEWS_LOCALES = [
    {"hl": "en-US", "gl": "US", "ceid": "US:en"},
    {"hl": "en-GB", "gl": "GB", "ceid": "GB:en"},
    {"hl": "en",    "gl": "",   "ceid": "en:en"},
    {"hl": "zh-CN", "gl": "CN", "ceid": "CN:zh-Hans"},
]

TECHCRUNCH_RSS = "https://techcrunch.com/category/venture/feed/"
CRUNCHBASE_RSS = "https://news.crunchbase.com/feed/"

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)


def fetch_google_news_rss(query, locale, lookback_days=LOOKBACK_DAYS):
    encoded_query = requests.utils.quote(query)
    gl = locale["gl"]
    gl_param = f"&gl={gl}" if gl else ""
    url = (f"https://news.google.com/rss/search?q={encoded_query}+when:{lookback_days}d"
           f"&hl={locale['hl']}{gl_param}&ceid={locale['ceid']}")
    articles = []
    try:
        feed = feedparser.parse(url)
        for entry in feed.entries[:20]:
            articles.append({
                "title": unescape(entry.get("title", "")),
                "link": entry.get("link", ""),
                "published": entry.get("published", ""),
                "summary": unescape(entry.get("summary", ""))[:600],
                "source": f"google_news_{gl or 'global'}",
            })
    except Exception as e:
        log.warning(f"Google News RSS error for '{query}' ({gl or 'global'}): {e}")
    return articles


def fetch_rss_feed(url, source_name, max_entries=20):
    articles = []
    try:
        feed = feedparser.parse(url)
        cutoff = datetime.utcnow() - timedelta(days=LOOKBACK_DAYS)
        for entry in feed.entries[:max_entries]:
            published = entry.get("published_parsed")
            if published and datetime(*published[:6]) < cutoff:
                continue
            articles.append({
                "title": unescape(entry.get("title", "")),
                "link": entry.get("link", ""),
                "published": entry.get("published", ""),
                "summary": unescape(entry.get("summary", ""))[:600],
                "source": source_name,
            })
    except Exception as e:
        log.warning(f"{source_name} RSS error: {e}")
    return articles


FUNDING_PATTERNS = [
    r"raise[ds]?\s+\$?\d+", r"funding\s+round", r"series\s+[a-e]",
    r"seed\s+(round|funding|raise)", r"pre-seed", r"venture\s+capital",
    r"\$\d+[\.\d]*\s*(million|billion|m|b)", r"led\s+by",
    r"valuation\s+of\s+\$", r"secures?\s+\$?\d+", r"closes?\s+\$?\d+",
    # 中文融资信号
    r"融资", r"亿元", r"万元", r"轮", r"领投", r"估值",
]


def is_funding_related(text):
    text_lower = text.lower()
    return any(re.search(p, text_lower) for p in FUNDING_PATTERNS)


def _add_unique(articles, all_articles, seen):
    for a in articles:
        h = hashlib.md5(a["title"].lower().encode()).hexdigest()
        if h not in seen:
            seen.add(h)
            all_articles.append(a)


def collect():
    all_articles, seen = [], set()

    for locale in GOOGLE_NEWS_LOCALES:
        gl = locale["gl"] or "global"
        queries = CHINESE_QUERIES if locale["hl"].startswith("zh") else GOOGLE_NEWS_QUERIES
        for q in queries:
            log.info(f"Google News ({gl}): '{q}'")
            _add_unique(fetch_google_news_rss(q, locale), all_articles, seen)
            time.sleep(0.4)

    log.info("TechCrunch Venture RSS")
    _add_unique(fetch_rss_feed(TECHCRUNCH_RSS, "techcrunch"), all_articles, seen)
    log.info("Crunchbase News RSS")
    _add_unique(fetch_rss_feed(CRUNCHBASE_RSS, "crunchbase"), all_articles, seen)

    relevant = [a for a in all_articles if is_funding_related(f"{a['title']} {a.get('summary','')}")]
    log.info(f"采集 {len(all_articles)} 条，融资相关 {len(relevant)} 条")
    return relevant


if __name__ == "__main__":
    deals = collect()
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(deals, f, ensure_ascii=False, indent=2)
    print(f"\n✅ 已导出 {len(deals)} 条融资相关新闻 → {OUT_PATH}")
    print("下一步：把这个文件交给 Claude，由它提取公司 + 查国别/人数 + 写详细介绍")
