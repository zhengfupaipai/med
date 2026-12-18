#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Import the 50-question CNS assignment 2 docx into the pharmacology CNS chapter.

Usage:
    python import_pharmacology_cns2.py            # dry run
    python import_pharmacology_cns2.py --apply    # write data.js + pharmacology.json
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

import docx

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

BASE = Path(__file__).resolve().parent
DATA_JS = BASE / "data.js"
OUT_JSON = BASE / "pharmacology.json"
DEFAULT_DOCX = Path(r"C:\Users\Zhengfupaipai\Desktop\webuse\out\中枢作业2_题目与答案.docx")
BANK_ID = "pharmacology"
CHAPTER_ID = 6
CHAPTER_NAME = "中枢作业2"
CHAPTER_TITLE = "第6章 中枢作业2"
CATEGORY = ""


def parse_docx(path):
    document = docx.Document(str(path))
    paragraphs = [p.text.strip() for p in document.paragraphs if p.text.strip()]
    items = []
    i = 0
    while i < len(paragraphs):
        header = re.match(r"^(\d+)\s*[.、．]\s*(单选题|多选题|判断题)\s*$", paragraphs[i])
        if not header:
            i += 1
            continue
        number = int(header.group(1))
        qtype = header.group(2)
        i += 1
        stem_parts = []
        options = []
        answer = None
        while i < len(paragraphs):
            text = paragraphs[i]
            next_header = re.match(r"^(\d+)\s*[.、．]\s*(单选题|多选题|判断题)\s*$", text)
            if next_header:
                break
            if answer is not None:
                # The answer table is separate; stop this block at the next numbered header.
                if re.match(r"^\d+\s*[.、．]", text):
                    break
                i += 1
                continue
            opt = re.match(r"^([A-E])\s*[.、．:：]\s*(.*)$", text)
            ans = re.match(r"^答案\s*[:：]\s*([A-Ea-e]+)\s*$", text)
            if opt:
                options.append({"key": opt.group(1), "text": opt.group(2).strip()})
            elif ans:
                answer = ans.group(1).upper()
            elif not options:
                stem_parts.append(text)
            else:
                options[-1]["text"] = (options[-1]["text"] + " " + text).strip()
            i += 1
        stem = " ".join(stem_parts).strip()
        items.append({
            "number": number,
            "type": qtype,
            "question": stem,
            "options": options,
            "answer": answer,
        })
    items.sort(key=lambda x: x["number"])
    return items


def validate(items):
    errors = []
    if len(items) != 50:
        errors.append("expected 50 questions, got %d" % len(items))
    nums = [x["number"] for x in items]
    if nums != list(range(1, 51)):
        errors.append("question numbers are not 1..50")
    for item in items:
        if item["type"] != "单选题":
            errors.append("Q%s not single choice: %s" % (item["number"], item["type"]))
        keys = [o["key"] for o in item["options"]]
        if keys != ["A", "B", "C", "D"]:
            errors.append("Q%s option keys: %s" % (item["number"], keys))
        if not item["question"]:
            errors.append("Q%s empty stem" % item["number"])
        if not item["answer"] or item["answer"] not in keys:
            errors.append("Q%s bad answer: %s" % (item["number"], item["answer"]))
        if any(not o["text"] for o in item["options"]):
            errors.append("Q%s empty option" % item["number"])
    return errors


def build_new_questions(items, start_number):
    result = []
    for idx, item in enumerate(items):
        number = start_number + idx
        answer = item["answer"]
        answer_text = next((o["text"] for o in item["options"] if o["key"] == answer), "")
        result.append({
            "id": "pharmacology-ch%d-%04d" % (CHAPTER_ID, number),
            "volume": 1,
            "type": "single",
            "typeLabel": "单选题",
            "number": number,
            "question": item["question"],
            "options": item["options"],
            "answerKeys": [answer],
            "answerText": [answer_text],
            "topic": "药理学",
            "category": CATEGORY,
            "chapter": CHAPTER_ID,
            "chapterName": CHAPTER_NAME,
            "chapterTitle": CHAPTER_TITLE,
            "score": 1,
            "analysis": "",
        })
    return result


def load_banks():
    raw = DATA_JS.read_text(encoding="utf-8")
    banks = json.loads(raw[raw.find("=") + 1:raw.rfind(";")].strip())
    return banks


def save_banks(banks):
    json_text = json.dumps(banks, ensure_ascii=False, separators=(",", ":"))
    tmp = DATA_JS.with_suffix(".js.tmp")
    tmp.write_text("window.QUESTION_BANKS = " + json_text + ";\n", encoding="utf-8")
    os.replace(tmp, DATA_JS)


def main():
    parser = argparse.ArgumentParser(description="Import CNS assignment 2 into pharmacology bank")
    parser.add_argument("--docx", default=str(DEFAULT_DOCX))
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--start-number", type=int, default=0)
    args = parser.parse_args()

    items = parse_docx(Path(args.docx))
    errors = validate(items)
    if errors:
        print("parse errors:")
        for err in errors:
            print("  -", err)
        return 1

    banks = load_banks()
    bank = next((b for b in banks if b.get("id") == BANK_ID), None)
    if bank is None:
        print("pharmacology bank not found")
        return 1
    existing_ids = {q.get("id") for q in bank["questions"]}
    existing_ch5 = [q for q in bank["questions"] if q.get("chapter") == CHAPTER_ID]
    max_number = max(int(q.get("number", 0)) for q in existing_ch5)
    start = args.start_number or (max_number + 1)

    new_questions = build_new_questions(items, start)
    conflicts = [q["id"] for q in new_questions if q["id"] in existing_ids]
    if conflicts:
        print("ID conflicts:", conflicts[:5])
        return 1

    print("parsed: %d questions, all single choice with A-D and one answer" % len(items))
    print("current ch5: %d questions, max number %d" % (len(existing_ch5), max_number))
    print("will append: numbers %d-%d, ids %s .. %s" % (
        start, start + len(new_questions) - 1,
        new_questions[0]["id"], new_questions[-1]["id"]))
    for item, new_q in zip(items[:5], new_questions[:5]):
        print("  Q%d -> #%d %s [%s]" % (
            item["number"], new_q["number"], new_q["question"], new_q["answerKeys"][0]))

    if not args.apply:
        print("dry run; re-run with --apply to write")
        return 0

    if not any(c.get("id") == CHAPTER_ID for c in bank.get("chapters", [])):
        bank.setdefault("chapters", []).append({
            "id": CHAPTER_ID,
            "name": CHAPTER_NAME,
            "title": CHAPTER_TITLE,
        })
    bank["questions"].extend(new_questions)
    bank["count"] = len(bank["questions"])
    save_banks(banks)

    if OUT_JSON.exists():
        src = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        if not any(c.get("id") == CHAPTER_ID for c in src["bank"].get("chapters", [])):
            src["bank"].setdefault("chapters", []).append({
                "id": CHAPTER_ID,
                "name": CHAPTER_NAME,
                "title": CHAPTER_TITLE,
            })
            src["meta"]["chapters"] = src["bank"]["chapters"]
        src["bank"]["questions"].extend(new_questions)
        src["bank"]["count"] = len(src["bank"]["questions"])
        src["meta"]["questionCount"] = len(src["bank"]["questions"])
        OUT_JSON.write_text(json.dumps(src, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("updated %s" % OUT_JSON.name)

    print("appended %d questions; pharmacology count=%d" % (len(new_questions), bank["count"]))
    print("updated %s" % DATA_JS.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
