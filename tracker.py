"""tracker.py - check and render the strategy tracker (research/strategy-tracker.md).

The tracker's data live in research/strategy_tracker.json. Every number there carries the results file, the line and the exact
text it was copied from. This script checks each one against the file before anything is written:

    found word for word on its stated line          -> ok
    found word for word on another line of the file -> ok, reported as MOVED (fix the line number when convenient)
    not found, or the value is not inside the quote -> FAILED; nothing is written

So a number cannot enter the tracker from memory: it has to be in a results file, word for word.

Run:  .venv/bin/python tracker.py          check only, print a summary
      .venv/bin/python tracker.py --save   check, then write research/strategy-tracker.md
      .venv/bin/python tracker.py --all    also check research/strategy_tracker_extracts.json, every row's extracted
                                           numbers (the source material for adding strategies)

To add a strategy to the owner's list: append an object to "mine" in the JSON (same fields as an entry, plus "added" and
"owner_words"), add a line to "changelog", then run with --save.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "research", "strategy_tracker.json")
EXTRACTS = os.path.join(ROOT, "research", "strategy_tracker_extracts.json")
OUT = os.path.join(ROOT, "research", "strategy-tracker.md")

_lines_cache = {}


def file_lines(rel):
    if rel not in _lines_cache:
        path = os.path.join(ROOT, rel)
        _lines_cache[rel] = open(path, encoding="utf-8", errors="replace").read().splitlines() if os.path.isfile(path) else None
    return _lines_cache[rel]


def check_number(n, where, problems, moved):
    """Return True if the number's quote is in its file and its value is in its quote."""
    lines = file_lines(n["file"])
    q, v = n.get("quote", ""), str(n.get("value", "")).strip()
    if lines is None:
        problems.append(f"{where}: no such file {n['file']}")
        return False
    if v and v not in q and v.lstrip("+") not in q:
        problems.append(f"{where}: value {v!r} is not inside its quote {q[:80]!r}")
        return False
    ln = n.get("line", 0)
    if 1 <= ln <= len(lines) and q in lines[ln - 1]:
        return True
    hit = next((i + 1 for i, l in enumerate(lines) if q in l), None)
    if hit:
        moved.append(f"{where}: {n['file']} line {ln} -> {hit}")
        return True
    problems.append(f"{where}: quote not found in {n['file']}: {q[:90]!r}")
    return False


def all_numbers(doc):
    for e in doc.get("mine", []) + doc["entries"] + doc.get("disagreements", []):
        for n in e.get("key", []):
            yield f"{e.get('id', '?')}/{n.get('id', '?')}", n
    for o in doc.get("others", []):
        if o.get("headline"):
            yield f"row {o['row']}", o["headline"]


def fill(template, entry):
    """Replace {id} with that key number's value, as written in its file."""
    vals = {n["id"]: n["value"] for n in entry.get("key", [])}

    def sub(m):
        if m.group(1) not in vals:
            raise KeyError(f"{entry.get('id')}: template asks for {m.group(1)!r}, which is not among its numbers")
        return vals[m.group(1)]
    return re.sub(r"\{(\w+)\}", sub, template or "")


def cell(text):
    return (text or "").replace("|", "\\|").replace("\n", " ")


def link(rel, line=None):
    target = os.path.relpath(os.path.join(ROOT, rel), os.path.dirname(OUT))
    label = f"{rel}:{line}" if line else rel
    return f"[{label}]({target.replace(' ', '%20')})"


def number_list(entry):
    out = []
    for n in entry.get("key", []):
        unit = f" {n['unit']}" if n.get("unit") else ""
        out.append(f"- {n['label']}: **{n['value']}**{unit} ({link(n['file'], n['line'])})")
    return out


def render(doc):
    entries = doc["entries"]
    by = lambda s: [e for e in entries if e["section"] == s]
    trade, evid, watch, killed = by("tradeable"), by("evidence"), by("watch"), by("killed")
    mine = doc.get("mine", [])
    L = []
    L.append(f"Is anything here proven with real money? NO: no live trade or live fill has been recorded. On paper, after cost, "
             f"{len(trade)} strategies you can still trade made money; each waits on one real-market check (section 2).")
    L += ["", f"# {doc['title']}", "",
          f"Updated {doc['updated']}. {doc['audit']} Terms are explained in plain words in GLOSSARY.md (project root).", ""]
    L += ["## How this document works", "",
          "- Every number here is copied from the project's own files: the results reports, research/roadmap.md and NOTES.md. "
          "research/strategy_tracker.json keeps, for each one, the file, the line and the exact text. tracker.py rebuilds this "
          "page and refuses to write it if any text is not in its file word for word.",
          "- Check: `.venv/bin/python tracker.py`. Check and rewrite this page: `.venv/bin/python tracker.py --save`.",
          "- To put a strategy on the real-market list, add it to section 1 with the date and the reason, "
          "re-run the check, and log the change in section 9.",
          "- Every row's full extraction (all numbers, each with its file, line and exact text) is in "
          "research/strategy_tracker_extracts.json, which is kept out of this public copy; `tracker.py --all` checks it when present.",
          "- \"t\" is the luck-wobble: how many times larger the average is than the swing luck alone would give. Above about 2 is "
          "rarely luck. \"After cost\" means after the discount broker's charges and the measured bid-ask spread.",
          "- This page shows what the project's data says. Which strategy to trade, and how much, is your decision; it is not advice "
          "from a licensed advisor.", ""]

    L += ["## 1. Your real-market list", ""]
    if not mine:
        L += ["Nothing chosen yet. Strategies from sections 2-5 are added here only by an explicit decision.", ""]
    else:
        L += ["One row is one strategy you chose for the real market.", "",
              "| strategy | added | your words | the one check before real money | status |", "|---|---|---|---|---|"]
        for m in mine:
            L.append(f"| {cell(m['title'])} | {m.get('added', '')} | {cell(m.get('owner_words', ''))} | "
                     f"{cell(fill(m.get('check', ''), m))} | {cell(m.get('status', ''))} |")
        L.append("")

    L += ["## 2. Paper passes you can still trade", "",
          "One row is one strategy that met its own pre-written pass mark on paper, after cost, on an instrument that still trades. "
          "Rupees are per lot unless a size is named.", "",
          "| # | strategy (rows) | paper result after cost | worst on record | the one check before real money | on your list? |",
          "|---|---|---|---|---|---|"]
    for e in trade:
        L.append(f"| {e['id']} | {cell(e['title'])} ({', '.join(e['rows'])}) | {cell(fill(e['result'], e))} | "
                 f"{cell(fill(e['worst'], e))} | {cell(fill(e['check'], e))} | {e.get('owner_choice', '')} |")
    L += ["", f"What this table says: {len(trade)} strategies made money after cost on paper and can still be placed today. "
          "None has a live trade yet; each is waiting on the check in its fifth column.", ""]
    for e in trade:
        L += [f"### {e['id']}. {e['title']}", "",
              f"- What you do: {e['what_you_do']}",
              f"- Instrument: {e['instrument']}",
              f"- Status: {e['status']}",
              f"- Size on the test capital: {fill(e['size'], e)}",
              f"- The one check before real money: {fill(e['check'], e)}",
              "- Numbers and their sources:"]
        L += ["  " + s for s in number_list(e)]
        L.append("")

    L += ["## 3. Real effect, but the instrument or slot is gone", "",
          "One row is a strategy that passed, or was measured, on an instrument or time slot that can no longer be traded. "
          "It is evidence for a live strategy, not a trade.", "",
          "| # | strategy (rows) | what it showed | why it cannot be traded | supports |", "|---|---|---|---|---|"]
    for e in evid:
        L.append(f"| {e['id']} | {cell(e['title'])} ({', '.join(e['rows'])}) | {cell(fill(e['result'], e))} | "
                 f"{cell(e['gone'])} | {cell(e['supports'])} |")
    L += ["", "What this table says: the premium behind T1 and T3 also showed up on other indices before their weekly options ended.", ""]
    for e in evid:
        L += [f"{e['id']} numbers:"] + number_list(e) + [""]

    L += ["## 4. Watch list: weaker, fading or biased", "",
          "One row is a strategy with a real result that is too weak, too recent or too biased to act on.", "",
          "| # | strategy (rows) | what it showed | why it is only on the watch list |", "|---|---|---|---|"]
    for e in watch:
        L.append(f"| {e['id']} | {cell(e['title'])} ({', '.join(e['rows'])}) | {cell(fill(e['result'], e))} | {cell(fill(e['why'], e))} |")
    L += ["", "What this table says: each of these needs fresh data, not a re-run of old data, before it can move up.", ""]
    for e in watch:
        L += [f"{e['id']} numbers:"] + number_list(e) + [""]

    L += ["## 5. Passed once, later killed", "",
          "One row is a strategy that passed a test and was then overturned by a stricter one. Kept here so it is not rediscovered.", "",
          "| # | strategy (rows) | what happened | why it was killed |", "|---|---|---|---|"]
    for e in killed:
        L.append(f"| {e['id']} | {cell(e['title'])} ({', '.join(e['rows'])}) | {cell(fill(e['result'], e))} | {cell(fill(e['why'], e))} |")
    L += [""]
    for e in killed:
        L += [f"{e['id']} numbers:"] + number_list(e) + [""]

    L += ["## 6. Disagreements between tests", ""]
    for d in doc.get("disagreements", []):
        L += [f"### {d['id']}. {d['title']}", "", fill(d["text"], d), ""] + number_list(d) + [""]

    L += ["## 7. Every other row, one line each", "",
          "One row is a test not placed in sections 2-5, with the first line of its results file or its first extracted number. "
          f"Rows in sections 2-5: {', '.join(sorted({r.split(' ')[0] for e in entries for r in e['rows']}, key=lambda s: (int(re.sub(r'[^0-9]', '', s)), s)))}.", ""]
    order = ["FAIL", "WITHDRAWN", "MEASUREMENT", "NOT-RUN", "NOT-A-STRATEGY", "PARTIAL", "PASS-CAVEATED", "PASS"]
    others = sorted(doc.get("others", []), key=lambda o: (order.index(o["verdict"]) if o["verdict"] in order else 99,
                                                          int(re.sub(r"[^0-9]", "", o["row"])), o["row"]))
    L += ["| row | test | verdict | headline from its file | source |", "|---|---|---|---|---|"]
    for o in others:
        h = o.get("headline") or {}
        text = h.get("quote", "")
        if h.get("label") not in (None, "headline") and h.get("value"):
            text = f"{h['label']}: {h['value']} {h.get('unit', '')}".strip()
        if len(text) > 220:
            text = text[:217] + "..."
        if o.get("next_step"):
            text += f" Waits on: {o['next_step'][:160]}"
        src = link(h["file"], h["line"]) if h else ""
        L.append(f"| {o['row']} | {cell(o['name'])} | {o['verdict']} | {cell(text)} | {src} |")
    counts = {}
    for o in others:
        counts[o["verdict"]] = counts.get(o["verdict"], 0) + 1
    L += ["", "What this table says: " + ", ".join(f"{v} {k}" for k, v in sorted(counts.items(), key=lambda kv: order.index(kv[0])
                                                                                     if kv[0] in order else 99)) + ".", ""]

    idx = doc.get("index", [])
    if idx:
        L += ["## 8. Every row at a glance", "",
              "One row is one test in research/roadmap.md, with the verdict its own grading gave and where it sits on this page "
              "(T, E, W and K entries are in sections 2-5).", "",
              "| row | test | verdict | on this page |", "|---|---|---|---|"]
        for x in idx:
            L.append(f"| {x['row']} | {cell(x['name'])} | {x['verdict']} | {x['where']} |")
        tally = {}
        for x in idx:
            tally[x["verdict"]] = tally.get(x["verdict"], 0) + 1
        L += ["", f"What this table says: {len(idx)} rows: " + ", ".join(f"{v} {k}" for k, v in sorted(tally.items(), key=lambda kv: -kv[1])) + ".", ""]
    L += ["## 9. Change log", "", "| date | change | your words |", "|---|---|---|"]
    for c in doc.get("changelog", []):
        L.append(f"| {c['date']} | {cell(c['change'])} | {cell(c.get('owner_words', ''))} |")
    L.append("")
    return "\n".join(L)


def main():
    doc = json.load(open(DATA, encoding="utf-8"))
    problems, moved, n = [], [], 0
    for where, num in all_numbers(doc):
        n += 1
        check_number(num, where, problems, moved)
    print(f"numbers checked: {n}; moved to another line: {len(moved)}; FAILED: {len(problems)}")
    if "--all" in sys.argv and os.path.isfile(EXTRACTS):
        ex = json.load(open(EXTRACTS, encoding="utf-8"))
        ep, em, en = [], [], 0
        for r in ex["rows"]:
            for i, num in enumerate(r.get("numbers", [])):
                en += 1
                check_number(num, f"extracts row {r['row']} #{i}", ep, em)
        print(f"extract numbers checked: {en}; moved to another line: {len(em)}; FAILED: {len(ep)}")
        for m in em[:20]:
            print("  MOVED ", m)
        for p in ep[:20]:
            print("  FAILED", p)
    for m in moved:
        print("  MOVED ", m)
    for p in problems:
        print("  FAILED", p)
    if problems:
        print("Nothing written: fix or remove the failed numbers first.")
        sys.exit(1)
    text = render(doc)
    if "--save" in sys.argv:
        open(OUT, "w", encoding="utf-8").write(text)
        print("wrote", os.path.relpath(OUT, ROOT))
    else:
        print(text.splitlines()[0])
        print("(check only; add --save to write research/strategy-tracker.md)")


if __name__ == "__main__":
    main()
