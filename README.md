# 即夢 LLM Wiki

給人與 LLM 共讀的即夢（Dreamina）實時手冊。目錄、費率、音色、命令，一處查齊，不憑記憶。

**🔊 在線試聽**：<https://tmnfjk6m-max.github.io/dreamina-llm-wiki/>　（同稿、同音色、四引擎，八條可直接播）

即夢的模型目錄與音色目錄會悄悄增刪，網上教程多半過時。本倉庫的做法是：**能用命令抓的，一律用腳本抓；抓不到的（如會員價目），標明來源與抓取日**。因此 `docs/02`、`docs/03` 與 `data/` 皆為機器生成，可一鍵刷新。

## 內容地圖

| 文件 | 內容 | 是否自動生成 |
|---|---|---|
| [docs/01-會員費率與積分成本.md](docs/01-會員費率與積分成本.md) | 四檔會員、四種付費週期、每 100 積分單價與選檔建議 | 否（人工整理，註明日期） |
| [docs/02-模型目錄.md](docs/02-模型目錄.md) | 圖／視頻／音頻共 32 個模型，canonical ID、模式、關鍵參數 | 是 |
| [docs/03-音色簿.md](docs/03-音色簿.md) | 154 條音色，含台灣腔／方言、廣告口播、旁白分區 | 是 |
| [docs/04-CLI-速查.md](docs/04-CLI-速查.md) | 認證、畫布、節點、等待、下載、報價與排錯 | 否 |
| [docs/05-口播工作流接入.md](docs/05-口播工作流接入.md) | 把即夢接進口播片的三刀法、逐句配音、驗片標準 | 否 |
| [docs/06-TTS引擎實測.md](docs/06-TTS引擎實測.md) | 同一句、同音色、四引擎的受控量測：語速、響度、採樣規格之差 | 否（實測記錄，可復現） |

原始數據在 `data/`：`models.json`、`voices.json`、`voices.tsv`、`models.tsv`、`meta.json`（含抓取時間）。

## 快速開始

```bash
# 1. 刷新實時目錄（需已安裝並登入 dreamina-canvas CLI）
python3 scripts/fetch_all.py

# 2. 重建文檔與 TSV
python3 scripts/build_docs.py

# 3. 一鍵刷新並推送（有變更才提交）
bash scripts/update.sh
```

## 更新機制

- **手動**：`bash scripts/update.sh`，抓取 → 重建 → 有差異則 commit 並 push。
- **每日定時**：以 macOS launchd 於每日 09:00 執行同一腳本，日誌落 `logs/update.log`。
  安裝說明見 [scripts/launchd/README.md](scripts/launchd/README.md)。

`data/meta.json` 的 `fetchedAt` 即為本次數據的新鮮度憑證；讀者可據此判斷是否過期。

## 使用須知

- 本倉庫為個人整理，非即夢官方文檔。費率以官方頁面為準，目錄以 CLI 實時返回為準。
- 所有命令示例皆為 `dreamina-canvas` CLI；若你用網頁版，命令可作概念對照。
- 不提供代充、共享帳號、積分交易等內容。
- 音色涉及知名 IP 形象者（如「紫薇」「華妃」類），商用前請自行確認授權。

## 授權

MIT。數據版權歸即夢（字節跳動）所有，本倉庫僅作檢索與整理。
