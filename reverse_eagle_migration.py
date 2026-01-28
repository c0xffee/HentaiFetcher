#!/usr/bin/env python3
"""
Eagle Reverse Migration Tool
將 Eagle Library 中的本本遷移回 downloads/ 資料夾
"""

import json
import os
import shutil
from pathlib import Path
from datetime import datetime
import re
import argparse


# 預設下載者資訊（Stanley）
DEFAULT_DOWNLOADER = {
    "user_id": "624156551309033492",
    "username": "Stanley",
    "timestamp": ""  # 將在執行時設定為遷移時間
}


def load_analysis_report(report_path):
    """載入分析報告"""
    with open(report_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_imported_metadata(imported_dir, nhentai_id):
    """從 imported/ 資料夾載入 metadata（如果存在）"""
    metadata_path = Path(imported_dir) / nhentai_id / "metadata.json"
    if metadata_path.exists():
        try:
            with open(metadata_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"    ⚠️  讀取 imported/{nhentai_id}/metadata.json 失敗: {e}")
    return None


def load_eagle_metadata(eagle_library_path, eagle_item_id):
    """從 Eagle Library 載入 metadata"""
    metadata_path = Path(eagle_library_path) / f"{eagle_item_id}.info" / "metadata.json"
    if metadata_path.exists():
        try:
            with open(metadata_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"    ⚠️  讀取 Eagle metadata 失敗: {e}")
    return None


def find_pdf_in_eagle_folder(eagle_library_path, eagle_item_id):
    """在 Eagle 資料夾中找到 PDF 檔案"""
    folder_path = Path(eagle_library_path) / f"{eagle_item_id}.info"
    if folder_path.exists():
        for file in folder_path.iterdir():
            if file.suffix.lower() == '.pdf':
                return file
    return None


def extract_nhentai_info_from_annotation(annotation):
    """從 Eagle annotation 提取 nhentai 資訊"""
    info = {
        "pages": None,
        "favorites": None,
        "type": None,
        "language": None,
        "nhentai_id": None
    }
    
    if not annotation:
        return info
    
    # 提取頁數 (塘 鬆∵丙: 23)
    pages_match = re.search(r'鬆∵丙:\s*(\d+)', annotation)
    if pages_match:
        info["pages"] = int(pages_match.group(1))
    
    # 提取收藏數 (笶､・・謾ｶ阯乗丙: 3435)
    fav_match = re.search(r'謾ｶ阯乗丙:\s*(\d+)', annotation)
    if fav_match:
        info["favorites"] = int(fav_match.group(1))
    
    # 提取類型 (刀 鬘槫梛: doujinshi)
    type_match = re.search(r'鬘槫梛:\s*(\w+)', annotation)
    if type_match:
        info["type"] = type_match.group(1)
    
    # 提取語言 (倹 隱櫁ｨ: Chinese)
    lang_match = re.search(r'隱櫁ｨ:\s*(\w+)', annotation)
    if lang_match:
        info["language"] = lang_match.group(1)
    
    # 提取 ID (灯 ID: 285285)
    id_match = re.search(r'ID:\s*(\d+)', annotation)
    if id_match:
        info["nhentai_id"] = id_match.group(1)
    
    return info


def convert_eagle_to_hentaifetcher_metadata(eagle_meta, nhentai_id, imported_meta=None):
    """
    將 Eagle metadata 轉換為 HentaiFetcher 格式
    
    Args:
        eagle_meta: Eagle 的 metadata.json
        nhentai_id: nhentai ID
        imported_meta: imported/ 中的 metadata（如果有）
    """
    # 生成新的下載 ID (時間戳格式)
    download_id = f"L{int(datetime.now().timestamp() * 1000)}"
    
    # 基本資訊
    metadata = {
        "id": download_id,
        "name": eagle_meta.get("name", ""),
        "url": eagle_meta.get("url", f"https://nhentai.net/g/{nhentai_id}/"),
        "tags": eagle_meta.get("tags", []),
        "annotation": ""  # 將重新格式化
    }
    
    # 從 Eagle annotation 提取資訊
    eagle_annotation = eagle_meta.get("annotation", "")
    extracted_info = extract_nhentai_info_from_annotation(eagle_annotation)
    
    # 重新格式化 annotation（HentaiFetcher 格式）
    # 保留原始標題（從 annotation 中提取）
    original_title_match = re.search(r'当 闍ｱ譁・ｨ咎｡・(.+?)\n', eagle_annotation)
    original_title = original_title_match.group(1).strip() if original_title_match else metadata["name"]
    
    annotation_parts = [f"当 標題：{original_title}"]
    
    if extracted_info["pages"]:
        annotation_parts.append(f"塘 頁數: {extracted_info['pages']}")
    
    if extracted_info["favorites"]:
        annotation_parts.append(f"笶 收藏數: {extracted_info['favorites']}")
    
    if extracted_info["type"]:
        annotation_parts.append(f"刀 類型: {extracted_info['type']}")
    
    if extracted_info["language"]:
        annotation_parts.append(f"倹 語言: {extracted_info['language']}")
    
    # 提取作者、團體等資訊
    for tag in metadata["tags"]:
        if tag.startswith("artist:"):
            annotation_parts.append(f"耳 作者: {tag.replace('artist:', '')}")
        elif tag.startswith("group:"):
            annotation_parts.append(f"則 團體: {tag.replace('group:', '')}")
        elif tag.startswith("parody:"):
            annotation_parts.append(f"汐 原作: {tag.replace('parody:', '')}")
        elif tag.startswith("character:"):
            char_list = [t.replace('character:', '') for t in metadata["tags"] if t.startswith("character:")]
            if char_list:
                annotation_parts.append(f"側 角色: {', '.join(char_list)}")
            break
    
    annotation_parts.append(f"灯 ID: {nhentai_id}")
    
    # 添加遷移時間
    migration_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    annotation_parts.append(f"\n竢 遷移時間: {migration_time}")
    annotation_parts.append("踏 Migrated from Eagle Library")
    
    metadata["annotation"] = "\n".join(annotation_parts)
    
    # 處理下載者資訊
    # 優先順序：imported_meta > DEFAULT_DOWNLOADER
    if imported_meta and "downloaded_by" in imported_meta:
        metadata["downloaded_by"] = imported_meta["downloaded_by"]
    else:
        # 使用預設下載者（Stanley），時間戳設為當前時間
        metadata["downloaded_by"] = {
            "user_id": DEFAULT_DOWNLOADER["user_id"],
            "username": DEFAULT_DOWNLOADER["username"],
            "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
        }
    
    return metadata


def migrate_single_item(item, eagle_library_path, downloads_dir, imported_dir, dry_run=False):
    """
    遷移單個項目
    
    Returns:
        dict: 包含狀態和訊息的結果
    """
    nhentai_id = item["nhentai_id"]
    eagle_item_id = item["eagle_item_id"]
    
    result = {
        "nhentai_id": nhentai_id,
        "eagle_item_id": eagle_item_id,
        "status": "pending",
        "message": ""
    }
    
    # 檢查 downloads/ 是否已存在
    target_dir = Path(downloads_dir) / nhentai_id
    if target_dir.exists():
        result["status"] = "skipped"
        result["message"] = "已存在於 downloads/"
        return result
    
    # 載入 Eagle metadata
    eagle_meta = load_eagle_metadata(eagle_library_path, eagle_item_id)
    if not eagle_meta:
        result["status"] = "failed"
        result["message"] = "無法讀取 Eagle metadata"
        return result
    
    # 找到 PDF 檔案
    pdf_file = find_pdf_in_eagle_folder(eagle_library_path, eagle_item_id)
    if not pdf_file:
        result["status"] = "failed"
        result["message"] = "找不到 PDF 檔案"
        return result
    
    # 載入 imported/ 的 metadata（如果有）
    imported_meta = load_imported_metadata(imported_dir, nhentai_id)
    
    # 轉換 metadata
    hentai_meta = convert_eagle_to_hentaifetcher_metadata(
        eagle_meta, 
        nhentai_id, 
        imported_meta
    )
    
    if dry_run:
        result["status"] = "dry_run_ok"
        result["message"] = f"✅ 可以遷移（PDF: {pdf_file.name}, 下載者: {hentai_meta['downloaded_by']['username']}）"
        result["metadata_preview"] = hentai_meta
        return result
    
    # 執行實際遷移
    try:
        # 建立目標資料夾
        target_dir.mkdir(parents=True, exist_ok=True)
        
        # 複製 PDF
        target_pdf = target_dir / pdf_file.name
        shutil.copy2(pdf_file, target_pdf)
        
        # 寫入 metadata.json
        metadata_path = target_dir / "metadata.json"
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(hentai_meta, f, ensure_ascii=False, indent=2)
        
        result["status"] = "success"
        result["message"] = f"✅ 遷移成功（下載者: {hentai_meta['downloaded_by']['username']}）"
        return result
        
    except Exception as e:
        result["status"] = "failed"
        result["message"] = f"❌ 遷移失敗: {str(e)}"
        # 清理失敗的資料夾
        if target_dir.exists():
            shutil.rmtree(target_dir)
        return result


def handle_duplicate_nhentai_ids(migration_plan):
    """
    處理重複的 nhentai ID（選擇最新的 Eagle Item）
    
    Returns:
        list: 去重後的遷移計畫
    """
    # 按 nhentai_id 分組
    id_groups = {}
    for item in migration_plan:
        nhentai_id = item["nhentai_id"]
        if nhentai_id not in id_groups:
            id_groups[nhentai_id] = []
        id_groups[nhentai_id].append(item)
    
    # 選擇每組中的一個項目（優先選擇有下載者資訊的）
    deduplicated = []
    duplicates_info = []
    
    for nhentai_id, items in id_groups.items():
        if len(items) > 1:
            # 優先選擇有下載者資訊的
            items_with_downloader = [i for i in items if i["downloaded_by"]]
            if items_with_downloader:
                selected = items_with_downloader[0]
            else:
                # 都沒有就選第一個
                selected = items[0]
            
            duplicates_info.append({
                "nhentai_id": nhentai_id,
                "total": len(items),
                "selected": selected["eagle_item_id"],
                "skipped": [i["eagle_item_id"] for i in items if i != selected]
            })
            deduplicated.append(selected)
        else:
            deduplicated.append(items[0])
    
    return deduplicated, duplicates_info


def main():
    parser = argparse.ArgumentParser(description='Eagle Reverse Migration Tool')
    parser.add_argument('--dry-run', action='store_true', help='執行模擬測試，不實際複製檔案')
    parser.add_argument('--execute', action='store_true', help='執行實際遷移')
    args = parser.parse_args()
    
    if not args.dry_run and not args.execute:
        print("❌ 請指定 --dry-run 或 --execute")
        print("   --dry-run: 模擬測試，不實際複製檔案")
        print("   --execute: 執行實際遷移")
        return
    
    # 路徑配置
    BASE_DIR = Path(__file__).parent
    DOWNLOADS_DIR = BASE_DIR / "downloads"
    IMPORTED_DIR = BASE_DIR / "imported"
    EAGLE_LIBRARY = Path("//192.168.10.2/docker/Eagle/nHentai.library/images")
    ANALYSIS_REPORT = BASE_DIR / "eagle_migration_analysis.json"
    
    print("=" * 70)
    if args.dry_run:
        print("🔍 Eagle Reverse Migration - DRY RUN MODE")
    else:
        print("🚀 Eagle Reverse Migration - EXECUTION MODE")
    print("=" * 70)
    print()
    
    # 載入分析報告
    print("📊 載入分析報告...")
    report = load_analysis_report(ANALYSIS_REPORT)
    migration_plan = report["migration_plan"]
    print(f"   找到 {len(migration_plan)} 個需要遷移的項目")
    print()
    
    # 處理重複的 nhentai ID
    print("🔗 處理重複的 nhentai ID...")
    deduplicated_plan, duplicates_info = handle_duplicate_nhentai_ids(migration_plan)
    print(f"   去重後: {len(deduplicated_plan)} 個項目")
    if duplicates_info:
        print(f"   ⚠️  發現 {len(duplicates_info)} 個重複的 nhentai ID")
        for dup in duplicates_info[:5]:  # 只顯示前 5 個
            print(f"      - {dup['nhentai_id']}: {dup['total']} 個版本，選擇 {dup['selected']}")
        if len(duplicates_info) > 5:
            print(f"      ... 還有 {len(duplicates_info) - 5} 個重複項目")
    print()
    
    # 執行遷移
    print(f"{'🔍 開始模擬測試' if args.dry_run else '🚀 開始遷移'}...")
    print()
    
    results = {
        "success": [],
        "failed": [],
        "skipped": [],
        "dry_run_ok": []
    }
    
    total = len(deduplicated_plan)
    for i, item in enumerate(deduplicated_plan, 1):
        nhentai_id = item["nhentai_id"]
        print(f"[{i}/{total}] {nhentai_id}...", end=" ")
        
        result = migrate_single_item(
            item,
            EAGLE_LIBRARY,
            DOWNLOADS_DIR,
            IMPORTED_DIR,
            dry_run=args.dry_run
        )
        
        print(result["message"])
        results[result["status"]].append(result)
        
        # 每 10 個項目顯示一次進度摘要
        if i % 10 == 0:
            print(f"   📊 進度: {i}/{total} ({i/total*100:.1f}%)")
            print()
    
    # 顯示結果摘要
    print()
    print("=" * 70)
    print("📊 遷移結果摘要")
    print("=" * 70)
    
    if args.dry_run:
        print(f"✅ 可以遷移:    {len(results['dry_run_ok']):>4} 個")
    else:
        print(f"✅ 成功遷移:    {len(results['success']):>4} 個")
    
    print(f"⏭️  跳過（已存在）: {len(results['skipped']):>4} 個")
    print(f"❌ 失敗:        {len(results['failed']):>4} 個")
    print()
    
    # 顯示失敗項目
    if results['failed']:
        print("❌ 失敗項目:")
        for r in results['failed'][:10]:  # 只顯示前 10 個
            print(f"   - {r['nhentai_id']}: {r['message']}")
        if len(results['failed']) > 10:
            print(f"   ... 還有 {len(results['failed']) - 10} 個失敗項目")
        print()
    
    # 儲存遷移報告
    report_file = BASE_DIR / ("migration_dry_run_report.json" if args.dry_run else "migration_report.json")
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "mode": "dry_run" if args.dry_run else "execute",
            "total_items": len(deduplicated_plan),
            "duplicates_found": len(duplicates_info),
            "results": results,
            "summary": {
                "success" if not args.dry_run else "dry_run_ok": len(results.get('success', []) if not args.dry_run else results.get('dry_run_ok', [])),
                "skipped": len(results['skipped']),
                "failed": len(results['failed'])
            }
        }, f, ensure_ascii=False, indent=2)
    
    print(f"📄 詳細報告已儲存: {report_file.name}")
    print()
    
    if args.dry_run:
        print("✅ Dry Run 完成！")
        print("👉 如果結果正確，請執行: python reverse_eagle_migration.py --execute")
    else:
        print("✅ 遷移完成！")
        print("👉 下一步: 檢查 downloads/ 資料夾並測試 Discord Bot")
    
    print("=" * 70)


if __name__ == "__main__":
    main()
