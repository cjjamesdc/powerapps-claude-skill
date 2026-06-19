#!/usr/bin/env python3
"""Validate that every hardcoded SharePoint choice value used in the app
is present in a known-good list of valid choices.

Used to catch: tally/dashboard formulas that don't know about a newly-added
Response choice, or OTType options that drift from the Microsoft List.

Edit the KNOWN dicts below to match the live Microsoft Lists schema.

Usage:
    pa_validate_choices.py <src_dir>
"""
import sys, re
from pathlib import Path

# KEEP THIS IN SYNC WITH THE LIVE MICROSOFT LISTS SCHEMA
KNOWN = {
    'Response': {'Accepted', 'Declined', 'No Call Back', 'Unavailable', 'Forced', 'No Show', 'Withdrawn'},
    'OTType': {'Scheduled', 'Officer Holdover', 'UCRO Call-Out', 'UCRO Holdover'},
    'Status': {'Active', 'Inactive', 'On Leave', 'Archived'},
    'OfficerType': {'Officer', 'UCRO'},
    'Type': {'Officer', 'UCRO'},
    'Rank': {'Officer', 'Acting Sgt.', 'Acting Sgt', 'Sgt.', 'Lt.', 'Security Guard'},
}

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    src = Path(sys.argv[1]) / 'Src'
    problems = []
    for yaml in sorted(src.glob('*.fx.yaml')):
        text = yaml.read_text()
        for field, valid in KNOWN.items():
            pat = re.compile(rf'(?<![A-Za-z]){field}\.Value\s*=\s*"([^"]+)"')
            for m in pat.finditer(text):
                val = m.group(1)
                if val not in valid:
                    line = text[:m.start()].count('\n') + 1
                    problems.append((yaml.stem, line, field, val))
    if not problems:
        print('All hardcoded choice values match KNOWN schema.')
        return
    print(f"Found {len(problems)} unknown choice value(s):\n")
    for screen, line, field, val in problems:
        valid_str = ', '.join(sorted(KNOWN[field]))
        print(f"  {screen}:{line}  {field}.Value = \"{val}\"")
        print(f"    valid: {valid_str}\n")

if __name__ == '__main__':
    main()
