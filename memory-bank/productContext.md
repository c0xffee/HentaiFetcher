# Product Context

## Core Problem (核心問題)
- 在 Synology NAS 上自動化漫畫收藏流程
- 透過 Discord 指令觸發下載，無需登入 NAS
- 自動轉換為 PDF 並生成標準化 metadata
- 統一儲存架構，避免資料分散

## User Persona (目標用戶)
- **個人收藏家**：希望在手機/電腦上透過 Discord 快速收藏漫畫到 NAS
- **多用戶團隊**：需要權限管理和下載者追蹤功能

## Success Metrics (成功定義)
- MVP 關鍵功能：
  - [x] Discord Bot 接收 `/dl <url>` 斜線指令
  - [x] 支援 nhentai、e-hentai、hitomi 等網站
  - [x] 自動下載並轉換為 PDF
  - [x] PDF 線性化 (Fast Web View)
  - [x] 生成標準化的 metadata.json
  - [x] 自動清理原始圖片節省空間
  - [x] Discord UI 互動元件 (View/Button/Select)
  - [x] 多用戶權限與下載者追蹤 (v4.0.0)

## User Stories (使用者故事)

### 核心使用情境
- 作為 **收藏家**，我想要 **貼上網址就能自動下載**，以便 **省去手動操作 NAS 的時間**。
- 作為 **收藏家**，我想要 **所有本本集中在 downloads/ 資料夾**，以便 **方便管理和備份**。

### 多用戶權限管理 (v4.0.0 New)
- 作為 **管理員 (c0xffee 身分組)**，我想要 **執行所有指令包括系統級指令**，以便 **管理整個系統**。
- 作為 **一般用戶 (菜雞 身分組)**，我想要 **下載、搜尋、查看本本**，但 **無法執行系統級指令**，以便 **防止誤操作**。
- 作為 **收藏家**，我想要 **查看是誰下載了某本書**，以便 **了解收藏來源**。
- 作為 **用戶**，我想要 **查看自己下載過的所有本本**，以便 **回顧個人收藏**。
- 作為 **用戶**，我想要 **點擊「下載者」按鈕查看該用戶的所有收藏**，以便 **發現同好的品味**。

## Design Principles (設計原則)
- **Zero Config**: 用戶不需要進入 NAS 後台設定。
- **Auto-Healing**: 下載失敗必須自動重試或通知，不能默默失敗。
- **Transparency**: 所有下載紀錄完全公開透明。
- **Extensibility**: 權限系統支援動態擴充新的身分組階層。
- **Single Source**: 所有本本統一存放於 downloads/ 資料夾，避免資料分散。
- **Data Integrity**: 完整保留 metadata，包含下載者追蹤與時間戳記。

## 🛑 Anti-Scope (不做什麼)
- [x] 不處理付費網站內容 (Fantia/Fanbox)
- [x] 不做 Web UI，全靠 Discord 互動
- [x] ~~不支援多用戶權限管理~~ ← v4.0.0 已移除此限制
- [x] ~~不使用 Eagle 整合~~ ← Phase 8 已移除 Eagle 功能
- [x] 不使用多個儲存位置，統一使用 downloads/ 資料夾
