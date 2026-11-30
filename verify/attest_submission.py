#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SINOPORT-Sandbox automated attestation script (数字存证中心 · core engine).

Flow (matches TECH_ARENA_TASKS_V1.0.md "通用提交与存证流程" step 4):
  1. SECURITY   - banned-char zero tolerance, secret-leak pattern interception,
                  public-layer parameter scan (whitelisted external sea-states
                  such as "15m wave" are recorded as WARNING notes, not FAILs).
  2. HASH       - SHA256 for every deliverable + a combined manifest hash.
  3. TIMESTAMP  - UTC timestamp + attestation id.
  4. LEDGER     - append one row to devlog/DEVLOG.md (append-only; never edit
                  or remove previous rows).

Verdict (script exit code is the only authority):
  ATTESTED  -> exit 0   (security clean; hash + timestamp + ledger row written)
  REJECTED  -> exit 1   (security hit; NOTHING is written to the ledger)

No human may hand-write a ledger row or a PASS.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, "devlog", "DEVLOG.md")
BANNED = chr(0x6B7B)

# Secret-leak patterns: API keys / tokens must never enter a submission.
SECRET_PATTERNS = (
    (r"\bsk-[A-Za-z0-9]{16,}", "API key pattern (sk-...)"),
    (r"\bark-[A-Za-z0-9]{16,}", "Volcengine Ark key pattern"),
    (r"\bgh[pousr]_[A-Za-z0-9]{20,}", "GitHub token pattern"),
    (r"(?i)(api[_-]?key|secret|token)\s*[=:]\s*['\"][A-Za-z0-9]{12,}", "key=value secret literal"),
)

# Public-layer parameter scan: raw metric sizes of modules are not allowed in
# public submissions (Principle Zero). Whitelisted external sea-states:
# "15m" wave height / typhoon levels are external conditions, recorded as notes.
SIZE_PATTERN = re.compile(
    r"(?<![\w.])(\d+(?:\.\d+)?)\s*(mm|cm|km|m|米|毫米|厘米|公里|L|升|kg|千克|公斤)\b",
    re.IGNORECASE,
)
WHITELIST_NOTE_PATTERN = re.compile(r"15\s*m(?:\s*浪高|波高|wave)?|浪高\s*15\s*m", re.IGNORECASE)


def now_utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def new_attest_id():
    return datetime.datetime.now(datetime.timezone.utc).strftime("attest-%Y%m%dT%H%M%SZ")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def security_scan(paths):
    """Return (hits, notes). hits non-empty -> REJECTED."""
    hits, notes = [], []
    for p in paths:
        try:
            text = open(p, "rb").read().decode("utf-8", "ignore")
        except OSError as e:
            hits.append("%s: unreadable (%s)" % (os.path.basename(p), e))
            continue
        base = os.path.basename(p)
        if BANNED in text:
            hits.append("%s: banned char U+6B7B present" % base)
        for pat, label in SECRET_PATTERNS:
            m = re.search(pat, text)
            if m:
                hits.append("%s: secret leak pattern (%s)" % (base, label))
        for m in SIZE_PATTERN.finditer(text):
            frag = m.group(0)
            if WHITELIST_NOTE_PATTERN.search(frag) or WHITELIST_NOTE_PATTERN.search(
                    text[max(0, m.start() - 20):m.end() + 20]):
                if "15" in frag:
                    continue
            value = float(m.group(1))
            unit = m.group(2).lower()
            if unit in ("mm", "毫米", "cm", "厘米") and value <= 60:
                continue  # small sample/geometry tolerances are C-level public
            if unit in ("km", "公里"):
                hits.append("%s: raw metric size in public layer: '%s'" % (base, frag.strip()))
            elif unit in ("m", "米") and value >= 1:
                if "15" in frag and ("浪" in text[max(0, m.start() - 60):m.end() + 60] or "wave" in text[max(0, m.start() - 60):m.end() + 60].lower()):
                    notes.append("%s: whitelisted external sea-state '%s'" % (base, frag.strip()))
                else:
                    hits.append("%s: raw metric size in public layer: '%s'" % (base, frag.strip()))
            elif unit in ("kg", "千克", "公斤", "l", "升") and value >= 50:
                hits.append("%s: raw mass/volume in public layer: '%s'" % (base, frag.strip()))
    return hits, notes


def append_ledger(attest_id, ts, task_id, submitter, entries, verdict, notes):
    """Append-only ledger row. Never modify previous rows."""
    line = "| %s | %s | %s | %s | %s | %s | %s |\n" % (
        ts, attest_id, task_id, submitter,
        ", ".join("`%s`" % e["sha256"][:16] for e in entries),
        len(entries), verdict)
    if notes:
        line += "  ^ notes: %s\n" % "; ".join(notes)
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write("\n" + line)
    return line


def main():
    ap = argparse.ArgumentParser(description="Auto-attest a submission: security scan + SHA256 + timestamp + ledger.")
    ap.add_argument("--files", nargs="+", required=True, help="deliverable files to attest")
    ap.add_argument("--task", required=True, help="task id, e.g. T-N01")
    ap.add_argument("--submitter", required=True, help="team or author handle")
    ap.add_argument("--dry-run", action="store_true", help="security scan only, no ledger write")
    args = ap.parse_args()

    paths = []
    for f in args.files:
        p = os.path.abspath(f)
        if not os.path.isfile(p):
            print("REJECTED: file not found: %s" % f)
            sys.exit(1)
        paths.append(p)

    entries = [{"file": os.path.basename(p), "sha256": sha256_file(p)} for p in paths]
    manifest = hashlib.sha256(
        json.dumps([e["sha256"] for e in entries], sort_keys=True).encode()).hexdigest()

    hits, notes = security_scan(paths)
    ts = now_utc()
    attest_id = new_attest_id()

    print("attest_id   =", attest_id)
    print("timestamp   =", ts)
    print("task        =", args.task)
    print("submitter   =", args.submitter)
    for e in entries:
        print("  SHA256    =", e["sha256"], " ", e["file"])
    print("manifest    =", manifest)
    for n in notes:
        print("  NOTE      =", n)
    for h in hits:
        print("  HIT       =", h)

    if hits:
        print("VERDICT=REJECTED (security hits; nothing written to ledger) exit=1")
        sys.exit(1)

    if args.dry_run:
        print("VERDICT=ATTESTED (dry-run: security clean, ledger NOT written) exit=0")
        sys.exit(0)

    row = append_ledger(attest_id, ts, args.task, args.submitter, entries,
                        "ATTESTED (exit=0)", notes)
    print("LEDGER_APPENDED:", row.strip())
    print("VERDICT=ATTESTED exit=0")
    sys.exit(0)


if __name__ == "__main__":
    main()
