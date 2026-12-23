#!/usr/bin/env python3
"""Turn the private dashboard source into the public demo page (index.html).

Input : the real artifact file, passed as an argument. Keep it OUTSIDE this repo:
        it contains real account IDs, the sheet ID and company branding.
Scrub : private-raw/scrub.json (git-ignored) lists what to replace and which words must not
        survive. It is kept private on purpose: this script is public, so the real names and
        IDs it removes must not appear in it.
Output: index.html (de-branded, no real IDs, wired to demo/claude-shim.js)

Run:  python3 scripts/build_demo.py /path/to/private/dashboard.html
"""
import re, sys, os, json

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "index.html")
if len(sys.argv) < 2: sys.exit("usage: build_demo.py /path/to/private/dashboard.html")
try:
    scrub = json.load(open(os.path.join(ROOT, "private-raw", "scrub.json")))
except FileNotFoundError:
    sys.exit("build_demo: private-raw/scrub.json is missing. Create it with keys: replace {old: new}, regex [[pattern, repl]], forbidden [words].")
s = open(sys.argv[1], encoding="utf-8").read()

# 1. logo and page title (generic, so safe to keep here)
LOGO = ("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 420 106'%3E%3Crect width='420' height='106' rx='18' fill='%23e53000'/%3E"
        "%3Ctext x='210' y='70' text-anchor='middle' font-family='Arial' font-weight='800' font-size='46' fill='white'%3ECREATIVE DASH%3C/text%3E%3C/svg%3E")
s, n = re.subn(r'<img alt="[^"]*" src="data:image/png;base64,[A-Za-z0-9+/=]+"', f'<img alt="Creative Dash" src="{LOGO}"', s)
if not n: sys.exit("build_demo: logo <img> not found")
s, n = re.subn(r"<title>.*?</title>\n", "", s, flags=re.S)

# 2. private replacements
for old, new in scrub["replace"].items():
    if old not in s: print("warning: not found:", old[:30] + "...")
    s = s.replace(old, new)
for pat, repl in scrub["regex"]:
    s = re.sub(pat, repl, s)

# 3. anything that still names the company, game or people is a build failure
left = [w for w in scrub["forbidden"] if re.search(re.escape(w), s, re.I)]
if left: sys.exit(f"build_demo: {len(left)} forbidden term(s) survived the scrub; fix private-raw/scrub.json")

head = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        '<title>Creative Performance Dashboard (demo)</title>\n<link rel="stylesheet" href="demo/demo.css">\n<script src="demo/claude-shim.js"></script>\n</head>\n<body>\n')
open(OUT, "w", encoding="utf-8").write(head + s + "\n</body>\n</html>\n")
print("wrote", os.path.abspath(OUT), round(os.path.getsize(OUT) / 1024), "KB")
