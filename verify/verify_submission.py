#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SINOPORT-Sandbox automated submission verification script.

Implements the verdict rules of the SINOPORT Modular Interface & Data
Collaboration Specification V1.0 (sections 2, 3, 6) and the management rules
V1.0 (chapter 3, step 4).

Verdicts (script exit code is the only authority):
  PASS     -> exit 0   (geometry / CG / resonance checks all pass)
  WARNING  -> exit 0   (within limits but near a boundary; flow not blocked)
  FAIL     -> exit 1   (envelope / mass / CG violation, missing fields, CLA not agreed)

Every run writes a timestamped report containing the SHA256 hash of the
submission JSON, and appends one row to the DevLog ledger.
"""
import argparse
import hashlib
import json
import os
import sys
import datetime

MASS_LIMIT_KG = 3500.0
CG_HORIZONTAL_LIMIT_M = 0.25
CG_VERTICAL_LIMIT_M = 0.30
RESONANCE_LOW_HZ = 0.12
RESONANCE_HIGH_HZ = 0.45
NEAR_BAND_MARGIN_HZ = 0.05
SCHEMA_VERSION = "v1.0"
UNIT_TYPES = ("material", "energy_device", "damper", "sensor")

MANDATORY_MECHANICAL = ("E", "nu", "rho")
MANDATORY_HYDRO = ("Cd", "Cl", "natural_freq_hz")


def now_utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def new_run_id():
    return datetime.datetime.now(datetime.timezone.utc).strftime("run-%Y%m%dT%H%M%SZ")


def check_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def verify(payload):
    """Return (verdict, exit_code, rows). rows: list of (check, status, detail)."""
    rows = []
    fail = 0
    warn = 0

    def fail_row(name, detail):
        nonlocal fail
        fail += 1
        rows.append((name, "FAIL", detail))

    def warn_row(name, detail):
        nonlocal warn
        warn += 1
        rows.append((name, "WARNING", detail))

    def pass_row(name, detail=""):
        rows.append((name, "PASS", detail))

    if not isinstance(payload, dict):
        fail_row("payload", "submission JSON root must be an object")
        return "FAIL", 1, rows

    for key in ("unit_id", "unit_type", "mass_kg", "center_of_gravity",
                "mechanical", "hydro", "submitter", "version"):
        if key not in payload:
            fail_row("mandatory:" + key, "missing mandatory field")

    unit_id = str(payload.get("unit_id", "")).strip()
    pass_row("unit_id", unit_id or "MISSING")

    unit_type = payload.get("unit_type")
    if unit_type not in UNIT_TYPES:
        fail_row("unit_type", "must be one of %s" % (UNIT_TYPES,))
    else:
        pass_row("unit_type", unit_type)

    mass = payload.get("mass_kg")
    if not check_number(mass) or mass <= 0:
        fail_row("mass_kg", "must be a positive number")
    elif mass > MASS_LIMIT_KG:
        fail_row("mass_kg", "%.1f kg exceeds station limit %.0f kg" % (mass, MASS_LIMIT_KG))
    else:
        pass_row("mass_kg", "%.1f kg within limit" % mass)

    cog = payload.get("center_of_gravity") or {}
    if not isinstance(cog, dict) or not all(k in cog for k in ("x", "y", "z")):
        fail_row("center_of_gravity", "x/y/z required")
    else:
        hx, hy, vz = cog.get("x"), cog.get("y"), cog.get("z")
        if all(check_number(v) for v in (hx, hy, vz)):
            if abs(hx) > CG_HORIZONTAL_LIMIT_M or abs(hy) > CG_HORIZONTAL_LIMIT_M:
                fail_row("cg:horizontal", "offset (%.3f, %.3f) m exceeds %.2f m" % (hx, hy, CG_HORIZONTAL_LIMIT_M))
            else:
                pass_row("cg:horizontal", "(%.3f, %.3f) m within %.2f m" % (hx, hy, CG_HORIZONTAL_LIMIT_M))
            if abs(vz) > CG_VERTICAL_LIMIT_M:
                fail_row("cg:vertical", "offset %.3f m exceeds %.2f m" % (vz, CG_VERTICAL_LIMIT_M))
            else:
                pass_row("cg:vertical", "%.3f m within %.2f m" % (vz, CG_VERTICAL_LIMIT_M))
        else:
            fail_row("center_of_gravity", "x/y/z must be numbers")

    mech = payload.get("mechanical") or {}
    if not isinstance(mech, dict):
        fail_row("mechanical", "must be an object")
        mech = {}
    for k in MANDATORY_MECHANICAL:
        v = mech.get(k)
        if not check_number(v) or v <= 0:
            fail_row("mechanical:" + k, "missing or non-positive")
        else:
            pass_row("mechanical:" + k, repr(v))
    if payload.get("unit_type") == "material" and "sigma_y" not in mech:
        warn_row("mechanical:sigma_y", "yield strength recommended for structural members")

    hydro = payload.get("hydro") or {}
    if not isinstance(hydro, dict):
        fail_row("hydro", "must be an object")
        hydro = {}
    freq = None
    for k in MANDATORY_HYDRO:
        v = hydro.get(k)
        if not check_number(v):
            fail_row("hydro:" + k, "missing or non-numeric")
        else:
            pass_row("hydro:" + k, repr(v))
            if k == "natural_freq_hz":
                freq = float(v)
    if freq is not None:
        if RESONANCE_LOW_HZ <= freq <= RESONANCE_HIGH_HZ:
            warn_row("resonance", "natural frequency %.3f Hz inside risk band %.2f-%.2f Hz (VIV)" % (freq, RESONANCE_LOW_HZ, RESONANCE_HIGH_HZ))
        elif min(abs(freq - RESONANCE_LOW_HZ), abs(freq - RESONANCE_HIGH_HZ)) < NEAR_BAND_MARGIN_HZ:
            warn_row("resonance", "natural frequency %.3f Hz within %.2f Hz of the risk band edge" % (freq, NEAR_BAND_MARGIN_HZ))
        else:
            pass_row("resonance", "%.3f Hz outside risk band" % freq)

    submitter = payload.get("submitter") or {}
    if not isinstance(submitter, dict) or not submitter.get("team"):
        fail_row("submitter:team", "team name required")
    else:
        pass_row("submitter:team", str(submitter.get("team")))
    if not isinstance(submitter, dict) or submitter.get("cla_agreed") is not True:
        fail_row("submitter:cla_agreed", "CLA.md must be accepted (true)")
    else:
        pass_row("submitter:cla_agreed", "accepted")

    if payload.get("version") != SCHEMA_VERSION:
        fail_row("version", "must be %r" % SCHEMA_VERSION)
    else:
        pass_row("version", SCHEMA_VERSION)

    if fail:
        return "FAIL", 1, rows
    if warn:
        return "WARNING", 0, rows
    return "PASS", 0, rows


REPORT_HEADER = """SINOSHOP Sandbox Verification Report
=====================================
run_id       : {run_id}
timestamp    : {ts} (UTC)
unit_id      : {unit_id}
submission   : SHA256 {sha256}
verdict      : {verdict} (exit code {code})

Checks:
{rows}

Boundary note: this is a theoretical sea-state simulation verdict only.
It does not replace class-society certification, national marine-engineering
standards or ASME physical inspection, and gives no engineering warranty.
Label for external citation: SINOSHOP Sandbox Simulation, for academic
exercise only, not class certification.
"""


def main():
    ap = argparse.ArgumentParser(description="SINOPORT-Sandbox submission verifier")
    ap.add_argument("--json", required=True, help="path to the submission JSON file")
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    help="sandbox repository root (default: script parent dir)")
    args = ap.parse_args()

    raw = open(args.json, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    try:
        payload = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        rows = [("payload", "FAIL", "invalid JSON: %s" % exc)]
        verdict, code = "FAIL", 1
        unit_id = "unknown"
    else:
        unit_id = str(payload.get("unit_id", "unknown")) if isinstance(payload, dict) else "unknown"
        verdict, code, rows = verify(payload)

    ts = now_utc()
    run_id = new_run_id()
    rows_txt = "\n".join("  [%s] %-24s %s" % (st, name, det) for name, st, det in rows)
    report = REPORT_HEADER.format(run_id=run_id, ts=ts, unit_id=unit_id,
                                  sha256=sha, verdict=verdict, code=code, rows=rows_txt)

    root = os.path.abspath(args.root)
    reports_dir = os.path.join(root, "reports")
    os.makedirs(reports_dir, exist_ok=True)
    report_path = os.path.join(reports_dir, run_id + ".txt")
    with open(report_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(report)

    ledger = os.path.join(root, "devlog", "DEVLOG.md")
    entry = "\n| %s | %s | %s | `%s` | %s (exit=%d) |\n" % (ts, run_id, unit_id, sha[:16], verdict, code)
    with open(ledger, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(entry)

    print(report)
    print("report file : %s" % report_path)
    print("ledger      : %s (row appended)" % ledger)
    sys.exit(code)


if __name__ == "__main__":
    main()
