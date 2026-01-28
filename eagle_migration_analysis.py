#!/usr/bin/env python3
"""
Eagle Reverse Migration Analysis Tool
分析當前 downloads/, imported/, Eagle Library 的狀態
生成遷移計畫
"""

import json
import os
from pathlib import Path
from datetime import datetime
from collections import defaultdict


def analyze_downloads(downloads_dir):
    """分析 downloads/ 資料夾"""
    items = []
    for folder in Path(downloads_dir).iterdir():
        if not folder.is_dir():
            continue
        
        metadata_path = folder / "metadata.json"
        if metadata_path.exists():
            try:
                with open(metadata_path, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                
                # 從 URL 提取 nhentai ID
                nhentai_id = folder.name
                items.append({
                    "nhentai_id": nhentai_id,
                    "folder": folder.name,
                    "has_pdf": any(folder.glob("*.pdf")),
                    "has_metadata": True,
                    "downloaded_by": metadata.get("downloaded_by", None)
                })
            except Exception as e:
                print(f"⚠️  讀取 {folder.name} metadata 失敗: {e}")
    
    return items


def analyze_imported(imported_dir):
    """分析 imported/ 資料夾"""
    items = []
    if not Path(imported_dir).exists():
        return items
    
    for folder in Path(imported_dir).iterdir():
        if not folder.is_dir():
            continue
        
        metadata_path = folder / "metadata.json"
        if metadata_path.exists():
            try:
                with open(metadata_path, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                
                nhentai_id = folder.name
                items.append({
                    "nhentai_id": nhentai_id,
                    "folder": folder.name,
                    "has_pdf": any(folder.glob("*.pdf")),
                    "has_metadata": True,
                    "downloaded_by": metadata.get("downloaded_by", None)
                })
            except Exception as e:
                print(f"⚠️  讀取 imported/{folder.name} metadata 失敗: {e}")
    
    return items


def analyze_eagle_library(eagle_library_path):
    """分析 Eagle Library"""
    items = []
    if not Path(eagle_library_path).exists():
        print(f"⚠️  Eagle Library 路徑不存在: {eagle_library_path}")
        return items
    
    for folder in Path(eagle_library_path).iterdir():
        if not folder.is_dir() or not folder.name.endswith('.info'):
            continue
        
        metadata_path = folder / "metadata.json"
        if metadata_path.exists():
            try:
                with open(metadata_path, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                
                # 從 URL 提取 nhentai ID
                url = metadata.get("url", "")
                nhentai_id = None
                if "nhentai.net/g/" in url:
                    nhentai_id = url.split("/g/")[1].rstrip("/")
                
                eagle_item_id = metadata.get("id", folder.name.replace(".info", ""))
                
                items.append({
                    "eagle_item_id": eagle_item_id,
                    "nhentai_id": nhentai_id,
                    "folder": folder.name,
                    "has_pdf": any(folder.glob("*.pdf")),
                    "has_metadata": True,
                    "title": metadata.get("name", ""),
                    "url": url,
                    "tags": metadata.get("tags", []),
                    "annotation": metadata.get("annotation", "")
                })
            except Exception as e:
                print(f"⚠️  讀取 Eagle {folder.name} metadata 失敗: {e}")
    
    return items


def analyze_imports_index(index_path):
    """分析 imports-index.json"""
    if not Path(index_path).exists():
        return {}
    
    try:
        with open(index_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data.get("imports", {})
    except Exception as e:
        print(f"⚠️  讀取 imports-index.json 失敗: {e}")
        return {}


def main():
    # 路徑配置
    BASE_DIR = Path(__file__).parent
    DOWNLOADS_DIR = BASE_DIR / "downloads"
    IMPORTED_DIR = BASE_DIR / "imported"
    EAGLE_LIBRARY = Path("//192.168.10.2/docker/Eagle/nHentai.library/images")
    INDEX_FILE = BASE_DIR / "imports-index.json"
    OUTPUT_FILE = BASE_DIR / "eagle_migration_analysis.json"
    
    print("=" * 60)
    print("🔍 Eagle Reverse Migration Analysis")
    print("=" * 60)
    print()
    
    # Step 1: 分析各個資料來源
    print("📊 Step 1: 分析資料來源...")
    print()
    
    print("  [1/4] 分析 downloads/ 資料夾...")
    downloads_items = analyze_downloads(DOWNLOADS_DIR)
    print(f"        ✅ 找到 {len(downloads_items)} 個項目")
    
    print("  [2/4] 分析 imported/ 資料夾...")
    imported_items = analyze_imported(IMPORTED_DIR)
    print(f"        ✅ 找到 {len(imported_items)} 個項目")
    
    print("  [3/4] 分析 Eagle Library...")
    eagle_items = analyze_eagle_library(EAGLE_LIBRARY)
    print(f"        ✅ 找到 {len(eagle_items)} 個項目")
    
    print("  [4/4] 分析 imports-index.json...")
    index_data = analyze_imports_index(INDEX_FILE)
    print(f"        ✅ 找到 {len(index_data)} 個索引記錄")
    print()
    
    # Step 2: 建立 nhentai_id 對應表
    print("🔗 Step 2: 建立資料對應表...")
    
    # downloads 中的 ID
    downloads_ids = {item["nhentai_id"] for item in downloads_items}
    
    # imported 中的 ID
    imported_ids = {item["nhentai_id"] for item in imported_items}
    
    # Eagle 中的 ID（排除 None）
    eagle_ids = {item["nhentai_id"] for item in eagle_items if item["nhentai_id"]}
    
    # 只存在於 Eagle 的項目（需要遷移）
    eagle_only_ids = eagle_ids - downloads_ids
    
    # 同時存在於 downloads 和 Eagle 的項目（可能需要檢查）
    both_ids = eagle_ids & downloads_ids
    
    print(f"  📥 downloads/ 獨有: {len(downloads_ids - eagle_ids)} 個")
    print(f"  📦 imported/ 獨有: {len(imported_ids - eagle_ids - downloads_ids)} 個")
    print(f"  🦅 Eagle 獨有（需遷移）: {len(eagle_only_ids)} 個")
    print(f"  🔄 同時存在: {len(both_ids)} 個")
    print()
    
    # Step 3: 建立遷移計畫
    print("📋 Step 3: 建立遷移計畫...")
    
    migration_plan = []
    for item in eagle_items:
        nhentai_id = item["nhentai_id"]
        if not nhentai_id:
            continue
        
        if nhentai_id in eagle_only_ids:
            # 需要遷移
            # 檢查 imported/ 是否有對應的 downloaded_by 資訊
            downloaded_by = None
            for imp_item in imported_items:
                if imp_item["nhentai_id"] == nhentai_id:
                    downloaded_by = imp_item.get("downloaded_by")
                    break
            
            migration_plan.append({
                "nhentai_id": nhentai_id,
                "eagle_item_id": item["eagle_item_id"],
                "title": item["title"],
                "url": item["url"],
                "has_imported_backup": nhentai_id in imported_ids,
                "downloaded_by": downloaded_by,
                "action": "MIGRATE"
            })
    
    print(f"  ✅ 需要遷移 {len(migration_plan)} 個項目")
    print()
    
    # Step 4: 生成分析報告
    print("💾 Step 4: 生成分析報告...")
    
    report = {
        "analysis_date": datetime.now().isoformat(),
        "summary": {
            "downloads_count": len(downloads_items),
            "imported_count": len(imported_items),
            "eagle_count": len(eagle_items),
            "index_count": len(index_data),
            "eagle_only_count": len(eagle_only_ids),
            "migration_needed": len(migration_plan),
            "both_exist_count": len(both_ids)
        },
        "downloads_items": downloads_items,
        "imported_items": imported_items,
        "eagle_items": eagle_items,
        "eagle_only_ids": list(eagle_only_ids),
        "migration_plan": migration_plan
    }
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"  ✅ 報告已儲存至: {OUTPUT_FILE.name}")
    print()
    
    # Step 5: 備份索引檔案
    print("💾 Step 5: 備份索引檔案...")
    if INDEX_FILE.exists():
        BACKUP_FILE = INDEX_FILE.with_suffix(".json.backup")
        import shutil
        shutil.copy2(INDEX_FILE, BACKUP_FILE)
        print(f"  ✅ 備份已建立: {BACKUP_FILE.name}")
    else:
        print(f"  ⚠️  索引檔案不存在，跳過備份")
    print()
    
    # 顯示摘要
    print("=" * 60)
    print("📊 分析摘要")
    print("=" * 60)
    print(f"downloads/ 項目數:        {len(downloads_items):>4} 個")
    print(f"imported/ 項目數:         {len(imported_items):>4} 個")
    print(f"Eagle Library 項目數:     {len(eagle_items):>4} 個")
    print(f"imports-index 記錄數:     {len(index_data):>4} 個")
    print()
    print(f"🦅 Eagle 獨有（需遷移）:   {len(eagle_only_ids):>4} 個")
    print(f"🔄 同時存在於兩邊:        {len(both_ids):>4} 個")
    print()
    print("⚠️  注意事項:")
    print("  - 同時存在的項目將被跳過（保留 downloads/ 的版本）")
    print("  - Eagle 獨有的項目將被遷移回 downloads/")
    print("  - 如果 imported/ 有備份，將復原 downloaded_by 資訊")
    print("  - 否則將設為預設下載者（需在遷移腳本中指定）")
    print()
    print("✅ 分析完成！")
    print(f"📄 詳細報告: {OUTPUT_FILE.name}")
    print()
    print("下一步: 執行 reverse_eagle_migration.py --dry-run")
    print("=" * 60)


if __name__ == "__main__":
    main()
