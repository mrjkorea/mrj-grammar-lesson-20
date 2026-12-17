#!/usr/bin/env python3
"""Build slides.js for Unit 20: English source plus 15-language titles and subtitles.

Same player and translation worker as Essay Writer's how-to slideshow.
UI labels come from ui.json (copied from Essay Writer's translated player).
If translations.json already has the strings, no worker call is made.
"""
import json, os, sys, time, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = json.load(open(os.path.join(BASE, "slides.en.json"), encoding="utf-8"))
UI_SRC = json.load(open(os.path.join(BASE, "ui.json"), encoding="utf-8"))
TRANS_PATH = os.path.join(BASE, "translations.json")
URL = "https://essay-rewrite.canadianvegetarian.workers.dev/rewrite"
TOKEN = "mrj-essay-2026"
LANGS = ["en", "ko", "zh-Hans", "ja", "es", "hi", "de", "vi", "pt-BR", "id", "fr", "ar", "tr", "it", "pl"]
AUDIO_VER = "20261218v2"


def translate_chunk(lang, texts, tries=4):
    body = json.dumps({"kind": "translate", "lang": lang, "texts": texts}).encode()
    for t in range(tries):
        try:
            req = urllib.request.Request(URL, data=body, headers={
                "Content-Type": "application/json", "X-Essay-Token": TOKEN,
                "Origin": "https://mrjkorea.github.io",
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"})
            with urllib.request.urlopen(req, timeout=90) as r:
                out = json.loads(r.read().decode()).get("texts") or []
            if len(out) == len(texts):
                return out
            print("  bad count", lang, len(out), len(texts), file=sys.stderr)
        except Exception as e:
            print("  retry", lang, t + 1, e, file=sys.stderr)
            time.sleep(3 + 3 * t)
    return None


def translate(lang, texts):
    out = []
    for i in range(0, len(texts), 30):
        got = translate_chunk(lang, texts[i:i + 30])
        if not got:
            return None
        out.extend(got)
        time.sleep(1)
    return out


def main():
    strings = [SRC["title"]["en"]] + [s["title"] for s in SRC["slides"]] + [s["text"] for s in SRC["slides"]]
    cache = {}
    if os.path.exists(TRANS_PATH):
        try:
            loaded = json.load(open(TRANS_PATH, encoding="utf-8"))
            if isinstance(loaded, dict) and loaded.get("_en") == strings:
                cache = loaded
            else:
                print("script changed; rebuilding translations")
        except Exception:
            cache = {}
    cache["_en"] = strings

    for lang in LANGS:
        if lang == "en":
            cache[lang] = strings
            continue
        got = cache.get(lang)
        if not (isinstance(got, list) and len(got) == len(strings)):
            print("translate", lang, len(strings), "strings")
            got = translate(lang, strings)
            if not got:
                print("FAILED", lang, file=sys.stderr)
                sys.exit(1)
            cache[lang] = got
            json.dump(cache, open(TRANS_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        else:
            print("cached", lang)
        time.sleep(1)

    out = {"langs": LANGS, "ui": {}, "slides": []}
    n = len(SRC["slides"])
    for lang in LANGS:
        vals = cache[lang]
        ui = dict(UI_SRC.get(lang) or UI_SRC["en"])
        ui["howtoTitle"] = vals[0]
        out["ui"][lang] = ui
        for i, s in enumerate(SRC["slides"]):
            if len(out["slides"]) <= i:
                out["slides"].append({"img": s["img"], "audio": "audio/s%02d.mp3?v=%s" % (i + 1, AUDIO_VER),
                                      "title": {}, "text": {}})
            out["slides"][i]["title"][lang] = vals[1 + i]
            out["slides"][i]["text"][lang] = vals[1 + n + i]

    js = "window.GRAMMAR_UNIT20 = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n"
    with open(os.path.join(BASE, "slides.js"), "w", encoding="utf-8") as f:
        f.write(js)
    print("wrote slides.js", len(js), "bytes")


if __name__ == "__main__":
    main()
