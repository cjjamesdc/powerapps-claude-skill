#!/usr/bin/env python3
"""Diff two unpacked Power Apps builds, formula-by-formula.

Highlights properties that were added, removed, or changed between builds.
Filters out trivial Y/X shifts unless --include-layout is passed.

Usage:
    pa_compare_builds.py <src_a> <src_b>
    pa_compare_builds.py <src_a> <src_b> --include-layout
"""
import sys, re, difflib
from pathlib import Path

LAYOUT_PROPS = {'X', 'Y', 'Width', 'Height', 'ZIndex'}

def load(src_dir):
    """Return dict of {(screen, control, property): value}."""
    src = Path(src_dir) / 'Src'
    out = {}
    for yaml in src.glob('*.fx.yaml'):
        screen = yaml.stem.replace('.fx', '')
        text = yaml.read_text()
        controls = re.split(r'\n(?=    \w[\w_]* As [\w\.]+:)', text)
        for block in controls:
            m = re.match(r'\s*(\w[\w_]*) As ', block)
            if not m: continue
            ctrl = m.group(1)
            for pm in re.finditer(r'^        (\w+): =(.+)$', block, re.M):
                out[(screen, ctrl, pm.group(1))] = pm.group(2)
            for pm in re.finditer(r'^        (\w+): \|-\n((?:            .*\n)+)', block, re.M):
                body = '\n'.join(l[12:] for l in pm.group(2).rstrip().split('\n'))
                out[(screen, ctrl, pm.group(1))] = body
    return out

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    flags = [a for a in sys.argv[1:] if a.startswith('--')]
    if len(args) < 2:
        print(__doc__); sys.exit(1)
    include_layout = '--include-layout' in flags
    a, b = load(args[0]), load(args[1])
    keys = sorted(set(a) | set(b))
    added, removed, changed = 0, 0, 0
    for k in keys:
        screen, ctrl, prop = k
        if not include_layout and prop in LAYOUT_PROPS:
            continue
        va, vb = a.get(k), b.get(k)
        if va == vb: continue
        loc = f"{screen}::{ctrl}.{prop}"
        if va is None:
            print(f"  + {loc}\n      new: {vb[:200]}")
            added += 1
        elif vb is None:
            print(f"  - {loc}\n      was: {va[:200]}")
            removed += 1
        else:
            print(f"  ~ {loc}")
            if '\n' in va or '\n' in vb:
                for line in difflib.unified_diff(va.splitlines(), vb.splitlines(),
                                                  lineterm='', n=1):
                    print(f"      {line}")
            else:
                print(f"      old: {va[:200]}\n      new: {vb[:200]}")
            changed += 1
    print(f"\nSummary: +{added} added, -{removed} removed, ~{changed} changed"
          f"{'  (layout shifts excluded)' if not include_layout else ''}")

if __name__ == '__main__':
    main()
