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
OLD_SUBJECT_IDS = ["embedded-pharmacology-by-chapter", "embedded-pharmacology-2"]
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


def parse_old_bank(html_path, subject_id):
    html = Path(html_path).read_text(encoding="utf-8")
    marker = re.search(
        r'<script[^>]*data-subject-id="' + re.escape(subject_id) + r'"[^>]*>',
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

    progress_data = json.loads(Path(args.progress).read_text(encoding="utf-8"))
    subject_id = None
    subject = None
    if isinstance(progress_data, dict):
        for sid in OLD_SUBJECT_IDS:
            if isinstance(progress_data.get(sid), dict):
                subject_id = sid
                subject = progress_data[sid]
                break
    if subject is None and isinstance(progress_data, dict) and isinstance(progress_data.get("questions"), dict):
        subject_id = OLD_SUBJECT_IDS[0]
        subject = progress_data
    if subject is None:
        raise SystemExit("no pharmacology subject progress found (expected %s)" % " or ".join(OLD_SUBJECT_IDS))

    old_questions = parse_old_bank(args.html, subject_id)
    new_bank = load_new_bank()
    new_questions = new_bank["questions"]

    new_by_stem = {}
    for new_q in new_questions:
        key = norm_question(new_q["question"])
        new_by_stem.setdefault(key, []).append(new_q)

    old_to_new = {}
    used = set()
    for old_q in old_questions:
        cands = [q for q in new_by_stem.get(norm_question(old_q["question"]), []) if q["id"] not in used]
        if not cands:
            cands = new_by_stem.get(norm_question(old_q["question"]), [])
        if not cands:
            continue
        old_opts = sorted(norm_question(o["text"]) for o in old_q["options"])
        matching = [q for q in cands if sorted(norm_question(o["text"]) for o in q["options"]) == old_opts]
        chosen = (matching or cands)[0]
        old_to_new[old_q["id"]] = chosen
        used.add(chosen["id"])

    old_q_by_id = {q["id"]: q for q in old_questions}
    old_records = subject.get("questions") or {}
    records = {}
    for old_id, old in old_records.items():
        if old_id not in old_to_new:
            continue
        if not isinstance(old, dict):
            continue
        old_selected = old.get("selected") or []
        if isinstance(old_selected, str):
            old_selected = re.findall(r"[A-E]", old_selected.upper())
        old_selected = [str(x).upper() for x in old_selected if str(x).upper() in "ABCDE"]
        q = old_to_new[old_id]
        old_opt_map = {o["key"]: norm_question(o["text"]) for o in old_q_by_id[old_id]["options"]}
        new_opt_map = {norm_question(o["text"]): o["key"] for o in q["options"]}
        selected = []
        for key in old_selected:
            text = old_opt_map.get(key)
            new_key = new_opt_map.get(text, key)
            if new_key in {o["key"] for o in q["options"]} and new_key not in selected:
                selected.append(new_key)
        answered = bool(old.get("answered"))
        expected = "".join(q["answerKeys"])
        correct = "".join(sorted(selected)) == "".join(sorted(q["answerKeys"])) if selected else False
        wrong = answered and not correct
        starred = bool(old.get("starred"))
        slashed = bool(old.get("slashed"))
        if not (selected or wrong or starred or slashed):
            continue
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
