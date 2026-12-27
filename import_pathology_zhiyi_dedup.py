#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Create 病理学（职医去重） from 病理执医380 minus questions already in 病理学（雨课堂）.

Also removes duplicate entries within the remaining 380 questions and normalises
inconsistent source labels (for example, one-answer questions marked as 多选题).

Usage:
    python import_pathology_zhiyi_dedup.py            # dry run
    python import_pathology_zhiyi_dedup.py --apply    # update data.js
"""

import argparse
import json
import os
import re
import sys
import unicodedata
from collections import Counter, OrderedDict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

BASE = Path(__file__).resolve().parent
DATA_JS = BASE / "data.js"
SHUATI_HTML = BASE / "shuati" / "index.html"

SOURCE_SUBJECT_ID = "embedded-pathology-380"
SOURCE_BANK = "pathology-yuketang"
NEW_BANK_ID = "pathology-zhiyi-dedup"
NEW_BANK_NAME = "病理学（职医去重）"

# Three remaining questions are same-item variants with small wording differences
# not caught by exact normalized stem / exact option-set+answer-text matching.
# (第四章 炎症 #14 is already caught by the strict option-set+answer match.)
EXTRA_NEAR_DUPLICATE_KEYS = {
    ("第五章 肿瘤", 10),          # 癌与肉瘤主要区别，与雨课堂第84题同题
    ("心血管系统疾病", 27),       # 心包积血/心室壁破裂，与雨课堂第142题同题
    ("第八章 消化系统疾病", 2),   # 肝硬化呕血，与雨课堂第166题同题
}


def parse_embedded_380():
    html = SHUATI_HTML.read_text(encoding="utf-8")
    marker = re.search(
        r'<script[^>]*data-subject-id="' + re.escape(SOURCE_SUBJECT_ID) + r'"[^>]*>',
        html,
    )
    if not marker:
        raise SystemExit("embedded-pathology-380 script not found")
    end = html.find("</script>", marker.end())
    if end == -1:
        raise SystemExit("embedded-pathology-380 closing tag not found")
    lines = html[marker.end():end].splitlines()
    items = []
    chapter = ""
    qtype = ""
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("[章节]"):
            chapter = line[len("[章节]"):].strip()
            i += 1
            continue
        if line in ("[单选题]", "[多选题]", "[判断题]", "[填空题]"):
            qtype = line.strip("[]")
            i += 1
            continue
        m = re.match(r"^\[题目\]\s*(\d+)\.\s*(.*)$", line)
        if not m:
            i += 1
            continue
        number = int(m.group(1))
        stem = m.group(2).strip()
        i += 1
        options = []
        answer = ""
        analysis = ""
        in_analysis = False
        while i < len(lines):
            t = lines[i].strip()
            if not t:
                i += 1
                continue
            if t.startswith("[题目]") or t.startswith("[章节]"):
                break
            om = re.match(r"^([A-E])[\.、．]\s*(.*)$", t)
            am = re.match(r"^\[答案\]\s*([A-E]+)", t)
            anm = re.match(r"^\[解析\]\s*(.*)$", t)
            if om and not in_analysis:
                options.append({"key": om.group(1), "text": om.group(2).strip()})
            elif am and not in_analysis:
                answer = am.group(1)
            elif anm:
                in_analysis = True
                analysis = anm.group(1)
            elif in_analysis:
                analysis += "\n" + t
            i += 1
        items.append({
            "chapter": chapter,
            "type": qtype or "单选题",
            "number": number,
            "stem": stem,
            "options": options,
            "answer": answer,
            "analysis": analysis,
        })
    return items


def strip_source_tag(s):
    return re.sub(r"^\s*[（(][^（）()]*\d{4}[^（）()]*[）)]\s*", "", s)


def norm(s):
    s = strip_source_tag(str(s))
    s = unicodedata.normalize("NFKC", s).lower()
    s = re.sub(r"[（(]\s*[）)]\s*$", "", s)
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", s)


def clean_text(s):
    s = str(s).replace("\r\n", "\n").replace("\r", "\n")
    s = re.sub(r"\s+", " ", s).strip()
    # Strip trailing chapter/section contamination from source extracts.
    s = re.sub(
        r"\s*第[一二三四五六七八九十百零〇\d]+章\s*[（(]\s*\d+\s*题\s*[)）]\s*$",
        "",
        s,
    ).strip()
    s = re.sub(r"\s+([，。；：、！？）】》,.;:!?])", r"\1", s)
    s = re.sub(r"([（【《])\s+", r"\1", s)
    # Remove extraction line-wrap spaces between Chinese characters.
    s = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", s)
    return s.strip()


def clean_stem(s):
    return clean_text(strip_source_tag(str(s)))


def opt_set_from_dicts(options):
    return {norm(o.get("text", "")) for o in options}


def opt_set_from_tuples(options):
    return {norm(o.get("text", "")) for o in options}


def ans_text_dicts(q):
    keys = q.get("answerKeys") or []
    return "|".join(norm(o.get("text", "")) for o in q.get("options", []) if o.get("key") in keys)


def ans_text_tuples(x):
    keys = x.get("answer") or ""
    return "|".join(norm(o.get("text", "")) for o in x.get("options", []) if o.get("key") in keys)


def load_main_bank():
    raw = DATA_JS.read_text(encoding="utf-8")
    banks = json.loads(raw[raw.find("=") + 1:raw.rfind(";")].strip())
    bank = next((b for b in banks if b.get("id") == SOURCE_BANK), None)
    if bank is None:
        raise SystemExit("main rain-classroom bank not found")
    return banks, bank


def clean_chapter_name(ch):
    return re.sub(r"^第[一二三四五六七八九十百零〇\d]+章\s*", "", ch).strip()


def build_new_bank(source_items, rain_questions):
    # strict matching sets
    rain_stems = set()
    rain_contents = set()
    for q in rain_questions:
        rain_stems.add(norm(q.get("question", "")))
        rain_contents.add((tuple(sorted(opt_set_from_dicts(q.get("options", [])))), ans_text_dicts(q)))

    strict_excluded = set()
    extra_excluded = set()
    for idx, x in enumerate(source_items):
        key = (x["chapter"], x["number"])
        same_stem = norm(x["stem"]) in rain_stems
        same_content = (
            tuple(sorted(opt_set_from_tuples(x["options"]))),
            ans_text_tuples(x),
        ) in rain_contents
        if same_stem or same_content:
            strict_excluded.add(idx)
        elif key in EXTRA_NEAR_DUPLICATE_KEYS:
            extra_excluded.add(idx)

    # Remove duplicate entries inside the 380 source as well, keeping the first one.
    internal_excluded = set()
    seen_stems = {}
    seen_contents = {}
    for idx, x in enumerate(source_items):
        if idx in strict_excluded or idx in extra_excluded:
            continue
        stem_key = norm(x["stem"])
        content_key = (
            tuple(sorted(opt_set_from_tuples(x["options"]))),
            ans_text_tuples(x),
        )
        if stem_key in seen_stems or content_key in seen_contents:
            internal_excluded.add(idx)
            continue
        seen_stems[stem_key] = idx
        seen_contents[content_key] = idx

    chapters = OrderedDict()
    for x in source_items:
        ch = x["chapter"]
        if ch not in chapters:
            cid = len(chapters) + 1
            name = clean_chapter_name(ch)
            chapters[ch] = {"id": cid, "name": name, "title": "第%d章 %s" % (cid, name)}
        x["_chapter_id"] = chapters[ch]["id"]

    questions = []
    chapter_counts = Counter()
    for idx, x in enumerate(source_items):
        if idx in strict_excluded or idx in extra_excluded or idx in internal_excluded:
            continue
        if not x["answer"] or not x["options"]:
            raise SystemExit("invalid source question %s #%s" % (x["chapter"], x["number"]))
        answer_keys = sorted(set(x["answer"]))
        options = [
            {"key": o["key"], "text": clean_text(o["text"])}
            for o in x["options"]
        ]
        valid_keys = [o["key"] for o in options]
        if len(valid_keys) != len(set(valid_keys)):
            raise SystemExit("duplicate option key: %s #%s" % (x["chapter"], x["number"]))
        if any(not o["text"] for o in options):
            raise SystemExit("empty option text: %s #%s" % (x["chapter"], x["number"]))
        if any(k not in valid_keys for k in answer_keys):
            raise SystemExit("answer key not in options: %s #%s" % (x["chapter"], x["number"]))
        cid = x["_chapter_id"]
        ch_info = chapters[x["chapter"]]
        chapter_counts[cid] += 1
        number = chapter_counts[cid]
        qtype = "multiple" if len(answer_keys) > 1 else "single"
        type_label = "多选题" if qtype == "multiple" else "单选题"
        answer_text = [o["text"] for o in options if o["key"] in answer_keys]
        stem = clean_stem(x["stem"])
        if not stem:
            raise SystemExit("empty stem: %s #%s" % (x["chapter"], x["number"]))
        questions.append({
            "id": "%s-ch%d-%04d" % (NEW_BANK_ID, cid, number),
            "volume": 1,
            "type": qtype,
            "typeLabel": type_label,
            "number": number,
            "question": stem,
            "options": options,
            "answerKeys": answer_keys,
            "answerText": answer_text,
            "topic": "病理学",
            "category": "",
            "chapter": cid,
            "chapterName": ch_info["name"],
            "chapterTitle": ch_info["title"],
            "score": 1,
            "analysis": x["analysis"] or "",
        })
    chapter_list = [chapters[k] for k in chapters]
    new_bank = {
        "id": NEW_BANK_ID,
        "name": NEW_BANK_NAME,
        "count": len(questions),
        "chapters": chapter_list,
        "questions": questions,
    }
    return new_bank, strict_excluded, extra_excluded, internal_excluded


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    source = parse_embedded_380()
    banks, rain_bank = load_main_bank()
    new_bank, strict_excluded, extra_excluded, internal_excluded = build_new_bank(
        source, rain_bank["questions"]
    )
    print("source 380 total:", len(source))
    print("excluded strict stem/content matches with 雨课堂:", len(strict_excluded))
    print("excluded extra near-duplicates with 雨课堂:", len(extra_excluded))
    print("excluded internal duplicates within 380:", len(internal_excluded))
    print("remaining new bank questions:", len(new_bank["questions"]))
    print("chapters:", len(new_bank["chapters"]))
    print("source types:", Counter(x["type"] for x in source))
    print("new types:", Counter((q["type"], q["typeLabel"]) for q in new_bank["questions"]))
    print("new option counts:", Counter(len(q["options"]) for q in new_bank["questions"]))
    print("new answers:", Counter("".join(q["answerKeys"]) for q in new_bank["questions"]))
    print("by chapter:", Counter(q["chapterName"] for q in new_bank["questions"]))
    print("examples:")
    for q in new_bank["questions"][:3]:
        print(" ", q["id"], q["question"], "=>", q["answerKeys"], q["answerText"])
    # verify no duplicate remains against rain classroom or within the new bank
    rain_stems = {norm(q.get("question", "")) for q in rain_bank["questions"]}
    rain_contents = {(tuple(sorted(opt_set_from_dicts(q.get("options", [])))), ans_text_dicts(q)) for q in rain_bank["questions"]}
    bad = []
    seen_stems = set()
    seen_contents = set()
    for q in new_bank["questions"]:
        stem_key = norm(q["question"])
        key = (tuple(sorted(opt_set_from_dicts(q["options"]))), ans_text_dicts(q))
        if stem_key in rain_stems or key in rain_contents or stem_key in seen_stems or key in seen_contents:
            bad.append(q["id"])
        seen_stems.add(stem_key)
        seen_contents.add(key)
    print("remaining strict duplicates:", len(bad))
    if len(source) != 380 or len(new_bank["questions"]) != 216:
        raise SystemExit("unexpected counts: source=%d new=%d" % (len(source), len(new_bank["questions"])))
    if bad:
        raise SystemExit("duplicate validation failed: %s" % bad[:5])
    if args.apply:
        banks = [b for b in banks if b.get("id") != NEW_BANK_ID]
        pos = next((i for i, b in enumerate(banks) if b.get("id") == SOURCE_BANK), len(banks) - 1)
        banks.insert(pos + 1, new_bank)
        text = json.dumps(banks, ensure_ascii=False, separators=(",", ":"))
        tmp = DATA_JS.with_suffix(".js.tmp")
        tmp.write_text("window.QUESTION_BANKS = " + text + ";\n", encoding="utf-8")
        os.replace(tmp, DATA_JS)
        print("updated data.js, banks=%d" % len(banks))
    else:
        print("dry run; use --apply")


if __name__ == "__main__":
    main()
