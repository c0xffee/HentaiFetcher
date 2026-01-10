"""
測試當前代碼是否正確：模擬下載流程中的 downloader 傳遞
"""
print("=" * 80)
print("🧪 測試下載流程中的 downloader 傳遞")
print("=" * 80)

# 模擬一個 Discord User
class FakeUser:
    def __init__(self):
        self.id = 624156551309033492
        self.name = "stanley.x_x"
        self.display_name = "Stanley"

user = FakeUser()

# Test 1: 測試 create_downloader_data
print("\n" + "-" * 80)
print("Test 1: create_downloader_data")
print("-" * 80)

try:
    from utils.user_display import create_downloader_data
    
    downloader = create_downloader_data(user)
    print(f"✅ create_downloader_data 成功")
    print(f"   結果: {downloader}")
    print(f"   user_id: {downloader.get('user_id')}")
    print(f"   username: {downloader.get('username')}")
    print(f"   timestamp: {downloader.get('timestamp')}")
except Exception as e:
    print(f"❌ create_downloader_data 失敗: {e}")
    import traceback
    traceback.print_exc()
    downloader = None

# Test 2: 測試 DownloadProcessor 的 __init__
print("\n" + "-" * 80)
print("Test 2: DownloadProcessor 接受 downloader 參數")
print("-" * 80)

try:
    from core.download_processor import DownloadProcessor
    import inspect
    
    # 檢查 __init__ 的參數
    sig = inspect.signature(DownloadProcessor.__init__)
    params = list(sig.parameters.keys())
    
    print(f"✅ DownloadProcessor.__init__ 參數:")
    for param in params:
        print(f"   - {param}")
    
    has_downloader = 'downloader' in params
    print(f"\n{'✅' if has_downloader else '❌'} 包含 'downloader' 參數: {has_downloader}")
    
    if downloader:
        # 嘗試創建實例
        processor = DownloadProcessor(
            url="https://nhentai.net/g/123456/",
            total_pages=10,
            downloader=downloader
        )
        print(f"\n✅ DownloadProcessor 實例化成功")
        print(f"   processor.downloader: {processor.downloader}")
    
except Exception as e:
    print(f"❌ DownloadProcessor 測試失敗: {e}")
    import traceback
    traceback.print_exc()

# Test 3: 測試 create_eagle_metadata 接受 downloaded_by
print("\n" + "-" * 80)
print("Test 3: create_eagle_metadata 接受 downloaded_by 參數")
print("-" * 80)

try:
    from services.metadata_service import create_eagle_metadata
    import inspect
    
    sig = inspect.signature(create_eagle_metadata)
    params = list(sig.parameters.keys())
    
    print(f"✅ create_eagle_metadata 參數:")
    for param in params:
        print(f"   - {param}")
    
    has_downloaded_by = 'downloaded_by' in params
    print(f"\n{'✅' if has_downloaded_by else '❌'} 包含 'downloaded_by' 參數: {has_downloaded_by}")
    
    if downloader:
        # 測試調用
        metadata = create_eagle_metadata(
            title="Test",
            url="https://test.com",
            tags=[],
            annotation="",
            downloaded_by=downloader
        )
        
        print(f"\n✅ create_eagle_metadata 調用成功")
        has_field = 'downloaded_by' in metadata
        print(f"   metadata 包含 'downloaded_by': {has_field}")
        if has_field:
            print(f"   downloaded_by 內容: {metadata['downloaded_by']}")
    
except Exception as e:
    print(f"❌ create_eagle_metadata 測試失敗: {e}")
    import traceback
    traceback.print_exc()

# Test 4: 測試 bot.py 的 import
print("\n" + "-" * 80)
print("Test 4: 檢查 bot.py 是否 import create_downloader_data")
print("-" * 80)

try:
    import bot.bot
    import inspect
    
    source = inspect.getsource(bot.bot)
    
    has_import = 'from utils.user_display import create_downloader_data' in source
    print(f"{'✅' if has_import else '❌'} bot.py 包含 create_downloader_data import: {has_import}")
    
    # 檢查是否在 handle_direct_download 中使用
    has_usage = 'create_downloader_data(message.author)' in source
    print(f"{'✅' if has_usage else '❌'} bot.py 使用 create_downloader_data: {has_usage}")
    
    # 檢查 download_queue.put 的參數數量
    import re
    put_calls = re.findall(r'download_queue\.put\([^)]+\)', source)
    
    print(f"\n找到 {len(put_calls)} 個 download_queue.put 調用:")
    for i, call in enumerate(put_calls, 1):
        # 計算參數數量
        params_str = call[call.index('(')+1:call.rindex(')')]
        # 簡單計算逗號數量 + 1
        param_count = params_str.count(',') + 1 if params_str.strip() else 0
        
        print(f"   {i}. 參數數量: {param_count}")
        if param_count == 6:
            print(f"      ✅ 正確（包含 downloader）")
        elif param_count == 5:
            print(f"      ❌ 缺少 downloader 參數")
        
except Exception as e:
    print(f"❌ bot.py 檢查失敗: {e}")
    import traceback
    traceback.print_exc()

# Test 5: 檢查 download_worker.py 解包邏輯
print("\n" + "-" * 80)
print("Test 5: download_worker.py 是否正確解包 6 個參數")
print("-" * 80)

try:
    from core import download_worker
    import inspect
    
    source = inspect.getsource(download_worker)
    
    # 查找解包邏輯
    has_6_param = 'len(task) == 6' in source
    print(f"{'✅' if has_6_param else '❌'} 包含 len(task) == 6 檢查: {has_6_param}")
    
    if has_6_param:
        # 找到解包的那一行
        import re
        match = re.search(r'url, channel_id, status_msg_id, test_mode, batch_id, downloader = task', source)
        if match:
            print(f"✅ 找到正確的 6 參數解包")
        else:
            print(f"⚠️ 可能有解包邏輯問題")
    
except Exception as e:
    print(f"❌ download_worker.py 檢查失敗: {e}")
    import traceback
    traceback.print_exc()

# ============================================
# 總結
# ============================================
print("\n" + "=" * 80)
print("🎯 診斷結果")
print("=" * 80)

print("\n如果以上所有測試都通過 (✅)，但下載的本本仍然沒有 downloaded_by，")
print("那麼問題可能是：")
print("\n1. 🔴 Bot 沒有重啟，還在運行舊的 .pyc 快取")
print("   解決：完全停止 Bot，刪除 __pycache__，再重啟")
print("\n2. 🔴 Python 模組快取問題")
print("   解決：重啟 Python 解釋器")
print("\n3. 🔴 下載是從別的入口觸發的（不是專用頻道或 /dl）")
print("   解決：確認下載方式")

print("\n建議操作：")
print("1. 停止 Bot (Ctrl+C)")
print("2. 刪除所有 __pycache__: Get-ChildItem -Recurse -Filter '__pycache__' | Remove-Item -Recurse -Force")
print("3. 重新啟動 Bot")
print("4. 下載一個新本本測試")

print("\n" + "=" * 80)
