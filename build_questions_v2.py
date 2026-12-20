#!/usr/bin/env python3
"""Build the Lesson 20 draft question bank.

Jay correction, 20 Dec 2026:
Questions must cover ONLY the grammar actually taught in Lesson 20:
regular plural -s (one cat / two cats). No -es, no -ies, no special
plurals, and no grammar or sentence patterns not taught in the slideshow
and game show.

Every item uses only:
- the rule: one = no s, two or more = add s
- the slideshow / game show frame: "I see ..." and number + noun
- regular nouns whose plural is formed by simply adding the letter s
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# (singular, Korean noun, Korean counter, is_ss_word_in_lesson)
NOUNS = [
    ("cat", "고양이", "마리", True),
    ("dog", "강아지", "마리", True),
    ("book", "책", "권", True),
    ("pen", "펜", "개", True),
    ("bag", "가방", "개", True),
    ("apple", "사과", "개", True),
    ("shoe", "신발", "켤레", True),
    ("flower", "꽃", "송이", True),
    ("table", "탁자", "개", False),
    ("car", "자동차", "대", False),
    ("banana", "바나나", "개", False),
    ("friend", "친구", "명", False),
    ("student", "학생", "명", False),
    ("teacher", "선생님", "명", False),
    ("bird", "새", "마리", False),
    ("chair", "의자", "개", False),
    ("egg", "달걀", "개", False),
    ("cup", "컵", "개", False),
    ("hat", "모자", "개", False),
    ("bed", "침대", "개", False),
    ("door", "문", "개", False),
    ("window", "창문", "개", False),
    ("tree", "나무", "그루", False),
    ("star", "별", "개", False),
    ("ball", "공", "개", False),
    ("doll", "인형", "개", False),
    ("truck", "트럭", "대", False),
    ("train", "기차", "대", False),
    ("boat", "배", "척", False),
    ("plane", "비행기", "대", False),
    ("room", "방", "개", False),
    ("building", "건물", "동", False),
    ("piano", "피아노", "대", False),
    ("leg", "다리", "개", False),
    ("eye", "눈", "개", False),
    ("toe", "발가락", "개", False),
    ("umbrella", "우산", "개", False),
    ("sock", "양말", "켤레", False),
    ("toy", "장난감", "개", False),
    ("key", "열쇠", "개", False),
    ("boy", "소년", "명", False),
    ("monkey", "원숭이", "마리", False),
]

NUM_WORD = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}
NUM_KO = {1: "한", 2: "두", 3: "세", 4: "네", 5: "다섯"}

# Nouns safe for the Korean "I see ..." writing items (natural Korean counters).
WRITE_NOUNS = {n[0] for n in NOUNS if n[0] not in {"shoe", "sock"}}


def plural(sing):
    return sing + "s"


def form(sing, n):
    return sing if n == 1 else plural(sing)


def source_for(sing):
    for s, _ko, _c, in_lesson in NOUNS:
        if s == sing and in_lesson:
            return "Lesson 20 slideshow / game show · regular -s only"
    return "Lesson 20 regular -s word practice · slideshow rule"


def mk(qid, part, number, typ, prompt, answer, source, options=None, day=None, section=None):
    d = {
        "id": qid,
        "number": number,
        "type": typ,
        "prompt": prompt,
        "answer": answer,
        "rule": "regular plural -s",
        "source": source,
    }
    if day is not None:
        d["day"] = day
        d["section"] = section
    if options is not None:
        d["options"] = options
    return d


def korean_write_prompt(sing, n):
    # Use the correct object particle after the counter (을 after a final consonant, 를 after a vowel).
    for s, ko, counter, _ in NOUNS:
        if s == sing:
            particle = "을" if counter_ends_consonant(counter) else "를"
            return f"나는 {ko} {NUM_KO[n]} {counter}{particle} 본다. ({sing})"
    raise KeyError(sing)


def counter_ends_consonant(counter):
    last = ord(counter[-1]) - 0xAC00
    return (last % 28) != 0


# ---------------------------------------------------------------- Day 1
# 20 easy multiple-choice items: singular vs regular plural.
day1 = []
d1_nouns = [n[0] for n in NOUNS[:20]]
for i, sing in enumerate(d1_nouns[:10], 1):
    opts = [sing, plural(sing)]
    day1.append(mk(
        f"u20-d1-q{i:02d}", 1, i, "mc",
        f"More than one {sing}?", plural(sing),
        source_for(sing), options=opts, day=1, section="Walk",
    ))
for j, sing in enumerate(d1_nouns[10:], 11):
    n = [1, 2, 3, 4, 5][(j - 11) % 5]
    opts = [sing, plural(sing)]
    prompt = f"Choose: I see {NUM_WORD[n]} ____."
    day1.append(mk(
        f"u20-d1-q{j:02d}", 1, j, "mc",
        prompt, form(sing, n), source_for(sing), options=opts, day=1, section="Walk",
    ))

# ---------------------------------------------------------------- Day 2
# 20 fill items: number + noun in the taught "I see ..." frame.
day2 = []
d2 = [(n[0], [1, 2, 3, 4, 5][i % 5]) for i, n in enumerate(NOUNS[20:42])]
for i, (sing, n) in enumerate(d2[:20], 1):
    day2.append(mk(
        f"u20-d2-q{i:02d}", 2, i, "fill",
        f"I see {NUM_WORD[n]} ____. ({sing})", form(sing, n), source_for(sing),
        day=2, section="Run",
    ))

# ---------------------------------------------------------------- Day 3
# 20 fill items: fix the noun (missing s or extra s), using only taught frames.
day3 = []
fix_missing = [("cat", 2), ("dog", 3), ("book", 4), ("pen", 2), ("bag", 5),
               ("apple", 3), ("flower", 4), ("table", 2), ("car", 3), ("bird", 5)]
for i, (sing, n) in enumerate(fix_missing, 1):
    prompt = f"Fix the noun: I see {NUM_WORD[n]} {sing}."
    day3.append(mk(
        f"u20-d3-q{i:02d}", 3, i, "fill",
        prompt, form(sing, n), source_for(sing), day=3, section="Jump",
    ))
fix_extra = [("cat", 1), ("dog", 1), ("book", 1), ("pen", 1), ("bag", 1),
             ("apple", 1), ("flower", 1), ("table", 1), ("car", 1), ("bird", 1)]
for k, (sing, n) in enumerate(fix_extra, 11):
    prompt = f"Fix the noun: I see {NUM_WORD[n]} {plural(sing)}."
    day3.append(mk(
        f"u20-d3-q{k:02d}", 3, k, "fill",
        prompt, form(sing, n), source_for(sing), day=3, section="Jump",
    ))

# ---------------------------------------------------------------- Day 4
# 20 harder multiple-choice items: choose the correct sentence / the wrong one.
day4 = []
d4_correct = [("cat", 2), ("dog", 3), ("book", 4), ("pen", 2), ("bag", 5),
              ("apple", 3), ("flower", 4), ("table", 2), ("car", 3), ("bird", 1)]
for i, (sing, n) in enumerate(d4_correct, 1):
    good = f"I see {NUM_WORD[n]} {form(sing, n)}."
    if n == 1:
        bad1 = f"I see {NUM_WORD[n]} {plural(sing)}."
        bad2 = f"I see two {sing}."
    else:
        bad1 = f"I see {NUM_WORD[n]} {sing}."
        bad2 = f"I see one {plural(sing)}."
    opts = [bad1, good, bad2]
    # rotate correct option position so it is not always B
    opts = opts[(i % 3):] + opts[:(i % 3)]
    day4.append(mk(
        f"u20-d4-q{i:02d}", 4, i, "mc",
        "Which sentence is correct?", good, source_for(sing), options=opts,
        day=4, section="Fly",
    ))
d4_wrong = [("chair", 2), ("egg", 3), ("cup", 4), ("hat", 2), ("bed", 5),
            ("door", 3), ("window", 4), ("tree", 2), ("star", 3), ("ball", 1)]
for k, (sing, n) in enumerate(d4_wrong, 11):
    good = f"I see {NUM_WORD[n]} {form(sing, n)}."
    # "NOT correct" needs exactly one wrong option, so include a second
    # distinct correct sentence alongside the wrong one.
    n_other = 1 if n != 1 else 2
    good2 = f"I see {NUM_WORD[n_other]} {form(sing, n_other)}."
    if n == 1:
        wrong = f"I see {NUM_WORD[n]} {plural(sing)}."
    else:
        wrong = f"I see {NUM_WORD[n]} {sing}."
    opts = [good, wrong, good2]
    opts = opts[(k % 3):] + opts[:(k % 3)]
    day4.append(mk(
        f"u20-d4-q{k:02d}", 4, k, "mc",
        "Which sentence is NOT correct?", wrong, source_for(sing), options=opts,
        day=4, section="Fly",
    ))

# ---------------------------------------------------------------- Day 5
# 20 write items: Korean prompt -> plain English "I see ..." sentence.
day5 = []
d5_pairs = [
    ("cat", 2), ("dog", 3), ("book", 4), ("pen", 2), ("bag", 5),
    ("apple", 3), ("flower", 4), ("table", 2), ("car", 3), ("bird", 1),
    ("banana", 2), ("friend", 3), ("student", 4), ("teacher", 2), ("chair", 5),
    ("egg", 3), ("cup", 4), ("hat", 2), ("bed", 1), ("doll", 3),
]
for i, (sing, n) in enumerate(d5_pairs, 1):
    assert sing in WRITE_NOUNS, sing
    ans = f"I see {NUM_WORD[n]} {form(sing, n)}."
    day5.append(mk(
        f"u20-d5-q{i:02d}", 5, i, "write",
        korean_write_prompt(sing, n), ans, source_for(sing),
        day=5, section="Write",
    ))

# ---------------------------------------------------------------- Unit Test
test = []
# Part A: 10 MC
test_a = []
ta_words = [("truck", 2), ("train", 3), ("boat", 4), ("plane", 2), ("room", 5)]
for i, (sing, n) in enumerate(ta_words, 1):
    opts = [sing, plural(sing)]
    if i % 2:
        opts = [plural(sing), sing]
    test_a.append(mk(
        f"u20-test-q{i:02d}", "A", i, "mc",
        f"Choose the correct word: I see {NUM_WORD[n]} ____.", form(sing, n),
        source_for(sing), options=opts,
    ))
ta_sent = [("cat", 3), ("dog", 4), ("book", 2), ("pen", 5), ("bag", 1)]
for i, (sing, n) in enumerate(ta_sent, 6):
    good = f"I see {NUM_WORD[n]} {form(sing, n)}."
    if n == 1:
        bad1 = f"I see {NUM_WORD[n]} {plural(sing)}."
        bad2 = f"I see two {sing}."
    else:
        bad1 = f"I see {NUM_WORD[n]} {sing}."
        bad2 = f"I see one {plural(sing)}."
    opts = [good, bad1, bad2]
    opts = opts[(i % 3):] + opts[:(i % 3)]
    test_a.append(mk(
        f"u20-test-q{i:02d}", "A", i, "mc",
        "Which sentence is correct?", good, source_for(sing), options=opts,
    ))
test.extend(test_a)

# Part B: 10 fill
test_b = []
tb_pairs = [("building", 5), ("piano", 2), ("leg", 1), ("eye", 3), ("toe", 4),
            ("umbrella", 5), ("sock", 2), ("toy", 3), ("key", 4), ("monkey", 2)]
for i, (sing, n) in enumerate(tb_pairs, 11):
    test_b.append(mk(
        f"u20-test-q{i:02d}", "B", i, "fill",
        f"I see {NUM_WORD[n]} ____. ({sing})", form(sing, n), source_for(sing),
    ))
test.extend(test_b)

# Part C: 10 write (different nouns/numbers from Day 5)
test_c = []
tc_pairs = [("door", 2), ("window", 3), ("tree", 4), ("star", 2), ("ball", 5),
            ("truck", 3), ("train", 1), ("boat", 2), ("plane", 4), ("monkey", 3)]
for i, (sing, n) in enumerate(tc_pairs, 21):
    assert sing in WRITE_NOUNS, sing
    ans = f"I see {NUM_WORD[n]} {form(sing, n)}."
    test_c.append(mk(
        f"u20-test-q{i:02d}", "C", i, "write",
        korean_write_prompt(sing, n), ans, source_for(sing),
    ))
test.extend(test_c)

# ---------------------------------------------------------------- validate
assert len(day1) == 20 and len(day2) == 20 and len(day3) == 20 and len(day4) == 20 and len(day5) == 20 and len(test) == 30
allq = day1 + day2 + day3 + day4 + day5 + test
ids = [q["id"] for q in allq]
assert len(ids) == len(set(ids)), "duplicate ids"
seen = set()
for q in allq:
    assert q["prompt"] and q["answer"], q
    if q["type"] == "mc":
        assert len(q["options"]) >= 2 and q["answer"] in q["options"], q
        assert len(q["options"]) == len(set(q["options"])), ("duplicate option", q)
    key = (q["type"], q["prompt"].strip().lower(), q["answer"].strip().lower())
    assert key not in seen, ("duplicate", key)
    seen.add(key)

# Validate only regular -s forms: every plural answer in our items must be in our list.
allowed = {}
for sing, ko, counter, in_lesson in NOUNS:
    allowed[sing] = sing
    allowed[plural(sing)] = plural(sing)

FORBIDDEN_WORDS = {
    "buses", "boxes", "dishes", "glasses", "potatoes", "tomatoes", "heroes",
    "foxes", "benches", "cities", "countries", "babies", "puppies", "butterflies",
    "leaves", "knives", "wolves", "children", "men", "women", "mice", "geese",
    "feet", "teeth", "sheep", "deer", "fish", "jeans", "pants", "scissors",
    "axes", "stories", "paths", "dreams", "houses",
}

def words(s):
    return set(re.findall(r"[a-z]+", s.lower()))

for q in allq:
    blob = " ".join([q["prompt"], q["answer"]] + q.get("options", []))
    bad = words(blob) & FORBIDDEN_WORDS
    assert not bad, (q["id"], bad)
    # Every plural form appearing in an answer must be a regular +s plural in our list.
    ans_words = words(q["answer"])
    for w in ans_words:
        if w.endswith("s") and w not in allowed and w not in {"is", "see", "this"}:
            raise AssertionError((q["id"], "unexpected plural", w, q["answer"]))

# Sentence-choice validation: "Which sentence is correct?" must have exactly
# one correct option; "Which sentence is NOT correct?" must have exactly one
# wrong option (two correct options) so there is only one valid answer.
singular_forms = {n[0] for n in NOUNS}
plural_to_singular = {plural(n[0]): n[0] for n in NOUNS}
number_from_word = {v: k for k, v in NUM_WORD.items()}

def sentence_is_correct(sentence):
    m = re.fullmatch(r"I see (one|two|three|four|five) ([a-z]+)\.", sentence)
    if not m:
        return False
    n = number_from_word[m.group(1)]
    noun = m.group(2)
    if noun in singular_forms:
        return n == 1
    if noun in plural_to_singular:
        return n > 1
    return False

for q in allq:
    if q["type"] == "mc" and q["prompt"].startswith("Which sentence"):
        correct_count = sum(sentence_is_correct(o) for o in q["options"])
        if "NOT correct" in q["prompt"]:
            assert correct_count == 2, (q["id"], "NOT-correct item needs exactly one wrong option", q)
            assert not sentence_is_correct(q["answer"]), q
        else:
            assert correct_count == 1, (q["id"], "correct-sentence item needs exactly one correct option", q)
            assert sentence_is_correct(q["answer"]), q

data = {
    "unit": 20,
    "title": "one cat / two cats",
    "subtitle": "Regular plural -s: add -s for more than one",
    "lessonJob": "regular plural -s only (one cat / two cats)",
    "days": {str(d): day for d, day in enumerate([day1, day2, day3, day4, day5], 1)},
    "test": test,
    "weekdays": day1 + day2 + day3 + day4 + day5,
}

out = ROOT / "unit-20-questions.json"
out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

csvp = ROOT / "unit-20-question-bank.csv"
with csvp.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "part", "number", "type", "prompt", "options", "answer", "rule", "source"])
    for d in range(1, 6):
        for q in data["days"][str(d)]:
            w.writerow([q["id"], f"Day {d} {q['section']}", q["number"], q["type"], q["prompt"],
                        " | ".join(q.get("options", [])), q["answer"], q["rule"], q.get("source", "")])
    for q in test:
        w.writerow([q["id"], "Unit Test", q["number"], q["type"], q["prompt"],
                    " | ".join(q.get("options", [])), q["answer"], q["rule"], q.get("source", "")])

print("Wrote", out, "and", csvp)
for d in range(1, 6):
    qs = data["days"][str(d)]
    print(f"Day {d} {qs[0]['section']}: {len(qs)} | types", {t: sum(1 for q in qs if q["type"] == t) for t in ["mc", "fill", "write"]})
print("Test:", len(test), {t: sum(1 for q in test if q["type"] == t) for t in ["mc", "fill", "write"]})
