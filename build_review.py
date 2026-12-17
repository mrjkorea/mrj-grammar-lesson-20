#!/usr/bin/env python3
import json, html, pathlib, sys

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "review.html"

qdata = json.loads((ROOT / "unit-20-questions.json").read_text())
sdata = json.loads((ROOT / "slideshow/slides.en.json").read_text())

def esc(s):
    return html.escape(str(s), quote=True)

def render_question(item, idx=None):
    num = item.get("number", idx)
    typ = item.get("type", "")
    prompt = esc(item.get("prompt", ""))
    ans = esc(item.get("answer", ""))
    parts = [f'<div class="q"><div class="qnum">{esc(num)}</div><div class="qbody">']
    parts.append(f'<div class="qprompt">{prompt}</div>')
    if typ == "mc" and item.get("options"):
        parts.append('<div class="opts">')
        for opt in item["options"]:
            ok = (str(opt).strip().lower() == str(item.get("answer", "")).strip().lower())
            cls = "opt ok" if ok else "opt"
            mark = " ✓" if ok else ""
            parts.append(f'<span class="{cls}">{esc(opt)}{mark}</span>')
        parts.append("</div>")
    else:
        parts.append(f'<div class="ans"><span>Answer</span> {ans}</div>')
    parts.append("</div></div>")
    return "".join(parts)

slides_html = []
for i, s in enumerate(sdata["slides"], 1):
    audio = f"slideshow/audio/s{i:02d}.mp3"
    slides_html.append(f'''
      <article class="slide-card" id="slide-{i}">
        <div class="slide-top"><span class="pill">Slide {i} of {len(sdata["slides"])}</span><span class="slide-title">{esc(s.get("title", ""))}</span></div>
        <img src="slideshow/{esc(s["img"])}" alt="Slide {i}: {esc(s.get("title", ""))}" loading="lazy">
        <p class="slide-text">{esc(s.get("text", ""))}</p>
        <audio controls preload="none" src="{audio}">Your browser cannot play this audio.</audio>
      </article>''')

comic_html = []
comic_titles = ["One cat.", "Two cats.", "Three cats. Ten cats.", "Fifty cats!", "One dog.", "Zero cats."]
for i, t in enumerate(comic_titles, 1):
    comic_html.append(f'''
      <figure class="comic-page" id="comic-{i}">
        <img src="comic/web/comic-{i:02d}.webp?v=20261216v2" alt="Comic page {i}: {esc(t)}" loading="lazy">
        <figcaption>Page {i} · {esc(t)}</figcaption>
      </figure>''')

q_html = []
for d in ["1", "2", "3", "4", "5"]:
    items = qdata["days"][d]
    section = items[0].get("section", "") if items else ""
    cards = "".join(render_question(it, j) for j, it in enumerate(items, 1))
    q_html.append(f'''
      <section class="day-block" id="day-{d}">
        <h3>Day {d} <span>· {esc(section)} · {len(items)} questions</span></h3>
        <div class="qgrid">{cards}</div>
      </section>''')
test_items = qdata.get("test", [])
q_html.append(f'''
      <section class="day-block" id="unit-test">
        <h3>Unit Test <span>· {len(test_items)} questions</span></h3>
        <div class="qgrid">{"".join(render_question(it, j) for j, it in enumerate(test_items, 1))}</div>
      </section>''')

wb_html = []
for i in range(1, 18):
    wb_html.append(f'''
      <figure class="wb-page" id="wb-{i}">
        <img src="workbook/web/page-{i:02d}.webp" alt="Workbook page {i}" loading="lazy">
        <figcaption>Workbook page {i} of 17</figcaption>
      </figure>''')

html_doc = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lesson 20 review — one cat / two cats | MRJ Grammar</title>
<meta name="description" content="All-in-one scroll review of MRJ Grammar Lesson 20: one cat / two cats. Opener video, comic, audio slideshow, game show, questions and workbook.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400&family=Fraunces:opsz,wght@9..144,600;9..144,800&display=swap" rel="stylesheet">
<style>
:root {{
  --ink:#1d241f; --muted:#5e665f; --cream:#f7f1e5; --paper:#fffdf7; --line:#e4d9c7;
  --green:#1f5c3a; --green2:#2f7d52; --orange:#d95d1a; --amber:#fff3df;
}}
* {{ box-sizing:border-box; }}
html {{ scroll-behavior:smooth; }}
body {{ margin:0; background:var(--cream); color:var(--ink); font-family:"Atkinson Hyperlegible",system-ui,-apple-system,"Segoe UI",sans-serif; line-height:1.55; }}
a {{ color:var(--green); }}
.wrap {{ width:min(1040px, calc(100% - 32px)); margin:0 auto; }}
header.top {{ background:linear-gradient(150deg,#214a35 0%,#173325 100%); color:#fff; padding:34px 0 26px; }}
header.top .eyebrow {{ letter-spacing:.14em; font-size:.78rem; text-transform:uppercase; opacity:.8; font-weight:700; }}
header.top h1 {{ font-family:"Fraunces",Georgia,serif; font-weight:800; font-size:clamp(2.1rem,5vw,3.4rem); margin:.15em 0 .05em; line-height:1.05; }}
header.top .sub {{ font-size:1.15rem; opacity:.95; margin:0; }}
.badges {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:18px; }}
.badge {{ background:rgba(255,255,255,.13); border:1px solid rgba(255,255,255,.25); padding:5px 12px; border-radius:999px; font-size:.88rem; }}
.badge.draft {{ background:#ffe7cf; color:#7c3208; border-color:#ffd3a8; font-weight:700; }}
.toc {{ position:sticky; top:0; z-index:10; background:rgba(247,241,229,.94); backdrop-filter:blur(8px); border-bottom:1px solid var(--line); }}
.toc .wrap {{ display:flex; flex-wrap:wrap; gap:6px 16px; padding:10px 0; font-size:.92rem; }}
.toc a {{ text-decoration:none; font-weight:700; color:var(--green); }}
.toc a:hover {{ text-decoration:underline; }}
main {{ padding:10px 0 60px; }}
section.part {{ padding:42px 0 10px; }}
.kicker {{ display:inline-block; font-size:.78rem; letter-spacing:.13em; text-transform:uppercase; font-weight:800; color:var(--orange); margin-bottom:6px; }}
h2 {{ font-family:"Fraunces",Georgia,serif; font-weight:800; font-size:clamp(1.7rem,3.4vw,2.35rem); line-height:1.12; margin:0 0 10px; }}
h3 {{ font-family:"Fraunces",Georgia,serif; font-size:1.35rem; margin:28px 0 12px; color:var(--green); }}
.lead {{ font-size:1.06rem; color:var(--muted); max-width:760px; margin:0 0 20px; }}
.video-card {{ background:#fff; border:1px solid var(--line); border-radius:18px; padding:12px; box-shadow:0 8px 24px rgba(50,40,20,.08); }}
.video-card video {{ width:100%; display:block; border-radius:12px; background:#000; aspect-ratio:16/9; }}
.video-note {{ padding:10px 6px 4px; color:var(--muted); font-size:.92rem; }}
.comic-list {{ display:flex; flex-direction:column; align-items:center; gap:28px; margin-top:12px; }}
.comic-page {{ margin:0; width:min(620px,100%); }}
.comic-page img {{ width:100%; display:block; border-radius:16px; box-shadow:0 8px 26px rgba(40,30,10,.15); }}
.comic-page figcaption {{ text-align:center; margin-top:8px; color:var(--muted); font-size:.92rem; }}
.slides {{ display:flex; flex-direction:column; gap:24px; margin-top:8px; }}
.slide-card {{ background:var(--paper); border:1px solid var(--line); border-radius:18px; padding:16px; box-shadow:0 6px 18px rgba(50,40,20,.06); }}
.slide-top {{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:10px; }}
.pill {{ background:#e5f2e9; color:var(--green); font-weight:700; font-size:.82rem; padding:3px 10px; border-radius:999px; }}
.slide-title {{ font-weight:700; font-size:1.05rem; }}
.slide-card img {{ width:100%; display:block; border-radius:10px; border:1px solid var(--line); }}
.slide-text {{ font-size:1.08rem; margin:12px 0 10px; }}
.slide-card audio {{ width:100%; max-width:520px; }}
.qgrid {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:12px; }}
.q {{ background:var(--paper); border:1px solid var(--line); border-radius:14px; padding:12px 14px; display:flex; gap:10px; }}
.qnum {{ font-weight:800; color:var(--orange); min-width:24px; }}
.qprompt {{ font-weight:700; font-size:1.04rem; }}
.opts {{ display:flex; flex-wrap:wrap; gap:6px; margin-top:8px; }}
.opt {{ border:1px solid var(--line); background:#fff; border-radius:8px; padding:3px 10px; font-size:.95rem; }}
.opt.ok {{ background:#dff4e5; border-color:#83c99b; color:#13522d; font-weight:700; }}
.ans {{ margin-top:8px; font-size:.95rem; color:#13522d; background:#e9f7ed; border:1px solid #bfe3c9; border-radius:8px; padding:4px 10px; display:inline-block; }}
.ans span {{ font-size:.72rem; letter-spacing:.08em; text-transform:uppercase; font-weight:800; margin-right:6px; opacity:.7; }}
.wb-list {{ display:flex; flex-direction:column; align-items:center; gap:24px; margin-top:12px; }}
.wb-page {{ margin:0; width:min(820px,100%); }}
.wb-page img {{ width:100%; display:block; border-radius:10px; border:1px solid var(--line); box-shadow:0 6px 18px rgba(50,40,20,.08); }}
.wb-page figcaption {{ text-align:center; margin-top:6px; color:var(--muted); font-size:.88rem; }}
.callout {{ background:var(--amber); border:1px solid #f1d3a4; border-radius:14px; padding:14px 18px; margin:18px 0; font-size:.98rem; }}
footer.foot {{ border-top:1px solid var(--line); padding:24px 0 50px; color:var(--muted); font-size:.92rem; }}
@media (max-width: 760px) {{ .qgrid {{ grid-template-columns:1fr; }} section.part {{ padding-top:32px; }} }}
</style>
</head>
<body>
<header class="top">
  <div class="wrap">
    <div class="eyebrow">MRJ Grammar · Lesson 20 · All-in-one scroll review</div>
    <h1>one cat / two cats</h1>
    <p class="sub">Add <strong>-s</strong> for more than one.</p>
    <div class="badges">
      <span class="badge draft">Review draft · not yet approved</span>
      <span class="badge">15s real-life opener</span>
      <span class="badge">6-page comic</span>
      <span class="badge">12-slide audio slideshow</span>
      <span class="badge">4:37 game show</span>
      <span class="badge">100 questions + 30-question test</span>
      <span class="badge">17-page workbook</span>
    </div>
  </div>
</header>
<nav class="toc" aria-label="Lesson 20 review contents">
  <div class="wrap">
    <a href="#opener">1 Opener video</a>
    <a href="#comic">2 Comic</a>
    <a href="#slideshow">3 Audio slideshow</a>
    <a href="#game-show">4 Game show</a>
    <a href="#questions">5 Questions</a>
    <a href="#workbook">6 Workbook</a>
  </div>
</nav>
<main class="wrap">
  <section class="part" id="opener">
    <div class="kicker">1 · First, watch</div>
    <h2>Real-life opener</h2>
    <p class="lead">15-second Google Flow draft with the grammar line spoken clearly: “Two cats drive a car.” English subtitle added in the edit.</p>
    <div class="video-card">
      <video controls playsinline preload="metadata" poster="video/opener-poster.jpg">
        <source src="video/lesson20-opener-flow-v1.mp4" type="video/mp4">
        Your browser cannot play the video.
      </video>
      <div class="video-note">Draft opener v1 · 15.04 s · 1280×720 · 24 fps · sound on · 60 Flow credits</div>
    </div>
  </section>

  <section class="part" id="comic">
    <div class="kicker">2 · Comic</div>
    <h2>Fifty Cats and One Dog</h2>
    <p class="lead">One cat → two cats → three cats → ten cats → fifty cats → one dog → zero cats. All 6 pages are shown below in order.</p>
    <div class="comic-list">{"".join(comic_html)}
    </div>
  </section>

  <section class="part" id="slideshow">
    <div class="kicker">3 · Audio slideshow</div>
    <h2>The rule, one small step at a time</h2>
    <p class="lead">All 12 slides with the English master text and slide audio. Play each slide’s audio right here. The student player also carries the 15-language subtitle menu.</p>
    <div class="slides">{"".join(slides_html)}
    </div>
  </section>

  <section class="part" id="game-show">
    <div class="kicker">4 · Game show</div>
    <h2>Catchphrase: Shout the answer!</h2>
    <p class="lead">Watch-only show · 4 min 37 s · 8 questions · host, two contestants and audience. Reactions after every answer; no constant music bed.</p>
    <div class="video-card">
      <video controls playsinline preload="metadata" poster="game-show/show_poster.jpg">
        <source src="game-show/Lesson20_Catchphrase.mp4" type="video/mp4">
        Your browser cannot play the show video.
      </video>
      <div class="video-note">Game show · 4 min 37 s · watch-only</div>
    </div>
  </section>

  <section class="part" id="questions">
    <div class="kicker">5 · Questions</div>
    <h2>100 daily questions + 30-question Unit Test</h2>
    <p class="lead">Every question from the online app is shown below with its correct answer marked, so you can scroll the whole week at once.</p>
    {"".join(q_html)}
  </section>

  <section class="part" id="workbook">
    <div class="kicker">6 · Workbook</div>
    <h2>Workbook · 17 pages</h2>
    <p class="lead">Teacher and parent print copy. All pages are shown below in order.</p>
    <div class="wb-list">{"".join(wb_html)}
    </div>
  </section>
</main>
<footer class="foot">
  <div class="wrap"><strong>MRJ Grammar · Lesson 20 · one cat / two cats</strong> · all-in-one review draft, 18 Dec 2026. Not yet approved for the student rollout.</div>
</footer>
</body>
</html>
'''
OUT.write_text(html_doc, encoding="utf-8")
print("wrote", OUT, len(html_doc), "bytes")
