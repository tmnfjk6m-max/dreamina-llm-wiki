# TTS 引擎實測：同一句話，四個引擎

即夢的音色以 voiceId 為身份，同一 ID 可在六個 TTS 引擎調用。身份不變，合成器變——差多少？本篇是一次受控實測的記錄，非聽感評論。

實測日：2026-12-01　｜　帳號：標準會員　｜　耗積分：8（每條 1 分）

## 一、條件

| 項目 | 設定 |
|---|---|
| 文稿 | 「這一步做錯，整條片就白拍。記住：先量唇寬，再開口。」（去標點 19 字） |
| 女聲 | 台灣腔甜妹 `7595862579407229467` |
| 男聲 | 台灣男生 `7595861814085161523` |
| 引擎 | `legacy_tts`、`minimax_speech_2.8_hd`、`minimax_speech_2.8_turbo`、`minimax_speech_2.6_turbo` |
| 條件 | 同稿、同音色、同畫布、各生成一次，未做二次擇優 |

## 二、量測

| 條目 | 引擎 | 時長 | 字/秒 | 均響 | 峰值 | 格式 |
|---|---|---|---|---|---|---|
| nv_L | legacy_tts | 8.72s | 2.18 | -18.5 dB | -1.0 dB | 44.1k 立體 |
| nv_28h | MiniMax 2.8 HD | 7.99s | 2.38 | -21.8 dB | -4.2 dB | 44.1k 立體 |
| nv_28t | MiniMax 2.8 Turbo | 9.61s | 1.98 | -23.0 dB | -4.2 dB | 44.1k 立體 |
| nv_26t | MiniMax 2.6 Turbo | 7.81s | 2.43 | -22.3 dB | -4.2 dB | 44.1k 立體 |
| nan_L | legacy_tts | 7.00s | 2.71 | -15.6 dB | -0.8 dB | **24k 單聲道** |
| nan_28h | MiniMax 2.8 HD | 6.97s | 2.72 | -19.7 dB | -4.2 dB | 44.1k 立體 |
| nan_28t | MiniMax 2.8 Turbo | 7.42s | 2.56 | -20.3 dB | -3.7 dB | 44.1k 立體 |
| nan_26t | MiniMax 2.6 Turbo | 6.97s | 2.72 | -20.3 dB | -4.2 dB | 44.1k 立體 |

字/秒＝19 ÷ 時長，含兩處停頓，故偏低；長稿之值會高於此。

### 播放器（對應上表，女聲四條）

<span style="display:inline-block;margin:0 10px 8px 0;font-size:13px;color:#888">nv_L</span><audio controls preload="none" style="width:150px;vertical-align:middle" src="https://cdn.jsdelivr.net/gh/tmnfjk6m-max/dreamina-llm-wiki@main/audio/nv_L.mp3"></audio>
<span style="display:inline-block;margin:0 10px 8px 0;font-size:13px;color:#888">nv_28h</span><audio controls preload="none" style="width:150px;vertical-align:middle" src="https://cdn.jsdelivr.net/gh/tmnfjk6m-max/dreamina-llm-wiki@main/audio/nv_28h.mp3"></audio>
<span style="display:inline-block;margin:0 10px 8px 0;font-size:13px;color:#888">nv_28t</span><audio controls preload="none" style="width:150px;vertical-align:middle" src="https://cdn.jsdelivr.net/gh/tmnfjk6m-max/dreamina-llm-wiki@main/audio/nv_28t.mp3"></audio>
<span style="display:inline-block;margin:0 10px 8px 0;font-size:13px;color:#888">nv_26t</span><audio controls preload="none" style="width:150px;vertical-align:middle" src="https://cdn.jsdelivr.net/gh/tmnfjk6m-max/dreamina-llm-wiki@main/audio/nv_26t.mp3"></audio>

### 播放器（對應上表，男聲四條）

<span style="display:inline-block;margin:0 10px 8px 0;font-size:13px;color:#888">nan_L</span><audio controls preload="none" style="width:150px;vertical-align:middle" src="https://cdn.jsdelivr.net/gh/tmnfjk6m-max/dreamina-llm-wiki@main/audio/nan_L.mp3"></audio>
<span style="display:inline-block;margin:0 10px 8px 0;font-size:13px;color:#888">nan_28h</span><audio controls preload="none" style="width:150px;vertical-align:middle" src="https://cdn.jsdelivr.net/gh/tmnfjk6m-max/dreamina-llm-wiki@main/audio/nan_28h.mp3"></audio>
<span style="display:inline-block;margin:0 10px 8px 0;font-size:13px;color:#888">nan_28t</span><audio controls preload="none" style="width:150px;vertical-align:middle" src="https://cdn.jsdelivr.net/gh/tmnfjk6m-max/dreamina-llm-wiki@main/audio/nan_28t.mp3"></audio>
<span style="display:inline-block;margin:0 10px 8px 0;font-size:13px;color:#888">nan_26t</span><audio controls preload="none" style="width:150px;vertical-align:middle" src="https://cdn.jsdelivr.net/gh/tmnfjk6m-max/dreamina-llm-wiki@main/audio/nan_26t.mp3"></audio>

> 若閱讀器不渲染 `<audio>`（如 GitHub 網頁版），改開 [在線試聽頁](https://tmnfjk6m-max.github.io/dreamina-llm-wiki/) 或取 CDN 直連下載。


## 三、五點判讀

1. **語速由引擎定，不由音色定**。女聲四檔自 7.81 至 9.61 秒，差 1.80 秒（一成七）。同稿同人，只換引擎，斷句節奏即變。配畫面者須逐檔試時長，不可套用。

2. **legacy 對男聲是硬傷**。女聲出 44.1k 立體，男聲卻出 24k 單聲道。同一引擎對不同音色配置不同，並非統一規格。男聲走 legacy，上片必露。

3. **響度差三至四分貝**。legacy 較響（女 -18.5、男 -15.6），MiniMax 四檔皆在 -20 上下。換引擎不重設增益，成片音量即忽大忽小。

4. **2.8 與 2.6 差不在節奏**。男聲 28h 與 26t 時長同至毫秒（6.97s），md5 卻不同，故差在音質聲紋，不在斷句。

5. **Turbo 之名指生成速度，非語速**。女聲 Turbo 反而最慢（9.61s，較 HD 多 1.62 秒）。以「Turbo 較快」估時長，必失準。

## 四、對口播的推論

- 主聲取 **2.8h**：格式統一、時長居中、音質穩。
- 急片可用 **28t**，但時長須放寬，勿照 28h 估。
- **男聲不用 legacy**（24k 單聲道）。
- 五字/秒之目標，此稿需 `atempo` 約 2.0 至 2.5，必失真。正解是改稿——短句密排、減停頓，再以 1.3 至 1.5 倍收尾。

## 五、局限

- **單稿、單次、各一條**，未做二次擇優，亦未盲聽多人評分；差異之量可信，聽感之優劣仍待人工。
- 文稿僅 19 字含停頓，語速不可外推至長稿。
- 未測 `seed_audio_v1`（omni-dubbing）、亦未測 2.6 HD。
- 樣本音檔未隨本倉發布（音色屬平台資產），僅發布量測數據；欲復現請依下節自跑。

## 六、復現

```bash
python3 scripts/tts_probe.py \
  --voice-id 7595862579407229467 --tag nv \
  --models legacy_tts,minimax_speech_2.8_hd,minimax_speech_2.8_turbo,minimax_speech_2.6_turbo \
  --text '這一步做錯，整條片就白拍。記住：先量唇寬，再開口。' \
  --out data/probe

python3 scripts/tts_probe.py \
  --voice-id 7595861814085161523 --tag nan \
  --models legacy_tts,minimax_speech_2.8_hd,minimax_speech_2.8_turbo,minimax_speech_2.6_turbo \
  --text '這一步做錯，整條片就白拍。記住：先量唇寬，再開口。' \
  --out data/probe
```

腳本會自行建畫布、逐條提交、等待、下載，並以 ffprobe 與 volumedetect 量測，輸出 `<tag>.tsv`。

## 七、後續待測

- 三十字長稿：驗長句斷氣、尾音收束、停頓是否自然。
- 二次擇優：同句生三條，看同一引擎的穩定性。
- `seed_audio_v1` 參考音頻：可否以自身錄音定音色。

## 八、試聽

八條音檔已隨倉發布，置 `audio/`，可直接播或下載：

- 在線試聽頁（GitHub Pages，含八個播放器）：<https://tmnfjk6m-max.github.io/dreamina-llm-wiki/>
- 音檔直連（jsDelivr CDN，換檔名即得各條）：<https://cdn.jsdelivr.net/gh/tmnfjk6m-max/dreamina-llm-wiki@main/audio/nv_L.mp3>
- 檔名：`nv_L`、`nv_28h`、`nv_28t`、`nv_26t`、`nan_L`、`nan_28h`、`nan_28t`、`nan_26t`

命名法：`nv_` 為女聲（甜妹），`nan_` 為男聲（台灣男生）；尾碼 `L` 為 legacy、`28h`／`28t` 為 2.8 HD／Turbo、`26t` 為 2.6 Turbo。

音檔由即夢依上列音色生成，僅作引擎對照研究；音色屬平台資產，不得抽取、轉售或宣稱自有。
