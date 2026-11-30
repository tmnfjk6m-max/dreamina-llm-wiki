# 每日自動刷新（macOS launchd）

`launchd/com.chenhaowei.dreamina-wiki.plist` 於每日 09:00 執行 `scripts/update.sh`，抓取即夢目錄、重建文檔、有差異即提交並推送。

## 安裝

```bash
cd /path/to/dreamina-llm-wiki

# 1. 依實際路徑改 plist 內的兩處路徑（WorkingDirectory 與 StandardOutPath）
cp launchd/com.chenhaowei.dreamina-wiki.plist ~/Library/LaunchAgents/
launchctl unload ~/Library/LaunchAgents/com.chenhaowei.dreamina-wiki.plist 2>/dev/null || true
launchctl load ~/Library/LaunchAgents/com.chenhaowei.dreamina-wiki.plist
```

## 立即測試一次（不等 09:00）

```bash
launchctl start com.chenhaowei.dreamina-wiki
tail -n 30 logs/update.log
tail -n 30 logs/launchd.out
```

## 卸載

```bash
launchctl unload ~/Library/LaunchAgents/com.chenhaowei.dreamina-wiki.plist
rm ~/Library/LaunchAgents/com.chenhaowei.dreamina-wiki.plist
```

## 前提

- 已安裝並登入 `dreamina-canvas` CLI；若登入態過期，抓取會失敗，日誌會留 `ERROR`。
- git 已配置可推送的憑證（`gh auth setup-git` 或 SSH key）。
- launchd 以 `RunAtLoad` 為 false，不會在登入時搶跑。
