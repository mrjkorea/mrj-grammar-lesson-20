# MRJ Grammar Lesson Pipeline — LOCKED v2 (21 Dec 2026, KST)

**Status:** Locked working pipeline, approved by Jay on 21 Dec 2026 (15:31 KST message) and executed in the 19:00 review-draft run.
**Scope:** slideshow + explanation page for every MRJ grammar lesson. **Comics are out** (Gemini makes them separately).
**One-line law:** No lesson page is built from memory. Every rule, form, example and mistake must point to a provenance row that was actually opened and read.

## Stage 0 — Preconditions (hard gates)

1. **Lesson identity:** take the lesson number, exact title and pack (A1/A2/B1/B2) from the locked list `docs/LESSONS_200.md` (200 lessons, locked 3 Oct 2026). Never invent a lesson or rename its job.
2. **One job per lesson:** one grammar job only. No second tense, polarity, question form or spelling topic smuggled in.
3. **Review draft label:** every example built under this pipeline is marked `REVIEW DRAFT — not yet approved` until Jay approves it.
4. **No comics, no game-show, no workbook, no questions** in this pipeline's build. Slideshow + explanation page only.

## Stage 1 — Scope lock (write before any reading)

Write these six fields into the master's header table:

| Field | What it must say |
|---|---|
| `lesson_id` | L + 3 digits, matching the locked list (e.g. L020) |
| `title` | exact locked title |
| `pack` | exact locked pack + level (e.g. Basic A1) |
| `grammar_job` | one sentence: tense/polarity/form and the exact function |
| `scope` | what students must learn and produce in this lesson, in plain words |
| `do_not_teach` | a comma list of near-neighbour grammar that must not appear in any example, slide, question or explanation |

Fail if `do_not_teach` is empty. Fail if any student-facing sentence breaks it.

## Stage 2 — GOLD book stack (all 21 books, not one book)

GOLD source of truth: Google Drive `My Drive/Hermes Memory/research/lessons/GOLD` (folder id `1Q532S1XmT5HWIXHQV5aV6dbe6AAlUwLg`). `books/` holds exactly **21 books**: `3800-b1`..`3800-b8`, `everybody`, `gateway`, `giu`, `zap-blue1`..`4`, `zap-green1`..`4`, `zap-red1`..`2`.

1. **Grep every book's `UNITS.md`** for the lesson job. A unit a stack menu skipped still counts.
2. **Read the kept `explain.md`** for every matching unit, and **look at the chart PNG(s)** that carry the rule/form table (plain image read; never a caption tool).
3. **Record for each book** in the master's `GOLD coverage — all 21 books` table: `book id | unit id | PDF pages | rule/use/form/examples taken | status`. Status is `USED` or `NO PAGE FOR THIS JOB` (with a short reason: only negative/question, only other tense, special plural, etc.).
4. **Page numbers:** cite the GOLD **PDF page** (the `pNNNN.png` chart number, 1-based). Add the printed page when visible (e.g. `PDF p.6 / printed p.10`). Never cite a page you did not open.
5. **Exact source row:** every book point used gets a provenance row with `book id`, `unit id`, `PDF page`, and `what was taken`. No "from the books" claims.
6. **Deduplicate:** keep what is clearest for children and what each book uniquely adds (a chart, a common-error note, a contrast, an example angle). Rewrite examples in our own words; never paste an exercise bank.
7. **Out-of-scope pages found in a matching unit** (negative, question, spelling side topic) stay out of the student copy and are named in `do_not_teach`.

## Stage 3 — Outside stack (ESL web pages + YouTube transcripts)

1. Use the mandatory search tool: `python3 ~/OpenBot/Shared/tools/search.py --query "..."` and `--fetch "<url>" --content`.
2. Per lesson: **at least one real ESL explanation page and at least one YouTube explanation video with its transcript actually read** (download captions with `yt-dlp`; extract the text and read it). Strong sources only: British Council LearnEnglish, BBC Bitesize / BBC Learning English, Perfect English Grammar, a clear ESL video lesson.
3. **Record for every outside source** in the provenance table: type (`WEB` / `YOUTUBE`), exact URL, title/site, date accessed (Asia/Seoul), and the **specific fact, example angle or wording warning taken**. For YouTube, give the video URL, title, and `TRANSCRIPT READ: yes`.
4. **Never copy publisher wording.** Outside sources are reference only: confirm the rule, compare how another teacher frames it, catch an error. All student sentences and explanations are original.
5. Save the fetched page text and transcript text under `outside/<lesson>/` so the next checker can re-open the exact evidence.
6. Fail if a URL or transcript row claims a read that has no saved evidence file or cannot be found in the text.

## Stage 4 — One English master file (single source of truth)

File: `lessons/L<NNN>_<slug>/MASTER.md`. Exact required sections, in this order:

1. `# Lesson <id> — <title>` + header strip `REVIEW DRAFT — not yet approved`
2. Header table: `lesson_id`, `number`, `title`, `pack`, `grammar_job`, `scope`, `do_not_teach`, `status`
3. `## Rule in one line` — one sentence a child can repeat.
4. `## Meaning and use` — 2-4 short lines: when/why we use it, in plain child English.
5. `## Form` — table `| Subject / pattern | Form | Example | source_ids |`. Full positive form set for the locked scope. Contractions only if the locked lesson owns them.
6. `## Approved examples` — table `| # | Sentence | Fits because | source_ids |`, **6 to 12 examples**, every word inside scope, every row supported by at least one provenance row.
7. `## Common mistakes` — table `| # | Wrong | Correct | Why | source_ids |`, **2 or 3 mistakes**, only mistakes a learner makes on this one job.
8. `## Slides` — table `| n | slide_title | on_screen_text | voice_line |`, **8 to 12 slides**, voice line = what the narrator says and the subtitle shows; slide 1 voice line must open `In this lesson, we're learning about ...`.
9. `## Explanation page copy` — `Same words as the audio slideshow.` then a short header rule box (`Rule in one line`, `Form` pattern) — the page itself is generated from sections 3, 5, 6, 7 and the Slides voice lines; no second hand-written copy.
10. `## Picture slots` — table `| slide | picture_brief |`, one per slide.
11. `## Translation slots` — state the 15-language layer codes: `en, ko, zh-Hans, ja, es, hi, de, vi, pt-BR, id, fr, ar, tr, it, pl`; English master text stays clean; translated titles/subtitles come only from the layer.
12. `## GOLD coverage — all 21 books` — table `| book | unit | PDF pages | what it adds | status |`, all 21 books, one row each.
13. `## Provenance` — table `| ID | Type | Source (book+unit / site / video) | Locator (PDF page / URL / transcript) | What was taken | Accessed |`. IDs `B1..Bn` (GOLD book), `W1..Wn` (web), `Y1..Yn` (YouTube). Every fact/example/mistake row cites IDs.

**Slide copy locks (Jay, Dec 2026):**

- Slide 1 opens `In this lesson, we're learning about ...` (no "today's job").
- Never tell students to "say" a line (avoid the word "say" in student copy).
- Say **"the letter s"**, never bare `-s` in student-facing copy.
- 8-12 slides, one job, one idea per slide, short on-screen text, warm clear voice line.
- Alternate **female / male** Fish Audio voices: odd slides female (POLO), even slides male (Dynamic Male Storyteller), model `s2.1-pro-free`.
- 15-language subtitles only via the existing textbook layer; English master text stays clean.

## Stage 5 — Build order (no skipping)

1. Master file (drafted by **Cursor Grok 4.7 High** from the source packs; `cursor_run.py --model grok-4.7-high --write`).
2. **Run `check_master.py`**. Every check must say PASS. A failed check stays FAILED and is reported as failed.
3. Explanation page (`explanation.html`) generated from the master.
4. Slideshow script + slides (`slideshow/`): 1470×754 slide pictures, player, audio `01..NN.mp3`, `slides.js` with 15-language titles/subtitles.
5. Review site: one link listing the five lessons with Explanation, Slideshow, Exact sources.
6. Upload pipeline doc, masters, source logs, pages and packages to Drive.
7. Verify every live URL returns HTTP 200 and every audio/image asset returns HTTP 200 before reporting.

**Who may do what:** Cursor Grok 4.7 drafts the five masters from the source packs; the builder generates HTML/slides/audio from the masters; the verifier re-opens sources and runs the validator. No one cites a page or transcript they did not read. No one edits student copy outside the master.

## Stage 6 — Cheat-proof quality gate

`check_master.py` must test and report PASS/FAIL for:

| Code | Check | Fail condition |
|---|---|---|
| A | Required fields | Any header field or required section missing/empty |
| B | Locked lesson | `lesson_id` + `title` match `LESSONS_200.md`; 5 lessons are 5 different grammar jobs |
| C | Scope leakage | Any banned pattern for that lesson appears in examples, mistakes (correct column), slide titles, on-screen text or voice lines |
| D | Provenance rows | Every `source_ids` cell is non-empty and every ID exists in the provenance table; every provenance row is cited at least once |
| E | Locator shape | Every B row has a book id in the 21-book set, a unit id, and a `PDF p.N`; every W/Y row has an `http(s)` URL + `2026-12-21` accessed date; every Y row says transcript read |
| F | GOLD coverage | All 21 books appear exactly once in the coverage table; at least one USED book |
| G | Copy locks | Slide 1 opens correctly; no "today's job", no `\bsay\b`, no bare `-s` in student-facing copy; slide count 8-12; examples 6-12; mistakes 2-3 |
| H | Evidence files | Every W/Y URL has a saved text file under `outside/<lesson>/` and its key quoted fact is findable there |
| I | Page ↔ master match | Generated `explanation.html` and `slideshow/slides.js` contain the master's voice lines verbatim (no drift); audio files exist for every slide; all images exist |

**Human-readable pass/fail checklist (must be reported as-is):**

- [ ] Scope locked with a non-empty do-not-teach list
- [ ] All 21 GOLD books searched and recorded (USED or NO PAGE with reason)
- [ ] Every used book point cites book + unit + PDF page actually read
- [ ] Every lesson has at least one web page and one YouTube transcript actually read, with dates
- [ ] No publisher wording copied; all examples original
- [ ] Every example/mistake inside locked scope (no unseen grammar)
- [ ] 6-12 examples, 2-3 mistakes
- [ ] Master is the only source; explanation page and slideshow match it verbatim
- [ ] Slide 1 opener correct; no "today's job"; no student "say" instruction; "the letter s" not bare -s
- [ ] 15-language layer applied; English master clean
- [ ] Audio on every slide, female/male alternation, files exist and play
- [ ] Comics untouched
- [ ] Every link and asset returns HTTP 200
- [ ] All items marked REVIEW DRAFT, not approved

## Source log template (copy into every master's Provenance table)

| ID | Type | Source (book+unit / site / video) | Locator (PDF page / URL / transcript) | What was taken | Accessed |
|---|---|---|---|---|---|
| B1 | GOLD | 3800-b1 ch05-u01 | PDF p.144–145 | am/is/are by subject; I am a genius; You are a star | 2026-12-21 |
| W1 | WEB | British Council LearnEnglish — Present simple: 'to be' | https://... | affirmative table I am / you are / he is; state meaning | 2026-12-21 |
| Y1 | YOUTUBE | Title — channel | https://youtube.com/watch?v=... | transcript read; examples I am Adam / he is a police officer | 2026-12-21 |

## File layout

```
work/grammar-pipeline-v2/
  LOCKED_PIPELINE.md, check_master.py
  source_packs/L001.md ... L086.md         # verified evidence handed to Cursor
  research/L001/...                        # copied GOLD explain.md + map.md
  outside/L001/...                         # fetched web text + YouTube transcript text
  lessons/L001_be-am-are-is/
    MASTER.md  SOURCE_LOG.md  explanation.html
    slideshow/ index.html player.js player.css slides.js img/ audio/
```
