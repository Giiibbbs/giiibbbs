import os
import json, random, html, sys
random.seed(7)
_H = os.path.dirname(os.path.abspath(__file__))
ascii_rows = json.load(open(os.path.join(_H, "ascii.json")))
_lead = min(len(r) - len(r.lstrip()) for r in ascii_rows if r.strip())
ascii_rows = [r[_lead:] for r in ascii_rows]
S = json.load(open(os.path.join(_H, "stats.json")))
try:  # live numbers written by fetch_data.py
    S.update(json.load(open(os.path.join(_H, "data.json")))["stats"])
except Exception:
    pass

BG = "#0A0D0B"; GREEN = "#00FF9C"; MAG = "#FF2E88"; DIM = "#3F4D45"; TXT = "#E3F1EA"; MUTE = "#7E9186"
import os
FS_A = float(os.environ.get("FSA", "4.2")); CW_A = FS_A*0.6; LH_A = FS_A*1.12
AY = 68
A_COLS = max(len(r) for r in ascii_rows)
W = 880
AX = int((W - (A_COLS*CW_A + 36 + 56*6.6)) / 2)
H = int(AY + len(ascii_rows)*LH_A + 58)
# info block
FS, CW, LH = 11, 6.6, 16
IX = AX + int(A_COLS*CW_A) + 36
COLS = 56

css = []
els = []
def esc(s): return html.escape(s, quote=False)

# ---------- window chrome ----------
els.append(f'<clipPath id="win"><rect width="{W}" height="{H}" rx="12"/></clipPath>')
body = []
body.append(f'<rect width="{W}" height="{H}" rx="12" fill="{BG}"/>')
body.append(f'<rect width="{W}" height="34" fill="#0E1411"/><rect y="33" width="{W}" height="1" fill="#1B2822"/>')
for i, c in enumerate(["#FF5F56", "#FFBD2E", "#27C93F"]):
    body.append(f'<circle cx="{22+i*20}" cy="17" r="6" fill="{c}" opacity=".85"/>')
body.append(f'<text x="{W/2}" y="21" text-anchor="middle" font-size="12" fill="{MUTE}" class="mono">giiibbbs@github: ~</text>')

# ---------- prompt line (typed command) ----------
PY = 58
prefix = "giiibbbs@github:~$ "
cmd = "neofetch"
t_cmd, d_cmd = 0.5, 0.72
body.append(f'<text x="{AX}" y="{PY}" font-size="{FS}" class="mono" xml:space="preserve" textLength="{(len(prefix)+len(cmd))*CW}" lengthAdjust="spacing">'
            f'<tspan fill="{GREEN}" font-weight="700">giiibbbs@github</tspan><tspan fill="{MUTE}">:~$ </tspan><tspan fill="{TXT}">{cmd}</tspan></text>')
cx = AX + len(prefix) * CW
body.append(f'<rect x="{cx - 2 + len(cmd)*CW}" y="{PY-11}" width="{len(cmd)*CW + 4}" height="15" fill="{BG}" '
            f'style="animation:t_cmd {d_cmd}s steps({len(cmd)},end) {t_cmd}s forwards"/>')
css.append(f'@keyframes t_cmd{{to{{transform:translateX({(len(cmd)+1)*CW}px)}}}}')
# cover starts at command start (x=cx-2): cover x must begin at cx-2; fix below
body[-1] = (f'<rect x="{cx}" y="{PY-11}" width="{(len(cmd)+1)*CW+6}" height="15" fill="{BG}" '
            f'style="animation:t_cmd {d_cmd}s steps({len(cmd)+1},end) {t_cmd}s forwards"/>')
body.append(f'<rect x="{cx}" y="{PY-10}" width="{CW}" height="14" fill="{GREEN}" '
            f'style="animation:cmove {d_cmd}s steps({len(cmd)+1},end) {t_cmd}s forwards,chide .01s linear {t_cmd+d_cmd+0.15}s forwards"/>')
css.append(f'@keyframes cmove{{to{{transform:translateX({(len(cmd)+1)*CW}px)}}}}')
css.append('@keyframes chide{to{opacity:0}}')

# ---------- ascii portrait: decrypt-scan ----------
T_A, STEP_A = 1.5, 0.03
glyphs = "01$#@%&*+=<>/\\|0123456789ABCDEF"
def scramble(row):
    return "".join(c if c == " " else random.choice(glyphs) for c in row)
for i, row in enumerate(ascii_rows):
    y = AY + FS_A + i * LH_A
    t = T_A + i * STEP_A
    tl = len(row) * CW_A
    common = f'x="{AX}" y="{y:.1f}" font-size="{FS_A}" xml:space="preserve" textLength="{tl:.1f}" lengthAdjust="spacing"'
    body.append(f'<text {common} class="mono sc" fill="{GREEN}" style="animation:sa .3s linear {t:.3f}s forwards">{esc(scramble(row))}</text>')
    body.append(f'<text {common} class="mono sc" fill="{GREEN}" style="animation:sb .3s linear {t:.3f}s forwards">{esc(scramble(row))}</text>')
    body.append(f'<text {common} class="mono rw" fill="{GREEN}" style="animation:rin .3s linear {t+0.15:.3f}s forwards">{esc(row)}</text>')
n_rows = len(ascii_rows)
A_H = n_rows * LH_A
body.append(f'<rect x="{AX-4}" y="{AY}" width="{A_COLS*CW_A+8:.0f}" height="2" fill="{GREEN}" opacity="0" '
            f'style="animation:scan {n_rows*STEP_A:.2f}s linear {T_A}s forwards"/>')
body.append(f'<rect x="{AX-4}" y="{AY-12}" width="{A_COLS*CW_A+8:.0f}" height="12" fill="url(#glow)" opacity="0" '
            f'style="animation:scan {n_rows*STEP_A:.2f}s linear {T_A}s forwards"/>')
css += ['@keyframes sa{0%{opacity:.85}49%{opacity:.85}50%{opacity:0}100%{opacity:0}}',
        '@keyframes sb{0%{opacity:0}49%{opacity:0}50%{opacity:.85}99%{opacity:.85}100%{opacity:0}}',
        '@keyframes rin{0%{opacity:0;fill:#EFFFF7}35%{opacity:1;fill:#EFFFF7}100%{opacity:1;fill:#00FF9C}}',
        f'@keyframes scan{{0%{{transform:translateY(0);opacity:0}}6%{{opacity:1}}94%{{opacity:1}}100%{{transform:translateY({A_H:.0f}px);opacity:0}}}}',
        '.sc,.rw{opacity:0}']

# ---------- info block ----------
def kv(k, v, width=COLS):
    pre = f". {k}: "
    n = max(2, width - len(pre) - 1 - len(v))
    return [(". ", "d"), (k + ":", "k"), (" ", ""), ("." * n, "d"), (" ", ""), (v, "v")]
def head(label):
    pre = f"- {label} "
    return [("- ", "h"), (label + " ", "h"), ("─" * (COLS - len(pre)), "r")]
def two(k1, v1, k2, v2):
    a = kv(k1, str(v1), 27); b = kv(k2, str(v2), 26)
    return a + [(" | ", "r")] + b

lines = [
    [("giiibbbs@github ", "u"), ("─" * (COLS - 16), "r")],
    None,
    kv("Name", "Gabriel Gabiliño"),
    kv("Role", "Aspiring Cybersecurity Professional"),
    kv("Host", "University of Batangas"),
    kv("Location", "Lipa City, Batangas, Philippines"),
    kv("Languages", "JavaScript, Java, TypeScript, HTML"),
    None,
    head("About"),
    [("Hello, I'm Gibs, an Aspiring Cybersecurity Professional", "v")],
    [("BSIT student at University of Batangas, Lipa City", "v")],
    None,
    head("Training"),
    [("+ ", "k"), ("Google Cybersecurity Professional Certificate", "v")],
    [("+ ", "k"), ("Google AI", "v")],
    [("+ ", "k"), ("TryHackMe Pre-Security", "v")],
    None,
    head("Contact"),
    kv("GitHub", "github.com/giiibbbs"),
    kv("Website", "coming soon"),
    None,
    head("GitHub Stats"),
    two("Repos", S["repos"], "Stars", S["stars"]),
    two("Followers", S["followers"], "Following", S["following"]),
    two("Contributions", S["contributions"], "Active days", S["active_days"]),
    two("Streak", S["streak"], "Best streak", S["best_streak"]),
]
cls_fill = {"u": f'fill="{GREEN}" font-weight="700"', "k": f'fill="{GREEN}"', "d": f'fill="{DIM}"', "v": f'fill="{TXT}"',
            "h": f'fill="{MAG}" font-weight="700"', "r": f'fill="{DIM}"', "": f'fill="{TXT}"'}
IY = int(AY + (len(ascii_rows)*LH_A - len(lines)*16)/2 + 16)
t = 1.75
last_end = t
for j, segs in enumerate(lines):
    if segs is None:
        continue
    y = IY + j * LH
    txt = "".join(s for s, _ in segs); n = len(txt)
    dur = min(0.22, max(0.10, n * 0.006))
    spans = "".join(f'<tspan {cls_fill[c]}>{esc(s)}</tspan>' for s, c in segs)
    body.append(f'<text x="{IX}" y="{y}" font-size="{FS}" class="mono" xml:space="preserve" textLength="{n*CW:.1f}" lengthAdjust="spacing">{spans}</text>')
    body.append(f'<rect x="{IX}" y="{y-12}" width="{(n+1)*CW+6:.1f}" height="17" fill="{BG}" style="animation:l{j} {dur:.2f}s steps({n+1},end) {t:.2f}s forwards"/>')
    css.append(f'@keyframes l{j}{{to{{transform:translateX({(n+1)*CW:.1f}px)}}}}')
    t += dur + 0.04
    last_end = t

# ---------- final prompt with blinking cursor ----------
FY = AY + n_rows * LH_A + 28
body.append(f'<text x="{AX}" y="{FY:.0f}" font-size="{FS}" class="mono" xml:space="preserve" opacity="0" '
            f'style="animation:show .01s linear {last_end:.2f}s forwards"><tspan fill="{GREEN}" font-weight="700">giiibbbs@github</tspan><tspan fill="{MUTE}">:~$ </tspan></text>')
body.append(f'<rect x="{AX+len(prefix)*CW:.1f}" y="{FY-10:.0f}" width="{CW}" height="14" fill="{GREEN}" opacity="0" '
            f'style="animation:blink 1.1s steps(1,end) {last_end:.2f}s infinite"/>')
css += ['@keyframes show{to{opacity:1}}', '@keyframes blink{0%,54%{opacity:1}55%,100%{opacity:0}}']

# ---------- CRT overlay ----------
body.append(f'<rect width="{W}" height="{H}" fill="url(#scan)" opacity=".5"/>')
body.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
body.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="none" stroke="#1F3029"/>')

defs = (f'<defs>{els[0]}'
        f'<linearGradient id="glow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GREEN}" stop-opacity="0"/><stop offset="1" stop-color="{GREEN}" stop-opacity=".35"/></linearGradient>'
        f'<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" y="2" fill="#000" opacity=".35"/></pattern>'
        f'<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".45"/></radialGradient>'
        f'</defs>')
style = ('.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono","DejaVu Sans Mono",monospace}'
         + "".join(css))
svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n'
       f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">'
       f'<title id="t">giiibbbs@github neofetch</title>'
       f'<desc id="d">Animated terminal: a green ASCII portrait of Gabriel Gabiliño decrypts on the left while profile info types out on the right.</desc>'
       f'{defs}<style>{style}</style><g clip-path="url(#win)">{"".join(body)}</g></svg>')
open(sys.argv[1], "w", encoding="utf-8").write(svg)
print("bytes:", len(svg.encode()), "anim ends ~", round(last_end, 2), "s")
