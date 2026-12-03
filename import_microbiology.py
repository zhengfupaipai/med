#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Import the 300-question medical microbiology set from a Word document.

Usage:
    python import_microbiology.py --dry-run
    python import_microbiology.py --apply

The Word document is expected to contain three sets ("第一套" ...), each with
100 single-choice questions, five options (A-E), and a "正确答案：X" line.
"""

import argparse
import json
import re
import shutil
from collections import Counter
from pathlib import Path

from docx import Document

BASE = Path(__file__).resolve().parent
DEFAULT_DOCX = BASE / "_micro_new.docx"
DATA_JS = BASE / "data.js"
BACKUP_JS = BASE / "_data_before_micro.js"

BANK_ID = "microbiology-300"
OLD_BANK_IDS = ("microbiology",)
BANK_NAME = "医学微生物学"
SET_NAMES = {1: "第一套", 2: "第二套", 3: "第三套"}
SET_RE = re.compile(r"^第([一二三])套")
QUESTION_RE = re.compile(r"^(\d+)\s*[.．、]\s*(.*)$")
OPTION_RE = re.compile(r"^([A-E])\s*[.．、]\s*(.*)$")
ANSWER_RE = re.compile(r"^(?:正确答案|答案)\s*[：:]\s*([A-Ea-e])\s*$")


def normalize(text):
    text = text.replace("\u3000", " ").replace("\xa0", " ")
    text = re.sub(r"[ \t\r\n]+", " ", text)
    return text.strip()


def parse_docx(path):
    doc = Document(str(path))
    paragraphs = [normalize(p.text) for p in doc.paragraphs if normalize(p.text)]
    if not paragraphs:
        raise SystemExit("document is empty")

    title = paragraphs[0]
    sets = []
    questions = []
    current = None
    current_set = None

    def finish_current():
        nonlocal current
        if current is None:
            return
        if current["answer"] is None:
            raise SystemExit("question %s has no answer" % current["source_line"])
        if len(current["options"]) != 5:
            raise SystemExit("question %s has %d options" % (
                current["source_line"], len(current["options"])))
        keys = [item[0] for item in current["options"]]
        if keys != list("ABCDE"):
            raise SystemExit("question %s options out of order: %s" % (
                current["source_line"], keys))
        questions.append(current)
        current = None

    for line_no, text in enumerate(paragraphs):
        if line_no == 0:
            continue
        set_match = SET_RE.match(text)
        if set_match:
            finish_current()
            current_set = {"一": 1, "二": 2, "三": 3}[set_match.group(1)]
            sets.append((current_set, text))
            continue
        q_match = QUESTION_RE.match(text)
        if q_match:
            finish_current()
            if current_set is None:
                raise SystemExit("question before set heading at paragraph %d" % line_no)
            current = {
                "set": current_set,
                "number": int(q_match.group(1)),
                "question": q_match.group(2).strip(),
                "options": [],
                "answer": None,
                "source_line": line_no,
            }
            continue
        option_match = OPTION_RE.match(text)
        if option_match and current is not None:
            current["options"].append((option_match.group(1), option_match.group(2).strip()))
            continue
        answer_match = ANSWER_RE.match(text)
        if answer_match and current is not None:
            current["answer"] = answer_match.group(1).upper()
            continue
        raise SystemExit("unrecognized paragraph %d: %s" % (line_no, text[:120]))
    finish_current()

    if len(sets) != 3:
        raise SystemExit("expected 3 sets, found %d" % len(sets))
    if len(questions) != 300:
        raise SystemExit("expected 300 questions, found %d" % len(questions))

    number_map = {}
    for question in questions:
        number_map.setdefault(question["set"], []).append(question["number"])
    for set_id, numbers in number_map.items():
        expected = list(range((set_id - 1) * 100 + 1, set_id * 100 + 1))
        if numbers != expected:
            missing = [n for n in expected if n not in numbers]
            extra = [n for n in numbers if n not in expected]
            raise SystemExit("set %d numbering mismatch; missing=%s extra=%s" % (
                set_id, missing[:20], extra[:20]))

    return title, sets, questions


def build_bank(questions):
    out = []
    for index, item in enumerate(questions, 1):
        set_id = item["set"]
        number = item["number"]
        options = [{"key": key, "text": text} for key, text in item["options"]]
        answer_key = item["answer"]
        answer_text = [text for key, text in item["options"] if key == answer_key]
        out.append({
            "id": "microbiology-set%d-%04d" % (set_id, number),
            "volume": set_id,
            "type": "single",
            "typeLabel": "单选题",
            "number": number,
            "question": item["question"],
            "options": options,
            "answerKeys": [answer_key],
            "answerText": answer_text,
            "topic": BANK_NAME,
            "category": "",
            "chapter": set_id,
            "chapterName": SET_NAMES[set_id],
            "chapterTitle": SET_NAMES[set_id],
            "score": 1,
            "analysis": "",
            "needsImage": False,
        })
    return {
        "id": BANK_ID,
        "name": BANK_NAME,
        "count": len(out),
        "chapters": [
            {"id": set_id, "name": SET_NAMES[set_id], "title": SET_NAMES[set_id]}
            for set_id in (1, 2, 3)
        ],
        "questions": out,
    }


def load_banks():
    raw = DATA_JS.read_text(encoding="utf-8")
    eq = raw.find("=")
    semi = raw.rfind(";")
    if eq == -1 or semi == -1 or semi <= eq:
        raise SystemExit("cannot locate JSON inside data.js")
    return json.loads(raw[eq + 1:semi].strip())


def save_banks(banks):
    text = json.dumps(banks, ensure_ascii=False, separators=(",", ":"))
    DATA_JS.write_text("window.QUESTION_BANKS = " + text + ";\n", encoding="utf-8")


def describe(bank):
    questions = bank["questions"]
    answers = Counter(q["answerKeys"][0] for q in questions)
    duplicates = Counter(re.sub(r"\s+", "", q["question"]) for q in questions)
    dupes = [text for text, count in duplicates.items() if count > 1]
    print("bank:", bank["name"], "questions:", len(questions),
          "chapters:", len(bank["chapters"]))
    print("answers:", dict(sorted(answers.items())))
    print("duplicate question stems:", len(dupes))
    for text in dupes[:3]:
        print("  ", text[:80])
    for set_id in (1, 2, 3):
        count = sum(1 for q in questions if q["chapter"] == set_id)
        print("  set %d: %d questions" % (set_id, count))
    for q in questions[:2] + questions[-1:]:
        print("\n[%s] %s. %s" % (q["id"], q["number"], q["question"]))
        for option in q["options"]:
            print("  %s. %s" % (option["key"], option["text"]))
        print("  答案:", q["answerKeys"][0])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--docx", default=str(DEFAULT_DOCX))
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    docx = Path(args.docx)
    if not docx.exists():
        raise SystemExit("docx not found: %s" % docx)
    title, sets, questions = parse_docx(docx)
    bank = build_bank(questions)
    print("title:", title)
    print("source headings:", [text for _, text in sets])
    describe(bank)

    if args.dry_run:
        print("\ndry run only; no files written")
        return 0
    if not args.apply:
        print("\nno action; use --dry-run or --apply")
        return 0

    banks = load_banks()
    replaced = False
    for index, existing in enumerate(banks):
        if existing.get("id") in OLD_BANK_IDS or existing.get("id") == BANK_ID:
            banks[index] = bank
            replaced = True
            break
    if not replaced:
        raise SystemExit("bank %s not found" % BANK_ID)

    if not BACKUP_JS.exists():
        shutil.copyfile(DATA_JS, BACKUP_JS)
    save_banks(banks)
    print("\nupdated data.js; old file backed up to %s" % BACKUP_JS.name)
    print("total questions:", sum(len(b.get("questions", [])) for b in banks))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
