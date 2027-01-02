#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Convert old 期末题库刷题 localStorage progress to med main-site record JSON.

Usage:
    python convert_shuati_records.py old-progress.json -o 药理分章节-做题记录.json

The input can be the full value of localStorage["offlineQuiz.progress.v2"] or
only the value for embedded-pharmacology-by-chapter. The output can be imported
in the main site via 做题记录 -> 导入记录文件（JSON）.
"""

import argparse
import json
import re
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA_JS = BASE / "data.js"
SHUATI_HTML = BASE / "shuati" / "index.html"
OLD_SUBJECT_ID = "embedded-pharmacology-by-chapter"
NEW_BANK_ID = "pharmacology-by-chapter"


def hash_text(text):
    h = 5381
    for ch in text:
        h = ((h * 33) ^ ord(ch)) & 0xFFFFFFFF
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    if h == 0:
        return "0"
    out = ""
    while h:
        out = digits[h % 36] + out
        h //= 36
    return out


def clean_line(text):
    return re.sub(r"\s+", " ", str(text or "").strip())


def normalize_text(text):
    return str(text or "").replace("\ufeff", "").replace("\r\n", "\n").replace("\r", "\n").replace("：", ":")


def parse_old_bank(html_path):
    html = Path(html_path).read_text(encoding="utf-8")
    marker = re.search(
        r'<script[^>]*data-subject-id="' + re.escape(OLD_SUBJECT_ID) + r'"[^>]*>',
        html,
    )
    if not marker:
        raise SystemExit("embedded-pharmacology-by-chapter script not found in " + str(html_path))
    end = html.find("</script>", marker.end())
    if end < 0:
        raise SystemExit("closing script tag not found")
    lines = normalize_text(html[marker.end():end]).split("\n")
    questions = []
    current_type = "单选题"
    current = None
    section = None

    def commit():
        nonlocal current
        if not current:
            return
        current["question"] = clean_line(current["question"])
        current["answer"] = current["answer"].replace(" ", "").upper()
        current["options"] = [o for o in current["options"] if o["text"].strip()]
        if current["question"] and current["answer"] and current["options"]:
            current["id"] = "%s-%s-%s" % (
                current["type"],
                current["number"] or len(questions) + 1,
                hash_text(current["question"]),
            )
            questions.append(current)
        current = None

    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        if re.match(r"^\[(?:章节|章|Chapter)\]\s*(.+)$", line, re.I) or re.match(r"^#{1,3}\s+(.+)$", line):
            commit()
            section = None
            continue
        type_match = re.match(r"^\[(.+题)\]$", line)
        if type_match and not re.search("题目|答案|解析", type_match.group(1)):
            commit()
            current_type = type_match.group(1)
            section = None
            continue
        q_match = re.match(r"^\[题目\]\s*(.*)$", line)
        if q_match:
            commit()
            title = q_match.group(1).strip()
            num_match = re.match(r"^(\d+)[.、]\s*(.*)$", title)
            current = {
                "type": current_type,
                "number": int(num_match.group(1)) if num_match else len(questions) + 1,
                "question": num_match.group(2) if num_match else title,
                "options": [],
                "answer": "",
            }
            section = "question"
            continue
        if not current:
            continue
        ans_match = re.match(r"^\[答案\]\s*(.*)$", line)
        if ans_match:
            current["answer"] = ans_match.group(1).strip()
            section = "answer"
            continue
        exp_match = re.match(r"^\[解析\]\s*(.*)$", line)
        if exp_match:
            section = "explanation"
            continue
        opt_match = re.match(r"^([A-Z])\s*[:.、]\s*(.*)$", line, re.I)
        if opt_match:
            current["options"].append({"key": opt_match.group(1).upper(), "text": opt_match.group(2).strip()})
            section = "options"
            continue
        if section == "question":
            current["question"] = (current["question"] + " " + line).strip()
        elif section == "answer":
            current["answer"] += line
        elif section == "options" and current["options"]:
            current["options"][-1]["text"] = (current["options"][-1]["text"] + " " + line).strip()
    commit()
    return questions


def load_new_bank():
    raw = DATA_JS.read_text(encoding="utf-8")
    banks = json.loads(raw[raw.find("=") + 1:raw.rfind(";")].strip())
    bank = next((b for b in banks if b.get("id") == NEW_BANK_ID), None)
    if not bank:
        raise SystemExit("new bank not found: " + NEW_BANK_ID)
    return bank


def norm_question(text):
    return clean_line(text)


def record_norm_text(value):
    s = str("" if value is None else value)
    s = re.sub(r"\s+", "", s)
    s = re.sub(r"[（）()\[\]【】{}《》,，。.；;：:、·\-—_!?！？\"'“”‘’]", "", s)
    return s.lower()


def base36(n):
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    if n == 0:
        return "0"
    out = ""
    while n:
        out = digits[n % 36] + out
        n //= 36
    return out


def record_fingerprint(q):
    options = sorted(q["options"], key=lambda o: o["key"])
    opt_text = "|".join(o["key"] + ":" + record_norm_text(o["text"]) for o in options)
    base = record_norm_text(q["question"]) + "|" + opt_text
    h1 = 5381
    h2 = 52711
    for ch in base:
        code = ord(ch)
        h1 = ((h1 * 33) ^ code) & 0xFFFFFFFF
        h2 = ((h2 * 31) + code) & 0xFFFFFFFF
    return base36(h1) + "-" + base36(h2) + "-" + base36(len(base))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("progress", help="old offlineQuiz.progress.v2 JSON file")
    parser.add_argument("-o", "--output", default="药理分章节-做题记录.json")
    parser.add_argument("--html", default=str(SHUATI_HTML), help="old shuati HTML containing embedded bank")
    args = parser.parse_args()

    old_questions = parse_old_bank(args.html)
    new_bank = load_new_bank()
    new_questions = new_bank["questions"]
    if len(old_questions) != len(new_questions):
        raise SystemExit("question count mismatch: old=%d new=%d" % (len(old_questions), len(new_questions)))

    old_to_new = {}
    for old_q, new_q in zip(old_questions, new_questions):
        if norm_question(old_q["question"]) != norm_question(new_q["question"]):
            raise SystemExit("question text mismatch at old id %s" % old_q["id"])
        old_to_new[old_q["id"]] = new_q

    progress_data = json.loads(Path(args.progress).read_text(encoding="utf-8"))
    subject = progress_data.get(OLD_SUBJECT_ID) if isinstance(progress_data, dict) else None
    if subject is None:
        if isinstance(progress_data, dict) and isinstance(progress_data.get("questions"), dict):
            subject = progress_data
        else:
            raise SystemExit("subject %s not found in progress file" % OLD_SUBJECT_ID)

    old_records = subject.get("questions") or {}
    records = {}
    for old_id, old in old_records.items():
        if old_id not in old_to_new:
            continue
        if not isinstance(old, dict):
            continue
        selected = old.get("selected") or []
        if isinstance(selected, str):
            selected = re.findall(r"[A-E]", selected.upper())
        selected = [str(x).upper() for x in selected if str(x).upper() in "ABCDE"]
        answered = bool(old.get("answered"))
        correct = bool(old.get("correct")) if answered else False
        wrong = answered and not correct
        starred = bool(old.get("starred"))
        slashed = bool(old.get("slashed"))
        if not (selected or wrong or starred or slashed):
            continue
        q = old_to_new[old_id]
        records[q["id"]] = {
            "selected": selected,
            "correct": correct,
            "wrong": wrong,
            "starred": starred,
            "slashed": slashed,
            "fp": record_fingerprint(q),
        }

    payload = {
        "format": "med-quiz-records",
        "version": 1,
        "exportedAt": time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime()),
        "app": "med",
        "stats": {"banks": 1, "questions": len(new_questions), "recorded": len(records)},
        "banks": {
            NEW_BANK_ID: {
                "name": new_bank.get("name", "药理分章节"),
                "count": len(new_questions),
                "questions": records,
            }
        },
    }
    Path(args.output).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote %s: %d converted records" % (args.output, len(records)))


if __name__ == "__main__":
    main()
