#!/usr/bin/env python3
"""TTS 引擎對照實測：同稿、同音色、多引擎，逐條生成並量測。

用法：
  python3 scripts/tts_probe.py \
    --voice-id 7595862579407229467 --tag nv \
    --models legacy_tts,minimax_speech_2.8_hd,minimax_speech_2.8_turbo,minimax_speech_2.6_turbo \
    --text '這一步做錯，整條片就白拍。記住：先量唇寬，再開口。' \
    --out data/probe

輸出：<out>/<tag>_<engine>.mp3 與 <out>/<tag>.tsv（時長、採樣率、聲道、均響、峰值、字速）
"""
import argparse
import json
import os
import re
import subprocess

DC = os.environ.get(
    "DREAMINA_CLI",
    "/Users/chenhaowei/Library/Application Support/DoubaoWork/Default/"
    "connector_runtime/artifacts/dreamina-canvas",
)


def call(args):
    r = subprocess.run([DC] + args, capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        return {"ok": False, "raw": (r.stdout + r.stderr)[:300]}


def probe(path):
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=sample_rate,channels", "-show_entries", "format=duration",
         "-of", "json", path], capture_output=True, text=True)
    j = json.loads(p.stdout or "{}")
    st = (j.get("streams") or [{}])[0]
    dur = float((j.get("format") or {}).get("duration") or 0)
    v = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-map", "0:a",
         "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True)
    mean = re.search(r"mean_volume: ([\-\d.]+) dB", v.stderr)
    peak = re.search(r"max_volume: ([\-\d.]+) dB", v.stderr)
    return dict(duration=dur, sample_rate=int(st.get("sample_rate") or 0),
                channels=int(st.get("channels") or 0),
                mean_db=float(mean.group(1)) if mean else None,
                peak_db=float(peak.group(1)) if peak else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice-id", required=True)
    ap.add_argument("--tag", required=True, help="輸出名前綴，如 nv／nan")
    ap.add_argument("--models", required=True, help="逗號分隔的 canonical 模型 ID")
    ap.add_argument("--text", required=True)
    ap.add_argument("--out", default="data/probe")
    ap.add_argument("--project-id", default=None, help="省略則新建畫布")
    ap.add_argument("--keep-audio", action="store_true", help="保留 mp3（預設亦保留）")
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    pj = a.project_id
    if not pj:
        c = call(["canvas", "create", f"試音-{a.tag}", "--use",
                  "--non-interactive", "--format", "json"])
        pj = c["data"]["project"]["projectId"]
        print(f"canvas {pj}")

    rows = []
    for model in [m.strip() for m in a.models.split(",") if m.strip()]:
        eng = model.replace("minimax_speech_", "").replace("legacy_tts", "L").replace("_", "")
        name = f"{a.tag}_{eng}"
        d = call(["node", "create", "audio", "--project-id", pj, "--mode", "tts",
                  "--model", model, "--voice-id", a.voice_id, "--title", name,
                  "--prompt", a.text, "--run", "--non-interactive", "--yes",
                  "--credit-ceiling", "20", "--format", "json"])
        sid = (d.get("data", {}).get("submission") or {}).get("submitId")
        if not sid:
            print(f"submit failed {name}: {json.dumps(d, ensure_ascii=False)[:160]}")
            continue
        w = call(["operation", "wait", sid, "--project-id", pj, "--format", "json"])
        rid = None
        for x in (w.get("data", {}).get("resources") or []):
            rid = x.get("resourceId") or rid
        if not rid:
            print(f"wait failed {name}")
            continue
        path = os.path.join(a.out, name + ".mp3")
        call(["resource", "download", rid, "--project-id", pj,
              "--output", path, "--format", "json"])
        m = probe(path)
        chars = len(re.sub(r"[，。：、；！？\s]", "", a.text))
        m.update(model=model, tag=name, chars=chars,
                 cps=round(chars / m["duration"], 2) if m["duration"] else None)
        rows.append(m)
        print(f"done {name} {m['duration']:.2f}s {m['sample_rate']}Hz "
              f"{m['channels']}ch {m['mean_db']}dB {m['cps']}字/秒")

    tsv = os.path.join(a.out, f"{a.tag}.tsv")
    cols = ["tag", "model", "duration", "sample_rate", "channels", "mean_db", "peak_db", "chars", "cps"]
    with open(tsv, "w") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows:
            f.write("\t".join(str(r.get(c, "")) for c in cols) + "\n")
    print(f"tsv {tsv}")


if __name__ == "__main__":
    main()
