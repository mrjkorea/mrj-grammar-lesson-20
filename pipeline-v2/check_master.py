#!/usr/bin/env python3
"""Cheat-proof validator for MRJ Grammar Lesson Pipeline v2."""
import re, sys, os, json, glob, html
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]  # agent workspace
LESSONS_200 = ROOT / "work/grok-grammar-archive/grammar-lessons-handoff/docs/LESSONS_200.md"

BOOKS = ["3800-b1","3800-b2","3800-b3","3800-b4","3800-b5","3800-b6","3800-b7","3800-b8",
         "everybody","gateway","giu","zap-blue1","zap-blue2","zap-blue3","zap-blue4",
         "zap-green1","zap-green2","zap-green3","zap-green4","zap-red1","zap-red2"]
SPEC = {
 "L001": {"dir":"L001_be-am-are-is","title":"be = am, are, is","banned":[r"n't",r"\bnot\b",r"\?",r"\bwas\b",r"\bwere\b",r"\b(I'm|you're|he's|she's|it's|they're)\b",r"\bdo(es)?\b",r"\bdid\b",r"\bwill\b"]},
 "L020": {"dir":"L020_plural-s","title":"one cat / two cats","banned":[r"n't",r"\bnot\b",r"\?",r"\b-es\b",r"\b-ies\b",r"\bies\b",r"\b(buses|boxes|watches|dishes|babies|cities|children|men|women|feet|teeth|mice|leaves|knives|sheep|people|tomatoes|potatoes)\b",r"\b(am|is|are|was|were|have|has|like|likes|see|sees|eat|eats|go|goes|do|does)\b"]},
 "L036": {"dir":"L036_present-continuous","title":"I am eating","banned":[r"n't",r"\bnot\b",r"\?",r"\bwas\b",r"\bwere\b",r"\bwill\b",r"\bcan\b",r"\bdo(es)?\b",r"\bdid\b",r"\bdon't\b",r"\bdoesn't\b",r"\bI'm\b",r"\bI am not\b"]},
 "L076": {"dir":"L076_past-simple-regular","title":"walked, played","banned":[r"n't",r"\bnot\b",r"\?",r"\b(went|came|saw|did|ate|drank|had|made|said|got|took|gave|was|were|bought|met|wrote|ran|sang|swam)\b",r"\b(stopped|studied|cried|liked|arrived|danced|planned|hopped|dropped|carried|tried)\b",r"\b(want|wanted|need|needed)\b"]},
 "L086": {"dir":"L086_be-going-to","title":"be going to","banned":[r"n't",r"\bnot\b",r"\?",r"\bwill\b",r"\bwon't\b",r"\bshall\b",r"\bwas\b",r"\bwere\b",r"\b(I'm|you're|he's|she's|it's|they're)\b"]},
}
COMMON_BANNED = [r"today's job", r"\bsay\b", r"\bsays\b", r"\bsaying\b", r"(^|[\s(])-s\b", r"\bsubjunctive\b"]

def parse_sections(md):
    secs = {}; cur = None; buf = []
    for line in md.splitlines():
        m = re.match(r'^##\s+(.+?)\s*$', line)
        if m:
            if cur is not None: secs[cur] = "\n".join(buf).strip()
            cur = m.group(1); buf = []
        elif cur is not None:
            buf.append(line)
    if cur is not None: secs[cur] = "\n".join(buf).strip()
    return secs

def find_sec(secs, name):
    for k in secs:
        if k.lower().startswith(name.lower()): return secs[k]
    return None

def parse_table(text):
    rows = []
    for line in (text or "").splitlines():
        s = line.strip()
        if s.startswith('|') and s.endswith('|'):
            cells = [c.strip() for c in s.strip('|').split('|')]
            if all(re.fullmatch(r':?-{2,}:?', c) for c in cells): continue
            rows.append(cells)
    if not rows: return [], []
    header = rows[0]
    return header, rows[1:]

def header_fields(md):
    fields = {}
    for line in md.splitlines():
        if line.startswith('## '): break
        m = re.match(r'^\|\s*([a-z_]+)\s*\|\s*(.*?)\s*\|\s*$', line.strip())
        if m: fields[m.group(1)] = m.group(2).strip('` ')
    return fields

def locked_titles():
    d = {}
    txt = LESSONS_200.read_text(encoding='utf-8')
    for line in txt.splitlines():
        m = re.match(r'^(\d+)\.\s+\*\*(.+?)\*\*\s+—\s+(.+)$', line.strip())
        if m: d[f"L{int(m.group(1)):03d}"] = m.group(2).strip()
    return d

def check_lesson(lid, built=False):
    spec = SPEC[lid]; res = []
    def add(code, ok, msg=""):
        res.append((code, bool(ok), msg))
    d = BASE / "lessons" / spec["dir"]
    mp = d / "MASTER.md"
    if not mp.exists():
        add("A", False, f"{mp} missing"); return res
    md = mp.read_text(encoding='utf-8')
    fields = header_fields(md)
    secs = parse_sections(md)
    # A fields
    req_fields = ["lesson_id","number","title","pack","grammar_job","scope","do_not_teach","status"]
    missing = [f for f in req_fields if not fields.get(f)]
    add("A", not missing, "header fields" + (f" missing: {missing}" if missing else ""))
    req_secs = ["Rule in one line","Meaning and use","Form","Approved examples","Common mistakes","Slides","Explanation page copy","Picture slots","Translation slots","GOLD coverage","Provenance"]
    miss = [s for s in req_secs if find_sec(secs, s) is None or not find_sec(secs, s).strip()]
    add("A", not miss, "sections" + (f" missing/empty: {miss}" if miss else ""))
    if miss: return res
    # B locked lesson
    lt = locked_titles().get(lid,"")
    title = fields.get("title","")
    add("B", title == lt and fields.get("lesson_id") == lid, f"locked title '{lt}' vs master '{title}', id {fields.get('lesson_id')}")
    # tables
    fh, frows = parse_table(find_sec(secs,"Form"))
    eh, erows = parse_table(find_sec(secs,"Approved examples"))
    mh, mrows = parse_table(find_sec(secs,"Common mistakes"))
    sh, srows = parse_table(find_sec(secs,"Slides"))
    ph, prows = parse_table(find_sec(secs,"Provenance"))
    ch, crows = parse_table(find_sec(secs,"GOLD coverage"))
    # column checks
    def cols_ok(h, need):
        return len(h) >= len(need) and all(need[i].lower() in h[i].lower() for i in range(len(need)))
    add("A", cols_ok(fh,["Subject","Form","Example","source_ids"]), f"Form columns {fh}")
    add("A", cols_ok(eh,["#","Sentence","Fits because","source_ids"]), f"Examples columns {eh}")
    add("A", cols_ok(mh,["#","Wrong","Correct","Why","source_ids"]), f"Mistakes columns {mh}")
    add("A", cols_ok(sh,["n","slide_title","on_screen_text","voice_line"]), f"Slides columns {sh}")
    add("A", cols_ok(ph,["ID","Type","Source","Locator","What was taken","Accessed"]), f"Provenance columns {ph}")
    add("A", cols_ok(ch,["book","unit","PDF pages","what it adds","status"]), f"Coverage columns {ch}")
    # G counts
    ex = erows; mis = mrows; sl = srows
    add("G", 6 <= len(ex) <= 12, f"examples count {len(ex)} (need 6-12)")
    add("G", 2 <= len(mis) <= 3, f"mistakes count {len(mis)} (need 2-3)")
    add("G", 8 <= len(sl) <= 12, f"slides count {len(sl)} (need 8-12)")
    # slide 1 opener
    if sl:
        v1 = sl[0][3].strip()
        add("G", v1.lower().startswith("in this lesson, we're learning about"), f"slide 1 opener: {v1[:80]}")
    # student copy
    student = []
    for r in erows: student.append(("example", r[1]))
    for r in mrows: student.append(("mistake-correct", r[2]))
    for r in frows:
        if len(r)>=4: student.append(("form", r[1]+" "+r[2]))
    for r in sl:
        if len(r)>=4: student += [("slide_title",r[1]),("on_screen",r[2]),("voice",r[3])]
    all_student = " \n ".join(t for _,t in student)
    # G common copy locks
    bad = []
    for pat in COMMON_BANNED:
        if re.search(pat, all_student, re.I): bad.append(pat)
    add("G", not bad, "copy locks" + (f" violated: {bad}" if bad else ""))
    # C scope leakage
    leaks = []
    for tag, txt in student:
        for pat in spec["banned"]:
            m = re.search(pat, txt, re.I)
            if m: leaks.append((tag, txt[:60], pat, m.group(0)))
    add("C", not leaks, "scope" + (f" leaks: {leaks[:4]}" if leaks else ""))
    # D provenance ids
    def ids_in(cell):
        return [x.strip() for x in re.split(r'[,\s]+', cell or "") if x.strip()]
    prov = {}; prov_rows = {}
    for r in prows:
        if len(r) < 6: continue
        pid = r[0].strip()
        prov[pid] = r; prov_rows[pid] = r
        if pid in ids_in(r[4]): pass
    cited = set(); missing_ids = []
    for blk in (frows, erows, mrows):
        for r in blk:
            if not r: continue
            cell = r[-1]
            if not cell or cell.strip() in ("","-"):
                missing_ids.append((r[0] if r else "?", "empty")); continue
            for x in ids_in(cell):
                cited.add(x)
                if x not in prov: missing_ids.append((r[0] if r else "?", x))
    add("D", not missing_ids and bool(prov), "source_ids" + (f" problems: {missing_ids[:5]}" if missing_ids else ""))
    unused = [k for k in prov if k not in cited]
    add("D", not unused, "unused provenance rows" + (f": {unused}" if unused else ""))
    # E locator shape
    locbad = []
    for pid, r in prov.items():
        typ = r[1].upper(); src = r[2]; loc = r[3]; what = r[4]; acc = r[5]
        if not pid.startswith(("B","W","Y")): locbad.append((pid,"bad id"))
        if typ.startswith("GOLD") or typ == "BOOK":
            if not any(b in src+loc for b in BOOKS): locbad.append((pid,"no book id"))
            if not re.search(r'p\.\s*\d+|pp\.\s*\d+', loc): locbad.append((pid,"no PDF page"))
            if not re.search(r'(ch\d+-u\d+|unit-\d+|lesson-\d+|u\d{3}|u\d{3}_|[a-z]{2}\d{2,})', src+loc): locbad.append((pid,"no unit id"))
        elif typ.startswith("WEB"):
            if not re.search(r'https?://', loc): locbad.append((pid,"no URL"))
            if "2026-12-21" not in acc: locbad.append((pid,"no accessed date"))
        elif typ.startswith("YOUTUBE") or typ == "YT":
            if not re.search(r'https?://', loc): locbad.append((pid,"no URL"))
            if "2026-12-21" not in acc: locbad.append((pid,"no accessed date"))
            if "transcript" not in (loc+what).lower(): locbad.append((pid,"no transcript note"))
        else:
            locbad.append((pid,f"bad type {typ}"))
    add("E", not locbad, "locator shape" + (f": {locbad[:5]}" if locbad else ""))
    # F coverage all 21 books
    covbooks = [r[0].strip('` ') for r in crows if r]
    missing_cov = [b for b in BOOKS if b not in covbooks]
    add("F", not missing_cov, "GOLD coverage" + (f" missing: {missing_cov}" if missing_cov else ""))
    used = [r for r in crows if r and len(r)>=5 and "USED" in r[4].upper()]
    add("F", len(used) >= 1, f"USED books {len(used)}")
    # H evidence files for W/Y
    evbad = []
    for pid, r in prov.items():
        typ = r[1].upper(); loc = r[3]
        if typ.startswith("WEB") or typ.startswith("YOUTUBE") or typ == "YT":
            urls = re.findall(r'https?://[^\s)|]+', loc)
            found = False
            for f in glob.glob(str(BASE / "outside" / lid / "*.txt")):
                head = open(f,encoding='utf-8',errors='replace').read(2000)
                if any(u.rstrip('/') in head for u in urls): found = True; break
            if not found: evbad.append((pid, urls[:1]))
    add("H", not evbad, "evidence files" + (f" missing: {evbad}" if evbad else ""))
    # I built checks
    if built:
        ep = d / "explanation.html"; sj = d / "slideshow/slides.js"
        ok = ep.exists() and sj.exists()
        voices = [r[3].strip() for r in sl if len(r)>=4]
        if ok:
            ep_txt = html.unescape(ep.read_text(encoding='utf-8'))
            sj_txt = sj.read_text(encoding='utf-8')
            miss_v = [v for v in voices if v not in ep_txt]
            add("I", not miss_v, "explanation.html contains all voice lines" + (f" missing {len(miss_v)}" if miss_v else ""))
            miss_j = []
            for v in voices:
                if v not in sj_txt and v.replace("'", "\\u0027") not in sj_txt: miss_j.append(v)
            # parse slides.js JSON
            try:
                raw = sj_txt.split("=",1)[1].strip().rstrip(';')
                data = json.loads(raw)
                en_txt = " ".join(s["title"].get("en","") + " " + s["text"].get("en","") for s in data.get("slides",[]))
                miss_j = [v for v in voices if v not in en_txt]
                ok_assets = True; amiss=[]
                for i,s in enumerate(data.get("slides",[]),1):
                    if not (d/"slideshow"/s["img"]).exists(): amiss.append(s["img"])
                    if not (d/"slideshow"/s["audio"].split("?")[0]).exists(): amiss.append(s["audio"])
                add("I", ok_assets and not amiss, "slides assets" + (f" missing {amiss[:4]}" if amiss else ""))
            except Exception as e:
                add("I", False, f"slides.js parse: {e}")
            add("I", not miss_j, "slides.js voice lines" + (f" missing {len(miss_j)}" if miss_j else ""))
        else:
            add("I", False, "built files missing")
    return res

def main():
    built = "--built" in sys.argv
    lids = sys.argv[1:] if len(sys.argv) > 1 else [a for a in sys.argv[1:] if a.startswith("L")]
    lids = [x for x in lids if x.startswith("L")] or list(SPEC)
    allok = True; report = []
    for lid in lids:
        res = check_lesson(lid, built)
        for code, ok, msg in res:
            report.append(f"{lid} [{code}] {'PASS' if ok else 'FAIL'} {msg}")
            if not ok: allok = False
    print("\n".join(report))
    print("\nOVERALL:", "PASS" if allok else "FAIL")
    return 0 if allok else 1

if __name__ == "__main__":
    sys.exit(main())
