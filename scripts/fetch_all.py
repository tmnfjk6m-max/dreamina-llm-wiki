#!/usr/bin/env python3
"""抓取即梦（Dreamina）CLI 实时目录：模型、音色。

依赖已安装并已登录的 dreamina-canvas CLI。可用环境变量 DREAMINA_CLI 覆盖路径。
输出：data/models.json、data/voices.json、data/meta.json
"""
import json
import os
import subprocess
import sys
import concurrent.futures as cf
from datetime import datetime, timezone, timedelta

DC = os.environ.get(
    "DREAMINA_CLI",
    "/Users/chenhaowei/Library/Application Support/DoubaoWork/Default/"
    "connector_runtime/artifacts/dreamina-canvas",
)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
TYPES = ["image", "video", "audio"]
VOICE_TYPES = ["audio"]


def run(args):
    r = subprocess.run([DC] + args, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"CLI failed: {args}\n{r.stderr[:500]}")
    return json.loads(r.stdout)


def fetch_models():
    out = {}
    for t in TYPES:
        d = run(["model", "ls", "--type", t, "--format", "json"])
        items = d.get("data", {}).get("items", [])
        out[t] = items
    return out


def audio_models(models):
    """只取具备 tts 模式的音频模型，music 模型无音色目录。"""
    out = []
    for m in models.get("audio", []):
        modes = [x.get("name") for x in m.get("modes", [])]
        if m.get("model") and "tts" in modes:
            out.append(m["model"])
    return out


def fetch_voices_for(model):
    items, off = [], 0
    while True:
        d = run(["voice", "ls", "--model", model, "--offset", str(off),
                 "--count", "100", "--format", "json"])
        m = d.get("data", {}).get("models", {}).get(model, {})
        items += m.get("items", [])
        if not m.get("hasMore"):
            break
        off = m.get("nextOffset", off + 100)
    return model, items


def main():
    os.makedirs(DATA, exist_ok=True)
    models = fetch_models()
    with open(os.path.join(DATA, "models.json"), "w") as f:
        json.dump(models, f, ensure_ascii=False, indent=1)

    tts_models = [m for m in audio_models(models)]
    voices = {}
    with cf.ThreadPoolExecutor(max_workers=6) as ex:
        for model, items in ex.map(fetch_voices_for, tts_models):
            voices[model] = items
    with open(os.path.join(DATA, "voices.json"), "w") as f:
        json.dump(voices, f, ensure_ascii=False, indent=1)

    tz = timezone(timedelta(hours=8))
    meta = {
        "fetchedAt": datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S%z"),
        "cli": DC,
        "modelCounts": {t: len(v) for t, v in models.items()},
        "voiceCounts": {k: len(v) for k, v in voices.items()},
    }
    with open(os.path.join(DATA, "meta.json"), "w") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
