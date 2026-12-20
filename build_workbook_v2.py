#!/usr/bin/env python3
import html, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "unit-20-questions.json").read_text(encoding="utf-8"))
OUT = ROOT / "workbook.html"

def esc(s):
    return html.escape(str(s), quote=True)

def fmt_prompt(s):
    # show blanks as a clean underline span
    return esc(s).replace("____", '<span class="bl"></span>')

def mc_block(qs, cols=2):
    items = []
    for q in qs:
        opts = []
        for i, o in enumerate(q["options"]):
            opts.append(f'<span class="opt"><span class="let">{chr(65+i)}</span>{esc(o)}</span>')
        items.append(f'<div class="qitem"><div class="qline"><span class="num">{q["number"]}.</span><span class="prompt">{fmt_prompt(q["prompt"])}</span></div><div class="opts">{"".join(opts)}</div></div>')
    return f'<div class="{"two-col" if cols==2 else "one-col"}">{"".join(items)}</div>'

def fill_block(qs, cols=2, lines=1):
    items = []
    for q in qs:
        ans = '<div class="ansline">Answer <span class="line"></span></div>' if lines == 1 else '<div class="ansline">Answer <span class="line"></span></div>\n<div class="ansline"><span class="line"></span></div>'
        items.append(f'<div class="qitem"><div class="qline"><span class="num">{q["number"]}.</span><span class="prompt">{fmt_prompt(q["prompt"])}</span></div>{ans}</div>')
    return f'<div class="{"two-col" if cols==2 else "one-col"}">{"".join(items)}</div>'

def write_block(qs, lines=2):
    items = []
    for q in qs:
        rules = "".join('<div class="wline"></div>' for _ in range(lines))
        items.append(f'<div class="qitem write-item"><div class="qline"><span class="num">{q["number"]}.</span><span class="prompt">{fmt_prompt(q["prompt"])}</span></div><div class="wlines">{rules}</div></div>')
    return f'<div class="one-col">{"".join(items)}</div>'

def footer(text, page=None):
    pg = f'<span class="pg">{page}</span>' if page is not None else ''
    return f'<div class="page-foot"><span>{esc(text)}</span>{pg}</div>'

def head(eyebrow, title, score, instruction):
    return f'''<div class="page-head">
      <div><div class="eyebrow">{esc(eyebrow)}</div><h2>{title}</h2></div>
      <div class="score">{score}</div>
    </div>
    <p class="instruction">{instruction}</p>'''

pages = []
# 1 Cover
pages.append('''<section class="page cover">
  <div class="cover-top"><div class="series">MRJ GRAMMAR</div><div class="week">ONE WEEK · 5 DAYS · 100 QUESTIONS + UNIT TEST</div></div>
  <div class="cover-main">
    <div class="badge">20</div>
    <h1>one cat<br><span>two cats</span></h1>
    <p class="subtitle">Plural nouns · more than one</p>
    <div class="hero-line">Two <mark>cat<u>s</u></mark> drive a car.</div>
    <p class="cover-note">Regular plural -s only. Questions match the Lesson 20 slideshow and game show.</p>
  </div>
  <div class="cover-bottom">
    <div><b>PACK 1 · BASIC</b><br>Lesson 20 of 200</div>
    <div><b>Name</b> <span class="fillline"></span><br><b>Class</b> <span class="fillline"></span></div>
  </div>
  <div class="cover-strip"></div>
</section>''')

# 2 How to use
how = '''<section class="page">
  <div class="page-head"><div><div class="eyebrow">UNIT 20 · one cat / two cats</div><h2>How to use this week</h2></div><div class="score">Lesson map</div></div>
  <div class="how-grid">
    <div class="card"><h3>1 · Watch</h3><p>Watch the short video, read the comic and listen to the audio slideshow.</p></div>
    <div class="card"><h3>2 · Learn the rule</h3><p>One thing: <b>no s</b>. More than one: <b>add -s</b>.</p></div>
    <div class="card"><h3>3 · One page a day</h3><p>Day 1 Walk → Day 2 Run → Day 3 Jump → Day 4 Fly → Day 5 Write.</p></div>
    <div class="card"><h3>4 · Test</h3><p>After Day 5, do the 30-question Unit Test. The answer key is at the back.</p></div>
  </div>
  <div class="rule-box">
    <div class="rule-title">The rule: add -s for more than one</div>
    <div class="rule-row"><div class="rule-chip"><b>one cat</b> → two cat<b>s</b></div><div class="rule-chip"><b>one dog</b> → two dog<b>s</b></div><div class="rule-chip"><b>one book</b> → three book<b>s</b></div><div class="rule-chip"><b>one apple</b> → four apple<b>s</b></div></div>
    <p><b>One: no s. Two or more: add s.</b> The letter <b>s</b> at the end means more than one. Use only the words you learned in this lesson.</p>
  </div>
  <table class="week-table">
    <tr><th>Day</th><th>Section</th><th>Task</th><th>Questions</th><th>Score</th></tr>
    <tr><td>1</td><td>Walk</td><td>Choose the correct word</td><td>20</td><td>___ / 20</td></tr>
    <tr><td>2</td><td>Run</td><td>Fill in the missing word</td><td>20</td><td>___ / 20</td></tr>
    <tr><td>3</td><td>Jump</td><td>Find and fix the noun</td><td>20</td><td>___ / 20</td></tr>
    <tr><td>4</td><td>Fly</td><td>Choose the correct sentence</td><td>20</td><td>___ / 20</td></tr>
    <tr><td>5</td><td>Write</td><td>Write the whole sentence</td><td>20</td><td>___ / 20</td></tr>
    <tr><td>Test</td><td>Unit Test</td><td>Mixed review</td><td>30</td><td>___ / 30</td></tr>
  </table>
  <div class="tip"><b>Teacher / parent note:</b> Each day is one A4 worksheet. Print single-sided. The answer key starts on page 15.</div>
  ''' + footer("MRJ Grammar · Unit 20 · How to use this week", 2) + '</section>'
pages.append(how)

footer_base = "MRJ Grammar · Unit 20 · one cat / two cats"
# 3 Day 1
d1 = DATA["days"]["1"]
pages.append('<section class="page">' + head("UNIT 20 · one cat / two cats", "Day 1 · Walk", 'Score <span class="sc"></span> / 20', "Choose the correct word.") + mc_block(d1, cols=2) + footer(f"{footer_base} · Day 1", 3) + '</section>')
# 4 Day 2
d2 = DATA["days"]["2"]
pages.append('<section class="page">' + head("UNIT 20 · one cat / two cats", "Day 2 · Run", 'Score <span class="sc"></span> / 20', "Write the missing word. One word only.") + fill_block(d2, cols=2) + footer(f"{footer_base} · Day 2", 4) + '</section>')
# 5 Day 3
d3 = DATA["days"]["3"]
pages.append('<section class="page">' + head("UNIT 20 · one cat / two cats", "Day 3 · Jump", 'Score <span class="sc"></span> / 20', "Read the sentence. Fix the noun and write the correct form.") + fill_block(d3, cols=2) + footer(f"{footer_base} · Day 3", 5) + '</section>')
# 6-7 Day 4: 10 per page, single col
d4 = DATA["days"]["4"]
pages.append('<section class="page">' + head("UNIT 20 · one cat / two cats", "Day 4 · Fly <small>(1–10)</small>", 'Score <span class="sc"></span> / 20', "Choose the correct word or phrase.") + mc_block(d4[:10], cols=1) + footer(f"{footer_base} · Day 4 · page 1", 6) + '</section>')
pages.append('<section class="page">' + head("UNIT 20 · one cat / two cats", "Day 4 · Fly <small>(11–20)</small>", 'Score <span class="sc"></span> / 20', "Choose the correct word or phrase.") + mc_block(d4[10:], cols=1) + footer(f"{footer_base} · Day 4 · page 2", 7) + '</section>')
# 8-10 Day 5: 7/7/6, single col, 2 lines
d5 = DATA["days"]["5"]
for idx, (part, pg, num) in enumerate([(d5[:7], 8, "1–7"), (d5[7:14], 9, "8–14"), (d5[14:], 10, "15–20")], 1):
    pages.append('<section class="page day5-page">' + head("UNIT 20 · one cat / two cats", f"Day 5 · Write <small>({num})</small>", 'Score <span class="sc"></span> / 20', "Use the word in brackets. Write the whole sentence.") + write_block(part, lines=2) + footer(f"{footer_base} · Day 5 · page {idx}", pg) + '</section>')
# 11 Test Part A
t = DATA["test"]
tA = t[:10]; tB = t[10:20]; tC = t[20:]
pages.append('<section class="page">' + head("UNIT 20 · one cat / two cats", "Unit Test · Part A", 'Score <span class="sc"></span> / 30', "Choose the correct answer.") + mc_block(tA, cols=1) + footer(f"{footer_base} · Unit Test · page 1", 11) + '</section>')
# 12 Test Part B
pages.append('<section class="page">' + head("UNIT 20 · one cat / two cats", "Unit Test · Part B", 'Score <span class="sc"></span> / 30', "Write the missing word. One word only.") + fill_block(tB, cols=1) + footer(f"{footer_base} · Unit Test · page 2", 12) + '</section>')
# 13-14 Test Part C
pages.append('<section class="page">' + head("UNIT 20 · one cat / two cats", "Unit Test · Part C <small>(21–25)</small>", 'Score <span class="sc"></span> / 30', "Write the whole sentence.") + write_block(tC[:5], lines=3) + footer(f"{footer_base} · Unit Test · page 3", 13) + '</section>')
pages.append('<section class="page">' + head("UNIT 20 · one cat / two cats", "Unit Test · Part C <small>(26–30)</small>", 'Score <span class="sc"></span> / 30', "Write the whole sentence.") + write_block(tC[5:], lines=3) + footer(f"{footer_base} · Unit Test · page 4", 14) + '</section>')

def key_table(qs, cols=True):
    rows = []
    for q in qs:
        ans = q["answer"]
        if q["type"] == "mc":
            # show letter and word
            idx = q["options"].index(q["answer"])
            ans = f'{chr(65+idx)}. {q["answer"]}'
        rows.append(f'<tr><td>{q["number"]}</td><td>{esc(ans)}</td></tr>')
    return '<table class="key-table"><tbody>' + ''.join(rows) + '</tbody></table>'

# 15 Key Days 1-3
pages.append('''<section class="page key-page">''' + head("UNIT 20 · one cat / two cats", "Answer Key · Days 1–3", "Teacher / parent", "Days 1–3") + f'''
<div class="key-grid cols3">
  <div class="key-block"><h3>Day 1 · Walk</h3>{key_table(d1)}</div>
  <div class="key-block"><h3>Day 2 · Run</h3>{key_table(d2)}</div>
  <div class="key-block"><h3>Day 3 · Jump</h3>{key_table(d3)}</div>
</div>
''' + footer("MRJ Grammar · Unit 20 · Answer Key", 15) + '</section>')
# 16 Key Days 4-5
pages.append('''<section class="page key-page">''' + head("UNIT 20 · one cat / two cats", "Answer Key · Days 4–5", "Teacher / parent", "Days 4–5") + f'''
<div class="key-grid cols2">
  <div class="key-block"><h3>Day 4 · Fly</h3>{key_table(d4)}</div>
  <div class="key-block"><h3>Day 5 · Write</h3>{key_table(d5)}</div>
</div>
''' + footer("MRJ Grammar · Unit 20 · Answer Key", 16) + '</section>')
# 17 Key Test
pages.append('''<section class="page key-page">''' + head("UNIT 20 · one cat / two cats", "Answer Key · Unit Test", "30 points", "Unit Test") + f'''
<div class="key-grid cols2">
  <div class="key-block"><h3>Part A · Choose</h3>{key_table(tA)}</div>
  <div class="key-block"><h3>Part B · Fill in</h3>{key_table(tB)}</div>
</div>
<div class="key-block" style="margin-top:8mm"><h3>Part C · Write</h3>{key_table(tC)}</div>
<p class="note">Scoring: 1 point each. Test total 30. Suggested pass mark: 24/30. Retake below 20/30.</p>
''' + footer("MRJ Grammar · Unit 20 · Unit Test Key", 17) + '</section>')

CSS = r'''
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin:0; padding:0; background:#f2eee5; color:#1d1b17; font-family: Arial, "Apple SD Gothic Neo", "Noto Sans", sans-serif; }
.page { width:210mm; height:297mm; page-break-after:always; background:#fffdf8; padding:17mm 18mm 15mm; position:relative; overflow:hidden; }
.page:last-child { page-break-after:auto; }
.page-head { display:flex; justify-content:space-between; align-items:flex-start; border-bottom:2.4px solid #d95d1a; padding-bottom:8px; margin-bottom:12px; }
.eyebrow { font-size:8.5pt; letter-spacing:.11em; color:#a04a12; font-weight:700; text-transform:uppercase; }
h2 { font-family: Georgia, "Apple SD Gothic Neo", serif; font-size:21pt; margin:3px 0 0; line-height:1.1; color:#1f3c2d; }
h2 small { font-size:11pt; color:#7b6c57; font-weight:600; }
.score { font-size:9.5pt; border:1.8px solid #1f3c2d; padding:5px 11px; border-radius:999px; font-weight:700; white-space:nowrap; color:#1f3c2d; }
.score .sc { display:inline-block; width:26px; border-bottom:1.5px solid #1f3c2d; height:11px; margin:0 3px; }
.instruction { font-size:10.8pt; color:#6a5a47; margin:0 0 14px; }
.two-col { display:grid; grid-template-columns:1fr 1fr; column-gap:12mm; row-gap:26px; }
.one-col { display:flex; flex-direction:column; justify-content:space-between; height:202mm; }
.qitem { break-inside:avoid; margin-bottom:16px; }
.two-col .qitem { margin-bottom:0; }
.qline { font-size:12.7pt; line-height:1.5; font-weight:600; }
.num { display:inline-block; min-width:22px; color:#c25115; font-weight:800; }
.prompt { font-weight:600; }
.bl { display:inline-block; width:82px; border-bottom:1.6px solid #3b3228; height:13px; margin:0 4px; vertical-align:-1px; }
.opts { font-size:11.2pt; color:#2f2a23; margin:8px 0 0 22px; display:flex; flex-wrap:wrap; gap:6px 18px; }
.opt { display:inline-flex; align-items:center; gap:5px; }
.let { display:inline-block; width:17px; height:17px; line-height:15px; border:1.3px solid #6c5e4e; border-radius:50%; text-align:center; font-size:7.8pt; font-weight:700; color:#4b4033; }
.one-col .qitem { margin-bottom:0; }
.one-col .qline { font-size:13.2pt; }
.one-col .opts { font-size:11.8pt; gap:9px 26px; margin-top:10px; }
.ansline { font-size:10.2pt; color:#806f5b; margin:12px 0 0 22px; display:flex; align-items:flex-end; gap:7px; }
.ansline .line { display:block; flex:1; max-width:78mm; border-bottom:1.2px solid #b9ad9c; height:15px; }
.one-col .ansline .line { max-width:140mm; }
.write-item { margin-bottom:0; }
.wline { border-bottom:1.2px solid #c7bbaa; height:8mm; margin:3px 0 0 22px; }
.write-item .qline { font-size:12.2pt; }
.day5-page .wline { height:10.5mm; }
.page-foot { position:absolute; left:18mm; right:18mm; bottom:8mm; border-top:1px solid #d9cdbb; padding-top:4px; font-size:8.2pt; color:#8a7a65; display:flex; justify-content:space-between; }
.cover { background:linear-gradient(155deg,#fff8e8 0%,#ffe5b8 55%,#ffb765 100%); padding:20mm; display:flex; flex-direction:column; justify-content:space-between; }
.cover-top { display:flex; justify-content:space-between; align-items:center; font-weight:700; letter-spacing:.08em; font-size:9pt; color:#7c3f0b; }
.cover .series { font-weight:800; }
.badge { width:86px; height:86px; border-radius:50%; background:#d95d1a; color:#fff; display:flex; align-items:center; justify-content:center; font-size:38pt; font-weight:800; box-shadow:0 6px 0 #a84710; margin-top:12mm; }
.cover h1 { font-family:Georgia,serif; font-size:58pt; line-height:.98; margin:10mm 0 4mm; letter-spacing:-.03em; color:#1d241f; font-weight:700; }
.cover h1 span { color:#b34205; }
.subtitle { font-size:19pt; font-weight:700; margin:0 0 9mm; color:#493827; }
.hero-line { font-size:25pt; font-weight:800; background:#fff; display:inline-block; padding:14px 22px; border-radius:14px; box-shadow:0 8px 20px rgba(120,70,10,.14); width:max-content; color:#1d241f; }
.hero-line mark { background:#d7ffcf; color:#0c6b2f; padding:0 3px; border-radius:4px; }
.hero-line u { text-decoration-thickness:4px; text-underline-offset:5px; }
.cover-note { font-size:10.5pt; color:#5e4d38; margin-top:14mm; }
.cover-bottom { display:flex; justify-content:space-between; font-size:11pt; line-height:1.9; color:#2f2a23; }
.fillline { display:inline-block; width:52mm; border-bottom:1.5px solid #4b4033; height:12px; margin-left:4px; }
.cover-strip { height:14px; background:repeating-linear-gradient(90deg,#d95d1a 0 20px,#ffd08a 20px 40px,#2b8a57 40px 60px); border-radius:99px; margin-top:7mm; }
.how-grid { display:grid; grid-template-columns:1fr 1fr; gap:10px; margin:4mm 0 7mm; }
.card { border:1.5px solid #e0d4c2; background:#fff; border-radius:12px; padding:10px 13px; }
.card h3 { margin:0 0 4px; font-size:11.5pt; color:#a64712; }
.card p { margin:0; font-size:10pt; line-height:1.45; color:#463c30; }
.rule-box { background:#eef9ea; border:2px solid #a9d69d; border-radius:14px; padding:13px 16px; margin:6mm 0; }
.rule-title { font-size:9pt; letter-spacing:.1em; font-weight:700; color:#28713e; text-transform:uppercase; }
.rule-row { display:flex; flex-wrap:wrap; gap:9px; margin:9px 0; }
.rule-chip { background:#fff; border:1.4px solid #b9dfae; border-radius:99px; padding:7px 13px; font-size:11pt; color:#234a2e; }
.rule-box p { margin:4px 0 0; font-size:10.2pt; color:#344c38; line-height:1.45; }
.week-table { width:100%; border-collapse:collapse; margin-top:7mm; font-size:10pt; }
.week-table th { background:#233b2d; color:#fff; text-align:left; padding:7px 9px; }
.week-table td { padding:7px 9px; border-bottom:1px solid #ded3c2; }
.week-table tr:nth-child(even) td { background:#fff4e1; }
.tip { margin-top:8mm; font-size:9.6pt; background:#fff2df; border-left:5px solid #d95d1a; padding:10px 13px; color:#5a4630; line-height:1.45; }
.key-page { background:#fffdf8; }
.key-grid { display:block; }
.key-grid.cols3 { column-count:3; column-gap:7mm; }
.key-grid.cols2 { column-count:2; column-gap:10mm; }
.key-block { break-inside:avoid; margin-bottom:8mm; }
.key-block h3 { font-size:11pt; margin:0 0 5px; color:#a64712; border-bottom:1.4px solid #e4d6bf; padding-bottom:3px; }
.key-table { width:100%; border-collapse:collapse; font-size:9.7pt; break-inside:avoid; }
.key-table td { padding:4.8px 6px; border-bottom:1px solid #e7dccb; vertical-align:top; line-height:1.35; }
.key-table td:first-child { width:22px; font-weight:700; color:#a14408; }
.cols3 .key-table { font-size:9.1pt; }
.cols2 .key-table { font-size:9.7pt; }
.note { font-size:10pt; background:#fff0d4; border-left:5px solid #d95d1a; padding:10px 13px; color:#4e3a24; }
'''

doc = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Unit 20 — one cat / two cats — Workbook</title><style>{CSS}</style></head><body>{''.join(pages)}</body></html>'''
OUT.write_text(doc, encoding="utf-8")
print("wrote", OUT, len(doc), "bytes", "pages", len(pages))
