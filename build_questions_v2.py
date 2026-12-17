#!/usr/bin/env python3
"""Rebuild Lesson 20 questions directly from the GOLD book extracts.

Sources:
- ZAP Blue 1, Unit 02 (data/blue1/unit02) — structured items from the book
- ZAP Red 1, Unit 03 (data/red1/unit03) — structured items from the book
- 3800제 1권, ch01-u02 (GOLD questions.md, pp. 10-15) — sentences kept as printed
"""
import csv, html, json, os, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ZAP = Path(__file__).resolve().parents[2] / "MRJ-Zap-Grammar-Books" / "data"

def load_zap(rel):
    return json.loads((ZAP / rel).read_text(encoding="utf-8"))

def clean_html(s):
    s = re.sub(r"</?u>", "", s or "")
    return html.unescape(s).strip()

def item_from(book_file, label):
    d = load_zap(book_file)
    for it in d["items"]:
        if it.get("label") == label and not it.get("displayOnly"):
            return it
    raise KeyError(f"{book_file} {label}")

def mc_from(book_file, label, prompt=None):
    it = item_from(book_file, label)
    assert it["type"] == "mc", (book_file, label, it["type"])
    choices = [clean_html(c) for c in it["choices"]]
    accept = it.get("accept") or []
    ans = None
    for a in accept:
        if str(a).isdigit():
            idx = int(a) - 1
            if 0 <= idx < len(choices):
                ans = choices[idx]
                break
    if ans is None:
        for a in accept:
            a = clean_html(a)
            for c in choices:
                if c.lower() == a.lower() or c.endswith(". " + a.lower()):
                    ans = c
                    break
    assert ans in choices, (book_file, label, choices, accept, ans)
    return {
        "prompt": prompt if prompt is not None else clean_html(it["promptEn"]),
        "options": choices,
        "answer": ans,
        "source": f"{it.get('bookTitle','ZAP')} · {it.get('unitTitle','')} · {book_file.split('/')[0].upper()} {book_file.split('/')[1]} · {it.get('title','')} · {label}",
    }

def fill_from(book_file, label, prompt=None, answer=None):
    it = item_from(book_file, label)
    acc = it.get("accept") or []
    if answer is None:
        # accept may be 'word' or 'word|meaning' / variants
        raw = acc[0]
        answer = raw.split("|")[0]
    return {
        "prompt": prompt if prompt is not None else clean_html(it["promptEn"]),
        "answer": answer,
        "source": f"{it.get('bookTitle','ZAP')} · {it.get('unitTitle','')} · {book_file.split('/')[0].upper()} {book_file.split('/')[1]} · {it.get('title','')} · {label}",
    }

def gold3800(prompt, answer, page, item):
    return {"prompt": prompt, "answer": answer,
            "source": f"초등영문법 3800제 1권 · ch01-u02 명사의 복수형 · p{page} · {item}"}

def mk_mc(qid, day, num, section, prompt, options, answer, source):
    return {"id": qid, "day": day, "section": section, "number": num, "type": "mc",
            "prompt": prompt.replace("______", "____"), "options": options, "answer": answer, "rule": "plural nouns", "source": source}

def mk_fill(qid, day, num, section, prompt, answer, source):
    return {"id": qid, "day": day, "section": section, "number": num, "type": "fill",
            "prompt": prompt.replace("______", "____"), "answer": answer, "rule": "plural nouns", "source": source}

def mk_write(qid, day, num, section, prompt, answer, source):
    return {"id": qid, "day": day, "section": section, "number": num, "type": "write",
            "prompt": prompt.replace("______", "____"), "answer": answer, "rule": "plural nouns", "source": source}

BLUE = "blue1/unit02"
RED = "red1/unit03"

# ---------------- Day 1 · Walk · easiest: choose the correct plural ----------------
day1 = []
# Blue 1 Unit 02 Lesson 01 Run A2-A15: single word -> plural (book's exact 2 choices)
for i, lab in enumerate(["A2","A3","A4","A5","A6","A7","A8","A9","A10","A11","A12","A13","A14","A15"], 1):
    m = mc_from(f"{BLUE}/lesson01-run.json", lab)
    prompt = f"Which word is the correct plural of {m['prompt']}?"
    day1.append(mk_mc(f"u20-d1-q{i:02d}", 1, i, "Walk", prompt, m["options"], m["answer"], m["source"]))
# Blue 1 Unit 02 Lesson 01 Run B2-B6, B8: choose singular/plural for the sentence
for j, lab in enumerate(["B2","B3","B4","B5","B6","B8"], 15):
    m = mc_from(f"{BLUE}/lesson01-run.json", lab)
    day1.append(mk_mc(f"u20-d1-q{j:02d}", 1, j, "Walk", m["prompt"], m["options"], m["answer"], m["source"]))

# ---------------- Day 2 · Run · fill one word in a sentence ----------------
day2 = []
for i, lab in enumerate(["B2","B3","B4","B5","B6","B7","B8","B9","B10","B11","B12","B13","B14","B15"], 1):
    m = fill_from(f"{BLUE}/lesson01-fly.json", lab)
    day2.append(mk_fill(f"u20-d2-q{i:02d}", 2, i, "Run", m["prompt"], m["answer"], m["source"]))
g2 = [
    gold3800("It has snowed for three ____. (day)", "days", "10", "Practice 2 item 3"),
    gold3800("There are many ____ on the playground for a snowball fight. (child)", "children", "10", "Practice 2 item 4"),
    gold3800("Crunch, crunch, crunch. His ____ sank into the snow. (foot)", "feet", "10", "Practice 2 item 5"),
    gold3800("It is raining now! I have two ____ in the classroom! (umbrella)", "umbrellas", "10", "Practice 2 item 6"),
    gold3800("My ____ are wet! (sock)", "socks", "11", "Practice 2 item 8"),
    gold3800("I sleep for 10 ____ a day on weekends. It's heaven! (hour)", "hours", "11", "Practice 2 item 10"),
]
for k, g in enumerate(g2, 15):
    day2.append(mk_fill(f"u20-d2-q{k:02d}", 2, k, "Run", g["prompt"], g["answer"], g["source"]))

# ---------------- Day 3 · Jump · fix the wrong plural ----------------
day3 = []
fixes = ["A2","A3","A4","A5","A6","A7","A8","A9","A10","A11","A12","A13","A14","A15"]
for i, lab in enumerate(fixes, 1):
    it = item_from(f"{BLUE}/lesson01-fly.json", lab)
    text = clean_html(it["promptEn"])
    ans = (it.get("accept") or [""])[0].split("|")[0]
    prompt = f"Fix the noun: {text}"
    src = f"ZAP Blue 1 · Unit 02 셀 수 있는 명사 · Lesson 01 Fly · {lab}"
    day3.append(mk_fill(f"u20-d3-q{i:02d}", 3, i, "Jump", prompt, ans, src))
extra_fix = [
    ("We have twenty sheeps.", "sheep", "A2"),
    ("I need new jean.", "jeans", "A3"),
    ("I wear pant.", "pants", "A4"),
    ("Give me the scissor.", "scissors", "A5"),
    ("I see five mans.", "men", "A6"),
    ("They have ten gooses.", "geese", "A7"),
]
for k, (sent, ans, lab) in enumerate(extra_fix, 15):
    prompt = f"Fix the noun: {sent}"
    src = f"ZAP Blue 1 · Unit 02 셀 수 있는 명사 · Lesson 02 Fly · {lab}"
    day3.append(mk_fill(f"u20-d3-q{k:02d}", 3, k, "Jump", prompt, ans, src))

# ---------------- Day 4 · Fly · harder choose (review + irregular) ----------------
day4 = []
review_prompts = {
    "2": "Which word is a plural noun?",
    "3": "Which singular–plural pair is wrong?",
    "4": "Which singular–plural pair is wrong?",
    "5": "Which singular–plural pair is wrong?",
    "6": "I need two tomatos.",
    "7": "We have five puppy.",
    "8": "They have ten gooses.",
    "9": "They have two ( childs / children ).",
    "10": "We need ten ( dishs / dishes ).",
    "11": "I need ( scissor / scissors ).",
    "12": "We have ten ( deer / deers ).",
}
n = 0
for lab in ["2","3","4","5","6","7","8","9","10","11","12"]:
    n += 1
    m = mc_from(f"{BLUE}/review-02.json", lab, prompt=review_prompts[lab])
    source = f"ZAP Blue 1 · Unit 02 셀 수 있는 명사 · Review 02 · {lab}"
    day4.append(mk_mc(f"u20-d4-q{n:02d}", 4, n, "Fly", m["prompt"], m["options"], m["answer"], source))
for lab in ["B2","B3","B4","B5","B6","B7","B8","B9","B10"]:
    n += 1
    m = mc_from(f"{BLUE}/lesson02-run.json", lab)
    day4.append(mk_mc(f"u20-d4-q{n:02d}", 4, n, "Fly", m["prompt"], m["options"], m["answer"], m["source"]))

# ---------------- Day 5 · Write · full sentence from 3800제 1권 Practice 3 ----------------
p3 = [
    ("너는 사슴 한 마리를 보니? (deer)", "Do you see a deer?", "p13", "Practice 3 item 1"),
    ("그들은 쌍둥이야. (twin)", "They are twins.", "p13", "Practice 3 item 2"),
    ("나는 동물원에서 늑대 두 마리를 본다. (wolf)", "I see two wolves at the zoo.", "p13", "Practice 3 item 3"),
    ("그것들은 여우 두 마리지, 늑대들이 아니야. (fox, wolf)", "They are two foxes, not wolves.", "p13", "Practice 3 item 4"),
    ("으악! 나 쥐 세 마리 봤어! (mouse)", "I saw three mice!", "p13", "Practice 3 item 5"),
    ("숲에 사슴 다섯 마리가 있어. (deer)", "There are five deer in the forest.", "p13", "Practice 3 item 6"),
    ("나는 시골에서 많은 나비들을 본다. (butterfly)", "I see many butterflies in the countryside.", "p14", "Practice 3 item 7"),
    ("저기 아기 두 명 좀 봐! (baby)", "Look at the two babies!", "p14", "Practice 3 item 8"),
    ("공원에서 아이들이 뛴다. (child)", "Children run in the park.", "p14", "Practice 3 item 9"),
    ("우리 집에는 세 명의 여자가 있는데, 나의 엄마, 언니, 그리고 나다. (woman)", "There are three women in my house; my mother, my older sister and me.", "p14", "Practice 3 item 10"),
    ("너를 위한 선물 하나가 있어. (present)", "I have a present for you.", "p14", "Practice 3 item 11"),
    ("그것은 진짜 짧은 다리를 가졌어! (leg)", "It has really short legs!", "p14", "Practice 3 item 12"),
    ("냉장고에 오렌지 하나가 있어. (orange)", "There is an orange in the refrigerator.", "14", "Practice 3 item 13"),
    ("눈을 감아 봐. (eye)", "Close your eyes.", "15", "Practice 3 item 14"),
    ("내 발가락들이 느껴지지 않아. (toe)", "I don't feel my toes.", "15", "Practice 3 item 15"),
    ("나 결국 고양이 한 마리 생겼어! (cat)", "I finally got a cat!", "15", "Practice 3 item 16"),
    ("그게 내 바지 위에 오줌 쌌어. (pant)", "It peed on my pants.", "15", "Practice 3 item 17"),
    ("저는 바지 한 벌과 신발 두 켤레가 필요해요. (pant, shoe)", "I need a pair of pants and two pairs of shoes.", "15", "Practice 3 item 18"),
    ("캡틴 아메리카와 아이언 맨은 내가 가장 좋아하는 영웅들이야! (hero)", "Captain America and Iron Man are my favorite heroes!", "15", "Practice 3 item 19"),
    ("나는 안경을 쓴다. (glass)", "I wear glasses.", "15", "Practice 3 item 20"),
]
day5 = []
for i, (prompt, ans, pg, item) in enumerate(p3, 1):
    day5.append(mk_write(f"u20-d5-q{i:02d}", 5, i, "Write", prompt, ans, f"초등영문법 3800제 1권 · ch01-u02 명사의 복수형 · p{pg} · {item}"))

# ---------------- Unit Test · 30 mixed, all from GOLD books ----------------
test = []
# Part A · 10 MC
test_mc = [
    ("Which word is NOT a countable noun?", ["box", "water", "bag", "day"], "water", "ZAP Blue 1 · Unit 02 · Review 02 · 1"),
]
for lab, prompt in [
    ("2", "Choose the correct plural of woman."),
    ("3", "Choose the correct plural of child."),
    ("4", "Choose the correct plural of mouse."),
    ("5", "Choose the correct plural of sheep."),
    ("6", "Choose the correct plural of foot."),
    ("7", "Choose the correct plural of ox."),
    ("8", "Choose the correct plural of goose."),
    ("9", "Choose the correct plural of tooth."),
    ("10", "Choose the correct plural of deer."),
]:
    # Red 1 Jump section B labels repeat 2..10 after B; pick exact section B item
    d = load_zap(f"{RED}/jump.json")
    # find matching label with choices containing known irregular words; select second occurrence
    matches = [it for it in d["items"] if it.get("label") == lab and not it.get("displayOnly")]
    # first 2..10 are section A (bird..eraser), second 2..10 are section B (woman..deer)
    it = matches[1]
    choices = [clean_html(c) for c in it["choices"]]
    ans = choices[int(it["accept"][0]) - 1]
    test_mc.append((prompt, choices, ans, f"ZAP Red 1 · Unit 03 명사 (2) · Grammar Jump · B{lab}"))
# add Blue1 Lesson02 Run B11 city/cities as 10th? We already have 10 (first + 9). Good.
for i, (prompt, opts, ans, src) in enumerate(test_mc, 1):
    test.append({"id": f"u20-test-q{i:02d}", "part": "A", "number": i, "type": "mc",
                 "prompt": prompt, "options": opts, "answer": ans, "rule": "plural nouns", "source": src})
# Part B · 10 fill
test_fill = []
for lab in ["B11","B12","B13","B14","B15"]:
    m = fill_from(f"{BLUE}/lesson02-fly.json", lab)
    test_fill.append((m["prompt"], m["answer"], m["source"]))
for lab, prompt, ans in [
    ("13", "They have two ____. (knife)", "knives"),
    ("14", "I have three ____. (goose)", "geese"),
    ("15", "We see two ____. (baby)", "babies"),
    ("16", "I wear ____. (glass)", "glasses"),
    ("17", "They have ten ____. (sheep)", "sheep"),
]:
    test_fill.append((prompt, ans, f"ZAP Blue 1 · Unit 02 · Review 02 · {lab}"))
for i, (prompt, ans, src) in enumerate(test_fill, 11):
    test.append({"id": f"u20-test-q{i:02d}", "part": "B", "number": i, "type": "fill",
                 "prompt": prompt.replace("______", "____"), "answer": ans, "rule": "plural nouns", "source": src})
# Part C · 10 write
test_write = [
    ("Dad ate ____ this morning. (apple)", "Dad ate an apple this morning.", "p10", "Practice 2 item 2"),
    ("Do you want me to lend you ____? (umbrella)", "Do you want me to lend you an umbrella?", "p10", "Practice 2 item 7"),
    ("There are seven ____ in a week. (day)", "There are seven days in a week.", "p11", "Practice 2 item 9"),
    ("Would you put these two ____ out? (box)", "Would you put these two boxes out?", "p11", "Practice 2 item 12"),
    ("Can you sweep the fallen ____ in the yard? (leaf)", "Can you sweep the fallen leaves in the yard?", "p11", "Practice 2 item 13"),
    ("Please tell me some fun ____. (story)", "Please tell me some fun stories.", "p11", "Practice 2 item 14"),
    ("Brush your ____ after eating chocolate! (tooth)", "Brush your teeth after eating chocolate!", "p12", "Practice 2 item 15"),
    ("All ____ must choose between two ____. (man, path)", "All men must choose between two paths.", "p12", "Practice 2 item 16"),
    ("____ are ____, not food. (fish, friend)", "Fish are friends, not food.", "p12", "Practice 2 item 17"),
    ("All our ____ can come true, if we have the courage to pursue them. (dream)", "All our dreams can come true, if we have the courage to pursue them.", "p12", "Practice 2 item 20"),
]
for i, (prompt, ans, pg, item) in enumerate(test_write, 21):
    test.append({"id": f"u20-test-q{i:02d}", "part": "C", "number": i, "type": "write",
                 "prompt": prompt, "answer": ans, "rule": "plural nouns", "source": f"초등영문법 3800제 1권 · ch01-u02 명사의 복수형 · p{pg} · {item}"})

# ---------------- Validate & save ----------------
assert len(day1)==20 and len(day2)==20 and len(day3)==20 and len(day4)==20 and len(day5)==20 and len(test)==30
allq = day1+day2+day3+day4+day5+test
ids = [q["id"] for q in allq]
assert len(ids)==len(set(ids)), "duplicate ids"
seen_prompts = set()
for q in allq:
    assert q["prompt"] and q["answer"], q
    if q["type"]=="mc":
        assert len(q["options"])>=2 and q["answer"] in q["options"], q
    key=(q["type"], q["prompt"].strip().lower(), q["answer"].strip().lower())
    assert key not in seen_prompts, ("duplicate", key)
    seen_prompts.add(key)

data = {
    "unit": 20,
    "title": "one cat / two cats",
    "subtitle": "Plural nouns: add -s, -es, or change the word",
    "lessonJob": "plural nouns (GOLD book unit: plural forms)",
    "days": {str(d): day for d, day in enumerate([day1,day2,day3,day4,day5],1)},
    "test": test,
    "weekdays": day1+day2+day3+day4+day5,
}
out = ROOT / "unit-20-questions.json"
out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

csvp = ROOT / "unit-20-question-bank.csv"
with csvp.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id","part","number","type","prompt","options","answer","rule","source"])
    for d in range(1,6):
        for q in data["days"][str(d)]:
            w.writerow([q["id"], f"Day {d} {q['section']}", q["number"], q["type"], q["prompt"],
                        " | ".join(q.get("options", [])), q["answer"], q["rule"], q.get("source","")])
    for q in test:
        w.writerow([q["id"], "Unit Test", q["number"], q["type"], q["prompt"],
                    " | ".join(q.get("options", [])), q["answer"], q["rule"], q.get("source","")])

print("Wrote", out, "and", csvp)
for d in range(1,6):
    qs=data["days"][str(d)]
    print(f"Day {d} {qs[0]['section']}: {len(qs)} | types", {t:sum(1 for q in qs if q['type']==t) for t in ['mc','fill','write']})
print("Test:", len(test), {t:sum(1 for q in test if q['type']==t) for t in ['mc','fill','write']})
