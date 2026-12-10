#!/usr/bin/env python3
"""Summarise the Ant JUnit XML results of each tested Spring bundle.

Ant 1.7.1 neither counts nor names JUnit 4 @Ignore'd tests, so the skip report is
derived from the test sources of the classes that ran: every @Ignore'd test method
(or class) is printed with the reason the upstream authors wrote next to it.
Exits non-zero when any test failed or errored, or when no test ran.
"""
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

root = sys.argv[1]
modules = sys.argv[2:]

IGNORE = re.compile(r"@Ignore\b(?:\s*\(\s*(?:value\s*=\s*)?\"((?:[^\"\\]|\\.)*)\"\s*\))?(.*)")
METHOD = re.compile(r"\b(?:public|protected|private)?\s*(?:static\s+)?void\s+(\w+)\s*\(")
CLASS = re.compile(r"\bclass\s+(\w+)")


def reason_for(lines, idx, inline_msg, tail):
    if inline_msg:
        return inline_msg
    m = re.search(r"//\s*(.+)", tail)
    if m:
        return m.group(1).strip()
    # comment lines immediately above the annotation block
    j, comments = idx - 1, []
    while j >= 0:
        s = lines[j].strip()
        if s.startswith("@"):
            j -= 1
            continue
        if s.startswith("//") or s.startswith("*") or s.startswith("/*"):
            comments.insert(0, s.lstrip("/* ").strip())
            j -= 1
            continue
        break
    text = " ".join(c for c in comments if c)
    return text or "disabled upstream with a bare @Ignore (no reason recorded by the Spring authors)"


def ignored_in(src):
    out = []
    lines = open(src, encoding="utf-8", errors="replace").read().splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith("import") or line.strip().startswith("//"):
            continue
        m = IGNORE.search(line)
        if not m:
            continue
        reason = reason_for(lines, i, m.group(1), m.group(2) or "")
        target = None
        for k in range(i, min(i + 8, len(lines))):
            mm = METHOD.search(lines[k])
            if mm:
                target = mm.group(1)
                break
            cm = CLASS.search(lines[k])
            if cm:
                target = "<whole class>"
                break
        out.append((target or "?", reason))
    return out


total = {"tests": 0, "failures": 0, "errors": 0}
failed, skipped, per_module = [], [], []
for mod in modules:
    mdir = os.path.join(root, mod)
    counts = {"tests": 0, "failures": 0, "errors": 0, "suites": 0}
    for xf in sorted(glob.glob(os.path.join(mdir, "target/test-results/xml/TEST-*.xml"))):
        try:
            suite = ET.parse(xf).getroot()
        except ET.ParseError as exc:
            failed.append(f"{mod}: unreadable result file {os.path.basename(xf)} ({exc})")
            counts["errors"] += 1
            continue
        counts["suites"] += 1
        for key in ("tests", "failures", "errors"):
            counts[key] += int(suite.get(key, "0"))
        cls = suite.get("name")
        for tc in suite.findall("testcase"):
            for kind in ("failure", "error"):
                el = tc.find(kind)
                if el is not None:
                    failed.append(f"{mod}: {tc.get('classname')}.{tc.get('name')} {kind.upper()}: "
                                  f"{(el.get('message') or '')[:200]}")
        src = os.path.join(mdir, "src/test/java", cls.replace(".", "/") + ".java")
        depth = 0
        while src and os.path.exists(src) and depth < 4:
            for target, reason in ignored_in(src):
                if depth and target == "<whole class>":
                    continue  # class-level @Ignore is not inherited
                via = f" (inherited from {os.path.basename(src)[:-5]})" if depth else ""
                skipped.append(f"{mod}: {cls}.{target}{via} -- {reason}")
            # follow "extends Parent" to an abstract test base in the same module
            m = re.search(r"\bclass\s+\w+(?:<[^>]*>)?\s+extends\s+(\w+)", open(src, encoding="utf-8", errors="replace").read())
            parents = glob.glob(os.path.join(mdir, "src/test/java", "**", m.group(1) + ".java"), recursive=True) if m else []
            src = parents[0] if parents else None
            depth += 1
    for key in ("tests", "failures", "errors"):
        total[key] += counts[key]
    per_module.append((mod, counts))

print("=" * 78)
print("SEAL TEST REPORT (Ant JUnit batchtest, Ant 1.7.1 / JDK 6)")
for mod, c in per_module:
    passed = c["tests"] - c["failures"] - c["errors"]
    print(f"  {mod}: {c['suites']} test classes, tests run {c['tests']}, passed {passed}, "
          f"failures {c['failures']}, errors {c['errors']}")
print(f"SKIPPED (@Ignore in the test sources, not executed by JUnit): {len(skipped)}")
for s in skipped:
    print(f"  SKIPPED {s}")
if failed:
    print(f"FAILED TESTS: {len(failed)}")
    for f in failed:
        print(f"  {f}")
passed = total["tests"] - total["failures"] - total["errors"]
print(f"TOTAL: tests run {total['tests']}, passed {passed}, failures {total['failures']}, "
      f"errors {total['errors']}, skipped (@Ignore) {len(skipped)}")
print("=" * 78)
sys.exit(1 if (total["failures"] or total["errors"] or total["tests"] == 0) else 0)
