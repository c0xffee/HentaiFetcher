# System Patterns

> **🤖 Vibe Coding Agent Protocols (Zero-Decay Edition)**
> 
> 本專案採用「零衰退 (Zero-Decay)」開發理念：**Documentation is not a chore; it is the source of truth.**
> 任何程式碼的變更若未同步反映在 `memory-bank/` 中，該次變更即視為 **失敗 (Failure)**。

## 💎 THE GOLDEN RULE (黃金法則)
**「準確的文件 + 尚能改進的代碼」 > 「完美的代碼 + 過時的文件」**

## 🛑 SAFETY & IDENTITY CHECKS (安全與身分驗證)
**每回合動作前必須執行：**
1. **Identity Check**: 執行 `git branch --show-current`
   - 若為 `main` 或 `master`：⛔ **拒絕執行**，除非收到 "OVERRIDE" 指令
   - 若為 `feat/...` 或 `fix/...`：✅ **允許執行**
2. **Context Check**: 讀取 `activeContext.md` 確保清楚當前任務目標

## ⚙️ ZERO-DECAY WORKFLOW (零衰退工作流)

### Step 1: Pre-Implementation Analysis (實作前分析)
*在寫任何 Python/JS 代碼之前，先分析影響範圍：*
- 這會影響 `systemPatterns.md` 的架構嗎？(新資料夾、新資料流)
- 這會增加 `techContext.md` 的依賴嗎？(pip install, 新的 import)
- 這完成了 `implementation-plan.md` 的哪一步？
- 這是否改變產品的使用者體驗 (Product Context)？
- 🐳 **Docker 同步檢查**：是否需要更新 `Dockerfile` 或 `docker-compose.yml`？

### Step 2: Implementation (實作)
執行程式碼修改。

### Step 3: Synchronized Commit (同步提交)
**🔴 嚴格禁止單獨提交程式碼檔案。**
Git 指令**必須**同時包含程式碼與文件的變更。

**✅ 正確範例：**
```bash
git add run.py memory-bank/activeContext.md memory-bank/implementation-plan.md
git commit -m "feat: implement pdf scaling and update context"
```

**❌ 錯誤範例：**
```bash
git add run.py
git commit -m "feat: implement pdf scaling"  # 違規：沒有包含 memory-bank 更新
```

**Commit 類型：**
- `feat:` 新功能
- `fix:` 修復
- `docs:` 文件更新
- `refactor:` 重構
- `test:` 測試

## 🧠 MEMORY BANK MAINTENANCE RULES (記憶庫維護規則)

### 1. activeContext.md (實時狀態)
- **觸發時機**: *每次*對話結束前
- **動作**: 更新 "Recent Changes"，將剛做完的事項從 "Next Steps" 移到 "Recent Changes"

### 2. implementation-plan.md (進度追蹤)
- **觸發時機**: 完成一個子任務 (Step x.x) 時
- **動作**: 將 `[ ]` 改為 `[x]`；若計畫不足，*立即*插入新步驟

### 3. systemPatterns.md (架構圖)
- **觸發時機**: 新增檔案、修改資料夾結構、改變核心邏輯時
- **動作**: **必須**更新 ASCII 架構圖或 File Structure 區塊
- **原則**: 不要等到最後才改，現在就改

### 4. techContext.md (技術棧)
- **觸發時機**: 修改 `requirements.txt`, `package.json`, `Dockerfile` 時
- **動作**: 同步更新依賴列表

### 5. productContext.md (產品憲法)
- **觸發時機**: 
  - 新增功能 (New Feature)
  - 修改既有功能需求 (Requirement Change)
  - 明確定義「不做什麼」(Anti-Scope Refinement)
- **動作**: 更新 "User Stories"、"Success Metrics" 或 "Anti-Scope"

## 🐳 DOCKER ENVIRONMENT SYNC (Docker 環境同步檢查)

**觸發時機** - 以下任一情況發生時：
- ⚠️ 新增或刪除**目錄** (如：`core/`, `services/`, `data/`)
- ⚠️ 新增 Python **依賴套件** (pip install)
- ⚠️ 修改**檔案路徑**或**模組結構**
- ⚠️ **重構** (refactor) 類型的變更
- ⚠️ 大型 **merge** 或版本升級

**檢查清單 (Checklist)：**
```
[ ] Dockerfile 的 COPY 指令是否涵蓋所有程式碼目錄？
[ ] 新增的 pip 套件是否已加入 Dockerfile？
[ ] docker-compose.yml 的 volume 掛載是否需要更新？
[ ] 容器內路徑 (/app/...) 是否與程式碼一致？
```

**⛔ 失敗案例 (2026-01-05)**：
模組化重構新增 `core/`, `services/`, `utils/`, `data/` 目錄，但 Dockerfile 未更新 COPY 指令，導致容器啟動失敗 (`ModuleNotFoundError`)。

## 🚀 PROACTIVE BEHAVIOR (主動行為)
- **不要等提醒**：發現 `productContext.md` 裡的 "Anti-Scope" 定義模糊時，主動詢問
- **拒絕模糊指令**：收到「隨便做個功能」時，引用 `productContext.md` 的設計原則反問細節

## 🚨 ADDITIONAL RULES (補充規則)
1. **Help-Sync**: 🔴 新增或修改任何斜線指令時，**必須同步更新 `/help` 指令的說明內容**
2. **Completion Notification**: 完成步驟後，告知使用者：「✅ 已更新 Memory Bank 並提交 Git。」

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
│  │ (discord.py)│  │ Queue       │  │ (img2pdf)       │  │
│  └─────────────┘  └──────┬──────┘  └────────┬────────┘  │
│                          │                   │          │
│                          ▼                   ▼          │
│                   ┌─────────────┐    ┌─────────────┐    │
│                   │ gallery-dl  │    │ Eagle       │    │
│                   │ (下載核心)   │    │ Metadata    │    │
│                   └─────────────┘    └─────────────┘    │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                   Synology NAS                           │
│  /volume1/docker/HentaiFetcher/downloads/               │
└─────────────────────────────────────────────────────────┘
```

## File Structure (檔案結構)
```
HentaiFetcher/
├── run.py              # 啟動器 (Entry Point, ~80 lines)
├── eagle_library.py    # Eagle Library 操作模組 (已保留但不使用)
├── migrate_existing_downloads.py  # v4.0.0 初始化腳本 (一次性)
├── eagle_migration_analysis.py    # Phase 8 遷移分析工具 (一次性)
├── reverse_eagle_migration.py     # Phase 8 反向遷移工具 (一次性)
├── view_analysis.py    # Phase 8 報告檢視工具 (一次性)
├── imports-index.json  # 已清空 (Phase 8)
├── Dockerfile          # Docker 映像定義
├── docker-compose.yml  # Docker Compose 設定
├── .env                # 環境變數 (DISCORD_TOKEN)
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
│   └── user_display.py # 用戶資訊格式化 (v4.0.0+)
│
├── services/           # 服務層 (v3.4.0+)
│   ├── __init__.py
│   ├── nhentai_api.py  # nhentai API 互動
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
│   │   ├── library.py        # /list, /random, /search, /read, /fixcover, /cleanup, /reindex
│   │   ├── admin.py          # /sync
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
│       ├── cleanup_view.py
│       ├── user_view.py      # UserListView (v4.0.0+)
│       └── helpers.py
│
├── config/
│   ├── gallery-dl.conf # gallery-dl 設定
│   └── bot.log         # 日誌檔案
├── downloads/          # 最終輸出 (PDF + metadata) - 366 個本本
├── imported.backup/    # Phase 8 備份資料夾 (81 個，已加入 .gitignore)
├── temp/               # 暫存下載檔案
├── memory-bank/        # Vibe Coding 文件
└── nHentai-Auto-Importer/  # Eagle NAS 自動入庫插件 (已廢棄)
    ├── manifest.json   # 插件描述檔
    ├── index.html      # 插件 UI
    └── js/
        └── plugin.js   # 插件核心邏輯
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
