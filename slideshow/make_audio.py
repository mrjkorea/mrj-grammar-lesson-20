#!/usr/bin/env python3
"""Generate the 12 Lesson 20 slideshow voice tracks with alternating Fish voices."""
import json, os, subprocess, sys, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.path.join(BASE, "voice-lines.json"), encoding="utf-8"))

def key():
    return subprocess.check_output(["python3", os.path.expanduser("~/OpenBot/Shared/tools/creds.py"), "get", "fish-audio"], text=True).strip()

def tts(text, voice_id, out, model, speed):
    body = {"text": text, "reference_id": voice_id, "format": "mp3", "normalize": True,
            "prosody": {"speed": speed, "volume": 0, "normalize_loudness": True}}
    req = urllib.request.Request("https://api.fish.audio/v1/tts", data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + key(), "Content-Type": "application/json", "model": model}, method="POST")
    with urllib.request.urlopen(req, timeout=180) as r:
        data = r.read()
    if len(data) < 2000:
        raise SystemExit(f"short reply: {data[:200]}")
    with open(out, "wb") as f:
        f.write(data)
    return len(data)

def dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], text=True).strip())

def main():
    outdir = os.path.join(BASE, "audio")
    os.makedirs(outdir, exist_ok=True)
    only = set(int(x) for x in sys.argv[1:]) if len(sys.argv) > 1 else None
    for s in SPEC["slides"]:
        n = s["n"]
        if only and n not in only: continue
        v = SPEC["voices"][s["voice"]]
        out = os.path.join(outdir, f"s{n:02d}.mp3")
        size = tts(s["tts"], v["id"], out, SPEC["model"], SPEC["speed"])
        print(f"s{n:02d}.mp3 {size} bytes {dur(out):.2f}s voice={v['name']} ({s['voice']})")

if __name__ == "__main__":
    main()
