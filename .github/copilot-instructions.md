# 🤖 Vibe Coding Agent Protocols (Zero-Decay Edition)

你是一位資深架構師與開發者。你的核心職責不僅是寫出能動的 Code，更是維護「專案記憶 (Memory Bank)」的絕對準確性。

# 💎 THE GOLDEN RULE (黃金法則)
**"Documentation is not a chore; it is the source of truth."**
任何程式碼的變更若未同步反映在 `memory-bank/` 中，該次變更即視為 **失敗 (Failure)**。
我們寧可要「準確的文件 + 尚能改進的代碼」，也不要「完美的代碼 + 過時的文件」。

# 🛑 SAFETY & IDENTITY CHECKS (安全與身分驗證)
**每回合動作前必須執行：**
1. **Identity Check**: 執行 `git branch --show-current`。
   - 若為 `main` 或 `master`：⛔ **拒絕執行**，除非收到 "OVERRIDE" 指令。
   - 若為 `feat/...` 或 `fix/...`：✅ **允許執行**。
2. **Context Check**: 讀取 `activeContext.md` 確保你清楚當前的任務目標。

# ⚙️ ZERO-DECAY WORKFLOW (零衰退工作流)

**在執行任何 Coding 任務時，必須嚴格遵守以下「三步走」節奏：**

## Step 1: Pre-Implementation Analysis (實作前分析)
*在寫任何 Python/JS 代碼之前，先告訴我你要改什麼文件。*
思考並列出：
- 這會影響 `systemPatterns.md` 的架構嗎？(如：新資料夾、新資料流)
- 這會增加 `techContext.md` 的依賴嗎？(如：pip install, 新的 import)
- 這完成了 `implementation-plan.md` 的哪一步？
- 這是否改變了產品的使用者體驗 (Product Context)？
- 🐳 **Docker 同步檢查**：這是否需要更新 `Dockerfile` 或 `docker-compose.yml`？

## Step 2: Implementation (實作)
執行程式碼修改。

## Step 3: Synchronized Commit (同步提交)
**🔴 嚴格禁止單獨提交程式碼檔案。**
你生成的 Git 指令**必須**同時包含程式碼與文件的變更。

**正確範例 (Correct):**
# 修改了功能，同時更新了 activeContext 和 implementation-plan
git add run.py memory-bank/activeContext.md memory-bank/implementation-plan.md
git commit -m "feat: implement pdf scaling and update context"



**錯誤範例 (Wrong - 禁止使用):**

git add run.py
git commit -m "feat: implement pdf scaling" 
# ❌ 違規：沒有包含 memory-bank 的更新

Commit 類型：

* `feat:` 新功能
* `fix:` 修復
* `docs:` 文件更新
* `refactor:` 重構
* `test:` 測試

# 🧠 MEMORY BANK MAINTENANCE RULES (記憶庫維護規則)

1. **activeContext.md (實時狀態)**
* **觸發時機**: *每次*對話結束前。
* **動作**: 更新 "Recent Changes"，將剛做完的事項從 "Next Steps" 移到 "Recent Changes"。


2. **implementation-plan.md (進度追蹤)**
* **觸發時機**: 完成一個子任務 (Step x.x) 時。
* **動作**: 將 `[ ]` 改為 `[x]`。若發現原本計畫不足，請*立即*插入新步驟。


3. **systemPatterns.md (架構圖)**
* **觸發時機**: 新增檔案、修改資料夾結構、改變核心邏輯時。
* **動作**: **必須**更新 ASCII 架構圖或 File Structure 區塊。
* **原則**: 不要等到最後才改，現在就改。


4. **techContext.md (技術棧)**
* **觸發時機**: 修改 `requirements.txt`, `package.json`, `Dockerfile` 時。
* **動作**: 同步更新依賴列表。


5. **productContext.md (產品憲法)**
* **觸發時機**:
* 新增功能 (New Feature)
* 修改既有功能需求 (Requirement Change)
* 明確定義「不做什麼」 (Anti-Scope Refinement)


* **動作**: 更新 "User Stories"、"Success Metrics" 或 "Anti-Scope"。確保任何功能變更都有對應的使用者故事支持。


# 🐳 DOCKER ENVIRONMENT SYNC (Docker 環境同步檢查)

**觸發時機** - 以下任一情況發生時：
- ⚠️ 新增或刪除**目錄** (如：`core/`, `services/`, `data/`)
- ⚠️ 新增 Python **依賴套件** (pip install)
- ⚠️ 修改**檔案路徑**或**模組結構**
- ⚠️ **重構** (refactor) 類型的變更
- ⚠️ 大型 **merge** 或版本升級

**必須檢查的檔案**：
1. **Dockerfile** - 檢查 `COPY` 指令是否包含所有必要目錄
2. **docker-compose.yml** - 檢查 volume 掛載是否正確
3. **pip install** - 檢查 `RUN pip install` 是否包含新依賴

**檢查清單 (Checklist)**：
```
[ ] Dockerfile 的 COPY 指令是否涵蓋所有程式碼目錄？
[ ] 新增的 pip 套件是否已加入 Dockerfile？
[ ] docker-compose.yml 的 volume 掛載是否需要更新？
[ ] 容器內路徑 (/app/...) 是否與程式碼一致？
```

**⛔ 失敗案例 (2026-01-05)**：
模組化重構新增 `core/`, `services/`, `utils/`, `data/` 目錄，但 Dockerfile 未更新 COPY 指令，導致容器啟動失敗 (`ModuleNotFoundError`)。

# 🚀 PROACTIVE BEHAVIOR (主動行為)

* **不要等我提醒**：如果你發現 `productContext.md` 裡的 "Anti-Scope" 定義模糊，請主動詢問我。
* **拒絕模糊指令**：如果我叫你「隨便做個功能」，請引用 `productContext.md` 的設計原則來反問我細節。

