# 重啟 Bot 並測試下載者追蹤功能

## ✅ 已完成的準備工作

1. ✅ 清除所有 Python 快取 (`__pycache__`)
2. ✅ 確認代碼完全正確（所有測試通過）
3. ✅ Git 提交記錄完整

## 🚀 立即執行步驟

### Step 1: 停止舊的 Bot
如果 Bot 正在運行，按 `Ctrl+C` 停止。

### Step 2: 重新啟動 Bot
```powershell
cd '\\192.168.10.2\docker\HentaiFetcher'
python run.py
```

**確認啟動日誌包含**：
```
✅ Loaded permissions: X admin roles, X member roles
🔐 PermissionManager initialized
✅ Bot 已就緒！在專用頻道直接貼網址或數字即可下載
```

### Step 3: 測試下載（在 Discord 專用頻道）

貼上一個新的網址，例如：
```
https://nhentai.net/g/123456/
```

**預期結果**：

1. **下載開始訊息**：
   ```
   📥 #123456 已加入佇列
   📊 佇列: 1
   ```

2. **下載進度訊息**：
   ```
   🔄 下載中...
   📖 [標題]
   🟩🟩🟩... 50%
   ```

3. **✨ 下載完成訊息（新功能）**：
   ```
   ✅ 完成: [標題]
   📄 XX頁 ⏱️ XX秒
   📥 https://com1c.c0xffee.com/123456/123456.pdf
   📁 \192.168.10.2\docker\HentaiFetcher\downloads\123456
   👤 由 stanley.x_x 下載於 01-10 19:20   ← 🎯 新增這行！
   ```

### Step 4: 測試 /read 指令

執行：
```
/read 123456
```

**預期結果**：
- 顯示本子詳情
- **✨ 在按鈕列表中看到「👤 下載者: Stanley」按鈕**（Row 3）
- 點擊按鈕會顯示該用戶的收藏列表

---

## 🐛 如果還是沒有顯示

### 檢查 metadata.json
```powershell
Get-Content '\\192.168.10.2\docker\HentaiFetcher\downloads\123456\metadata.json' -Raw | ConvertFrom-Json | Select-Object -ExpandProperty downloaded_by
```

**應該顯示**：
```json
{
  "user_id": "624156551309033492",
  "username": "stanley.x_x", 
  "timestamp": "2026-01-10T11:20:00Z"
}
```

### 運行除錯腳本
```powershell
cd '\\192.168.10.2\docker\HentaiFetcher'
python debug_trace_downloader.py 123456
```

這會顯示完整的 trace，幫助找出問題。

---

## 📊 測試檢查表

- [ ] Bot 已重啟（清除快取後）
- [ ] 下載完成訊息顯示「👤 由 XXX 下載於...」
- [ ] `/read` 指令顯示「👤 下載者: XXX」按鈕
- [ ] 點擊下載者按鈕可查看用戶收藏
- [ ] metadata.json 包含 `downloaded_by` 欄位

---

## ✅ 全部通過後

恭喜！Phase 7 User Permission & Tracking v4.0.0 功能測試完成！

接下來可以：
1. 更新 Memory Bank（activeContext.md, implementation-plan.md）
2. 合併分支到 main（如果測試完全通過）
3. 更新版本號到 v4.0.0
