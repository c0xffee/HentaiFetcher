"""
下載者追蹤功能除錯腳本
追蹤整個流程：下載 → metadata 寫入 → 顯示
"""
import json
from pathlib import Path
import sys

print("=" * 80)
print("🔍 下載者追蹤功能除錯")
print("=" * 80)

# 測試項目 ID（從命令列參數獲取，或使用預設值）
if len(sys.argv) > 1:
    test_id = sys.argv[1]
else:
    test_id = "397785"  # 預設使用最近的下載
downloads_path = Path(r"\\192.168.10.2\docker\HentaiFetcher\downloads")
test_folder = downloads_path / test_id

print(f"\n📁 測試資料夾: {test_folder}")
print(f"   存在: {test_folder.exists()}")

if not test_folder.exists():
    print(f"\n❌ 找不到資料夾，請先下載 #{test_id}")
    sys.exit(1)

# ============================================
# Part 1: 檢查 metadata.json
# ============================================
print("\n" + "=" * 80)
print("Part 1: 檢查 metadata.json")
print("=" * 80)

metadata_file = test_folder / "metadata.json"
print(f"\nmetadata.json 路徑: {metadata_file}")
print(f"metadata.json 存在: {metadata_file.exists()}")

if not metadata_file.exists():
    print("\n❌ metadata.json 不存在！")
    sys.exit(1)

with open(metadata_file, 'r', encoding='utf-8') as f:
    metadata = json.load(f)

print(f"\n✅ metadata.json 載入成功")
print(f"   keys: {list(metadata.keys())}")

# 檢查 downloaded_by
has_downloaded_by = 'downloaded_by' in metadata
print(f"\n🔍 'downloaded_by' 欄位存在: {has_downloaded_by}")

if has_downloaded_by:
    downloaded_by = metadata['downloaded_by']
    print(f"   內容: {json.dumps(downloaded_by, indent=2, ensure_ascii=False)}")
    print(f"   user_id: {downloaded_by.get('user_id')}")
    print(f"   username: {downloaded_by.get('username')}")
    print(f"   timestamp: {downloaded_by.get('timestamp')}")
else:
    print("   ❌ 缺少 'downloaded_by' 欄位！")
    print("   這表示下載時沒有正確寫入下載者資訊")

# ============================================
# Part 2: 模擬 find_item_by_id 查詢
# ============================================
print("\n" + "=" * 80)
print("Part 2: 模擬 find_item_by_id 查詢流程")
print("=" * 80)

print("\n開始查詢...")
try:
    from services.index_service import find_item_by_id
    result = find_item_by_id(test_id)
    
    if result:
        print(f"✅ 找到本子")
        print(f"   source: {result.get('source')}")
        print(f"   folder_path: {result.get('folder_path')}")
        print(f"   title: {result.get('title', '')[:50]}...")
    else:
        print(f"❌ 找不到本子 #{test_id}")
except Exception as e:
    print(f"❌ 查詢失敗: {e}")
    import traceback
    traceback.print_exc()

# ============================================
# Part 3: 模擬 /read 指令讀取 downloaded_by
# ============================================
print("\n" + "=" * 80)
print("Part 3: 模擬 /read 指令讀取 downloaded_by")
print("=" * 80)

if result:
    folder_path = result.get('folder_path', '')
    print(f"\nfolder_path: {folder_path}")
    print(f"folder_path 類型: {type(folder_path)}")
    
    if folder_path:
        try:
            from pathlib import Path
            import json
            
            metadata_path = Path(folder_path) / 'metadata.json'
            print(f"\n構建的 metadata_path: {metadata_path}")
            print(f"metadata_path 存在: {metadata_path.exists()}")
            
            if metadata_path.exists():
                with open(metadata_path, 'r', encoding='utf-8') as f:
                    metadata_read = json.load(f)
                    downloaded_by_read = metadata_read.get('downloaded_by')
                    
                    print(f"\n✅ 成功讀取 metadata.json")
                    print(f"   downloaded_by: {downloaded_by_read}")
                    
                    if downloaded_by_read:
                        print(f"\n✅ downloaded_by 有值！")
                        print(f"   應該會顯示下載者按鈕")
                    else:
                        print(f"\n❌ downloaded_by 是 None！")
            else:
                print(f"\n❌ metadata_path 不存在！")
                print(f"   這可能是路徑處理問題")
                
        except Exception as e:
            print(f"\n❌ 讀取失敗: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("\n❌ folder_path 是空的！")

# ============================================
# Part 4: 測試 format_downloader_info
# ============================================
print("\n" + "=" * 80)
print("Part 4: 測試 format_downloader_info 格式化")
print("=" * 80)

if has_downloaded_by:
    try:
        from utils.user_display import format_downloader_info
        
        formatted = format_downloader_info(downloaded_by)
        print(f"\n格式化結果:")
        print(f"   {formatted}")
        
    except Exception as e:
        print(f"\n❌ 格式化失敗: {e}")
        import traceback
        traceback.print_exc()

# ============================================
# Part 5: 測試 ReadDetailView 初始化
# ============================================
print("\n" + "=" * 80)
print("Part 5: 測試 ReadDetailView 初始化")
print("=" * 80)

if has_downloaded_by and result:
    try:
        import discord
        from bot.views import ReadDetailView
        
        # 創建假的 guild 物件
        class FakeGuild:
            def __init__(self):
                self.id = 123456789
                
            def get_member(self, user_id):
                return None
        
        guild = FakeGuild()
        
        print("\n嘗試創建 ReadDetailView...")
        view = ReadDetailView(
            gallery_id=test_id,
            title=result.get('title', 'Test'),
            item_source=result.get('source', 'downloads'),
            web_url=result.get('web_url', ''),
            artists=[],
            parodies=[],
            other_tags=[],
            downloaded_by=downloaded_by,
            guild=guild
        )
        
        print(f"✅ ReadDetailView 創建成功")
        print(f"   downloaded_by 已傳入: {view.downloaded_by is not None}")
        print(f"   guild 已傳入: {view.guild is not None}")
        
        # 檢查是否有 DownloaderButton
        has_downloader_button = False
        for item in view.children:
            if item.__class__.__name__ == 'DownloaderButton':
                has_downloader_button = True
                print(f"\n✅ 找到 DownloaderButton！")
                print(f"   label: {item.label}")
                print(f"   custom_id: {item.custom_id}")
                break
        
        if not has_downloader_button:
            print(f"\n❌ 沒有找到 DownloaderButton！")
            print(f"   條件檢查:")
            print(f"   - downloaded_by is not None: {view.downloaded_by is not None}")
            print(f"   - guild is not None: {view.guild is not None}")
            print(f"   - 條件應該滿足: {view.downloaded_by is not None and view.guild is not None}")
            
    except Exception as e:
        print(f"\n❌ 創建 ReadDetailView 失敗: {e}")
        import traceback
        traceback.print_exc()

# ============================================
# Part 6: 檢查完成訊息格式化
# ============================================
print("\n" + "=" * 80)
print("Part 6: 測試下載完成訊息格式化")
print("=" * 80)

if has_downloaded_by:
    try:
        from utils.user_display import format_downloader_info
        
        # 模擬完成訊息
        title = metadata.get('name', 'Test Title')
        downloader_info = format_downloader_info(downloaded_by)
        
        completion_message = f"✅ 完成: **{title}**\n📄 56頁 ⏱️ 100秒\n📥 http://test.com/pdf\n📁 /path/to/folder{downloader_info}"
        
        print(f"\n完成訊息預覽:")
        print("-" * 60)
        print(completion_message)
        print("-" * 60)
        
    except Exception as e:
        print(f"\n❌ 格式化失敗: {e}")
        import traceback
        traceback.print_exc()

# ============================================
# 總結
# ============================================
print("\n" + "=" * 80)
print("🎯 除錯總結")
print("=" * 80)

issues = []

if not has_downloaded_by:
    issues.append("❌ metadata.json 缺少 downloaded_by 欄位")

if result and not result.get('folder_path'):
    issues.append("❌ find_item_by_id 返回的 folder_path 是空的")

if issues:
    print("\n發現問題:")
    for issue in issues:
        print(f"  {issue}")
else:
    print("\n✅ 所有檢查都通過！")
    print("   如果 Discord 上還是沒顯示，可能是：")
    print("   1. Bot 沒有重啟載入新代碼")
    print("   2. Discord UI 快取問題")
    print("   3. 需要檢查 Bot 運行日誌")

print("\n" + "=" * 80)
