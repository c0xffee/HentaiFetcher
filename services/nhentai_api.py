#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HentaiFetcher nhentai API Service
=================================
與 nhentai.net 互動的服務

策略：使用 curl_cffi 模擬 Chrome TLS 指紋存取 gallery 網頁，
從嵌入的 JSON 提取完整資料（繞過 Cloudflare 保護）。
舊版 API 已不回傳 JSON，僅作為最終 fallback。
"""

import re
import json
import requests
from pathlib import Path
from typing import Dict, Any, Tuple, Optional

from core.config import logger

try:
    from curl_cffi import requests as cffi_requests
    HAS_CURL_CFFI = True
except ImportError:
    HAS_CURL_CFFI = False
    logger.warning("curl_cffi 未安裝，nhentai 功能將受限 (pip install curl_cffi)")


# HTTP Headers (legacy fallback)
NHENTAI_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
}

# nhentai CDN 域名（統一定義，各處引用此常數）
# 圖片 CDN（全尺寸圖片）
NHENTAI_IMAGE_CDNS = ['i.nhentai.net', 'i2.nhentai.net', 'i3.nhentai.net', 'i4.nhentai.net']
# 縮圖 CDN（封面、縮圖）
NHENTAI_THUMB_CDNS = ['t.nhentai.net', 't2.nhentai.net', 't3.nhentai.net', 't4.nhentai.net']

# curl_cffi session（模組級單例，重用連線）
_cffi_session: Optional[Any] = None


def _get_cffi_session():
    """取得或建立 curl_cffi session（Chrome TLS 指紋）"""
    global _cffi_session
    if _cffi_session is None and HAS_CURL_CFFI:
        _cffi_session = cffi_requests.Session(impersonate="chrome131")
    return _cffi_session


def _fetch_gallery_data(gallery_id: str) -> Optional[Dict[str, Any]]:
    """
    從 nhentai gallery 網頁提取完整 JSON 資料

    nhentai 網頁中嵌入了 SSR API 回應，包含完整的 gallery 資訊。
    使用 curl_cffi 的 Chrome TLS 指紋模擬繞過 Cloudflare。

    Returns:
        完整的 gallery dict（同 API 格式），或 None
    """
    session = _get_cffi_session()
    if not session:
        return None

    try:
        url = f"https://nhentai.net/g/{gallery_id}/"
        r = session.get(url, timeout=15)

        if r.status_code == 404:
            logger.debug(f"[scrape] gallery={gallery_id} 不存在 (HTTP 404)")
            return "NOT_FOUND"
        if r.status_code != 200:
            logger.warning(f"[scrape] gallery={gallery_id} HTTP {r.status_code}")
            return None

        # 從 <script> 標籤提取嵌入的 JSON
        # 格式: {"status":200,...,"body":"{\"id\":617127,...}"}
        scripts = re.findall(r'<script[^>]*>(.*?)</script>', r.text, re.S)
        for script in scripts:
            if f'"id":{gallery_id}' not in script and f'\\\"id\\\":{gallery_id}' not in script:
                continue
            try:
                wrapper = json.loads(script)
                if 'body' in wrapper:
                    body = json.loads(wrapper['body'])
                    if body.get('id') == int(gallery_id):
                        logger.debug(f"[scrape] gallery={gallery_id} 成功提取嵌入 JSON")
                        return body
            except (json.JSONDecodeError, ValueError, KeyError):
                continue

        logger.warning(f"[scrape] gallery={gallery_id} 網頁中找不到嵌入 JSON")
        return None

    except Exception as e:
        logger.warning(f"[scrape] gallery={gallery_id} 例外: {e}")
        return None


# === Gallery 資料快取（避免同一個 gallery 重複抓取）===
_gallery_cache: Dict[str, Optional[Dict[str, Any]]] = {}


def _get_gallery_data(gallery_id: str) -> Optional[Dict[str, Any]]:
    """取得 gallery 資料（帶快取）"""
    if gallery_id not in _gallery_cache:
        _gallery_cache[gallery_id] = _fetch_gallery_data(gallery_id)
    return _gallery_cache[gallery_id]


def clear_gallery_cache(gallery_id: str = None):
    """清除快取（指定 ID 或全部）"""
    if gallery_id:
        _gallery_cache.pop(gallery_id, None)
    else:
        _gallery_cache.clear()


def verify_nhentai_url(gallery_id: str) -> Tuple[bool, str]:
    """
    驗證 nhentai gallery 是否存在且可訪問

    Returns:
        (是否有效, 標題或錯誤訊息)
    """
    # 主要方案：curl_cffi 抓取網頁
    data = _get_gallery_data(gallery_id)
    if data == "NOT_FOUND":
        return False, "Gallery 不存在"
    if data and isinstance(data, dict):
        title = data.get('title', {}).get('english', '') or data.get('title', {}).get('japanese', '')
        title = title[:50] + '...' if len(title) > 50 else title
        return True, title

    # Fallback：原始 API（可能被 CF 擋）
    try:
        api_url = f"https://nhentai.net/api/gallery/{gallery_id}"
        response = requests.get(api_url, headers=NHENTAI_HEADERS, timeout=15)

        if response.status_code == 200:
            resp_data = response.json()
            title = resp_data.get('title', {}).get('english', '') or resp_data.get('title', {}).get('japanese', '')
            return True, title[:50] + '...' if len(title) > 50 else title
        elif response.status_code == 404:
            content_type = response.headers.get('content-type', '')
            if 'application/json' in content_type:
                return False, "Gallery 不存在"
    except requests.Timeout:
        return False, "連線逾時"
    except Exception as e:
        logger.warning(f"[verify] gallery={gallery_id} 例外: {e}")

    # 如果網頁抓取和 API 都失敗，仍允許下載嘗試
    return True, "__CF_BLOCKED__"


def get_nhentai_page_count(gallery_id: str) -> Tuple[int, str, str]:
    """
    獲取頁數、標題和 media_id

    Returns:
        (頁數, 標題, media_id) - 失敗時頁數為 0
    """
    # 主要方案：curl_cffi 抓取網頁
    data = _get_gallery_data(gallery_id)
    if data and isinstance(data, dict):
        pages = data.get('num_pages', 0)
        title = data.get('title', {}).get('japanese', '') or data.get('title', {}).get('english', '')
        title = title[:40] + '...' if len(title) > 40 else title
        media_id = str(data.get('media_id', ''))
        return pages, title, media_id

    # Fallback：原始 API
    try:
        api_url = f"https://nhentai.net/api/gallery/{gallery_id}"
        response = requests.get(api_url, headers=NHENTAI_HEADERS, timeout=15)

        if response.status_code == 200:
            resp_data = response.json()
            pages = resp_data.get('num_pages', 0)
            title = resp_data.get('title', {}).get('japanese', '') or resp_data.get('title', {}).get('english', '')
            media_id = str(resp_data.get('media_id', ''))
            return pages, title[:40] + '...' if len(title) > 40 else title, media_id
    except Exception:
        pass

    return 0, "", ""


def fetch_nhentai_extra_info(gallery_id: str) -> Dict[str, Any]:
    """
    獲取額外資訊（收藏數、評論等）

    Returns:
        包含 favorites 和 comments 的字典
    """
    result = {
        'favorites': 0,
        'comments': []
    }

    # 主要方案：從快取的網頁資料取得收藏數
    data = _get_gallery_data(gallery_id)
    if data and isinstance(data, dict):
        result['favorites'] = data.get('num_favorites', 0)
        logger.info(f"獲取收藏數（網頁）: {result['favorites']}")
        # 網頁嵌入 JSON 不含評論，嘗試用 curl_cffi 取得
        try:
            session = _get_cffi_session()
            if session:
                comments_url = f"https://nhentai.net/api/gallery/{gallery_id}/comments"
                resp = session.get(comments_url, timeout=30)
                if resp.status_code == 200:
                    ct = resp.headers.get('content-type', '')
                    if 'application/json' in ct:
                        result['comments'] = resp.json()
                        logger.info(f"獲取評論數: {len(result['comments'])}")
        except Exception as e:
            logger.warning(f"獲取評論失敗: {e}")
        return result

    # Fallback：原始 API
    try:
        api_url = f"https://nhentai.net/api/gallery/{gallery_id}"
        response = requests.get(api_url, headers=NHENTAI_HEADERS, timeout=30)
        if response.status_code == 200:
            resp_data = response.json()
            result['favorites'] = resp_data.get('num_favorites', 0)
            logger.info(f"獲取收藏數: {result['favorites']}")
    except Exception as e:
        logger.warning(f"獲取收藏數失敗: {e}")

    try:
        comments_url = f"https://nhentai.net/api/gallery/{gallery_id}/comments"
        response = requests.get(comments_url, headers=NHENTAI_HEADERS, timeout=30)
        if response.status_code == 200:
            result['comments'] = response.json()
            logger.info(f"獲取評論數: {len(result['comments'])}")
    except Exception as e:
        logger.warning(f"獲取評論失敗: {e}")

    return result


def _get_download_fn():
    """取得下載用的 HTTP 函式（優先 curl_cffi）"""
    session = _get_cffi_session()
    if session:
        return session.get
    return lambda url, **kw: requests.get(url, headers=NHENTAI_HEADERS, **kw)


def download_nhentai_cover(gallery_id: str, save_path: Path) -> bool:
    """
    從 nhentai 下載封面圖片

    Returns:
        是否成功
    """
    try:
        data = _get_gallery_data(gallery_id)
        media_id = None
        cover_path_str = None

        if data and isinstance(data, dict):
            media_id = str(data.get('media_id', ''))
            cover_info = data.get('cover', {})
            cover_path_str = cover_info.get('path', '')

        if not media_id:
            # Fallback：原始 API
            try:
                api_url = f"https://nhentai.net/api/gallery/{gallery_id}"
                response = requests.get(api_url, headers=NHENTAI_HEADERS, timeout=30)
                if response.status_code == 200:
                    api_data = response.json()
                    media_id = str(api_data.get('media_id', ''))
                    images = api_data.get('images', {})
                    cover = images.get('cover', {})
                    cover_type = cover.get('t', 'j')
                    ext_map = {'j': 'jpg', 'p': 'png', 'g': 'gif'}
                    ext = ext_map.get(cover_type, 'jpg')
                    cover_path_str = f"galleries/{media_id}/cover.{ext}"
            except Exception:
                pass

        if not media_id:
            logger.warning(f"找不到 media_id: {gallery_id}")
            return False

        if cover_path_str:
            ext = cover_path_str.rsplit('.', 1)[-1] if '.' in cover_path_str else 'jpg'
        else:
            ext = 'jpg'
            cover_path_str = f"galleries/{media_id}/cover.{ext}"

        download_fn = _get_download_fn()

        cover_urls = [f"https://{host}/{cover_path_str}" for host in NHENTAI_THUMB_CDNS]
        # 副檔名猜測 fallback（防止 ext 不正確的情況）
        if ext != 'jpg':
            cover_urls.append(f"https://{NHENTAI_THUMB_CDNS[0]}/galleries/{media_id}/cover.jpg")
        if ext != 'webp':
            cover_urls.append(f"https://{NHENTAI_THUMB_CDNS[0]}/galleries/{media_id}/cover.webp")

        for cover_url in cover_urls:
            try:
                logger.info(f"嘗試下載封面: {cover_url}")
                response = download_fn(cover_url, timeout=30)
                if response.status_code == 200 and len(response.content) > 1000:
                    actual_ext = cover_url.rsplit('.', 1)[-1]
                    dest = save_path / f"cover.{actual_ext}"
                    with open(dest, 'wb') as f:
                        f.write(response.content)
                    logger.info(f"封面已保存: {dest}")
                    return True
            except Exception as e:
                logger.debug(f"嘗試 {cover_url} 失敗: {e}")
                continue

        logger.warning("所有封面 URL 都失敗")
        return False

    except Exception as e:
        logger.error(f"下載封面錯誤: {e}")
        return False


def download_nhentai_first_page(gallery_id: str, save_path: Path) -> bool:
    """
    從 nhentai 下載第一頁圖片作為封面（備用方案）

    Returns:
        是否成功
    """
    try:
        data = _get_gallery_data(gallery_id)
        media_id = None
        first_page_path = None

        if data and isinstance(data, dict):
            media_id = str(data.get('media_id', ''))
            pages = data.get('pages', [])
            if pages:
                first_page_path = pages[0].get('path', '')

        if not media_id:
            # Fallback：原始 API
            try:
                api_url = f"https://nhentai.net/api/gallery/{gallery_id}"
                response = requests.get(api_url, headers=NHENTAI_HEADERS, timeout=30)
                if response.status_code == 200:
                    api_data = response.json()
                    media_id = str(api_data.get('media_id', ''))
                    images = api_data.get('images', {})
                    api_pages = images.get('pages', [])
                    if api_pages:
                        page_type = api_pages[0].get('t', 'j')
                        ext_map = {'j': 'jpg', 'p': 'png', 'g': 'gif', 'w': 'webp'}
                        ext = ext_map.get(page_type, 'jpg')
                        first_page_path = f"galleries/{media_id}/1.{ext}"
            except Exception:
                pass

        if not media_id:
            logger.warning(f"找不到 media_id: {gallery_id}")
            return False

        download_fn = _get_download_fn()

        if first_page_path:
            ext = first_page_path.rsplit('.', 1)[-1] if '.' in first_page_path else 'jpg'
            first_page_urls = [f"https://{host}/{first_page_path}" for host in NHENTAI_IMAGE_CDNS]
        else:
            ext = 'jpg'
            first_page_urls = [f"https://{host}/galleries/{media_id}/1.{ext}" for host in NHENTAI_IMAGE_CDNS]

        for page_url in first_page_urls:
            try:
                logger.info(f"嘗試下載第一頁作為封面: {page_url}")
                response = download_fn(page_url, timeout=30)
                if response.status_code == 200 and len(response.content) > 1000:
                    cover_path = save_path / f"cover.{ext}"
                    with open(cover_path, 'wb') as f:
                        f.write(response.content)
                    logger.info(f"第一頁已保存為封面: {cover_path}")
                    return True
            except Exception as e:
                logger.debug(f"嘗試 {page_url} 失敗: {e}")
                continue

        logger.warning("所有第一頁 URL 都失敗")
        return False

    except Exception as e:
        logger.error(f"下載第一頁錯誤: {e}")
        return False
