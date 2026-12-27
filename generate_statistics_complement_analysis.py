#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate built-in explanations for the 284-question complement chapter (第2章 互补) of 医学统计学-重复.

Usage:
    python generate_statistics_complement_analysis.py --limit 1
    python generate_statistics_complement_analysis.py --workers 6
    python generate_statistics_complement_analysis.py --status
    python generate_statistics_complement_analysis.py --apply

Progress is stored in statistics_complement_analysis_progress.json. Re-running resumes from
the first missing question. --apply writes the validated explanations into
data.js only.
"""

import argparse
import json
import os
import re
import socket
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

BASE = Path(__file__).resolve().parent
API_FILE = BASE / "api.txt"
DATA_JS = BASE / "data.js"
PROGRESS_FILE = BASE / "statistics_complement_analysis_progress.json"

BANK_ID = "statistics-duplicates"
API_BASE = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com").rstrip("/")
API_URL = API_BASE + "/chat/completions"
DEFAULT_MODEL = os.environ.get("DEEPSEEK_MODEL", "deepseek-flash")

SYSTEM_PROMPT = "\n".join([
    "你是一名医学统计学教师，正在为准备考试的中国医学生讲解医学统计学选择题。请根据题干、选项和标准答案，输出可直接用于复习的详细解析。",
    "",
    "输出格式（纯文本，不要 Markdown，不要表格）：",
    "答案：<正确选项字母>",
    "核心考点：<一句话点明本题考查的医学统计学概念、指标或统计方法>",
    "解析：<2-4 句，说明统计指标/方法的定义、适用条件（资料类型、分布、独立性、方差齐性等）、计算或判断要点、公式意义，并点出本题题眼>",
    "选项分析：",
    "A. <正确/错误>：<理由>",
    "B. <正确/错误>：<理由>",
    "C. <正确/错误>：<理由>",
    "D. <正确/错误>：<理由>",
    "E. <正确/错误>：<理由>",
    "（每个选项单独一行，必须全部分析，不得省略；本题固定为 A–E 五个选项，必须完整写出 A、B、C、D、E 五行，尤其不要漏掉 E）",
    "易混点：<1-3 句，辨析易混统计指标、检验方法、适用条件或常见误区，给出记忆要点>",
    "",
    "要求：",
    "- 以标准答案为准，不得质疑或修改答案。",
    "- 选项分析里的“正确”指“本题应选”，“错误”指“本题不选”；不要在“正确”或“错误”后加括号说明，一律写成“A. 正确：理由”或“A. 错误：理由”。",
    "- 否定式题干（问“错误的是”“不正确”“不包括”“不宜”等）只有标准答案那一项标“正确”，并在该选项理由中写明该说法为何不成立、符合题干要求；其余选项标“错误”，可在理由中写明该说法本身正确但不是本题答案。",
    "- 错误选项要说明它对应什么统计指标、方法或概念、适用条件是什么、错在哪里，不能只写“不符合”。",
    "- 正确选项要讲清统计学依据，覆盖医学统计学常见主题：统计描述指标（均数、几何均数、中位数、百分位数、标准差、方差、四分位数间距、极差、变异系数）、分布类型（正态、偏态）、医学参考值范围、相对数（率、构成比、相对比）、抽样方法与抽样误差、标准误与置信区间、假设检验基本思想与两类错误（Ⅰ型/Ⅱ型错误、α、β、检验效能）、t 检验（单样本、配对、两独立样本）、z/u 检验、方差分析 F 检验、χ² 检验（四格表、配对设计、行×列表、Fisher 精确概率法）、秩和检验与非参数检验、直线相关与直线回归（相关系数 r、决定系数、回归系数 b、最小二乘法、剩余标准差等）、统计表与统计图、实验设计与调查设计原则（随机、对照、重复，双盲等）、生存分析等。",
    "- 注意题干可能以括号“（ ）”结尾或含错别字，请结合选项和标准答案还原考查点，但不要改变题干和答案。",
    "- 涉及计算公式时可写出常用表达式，但不要编造题干未给出的数值或计算结果。",
    "- 每个选项占单独一行，不要在一行里连写两个选项，也不要在句子中间手动换行。",
    "- 语言准确、条理清楚，避免空话和重复题干，总长度约 500-900 字。",
])


class FatalApiError(Exception):
    pass


def read_key():
    if not API_FILE.exists():
        raise SystemExit("api.txt not found")
    key = API_FILE.read_text(encoding="utf-8").strip()
    if not key:
        raise SystemExit("api.txt is empty")
    return key


def load_bank():
    raw = DATA_JS.read_text(encoding="utf-8")
    eq = raw.find("=")
    semi = raw.rfind(";")
    if eq == -1 or semi == -1 or semi <= eq:
        raise SystemExit("cannot locate JSON inside data.js")
    banks = json.loads(raw[eq + 1:semi].strip())
    for bank in banks:
        if bank.get("id") == BANK_ID:
            return banks, bank
    raise SystemExit("bank %s not found" % BANK_ID)


def save_banks(banks):
    text = json.dumps(banks, ensure_ascii=False, separators=(",", ":"))
    tmp = DATA_JS.with_suffix(".js.tmp")
    tmp.write_text("window.QUESTION_BANKS = " + text + ";\n", encoding="utf-8")
    os.replace(tmp, DATA_JS)


def load_progress():
    if PROGRESS_FILE.exists():
        try:
            data = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                data.setdefault("results", {})
                return data
        except Exception as exc:
            print("warning: cannot read progress: %s" % exc, flush=True)
    return {
        "bank": BANK_ID,
        "model": DEFAULT_MODEL,
        "updated_at": None,
        "results": {},
    }


def save_progress(progress):
    progress["updated_at"] = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    tmp = PROGRESS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(progress, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, PROGRESS_FILE)


def analysis_messages(question):
    options = "\n".join(
        "%s. %s" % (o.get("key", ""), o.get("text", ""))
        for o in question.get("options", [])
    )
    answer = "、".join(question.get("answerKeys", []))
    answer_text = question.get("answerText", []) or []
    if answer_text:
        answer += "（" + "；".join(answer_text) + "）"
    chapter = question.get("chapterTitle") or ""
    content = "\n".join(part for part in [
        "章节：" + chapter if chapter else "",
        "题目：" + question.get("question", ""),
        "选项：",
        options,
        "标准答案：" + answer,
    ] if part)
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": content},
    ]


def call_api(key, model, messages, timeout, max_tokens):
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.2,
        "max_tokens": max_tokens,
        "stream": False,
    }
    request = urllib.request.Request(
        API_URL,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = json.loads(response.read().decode("utf-8", "replace"))
    choices = body.get("choices") or []
    if not choices:
        raise RuntimeError("empty choices")
    message = choices[0].get("message") or {}
    content = (message.get("content") or "").strip()
    reasoning = (message.get("reasoning_content") or "").strip()
    return content, reasoning, choices[0].get("finish_reason"), body.get("usage") or {}


OPT_LINE_RE = re.compile(
    r"^\s*([A-Z])\s*[.、．:：]?\s*(正确|错误|应选|不选)(?:\s*[（(][^）)\n]*[）)])?\s*[：:]?\s*(.*)$"
)


def _norm_line_space(line):
    line = (line.replace("\u200b", "").replace("\ufeff", "")
            .replace("\u00a0", " ").replace("\u3000", " "))
    return re.sub(r"[ \t]+", " ", line).strip()


def clean_text(text, question=None):
    text = re.sub(r"```[A-Za-z]*", "", text or "")
    text = text.replace("```", "").replace("**", "").replace("__", "")
    text = re.sub(r"(?m)^\s*#{1,6}\s*", "", text)
    if question is not None and not question.get("needsImage"):
        text = re.sub(r"[^。\n]*图片未提供[^。\n]*。?", "", text)
        text = re.sub(r"[^。\n]*未提供图片[^。\n]*。?", "", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    blocks = []
    for raw_line in text.split("\n"):
        line = _norm_line_space(raw_line)
        if not line:
            continue
        m = OPT_LINE_RE.match(line)
        if m:
            label = "正确" if m.group(2) in ("正确", "应选") else "错误"
            blocks.append(("opt", (m.group(1), label, m.group(3).strip())))
            continue
        m = re.match(r"^答案\s*[：:]\s*(.*)$", line)
        if m:
            val = m.group(1).strip()
            letters = []
            for ch in val.upper():
                if ch in "ABCDEFG" and ch not in letters:
                    letters.append(ch)
            blocks.append(("answer", "、".join(letters) if letters else val))
            continue
        m = re.match(r"^核心考点\s*[：:]\s*(.*)$", line)
        if m:
            blocks.append(("point", m.group(1).strip()))
            continue
        m = re.match(r"^解析\s*[：:]\s*(.*)$", line)
        if m:
            blocks.append(("analysis", m.group(1).strip()))
            continue
        if line.startswith("选项分析"):
            blocks.append(("opt_header", "选项分析："))
            continue
        m = re.match(r"^易混点\s*[：:]\s*(.*)$", line)
        if m:
            blocks.append(("mix", m.group(1).strip()))
            continue
        if blocks and blocks[-1][0] in ("point", "analysis", "mix"):
            k, v = blocks[-1]
            sep = " " if (v and v[-1].isascii() and line[0].isascii() and v[-1].isalnum() and line[0].isalnum()) else ""
            blocks[-1] = (k, v + sep + line)
        elif blocks and blocks[-1][0] == "opt":
            k, (ok, ol, ob) = blocks[-1]
            blocks[-1] = (k, (ok, ol, ob + line))
        else:
            blocks.append(("other", line))

    ans = [v for k, v in blocks if k == "answer"]
    pts = [v for k, v in blocks if k == "point"]
    anal = [v for k, v in blocks if k == "analysis"]
    opts = [v for k, v in blocks if k == "opt"]
    mix = [v for k, v in blocks if k == "mix"]
    others = [v for k, v in blocks if k == "other"]
    if not opts:
        return "\n".join(_norm_line_space(l) for l in text.splitlines() if _norm_line_space(l)).strip()
    out = []
    if ans:
        out.append("答案：" + ans[0])
    out.append("核心考点：" + (pts[0] if pts else ""))
    out.append("解析：" + (" ".join(anal) if anal else ""))
    out.append("")
    out.append("选项分析：")
    for key, label, body in opts:
        out.append("%s. %s：%s" % (key, label, body))
    if mix:
        out.append("")
        out.append("易混点：" + mix[0])
    out.extend(others)
    return "\n".join(out).strip()


def validate_analysis(text, question):
    text = clean_text(text, question)
    if len(text) < 250:
        return False, "too short (%d chars)" % len(text)
    if len(text) > 3500:
        return False, "too long (%d chars)" % len(text)
    for section in ("答案", "核心考点", "解析", "选项分析", "易混点"):
        if section not in text:
            return False, "missing section: %s" % section

    answer_match = re.search(r"答案\s*[:：]\s*([A-Ea-e][A-Ea-e、,，\s]*)", text)
    if not answer_match:
        return False, "missing answer line"
    found_answers = set(re.findall(r"[A-E]", answer_match.group(1).upper()))
    expected = set(str(k).upper() for k in question.get("answerKeys", []))
    if expected and found_answers != expected:
        return False, "answer mismatch: %s != %s" % (
            "".join(sorted(found_answers)), "".join(sorted(expected)))

    option_keys = [str(o.get("key", "")).upper() for o in question.get("options", [])]
    analyzed = {}
    for line in text.splitlines():
        match = re.match(r"\s*([A-E])\s*[.、．:：]?\s*(正确|错误)", line)
        if match and match.group(1) not in analyzed:
            analyzed[match.group(1)] = match.group(2)
    missing_options = [key for key in option_keys if key not in analyzed]
    if missing_options:
        return False, "missing option analysis: %s" % ",".join(missing_options)
    correct = [key for key in option_keys if analyzed.get(key) == "正确"]
    if len(correct) != 1:
        return False, "expected exactly one correct option, found %d" % len(correct)
    if set(correct) != expected:
        return False, "correct option marker does not match answer"
    return True, ""


def generate_one(question, key, args):
    base_messages = analysis_messages(question)
    max_tokens = args.max_tokens
    errors = []
    quality_reason = ""
    for attempt in range(args.retries + 1):
        messages = base_messages
        if quality_reason:
            messages = base_messages + [{
                "role": "user",
                "content": (
                    "上一次输出未通过质量检查：%s。请重新输出完整解析，严格包含答案、核心考点、解析、选项分析、易混点。"
                    "选项分析每行必须以“A. 正确：”或“A. 错误：”开头，不要在正确/错误后加括号；"
                    "整篇只能有标准答案那一项标“正确”，其余选项必须标“错误”。"
                ) % quality_reason,
            }]
        try:
            content, reasoning, finish, usage = call_api(
                key, args.model, messages, args.timeout, max_tokens)
            text = clean_text(content or reasoning or "", question)
            if text:
                ok, reason = validate_analysis(text, question)
                if ok:
                    return text, errors, usage
                quality_reason = reason
                errors.append("quality: " + reason)
                print("[quality] %s %s" % (question.get("id"), reason), flush=True)
                if finish == "length":
                    max_tokens = min(max_tokens * 2, 16384)
            else:
                errors.append("empty content (finish=%s)" % finish)
                if finish == "length":
                    max_tokens = min(max_tokens * 2, 16384)
        except urllib.error.HTTPError as exc:
            detail = ""
            try:
                detail = exc.read().decode("utf-8", "replace")[:300]
            except Exception:
                pass
            if exc.code in (401, 402, 403):
                raise FatalApiError("HTTP %d: %s" % (exc.code, detail))
            errors.append("HTTP %d: %s" % (exc.code, detail))
        except (socket.timeout, TimeoutError):
            errors.append("timeout after %ss" % args.timeout)
        except urllib.error.URLError as exc:
            errors.append("network: %r" % (exc.reason,))
        except Exception as exc:
            errors.append("%s: %s" % (type(exc).__name__, exc))
        if attempt < args.retries:
            delay = min(args.backoff * (2 ** attempt), 60)
            print("[retry] %s in %ds (%s)" % (question.get("id"), delay, errors[-1]), flush=True)
            time.sleep(delay)
    return None, errors, {}


def run_generate(args):
    key = read_key()
    _, bank = load_bank()
    questions = [q for q in bank.get("questions", []) if q.get("chapter") == 2]
    progress = load_progress()
    progress["model"] = args.model
    results = progress["results"]

    invalid = []
    cleaned_count = 0
    for question in questions:
        text = results.get(question["id"])
        if not text:
            continue
        cleaned = clean_text(text, question)
        ok, reason = validate_analysis(cleaned, question)
        if not ok:
            invalid.append((question["id"], reason))
            del results[question["id"]]
        elif cleaned != text:
            results[question["id"]] = cleaned
            cleaned_count += 1
    if invalid or cleaned_count:
        save_progress(progress)
    if invalid:
        print("removed %d existing result(s) failing quality" % len(invalid), flush=True)
        for qid, reason in invalid[:10]:
            print("  %s %s" % (qid, reason), flush=True)
    if cleaned_count:
        print("cleaned %d existing result(s)" % cleaned_count, flush=True)

    missing = [q for q in questions if not results.get(q["id"])]
    if args.limit:
        missing = missing[:args.limit]
    if not missing:
        print("nothing to do: %d/%d already have valid analyses" % (
            sum(1 for q in questions if results.get(q["id"])), len(questions)), flush=True)
        return 0

    done_count = sum(1 for q in questions if results.get(q["id"]))
    print("bank=%s selected=%d done=%d missing=%d workers=%d model=%s" % (
        BANK_ID, len(questions), done_count, len(missing), args.workers, args.model), flush=True)

    lock = threading.Lock()
    started = time.time()
    failures = []

    def handle(question):
        text, errors, usage = generate_one(question, key, args)
        if not text:
            with lock:
                failures.append((question.get("id"), errors))
            print("[fail] %s %s" % (question.get("id"), (errors or ["unknown"])[-1]), flush=True)
            return
        with lock:
            results[question.get("id")] = text
            save_progress(progress)
            done = sum(1 for q in questions if results.get(q["id"]))
            elapsed = time.time() - started
            print("[progress] %d/%d (%.1f%%) %s ch%s %d chars %.0fs" % (
                done, len(questions), done * 100.0 / len(questions),
                question.get("id"), question.get("chapter"), len(text), elapsed), flush=True)

    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = [pool.submit(handle, question) for question in missing]
        try:
            for future in as_completed(futures):
                future.result()
        except FatalApiError as exc:
            for future in futures:
                future.cancel()
            print("fatal: %s" % exc, flush=True)
            return 2
        except KeyboardInterrupt:
            print("interrupted; progress saved", flush=True)
            return 130

    save_progress(progress)
    done = sum(1 for q in questions if results.get(q["id"]))
    print("finished: %d/%d" % (done, len(questions)), flush=True)
    if failures:
        print("%d question(s) failed; re-run to retry" % len(failures), flush=True)
        return 1
    return 0


def show_status(args):
    _, bank = load_bank()
    questions = [q for q in bank.get("questions", []) if q.get("chapter") == 2]
    progress = load_progress()
    results = progress.get("results", {})
    done = [q for q in questions if results.get(q["id"])]
    valid = 0
    invalid = []
    for q in done:
        ok, reason = validate_analysis(results[q["id"]], q)
        if ok:
            valid += 1
        else:
            invalid.append((q["id"], reason))
    print("bank:", BANK_ID)
    print("questions:", len(questions))
    print("generated:", len(done))
    print("valid:", valid)
    print("invalid:", len(invalid))
    print("missing:", len(questions) - len(done))
    print("  chapter 2 (互补) %d/%d" % (sum(1 for q in questions if results.get(q["id"])), len(questions)))
    for qid, reason in invalid[:10]:
        print("  %s %s" % (qid, reason))
    return 0


def apply_results(args):
    banks, bank = load_bank()
    progress = load_progress()
    results = progress.get("results", {})
    if not results:
        raise SystemExit("no generated analyses yet")
    applied = 0
    skipped = []
    for question in [q for q in bank.get("questions", []) if q.get("chapter") == 2]:
        text = results.get(question["id"])
        if not text:
            continue
        cleaned = clean_text(text, question)
        ok, reason = validate_analysis(cleaned, question)
        if not ok:
            skipped.append((question["id"], reason))
            continue
        question["analysis"] = cleaned
        applied += 1
    save_banks(banks)
    print("updated data.js: %d/%d analyses" % (applied, len(bank.get("questions", []))))
    if skipped:
        print("skipped %d invalid result(s):" % len(skipped))
        for qid, reason in skipped[:10]:
            print("  %s %s" % (qid, reason))
    return 0 if applied else 1


def run_reset(args):
    if PROGRESS_FILE.exists():
        if not args.yes:
            answer = input("delete %s? [y/N] " % PROGRESS_FILE.name).strip().lower()
            if answer not in ("y", "yes"):
                print("cancelled")
                return 0
        PROGRESS_FILE.unlink()
        print("deleted %s" % PROGRESS_FILE.name)
    else:
        print("no progress file")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(description="Generate statistics-duplicates complement chapter analyses")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--retries", type=int, default=4)
    parser.add_argument("--backoff", type=int, default=5)
    parser.add_argument("--max-tokens", type=int, default=8192)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--status", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--reset", action="store_true")
    parser.add_argument("--yes", action="store_true")
    return parser


def main():
    args = build_parser().parse_args()
    if args.status:
        return show_status(args)
    if args.apply:
        return apply_results(args)
    if args.reset:
        return run_reset(args)
    return run_generate(args)


if __name__ == "__main__":
    raise SystemExit(main())
