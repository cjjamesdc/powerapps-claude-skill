#!/usr/bin/env python3
"""Scan unpacked source for known risky Power Fx patterns.

Each finding includes a one-liner saying why it's risky and how to fix.

Usage:
    pa_scan_risks.py <src_dir>
"""
import sys, re
from pathlib import Path

RISKS = [
    # (pattern, severity, message)
    (re.compile(r'\bRemoveIf\s*\(\s*\'?NZPP', re.I), 'HIGH',
     'Bulk RemoveIf on SharePoint silently no-ops past delegation limits. Prefer per-row ForAll+LookUp+Remove.'),
    (re.compile(r'\bPatch\s*\(\s*\'?[\w ]+\'?\s*,\s*LookUp\s*\([^,]+,\s*[A-Za-z]+\s*=\s*[A-Za-z_]+\.Text', re.I), 'HIGH',
     'Patch using a Text field (probably name) as lookup key. Prefer stable ID/lookup, not name text.'),
    (re.compile(r'Visible:\s*=\s*false', re.I), 'MED',
     'Timer/control with Visible=false will not fire OnTimerEnd. Use a transparent rectangle or move offscreen.'),
    (re.compile(r'ColorValue\("#[0-9A-Fa-f]+"\)[\s\S]{0,100}If\s*\(', re.I), 'MED',
     'ColorValue("#hex") inside an inline If() can crash pac canvas pack with PA3003. Use RGBA(r,g,b,a) instead.'),
    (re.compile(r"Filter\s*\([^,]+,\s*[\"']?\w+[\"']?\s*=\s*[\"'](Active|Inactive|On Leave|Archived)[\"']", re.I), 'LOW',
     'Hardcoded SharePoint choice value. Verify it still exists in the Microsoft List.'),
    (re.compile(r'\.Value\s*=\s*"(Accepted|Declined|No Call Back|Unavailable|Forced|No Show|Withdrawn)"'), 'LOW',
     'Hardcoded Response choice. Make sure tally/dashboard formulas know about this value.'),
    (re.compile(r'OTType\.Value\s*=\s*"([^"]+)"'), 'LOW',
     'Hardcoded OTType choice. Confirm Microsoft List Choices(OTType) still has this option.'),
    (re.compile(r'^\s{0,3}\w+ As (button|label|rectangle)', re.M), 'HIGH',
     'Control header has fewer than 4 leading spaces — PA Studio will silently drop the control. Indent to 4 spaces.'),
    (re.compile(r'Set\s*\(\s*var\w+,\s*Office365Users\.MyProfile', re.I), 'LOW',
     'Caching Office365Users.MyProfile in a variable. If the user signs in differently next session, the var is stale.'),
    (re.compile(r'DisplayMode:\s*=\s*If\([^)]{30,}', re.I), 'LOW',
     'Complex DisplayMode predicate disables the button silently. Consider DisplayMode.Edit + OnSelect validation + banner instead.'),
]

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    src = Path(sys.argv[1]) / 'Src'
    findings = []
    for yaml in sorted(src.glob('*.fx.yaml')):
        text = yaml.read_text()
        for i, line in enumerate(text.split('\n'), 1):
            for pat, sev, msg in RISKS:
                if pat.search(line):
                    findings.append((sev, yaml.stem, i, msg, line.strip()[:120]))
    if not findings:
        print('No risks found.')
        return
    # Group by severity
    for sev in ['HIGH', 'MED', 'LOW']:
        block = [f for f in findings if f[0] == sev]
        if not block: continue
        print(f"\n=== {sev} ({len(block)}) ===")
        for _, screen, line_no, msg, snippet in block:
            print(f"  {screen}:{line_no}  {msg}")
            print(f"    > {snippet}")

if __name__ == '__main__':
    main()
