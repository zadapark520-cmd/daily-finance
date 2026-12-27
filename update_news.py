#!/usr/bin/env python3
"""抓取国内外公开财经与新闻 RSS，调用 Google Gemini API 总结并更新 data.json。"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import html
import json
import os
from pathlib import Path
import re
import sys
from typing import Any
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

try:
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
except ImportError:  # pragma: no cover
    ZoneInfo = None  # type: ignore[assignment]
    ZoneInfoNotFoundError = Exception  # type: ignore[assignment,misc]

DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
USER_AGENT = "DailyFinanceBriefBot/1.0 (+https://github.com)"
MAX_FEED_TIMEOUT_SEC = 12
MAX_ITEM_AGE_HOURS = 72
MAX_ITEMS_PER_BUCKET = 18


def get_beijing_tz() -> timezone | Any:
    if ZoneInfo is not None:
        try:
            return ZoneInfo("Asia/Shanghai")
        except ZoneInfoNotFoundError:
            pass
    return timezone(timedelta(hours=8))


@dataclass(frozen=True)
class FeedSource:
    bucket: str
    name: str
    url: str
    max_take: int = 8


# 覆盖新闻联播与国内政策、国内联播宏观、A股、美股、美联储、香港与欧洲/英国动态的免费公开 RSS 源
RSS_FEEDS: list[FeedSource] = [
    # 0. 新闻联播（19:00-19:30）与央视/新华社国内重大政策精要
    FeedSource(
        "xinwen_lianbo_policy",
        "央视网-新闻联播播报",
        "https://news.google.com/rss/search?q=(site:tv.cctv.com+OR+site:news.cctv.com)+%E6%96%B0%E9%97%BB%E8%81%94%E6%92%AD+when:7d&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
        10,
    ),
    FeedSource(
        "xinwen_lianbo_policy",
        "每日新闻联播要闻汇总",
        "https://news.google.com/rss/search?q=(%22%E6%96%B0%E9%97%BB%E8%81%94%E6%92%AD%22+AND+(%E6%96%87%E5%AD%97+OR+%E6%B1%87%E6%80%BB+OR+%E6%91%98%E8%A6%81+OR+%E8%A6%81%E9%97%BB+OR+%E9%9B%86%E9%94%A6+OR+%E4%B8%BB%E8%A6%81%E5%86%85%E5%AE%B9))+when:7d&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
        8,
    ),
    FeedSource(
        "xinwen_lianbo_policy",
        "央视新闻-最新要闻",
        "https://news.google.com/rss/search?q=site:news.cctv.com+(%E6%94%BF%E7%AD%96+OR+%E7%BB%8F%E6%B5%8E+OR+%E5%9B%BD%E5%8A%A1%E9%99%A2+OR+%E6%96%B0%E9%97%BB%E8%81%94%E6%92%AD)+when:3d&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
        8,
    ),
    FeedSource("xinwen_lianbo_policy", "央视新闻-公众号同步", "https://plink.anyfeeder.com/weixin/cctvnewscenter", 6),
    FeedSource(
        "xinwen_lianbo_policy",
        "新华社-政策与经济要闻",
        "https://news.google.com/rss/search?q=(site:news.cn+OR+site:xinhuanet.com)+(%E6%94%BF%E7%AD%96+OR+%E5%9B%BD%E5%8A%A1%E9%99%A2+OR+%E5%A4%AE%E8%A1%8C+OR+%E7%BB%8F%E6%B5%8E%E5%B7%A5%E4%BD%9C)+when:3d&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
        8,
    ),
    FeedSource("xinwen_lianbo_policy", "新华网-综合要闻", "https://plink.anyfeeder.com/newscn/whxw", 6),
    FeedSource("xinwen_lianbo_policy", "人民网-要闻头条", "https://plink.anyfeeder.com/people", 6),
    FeedSource("xinwen_lianbo_policy", "中国新闻网-重要时政", "https://www.chinanews.com.cn/rss/importnews.xml", 6),
    # 1. 国内新闻联播、宏观政策与综合财经
    FeedSource("domestic_macro", "中国新闻网-财经", "https://www.chinanews.com.cn/rss/finance.xml", 8),
    FeedSource("domestic_macro", "中国新闻网-时政", "https://www.chinanews.com.cn/rss/china.xml", 6),
    FeedSource("domestic_macro", "国家统计局-最新发布", "https://www.stats.gov.cn/sj/zxfb/rss.xml", 4),
    FeedSource(
        "domestic_macro",
        "Google新闻-联播与宏观政策",
        "https://news.google.com/rss/search?q=(%E6%96%B0%E9%97%BB%E8%81%94%E6%92%AD+OR+%E5%9B%BD%E5%8A%A1%E9%99%A2+OR+%E5%A4%AE%E8%A1%8C+OR+%E5%8F%91%E6%94%B9%E5%A7%94+OR+%E8%B4%A2%E6%94%BF%E9%83%A8)+when:2d&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
        8,
    ),
    # 2. A股动态
    FeedSource(
        "a_shares",
        "Google新闻-A股与监管动向",
        "https://news.google.com/rss/search?q=(A%E8%82%A1+OR+%E6%B2%AA%E6%8C%87+OR+%E5%88%9B%E4%B8%9A%E6%9D%BF+OR+%E8%AF%81%E7%9B%91%E4%BC%9A)+when:2d&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
        12,
    ),
    # 3. 美股与华尔街动态
    FeedSource("us_wallstreet", "CNBC-Finance", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664", 6),
    FeedSource("us_wallstreet", "CNBC-Markets", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=15839069", 6),
    FeedSource("us_wallstreet", "CNBC-Economy", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=20910258", 5),
    FeedSource("us_wallstreet", "MarketWatch", "https://feeds.marketwatch.com/marketwatch/topstories", 6),
    FeedSource(
        "us_wallstreet",
        "Yahoo Finance",
        "https://feeds.finance.yahoo.com/rss/2.0/headline?s=^GSPC,^IXIC,^HSI,000001.SS&region=US&lang=en-US",
        6,
    ),
    FeedSource(
        "us_wallstreet",
        "Google新闻-美股与华尔街",
        "https://news.google.com/rss/search?q=(%E7%BE%8E%E8%82%A1+OR+%E7%BA%B3%E6%8C%87+OR+%E6%A0%87%E6%99%AE500+OR+%E5%8D%8E%E5%B0%94%E8%A1%97)+when:2d&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
        8,
    ),
    # 4. 美联储与货币政策
    FeedSource("fed_policy", "美联储官网-All", "https://www.federalreserve.gov/feeds/press_all.xml", 5),
    FeedSource("fed_policy", "美联储官网-Monetary", "https://www.federalreserve.gov/feeds/press_monetary.xml", 5),
    FeedSource(
        "fed_policy",
        "Google新闻-美联储动向",
        "https://news.google.com/rss/search?q=(%E7%BE%8E%E8%81%94%E5%82%A8+OR+FOMC+OR+%E7%BE%8E%E5%80%BA%E6%94%B6%E7%9B%8A%E7%8E%87)+when:2d&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
        8,
    ),
    # 5. 香港、英国与欧洲金融中心
    FeedSource("global_centers", "香港交易所-HKEX", "https://www.hkex.com.hk/Services/RSS-Feeds/News-Releases?sc_lang=en", 5),
    FeedSource("global_centers", "南华早报-SCMP财经", "https://www.scmp.com/rss/92/feed", 5),
    FeedSource("global_centers", "香港电台-RTHK财经", "https://rthk.hk/rthk/news/rss/c_expressnews_cfinance.xml", 5),
    FeedSource("global_centers", "英国央行-BoE", "https://www.bankofengland.co.uk/rss/news", 5),
    FeedSource("global_centers", "欧洲央行-ECB", "https://mid.ecb.europa.eu/rss/mid.xml", 4),
    FeedSource("global_centers", "金融时报-FT World", "https://www.ft.com/rss/world", 5),
    FeedSource(
        "global_centers",
        "Google新闻-香港金融",
        "https://news.google.com/rss/search?q=(%E6%B8%AF%E8%82%A1+OR+%E6%81%92%E6%8C%87+OR+%E9%A6%99%E6%B8%AF%E9%87%91%E7%AE%A1%E5%B1%80+OR+%E6%B8%AF%E4%BA%A4%E6%89%80)+when:3d&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
        7,
    ),
    FeedSource(
        "global_centers",
        "Google新闻-欧洲与英国央行",
        "https://news.google.com/rss/search?q=(%E6%AC%A7%E6%B4%B2%E5%A4%AE%E8%A1%8C+OR+%E8%8B%B1%E5%9B%BD%E5%A4%AE%E8%A1%8C+OR+%E8%8B%B1%E5%9B%BD%E7%BB%8F%E6%B5%8E+OR+%E4%BC%A6%E6%95%A6%E9%87%91%E8%9E%8D%E5%9F%8E)+when:3d&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
        7,
    ),
]

BUCKET_LABELS = {
    "xinwen_lianbo_policy": "【每日 19:00-19:30《新闻联播》文字汇总、央视新闻与新华社国内政策】",
    "domestic_macro": "【国内新闻联播、宏观政策与财经要闻】",
    "a_shares": "【A股市场核心动态】",
    "us_wallstreet": "【美股与华尔街市场动态】",
    "fed_policy": "【美联储与美元流动性动态】",
    "global_centers": "【香港、英国及欧洲金融中心动态】",
}


def strip_html(raw: str) -> str:
    if not raw:
        return ""
    unescaped = html.unescape(raw)
    cleaned = re.sub(r"<[^>]+>", " ", unescaped)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:220]


def parse_timestamp(raw_date: str | None) -> datetime | None:
    if not raw_date:
        return None
    text = raw_date.strip()
    try:
        dt = parsedate_to_datetime(text)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        pass
    try:
        iso_text = text.replace("Z", "+00:00")
        dt = datetime.fromisoformat(iso_text)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        return None


def local_name(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def extract_entry_link(entry: ET.Element) -> str:
    for child in entry:
        if local_name(child.tag) == "link":
            href = (child.attrib.get("href") or "").strip()
            if href:
                return href
            text = (child.text or "").strip()
            if text:
                return text
    return ""


def extract_entry_text(entry: ET.Element, candidate_names: tuple[str, ...]) -> str:
    for name in candidate_names:
        for child in entry:
            if local_name(child.tag) == name and child.text:
                return child.text.strip()
    return ""


def fetch_single_feed(source: FeedSource) -> tuple[str, list[dict[str, Any]], str | None]:
    req = urllib.request.Request(
        source.url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=MAX_FEED_TIMEOUT_SEC) as resp:
            raw_bytes = resp.read()
    except Exception as exc:
        return source.name, [], f"{type(exc).__name__}: {exc}"

    try:
        root = ET.fromstring(raw_bytes)
    except ET.ParseError as exc:
        return source.name, [], f"XML ParseError: {exc}"

    now_utc = datetime.now(timezone.utc)
    recent_cutoff = now_utc - timedelta(hours=MAX_ITEM_AGE_HOURS)
    holiday_cutoff = now_utc - timedelta(days=7)

    raw_entries = [el for el in root.iter() if local_name(el.tag) in ("item", "entry")]
    recent_items: list[dict[str, Any]] = []
    fallback_items: list[dict[str, Any]] = []

    for entry in raw_entries:
        title = strip_html(extract_entry_text(entry, ("title",)))
        if not title:
            continue
        link = extract_entry_link(entry)
        summary = strip_html(extract_entry_text(entry, ("description", "summary", "content")))
        pub_raw = extract_entry_text(entry, ("pubDate", "updated", "published", "date"))
        dt = parse_timestamp(pub_raw)
        if dt is not None and dt < holiday_cutoff:
            continue

        item_obj = {
            "bucket": source.bucket,
            "source": source.name,
            "title": title,
            "summary": summary,
            "url": link,
            "ts": dt.timestamp() if dt else 0.0,
            "pub_str": dt.astimezone(get_beijing_tz()).strftime("%Y-%m-%d %H:%M") if dt else "近期",
        }
        if dt is None or dt >= recent_cutoff:
            recent_items.append(item_obj)
        else:
            fallback_items.append(item_obj)

    if recent_items:
        recent_items.sort(key=lambda x: x["ts"], reverse=True)
        return source.name, recent_items[: source.max_take], None

    fallback_items.sort(key=lambda x: x["ts"], reverse=True)
    return source.name, fallback_items[: min(3, source.max_take)], None


def collect_all_feeds() -> tuple[dict[str, list[dict[str, Any]]], list[str]]:
    buckets: dict[str, list[dict[str, Any]]] = {k: [] for k in BUCKET_LABELS}
    succeeded_sources: list[str] = []
    seen_by_bucket: dict[str, set[str]] = {k: set() for k in BUCKET_LABELS}

    with ThreadPoolExecutor(max_workers=12) as pool:
        futures = {pool.submit(fetch_single_feed, src): src for src in RSS_FEEDS}
        for future in as_completed(futures):
            src = futures[future]
            name, items, err = future.result()
            if err:
                print(f"[WARN] RSS 抓取跳过 ({name}): {err}", file=sys.stderr)
                continue
            if items:
                succeeded_sources.append(name)
            seen_titles = seen_by_bucket[src.bucket]
            for item in items:
                norm_title = re.sub(r"[\W_]+", "", item["title"].lower())
                if not norm_title or norm_title in seen_titles:
                    continue
                seen_titles.add(norm_title)
                buckets[src.bucket].append(item)

    for bucket_name, items in buckets.items():
        items.sort(key=lambda x: x["ts"], reverse=True)
        buckets[bucket_name] = items[:MAX_ITEMS_PER_BUCKET]

    succeeded_sources = sorted(set(succeeded_sources))
    return buckets, succeeded_sources


def build_prompt(buckets: dict[str, list[dict[str, Any]]], now_bj: datetime) -> str:
    lines: list[str] = [
        f"当前北京时间：{now_bj.strftime('%Y-%m-%d %H:%M:%S')}。",
        "你是一位资深宏观与资本市场首席分析师，请严格基于以下从国内外主流免费财经与官方 RSS 源抓取的实时新闻列表，用专业、精炼的简体中文生成今日「每日财经与新闻简报」JSON 数据。",
        "",
        "核心要求：",
        "1. 严格依据下方提供的新闻事实进行归纳与联动分析，禁止编造未出现过的具体股票代码、收盘点位或虚假URL。",
        "2. xinwen_lianbo_policy（新增核心置顶板块：「新闻联播与国内政策精要」）：专门依据【每日 19:00-19:30《新闻联播》文字汇总、央视新闻与新华社国内政策】信源，提炼 4 到 6 条每日 19:00–19:30《新闻联播》重点播报及中央/国务院/部委重大政策核心要点；包含 summary（整体政策定调）、policy_themes（3-5 个政策主题关键词）及 items（每条含 headline、policy_level 如“联播头条/中央决策/国务院部署/部委新规”、key_points 核心要点、strategic_impact 政策与产业信号、source、url）。url 若能直接匹配下方新闻链接则原样填入，否则留空字符串 \"\"。",
        "3. section_1_news_brief：提炼 4 到 6 条「今日新闻联播与重磅要闻总结」（聚焦宏观经济数据、资本市场重要信号、重大产业进展）；其中的 url 字段若能直接匹配下方新闻中的原始链接则原样填入，否则留空字符串 \"\"。",
        "4. section_2_markets：分别总结 A股（a_shares）与美股（us_stocks）核心动态，各给 2-3 条 highlights，并在 linkage_analysis 深入分析中美市场、汇率与利率的跨市场传导影响。",
        "5. section_3_global_centers：centers 数组必须包含 4 个板块，分别对应：",
        "   - id='hongkong'：香港 · 国际金融中心（港股、金管局、港交所、离岸人民币等）",
        "   - id='wallstreet'：华尔街 · 纽约资本市场（投行观点、美债、大宗与资金流向）",
        "   - id='fed'：美联储 · 货币政策与银行监管（Fed 利率指引、官员表态、银行监管等）",
        "   - id='uk_europe'：英国与欧洲 · 央行与伦敦金融城（英国央行 BoE、欧洲央行 ECB、英镑/欧元经济）",
        "6. section_4_sentiment_sectors：给出今日市场综合情绪（score 为 0-100 整数，tone 仅可为 bullish / bearish / neutral），并按 A 股「红涨绿跌」惯例整理 bullish_sectors（3-5 个利好板块）与 bearish_sectors（2-4 个利空/承压板块）。",
        "7. headline_tldr：用 1-2 句话精炼概括今日全球财经与国内政策的核心主线。",
        "",
        "===== 抓取到的实时 RSS 新闻列表 =====",
    ]

    for bucket_key, heading in BUCKET_LABELS.items():
        lines.append(f"\n{heading}")
        items = buckets.get(bucket_key, [])
        if not items:
            lines.append("- （该分类今日暂无最新直连条目，请结合关联宏观消息谨慎分析）")
            continue
        for idx, item in enumerate(items, start=1):
            summary_part = f" | 摘要: {item['summary']}" if item["summary"] else ""
            url_part = f" | URL: {item['url']}" if item["url"] else ""
            lines.append(f"{idx}. [{item['source']} · {item['pub_str']}] {item['title']}{summary_part}{url_part}")

    return "\n".join(lines)


def get_rest_response_schema() -> dict[str, Any]:
    """OpenAPI Schema for REST API fallback, matching the Pydantic schema."""
    return {
        "type": "OBJECT",
        "properties": {
            "headline_tldr": {"type": "STRING"},
            "xinwen_lianbo_policy": {
                "type": "OBJECT",
                "properties": {
                    "title": {"type": "STRING"},
                    "broadcast_window": {"type": "STRING"},
                    "summary": {"type": "STRING"},
                    "policy_themes": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "items": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "headline": {"type": "STRING"},
                                "policy_level": {"type": "STRING"},
                                "key_points": {"type": "STRING"},
                                "strategic_impact": {"type": "STRING"},
                                "source": {"type": "STRING"},
                                "url": {"type": "STRING"},
                            },
                            "required": ["headline", "policy_level", "key_points", "strategic_impact", "source", "url"],
                        },
                    },
                },
                "required": ["title", "broadcast_window", "summary", "policy_themes", "items"],
            },
            "section_1_news_brief": {
                "type": "OBJECT",
                "properties": {
                    "title": {"type": "STRING"},
                    "summary": {"type": "STRING"},
                    "items": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "title": {"type": "STRING"},
                                "category": {"type": "STRING"},
                                "detail": {"type": "STRING"},
                                "impact": {"type": "STRING"},
                                "source": {"type": "STRING"},
                                "url": {"type": "STRING"},
                            },
                            "required": ["title", "category", "detail", "impact", "source", "url"],
                        },
                    },
                },
                "required": ["title", "summary", "items"],
            },
            "section_2_markets": {
                "type": "OBJECT",
                "properties": {
                    "title": {"type": "STRING"},
                    "a_shares": {
                        "type": "OBJECT",
                        "properties": {
                            "status_tag": {"type": "STRING"},
                            "summary": {"type": "STRING"},
                            "highlights": {
                                "type": "ARRAY",
                                "items": {
                                    "type": "OBJECT",
                                    "properties": {
                                        "topic": {"type": "STRING"},
                                        "analysis": {"type": "STRING"},
                                        "impact_direction": {"type": "STRING"},
                                    },
                                    "required": ["topic", "analysis", "impact_direction"],
                                },
                            },
                        },
                        "required": ["status_tag", "summary", "highlights"],
                    },
                    "us_stocks": {
                        "type": "OBJECT",
                        "properties": {
                            "status_tag": {"type": "STRING"},
                            "summary": {"type": "STRING"},
                            "highlights": {
                                "type": "ARRAY",
                                "items": {
                                    "type": "OBJECT",
                                    "properties": {
                                        "topic": {"type": "STRING"},
                                        "analysis": {"type": "STRING"},
                                        "impact_direction": {"type": "STRING"},
                                    },
                                    "required": ["topic", "analysis", "impact_direction"],
                                },
                            },
                        },
                        "required": ["status_tag", "summary", "highlights"],
                    },
                    "linkage_analysis": {"type": "STRING"},
                },
                "required": ["title", "a_shares", "us_stocks", "linkage_analysis"],
            },
            "section_3_global_centers": {
                "type": "OBJECT",
                "properties": {
                    "title": {"type": "STRING"},
                    "summary": {"type": "STRING"},
                    "centers": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "id": {"type": "STRING"},
                                "name": {"type": "STRING"},
                                "badge": {"type": "STRING"},
                                "summary": {"type": "STRING"},
                                "key_developments": {"type": "ARRAY", "items": {"type": "STRING"}},
                                "market_impact": {"type": "STRING"},
                            },
                            "required": ["id", "name", "badge", "summary", "key_developments", "market_impact"],
                        },
                    },
                },
                "required": ["title", "summary", "centers"],
            },
            "section_4_sentiment_sectors": {
                "type": "OBJECT",
                "properties": {
                    "title": {"type": "STRING"},
                    "sentiment": {
                        "type": "OBJECT",
                        "properties": {
                            "label": {"type": "STRING"},
                            "score": {"type": "INTEGER"},
                            "tone": {"type": "STRING"},
                            "analysis": {"type": "STRING"},
                            "key_risks": {"type": "ARRAY", "items": {"type": "STRING"}},
                        },
                        "required": ["label", "score", "tone", "analysis", "key_risks"],
                    },
                    "bullish_sectors": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "sector": {"type": "STRING"},
                                "level": {"type": "STRING"},
                                "reason": {"type": "STRING"},
                                "keywords": {"type": "ARRAY", "items": {"type": "STRING"}},
                            },
                            "required": ["sector", "level", "reason", "keywords"],
                        },
                    },
                    "bearish_sectors": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "sector": {"type": "STRING"},
                                "level": {"type": "STRING"},
                                "reason": {"type": "STRING"},
                                "keywords": {"type": "ARRAY", "items": {"type": "STRING"}},
                            },
                            "required": ["sector", "level", "reason", "keywords"],
                        },
                    },
                },
                "required": ["title", "sentiment", "bullish_sectors", "bearish_sectors"],
            },
        },
        "required": [
            "headline_tldr",
            "xinwen_lianbo_policy",
            "section_1_news_brief",
            "section_2_markets",
            "section_3_global_centers",
            "section_4_sentiment_sectors",
        ],
    }


def generate_via_sdk(api_key: str, model: str, prompt: str) -> dict[str, Any]:
    from google import genai
    from pydantic import BaseModel, Field

    class PolicyBriefItem(BaseModel):
        headline: str
        policy_level: str = Field(description="如：联播头条、中央决策、国务院部署、部委新规")
        key_points: str
        strategic_impact: str
        source: str
        url: str = ""

    class XinwenLianboPolicy(BaseModel):
        title: str = Field(default="新闻联播与国内政策精要")
        broadcast_window: str = Field(default="每日 19:00–19:30《新闻联播》及中央重要政策通报")
        summary: str
        policy_themes: list[str]
        items: list[PolicyBriefItem]

    class NewsItem(BaseModel):
        title: str
        category: str
        detail: str
        impact: str
        source: str
        url: str = ""

    class Section1NewsBrief(BaseModel):
        title: str = Field(default="今日新闻联播与重磅要闻总结")
        summary: str
        items: list[NewsItem]

    class MarketHighlight(BaseModel):
        topic: str
        analysis: str
        impact_direction: str = Field(description="仅限：利好、利空、中性")

    class MarketRegion(BaseModel):
        status_tag: str
        summary: str
        highlights: list[MarketHighlight]

    class Section2Markets(BaseModel):
        title: str = Field(default="A股与美股核心动态及影响分析")
        a_shares: MarketRegion
        us_stocks: MarketRegion
        linkage_analysis: str

    class FinancialCenter(BaseModel):
        id: str
        name: str
        badge: str
        summary: str
        key_developments: list[str]
        market_impact: str

    class Section3GlobalCenters(BaseModel):
        title: str = Field(default="全球金融中心动态")
        summary: str
        centers: list[FinancialCenter]

    class SentimentSummary(BaseModel):
        label: str
        score: int = Field(ge=0, le=100)
        tone: str = Field(description="仅限：bullish、bearish、neutral")
        analysis: str
        key_risks: list[str]

    class SectorItem(BaseModel):
        sector: str
        level: str
        reason: str
        keywords: list[str]

    class Section4SentimentSectors(BaseModel):
        title: str = Field(default="市场情绪与利好 / 利空板块总结")
        sentiment: SentimentSummary
        bullish_sectors: list[SectorItem]
        bearish_sectors: list[SectorItem]

    class BriefingPayload(BaseModel):
        headline_tldr: str
        xinwen_lianbo_policy: XinwenLianboPolicy
        section_1_news_brief: Section1NewsBrief
        section_2_markets: Section2Markets
        section_3_global_centers: Section3GlobalCenters
        section_4_sentiment_sectors: Section4SentimentSectors

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": BriefingPayload,
            "temperature": 0.3,
        },
    )
    if getattr(response, "parsed", None) is not None:
        return response.parsed.model_dump()
    return json.loads(response.text)


def generate_via_rest(api_key: str, model: str, prompt: str) -> dict[str, Any]:
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.3,
            "responseMimeType": "application/json",
            "responseSchema": get_rest_response_schema(),
        },
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    candidates = payload.get("candidates") or []
    if not candidates:
        raise RuntimeError(f"Gemini API 未返回有效候选内容: {payload}")
    text = candidates[0]["content"]["parts"][0]["text"]
    return json.loads(text)


def call_gemini(api_key: str, model: str, prompt: str) -> dict[str, Any]:
    try:
        import google.genai  # noqa: F401
        import pydantic  # noqa: F401
    except ImportError:
        print("[INFO] 未检测到 google-genai/pydantic，自动使用标准库 REST 调用 Gemini API。", file=sys.stderr)
        return generate_via_rest(api_key, model, prompt)
    return generate_via_sdk(api_key, model, prompt)


def assemble_final_json(
    ai_data: dict[str, Any],
    now_bj: datetime,
    succeeded_sources: list[str],
    model: str,
) -> dict[str, Any]:
    # 校验并规范关键结构字段
    sec4 = ai_data["section_4_sentiment_sectors"]
    sentiment = sec4["sentiment"]
    score = int(sentiment.get("score", 50))
    sentiment["score"] = max(0, min(100, score))
    if sentiment.get("tone") not in ("bullish", "bearish", "neutral"):
        sentiment["tone"] = "bullish" if score >= 60 else ("bearish" if score <= 40 else "neutral")

    if now_bj.hour < 11:
        session_label = "早报 08:00"
    elif now_bj.hour < 17:
        session_label = "午报 13:00"
    else:
        session_label = "晚报 20:30"

    return {
        "meta": {
            "date": now_bj.strftime("%Y-%m-%d"),
            "last_updated": now_bj.strftime("%Y-%m-%d %H:%M:%S"),
            "timezone": "Asia/Shanghai (北京时间)",
            "session_label": session_label,
            "headline_tldr": ai_data["headline_tldr"],
            "sources_count": len(succeeded_sources),
            "source_names": succeeded_sources,
            "model": model,
        },
        "xinwen_lianbo_policy": ai_data["xinwen_lianbo_policy"],
        "section_1_news_brief": ai_data["section_1_news_brief"],
        "section_2_markets": ai_data["section_2_markets"],
        "section_3_global_centers": ai_data["section_3_global_centers"],
        "section_4_sentiment_sectors": sec4,
    }


def write_json_atomic(output_path: Path, data: dict[str, Any]) -> None:
    tmp_path = output_path.with_suffix(".json.tmp")
    tmp_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp_path, output_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="抓取 RSS 并使用 Gemini 更新每日财经简报 data.json")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "data.json",
        help="输出 JSON 文件路径（默认同目录 data.json）",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="仅测试 RSS 抓取与 Prompt 组装，不调用 Gemini API 且不覆写 data.json",
    )
    args = parser.parse_args()

    now_bj = datetime.now(get_beijing_tz())
    print(f"[INFO] 开始抓取公开财经与新闻 RSS（北京时间 {now_bj.strftime('%Y-%m-%d %H:%M:%S')}）...")
    buckets, succeeded_sources = collect_all_feeds()
    total_items = sum(len(v) for v in buckets.values())
    print(f"[INFO] 成功源数量: {len(succeeded_sources)}/{len(RSS_FEEDS)}，去重后总条目: {total_items}")
    for key, items in buckets.items():
        print(f"  - {key}: {len(items)} 条")

    if total_items < 5:
        print("[ERROR] 抓取到的有效新闻过少，取消更新以保护现有 data.json。", file=sys.stderr)
        return 1

    prompt = build_prompt(buckets, now_bj)
    if args.dry_run:
        print(f"[DRY-RUN] Prompt 长度 {len(prompt)} 字符，未调用 Gemini API，未写入 {args.output}")
        return 0

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("[ERROR] 缺少环境变量 GEMINI_API_KEY，请设置后重试。", file=sys.stderr)
        return 1

    print(f"[INFO] 正在调用 Gemini 模型 ({DEFAULT_MODEL}) 生成结构化简报...")
    try:
        ai_data = call_gemini(api_key, DEFAULT_MODEL, prompt)
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="ignore")
        print(f"[ERROR] Gemini REST API 请求失败 ({exc.code}): {err_body}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"[ERROR] 调用 Gemini 失败: {exc}", file=sys.stderr)
        return 1

    final_data = assemble_final_json(ai_data, now_bj, succeeded_sources, DEFAULT_MODEL)
    write_json_atomic(args.output, final_data)
    print(f"[SUCCESS] 已成功更新 {args.output}（最后更新时间：{final_data['meta']['last_updated']}）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
