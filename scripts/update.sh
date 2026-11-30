#!/usr/bin/env bash
# 一鍵刷新：抓取實時目錄 → 重建文檔 → 有變更則提交並推送
set -euo pipefail
cd "$(dirname "$0")/.."

LOG_DIR="logs"
mkdir -p "$LOG_DIR"
LOG="$LOG_DIR/update.log"

{
  echo "===== $(date '+%Y-%m-%d %H:%M:%S') start"
  python3 scripts/fetch_all.py
  python3 scripts/build_docs.py

  if [[ -n "$(git status --porcelain)" ]]; then
    git add -A
    git commit -q -m "chore(data): refresh catalog $(date '+%Y-%m-%d %H:%M')"
    git push -q origin HEAD
    echo "PUSHED $(date '+%Y-%m-%d %H:%M:%S')"
  else
    echo "NO CHANGE"
  fi

  # 若本機 Obsidian vault 內有同步副本，一併拉取
  VAULT_COPY="${VAULT_COPY:-$HOME/Documents/Obsidian Vault/即夢 LLM Wiki}"
  if [[ -d "$VAULT_COPY/.git" ]]; then
    if git -C "$VAULT_COPY" pull -q --rebase; then
      echo "VAULT SYNCED $(date '+%Y-%m-%d %H:%M:%S')"
    else
      echo "VAULT PULL FAILED $(date '+%Y-%m-%d %H:%M:%S')"
    fi
  fi
  echo "===== done"
} >>"$LOG" 2>&1

# 日誌只留最近 2000 行
tail -n 2000 "$LOG" >"$LOG.tmp" && mv "$LOG.tmp" "$LOG"
