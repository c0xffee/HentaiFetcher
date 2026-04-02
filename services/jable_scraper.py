#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Jable.tv Scraper Service
========================
從 jable.tv 影片頁面抓取 metadata

抓取項目:
- 標題 (h4 in section.video-info div.info-header div.header-left)
- 觀看數 (h6 span.mr-3)
- 愛心數 (button.fav span.count)
"""

import re
import html as html_module
from typing import Dict, Any

import requests

from core.config import logger


JABLE_HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/120.0.0.0 Safari/537.36'
    ),
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7',
    'Referer': 'https://jable.tv/',
}


def fetch_jable_by_jav_code(jav_code: str) -> Dict[str, Any]:
    """
    以 JAV 番號直接查詢 jable.tv
    例: "START-223" → https://jable.tv/videos/start-223/

    Returns:
        同 fetch_jable_metadata 的結構，查無結果時 title 為空字串
    """
    # jable.tv 的 URL 格式：番號全小寫，空格換成連字號
    slug = jav_code.lower().replace(' ', '-')
    url = f"https://jable.tv/videos/{slug}/"
    result = fetch_jable_metadata(url)
    result['jable_url'] = url
    return result


def extract_jav_code(title: str) -> str:
    """
    從標題中提取 JAV 番號
    支援格式：START-223、MIDV-244、ABW-216、SONE-187 等
    """
    match = re.search(r'\b([A-Za-z]{2,10}-\d{2,6})\b', title)
    return match.group(1).upper() if match else ''


def is_jable_url(url: str) -> bool:
    """判斷是否為 jable.tv 影片 URL"""
    return bool(re.search(r'jable\.tv/videos/[^/?#]+', url))


def extract_jable_video_id(url: str) -> str:
    """
    從 jable.tv URL 提取影片 ID
    例: https://jable.tv/videos/start-223/ → start-223
    """
    match = re.search(r'jable\.tv/videos/([^/?#]+)', url)
    return match.group(1).strip('/') if match else ''


def fetch_jable_metadata(url: str) -> Dict[str, Any]:
    """
    從 jable.tv 影片頁面抓取 metadata

    Args:
        url: jable.tv 影片 URL，例如 https://jable.tv/videos/start-223/

    Returns:
        {
            'title': str,   # 中文標題 (h4)
            'views': int,   # 觀看次數 (span.mr-3)
            'likes': int,   # 愛心數 (button.fav span.count)
        }
        任何欄位抓取失敗時使用預設值（空字串 / 0）
    """
    result: Dict[str, Any] = {'title': '', 'views': 0, 'likes': 0}

    # 補全 URL scheme
    if not url.startswith('http'):
        url = 'https://' + url

    try:
        response = requests.get(url, headers=JABLE_HEADERS, timeout=15)
        response.raise_for_status()
        content = response.text

        # ── 標題 ──────────────────────────────────────────────────
        # CSS: section.video-info div.info-header div.header-left h4
        # 在包含 video-info class 的 section 內，取第一個 <h4>
        title_match = re.search(
            r'class="[^"]*\bvideo-info\b[^"]*"[^>]*>.*?<h4[^>]*>(.*?)</h4>',
            content, re.DOTALL
        )
        if title_match:
            raw = title_match.group(1).strip()
            # 移除可能殘留的 HTML 標籤（例如 <span>）
            raw = re.sub(r'<[^>]+>', '', raw).strip()
            result['title'] = html_module.unescape(raw)
            logger.info(f"[Jable] 標題: {result['title'][:80]}")

        # ── 觀看數 ─────────────────────────────────────────────────
        # CSS: h6 span.mr-3
        # XPath: .../h6/span[2]
        # 格式: "3 281 520"（千位以空格分隔）
        views_match = re.search(
            r'<span[^>]+class="[^"]*\bmr-3\b[^"]*"[^>]*>([\d\s,\u00a0]+)</span>',
            content
        )
        if views_match:
            views_str = re.sub(r'[\s,\u00a0]', '', views_match.group(1))
            if views_str.isdigit():
                result['views'] = int(views_str)
                logger.info(f"[Jable] 觀看數: {result['views']:,}")

        # ── 愛心數 ─────────────────────────────────────────────────
        # CSS: button.btn.btn-action.fav span.count
        # XPath: .../section[2]/div[2]/div/button[1]/span
        likes_match = re.search(
            r'class="[^"]*\bfav\b[^"]*"[^>]*>.*?'
            r'<span[^>]+class="[^"]*\bcount\b[^"]*"[^>]*>(\d+)</span>',
            content, re.DOTALL
        )
        if likes_match:
            result['likes'] = int(likes_match.group(1))
            logger.info(f"[Jable] 愛心數: {result['likes']:,}")

    except requests.Timeout:
        logger.warning(f"[Jable] 連線超時: {url}")
    except requests.HTTPError as e:
        logger.warning(f"[Jable] HTTP 錯誤: {e}")
    except Exception as e:
        logger.warning(f"[Jable] 抓取失敗: {e}")

    return result
