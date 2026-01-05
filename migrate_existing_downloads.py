#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Migrate Existing Downloads - Set Downloader to Stanley
=======================================================
一次性腳本：為所有現有的本本設定下載者為 Stanley (stanley.x_x)

這個腳本會：
1. 掃描 downloads/ 資料夾中的所有 metadata.json
2. 掃描 Eagle Library 中的所有 metadata.json
3. 為沒有 downloaded_by 欄位的 metadata 補充下載者資訊
"""

import json
import sys
from pathlib import Path
from datetime import datetime

# 確保可以 import 專案模組
sys.path.insert(0, str(Path(__file__).parent))

from core.config import DOWNLOAD_DIR, logger

# ==================== 設定 ====================
# Stanley 的 Discord User ID 和 Username
# 注意：需要替換為真實的 Discord User ID
STANLEY_USER_ID = "YOUR_DISCORD_USER_ID_HERE"  # 請替換為 Stanley 的真實 Discord User ID
STANLEY_USERNAME = "Stanley"
MIGRATION_TIMESTAMP = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')

# Eagle Library 路徑（如果需要遷移 Eagle 中的本本）
EAGLE_LIBRARY_PATH = Path(r"\\192.168.10.2\docker\Eagle\nHentai.library\images")


def migrate_metadata(metadata_path: Path) -> bool:
    """
    為單個 metadata.json 補充下載者資訊
    
    Args:
        metadata_path: metadata.json 的路徑
    
    Returns:
        bool: 是否有進行修改
    """
    try:
        # 讀取現有 metadata
        with open(metadata_path, 'r', encoding='utf-8') as f:
            metadata = json.load(f)
        
        # 檢查是否已有 downloaded_by
        if 'downloaded_by' in metadata:
            return False  # 已經有下載者資訊，跳過
        
        # 補充下載者資訊
        metadata['downloaded_by'] = {
            "user_id": STANLEY_USER_ID,
            "username": STANLEY_USERNAME,
            "timestamp": MIGRATION_TIMESTAMP
        }
        
        # 寫回檔案
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        
        return True  # 成功修改
    
    except Exception as e:
        logger.error(f"處理 {metadata_path} 時發生錯誤: {e}")
        return False


def migrate_downloads_folder():
    """遷移 downloads/ 資料夾中的所有本本"""
    print("=" * 60)
    print("📁 掃描 downloads/ 資料夾")
    print("=" * 60)
    
    if not DOWNLOAD_DIR.exists():
        print("⚠️ downloads/ 資料夾不存在")
        return 0, 0
    
    modified_count = 0
    skipped_count = 0
    
    # 掃描所有子資料夾
    folders = [f for f in DOWNLOAD_DIR.iterdir() if f.is_dir()]
    
    for folder in folders:
        metadata_path = folder / "metadata.json"
        
        if not metadata_path.exists():
            continue  # 沒有 metadata.json，跳過
        
        if migrate_metadata(metadata_path):
            modified_count += 1
            print(f"✅ {folder.name}")
        else:
            skipped_count += 1
            print(f"⏭️  {folder.name} (已有下載者)")
    
    print(f"\n📊 downloads/ 統計:")
    print(f"  修改: {modified_count}")
    print(f"  跳過: {skipped_count}")
    print(f"  總計: {modified_count + skipped_count}")
    
    return modified_count, skipped_count


def migrate_eagle_library():
    """遷移 Eagle Library 中的所有本本"""
    print("\n\n" + "=" * 60)
    print("🦅 掃描 Eagle Library")
    print("=" * 60)
    
    if not EAGLE_LIBRARY_PATH.exists():
        print(f"⚠️ Eagle Library 路徑不存在: {EAGLE_LIBRARY_PATH}")
        print("提示：如果不需要遷移 Eagle Library，可以忽略此警告")
        return 0, 0
    
    modified_count = 0
    skipped_count = 0
    
    # 掃描所有子資料夾（Eagle 使用 folder ID）
    folders = [f for f in EAGLE_LIBRARY_PATH.iterdir() if f.is_dir() and not f.name.startswith('.')]
    
    for folder in folders:
        metadata_path = folder / "metadata.json"
        
        if not metadata_path.exists():
            continue  # 沒有 metadata.json，跳過
        
        if migrate_metadata(metadata_path):
            modified_count += 1
            print(f"✅ {folder.name}")
        else:
            skipped_count += 1
            # Eagle 有很多項目，跳過的不顯示以避免過多輸出
    
    print(f"\n📊 Eagle Library 統計:")
    print(f"  修改: {modified_count}")
    print(f"  跳過: {skipped_count}")
    print(f"  總計: {modified_count + skipped_count}")
    
    return modified_count, skipped_count


def main():
    """主函數"""
    print("\n" + "=" * 60)
    print("🚀 開始遷移現有本本的下載者資訊")
    print("=" * 60)
    print(f"下載者: {STANLEY_USERNAME} (User ID: {STANLEY_USER_ID})")
    print(f"時間戳記: {MIGRATION_TIMESTAMP}")
    print()
    
    # 檢查 Stanley User ID 是否已設定
    if STANLEY_USER_ID == "YOUR_DISCORD_USER_ID_HERE":
        print("❌ 錯誤：請先設定 STANLEY_USER_ID")
        print("請編輯此腳本，將 STANLEY_USER_ID 替換為 Stanley 的真實 Discord User ID")
        print()
        print("如何取得 Discord User ID:")
        print("1. 在 Discord 中啟用開發者模式 (設定 → 進階 → 開發者模式)")
        print("2. 右鍵點擊 Stanley 的用戶名")
        print("3. 選擇「複製 ID」")
        return 1
    
    # 確認執行
    print("⚠️ 此操作將修改所有現有的 metadata.json 檔案")
    print("請確認已備份重要資料！")
    print()
    response = input("確定要繼續嗎？(yes/no): ")
    
    if response.lower() not in ['yes', 'y']:
        print("❌ 已取消操作")
        return 0
    
    print()
    
    # 執行遷移
    downloads_modified, downloads_skipped = migrate_downloads_folder()
    eagle_modified, eagle_skipped = migrate_eagle_library()
    
    # 總結
    print("\n\n" + "=" * 60)
    print("✅ 遷移完成！")
    print("=" * 60)
    print(f"📊 總計:")
    print(f"  downloads/: {downloads_modified} 個修改，{downloads_skipped} 個跳過")
    print(f"  Eagle Library: {eagle_modified} 個修改，{eagle_skipped} 個跳過")
    print(f"  總修改數: {downloads_modified + eagle_modified}")
    print()
    print("💡 下一步：")
    print("1. 檢查幾個 metadata.json 確認 downloaded_by 欄位已正確加入")
    print("2. 測試 Bot 的 /read 指令，確認能正確顯示下載者資訊")
    print("3. 若一切正常，可以刪除此腳本或保留作為參考")
    
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️ 使用者中斷操作")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ 發生錯誤: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
