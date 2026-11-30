# CLI 速查

命令皆為 `dreamina-canvas`。以下為實測可用的最小寫法；參數以即時 `schema` 為準，型號與音色以 `model ls`／`voice ls` 為準。

```bash
DC=dreamina-canvas          # 或你的實際路徑
```

## 一、認證

```bash
$DC auth login                                   # 開瀏覽器授權
$DC auth wait --device-code '<deviceCode>' --timeout 5m --format json
$DC auth account                                 # 看帳號與會員狀態
```

`auth login` 回傳的 `data.challenge.deviceCode` 才是 `auth wait` 要的值，不是 `userCode`，也不是授權網址。

## 二、查目錄

```bash
$DC model ls --type image                        # image | video | audio
$DC model ls "seedream" --type image             # 名稱模糊時解析 canonical ID
$DC voice ls --model minimax_speech_2.8_hd --offset 0 --count 100
$DC schema 'node create video'                   # 參數白皮書
```

模型名有別名者（如 `5.0flash`）僅供口頭稱呼，傳參數一律用 canonical ID。

## 三、畫布

```bash
$DC canvas create '口播-1210' --use --non-interactive --format json
$DC canvas ls
```

回執中 `data.project.projectId` 即後續所有命令的 `--project-id`。即使帶 `current:false` 與 `localStorageWarning`，仍沿用該 ID。

## 四、生圖

```bash
$DC node create image --project-id '<UUID>' \
  --mode t2i --model seedream_5.5 --ratio 9:16 --resolution 2K --count 1 \
  --prompt '白底人物半身像，正面，柔光' --title '形象底板' --run --non-interactive --format json
```

模式：`t2i` 文生圖、`i2i` 圖生圖（需 `--ref` 或 `{{res:...}}`）。

## 五、生視頻

```bash
$DC node create video --project-id '<UUID>' \
  --mode t2v --model seedance_2.5 --ratio 9:16 --resolution 720P --duration 5 \
  --prompt '鏡頭緩推，人物微笑' --title '開場鉤子' --run --non-interactive --format json
```

模式：`t2v` 文生視頻、`first_last_frame` 首尾幀（`--ref` 傳首幀）、圖生視頻類以模型目錄為準。
`--duration` 多名可選時必須顯式傳；缺省只在模型僅有一個時長時自動填。

## 六、配音

```bash
# 短稿（≤300 字），指定音色
$DC node create audio --project-id '<UUID>' --mode tts --model legacy_tts \
  --voice-id 7595862579407229467 --title '口播-01' \
  --prompt '<文案>' --run --non-interactive --format json

# 長稿（≤10000 字）
$DC node create audio --project-id '<UUID>' --mode tts --model minimax_speech_2.8_hd \
  --voice-id 7595862579407229467 --prompt '<文案>' --run --non-interactive --format json

# 全能配音（可帶參考音頻，≤3 條，會員功能）
$DC node create audio --project-id '<UUID>' --mode tts --model seed_audio_v1 \
  --scenario omni-dubbing --voice-id '<voiceId>' --ref 'res:<resourceId>' \
  --prompt '<文案>' --run --non-interactive --format json
```

TTS 沒有語速、音高、情緒參數。語速靠 ffmpeg 後製，抑揚靠逐句生成。

## 七、等待與下載

```bash
$DC operation wait '<submitId>' --project-id '<UUID>' --format json
$DC resource download '<resourceId>' --project-id '<UUID>' --output out.mp3 --format json
```

`submitId` 是位置參數，不是 `--submit-id`；下載用 `--output`，不是 `--out`。

## 八、積分控管

```bash
$DC node create video ... --run --credit-ceiling 200 --format json
```

`--credit-ceiling` 為本次可接受的最高扣分；報價超出即停，不執行。要比較價格時先存不加 `--run`，再單獨詢價。

## 九、素材引用

- 同畫布：提示詞內寫 `{{node:node_xxx}}` 或 `{{res:resourceId}}`。
- 跨畫布：`--resource-source '<resourceId>@<sourceProjectId>'`，成對傳入。

## 十、常見坑

| 症狀 | 原因 | 解法 |
|---|---|---|
| `The selected model has no available voice catalog` | 對 music 模型查音色 | 只對含 `tts` 模式的模型查 `voice ls` |
| 提交後查無結果 | 重複建立新 submit | 沿用原 `submitId` 查原操作，勿重提 |
| 音色無效 | voiceId 取自別模型目錄 | 用同模型 `voice ls` 的 ID |
| 同一音色不同模型聽感不同 | 引擎不同 | 音色 ID 不變，換模型可接受話 |
| 生成被攔，要求確認 | 積分報價需批准 | 依回執上限批准，或傳 `--credit-ceiling` |
