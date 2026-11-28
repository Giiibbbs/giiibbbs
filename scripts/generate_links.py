"""Build flat link badges (logo + name): badges/<id>.svg from scripts/links.json.
usage: python scripts/generate_links.py   (prints the README snippet)"""
import json, os
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
ICONS = json.load(open(os.path.join(HERE, "icons.json")))
LINKS = json.load(open(os.path.join(HERE, "links.json")))
os.makedirs(os.path.join(ROOT, "badges"), exist_ok=True)
H, CW = 28, 7.6      # badge height, width per character (monospace + letter-spacing)


def badge(l):
    name = l["label"]
    tw = len(name) * CW
    w = 14 + 15 + 9 + tw + 14
    ic = ICONS.get(l.get("icon"))
    if ic:
        glyph = f'<path transform="translate(14,6.5) scale(.625)" fill="#fff" d="{ic["p"]}"/>'
    else:  # LinkedIn: not in the icon set -> bold "in" mark
        glyph = '<text x="21.5" y="19.5" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-size="14" font-weight="900" fill="#fff">in</text>'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{H}" viewBox="0 0 {w:.0f} {H}">
<title>{escape(name.title())}</title>
<rect width="{w:.0f}" height="{H}" rx="3" fill="{l['color']}"/>
{glyph}
<text x="{14 + 15 + 9}" y="18.2" textLength="{tw:.1f}" lengthAdjust="spacing" xml:space="preserve" fill="#fff" font-family="'DejaVu Sans Mono','SFMono-Regular',Menlo,Consolas,monospace" font-size="11" font-weight="700">{escape(name)}</text>
</svg>"""


snip = []
for l in LINKS:
    open(os.path.join(ROOT, "badges", l["id"] + ".svg"), "w", encoding="utf-8").write(badge(l))
    snip.append(f'<a href="{l["url"]}"><img src="badges/{l["id"]}.svg" alt="{l["label"].title()}" height="{H}"></a>')
print('<p align="center">\n  ' + "\n  ".join(snip) + "\n</p>")
