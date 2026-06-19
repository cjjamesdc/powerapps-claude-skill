#!/usr/bin/env python3
"""Dedupe property keys inside each control block.

Why: pac canvas pack rejects duplicate keys (PA3003: Property was already defined).
Bulk regex edits can accidentally add a key that already exists. Run this after
any scripted edits and before packing.

Usage:
    pa_dedupe_props.py <src_dir>
"""
import sys, re
from pathlib import Path

def dedupe_file(path):
    text = path.read_text()
    lines = text.split('\n')
    out = []
    block_indent = None
    seen = set()
    changed = 0
    for line in lines:
        stripped = line.lstrip()
        if ' As ' in line and line.rstrip().endswith(':'):
            block_indent = len(line) - len(stripped) + 4
            seen = set()
            out.append(line)
            continue
        if not stripped:
            out.append(line); continue
        if line.startswith(' ' * block_indent) and not line.startswith(' ' * (block_indent + 4)):
            m = re.match(r'\s*([A-Za-z]+):', line)
            if m:
                key = m.group(1)
                if key in seen:
                    changed += 1
                    continue
                seen.add(key)
        out.append(line)
    if changed:
        path.write_text('\n'.join(out))
    return changed

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    src = Path(sys.argv[1]) / 'Src'
    total = 0
    for f in sorted(src.glob('*.fx.yaml')):
        c = dedupe_file(f)
        if c:
            print(f"  {f.name}: removed {c} duplicate properties")
            total += c
    print(f"Done. {total} duplicates removed across all files.")
