#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF Generator - 低記憶體分批處理模組
=====================================
解決大量圖片 (500+頁) 轉換 PDF 時的記憶體爆掉問題

設計原則:
1. 分批處理 - 每批 BATCH_SIZE 張圖片
2. 即時釋放 - 處理完一批立即清理記憶體
3. 分段合併 - 先生成多個小 PDF，最後合併
4. 進度回報 - 透過 callback 回報進度

使用方式:
    from utils.pdf_generator import convert_images_to_pdf_batched
    
    success = convert_images_to_pdf_batched(
        images=[Path('1.jpg'), Path('2.jpg'), ...],
        output_pdf=Path('output.pdf'),
        progress_callback=lambda p: print(f"{p}%"),
        target_width=1280  # 可選，預設自動計算
    )
"""

import gc
import logging
from io import BytesIO
from pathlib import Path
from typing import List, Optional, Callable

logger = logging.getLogger('HentaiFetcher')

# 配置常數
BATCH_SIZE = 30  # 每批處理的圖片數量（降低記憶體使用）
MAX_WIDTH = 1280  # 等寬 PDF 的目標寬度上限


def _get_image_dimensions(image_path: Path) -> tuple:
    """
    快速讀取圖片尺寸（不載入完整圖片到記憶體）
    
    Returns:
        (width, height) 或 (0, 0) 如果失敗
    """
    try:
        from PIL import Image
        with Image.open(image_path) as img:
            return img.size
    except Exception as e:
        logger.warning(f"無法讀取圖片尺寸: {image_path}, 錯誤: {e}")
        return (0, 0)


def _process_single_image(image_path: Path, target_width: int) -> Optional[bytes]:
    """
    處理單張圖片：讀取、轉換 RGB、調整寬度、返回 JPEG bytes
    
    Args:
        image_path: 圖片路徑
        target_width: 目標寬度
        
    Returns:
        JPEG bytes 或 None 如果失敗
    """
    try:
        from PIL import Image
        
        with Image.open(image_path) as img:
            # 轉換為 RGB（PDF 不支援 RGBA 透明通道）
            if img.mode in ('RGBA', 'P', 'LA'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                if img.mode in ('RGBA', 'LA'):
                    background.paste(img, mask=img.split()[-1])
                    img = background
                else:
                    img = img.convert('RGB')
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            
            # 調整寬度（如果需要）
            if img.width != target_width:
                ratio = target_width / img.width
                new_height = int(img.height * ratio)
                img = img.resize((target_width, new_height), Image.Resampling.LANCZOS)
            
            # 轉換為 JPEG bytes
            buffer = BytesIO()
            img.save(buffer, format='JPEG', quality=90)
            return buffer.getvalue()
            
    except Exception as e:
        logger.error(f"處理圖片失敗: {image_path}, 錯誤: {e}")
        return None


def _create_pdf_from_jpeg_bytes(jpeg_list: List[bytes], output_path: Path) -> bool:
    """
    從 JPEG bytes 列表創建 PDF
    
    Args:
        jpeg_list: JPEG bytes 列表
        output_path: 輸出 PDF 路徑
        
    Returns:
        成功返回 True
    """
    try:
        from PIL import Image
        
        if not jpeg_list:
            return False
        
        # 從 bytes 重建 PIL Image
        images = []
        for jpeg_bytes in jpeg_list:
            img = Image.open(BytesIO(jpeg_bytes))
            images.append(img)
        
        # 保存為 PDF
        first_image = images[0]
        rest_images = images[1:] if len(images) > 1 else []
        
        first_image.save(
            output_path,
            "PDF",
            save_all=True,
            append_images=rest_images,
            resolution=100.0
        )
        
        # 清理
        for img in images:
            img.close()
        
        return True
        
    except Exception as e:
        logger.error(f"創建 PDF 失敗: {e}")
        return False


def _merge_pdfs(pdf_paths: List[Path], output_path: Path) -> bool:
    """
    合併多個 PDF 為一個
    
    Args:
        pdf_paths: PDF 路徑列表
        output_path: 輸出路徑
        
    Returns:
        成功返回 True
    """
    try:
        import pikepdf
        
        with pikepdf.Pdf.new() as merged:
            for pdf_path in pdf_paths:
                with pikepdf.open(pdf_path) as src:
                    merged.pages.extend(src.pages)
            
            merged.save(output_path)
        
        return True
        
    except Exception as e:
        logger.error(f"合併 PDF 失敗: {e}")
        return False


def _linearize_pdf(input_path: Path, output_path: Path) -> bool:
    """
    線性化 PDF (Fast Web View)
    
    Args:
        input_path: 輸入 PDF 路徑
        output_path: 輸出 PDF 路徑（可以是同一個檔案）
        
    Returns:
        成功返回 True
    """
    try:
        import pikepdf
        
        with pikepdf.open(input_path) as pdf:
            pdf.save(output_path, linearize=True)
        
        return True
        
    except Exception as e:
        logger.warning(f"線性化失敗，保留非線性化版本: {e}")
        # 如果是同一個檔案，不需要處理
        if input_path != output_path:
            import shutil
            shutil.copy2(input_path, output_path)
        return False


def calculate_target_width(images: List[Path], max_width: int = MAX_WIDTH) -> int:
    """
    計算目標寬度：取所有圖片中的最大寬度，但不超過 max_width
    
    Args:
        images: 圖片路徑列表
        max_width: 寬度上限
        
    Returns:
        目標寬度
    """
    detected_max = 0
    
    # 只檢查前 10 張和最後 10 張以加速
    sample_images = images[:10] + images[-10:] if len(images) > 20 else images
    
    for img_path in sample_images:
        width, _ = _get_image_dimensions(img_path)
        if width > detected_max:
            detected_max = width
    
    # 如果偵測失敗，使用預設值
    if detected_max == 0:
        detected_max = 1280
    
    return min(detected_max, max_width)


def convert_images_to_pdf_batched(
    images: List[Path],
    output_pdf: Path,
    progress_callback: Optional[Callable[[int], None]] = None,
    target_width: Optional[int] = None,
    batch_size: int = BATCH_SIZE
) -> bool:
    """
    分批處理圖片轉換為等寬 PDF（低記憶體版本）
    
    流程:
    1. 階段 1 (0-10%): 計算目標寬度
    2. 階段 2 (10-80%): 分批處理圖片，生成多個小 PDF
    3. 階段 3 (80-90%): 合併所有小 PDF
    4. 階段 4 (90-100%): 線性化最終 PDF
    
    Args:
        images: 圖片路徑列表（已排序）
        output_pdf: 輸出 PDF 路徑
        progress_callback: 進度回報函數，接收 0-100 的整數
        target_width: 目標寬度，如果為 None 則自動計算
        batch_size: 每批處理的圖片數量
        
    Returns:
        成功返回 True，失敗返回 False
    """
    if not images:
        logger.error("沒有圖片可供轉換")
        return False
    
    def report_progress(percent: int):
        if progress_callback:
            try:
                progress_callback(percent)
            except Exception:
                pass
    
    try:
        import tempfile
        import shutil
        
        total = len(images)
        logger.info(f"[PDF Generator] 開始處理 {total} 張圖片 (分批大小: {batch_size})")
        
        # 建立暫存目錄
        temp_dir = Path(tempfile.mkdtemp(prefix='pdf_batch_'))
        temp_pdfs: List[Path] = []
        
        try:
            # ===== 階段 1: 計算目標寬度 (0-10%) =====
            logger.info("[PDF Generator] 階段 1/4: 分析圖片尺寸...")
            report_progress(0)
            
            if target_width is None:
                target_width = calculate_target_width(images)
            
            logger.info(f"[PDF Generator] 目標寬度: {target_width}px")
            report_progress(10)
            
            # ===== 階段 2: 分批處理圖片 (10-80%) =====
            logger.info("[PDF Generator] 階段 2/4: 分批處理圖片...")
            
            num_batches = (total + batch_size - 1) // batch_size
            processed = 0
            
            for batch_idx in range(num_batches):
                start_idx = batch_idx * batch_size
                end_idx = min(start_idx + batch_size, total)
                batch_images = images[start_idx:end_idx]
                
                logger.info(f"[PDF Generator] 處理批次 {batch_idx + 1}/{num_batches} (圖片 {start_idx + 1}-{end_idx})")
                
                # 處理這一批圖片
                jpeg_bytes_list = []
                for img_path in batch_images:
                    jpeg_bytes = _process_single_image(img_path, target_width)
                    if jpeg_bytes:
                        jpeg_bytes_list.append(jpeg_bytes)
                    processed += 1
                    
                    # 更新進度 (10% - 80% 範圍)
                    progress = 10 + int((processed / total) * 70)
                    report_progress(progress)
                
                # 生成這一批的 PDF
                if jpeg_bytes_list:
                    batch_pdf = temp_dir / f"batch_{batch_idx:04d}.pdf"
                    if _create_pdf_from_jpeg_bytes(jpeg_bytes_list, batch_pdf):
                        temp_pdfs.append(batch_pdf)
                
                # 清理這一批的記憶體
                del jpeg_bytes_list
                gc.collect()
            
            if not temp_pdfs:
                logger.error("[PDF Generator] 沒有成功生成任何批次 PDF")
                return False
            
            # ===== 階段 3: 合併 PDF (80-90%) =====
            logger.info(f"[PDF Generator] 階段 3/4: 合併 {len(temp_pdfs)} 個批次 PDF...")
            report_progress(80)
            
            # 確保輸出目錄存在
            output_pdf.parent.mkdir(parents=True, exist_ok=True)
            
            if len(temp_pdfs) == 1:
                # 只有一個批次，直接使用
                merged_pdf = temp_pdfs[0]
            else:
                # 多個批次需要合併
                merged_pdf = temp_dir / "merged.pdf"
                if not _merge_pdfs(temp_pdfs, merged_pdf):
                    logger.error("[PDF Generator] 合併 PDF 失敗")
                    return False
            
            report_progress(90)
            
            # ===== 階段 4: 線性化 (90-100%) =====
            logger.info("[PDF Generator] 階段 4/4: PDF 線性化 (Fast Web View)...")
            
            _linearize_pdf(merged_pdf, output_pdf)
            
            report_progress(100)
            
            # 確認 PDF 已生成
            if output_pdf.exists() and output_pdf.stat().st_size > 0:
                file_size_mb = output_pdf.stat().st_size / (1024 * 1024)
                logger.info(f"[PDF Generator] PDF 生成成功: {output_pdf} ({file_size_mb:.2f} MB)")
                return True
            else:
                logger.error("[PDF Generator] PDF 檔案未生成或為空")
                return False
                
        finally:
            # 清理暫存目錄
            try:
                shutil.rmtree(temp_dir)
                logger.info(f"[PDF Generator] 已清理暫存目錄: {temp_dir}")
            except Exception as e:
                logger.warning(f"[PDF Generator] 清理暫存目錄失敗: {e}")
            
            # 強制 GC
            gc.collect()
    
    except Exception as e:
        logger.error(f"[PDF Generator] PDF 轉換錯誤: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False
