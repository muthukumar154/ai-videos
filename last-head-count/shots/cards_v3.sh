#!/bin/zsh
# Draws the subtitle pictures and the title card with Chrome.
cd "${0:A:h}/.."; mkdir -p render/cards-v3; T=$(mktemp -d); python3 - "$T" <<'P'
import json, sys, html
css = "html,body{margin:0;background:transparent}"
for i, (a, b, x) in enumerate(json.load(open('shots/subs.json')), 1): open(f'{sys.argv[1]}/{i:02}.html', 'w').write(f"<!doctype html><meta charset=utf-8><style>{css}div{{position:absolute;left:0;right:0;bottom:44px;text-align:center;font:500 50px 'Helvetica Neue',Arial,sans-serif;color:#f4f1ea;letter-spacing:.3px;text-shadow:0 0 6px rgba(0,0,0,.95),0 2px 4px rgba(0,0,0,.9)}}</style><div>{html.escape(x)}</div>")
open(f'{sys.argv[1]}/title.html', 'w').write("<!doctype html><meta charset=utf-8><style>html,body{margin:0;background:#000}div{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font:300 92px 'Avenir Next Condensed','Helvetica Neue',sans-serif;letter-spacing:.34em;text-indent:.34em;color:#d9d2c4}</style><div>THE LAST HEAD COUNT</div>")
P
for f in $T/*.html; do "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu --user-data-dir=$T/c --hide-scrollbars --window-size=1920,1080 --default-background-color=00000000 --screenshot=render/cards-v3/$(basename $f .html).png "file://$f" >/dev/null 2>&1; done; ls render/cards-v3 | wc -l
