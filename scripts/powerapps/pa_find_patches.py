#!/usr/bin/env python3
"""Find every Patch() and Collect() call against a given SharePoint list.

Useful for: tracing all the places a list gets mutated, hunting silent-failure
bulk writes, checking that field names match the live schema.

Usage:
    pa_find_patches.py <src_dir> <list_name>
    pa_find_patches.py <src_dir> 'NZPP Offer Log'
    pa_find_patches.py <src_dir> 'NZPP Personnel'
"""
import sys, re
from pathlib import Path

def main():
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    src = Path(sys.argv[1]) / 'Src'
    list_name = sys.argv[2]
    # Match either Patch( or Collect( or Remove( or RemoveIf( or UpdateIf( or ForAll(
    pattern = re.compile(
        rf"(Patch|Collect|Remove|RemoveIf|UpdateIf|ForAll)\s*\(\s*'?{re.escape(list_name)}'?",
        re.IGNORECASE
    )
    for yaml in sorted(src.glob('*.fx.yaml')):
        text = yaml.read_text()
        for i, line in enumerate(text.split('\n'), 1):
            if pattern.search(line):
                print(f"  {yaml.stem}:{i}: {line.strip()[:160]}")

if __name__ == '__main__':
    main()
