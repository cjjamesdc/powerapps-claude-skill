#!/usr/bin/env python3
"""List every control on every screen with its type, X/Y/W/H, and ZIndex.

Useful for: spotting overlap, finding misaligned controls, checking layout
budgets, confirming a new control was added at the right spot.

Usage:
    pa_list_controls.py <src_dir>            # all screens
    pa_list_controls.py <src_dir> ScreenName # one screen only
"""
import sys, re
from pathlib import Path

PROPS_TO_SHOW = ['X', 'Y', 'Width', 'Height', 'ZIndex', 'Visible']

def parse(src_dir, screen_filter=None):
    src = Path(src_dir) / 'Src'
    for yaml in sorted(src.glob('*.fx.yaml')):
        screen = yaml.stem.replace('.fx', '')
        if screen_filter and screen != screen_filter:
            continue
        print(f"\n=== {screen} ===")
        print(f"  {'Control':<32}  {'Type':<12} {'X':>5} {'Y':>6} {'W':>5} {'H':>5} {'Z':>4}  Visible")
        text = yaml.read_text()
        controls = re.split(r'\n(?=    \w[\w_]* As [\w\.]+:)', text)
        for block in controls:
            m = re.match(r'\s*(\w[\w_]*) As ([\w\.]+):', block)
            if not m:
                continue
            ctrl, typ = m.group(1), m.group(2).replace('gallery.galleryVertical', 'gallery')
            vals = {p: '-' for p in PROPS_TO_SHOW}
            for pm in re.finditer(r'^        (\w+): =(.+)$', block, re.M):
                if pm.group(1) in PROPS_TO_SHOW:
                    v = pm.group(2)
                    vals[pm.group(1)] = v[:18] if len(v) > 18 else v
            print(f"  {ctrl:<32}  {typ:<12} {vals['X']:>5} {vals['Y']:>6} "
                  f"{vals['Width']:>5} {vals['Height']:>5} {vals['ZIndex']:>4}  {vals['Visible']}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    parse(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
