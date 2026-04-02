# Tech Context

## Technology Stack

### Runtime
- **Language**: Python 3.9+
- **Platform**: Docker Container on Synology NAS

### Core Dependencies
| 套件 | 版本 | 用途 |
|------|------|------|
| discord.py | >=2.3.0 | Discord Bot 框架 (Slash Commands) |
| gallery-dl | >=1.26.0 | 漫畫網站下載器 (非 nhentai 站) |
| curl_cffi | >=0.7.0 | nhentai 網頁抓取 (Chrome TLS 指紋模擬) |
| pikepdf | >=8.0.0 | PDF 線性化 (Fast Web View) |
| Pillow | >=10.0.0 | 圖片處理 + PDF 生成 |
| img2pdf | >=0.5.0 | 圖片轉 PDF (Dockerfile 安裝) |
| requests | latest | HTTP 請求 (fallback) |
| python-dotenv | latest | 環境變數載入 (開發用) |
| aria2 | system | 多線程下載 (Docker 環境, apt 安裝) |

### Infrastructure
- **Container**: Docker + Docker Compose
- **Host**: Synology NAS (DSM 7.x)
- **Storage**: NAS Volume (/volume3/docker/HentaiFetcher/)

## Environment Variables
| 變數名稱 | 用途 | 必填 |
|----------|------|------|
| DISCORD_TOKEN | Discord Bot Token | ✅ |

## Supported Sites
- nhentai.net (curl_cffi 直接下載，gallery-dl API 已失效)
- jable.tv (影片資訊抓取 + gallery-dl 下載)
- e-hentai.org (gallery-dl)
- hitomi.la (gallery-dl)
- [其他 gallery-dl 支援的網站]

## nhentai 下載策略 (v4.1.2+)
> nhentai API (`/api/gallery/`) 已完全失效，改用網頁抓取

### 資料取得
- **curl_cffi** (Chrome131 TLS 指紋) 存取 gallery 網頁
- 從 HTML `<script>` 標籤提取嵌入的 SSR JSON 資料
- 包含完整 gallery 資訊：id, media_id, title, pages, tags, favorites

### CDN 常數 (統一定義於 nhentai_api.py)
```python
NHENTAI_IMAGE_CDNS = ['i.nhentai.net', 'i2.nhentai.net', 'i3.nhentai.net', 'i4.nhentai.net']
NHENTAI_THUMB_CDNS = ['t.nhentai.net', 't2.nhentai.net', 't3.nhentai.net', 't4.nhentai.net']
```

### 下載流程
1. nhentai URL → 跳過 gallery-dl → `download_nhentai_direct()`
2. Docker: aria2c 多線程下載 (8 連線)，CDN fallback
3. Windows: curl_cffi 逐頁下載，每頁嘗試所有 CDN

## External Integrations
- **Discord API**: Bot 指令與訊息互動

## Removed Features (已移除功能)
- ❌ **Eagle Integration**: Phase 9 已完全移除 Eagle 整合功能
- ❌ **Eagle Auto-Importer Plugin**: 不再使用
- ❌ **Eagle Plugin API**: 不再依賴

## Development Environment
- **IDE**: VS Code + GitHub Copilot
- **Local Testing**: 使用 `.env` 載入 Token
- **Production**: Docker Container

## Known Limitations (已知限制)
- **Discord 文字無法變成按鈕**：訊息內的標籤文字無法直接點擊執行指令
- **解決方案**：使用 Select Menu 下拉選單選擇 Tag 進行搜尋

## Permission System Implementation (權限系統實作細節)

### 使用的 Discord.py API
```python
# 取得用戶身分組
interaction.user.roles  # List[discord.Role]
role.id                 # int (身分組 ID)
role.name              # str (身分組名稱)

# 權限檢查 Decorator
@app_commands.check(is_admin)
async def admin_command(interaction):
    pass
```

### 資料儲存
- **權限設定**: `data/permissions.json`
  ```json
  {
    "admin": ["123456789", "987654321"],
    "member": ["111222333", "444555666"]
  }
  ```
- **首次啟動**: 自動建立預設權限檔案 (空列表)
- **手動編輯**: 支援直接修改 JSON 後使用 `/setrole reload` 重新載入

### 無需新增依賴
- 權限系統使用 discord.py 內建功能
- metadata 下載者追蹤使用標準 JSON 格式
- 所有功能皆為純 Python 實作

## Discord UI 元件規劃
> 使用 discord.py 2.x 的 View/Button/Select 元件

### 持久化設計
- **Persistent Views**：Bot 重啟後按鈕仍可運作
- **custom_id 格式**：`{action}:{data}` (例如 `read:432205`, `tag_search:gyaru`)
- **超時時間**：5 分鐘後自動禁用

### View 類別架構
| View 類別 | 元件類型 | 功能 |
|-----------|----------|------|
| `SearchResultView` | Select Menu + Button | 搜尋結果選擇 → 執行 `/read` |
| `ReadDetailView` | Button + Select Menu | 詳情頁操作 + Tag 選擇搜尋 |
| `RandomResultView` | Button | 隨機結果操作 |
| `DownloadCompleteView` | Button | 下載完成後操作 |
| `PaginatedListView` | Button | 分頁瀏覽 (可選) |

### custom_id 命名規範
```
read:{nhentai_id}         # 查看詳情
dl:{nhentai_id}           # 下載
tag_search:{tag_name}     # 搜尋同標籤
artist_search:{artist}    # 搜尋同作者
parody_search:{parody}    # 搜尋同原作
random:1                  # 再抽一次
open_pdf:{nhentai_id}     # 開啟 PDF (Link Button)
```

## Project Structure (專案結構)
> v4.1.0 模組化架構 (2026-02-05 Updated)

```
HentaiFetcher/
├── run.py              # 啟動器 (~80 lines)
├── core/               # 核心模組
│   ├── config.py       # 配置、路徑、常數、Logger
│   ├── batch_manager.py # 佇列管理、批次追蹤
│   ├── download_processor.py # 下載處理邏輯
│   ├── download_worker.py    # 背景下載 Worker
│   └── permission_manager.py # 權限管理 (v4.0.0+)
├── utils/              # 工具函式
│   ├── helpers.py      # 純工具函式
│   ├── url_parser.py   # URL 解析
│   ├── user_display.py # 用戶資訊格式化 (v4.0.0+)
│   └── pdf_generator.py # PDF 分批處理 (v4.1.1+)
├── services/           # 服務層
│   ├── nhentai_api.py  # nhentai 網頁抓取 (curl_cffi)
│   ├── jable_scraper.py    # Jable.tv 資訊抓取
│   ├── metadata_service.py # Metadata 服務
│   ├── index_service.py    # 索引與搜尋
│   └── tag_translator.py   # Tag 翻譯 (v3.5.0+)
├── data/               # 資料檔案
│   ├── permissions.json    # 權限設定
│   └── tag_dictionary.json # Tag 翻譯字典
├── bot/                # Discord Bot
│   ├── bot.py          # HentaiFetcherBot 類別
│   ├── commands/       # 斜線指令模組
│   │   ├── download.py # /dl, /queue
│   │   ├── info.py     # /ping, /version, /status, /help
│   │   ├── library.py  # /list, /random, /search, /read, /fixcover
│   │   ├── admin.py    # /sync, /del (v4.1.0+)
│   │   ├── permission.py # /setrole (v4.0.0+)
│   │   ├── user.py     # /user (v4.0.0+)
│   │   └── tag.py      # /tag (v3.5.0+)
│   └── views/          # Discord UI 元件
│       ├── base.py
│       ├── search_view.py
│       ├── read_view.py
│       ├── random_view.py
│       ├── download_view.py
│       ├── list_view.py
│       ├── delete_view.py  # DeleteConfirmView (v4.1.0+)
│       ├── user_view.py    # UserListView (v4.0.0+)
│       └── helpers.py
└── memory-bank/        # 專案文件
```

## Future Considerations (未來考量)
- [ ] 更多互動元件整合
- [ ] Modal 對話框 (例如批次下載輸入)
