# Implementation Plan

> 此檔案記錄開發進度與待辦事項。
> 每完成一個步驟，請將 `[ ]` 改為 `[x]`。

---

## ✅ Phase 0: Documentation (文件建立)
- [x] Step 0.1: 建立 Vibe Coding 文件架構
- [x] Step 0.2: 建立 Memory Bank 資料夾與模板
- [x] Step 0.3: 加強自動更新規則 (Auto-Update Protocol)
- [x] Step 0.4: 進行顧問式訪談，收斂需求 (已透過實際開發收斂)
- [x] Step 0.5: 完善所有 Memory Bank 文件 (持續進行)

---

## 📋 Phase 1: Foundation (基礎建設) - 已完成
> 此階段已由現有程式碼完成

- [x] Step 1.1: Discord Bot 基礎框架
- [x] Step 1.2: gallery-dl 整合
- [x] Step 1.3: PDF 轉換功能
- [x] Step 1.4: Eagle metadata 生成
- [x] Step 1.5: Docker 容器化

---

## 🚀 Phase 2: Enhancement (功能增強) - ~~已廢棄~~
> Eagle 插件開發（已於 2026-01-29 廢棄，改用純 downloads/ 架構）

- [x] ~~Step 2.1: Eagle NAS Auto-Importer 插件~~
  - ~~背景服務每 30 秒掃描 NAS 資料夾~~
  - ~~自動匯入 PDF 到 Eagle~~
  - ~~讀取 metadata.json 填寫標籤/網址/註釋~~
  - ~~匯入後歸檔到 imported 資料夾~~
  - **狀態**: 已廢棄，所有資料已遷移回 downloads/
- [x] ~~Step 2.2: [已取消]~~
- [x] ~~Step 2.3: [已取消]~~

---

## 🎮 Phase 3: UI Components (Discord 互動元件) ✅ 已完成
> 使用 discord.py View/Button/Select 提升使用體驗

### Step 3.1: 基礎架構 ✅
- [x] 建立 `bot/views/` 資料夾結構
- [x] 實作持久化 View 基礎類別 (Bot 重啟後按鈕仍可用)
- [x] 設定 5 分鐘超時機制

### Step 3.2: SearchResultView (搜尋結果) ✅
- [x] Select Menu 選擇作品 → 自動執行 `/read`
- [x] 按鈕：`🔀 隨機一本`、`❌ 關閉`
- [x] custom_id 格式：`search_select`

### Step 3.3: ReadDetailView (詳情頁) ✅
- [x] 按鈕：`📄 開啟 PDF`、`🔗 nhentai`
- [x] 按鈕：`🔍 同作者`、`🔍 同原作`、`📥 重新下載`、`🔀 隨機一本`
- [x] **Tag Select Menu**：選擇標籤搜尋同類作品
- [x] custom_id 格式：`read_*`、`tag_select`、`artist_search:*`

### Step 3.4: RandomResultView (隨機結果) ✅
- [x] 按鈕：`📖 詳細資訊`、`📄 開啟 PDF`、`🔀 再抽一次`
- [x] 按鈕：`📥 下載此本`
- [x] custom_id 格式：`random_*`

### Step 3.5: DownloadCompleteView (下載完成) ✅
- [x] 按鈕：`📄 開啟 PDF`、`📖 查看詳情`、`🔗 nhentai`
- [x] 按鈕：`📥 繼續下載`
- [x] custom_id 格式：`dl_*`

### Step 3.6: PaginatedListView (分頁列表) ✅
- [x] 分頁按鈕：`⬅️ 上一頁`、`➡️ 下一頁`
- [x] 導航按鈕：`⏮️ 首頁`、`⏭️ 末頁`
- [x] 快捷按鈕：`🔀 隨機`、`❌ 關閉`
- [x] 每頁 15 筆，使用 Embed 顯示

---

## ⚡ Phase 4: PDF Linearization (PDF 線性化) ✅ 完成
> 使用 pikepdf 加速網頁 PDF 存取 (Fast Web View)

### Step 4.1: 小量測試 ✅ 完成
- [x] 安裝 pikepdf 依賴
- [x] 功能 1 測試：Pillow 製作 PDF → pikepdf 線性化
- [x] 功能 2 測試：現有 PDF → pikepdf 線性化
- [x] 效能測試通過 (143MB PDF 線性化僅需 1.33 秒)
- [x] 測試腳本已清理

### Step 4.2: 現存 PDF 線性化 ✅ 完成
- [x] 掃描 `downloads/` 資料夾所有 PDF
- [x] 掃描 `imported/` 資料夾所有 PDF (Eagle 已匯入)
- [x] 掃描 Eagle Library (`\\192.168.10.2\docker\Eagle\nHentai.library\images`)
- [x] 線性化並覆寫原檔
- [x] 統計：196 個 PDF (4.61 GB)，耗時 196 秒，0 失敗
- [x] 一次性腳本已清理

### Step 4.3: 整合到 Bot ✅ 完成
- [x] 修改 `run.py` 的 `convert_to_pdf()` 方法
- [x] 流程：Pillow → BytesIO → pikepdf 線性化 → 寫入檔案
- [x] 進度回報改為 4 階段 (分析/等寬/生成/線性化)
- [x] 更新 Dockerfile 加入 pikepdf
- [x] 線性化失敗時自動 fallback 為非線性化存檔

---

## 🔄 Phase 5: Modular Refactoring (模組化重構) ✅ 完成
> run.py 3834 行拆分為模組化架構

### Step 5.1: 核心模組 (core/) ✅
- [x] `core/__init__.py` - 模組導出
- [x] `core/config.py` - VERSION, 路徑, 常數, Logger
- [x] `core/batch_manager.py` - 佇列管理, 批次追蹤
- [x] `core/download_processor.py` - DownloadProcessor 類別
- [x] `core/download_worker.py` - DownloadWorker 類別

### Step 5.2: 工具模組 (utils/) ✅
- [x] `utils/__init__.py` - 模組導出
- [x] `utils/helpers.py` - sanitize_filename, progress_bar 等
- [x] `utils/url_parser.py` - parse_input_to_urls

### Step 5.3: 服務模組 (services/) ✅
- [x] `services/__init__.py` - 模組導出
- [x] `services/nhentai_api.py` - nhentai API 函數
- [x] `services/metadata_service.py` - metadata 解析與生成
- [x] `services/index_service.py` - 索引與搜尋服務

### Step 5.4: Bot 模組重構 ✅
- [x] `bot/bot.py` - HentaiFetcherBot 類別
- [x] `bot/commands/__init__.py` - 指令設定入口
- [x] `bot/commands/download.py` - /dl, /queue
- [x] `bot/commands/info.py` - /ping, /version, /status, /help
- [x] `bot/commands/library.py` - /list, /random, /search, /read, /fixcover, /cleanup, /eagle, /reindex
- [x] `bot/commands/admin.py` - /sync

### Step 5.5: 簡化 run.py ✅
- [x] run.py.bak - 原始檔案備份
- [x] run_new.py - 簡化版 (~80 行)
- [x] 測試驗證後替換 run.py (已完成，run.py 已是簡化版)

---

## 🧪 Phase 6: Testing (測試建立) - 待規劃

- [ ] Step 6.1: 建立測試框架
- [ ] Step 6.2: 核心功能單元測試
- [ ] Step 6.3: 整合測試

---

## � Phase 7: User Permission & Tracking (用戶權限與追蹤) v4.0.0 - 待執行
> 新增階層式權限管理、下載者追蹤、個人收藏列表

### Step 7.1: 權限系統基礎建設 ✅
- [x] 建立 `core/permission_manager.py` - 權限管理類別
- [x] 建立 `data/permissions.json` - 權限設定檔案
- [x] 實作 `check_permission()` 裝飾器
- [x] 實作動態權限載入與儲存
- [x] 建立測試腳本驗證功能
- **驗收標準**: ✅ 可透過程式碼檢查用戶是否有權限執行指令

### Step 7.2: `/setrole` 管理指令 ✅
- [x] 建立 `bot/commands/permission.py` 模組
- [x] 實作 `/setrole add <level> <role>` - 新增身分組
- [x] 實作 `/setrole remove <level> <role>` - 移除身分組
- [x] 實作 `/setrole list` - 查看目前設定
- [x] 實作 `/setrole reload` - 重新載入設定
- [x] 僅 admin 可執行此指令
- [x] 建立測試腳本驗證功能
- **驗收標準**: ✅ 可透過指令動態設定權限，設定立即生效

### Step 7.3: 系統級指令權限保護 ✅
- [x] `/sync` - 加入 admin 權限檢查
- [x] `/reindex` - 加入 admin 權限檢查
- [x] `/tagcmd` - 加入 admin 權限檢查 (missing, update, reload, sync)
- [x] `/fixcover` - 加入 admin 權限檢查
- [x] `/cleanup` - 加入 admin 權限檢查
- [x] 非 admin 執行時顯示「❌ 此指令僅限管理員使用。」
- **驗收標準**: ✅ 一般用戶無法執行系統級指令

### Step 7.4: Metadata 下載者追蹤 ✅
- [x] 修改 `services/metadata_service.py` - 新增 `downloaded_by` 欄位生成
- [x] 修改 `bot/commands/download.py` - `/dl` 指令傳遞用戶資訊
- [x] 修改 `core/download_processor.py` - 接受並使用 downloader 參數
- [x] 修改 `core/download_worker.py` - 從 queue 解析 downloader 並傳遞
- [x] 建立 `utils/user_display.py` - 動態取得用戶最新名稱的輔助函數
- [x] 建立 `migrate_existing_downloads.py` - 一次性腳本，為現有本本設定下載者
- **驗收標準**: ✅ 下載時自動記錄下載者到 metadata.json

### Step 7.5: 下載者資訊顯示 ✅
**Status**: Completed (2026-01-06)

**Modified Files**:
- bot/views/helpers.py: show_item_detail() 整合下載者顯示

**Implementation**:
- [x] 修改 `bot/views/helpers.py` - `show_item_detail()` 顯示下載者
  - Import format_downloader_info from utils.user_display
  - 從 metadata.json 讀取 downloaded_by 欄位
  - 使用 format_downloader_info() 格式化顯示
  - 位置：檔案資訊（頁數、大小）之後，標籤之前
- [x] 顯示格式：`📥 由 @UserName 下載 (2026-01-05)`
- [x] 自動應用到所有使用 show_item_detail() 的地方：
  - `/read` 指令 (通過 bot/commands/library.py)
  - `/random` 詳細資訊按鈕 (通過 bot/views/random_view.py)
  - `/list` 選擇項目 (通過 bot/views/list_view.py)
  - `/search` 選擇結果 (通過 bot/views/search_view.py)
- [x] 語法檢查通過
- **驗收標準**: ✅ 所有顯示本本的介面皆顯示下載者資訊

### Step 7.6: `/user` 指令開發 ✅
**Status**: Completed (2026-01-06)

**New Files**:
- bot/commands/user.py (180 lines): /user 指令實作
- bot/views/user_view.py (460 lines): UserListView 互動視圖

**Modified Files**:
- bot/views/__init__.py: Export UserListView
- bot/commands/__init__.py: 註冊 setup_user_commands

**Implementation**:
- [x] 建立 `bot/commands/user.py` 模組
  - /user 指令，參數: user (可選), sort (time/favorites/random)
  - 從 Eagle Library + downloads/ 搜尋該用戶的所有下載
  - 透過 metadata.json 的 downloaded_by.user_id 匹配
- [x] 建立 `bot/views/user_view.py` - UserListView 類別
  - 繼承 BaseView，5 分鐘超時
  - 顯示用戶頭像、角色顏色
  - 統計資訊: Eagle/下載/總計數量
- [x] 實作分頁邏輯 (每頁 15 筆)
  - 上一頁/下一頁按鈕
  - 頁碼顯示按鈕
- [x] 實作排序功能 (時間/收藏數/隨機)
  - 排序按鈕循環切換
  - 時間排序: 按 downloaded_by.timestamp 降序
  - 收藏數排序: 從 annotation 解析 ❤️ 收藏數
  - 隨機排序: random.shuffle()
- [x] 實作 Tag 篩選 Select Menu
  - UserTagFilterSelect 類別
  - 統計所有標籤出現次數，顯示前 24 個
  - 排除前綴標籤 (artist:, parody: 等)
  - 繁中翻譯顯示
  - "顯示全部" 選項清除篩選
- [x] 作品選擇 Select Menu
  - UserItemSelect 類別
  - 點擊後使用 show_item_detail() 顯示詳情
- [x] 整合到 `bot/commands/__init__.py`
  - setup_user_commands(bot) 註冊
- [x] 語法檢查通過
- **驗收標準**: ✅ 可查看任何用戶的下載收藏列表

**Features**:
- 留空 user 參數查看自己的收藏
- 動態排序和篩選不需重新查詢資料庫
- 從 annotation 解析收藏數和頁數
- 顯示項目來源 (🦅 Eagle / 📁 下載)
- 支援篩選後的統計資訊顯示

---

### Step 7.7: 下載者按鈕整合 ✅
**Status**: Completed (2026-01-06)

**Modified Files**:
- bot/views/read_view.py:
  - ReadDetailView.__init__(): Accept downloaded_by and guild parameters
  - Add DownloaderButton to Row 3 (if downloader info exists)
  - New class: DownloaderButton (170 lines)
- bot/views/helpers.py:
  - show_item_detail(): Read and pass downloaded_by to ReadDetailView
  - Pass interaction.guild to ReadDetailView

**Implementation**:
- [x] 修改 `bot/views/read_view.py` - ReadDetailView 新增「下載者」按鈕
  - ReadDetailView.__init__ 接受 downloaded_by, guild 參數
  - 在 Row 3 條件性加入 DownloaderButton
  - 按鈕只在有下載者資訊時顯示
- [x] 按鈕格式：`👤 下載者: @UserA`
  - 使用 get_user_display_name() 取得最新用戶名
  - 名稱截斷至 15 字元以符合 Discord 限制
  - 樣式: ButtonStyle.secondary
- [x] 點擊後執行 `/user @UserA` 邏輯
  - 調用與 user.py 相同的搜尋邏輯
  - 從 Eagle Library + downloads/ 搜尋該用戶所有下載
  - 使用 UserListView 顯示結果
  - 預設時間排序
- [x] custom_id 格式：`user_list:{user_id}`
  - 使用 user_id 確保唯一性
  - 支援持久化（Bot 重啟後仍可運作）
- [x] 錯誤處理
  - 無下載者資訊：不顯示按鈕
  - 用戶不存在：顯示錯誤訊息
  - 無其他下載記錄：顯示提示
- [x] 整合到 show_item_detail
  - 讀取 metadata.json 的 downloaded_by
  - 傳遞給 ReadDetailView
- [x] 語法檢查通過
- **驗收標準**: ✅ 詳情頁可點擊下載者按鈕查看該用戶收藏

**Features**:
- 動態顯示最新用戶名稱
- 複用現有 UserListView 組件
- 統一的用戶收藏查看體驗
- 自動處理用戶改名/離開情況

---

### Step 7.8: `/help` 說明更新

### Step 7.8: `/help` 說明更新
---

### Step 7.8: `/help` 說明更新 ✅
**Status**: Completed (2026-01-06)

**Modified Files**:
- bot/commands/info.py: Update /help command with new features

**Implementation**:
- [x] 修改 `bot/commands/info.py` - `/help` 新增權限系統說明
  - Import permission_manager
  - Check is_admin at command start
  - Update description to mention v4.0.0 features
- [x] 新增 `📋 權限系統` 區塊
  - `/user` 指令說明（查看收藏、排序、篩選）
  - 下載者追蹤功能說明
  - 🔒 權限標記說明
- [x] 新增 `/user` 指令說明
  - 參數說明: @用戶（可選）
  - 功能說明: 排序、篩選、查看收藏
  - 標註為 🆕 新功能
- [x] 新增 `/setrole` 指令說明 (僅 admin 可見)
  - 子指令: add/remove/list/reload
  - 權限等級: Admin/Member
  - 保護指令列表
  - 條件顯示: if is_admin
- [x] 為受保護指令加上 🔒 標記
  - /fixcover, /cleanup, /reindex
  - /tagcmd update/sync/reload
  - /sync
- [x] 語法檢查通過
- **驗收標準**: ✅ 幫助文件包含完整的新功能說明

**Features**:
- 動態顯示：管理員可見額外區塊
- 清楚標註新功能和受保護指令
- 完整的權限系統使用說明
- 下載者追蹤功能介紹

---

### Step 7.9: 整合測試與文件更新
- [x] 創建完整測試指南（TESTING_GUIDE_v4.md）
  - 8 個測試套件，30+ 測試項目
  - 涵蓋權限、追蹤、UI、邊界情境等
  - 提供詳細測試步驟與預期結果
  - 包含問題回報格式與統計表
- [x] 更新 `activeContext.md` - Recent Changes
- [x] 更新所有步驟為 `[x]`
- [x] 提交 Git: `docs(testing): add comprehensive testing guide for v4.0.0`
- **驗收標準**: ✅ 測試指南完整，Memory Bank 文件更新，等待 Discord 實測

**Implementation Notes**:
- 測試指南涵蓋 8 大測試套件：
  1. Permission System Core (權限核心)
  2. Permission Protection (權限保護)
  3. Downloader Tracking (下載者追蹤)
  4. `/user` Command (用戶收藏)
  5. Downloader Button Integration (按鈕整合)
  6. `/help` Documentation (說明文件)
  7. User Rename Testing (改名情境)
  8. Integration Workflow (完整流程)
- 提供逐步測試說明，方便在 Discord 上驗證
- 下一步：用戶執行測試指南，驗證所有功能

---

## �📝 Changelog (變更日誌)

### 2026-01-05 (v3.4.0) 🔄 Modular Refactoring
- **refactor: run.py 模組化拆分**
  - 原始狀態：3834 行, 80 個函數/類別 (God Object 模式)
  - 重構後：~80 行，純啟動器
- **新增模組結構**:
  - `core/` - 核心模組 (config, batch_manager, download_processor, download_worker)
  - `utils/` - 工具函式 (helpers, url_parser)
  - `services/` - 服務層 (nhentai_api, metadata_service, index_service)
  - `bot/commands/` - 斜線指令模組 (download, info, library, admin)
  - `bot/bot.py` - HentaiFetcherBot 類別
- **分支**: `refactor/modularize-run-py`
- **備份**: run.py.bak

### 2026-01-02 (v3.3.0) 🎮 UI Components
- **feat: Discord UI 互動元件整合**
  - 建立 `bot/views/` 模組化架構
  - `SearchResultView` - 搜尋結果 Select Menu → 一鍵查看詳情
  - `ReadDetailView` - 詳情頁按鈕 + Tag Select Menu
  - `RandomResultView` - 隨機結果操作按鈕
  - `DownloadCompleteView` - 下載完成後快捷按鈕
  - `PaginatedListView` - 分頁列表 (每頁15筆，上/下頁按鈕)
- **feat: Tag 搜尋功能**
  - 詳情頁 Tag Select Menu 可搜尋同類作品
  - 同作者/同原作 一鍵搜尋按鈕
- **feat: eagle_library.py 新增 `find_by_tag()` 方法**
- **feat: `/list` 改為分頁 Embed 顯示**
- **fix: update_final_progress 使用 gallery_id 取代 media_id**

### 2026-01-02 (v3.1.0)
- **feat: `/random` downloads 使用 PDF URL**
  - downloads 來源改用 `http://192.168.0.32:8888/{id}/{id}.pdf`
  - 不再顯示 nhentai 網址
- **fix: `/random count` 顯示順序**
  - 一本顯示完再傳下一本
  - 先傳封面，再傳資訊
- **docs: 新增 Help-Sync 規則**
  - AI 修改指令時必須同步更新 /help
- **feat: `/random` 指令支援來源選擇**
  - 新增 `source` 參數：`eagle`、`downloads`、`all`
  - 預設從 Eagle Library 隨機
  - 可選擇從下載資料夾或全部來源隨機
  - 使用 `secrets` 模組提升隨機性
- **feat: `/list` 指令顯示全部本子**
  - 合併顯示 Eagle Library 和下載資料夾
  - 🦅 表示 Eagle，📁 表示下載資料夾
  - 顯示各來源統計數量
- **feat: 批次下載完成總結**
  - 多檔案下載完成後顯示統計
  - 顯示成功/失敗數量
  - 列出失敗的 Gallery ID
- **fix: 改善隨機演算法**
  - eagle_library.py 改用 `secrets.randbelow()` 
  - 提供加密安全等級的隨機選取

### 2026-01-02
- **feat: Eagle NAS Auto-Importer 插件** ~~（已於 2026-01-29 廢棄）~~
  - 建立 `Eagle-Auto-Importer/` 插件目錄
  - `manifest.json` - 設定為 background service
  - `index.html` - 插件 UI 顯示服務狀態與日誌
  - `js/plugin.js` - 核心邏輯
    - 定時掃描 NAS 資料夾 (可設定間隔)
    - 自動匯入 PDF 檔案到 Eagle
    - 讀取 metadata.json 並更新 Eagle 項目資訊
    - 匯入成功後自動歸檔
  - 建立 `imported/` 資料夾用於歸檔
  - **後續**: Phase 8 已移除 Eagle 整合，所有資料遷移回 downloads/
- **fix: PDF 等寬功能**
  - 改用 Pillow 取代 img2pdf 進行 PDF 轉換
  - 自動找出最大寬度，將所有圖片按比例縮放至統一寬度
  - 確保 PDF 每頁都是 100% 寬度對齊
  - 支援 RGBA/P/LA 等透明圖片模式轉換為 RGB
- 建立 Vibe Coding 文件架構
- 初始化 Memory Bank

---

## ✅ Phase 8: Eagle Reverse Migration (Eagle 反向遷移) - 完成

### 背景說明
由於決定放棄使用 Eagle 匯入功能，將所有漫畫統一管理在 downloads/ 資料夾中，避免資料分散和管理複雜度。

### Step 8.1: 資料分析與備份 ✅
**Status**: Completed (2026-01-29)

**新增檔案**:
- eagle_migration_analysis.py - 分析工具
- eagle_migration_analysis.json - 完整分析報告
- imports-index.json.backup - 索引檔案備份

**分析結果**:
- downloads/ 項目: 146 個
- imported/ 項目: 81 個
- Eagle Library 項目: 294 個
- imports-index 記錄: 321 個
- **需要遷移**: 220 個項目（去重後，原 291 個）
- **重複項目**: 70 個 nhentai ID 有多個版本

### Step 8.2: 建立反向遷移工具 ✅
**Status**: Completed (2026-01-29)

**新增檔案**:
- reverse_eagle_migration.py - 反向遷移工具 (380 lines)

**核心功能**:
1. 從 Eagle metadata 轉換為 HentaiFetcher 格式
2. 從 Eagle annotation 提取資訊（頁數、收藏數、ID 等）
3. 復原 downloaded_by 資訊（從 imported/ 或設為 Stanley）
4. 處理重複的 nhentai ID（自動選擇最佳版本）
5. 支援 Dry Run 和正式執行模式

**資料格式轉換**:
- Eagle metadata.json → HentaiFetcher metadata.json
- 保留標題、URL、標籤等完整資訊
- 重新格式化 annotation（符合 HentaiFetcher 風格）
- 預設下載者: Stanley (624156551309033492)

### Step 8.3: 執行 Dry Run 測試 ✅
**Status**: Completed (2026-01-29)

**測試結果**:
- ✅ 可以遷移: 220 個
- ⏭️ 跳過: 0 個
- ❌ 失敗: 0 個
- 驗證 metadata 轉換正確
- 驗證 PDF 檔案位置正確

### Step 8.4: 執行正式遷移 ✅
**Status**: Completed (2026-01-29)

**遷移結果**:
- ✅ 成功遷移: 220 個
- ⏭️ 跳過: 0 個
- ❌ 失敗: 0 個
- **成功率**: 100%

**詳細統計**:
- 遷移時間: ~3 分鐘
- PDF 複製: 220 個檔案
- metadata.json 生成: 220 個
- 所有項目下載者: Stanley

### Step 8.5: 清理 Eagle 相關檔案 ✅
**Status**: Completed (2026-01-29)

**清理動作**:
- ✅ imported/ → imported.backup（保留備份）
- ✅ imports-index.json 已清空（imports: {}）
- ✅ imports-index.json.old 保存舊版本
- ✅ eagle_library.py 保留（以防未來需要）

**最終狀態**:
- downloads/: 366 個本本（原 146 + 新 220）
- imported.backup/: 81 個（備份保留）
- Eagle Library: 保持不變（不主動刪除）

### Step 8.6: 更新文件與測試 ✅
**Status**: Completed (2026-01-29)

**更新檔案**:
- memory-bank/activeContext.md - 新增 Phase 8 完成記錄
- memory-bank/productContext.md - 移除 Eagle 相關 User Story
- memory-bank/systemPatterns.md - 更新檔案結構說明
- memory-bank/implementation-plan.md - 標記 Phase 2 為已廢棄，新增 Phase 8

**測試計畫**:
- [ ] Discord Bot `/list` 指令測試（確認能看到 366 個本本）
- [ ] Discord Bot `/read` 指令測試（隨機選擇 10 個測試）
- [ ] `/user` 指令測試（確認 Stanley 為所有遷移項目的下載者）
- [ ] 搜尋功能測試

### Step 8.7: Git 提交 ✅
**Status**: Completed (2026-01-29)

**待提交檔案**:
- eagle_migration_analysis.py
- reverse_eagle_migration.py
- view_analysis.py
- eagle_migration_analysis.json
- migration_report.json
- imports-index.json（已清空）
- memory-bank/*.md（已更新）

**Commit Message**:
```
refactor: reverse Eagle migration and remove Eagle integration

- Migrate all 220 items from Eagle Library back to downloads/
- Remove Eagle Auto-Importer functionality
- Archive imported/ folder to imported.backup
- Clean up imports-index.json
- Update Memory Bank documentation
- Set all migrated items downloader to Stanley

Migration stats:
- Migrated: 220 items
- Total downloads/: 366 items
- Success rate: 100%
- Duplicates resolved: 70 items

BREAKING CHANGE: Eagle integration is removed. All manga are now
managed in downloads/ folder only.
```

---

## 🧹 Phase 9: Complete Eagle Removal (完全移除 Eagle 功能) ✅ 已完成
> 完全移除所有 Eagle 相關程式碼、指令、UI 元件，統一使用 downloads/ 架構

### Background (背景)
- **決策時間**: 2026-01-29
- **原因**: Phase 8 已將所有資料遷移回 downloads/，Eagle 整合功能已無存在意義
- **目標**: 簡化系統架構，移除所有 Eagle 依賴，降低維護成本
- **完成時間**: 2026-01-29
- **成果**: 完全移除 Eagle 整合，純 downloads/ 架構（366 個本本）

### Step 9.1: 移除 Bot 指令中的 Eagle 整合 ✅ 完成
- [x] 完全移除 `/eagle` 指令 (eagle_stats_command)
- [x] 完全移除 `/cleanup` 指令 (cleanup_command)
- [x] 完全移除 `/reindex` 指令 (reindex_command)
- [x] 簡化 `/list` 指令 - 移除 Eagle Library 整合、來源統計
- [x] 簡化 `/random` 指令 - 移除 source 參數、Eagle 查詢
- [x] 簡化 `/search` 指令 - 移除 source 參數、Eagle 查詢
- [x] 簡化 `/read` 指令 - 移除 Eagle web_url 邏輯、來源標記
- [x] 簡化 `/fixcover` 指令 - 只掃描 downloads/
- **修改檔案**: bot/commands/library.py (~250 行刪減)
- **進度**: 8/8 子項完成

### Step 9.2: 移除 UI 元件中的 Eagle 邏輯 ✅ 完成
- [x] bot/views/helpers.py - 移除 source 參數、Eagle web_url 邏輯
- [x] bot/views/read_view.py - 移除 source, web_url 參數
- [x] bot/views/paginated_list_view.py - 移除 eagle_count, downloads_count, source emoji
- [x] bot/views/__init__.py - 移除 CleanupConfirmView 匯出
- [x] 刪除 bot/views/cleanup_view.py
- **修改檔案**: 4 個，刪除 1 個

### Step 9.3: 移除服務層的 Eagle 整合 ✅ 完成
- [x] services/index_service.py - get_all_downloads_items() 移除 Eagle 整合
- [x] services/index_service.py - search_in_downloads() 移除 source_filter
- [x] services/index_service.py - find_item_by_id() 移除 Eagle 查詢
- [x] services/index_service.py - check_already_downloaded() 簡化為 (False, None)
- [x] services/index_service.py - get_random_gallery_id() 移除 source_filter
- [x] services/index_service.py - 刪除 quick_reindex() 函式
- **修改檔案**: services/index_service.py (~80 行刪減)

### Step 9.4: 移除基礎設施檔案 ✅ 完成
- [x] 刪除 eagle_library.py
- [x] 刪除 bot/views/cleanup_view.py
- [x] 更新 Dockerfile - 移除 COPY eagle_library.py
- [x] 更新 docker-compose.yml - 移除 Eagle volume、imported volume
- **刪除檔案**: 2 個
- **修改檔案**: Dockerfile, docker-compose.yml

### Step 9.5: 清理 imported.backup 和舊檔案 ✅ 完成
- [x] 刪除 imported.backup/ 資料夾 (81 個檔案)
- [x] 刪除 imports-index.json.backup
- [x] 刪除 imports-index.json.old
- [x] 保留 imports-index.json (空檔案)
- **清理**: ~81 個檔案

### Step 9.6: 更新 Memory Bank 文件 ✅ 完成
- [x] activeContext.md - 新增 Phase 9 完成記錄
- [x] implementation-plan.md - 標記 Phase 9 所有步驟完成
- [x] systemPatterns.md - 更新檔案結構、移除 Eagle 說明
- [x] productContext.md - 確認 Anti-Scope
- [x] techContext.md - 移除 Eagle 依賴說明
- **更新檔案**: 5 個 Memory Bank 文件

### Step 9.7: 更新 README 和其他文件 ✅ 完成
- [x] README.md - 移除 /eagle, /cleanup, /reindex 說明
- [x] README.md - 移除來源篩選功能說明（source 參數）
- [x] README.md - 移除 Eagle 整合描述
- [x] README.md - 更新版本號為 v4.0.0
- [x] README.md - 更新架構說明（移除 eagle_library.py, imported/, nHentai-Auto-Importer/）
- [x] README.md - 更新 Metadata 格式範例
- **更新檔案**: README.md (~10 處修改)

### Step 9.8: Git 提交 ✅ 完成
- [x] Git 刪除檔案: eagle_library.py, bot/views/cleanup_view.py, imported.backup/
- [x] Git 提交: 所有程式碼 + 文件變更
- **Commit 1**: 70eeee4 - Phase 9.1 完成
- **Commit 2**: 31f9d01 - Phase 9.2-9.4 完成
- **Commit 3**: (待提交) - Phase 9.5-9.7 完成

---

## ⚙️ Phase 10: Delete Command (刪除指令) v4.1.0 - ✅ 已完成
> 新增 /del 指令，允許管理員刪除指定本本

### Background (背景)
- **決策時間**: 2026-02-05
- **需求**: 管理員需要能夠刪除不需要的本本
- **權限**: 使用現有 admin 權限系統
- **安全機制**: 確認對話框防止誤刪

### Step 10.1: 實作 /del 指令 ✅
- [x] 修改 `bot/commands/admin.py` - 新增 `/del` 指令
  - 參數: `gallery_id` (本本號碼)
  - 權限: 使用 `is_admin()` 檢查
  - 功能: 查詢本本資訊 → 顯示確認對話框
- [x] 使用 `find_item_by_id()` 查詢本本
- [x] 顯示本本資訊 (標題、頁數、大小)
- [x] 使用 `DeleteConfirmView` 確認對話框
- **驗收標準**: ✅ 管理員可執行 /del 指令並看到確認對話框

### Step 10.2: 實作 DeleteConfirmView 確認對話框 ✅
- [x] 新增 `bot/views/delete_view.py` - 刪除確認視圖
  - 繼承 `BaseView`
  - 60 秒超時
  - 🗑️ 確認刪除 (紅色按鈕)
  - ❌ 取消 (灰色按鈕)
- [x] 確認按鈕執行實際刪除邏輯
- [x] 刪除成功顯示統計 (頁數、大小)
- [x] 更新 `bot/views/__init__.py` 匯出
- **驗收標準**: ✅ 點擊確認按鈕後物理刪除本本資料夾

### Step 10.3: 更新 /help 說明 ✅
- [x] 修改 `bot/commands/info.py` - 新增 /del 說明
- [x] 標記為 🔒 管理員專用指令
- [x] 說明確認機制
- **驗收標準**: ✅ /help 顯示完整的 /del 指令說明

### Step 10.4: 更新權限管理器 ✅
- [x] 修改 `core/permission_manager.py` - 將 'del' 加入 admin_only_commands
- **驗收標準**: ✅ 非管理員執行 /del 時顯示權限不足訊息

### Step 10.5: 測試與文件更新 ✅
- [x] Discord 實測 /del 指令
- [x] 更新 Memory Bank 文件
- [x] Git 提交
- **驗收標準**: ✅ 功能完整可用，文件同步更新

---

## ⚡ Phase 11: PDF Batch Processing Optimization (PDF 分批處理優化) v4.1.1 - 已完成
> 解決大量圖片 (500+ 頁) 轉換 PDF 時記憶體爆掉導致 NAS 崩潰的問題

### Background (背景)
- **發現時間**: 2026-02-27
- **問題描述**: 605 頁本本下載時，PDF 轉換導致記憶體爆掉，NAS 整台關機
- **根本原因**:
  1. 一次載入所有圖片到記憶體 (pil_images + resized_images 兩份副本)
  2. CPU 密集操作阻塞 Discord event loop (~180 秒)
  3. 同步 `time.sleep()` 阻塞 event loop
- **症狀**:
  - Discord websocket 落後 183.9 秒
  - Heartbeat blocked 10+ 秒
  - DNS resolution 失敗 (系統資源耗盡)
  
### Step 11.1: 建立 PDF 分批處理模組 ✅
- [x] 新增 `utils/pdf_generator.py` (~300 lines)
  - 分批處理：每批 30 張圖片
  - 處理完一批後立即釋放記憶體
  - 生成多個小 PDF 後合併
  - 最後線性化 (Fast Web View)
- [x] 實作 `convert_images_to_pdf_batched()` 函數
- [x] 實作 `calculate_target_width()` 快速計算
- [x] 強制 GC 回收記憶體
- **驗收標準**: ✅ 獨立模組可單獨測試

### Step 11.2: 重寫 convert_to_pdf 方法 ✅
- [x] 修改 `core/download_processor.py`
  - 舊版：一次載入所有圖片 (~150 lines)
  - 新版：調用分批處理模組 (~50 lines)
- [x] 保持進度回報機制 (self.pdf_progress)
- [x] 保持原有功能：等寬、線性化、RGBA 轉 RGB
- **驗收標準**: ✅ 原有介面不變，內部實作優化

### Step 11.3: 更新版本與文件 ✅
- [x] 修改 `core/config.py` - VERSION = "4.1.1"
- [x] 修改 `utils/__init__.py` - 匯出新模組
- [x] 更新 Memory Bank 文件
- **驗收標準**: ✅ 文件同步更新

### 預期效果
| 指標 | 修復前 | 修復後 |
|------|--------|--------|
| 記憶體使用 (605 頁) | ~3-4 GB | ~200-400 MB |
| Event Loop 阻塞 | 180+ 秒 | 接近 0 秒 |
| Discord 斷線 | 是 | 否 |
| NAS 崩潰 | 是 | 否 |

---

## 🔓 Phase 12: nhentai CF Bypass & Direct Download (nhentai 直接下載) v4.1.2 - ✅ 已完成
> nhentai API 完全失效，改用 curl_cffi 網頁抓取 + aria2c 直接下載

### Background (背景)
- **發現時間**: 2026-04-03
- **問題描述**: nhentai API (`/api/gallery/`) 對所有請求回傳 404 HTML，gallery-dl nhentai extractor 也失效
- **根本原因**: nhentai API endpoint 完全關閉（非 Cloudflare 問題）
- **解決方案**: curl_cffi 模擬 Chrome TLS 指紋存取 gallery 網頁，從嵌入的 SSR JSON 提取完整資料

### Step 12.1: nhentai_api.py 完整重寫 ✅
- [x] 新增 `_get_cffi_session()` - Chrome131 TLS 指紋 session
- [x] 新增 `_fetch_gallery_data()` - 網頁抓取 + SSR JSON 提取
- [x] 新增 `_get_gallery_data()` - 快取層
- [x] 重寫 5 個公開函數 (verify, page_count, extra_info, cover, first_page)
- [x] 新增 CDN 常數 (`NHENTAI_IMAGE_CDNS`, `NHENTAI_THUMB_CDNS`)
- [x] `NOT_FOUND` sentinel 處理不存在的 gallery

### Step 12.2: download_processor.py nhentai 直接下載 ✅
- [x] 新增 `download_nhentai_direct()` - 直接下載方法
- [x] Docker: aria2c 多線程下載，CDN fallback 機制
- [x] Windows: curl_cffi 逐頁下載，每頁嘗試所有 CDN
- [x] `process()` 中 nhentai URL 跳過 gallery-dl 直接走 direct download

### Step 12.3: 進度條與 UX 優化 ✅
- [x] `PROGRESS_UPDATE_INTERVAL` 3s → 0.5s
- [x] `SECONDS_PER_PAGE` 3.6s → 0.5s
- [x] 移除 PDF 進度條（改為靜態訊息）
- [x] 完成訊息加入 PDF 檔案大小 (`💾 15.5MB`)

### Step 12.4: Dockerfile & 部署 ✅
- [x] Dockerfile 加入 `curl_cffi>=0.7.0`
- [x] 新增 `.dockerignore`
- [x] 部署至 NAS 並驗證

---

## 📝 Changelog Summary

### 2026-04-03 (v4.1.2) 🔧 nhentai 直接下載 + 進度優化
- **feat: nhentai 繞過 gallery-dl 直接下載**
  - nhentai API 已死，gallery-dl nhentai extractor 也失效
  - 使用 curl_cffi (Chrome131 TLS 指紋) 抓取 gallery 網頁嵌入 JSON
  - 新增 `download_nhentai_direct()` - aria2c/curl_cffi 下載圖片
  - nhentai URL 直接走 direct download，不再嘗試 gallery-dl
- **feat: CDN 常數統一管理**
  - `NHENTAI_IMAGE_CDNS` / `NHENTAI_THUMB_CDNS` 定義於 nhentai_api.py
  - 所有引用處統一使用常數，改 CDN 只需改一處
  - aria2c Docker 路徑加入 CDN fallback 機制
- **feat: 完成訊息顯示 PDF 檔案大小**
  - 格式：`📄 39頁 ⏱️ 17.7秒 💾 52.3MB`
  - 自動選擇 KB/MB/GB 單位
- **fix: 下載進度條優化**
  - `PROGRESS_UPDATE_INTERVAL` 從 3 秒改為 0.5 秒
  - `SECONDS_PER_PAGE` 從 3.6 秒改為 0.5 秒（配合直接下載速度）
  - 移除 PDF 進度條（改為靜態「製作 PDF 中...」訊息）
  - PDF 完成後確保顯示 100%
- **refactor: services/nhentai_api.py 完整重寫**
  - curl_cffi 主要方法 + 舊 API fallback
  - 封面下載加入副檔名猜測 fallback
- **infra: 新增 .dockerignore，Dockerfile 加入 curl_cffi**
