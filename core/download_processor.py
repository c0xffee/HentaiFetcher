#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HentaiFetcher Download Processor
================================
下載處理器：負責執行 gallery-dl、轉換 PDF 並生成 metadata
"""

import re
import sys
import json
import time
import shutil
import subprocess
import threading
from pathlib import Path
from typing import Optional, Dict, Any, List
from urllib.parse import quote

from core.config import (
    VERSION, IS_DOCKER, BASE_DIR, DOWNLOAD_DIR, TEMP_DIR, 
    logger, PDF_WEB_BASE_URL
)
from utils.helpers import sanitize_filename, find_images
from services.metadata_service import parse_gallery_dl_info, create_eagle_metadata, find_info_json
from services.nhentai_api import fetch_nhentai_extra_info, _get_gallery_data, _get_download_fn, NHENTAI_IMAGE_CDNS
from services.jable_scraper import (
    is_jable_url, fetch_jable_metadata, extract_jable_video_id,
    extract_jav_code, fetch_jable_by_jav_code
)


class DownloadProcessor:
    """
    下載處理器：負責執行 gallery-dl、轉換 PDF 並生成 metadata
    """
    
    def __init__(self, url: str, total_pages: int = 0, message_callback=None, cancel_event: threading.Event = None, downloader: Optional[Dict[str, str]] = None):
        """
        初始化下載處理器
        
        Args:
            url: 要下載的網址
            total_pages: 預期總頁數（用於進度計算）
            message_callback: 狀態更新回調函式
            cancel_event: 取消事件（被 set 時應中止下載）
            downloader: 下載者資訊 {"user_id": "", "username": "", "timestamp": ""}
        """
        self.url = url
        self.total_pages = total_pages
        self.message_callback = message_callback
        self.cancel_event = cancel_event
        self.downloader = downloader  # v4.0.0: 下載者追蹤
        self.temp_path: Optional[Path] = None
        self.output_path: Optional[Path] = None
        self.last_error: str = ""
        self.download_complete = False  # 下載是否完成
        self.pdf_progress = 0  # PDF 轉換進度 (0-100)
        self.pdf_converting = False  # 是否正在轉換 PDF
    
    def is_cancelled(self) -> bool:
        """檢查是否已被取消"""
        return self.cancel_event and self.cancel_event.is_set()
        
    def get_downloaded_count(self) -> int:
        """獲取已下載的圖片數量"""
        if not self.temp_path or not self.temp_path.exists():
            return 0
        return len(find_images(self.temp_path))
    
    def get_first_image_path(self) -> Path:
        """獲取第一張已下載圖片的路徑"""
        if not self.temp_path or not self.temp_path.exists():
            return None
        images = find_images(self.temp_path)
        if images:
            # 按檔名排序取第一張
            images.sort(key=lambda x: x.name)
            return images[0]
        return None
        
    async def send_status(self, message: str):
        """發送狀態訊息"""
        logger.info(message)
        if self.message_callback:
            try:
                await self.message_callback(message)
            except Exception as e:
                logger.warning(f"無法發送狀態訊息: {e}")
    
    def _is_nhentai_url(self) -> bool:
        """檢查是否為 nhentai URL"""
        return 'nhentai.net' in self.url
    
    def _extract_gallery_id(self) -> Optional[str]:
        """從 URL 提取 nhentai gallery ID"""
        m = re.search(r'/g/(\d+)', self.url)
        return m.group(1) if m else None
    
    def download_nhentai_direct(self) -> bool:
        """
        繞過 gallery-dl，直接用 curl_cffi 取得圖片 URL 後用 aria2c 下載
        
        當 gallery-dl 的 nhentai extractor 被擋時使用此方法。
        利用從網頁 HTML 提取的嵌入 JSON 取得所有圖片路徑，
        再透過 aria2c 多線程下載。
        
        Returns:
            成功返回 True，失敗返回 False
        """
        gallery_id = self._extract_gallery_id()
        if not gallery_id:
            logger.error(f"無法從 URL 提取 gallery ID: {self.url}")
            return False
        
        print(f"[NHENTAI-DIRECT] 啟用直接下載模式: gallery={gallery_id}", flush=True)
        
        # 取得 gallery 資料（已快取）
        data = _get_gallery_data(gallery_id)
        if not data or not isinstance(data, dict):
            logger.error(f"[NHENTAI-DIRECT] 無法取得 gallery 資料: {gallery_id}")
            return False
        
        pages = data.get('pages', [])
        media_id = str(data.get('media_id', ''))
        
        if not pages or not media_id:
            logger.error(f"[NHENTAI-DIRECT] 缺少頁面資料: pages={len(pages)}, media_id={media_id}")
            return False
        
        print(f"[NHENTAI-DIRECT] 取得 {len(pages)} 頁, media_id={media_id}", flush=True)
        
        # 建立暫存目錄（若尚未建立）
        if not self.temp_path:
            self.temp_path = TEMP_DIR / f"dl_{int(time.time() * 1000)}"
        self.temp_path.mkdir(parents=True, exist_ok=True)
        
        # 儲存 metadata（供後續 PDF 生成使用）
        metadata_file = self.temp_path / "gallery_metadata.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"[NHENTAI-DIRECT] Metadata 已儲存: {metadata_file}", flush=True)
        
        # 建立圖片 URL 列表（使用統一 CDN 常數）
        image_urls = []
        for page in pages:
            page_path = page.get('path', '')
            if page_path:
                url = f"https://{NHENTAI_IMAGE_CDNS[0]}/{page_path}"
                image_urls.append(url)
        
        if not image_urls:
            logger.error("[NHENTAI-DIRECT] 無法生成圖片 URL")
            return False
        
        print(f"[NHENTAI-DIRECT] 生成 {len(image_urls)} 個圖片 URL", flush=True)
        
        if IS_DOCKER:
            # Docker 環境：寫入 URL 列表檔後用 aria2c 下載，失敗時嘗試下一個 CDN
            for cdn_index, cdn_host in enumerate(NHENTAI_IMAGE_CDNS):
                url_list_file = self.temp_path / "urls.txt"
                with open(url_list_file, 'w') as f:
                    for page in pages:
                        page_path = page.get('path', '')
                        if page_path:
                            f.write(f"https://{cdn_host}/{page_path}\n")
                
                cmd = (
                    f'aria2c -i "{url_list_file}" -x 8 -s 8 '
                    f'--user-agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36" '
                    f'--referer="https://nhentai.net/" '
                    f'-d "{self.temp_path}" '
                    f'--max-tries=3 --retry-wait=2'
                )
                
                print(f"[NHENTAI-DIRECT] aria2c CDN={cdn_host} ({cdn_index+1}/{len(NHENTAI_IMAGE_CDNS)})", flush=True)
                
                result = subprocess.run(
                    cmd, shell=True, capture_output=True, text=True, timeout=900
                )
                
                downloaded = find_images(self.temp_path)
                print(f"[NHENTAI-DIRECT] aria2c 返回碼: {result.returncode}, 已下載: {len(downloaded)}/{len(pages)}", flush=True)
                
                if len(downloaded) >= len(pages) * 0.8:
                    # 下載足夠，成功
                    break
                elif cdn_index < len(NHENTAI_IMAGE_CDNS) - 1:
                    print(f"[NHENTAI-DIRECT] CDN {cdn_host} 下載不足，嘗試下一個 CDN", flush=True)
                else:
                    # 最後一個 CDN 也不夠
                    if len(downloaded) < len(pages) * 0.5:
                        logger.error(f"[NHENTAI-DIRECT] 所有 CDN 下載不足: {len(downloaded)}/{len(pages)}")
                        return False
                    print(f"[NHENTAI-DIRECT] 部分下載成功: {len(downloaded)}/{len(pages)}", flush=True)
        else:
            # Windows 環境：用 curl_cffi 逐頁下載，每頁嘗試所有 CDN
            download_fn = _get_download_fn()
            downloaded_count = 0
            
            for i, url in enumerate(image_urls):
                if self.is_cancelled():
                    return False
                
                filename = url.split('/')[-1]
                dest = self.temp_path / filename
                
                success = False
                for host in NHENTAI_IMAGE_CDNS:
                    try:
                        cdn_url = f"https://{host}/{pages[i].get('path', '')}"
                        resp = download_fn(cdn_url, timeout=30)
                        if resp.status_code == 200 and len(resp.content) > 1000:
                            with open(dest, 'wb') as f:
                                f.write(resp.content)
                            downloaded_count += 1
                            success = True
                            break
                    except Exception:
                        continue
                
                if not success:
                    logger.warning(f"[NHENTAI-DIRECT] 第 {i+1} 頁下載失敗")
            
            print(f"[NHENTAI-DIRECT] 下載完成: {downloaded_count}/{len(pages)}", flush=True)
            if downloaded_count < len(pages) * 0.5:
                return False
        
        # 清理 URL 列表檔
        url_list = self.temp_path / "urls.txt"
        if url_list.exists():
            url_list.unlink()
        
        return True
    
    def download_with_gallery_dl(self) -> bool:
        """
        使用 gallery-dl 下載圖片和 metadata
        
        Returns:
            成功返回 True，失敗返回 False
        """
        try:
            # 建立唯一的暫存目錄（統一使用 TEMP_DIR）
            self.temp_path = TEMP_DIR / f"dl_{int(time.time() * 1000)}"
            self.temp_path.mkdir(parents=True, exist_ok=True)
            
            print(f"[GALLERY-DL] 下載目錄: {self.temp_path}", flush=True)
            
            # 根據環境選擇 gallery-dl 執行方式與參數
            if IS_DOCKER:
                # Docker 環境：兩階段下載
                # 階段 1: 使用 gallery-dl --dump-json 獲取 metadata
                print(f"[GALLERY-DL] 階段1: 獲取 metadata...", flush=True)
                metadata_cmd = [
                    'gallery-dl',
                    '--dump-json',
                    '--user-agent', 'Mozilla/5.0',
                    self.url
                ]
                
                metadata_result = subprocess.run(
                    metadata_cmd,
                    capture_output=True,
                    text=True,
                    timeout=120
                )
                
                # 解析並儲存 metadata
                if metadata_result.returncode == 0 and metadata_result.stdout.strip():
                    try:
                        # gallery-dl --dump-json 輸出的是 JSON 陣列
                        metadata_list = json.loads(metadata_result.stdout)
                        if metadata_list and len(metadata_list) > 0:
                            # 取第一個元素的 metadata（通常包含 gallery info）
                            first_item = metadata_list[0]
                            if isinstance(first_item, list) and len(first_item) >= 2:
                                gallery_metadata = first_item[1]  # [url, metadata] 格式
                            else:
                                gallery_metadata = first_item
                            
                            # 儲存 metadata 到暫存目錄
                            metadata_file = self.temp_path / "gallery_metadata.json"
                            with open(metadata_file, 'w', encoding='utf-8') as f:
                                json.dump(gallery_metadata, f, ensure_ascii=False, indent=2)
                            print(f"[GALLERY-DL] Metadata 已儲存: {metadata_file}", flush=True)
                    except json.JSONDecodeError as e:
                        print(f"[GALLERY-DL] Metadata 解析失敗: {e}", flush=True)
                
                # 階段 2: 使用 gallery-dl -g + aria2c 多線程下載圖片
                print(f"[GALLERY-DL] 階段2: 多線程下載圖片...", flush=True)
                cmd = (
                    f'gallery-dl --user-agent "Mozilla/5.0" -g "{self.url}" | '
                    f'aria2c -i - -x 8 -s 8 --user-agent="Mozilla/5.0" -d "{self.temp_path}"'
                )
                
                logger.info(f"執行指令: {cmd}")
                print(f"[GALLERY-DL+ARIA2] 命令: {cmd}", flush=True)
                
                # 使用 shell=True 執行管道命令
                result = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=900
                )
            else:
                # Windows 環境：兩階段下載
                # 階段 1: 使用 gallery-dl --dump-json 獲取 metadata
                print(f"[GALLERY-DL] 階段1: 獲取 metadata...", flush=True)
                metadata_cmd = [
                    sys.executable,
                    '-m', 'gallery_dl',
                    '--dump-json',
                    self.url
                ]
                
                metadata_result = subprocess.run(
                    metadata_cmd,
                    capture_output=True,
                    text=True,
                    timeout=120
                )
                
                # 解析並儲存 metadata
                if metadata_result.returncode == 0 and metadata_result.stdout.strip():
                    try:
                        metadata_list = json.loads(metadata_result.stdout)
                        if metadata_list and len(metadata_list) > 0:
                            first_item = metadata_list[0]
                            if isinstance(first_item, list) and len(first_item) >= 2:
                                gallery_metadata = first_item[1]
                            else:
                                gallery_metadata = first_item
                            
                            metadata_file = self.temp_path / "gallery_metadata.json"
                            with open(metadata_file, 'w', encoding='utf-8') as f:
                                json.dump(gallery_metadata, f, ensure_ascii=False, indent=2)
                            print(f"[GALLERY-DL] Metadata 已儲存: {metadata_file}", flush=True)
                    except json.JSONDecodeError as e:
                        print(f"[GALLERY-DL] Metadata 解析失敗: {e}", flush=True)
                
                # 階段 2: 下載圖片
                print(f"[GALLERY-DL] 階段2: 下載圖片...", flush=True)
                
                # 設定檔路徑
                config_path = BASE_DIR / "config" / "gallery-dl.conf"
                
                cmd = [
                    sys.executable,
                    '-m', 'gallery_dl',
                    '--config', str(config_path),
                    '--dest', str(self.temp_path),
                    '--write-metadata',
                    self.url
                ]
                
                logger.info(f"執行指令: {' '.join(cmd)}")
                print(f"[GALLERY-DL] 命令: {cmd}", flush=True)
                
                # 執行 gallery-dl 命令
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=900
                )
            print(f"[GALLERY-DL] 執行完成", flush=True)
            
            # 強制輸出所有 gallery-dl 日誌（用於除錯）
            print(f"[GALLERY-DL] URL: {self.url}", flush=True)
            print(f"[GALLERY-DL] 返回碼: {result.returncode}", flush=True)
            print(f"[GALLERY-DL] STDOUT: {result.stdout[:2000] if result.stdout else '(空)'}", flush=True)
            print(f"[GALLERY-DL] STDERR: {result.stderr[:2000] if result.stderr else '(空)'}", flush=True)
            
            if result.returncode != 0:
                logger.error(f"gallery-dl 返回碼: {result.returncode}")
                logger.error(f"gallery-dl STDERR: {result.stderr}")
                logger.error(f"gallery-dl STDOUT: {result.stdout}")
                
                # 儲存詳細錯誤訊息供 Discord 回報
                # cmd 在 Docker 環境是字串，Windows 環境是列表
                cmd_str = cmd if isinstance(cmd, str) else ' '.join(cmd)
                error_lines = [
                    f"⚠️ **Debug 資訊**",
                    f"📦 版本: {VERSION}",
                    f"💻 環境: {'Docker' if IS_DOCKER else 'Windows'}",
                    f"📂 下載目錄: `{self.temp_path}`",
                    f"🔧 執行命令: `{cmd_str}`",
                    f"🔴 返回碼: {result.returncode}",
                ]
                
                if result.stderr:
                    error_lines.append(f"\n**STDERR:**\n```\n{result.stderr[:800]}\n```")
                if result.stdout:
                    error_lines.append(f"\n**STDOUT:**\n```\n{result.stdout[:800]}\n```")
                
                self.last_error = "\n".join(error_lines)
                return False
            
            logger.info(f"gallery-dl 輸出: {result.stdout}")
            return True
            
        except subprocess.TimeoutExpired:
            logger.error("gallery-dl 執行超時")
            return False
        except Exception as e:
            logger.error(f"gallery-dl 執行錯誤: {e}")
            return False
    
    def convert_to_pdf(self, images: List[Path], output_pdf: Path) -> bool:
        """
        使用分批處理將圖片轉換為等寬 PDF（低記憶體版本 + 線性化）
        
        v4.1.1 重構：解決大量圖片 (500+頁) 導致記憶體爆掉的問題
        - 使用分批處理，每批 200 張圖片（測試穩定）
        - 處理完一批後立即釋放記憶體
        - 生成多個小 PDF 後合併
        - 最後線性化加速網頁存取
        
        Args:
            images: 圖片檔案列表
            output_pdf: 輸出 PDF 路徑
        
        Returns:
            成功返回 True，失敗返回 False
        """
        if not images:
            logger.error("沒有圖片可供轉換")
            return False
        
        try:
            from utils.pdf_generator import convert_images_to_pdf_batched
            
            self.pdf_converting = True
            self.pdf_progress = 0
            
            # 確保輸出目錄存在
            output_pdf.parent.mkdir(parents=True, exist_ok=True)
            
            total = len(images)
            logger.info(f"轉換 {total} 張圖片為等寬 PDF (分批處理 + 線性化)")
            
            # 進度回報 callback
            def progress_callback(progress: int):
                self.pdf_progress = progress
            
            # 使用分批處理模組
            success = convert_images_to_pdf_batched(
                images=images,
                output_pdf=output_pdf,
                progress_callback=progress_callback,
                target_width=None,  # 自動計算
                batch_size=200  # 每批 200 張，測試穩定且效率高
            )
            
            # PDF 轉換完成
            self.pdf_progress = 100
            self.pdf_converting = False
            
            if success:
                logger.info(f"PDF 生成成功: {output_pdf}")
                return True
            else:
                logger.error("PDF 轉換失敗")
                return False
                
        except Exception as e:
            logger.error(f"PDF 轉換錯誤: {e}")
            import traceback
            logger.error(traceback.format_exc())
            self.pdf_converting = False
            return False
    
    def _process_jable_video(self, start_time: float) -> tuple:
        """
        處理 jable.tv 影片下載結果（無 PDF 轉換）

        gallery-dl 對 jable.tv 下載影片檔 (.mp4/.ts/.m3u8)，
        需要另行處理而非走圖片 → PDF 流程。

        Returns:
            (成功狀態, 結果訊息)
        """
        VIDEO_EXTENSIONS = {'.mp4', '.ts', '.m4v', '.mkv', '.webm', '.avi', '.flv'}

        # 找所有影片檔
        video_files = [
            f for f in self.temp_path.rglob('*')
            if f.is_file()
            and f.suffix.lower() in VIDEO_EXTENSIONS
            and not f.name.endswith('.part')
        ]

        elapsed = time.time() - start_time

        if not video_files:
            # 列出實際下載的檔案供除錯
            all_files = [str(f) for f in self.temp_path.rglob('*') if f.is_file()]
            print(f"[JABLE] 目錄檔案: {all_files[:20]}", flush=True)
            return False, (
                f"❌ Jable 下載失敗：找不到影片檔\n"
                f"🔗 {self.url}\n"
                f"⏱️ 耗時: {elapsed:.1f}s"
            )

        # 抓取頁面 metadata（標題/觀看數/愛心數）
        jable_info = fetch_jable_metadata(self.url)
        video_id = extract_jable_video_id(self.url)
        title = jable_info.get('title') or video_id
        views = jable_info.get('views', 0)
        likes = jable_info.get('likes', 0)
        safe_title = sanitize_filename(title)

        # 建立輸出目錄（以影片 ID 命名）
        self.output_path = DOWNLOAD_DIR / video_id
        if self.output_path.exists():
            self.output_path = DOWNLOAD_DIR / f"{video_id}_{int(time.time())}"
        self.output_path.mkdir(parents=True, exist_ok=True)

        # 移動影片檔到輸出目錄
        for vf in video_files:
            dest = self.output_path / vf.name
            shutil.move(str(vf), str(dest))
            logger.info(f"[Jable] 影片已移動: {dest.name}")

        # 清理暫存目錄
        if self.temp_path and self.temp_path.exists():
            shutil.rmtree(self.temp_path, ignore_errors=True)

        # 儲存簡易 metadata
        meta = {
            'title': title,
            'url': self.url,
            'video_id': video_id,
            'views': views,
            'likes': likes,
            'type': 'video',
            'source': 'jable.tv',
        }
        if self.downloader:
            meta['downloaded_by'] = self.downloader
        with open(self.output_path / 'metadata.json', 'w', encoding='utf-8') as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)

        elapsed_str = (
            f"{int(elapsed // 60)}分{int(elapsed % 60)}秒"
            if elapsed >= 60 else f"{elapsed:.1f}秒"
        )
        views_str = f"{views:,}" if views else "—"
        likes_str = f"{likes:,}" if likes else "—"

        return True, (
            f"✅ 完成: **{safe_title}**\n"
            f"🎬 影片 {len(video_files)} 個　"
            f"👁 {views_str}　❤️ {likes_str}　⏱️ {elapsed_str}\n"
            f"📁 {self.output_path}"
        )

    def process(self) -> tuple:
        """
        執行完整的下載處理流程
        
        Returns:
            (成功狀態, 結果訊息)
        """
        start_time = time.time()  # 開始計時
        
        try:
            # 檢查是否已被取消
            if self.is_cancelled():
                return False, "🚫 下載已取消"
            
            # 步驟 1: 下載
            logger.info(f"開始下載: {self.url}")
            print(f"[PROCESS] 開始下載: {self.url}", flush=True)
            
            # nhentai 直接使用 direct download（gallery-dl 的 nhentai API 已失效）
            if self._is_nhentai_url():
                print(f"[PROCESS] nhentai URL，使用直接下載...", flush=True)
                if not self.download_nhentai_direct():
                    if self.is_cancelled():
                        return False, "🚫 下載已取消"
                    error_detail = self.last_error if self.last_error else "nhentai 直接下載失敗"
                    elapsed = time.time() - start_time
                    return False, f"❌ 下載失敗\n🔗 {self.url}\n⏱️ 耗時: {elapsed:.1f}s\n\n{error_detail}"
            elif not self.download_with_gallery_dl():
                # 再次檢查是否被取消
                if self.is_cancelled():
                    return False, "🚫 下載已取消"
                
                error_detail = self.last_error if self.last_error else "未知原因"
                elapsed = time.time() - start_time
                return False, f"❌ 下載失敗\n🔗 {self.url}\n⏱️ 耗時: {elapsed:.1f}s\n\n{error_detail}"
            
            # 檢查是否已被取消
            if self.is_cancelled():
                return False, "🚫 下載已取消"
            
            # 尋找下載的內容
            # gallery-dl 可能會建立子目錄
            print(f"[PROCESS] 搜尋圖片目錄: {self.temp_path}", flush=True)
            images = find_images(self.temp_path)
            print(f"[PROCESS] 找到 {len(images)} 張圖片", flush=True)
            
            if not images:
                # ── Jable.tv 影片處理 ───────────────────────────────
                if is_jable_url(self.url):
                    return self._process_jable_video(start_time)
                # ─────────────────────────────────────────────────────
                
                if not images:
                    # 列出目錄內容以便除錯
                    try:
                        all_files = list(self.temp_path.rglob('*'))
                        print(f"[DEBUG] 目錄內所有檔案: {[str(f) for f in all_files[:20]]}", flush=True)
                    except Exception as e:
                        print(f"[DEBUG] 無法列出目錄: {e}", flush=True)
                    elapsed = time.time() - start_time
                    return False, f"❌ 找不到下載的圖片\n🔗 {self.url}\n⏱️ 耗時: {elapsed:.1f}s"
            
            logger.info(f"找到 {len(images)} 張圖片")
            
            # 步驟 2: 解析 metadata
            info_json = find_info_json(self.temp_path)
            
            if info_json:
                metadata = parse_gallery_dl_info(info_json)
            else:
                logger.warning("找不到 info.json，使用預設 metadata")
                metadata = None
            
            # 設定標題 - 優先使用日文標題
            if metadata:
                # 優先順序: 日文標題 > 英文標題 > URL ID
                if metadata.get('title_japanese'):
                    title = metadata['title_japanese']
                    logger.info(f"使用日文標題: {title}")
                elif metadata.get('title'):
                    title = metadata['title']
                    logger.info(f"使用英文標題: {title}")
                else:
                    title = None
            else:
                title = None

            # ── Jable.tv 补充：從番號查詢中文標題 + 觀看數/愛心數 ──
            jable_title = ''
            jable_views = 0
            jable_likes = 0
            jable_url = ''
            raw_title_for_jav = title or ''
            jav_code = extract_jav_code(raw_title_for_jav)
            if not jav_code:
                # 也嘗試從 URL 提取（不常見但保险）
                match_url = re.search(r'/g/(\d+)', self.url)
                if not match_url:
                    jav_code = ''
            if jav_code:
                logger.info(f"[Jable] 偵測到 JAV 番號: {jav_code}，查詢 jable.tv...")
                jable_data = fetch_jable_by_jav_code(jav_code)
                jable_title = jable_data.get('title', '')
                jable_views = jable_data.get('views', 0)
                jable_likes = jable_data.get('likes', 0)
                jable_url = jable_data.get('jable_url', '')
                if jable_title:
                    logger.info(f"[Jable] 中文標題: {jable_title}")
                    title = jable_title          # 用中文標題取代日文標題
                else:
                    logger.info(f"[Jable] 未找到中文標題，保留原日文標題")
            # ─────────────────────────────────────────────────────

            # 提取 gallery_id 用於目錄和檔名（避免路徑過長）
            gallery_id_for_path = metadata.get('gallery_id', '') if metadata else ''
            if not gallery_id_for_path:
                # 嘗試從 URL 提取
                match = re.search(r'/g/(\d+)', self.url)
                if match:
                    gallery_id_for_path = match.group(1)
                else:
                    gallery_id_for_path = str(int(time.time()))
            
            if not title:
                title = f"Gallery_{gallery_id_for_path}"
            
            safe_title = sanitize_filename(title)
            logger.info(f"使用標題: {safe_title}")
            logger.info(f"使用 Gallery ID 作為目錄名: {gallery_id_for_path}")
            
            # 建立輸出資料夾 - 使用 gallery_id 避免路徑過長
            self.output_path = DOWNLOAD_DIR / gallery_id_for_path
            
            # 如果資料夾已存在，使用時間戳命名避免覆蓋
            if self.output_path.exists():
                self.output_path = DOWNLOAD_DIR / f"{gallery_id_for_path}_{int(time.time())}"
                logger.info(f"資料夾已存在，使用新資料夾 {self.output_path}")
            
            self.output_path.mkdir(parents=True, exist_ok=True)
            
            # 步驟 3: 轉換為 PDF - 使用 gallery_id 作為檔名
            pdf_path = self.output_path / f"{gallery_id_for_path}.pdf"
            if not self.convert_to_pdf(images, pdf_path):
                return False, "❌ PDF 轉換失敗"
            
            # 步驟 3.1: 設定 PDF 標題 metadata
            try:
                import pikepdf
                with pikepdf.open(pdf_path, allow_overwriting_input=True) as pdf:
                    pdf.docinfo['/Title'] = title
                    pdf.save(pdf_path)
                logger.info(f"PDF 標題已設定: {title}")
            except Exception as e:
                logger.warning(f"設定 PDF 標題失敗: {e}")
            
            # 步驟 3.5: 複製第一張圖片作為封面
            if images:
                try:
                    first_image = images[0]
                    # 獲取副檔名
                    ext = first_image.suffix  # 例如 .jpg, .png
                    cover_path = self.output_path / f"cover{ext}"
                    # 複製第一張圖片
                    shutil.copy2(first_image, cover_path)
                    logger.info(f"封面已保存: {cover_path.name}")
                except Exception as e:
                    logger.warning(f"保存封面失敗: {e}")
            
            # 步驟 4: 獲取額外資訊（收藏數、評論）
            gallery_id = metadata.get('gallery_id', '') if metadata else ''
            if not gallery_id:
                # 嘗試從 URL 提取
                match = re.search(r'/g/(\d+)', self.url)
                if match:
                    gallery_id = match.group(1)
            
            nhentai_extra = {}
            if gallery_id:
                logger.info(f"獲取 nhentai 額外資訊 (ID: {gallery_id})...")
                nhentai_extra = fetch_nhentai_extra_info(gallery_id)
            
            # 步驟 5: 生成 Eagle metadata（包含擴展資訊）
            extra_info = None
            if metadata:
                extra_info = {
                    'title_japanese': metadata.get('title_japanese', ''),
                    'title_english': metadata.get('title', ''),  # 英文標題放 annotation
                    'title_pretty': metadata.get('title_pretty', ''),
                    'gallery_id': metadata.get('gallery_id', ''),
                    'pages': metadata.get('pages', 0),
                    'favorites': nhentai_extra.get('favorites', 0),  # 從 API 獲取
                    'category': metadata.get('category', ''),
                    'type': metadata.get('type', ''),
                    'artist': metadata.get('artist', []),
                    'group': metadata.get('group', []),
                    'parody': metadata.get('parody', []),
                    'character': metadata.get('character', []),
                    'language': metadata.get('language', ''),
                    'comments': nhentai_extra.get('comments', []),  # 評論
                    # Jable.tv 補充資料
                    'jable_views': jable_views,
                    'jable_likes': jable_likes,
                    'jable_url': jable_url,
                }
            
            eagle_metadata = create_eagle_metadata(
                title=title,  # 已經是日文標題優先
                url=metadata.get('url', self.url) if metadata else self.url,
                tags=metadata.get('tags', []) if metadata else [],
                annotation="",
                extra_info=extra_info,
                downloaded_by=self.downloader  # v4.0.0: 加入下載者資訊
            )
            
            # 確保輸出目錄存在（防止 UNC 路徑問題）
            self.output_path.mkdir(parents=True, exist_ok=True)
            
            metadata_path = self.output_path / "metadata.json"
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(eagle_metadata, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Eagle metadata 已生成: {metadata_path}")
            
            # 步驟 5: 清理暫存檔案
            if self.temp_path and self.temp_path.exists():
                shutil.rmtree(self.temp_path)
                logger.info(f"已清理暫存目錄: {self.temp_path}")
            
            # 計算耗時
            elapsed = time.time() - start_time
            if elapsed >= 60:
                elapsed_str = f"{int(elapsed // 60)}分{int(elapsed % 60)}秒"
            else:
                elapsed_str = f"{elapsed:.1f}秒"
            
            # 獲取頁數
            page_count = metadata.get('pages', len(images)) if metadata else len(images)
            
            # 轉換路徑為字串，確保 UNC 路徑正確顯示
            output_path_str = str(self.output_path)
            if output_path_str.startswith('\\\\'):
                output_path_str = output_path_str  # 已經是正確的 UNC 路徑
            elif output_path_str.startswith('\\') and not output_path_str.startswith('\\\\'):
                output_path_str = '\\' + output_path_str  # 補上缺少的斜線
            
            # 生成 PDF Web 連結 - 使用實際資料夾名稱（可能有時間戳後綴）
            folder_name = self.output_path.name  # 使用實際資料夾名稱
            pdf_filename = f"{gallery_id_for_path}.pdf"
            pdf_web_url = f"{PDF_WEB_BASE_URL}/{quote(folder_name)}/{quote(pdf_filename)}"
            
            # v4.0.0: 加入下載者資訊到完成訊息
            downloader_info = ""
            if self.downloader:
                from utils.user_display import format_downloader_info
                downloader_info = f"\n{format_downloader_info(self.downloader)}"
            
            # Jable.tv 補充資訊顯示
            jable_suffix = ''
            if jable_views or jable_likes:
                views_str = f"{jable_views:,}" if jable_views else "—"
                likes_str = f"{jable_likes:,}" if jable_likes else "—"
                jable_suffix = f"\n👁 {views_str}  ❤️ {likes_str}"

            # 計算 PDF 檔案大小
            pdf_size_str = ""
            try:
                pdf_full_path = self.output_path / f"{gallery_id_for_path}.pdf"
                if pdf_full_path.exists():
                    size_bytes = pdf_full_path.stat().st_size
                    if size_bytes >= 1024 * 1024 * 1024:
                        pdf_size_str = f" 💾 {size_bytes / (1024**3):.1f}GB"
                    elif size_bytes >= 1024 * 1024:
                        pdf_size_str = f" 💾 {size_bytes / (1024**2):.1f}MB"
                    else:
                        pdf_size_str = f" 💾 {size_bytes / 1024:.0f}KB"
            except Exception:
                pass

            # 使用純 URL 顯示（避免 markdown 連結被編碼的括號破壞）
            return True, f"✅ 完成: **{safe_title}**\n📄 {page_count}頁 ⏱️ {elapsed_str}{pdf_size_str}\n📥 {pdf_web_url}\n📁 {output_path_str}{jable_suffix}{downloader_info}"
            
        except Exception as e:
            logger.exception(f"處理過程發生錯誤: {e}")
            
            # 計算耗時
            elapsed = time.time() - start_time
            
            # 清理暫存檔案
            if self.temp_path and self.temp_path.exists():
                try:
                    shutil.rmtree(self.temp_path)
                except Exception:
                    pass
            
            return False, f"❌ 錯誤: {str(e)}\n⏱️ 耗時: {elapsed:.1f}s"
