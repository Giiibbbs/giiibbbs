"""Build stats.svg: two static terminal-style cards (GitHub stats + streak) from data.json.
usage: generate_stats.py [out.svg] [data.json]"""
import os, sys, json, datetime
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "stats.svg")
DPATH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "data.json")
try:
    S = json.load(open(DPATH)).get("stats", {})
except Exception:
    S = {}

BG, CARD, EDGE, GREEN, GOLD, TXT, MUTE = "#0A0D0B", "#0E1411", "#1B2822", "#00FF9C", "#C9A24B", "#E3F1EA", "#7E9186"
W, H = 880, 250
GAP = 16
LW = 420
RW = W - LW - GAP


def v(k):
    x = S.get(k)
    return "-" if x is None else f"{x:,}" if isinstance(x, int) else str(x)


def fdate(d):
    if not d:
        return ""
    return datetime.date.fromisoformat(d).strftime("%b %-d")


def rng(r):
    if not r or not r[0]:
        return "-"
    return f"{fdate(r[0])} - {fdate(r[1])}"


o = []
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub stats">')
o.append('<style>.m{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"DejaVu Sans Mono",monospace}</style>')
o.append(f'<rect width="{W}" height="{H}" rx="12" fill="{BG}"/>')


def window(x, w, title):
    o.append(f'<g transform="translate({x},0)">')
    o.append(f'<rect x=".5" y=".5" width="{w-1}" height="{H-1}" rx="12" fill="{BG}" stroke="{EDGE}"/>')
    o.append(f'<path d="M1 34V13A12 12 0 0 1 13 1H{w-13}A12 12 0 0 1 {w-1} 13V34Z" fill="{CARD}"/>')
    o.append(f'<rect x="1" y="33" width="{w-2}" height="1" fill="{EDGE}"/>')
    for i, c in enumerate(["#FF5F56", "#FFBD2E", "#27C93F"]):
        o.append(f'<circle cx="{20+i*18}" cy="17" r="5.5" fill="{c}" opacity=".85"/>')
    o.append(f'<text x="{w/2}" y="21" text-anchor="middle" font-size="11.5" fill="{MUTE}" class="m">{escape(title)}</text>')


# ---- left: stats ----
window(0, LW, "giiibbbs@github: ~$ ./stats")
rows = [("Total Stars Earned", v("stars")), ("Total Commits (12 mo)", v("commits")), ("Total PRs (12 mo)", v("prs")),
        ("Total Issues (12 mo)", v("issues")), ("Contributed to", v("contributed_to"))]
y = 82
for label, val in rows:
    o.append(f'<text x="34" y="{y}" font-size="14" fill="{MUTE}" class="m">{escape(label)}</text>')
    o.append(f'<text x="{LW-34}" y="{y}" text-anchor="end" font-size="15" font-weight="700" fill="{GREEN}" class="m">{escape(val)}</text>')
    o.append(f'<line x1="34" y1="{y+11}" x2="{LW-34}" y2="{y+11}" stroke="{EDGE}"/>')
    y += 34
o.append('</g>')

# ---- right: streak ----
window(LW + GAP, RW, "giiibbbs@github: ~$ ./streak")
cw = RW / 3
cx = [cw * i + cw / 2 for i in range(3)]
cy = 122
# total contributions
o.append(f'<text x="{cx[0]}" y="{cy+8}" text-anchor="middle" font-size="30" font-weight="700" fill="{TXT}" class="m">{escape(v("contributions"))}</text>')
o.append(f'<text x="{cx[0]}" y="{cy+34}" text-anchor="middle" font-size="12" fill="{GREEN}" class="m">Contributions</text>')
o.append(f'<text x="{cx[0]}" y="{cy+54}" text-anchor="middle" font-size="10.5" fill="{MUTE}" class="m">{escape(fdate(S.get("since")) + " - Present" if S.get("since") else "last 12 months")}</text>')
# current streak ring
n = S.get("streak_days")
best = S.get("best_streak_days") or 0
frac = 0 if not n or not best else min(1, n / max(best, 1))
r = 40
circ = 2 * 3.14159265 * r
o.append(f'<circle cx="{cx[1]}" cy="{cy-2}" r="{r}" fill="none" stroke="{EDGE}" stroke-width="6"/>')
if frac:
    o.append(f'<circle cx="{cx[1]}" cy="{cy-2}" r="{r}" fill="none" stroke="{GREEN}" stroke-width="6" stroke-linecap="round" '
             f'stroke-dasharray="{circ*frac:.1f} {circ:.1f}" transform="rotate(-90 {cx[1]} {cy-2})"/>')
o.append(f'<text x="{cx[1]}" y="{cy+8}" text-anchor="middle" font-size="28" font-weight="700" fill="{GREEN}" class="m">{"-" if n is None else n}</text>')
o.append(f'<text x="{cx[1]}" y="{cy+54}" text-anchor="middle" font-size="12" font-weight="700" fill="{GOLD}" class="m">Current Streak</text>')
o.append(f'<text x="{cx[1]}" y="{cy+72}" text-anchor="middle" font-size="10.5" fill="{MUTE}" class="m">{escape(rng(S.get("streak_range")))}</text>')
# longest
o.append(f'<text x="{cx[2]}" y="{cy+8}" text-anchor="middle" font-size="30" font-weight="700" fill="{TXT}" class="m">{"-" if S.get("best_streak_days") is None else S["best_streak_days"]}</text>')
o.append(f'<text x="{cx[2]}" y="{cy+34}" text-anchor="middle" font-size="12" fill="{GREEN}" class="m">Longest Streak</text>')
o.append(f'<text x="{cx[2]}" y="{cy+54}" text-anchor="middle" font-size="10.5" fill="{MUTE}" class="m">{escape(rng(S.get("best_streak_range")))}</text>')
for x in (cw, cw * 2):
    o.append(f'<line x1="{x}" y1="64" x2="{x}" y2="{H-24}" stroke="{EDGE}"/>')
o.append('</g>')
o.append('</svg>')
open(OUT, "w").write("\n".join(o))
print("wrote", OUT)
