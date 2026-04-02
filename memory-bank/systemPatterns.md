# System Patterns

## 🚨 TOOL USAGE RULES (AI 行為準則)
1. **Read-First**: Coding 前務必讀取 `activeContext.md`。
2. **Update-After**: 每次完成步驟後，**必須自動**更新以下檔案：
   - `activeContext.md` - Recent Changes 區塊
   - `implementation-plan.md` - 勾選已完成步驟 + Changelog
   - 其他相關文件（若有變更）
3. **No-Silent-Changes**: 禁止擅自更改技術棧，必須先更新文件。
4. **Git-Atomic-Commit**: 每次完成一個原子修改 (Atomic Change) 後，**必須自動**執行：
   ```bash
   git add .
   git commit -m "<type>: <description>"
   ```
5. **Completion Notification**: 完成上述步驟後，告知使用者：「✅ 已更新 Memory Bank 並提交 Git。」
6. **Help-Sync**: 🔴 **重要** - 新增或修改任何斜線指令時，**必須同步更新 `/help` 指令的說明內容**。
7. **Docker-Sync**: 🐳 **關鍵** - 當發生以下變更時，**必須同步檢查並更新 Docker 環境文件**：
   - 新增/刪除目錄 → 更新 `Dockerfile` 的 `COPY` 指令
   - 新增 pip 依賴 → 更新 `Dockerfile` 的 `RUN pip install`
   - 修改模組結構 → 確認容器內路徑 `/app/...` 正確
   - 大型 refactor/merge → **強制執行 Docker 檢查清單**
8. **Version-Bump**: 🏷️ **必要** - 每次修改程式碼後，**必須遞增版本號** (`core/config.py`)：
   - **Patch** (x.x.+1): Bug 修復、小調整、參數調整
   - **Minor** (x.+1.0): 新功能、新模組
   - **Major** (+1.0.0): 重大架構變更、不相容更新
   - 📋 **目的**: 使用者可透過 `/version` 確認是否載入最新版本

## Architecture (系統架構)

```
┌─────────────────────────────────────────────────────────┐
│                    Discord Server                        │
│                         │                                │
│                    /dl <url>                             │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│              HentaiFetcher (Docker Container)            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐  │
│  │ Discord Bot │──│ Download    │──│ PDF Converter   │  │
│  │ (discord.py)│  │ Queue       │  │ (分批+線性化)    │  │
│  └─────────────┘  └──────┬──────┘  └────────┬────────┘  │
│                          │                   │          │
│                    ┌─────┴─────┐       ┌─────────────┐  │
│                    │           │       │ metadata    │  │
│              ┌─────┴───┐ ┌────┴────┐  │ generation  │  │
│              │gallery-dl│ │nhentai  │  └─────────────┘  │
│              │(其他站)  │ │direct   │                   │
│              └─────────┘ │(curl_cffi│                   │
│                          │+aria2c) │                   │
│                          └─────────┘                   │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                   Synology NAS                           │
│  /volume3/docker/HentaiFetcher/downloads/               │
└─────────────────────────────────────────────────────────┘
```

## 📦 Storage Policy (儲存政策) - Phase 8 Updated

### 統一儲存架構 (自 2026-01-29)
**所有本本統一存放於 `downloads/` 資料夾**，不再使用 Eagle 整合。

### 決策背景
- **問題**: Eagle 整合導致資料分散（downloads/ + imported/ + Eagle Library），管理複雜度高
- **解決方案**: Phase 8 反向遷移，將所有本本統一回歸 downloads/ 資料夾
- **執行時間**: 2026-01-29
- **遷移規模**: 220 個項目從 Eagle Library 遷移至 downloads/

### 當前儲存狀態
```
downloads/              # 主要儲存位置 (366 個本本)
├── {nhentai_id}/
│   ├── {nhentai_id}.pdf          # 線性化 PDF
│   ├── cover.jpg/png/webp        # 封面圖
│   └── metadata.json             # 完整 metadata (含 downloaded_by)
│
imported.backup/        # Phase 8 備份資料夾 (81 個，唯讀)
├── [保留結構同上]        # 已加入 .gitignore，不納入版本控制
│
temp/                   # 下載暫存 (自動清理)
└── {nhentai_id}/       # gallery-dl 原始下載位置
```

### 儲存流程
1. **下載階段**: gallery-dl → `temp/{id}/` (原始圖片)
2. **轉換階段**: Pillow → PDF 生成 → pikepdf 線性化
3. **最終儲存**: `downloads/{id}/{id}.pdf` + `metadata.json`
4. **清理階段**: 刪除 `temp/{id}/` 原始圖片

### Metadata 標準格式
```json
{
  "id": "432205",
  "name": "[Artist] Title (Language)",
  "tags": ["tag1", "tag2", ...],
  "url": "https://nhentai.net/g/432205",
  "annotation": "25p | 12.5MB\\n上傳時間: 2021-08-15\\n❤️ 12345",
  "downloaded_by": {
    "user_id": "624156551309033492",
    "username": "Stanley",
    "timestamp": "2026-01-29T10:30:00Z"
  }
}
```

### 已廢棄的功能
- ❌ **Eagle Auto-Importer 插件**: 不再使用
- ❌ **imported/ 資料夾**: 改為 imported.backup/（備份用）
- ❌ **imports-index.json**: 已清空（保留空檔案）
- ✅ **eagle_library.py**: 保留程式碼以防未來需要

### 遷移完整性驗證
- ✅ 所有 220 個項目成功遷移
- ✅ 0 資料遺失，100% 成功率
- ✅ 所有遷移項目下載者設為 Stanley
- ✅ 處理 70 個重複 ID（自動選擇最佳版本）
- ✅ 完整 metadata 保留（標題、標籤、URL、註解）

## File Structure (檔案結構)
```
HentaiFetcher/
├── run.py              # 啟動器 (Entry Point, ~80 lines)
├── Dockerfile          # Docker 映像定義
├── docker-compose.yml  # Docker Compose 設定
├── .env                # 環境變數 (DISCORD_TOKEN)
├── .dockerignore       # Docker build 排除清單
├── .github/            # GitHub 設定
│   └── copilot-instructions.md  # Vibe Coding Agent Protocols
│
├── core/               # 核心模組 (v3.4.0+)
│   ├── __init__.py
│   ├── config.py       # 配置、路徑、常數、logger
│   ├── batch_manager.py # 佇列管理、批次追蹤
│   ├── download_processor.py # 下載處理邏輯
│   ├── download_worker.py    # 背景下載 Worker
│   └── permission_manager.py # 權限管理 (v4.0.0+)
│
├── utils/              # 工具函式 (v3.4.0+)
│   ├── __init__.py
│   ├── helpers.py      # 純工具函式 (sanitize, progress bar)
│   ├── url_parser.py   # URL 解析
│   ├── user_display.py # 用戶資訊格式化 (v4.0.0+)
│   └── pdf_generator.py # PDF 分批處理模組 (v4.1.1+) - 低記憶體
│
├── services/           # 服務層 (v3.4.0+)
│   ├── __init__.py
│   ├── nhentai_api.py  # nhentai 網頁抓取 (curl_cffi, API已死)
│   ├── jable_scraper.py    # Jable.tv 影片資訊抓取
│   ├── metadata_service.py # Metadata 解析與生成
│   ├── index_service.py    # 索引管理與搜尋
│   └── tag_translator.py   # Tag 翻譯服務 (v3.5.0+)
│
├── data/               # 資料檔案 (v3.5.0+)
│   ├── tag_dictionary.json # 英→繁中 Tag 翻譯字典
│   └── permissions.json    # 權限設定 (v4.0.0+)
│
├── bot/                # Discord Bot 模組
│   ├── __init__.py
│   ├── bot.py          # HentaiFetcherBot 類別 (v3.4.0+)
│   ├── commands/       # 斜線指令模組 (v3.4.0+)
│   │   ├── __init__.py
│   │   ├── download.py       # /dl, /queue
│   │   ├── info.py           # /help, /ping, /version, /status
│   │   ├── library.py        # /list, /random, /search, /read, /fixcover
│   │   ├── admin.py          # /sync, /del (v4.1.0+)
│   │   ├── permission.py     # /setrole (v4.0.0+)
│   │   ├── user.py           # /user (v4.0.0+)
│   │   └── tag.py            # /tag (v3.5.0+)
│   └── views/          # UI 元件 (View/Button/Select)
│       ├── __init__.py
│       ├── base.py
│       ├── search_view.py
│       ├── read_view.py
│       ├── random_view.py
│       ├── download_view.py
│       ├── list_view.py
│       ├── delete_view.py    # DeleteConfirmView (v4.1.0+)
│       ├── user_view.py      # UserListView (v4.0.0+)
│       └── helpers.py
│
├── config/
│   ├── gallery-dl.conf # gallery-dl 設定
│   └── bot.log         # 日誌檔案
├── downloads/          # 最終輸出 (PDF + metadata)
├── imported/           # 舊版遷移資料 (96+ 項目，待清理)
├── temp/               # 暫存下載檔案
├── tampermonkey/       # Tampermonkey 使用者腳本
│   ├── nhentai.user.js # nhentai 頁面輔助腳本
│   └── nhentai-page.html
├── nHentai-Auto-Importer/ # 舊版 Eagle 插件 (已廢棄，待清理)
│
├── # --- 開發/遷移工具 (根目錄，非核心功能) ---
├── migrate_existing_downloads.py  # v4.0.0 初始化腳本
├── eagle_migration_analysis.py    # Phase 8 分析工具
├── reverse_eagle_migration.py     # Phase 8 遷移工具
├── view_analysis.py               # 分析輔助工具
├── debug_*.py                     # 除錯腳本
│
└── memory-bank/        # Vibe Coding 文件
    ├── activeContext.md
    ├── implementation-plan.md
    ├── productContext.md
    ├── systemPatterns.md
    └── techContext.md
```

## Git Workflow Standards
- **Feature Branch**: `feat/<feature-name>` (新功能開發專用)
- **Fix Branch**: `fix/<bug-name>` (修復專用)
- **Refactor Branch**: `refactor/<scope>` (重構)
- **Docs Branch**: `docs/<topic>` (文件更新)
- **Commit Message**: Conventional Commits
  - `feat: add user login form`
  - `fix: resolve api timeout`
  - `docs: update README`
  - `refactor: extract download logic`

## 🚫 RESTRICTED ACTIONS (絕對禁止事項)
1. **Direct Commit to Main**: 禁止直接在 `main` 分支進行 Commit。所有變更必須透過 PR 合併。
2. **Force Push**: 嚴禁在任何共享分支或主分支使用 Force Push。
3. **Agent Mode on Main**: 全自動 Agent 模式 (具備 Terminal 權限時) **嚴禁** 在 `main` 分支運行，必須切換至 Feature Branch。

## Error Recovery Strategy (錯誤恢復策略)
- **Sandbox Rollback**: 若在 Feature Branch 開發過程中遇到嚴重錯誤，允許使用 `git reset --hard HEAD~1` 回朔至上一個原子存檔點 (Save Point) 並重試。

## Testing Strategy (測試策略)
- **Unit Test**: [待規劃] 核心邏輯需有單元測試覆蓋
- **Integration Test**: [待規劃] Discord Bot 與 gallery-dl 互動測試
- **Manual Test**: 使用 `!ping` 驗證 Bot 連線

## Coding Standards (程式碼規範)
- **Language**: Python 3.9+
- **Style**: PEP 8
- **Docstring**: Google Style

## Permission System (權限系統) v4.0.0

### 階層式權限設計
```python
PERMISSION_LEVELS = {
    "admin": {
        "roles": [],  # Role IDs (動態設定)
        "can_execute": ["*"],  # 所有指令
    },
    "member": {
        "roles": [],  # Role IDs (動態設定)
        "can_execute": ["dl", "search", "read", "random", "list", "user", "queue"],
        "cannot_execute": ["sync", "reindex", "tagcmd", "fixcover", "cleanup", "setrole"],
    },
}
```

### 權限檢查流程
1. **指令執行前** - 檢查用戶身分組是否在允許列表
2. **系統級指令** - 僅 admin 可執行 (sync, reindex, tagcmd, fixcover, cleanup, setrole)
3. **一般指令** - admin 和 member 皆可執行
4. **無身分組用戶** - 拒絕所有操作

### 動態權限設定指令
- `/setrole add <level> <role>` - 新增身分組到權限階層
- `/setrole remove <level> <role>` - 移除身分組
- `/setrole list` - 查看目前權限設定
- **儲存位置**: `data/permissions.json`

### Metadata Schema Extension (下載者追蹤)

**Eagle metadata.json 新增欄位**:
```json
{
  "id": "432205",
  "name": "[作品名稱]",
  "tags": [...],
  "url": "https://nhentai.net/g/432205",
  "annotation": "25p | 12.5MB\n上傳時間: 2021-08-15",
  "downloaded_by": {
    "user_id": "123456789012345678",
    "username": "UserDisplayName",
    "timestamp": "2026-01-06T10:30:00Z"
  }
}
```

**用戶資訊設計原則**:
- **儲存 user_id (不可變)**: Discord User ID 是永久不變的唯一識別碼
- **儲存 username (快照)**: 記錄下載當時的用戶名稱
- **顯示時動態更新**: 從 Discord API 取得最新的用戶名稱顯示
  - 若用戶仍在伺服器 → 顯示最新名稱 (`interaction.guild.get_member(user_id).display_name`)
  - 若用戶已離開伺服器 → 顯示 metadata 中的快照名稱
  - 格式：`@CurrentUsername` 或 `@SnapshotUsername (已離開)`

**重複下載處理**:
- 若 `downloaded_by` 已存在 → **拒絕下載**，回應「此本已由 @UserA 下載」
- 若 metadata.json 不存在 → **允許下載**，記錄下載者

**顯示規則**:
- 所有顯示本本的介面 (`/read`, `/random`, Select Menu, `/user`) 皆顯示「📥 由 @UserA 下載 (2026-01-05)」
- 位置：Embed 描述區塊，標題與網址之間

**現有本本處理**:
- **初始設定**: 所有 downloads/ 和 Eagle Library 中現有的本本，需設定下載者為 **Stanley** (Discord User: stanley.x_x)
- **實作方式**: 建立一次性腳本 `migrate_existing_downloads.py`，掃描所有 metadata.json 並補充 `downloaded_by` 欄位

### `/user` 指令規格

**指令格式**:
```
/user [user:@使用者] [sort:時間|收藏數|隨機] [page:頁碼]
```

**參數說明**:
- `user` (可選) - Discord 用戶 mention，預設為自己
- `sort` (可選) - 排序方式，預設為時間 (最新)
- `page` (可選) - 頁碼，預設為 1

**UI 設計**:
- 分頁顯示 (每頁 15 筆)
- Embed 標題：`📚 @UserA 的收藏 (共 42 本)`
- 顯示格式與 `/list` 一致
- 按鈕：`⬅️ 上一頁`, `➡️ 下一頁`, `⏮️ 首頁`, `⏭️ 末頁`, `🔀 隨機`, `❌ 關閉`
- **篩選功能**: Select Menu 選擇 Tag 篩選該用戶的收藏

**下載者按鈕**:
- 所有本本詳情頁新增按鈕：`👤 下載者: @UserA`
- 點擊後執行 `/user @UserA`
- 功能與「同作者」按鈕類似
- **Type Hints**: 建議使用
- **Logging**: 使用 `logging` 模組，不用 `print`
