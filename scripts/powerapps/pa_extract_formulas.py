#!/usr/bin/env python3
"""Extract every Power Fx formula (OnSelect, OnVisible, OnStart, OnChange, etc.)
from an unpacked Power Apps source tree, printing a readable per-screen report.

Usage:
    pa_extract_formulas.py <src_dir>            # all screens
    pa_extract_formulas.py <src_dir> ScreenName # one screen only
"""
import sys, re, os
from pathlib import Path

FORMULA_PROPS = {'OnSelect', 'OnVisible', 'OnStart', 'OnChange', 'OnHidden',
                 'OnReset', 'OnTimerEnd', 'OnTimerStart', 'OnCheck', 'OnUncheck',
                 'OnSuccess', 'OnFailure', 'Items', 'Default', 'DisplayMode',
                 'Visible', 'DefaultDate', 'Fill', 'Color'}

def parse(src_dir, screen_filter=None):
    src = Path(src_dir) / 'Src'
    if not src.exists():
        print(f"ERROR: {src} not found", file=sys.stderr)
        sys.exit(1)
    for yaml in sorted(src.glob('*.fx.yaml')):
        screen = yaml.stem.replace('.fx', '')
        if screen_filter and screen != screen_filter:
            continue
        print(f"\n{'='*70}\n  {screen}\n{'='*70}")
        text = yaml.read_text()
        # Block split by control headers (4-space indent, "Name As Type:")
        controls = re.split(r'\n(?=    \w[\w_]* As [\w\.]+:)', text)
        for block in controls:
            m = re.match(r'\s*(\w[\w_]*) As ([\w\.]+):', block)
            if not m:
                continue
            ctrl, typ = m.group(1), m.group(2)
            # Find formula properties
            found = []
            # Pattern 1: single-line formula `        Prop: =Expr`
            for pm in re.finditer(r'^        (\w+): =(.+)$', block, re.M):
                if pm.group(1) in FORMULA_PROPS:
                    found.append((pm.group(1), pm.group(2)))
            # Pattern 2: multi-line `        Prop: |-` followed by indented block
            for pm in re.finditer(r'^        (\w+): \|-\n((?:            .*\n)+)', block, re.M):
                if pm.group(1) in FORMULA_PROPS:
                    body = '\n'.join(l[12:] for l in pm.group(2).rstrip().split('\n'))
                    found.append((pm.group(1), body))
            if found:
                print(f"\n  [{typ}] {ctrl}")
                for name, expr in found:
                    if '\n' in expr:
                        print(f"    {name}:")
                        for line in expr.split('\n'):
                            print(f"      {line}")
                    else:
                        # Truncate single-line for readability
                        s = expr if len(expr) <= 120 else expr[:117] + '...'
                        print(f"    {name}: {s}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    parse(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
