# Phase 9 Testing Guide - Eagle Removal Verification

> 測試 Phase 9 完成後的系統功能完整性
> 日期: 2026-01-29

## 🎯 測試目標

驗證所有 Eagle 相關功能已完全移除，且現有功能正常運作。

---

## 📋 Pre-Test Checklist (測試前檢查)

### Step 1: 檢查 Git 狀態
```powershell
cd "\\192.168.10.2\docker\HentaiFetcher"
git status
git log --oneline -5
```

**預期結果**:
- ✅ Working tree clean
- ✅ 最新 3 commits 為 Phase 9 相關 (70eeee4, 31f9d01, 3af93f8)

### Step 2: 檢查檔案已刪除
```powershell
Test-Path "eagle_library.py"
Test-Path "bot\views\cleanup_view.py"
Test-Path "imported.backup"
Test-Path "imports-index.json.backup"
```

**預期結果**:
- ❌ 全部應為 `False`

### Step 3: 重建並重啟容器
```powershell
docker-compose down
docker-compose up --build -d
```

**預期結果**:
- ✅ Build successful
- ✅ Container starts without errors

### Step 4: 查看啟動日誌
```powershell
docker-compose logs -f --tail=50
```

**預期結果**:
- ✅ No import errors (especially no `eagle_library` errors)
- ✅ Bot logged in successfully
- ✅ Slash commands synced
- ❌ No "ModuleNotFoundError" or "ImportError"

---

## 🧪 Test Suite 1: Removed Commands (已移除的指令)

### Test 1.1: `/eagle` 指令已移除
```
在 Discord 中輸入: /eagle
```

**預期結果**:
- ❌ 指令不存在（Discord 不會自動補全）
- 或顯示 "Unknown command"

---

### Test 1.2: `/cleanup` 指令已移除
```
在 Discord 中輸入: /cleanup
```

**預期結果**:
- ❌ 指令不存在

---

### Test 1.3: `/reindex` 指令已移除
```
在 Discord 中輸入: /reindex
```

**預期結果**:
- ❌ 指令不存在

---

## 🧪 Test Suite 2: Simplified Commands (簡化後的指令)

### Test 2.1: `/list` 指令（無 source 參數）
```
在 Discord 中輸入: /list
```

**預期結果**:
- ✅ 顯示分頁列表（366 個本本）
- ✅ 沒有 🦅/📁 來源標記（統一使用 📚）
- ✅ Embed footer 顯示總數量（不再區分 Eagle/Downloads）
- ✅ 分頁按鈕正常運作

---

### Test 2.2: `/random` 指令（無 source 參數）
```
在 Discord 中輸入: /random
在 Discord 中輸入: /random 3
```

**預期結果**:
- ✅ 顯示隨機本本（1-5 本）
- ✅ 沒有 source 參數選項
- ✅ 點擊「📖 詳細資訊」按鈕正常
- ✅ 點擊「🔀 再抽一次」按鈕正常

---

### Test 2.3: `/search` 指令（無 source 參數）
```
在 Discord 中輸入: /search gyaru
在 Discord 中輸入: /search artist:ドM
```

**預期結果**:
- ✅ 搜尋結果正確
- ✅ 沒有 source 參數選項
- ✅ Select Menu 選擇作品正常
- ✅ 顯示搜尋結果數量

---

### Test 2.4: `/read` 指令（無來源標記）
```
在 Discord 中輸入: /read 421633
```

**預期結果**:
- ✅ 顯示作品詳細資訊
- ✅ **沒有來源標記**（不再顯示 🦅 Eagle / 📁 Downloads）
- ✅ 顯示 nhentai.net 網址（不再有 Eagle web_url）
- ✅ 顯示下載者資訊（如果有）
- ✅ 所有按鈕正常運作：
  - 📄 開啟 PDF
  - 🔗 開啟 nhentai
  - 🔍 同作者/同原作
  - 📥 重新下載
  - 🔀 隨機一本
- ✅ Tag Select Menu 正常

---

### Test 2.5: `/fixcover` 指令（只掃描 downloads/）
```
在 Discord 中輸入: /fixcover
```

**預期結果**:
- ✅ 開始掃描 downloads/ 資料夾
- ✅ 顯示進度訊息
- ✅ 顯示完成統計（補充 X 個封面）
- ❌ 不會掃描或提到 Eagle Library

---

## 🧪 Test Suite 3: UI Components (UI 元件)

### Test 3.1: PaginatedListView（分頁列表）
從 `/list` 測試：

**預期結果**:
- ✅ 每頁顯示 15 個項目
- ✅ 統一使用 📚 emoji（不再區分來源）
- ✅ Footer 顯示總數量（例如：「共 366 個本本」）
- ✅ 分頁按鈕：⬅️ ➡️ ⏮️ ⏭️ 正常
- ✅ 🔀 隨機按鈕正常
- ✅ ❌ 關閉按鈕正常

---

### Test 3.2: SearchResultView（搜尋結果）
從 `/search` 測試：

**預期結果**:
- ✅ Select Menu 顯示最多 25 個結果
- ✅ 選擇作品後自動顯示詳細資訊
- ✅ 🔀 隨機一本按鈕正常
- ✅ ❌ 關閉按鈕正常

---

### Test 3.3: ReadDetailView（詳細資訊）
從 `/read` 測試：

**預期結果**:
- ✅ 封面圖片正確顯示
- ✅ 標題、標籤完整顯示
- ✅ **沒有來源標記**（Eagle/Downloads）
- ✅ 下載者按鈕正常（如果有）
- ✅ 所有互動按鈕正常

---

### Test 3.4: RandomResultView（隨機結果）
從 `/random` 測試：

**預期結果**:
- ✅ 顯示隨機作品
- ✅ 📖 詳細資訊按鈕正常
- ✅ 📄 開啟 PDF 按鈕正常
- ✅ 🔀 再抽一次按鈕正常

---

## 🧪 Test Suite 4: Download Flow (下載流程)

### Test 4.1: 新下載作品
```
在 Discord 中輸入: /dl 123456
```

**預期結果**:
- ✅ 下載成功
- ✅ PDF 轉換成功
- ✅ metadata.json 格式正確（無 Eagle 特有欄位）
- ✅ 下載者資訊正確記錄
- ✅ 下載完成訊息正常

---

### Test 4.2: 檢查 metadata.json 格式
下載完成後，檢查檔案：
```powershell
Get-Content "downloads\123456\metadata.json" | ConvertFrom-Json | ConvertTo-Json -Depth 10
```

**預期結果**:
```json
{
  "nhentai_id": "123456",
  "title": "作品標題",
  "title_en": "English Title",
  "tags": ["tag1", "artist:xxx", "parody:yyy"],
  "web_url": "https://nhentai.net/g/123456/",
  "download_date": "2026-01-29",
  "downloader_id": "624156551309033492",
  "downloader_name": "Stanley"
}
```

- ✅ 沒有 Eagle 特有欄位（如 `id`, `annotation`）
- ✅ 有 `web_url` 欄位（nhentai.net）
- ✅ 有下載者資訊

---

## 🧪 Test Suite 5: Error Handling (錯誤處理)

### Test 5.1: 檢查 Python 錯誤
查看容器日誌：
```powershell
docker-compose logs --tail=100 | Select-String -Pattern "error|Error|ERROR|Traceback"
```

**預期結果**:
- ❌ 沒有 `eagle_library` 相關錯誤
- ❌ 沒有 `CleanupConfirmView` 相關錯誤
- ❌ 沒有 `ModuleNotFoundError`
- ❌ 沒有 `ImportError`

---

### Test 5.2: 檢查指令執行錯誤
執行各種指令並觀察：

**預期結果**:
- ✅ 所有指令執行無錯誤
- ❌ 沒有「找不到檔案」的錯誤
- ❌ 沒有「找不到索引」的錯誤

---

## 🧪 Test Suite 6: Help Documentation (說明文件)

### Test 6.1: `/help` 指令
```
在 Discord 中輸入: /help
```

**預期結果**:
- ✅ 版本顯示為 v4.0.0
- ❌ **不再提到** `/eagle`, `/cleanup`, `/reindex` 指令
- ❌ **不再提到** source 參數或來源篩選
- ❌ **不再提到** Eagle 整合功能
- ✅ 顯示權限系統說明
- ✅ 顯示下載者追蹤功能

---

## 📊 Test Results Summary

### Testing Checklist

- [ ] **Pre-Test**: 容器重啟成功，無啟動錯誤
- [ ] **Suite 1**: 3 個 Eagle 指令已完全移除
- [ ] **Suite 2**: 5 個簡化指令正常運作
- [ ] **Suite 3**: 4 個 UI 元件無來源標記
- [ ] **Suite 4**: 下載流程與 metadata 格式正確
- [ ] **Suite 5**: 無 Python 錯誤或 import 錯誤
- [ ] **Suite 6**: Help 文件已更新

### Pass Criteria (通過標準)
- ✅ 所有測試項目通過
- ✅ 無任何 Eagle 相關錯誤
- ✅ 所有現有功能正常運作
- ✅ UI 顯示統一（無來源標記）

---

## 🐛 Issue Reporting (問題回報)

如發現問題，請記錄：

1. **測試項目**: (例如 Test 2.4: `/read` 指令)
2. **執行步驟**: (實際操作)
3. **預期結果**: (應該發生什麼)
4. **實際結果**: (實際發生什麼)
5. **錯誤訊息**: (如果有)
6. **截圖**: (如果適用)

### 常見問題排查

**Q: Bot 無法啟動**
- 檢查 `docker-compose logs` 是否有 import 錯誤
- 確認所有檔案已正確刪除/更新

**Q: 指令無回應**
- 檢查 Bot 是否在線上
- 執行 `/sync` 重新同步指令

**Q: 顯示舊的來源標記**
- 重啟容器：`docker-compose restart`
- 清除 Discord 快取

---

## ✅ Testing Complete

完成所有測試後，Phase 9 驗證通過！

**Next Steps**:
1. 合併到 main 分支（如果需要）
2. 部署到生產環境
3. 通知用戶功能變更

---

**測試人員**: _________________  
**測試日期**: 2026-01-29  
**測試結果**: ⬜ PASS / ⬜ FAIL  
**備註**: _________________
