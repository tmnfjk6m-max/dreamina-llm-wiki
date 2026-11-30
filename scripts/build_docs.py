#!/usr/bin/env python3
"""由 data/ 下的实时目录生成文档：docs/02-模型目录.md、docs/03-音色簿.md 与 data/*.tsv。

不联网，只读 data/models.json 与 data/voices.json。
"""
import json
import os
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")

# 引擎短代号：同一音色在多个引擎下皆可调用，音色相同、语音细节微异
CODE = {
    "legacy_tts": "L",
    "minimax_speech_2.8_hd": "2.8h",
    "minimax_speech_2.8_turbo": "2.8t",
    "minimax_speech_2.6_hd": "2.6h",
    "minimax_speech_2.6_turbo": "2.6t",
    "seed_audio_v1": "SA",
}
ORDER = list(CODE)


def load(name):
    with open(os.path.join(DATA, name)) as f:
        return json.load(f)


def flag_brief(mode):
    """把一个 mode 的关键参数压成一行摘要。"""
    parts = []
    for fl in mode.get("flags", []):
        flag = fl.get("flag", "")
        if fl.get("required"):
            mark = ""
        else:
            mark = "?"
        if fl.get("values"):
            vals = fl["values"]
            shown = "/".join(vals[:6]) + ("…" if len(vals) > 6 else "")
            parts.append(f"`{flag}`{mark}={shown}")
        elif fl.get("maxLength"):
            parts.append(f"`{flag}`{mark}≤{fl['maxLength']}字")
        elif fl.get("flag") == "--duration":
            parts.append("`--duration`秒")
    refs = mode.get("references") or {}
    if refs.get("max"):
        parts.append(f"参考素材≤{refs['max']}")
    if mode.get("vipRequired"):
        parts.append("**会员**")
    return "；".join(parts) if parts else "—"


def model_section(title, items, note=""):
    lines = [f"## {title}", ""]
    if note:
        lines += [note, ""]
    lines += ["| 模型 | canonical ID | 模式 | 關鍵參數 |", "|---|---|---|---|"]
    for m in items:
        modes = m.get("modes", [])
        for md in modes:
            alias = ", ".join(m.get("aliases", []) or []) or "—"
            lines.append(
                f"| {m['displayName']} | `{m['model']}`<br>别名：{alias} | "
                f"{md.get('name')}{'/' + md['scenario'] if md.get('scenario') else ''} | "
                f"{flag_brief(md)} |"
            )
    lines.append("")
    return "\n".join(lines)


def build_models_doc(models, meta):
    total = sum(len(v) for v in models.values())
    head = [
        "# 模型目錄（即夢 CLI 實時抓取）",
        "",
        f"抓取時間：{meta['fetchedAt']}　｜　共 {total} 個模型"
        f"（圖 {len(models.get('image', []))}／視頻 {len(models.get('video', []))}／音頻 {len(models.get('audio', []))}）",
        "",
        "> canonical ID 是命令真正要傳的值；別名僅供口頭溝通。"
        "參數摘要中未標 `?` 者為必填，`?` 者為可選。",
        "",
    ]
    body = []
    body.append(model_section("圖像模型", models.get("image", [])))
    body.append(model_section("視頻模型", models.get("video", []),
                              "視頻模型多需先給參考圖或首尾幀，模式名即其素材關係。"))
    body.append(model_section("音頻模型", models.get("audio", []),
                              "`tts` 為語音合成，`music` 為音樂生成；`omni-dubbing` 可帶參考音頻定音色，`text-reading` 為純朗讀。"))
    body.append("## 選型要點\n\n"
                "- 圖像：默認 Seedream 5.5（2K）；求快用 Flash，求細節用 Pro。\n"
                "- 視頻：Seedance 2.5 為口播主力；需精確首尾構圖者用 first-last-frame 類模型。\n"
                "- 音頻：`legacy_tts` 限 300 字，長稿改用 MiniMax 2.8（上限 10000 字）。\n")
    with open(os.path.join(DOCS, "02-模型目錄.md"), "w") as f:
        f.write("\n".join(head) + "\n" + "\n".join(body))


def dedup_voices(voices):
    rows, seen = [], set()
    for k in ORDER:
        for v in voices.get(k, []):
            vid = v.get("voiceId")
            if not vid or vid in seen:
                continue
            seen.add(vid)
            t = v.get("tags") or {}
            rows.append(dict(
                id=vid, name=v.get("voiceName", ""), gender=t.get("gender", "—"),
                age=t.get("age", "—"), lang=t.get("language", "—"),
                acc=t.get("accent", "—"),
                engines=",".join(CODE[m] for m in ORDER if any(
                    x.get("voiceId") == vid for x in voices.get(m, []))),
            ))
    # 補上僅見於較後引擎、但 ORDER 未涵蓋的情況
    for k, arr in voices.items():
        if k in ORDER:
            continue
        for v in arr:
            vid = v.get("voiceId")
            if not vid or vid in seen:
                continue
            seen.add(vid)
            t = v.get("tags") or {}
            rows.append(dict(id=vid, name=v.get("voiceName", ""), gender=t.get("gender", "—"),
                             age=t.get("age", "—"), lang=t.get("language", "—"),
                             acc=t.get("accent", "—"), engines=k))
    return rows


def voice_table(rows):
    out = ["| # | 音色 | voiceId | 性 | 齡 | 語言 | 口音標籤 | 引擎 |",
           "|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        out.append(f"| {i} | {r['name']} | `{r['id']}` | {r['gender']} | {r['age']} | "
                   f"{r['lang']} | {r['acc']} | {r['engines']} |")
    return "\n".join(out)


def build_voice_doc(voices, meta):
    rows = dedup_voices(voices)
    tw = [r for r in rows if "台湾" in r["name"] or r["lang"] == "中文方言"]
    ad = [r for r in rows if r["acc"] == "广告口播"]
    nar = [r for r in rows if r["acc"] == "适合旁白"]
    ip = [r for r in rows if r["acc"] == "知名 IP"]
    head = [
        "# 音色簿",
        "",
        f"抓取時間：{meta['fetchedAt']}　｜　去重後 {len(rows)} 條音色",
        "",
        "引擎代號：`L`＝legacy_tts、`2.8h`／`2.8t`＝MiniMax Speech 2.8 HD／Turbo、"
        "`2.6h`／`2.6t`＝2.6 HD／Turbo、`SA`＝Seed Audio 1.0。",
        "",
        "同一 `voiceId` 多數可在數個引擎調用，音色不變、語感與音質微異；"
        "換引擎不必換 ID。",
        "",
        "## 一、台灣腔與方言（口播優先試）",
        "",
        voice_table(tw),
        "",
        "## 二、廣告口播標籤",
        "",
        voice_table(ad),
        "",
        "## 三、適合旁白標籤",
        "",
        voice_table(nar),
        "",
        "## 四、知名 IP（涉形象授權，慎用）",
        "",
        voice_table(ip),
        "",
        "## 五、全量總表",
        "",
        voice_table(rows),
        "",
    ]
    with open(os.path.join(DOCS, "03-音色簿.md"), "w") as f:
        f.write("\n".join(head))

    with open(os.path.join(DATA, "voices.tsv"), "w") as f:
        f.write("音色\tvoiceId\t性別\t年齡\t語言\t口音標籤\t引擎\n")
        for r in rows:
            f.write(f"{r['name']}\t{r['id']}\t{r['gender']}\t{r['age']}\t"
                    f"{r['lang']}\t{r['acc']}\t{r['engines']}\n")
    with open(os.path.join(DATA, "voices-dedup.json"), "w") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    return rows


def build_model_tsv(models):
    with open(os.path.join(DATA, "models.tsv"), "w") as f:
        f.write("類型\t模型\tcanonical ID\t模式\t關鍵參數\n")
        for t, arr in models.items():
            for m in arr:
                for md in m.get("modes", []):
                    f.write(f"{t}\t{m['displayName']}\t{m['model']}\t"
                            f"{md.get('name')}\t{flag_brief(md)}\n")


def main():
    os.makedirs(DOCS, exist_ok=True)
    models = load("models.json")
    voices = load("voices.json")
    meta = load("meta.json")
    build_models_doc(models, meta)
    rows = build_voice_doc(voices, meta)
    build_model_tsv(models)
    print(f"docs built: models={sum(len(v) for v in models.values())}, voices={len(rows)}")


if __name__ == "__main__":
    main()
