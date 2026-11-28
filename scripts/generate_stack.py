"""Build stack.svg (THE UNDERVERSE) from data.json + stack.config.json.

stdlib only; Pillow is used (if installed) just to shrink the centerpiece image.
usage: generate_stack.py [out.svg] [data.json]      env SAMPLE=1 -> preview with sample label
"""
import base64, json, math, os, random, sys
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
CFG = json.load(open(os.path.join(ROOT, "stack.config.json")))
ICONS = json.load(open(os.path.join(HERE, "icons.json")))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "stack.svg")
DPATH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "data.json")
try:
    DATA = json.load(open(DPATH))
except FileNotFoundError:
    DATA = {"languages": {}, "tools": {}, "scanned": 0}
SAMPLE = bool(os.environ.get("SAMPLE"))
ROOT_OVERRIDE = os.environ.get("ASSET_ROOT")  # for local tests

BG, GREEN, GOLD, MAG = "#070B09", "#00FF9C", "#C9A24B", "#FF2E88"
GLINT, DIM, MUTE, TXT = "#C4FFE6", "#3F5A4B", "#7E9186", "#E3F1EA"
W = 880
HDR = CFG.get("header", {})
CEN = CFG.get("center", {})
BW, BH = CEN.get("width", 340), CEN.get("height", 440)
HANDS = CEN.get("hands", {"left": [0.08, 0.82], "right": [0.92, 0.82]})

ALIAS = {"Java": "openjdk", "HTML": "html5", "CSS": "css", "SCSS": "sass", "Jupyter Notebook": "jupyter",
         "C++": "cplusplus", "Shell": "gnubash", "PLpgSQL": "postgresql", "Vue": "vuedotjs", "Blade": "laravel"}
LABEL = {"openjdk": "Java", "html5": "HTML", "css": "CSS", "gnubash": "Shell", "cplusplus": "C++",
         "javascript": "JavaScript", "typescript": "TypeScript", "androidstudio": "Android Studio",
         "googlesheets": "Sheets", "nodedotjs": "Node.js", "scikitlearn": "scikit-learn",
         "jupyter": "Jupyter", "tailwindcss": "Tailwind", "githubactions": "Actions",
         "apachemaven": "Maven", "springboot": "Spring", "nextdotjs": "Next.js", "vuedotjs": "Vue"}


def lum(h):
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255


def languages():
    langs = {k: v for k, v in DATA.get("languages", {}).items() if k not in CFG.get("hide_languages", [])}
    total = sum(langs.values()) or 1
    out = []
    for name, b in sorted(langs.items(), key=lambda kv: -kv[1]):
        pct = 100 * b / total
        if pct < CFG.get("min_percent", 1.0):
            continue
        slug = ALIAS.get(name, name.lower().replace("+", "p").replace(" ", "").replace("#", "sharp"))
        out.append({"name": name, "slug": slug if slug in ICONS else None, "sub": f"{pct:.0f}%"})
        if len(out) >= CFG.get("max_languages", 6):
            break
    return out


def tools():
    hide = set(CFG.get("tools_hide", []))
    ranked = [t for t, _ in sorted(DATA.get("tools", {}).items(), key=lambda kv: (-kv[1], kv[0])) if t not in hide]
    extra = [t for t in CFG.get("tools_extra", [])]
    slugs = list(dict.fromkeys(extra + ranked))[:CFG.get("max_tools", 6)]
    out = []
    for t in slugs:
        if isinstance(t, dict):
            out.append({"name": t["label"], "slug": t.get("slug") if t.get("slug") in ICONS else None, "sub": ""})
        else:
            out.append({"name": LABEL.get(t, ICONS.get(t, {}).get("t", t)), "slug": t if t in ICONS else None, "sub": ""})
    return out


L, R = languages(), tools()
EMPTY = not L and not R
GHOST = 5
if EMPTY:
    L = [{"name": "···", "slug": None, "sub": "", "ghost": True} for _ in range(GHOST)]
    R = [{"name": "···", "slug": None, "sub": "", "ghost": True} for _ in range(GHOST)]

# ---------------- geometry -------------------------------------------------
CX = W / 2
PITCH, TILE = 78, 48
BX, BY = CX - BW / 2, 62                         # centerpiece box
MID = BY + BH / 2 + 30
H = int(BY + BH + 74)
HL = (BX + HANDS["left"][0] * BW, BY + HANDS["left"][1] * BH)
HR = (BX + HANDS["right"][0] * BW, BY + HANDS["right"][1] * BH)
rnd = random.Random(11)
ANIM = CFG.get("animated", False)   # False = fully static banner (no motion, no background effects)


def positions(n, side):
    y0 = MID - PITCH * (n - 1) / 2
    pts = []
    for i in range(n):
        t = (i + 0.5) / n
        off = 66 + 72 * math.sin(math.pi * t)
        pts.append((off if side == "L" else W - off, y0 + i * PITCH))
    return pts


PL, PR = positions(len(L), "L"), positions(len(R), "R")

css = f"""
text{{font-family:'DejaVu Sans Mono','SFMono-Regular',Menlo,Consolas,monospace}}
.base{{fill:none;stroke:{GREEN};stroke-linecap:round;opacity:.13}}
.amb{{fill:none;stroke:{GREEN};stroke-linecap:round;opacity:.10}}
.flow{{fill:none;stroke:{GREEN};stroke-linecap:round;animation:flow 2.8s linear infinite}}
.gflow{{fill:none;stroke:{GOLD};stroke-linecap:round;opacity:.7;animation:flow 3.6s linear infinite}}
.aflow{{fill:none;stroke:{GREEN};stroke-linecap:round;opacity:.28;animation:flow 5s linear infinite}}
@keyframes flow{{to{{stroke-dashoffset:-64}}}}
@keyframes pulse{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}
@keyframes drift{{0%{{opacity:0;transform:translateY(0)}}15%{{opacity:.9}}100%{{opacity:0;transform:translateY(-46px)}}}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
@keyframes spinr{{to{{transform:rotate(-360deg)}}}}
@keyframes cur{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
.tile{{animation:pulse 3.4s ease-in-out infinite}}
.halo{{animation:pulse 4.2s ease-in-out infinite}}
.pt{{animation:drift 7s ease-in infinite}}
.ring{{transform-box:fill-box;transform-origin:center;animation:spin 70s linear infinite}}
.ringr{{transform-box:fill-box;transform-origin:center;animation:spinr 110s linear infinite}}
.cur{{animation:cur 1s steps(1) infinite}}
.fl{{transform-box:fill-box;transform-origin:50% 100%;animation:flick 1.1s ease-in-out infinite}}
@keyframes flick{{0%,100%{{transform:scale(1,1) skewX(0);opacity:.85}}25%{{transform:scale(.82,1.28) skewX(7deg);opacity:1}}55%{{transform:scale(1.12,.84) skewX(-6deg);opacity:.7}}80%{{transform:scale(.92,1.15) skewX(4deg);opacity:.95}}}}
.em{{animation:emb 2.4s ease-out infinite}}
.emb{{animation:embb 2.9s ease-out infinite}}
@keyframes emb{{0%{{opacity:0;transform:translate(0,0)}}15%{{opacity:1}}100%{{opacity:0;transform:translate(14px,-62px)}}}}
@keyframes embb{{0%{{opacity:0;transform:translate(0,0)}}15%{{opacity:1}}100%{{opacity:0;transform:translate(-16px,-70px)}}}}
@media (max-width:520px){{.cap{{display:none}}}}
"""

defs = f"""
<radialGradient id="glow" cx="50%" cy="50%" r="50%">
 <stop offset="0" stop-color="{GREEN}" stop-opacity=".30"/><stop offset=".5" stop-color="{GREEN}" stop-opacity=".07"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>
<radialGradient id="gold" cx="50%" cy="50%" r="50%">
 <stop offset="0" stop-color="{GOLD}" stop-opacity=".18"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
<radialGradient id="orb" cx="50%" cy="50%" r="50%">
 <stop offset="0" stop-color="{GLINT}"/><stop offset=".35" stop-color="{GREEN}" stop-opacity=".9"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>
<linearGradient id="fv" x1="0" y1="0" x2="0" y2="1">
 <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".07" stop-color="#fff"/><stop offset=".86" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="fh" x1="0" y1="0" x2="1" y2="0">
 <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".08" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="mv" maskUnits="userSpaceOnUse" x="{BX}" y="{BY}" width="{BW}" height="{BH}"><rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" fill="url(#fv)"/></mask>
<mask id="mh" maskUnits="userSpaceOnUse" x="{BX}" y="{BY}" width="{BW}" height="{BH}"><rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" fill="url(#fh)"/></mask>
<linearGradient id="fire" x1="0" y1="1" x2="0" y2="0">
 <stop offset="0" stop-color="#00FF9C" stop-opacity=".95"/><stop offset=".45" stop-color="#37FF8B" stop-opacity=".75"/><stop offset="1" stop-color="#C4FFE6" stop-opacity="0"/></linearGradient>
<filter id="fblur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="1.6"/></filter>
<filter id="blur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="4"/></filter>
"""


def pathd(a, b, side, bend=0.0, dy=0.0):
    (hx, hy), (tx, ty) = a, b
    d = abs(hx - tx)
    s = -1 if side == "L" else 1
    c1 = (hx + s * d * 0.55, hy + (ty - hy) * 0.06 + dy)
    c2 = (tx - s * d * 0.45, ty + dy * 0.5 + bend)
    return f"M{hx:.1f},{hy:.1f} C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {tx:.1f},{ty:.1f}"


strand, ambient, pulses = [], [], []


def tile_strands(items, pts, hand, side):
    for k, ((x, y), it) in enumerate(zip(pts, items)):
        tx = x + (TILE / 2 + 1 if side == "L" else -(TILE / 2 + 1))
        ghost = it.get("ghost")
        p0 = pathd(hand, (tx, y), side)
        strand.append(f'<path class="base" stroke-width="4.4" {"" if ANIM else "style=\'opacity:.22\' "}d="{p0}"/>')
        if ghost:
            continue
        if not ANIM:   # static: one soft glow line + one thin bright line, no motion
            strand.append(f'<path fill="none" stroke="{GREEN}" stroke-opacity=".75" stroke-width="1.4" stroke-linecap="round" d="{p0}"/>')
            continue
        p1 = pathd(hand, (tx, y), side, dy=-5)
        p2 = pathd(hand, (tx, y), side, dy=6, bend=3)
        dl = f"-{(k * 0.41) % 2.8:.2f}s"
        strand.append(f'<path class="flow" stroke-width="1.7" stroke-dasharray="8 56" style="animation-delay:{dl}" d="{p0}"/>')
        strand.append(f'<path class="gflow" stroke-width="1.1" stroke-dasharray="4 60" style="animation-delay:-{(k * 0.7 + 1) % 3.6:.2f}s" d="{p1}"/>')
        strand.append(f'<path class="aflow" stroke-width="1" stroke-dasharray="3 29" d="{p2}"/>')
        pulses.append(f'<circle r="2.6" fill="{GLINT}"><animateMotion dur="{3.0 + (k % 3) * 0.5:.1f}s" begin="-{k * 0.6:.1f}s" repeatCount="indefinite" path="{p0}"/></circle>')


def ambient_strands(hand, side):
    for i in range(9):
        ex = rnd.uniform(-10, 40) if side == "L" else rnd.uniform(W - 40, W + 10)
        ey = rnd.uniform(70, H - 40)
        p = pathd(hand, (ex, ey), side, dy=rnd.uniform(-30, 30), bend=rnd.uniform(-40, 40))
        ambient.append(f'<path class="amb" stroke-width="{rnd.uniform(.8, 2.2):.1f}" d="{p}"/>')
        if i % 3 == 0:
            ambient.append(f'<path class="aflow" stroke-width="1" stroke-dasharray="3 61" style="animation-delay:-{rnd.uniform(0, 5):.1f}s" d="{p}"/>')


if ANIM:
    ambient_strands(HL, "L")
    ambient_strands(HR, "R")
tile_strands(L, PL, HL, "L")
tile_strands(R, PR, HR, "R")


def tile(it, x, y, k):
    ghost = it.get("ghost")
    stroke = "#1B3326" if ghost else "#1F4A35"
    dash = ' stroke-dasharray="3 4"' if ghost else ""
    g = [(f'<g class="tile" style="animation-delay:-{(k * 0.53) % 3.4:.2f}s">' if ANIM else "<g>"),
         f'<rect x="{x - TILE / 2 - 3:.1f}" y="{y - TILE / 2 - 3:.1f}" width="{TILE + 6}" height="{TILE + 6}" rx="14" fill="none" stroke="{GOLD}" stroke-opacity="{.12 if ghost else .38}" stroke-width=".8"/>',
         f'<rect x="{x - TILE / 2:.1f}" y="{y - TILE / 2:.1f}" width="{TILE}" height="{TILE}" rx="11" fill="#0E1913" stroke="{stroke}" stroke-width="1.3"{dash}/>']
    if it["slug"]:
        ic = ICONS[it["slug"]]
        col = TXT if lum(ic["h"]) < 0.3 else "#" + ic["h"]
        g.append(f'<path transform="translate({x - 14.4:.1f},{y - 14.4:.1f}) scale(1.2)" fill="{col}" d="{ic["p"]}"/>')
    elif not ghost:
        w = it["name"].split()
        txt = "".join(p[0] for p in w)[:2] if len(w) > 1 else it["name"][:2]
        g.append(f'<text x="{x:.1f}" y="{y + 5:.1f}" text-anchor="middle" font-size="15" font-weight="700" fill="{GREEN}">{escape(txt)}</text>')
    g.append("</g>")
    if not ghost:
        g.append(f'<text x="{x:.1f}" y="{y + 40:.1f}" text-anchor="middle" font-size="11.5" fill="{TXT}">{escape(it["name"])}</text>')
        if it["sub"]:
            g.append(f'<text x="{x:.1f}" y="{y + 53:.1f}" text-anchor="middle" font-size="10.5" fill="{GREEN}">{escape(it["sub"])}</text>')
    return "".join(g)


tiles = "".join(tile(it, x, y, k) for k, (it, (x, y)) in enumerate(zip(L + R, PL + PR)))

# ---------------- centerpiece -----------------------------------------------
def embed_image():
    rel = CEN.get("file", "assets/center.png")
    base = ROOT_OVERRIDE or ROOT
    path = os.path.join(base, rel)
    if not os.path.isfile(path):
        for ext in ("png", "webp", "jpg", "jpeg"):
            alt = os.path.join(base, "assets", "center." + ext)
            if os.path.isfile(alt):
                path = alt
                break
        else:
            return None
    raw = open(path, "rb").read()
    mime = {"png": "image/png", "webp": "image/webp", "jpg": "image/jpeg", "jpeg": "image/jpeg"}.get(path.rsplit(".", 1)[-1].lower(), "image/png")
    try:  # shrink to 2x of the box: crisp on retina, keeps the svg small
        import io
        from PIL import Image
        im = Image.open(io.BytesIO(raw))
        im.thumbnail((BW * 2, BH * 2))
        buf = io.BytesIO()
        if im.mode in ("RGBA", "LA", "P"):
            rgba = im.convert("RGBA")
            rgba.save(buf, "PNG", optimize=True); mime = "image/png"
            if len(buf.getvalue()) > 250_000:  # pixel-art friendly: 256-colour palette keeps alpha, ~4x smaller
                q = io.BytesIO()
                rgba.quantize(colors=256, method=Image.FASTOCTREE, dither=Image.Dither.NONE).save(q, "PNG", optimize=True)
                if len(q.getvalue()) < len(buf.getvalue()):
                    buf = q
        else:
            im.convert("RGB").save(buf, "JPEG", quality=86, optimize=True); mime = "image/jpeg"
        raw = buf.getvalue()
    except Exception as e:
        print("Pillow resize skipped:", e, file=sys.stderr)
    if len(raw) > 900_000:
        print("WARNING: center image is large (%d KB); use a smaller file" % (len(raw) // 1024), file=sys.stderr)
    return f"data:{mime};base64,{base64.b64encode(raw).decode()}"


def embed_background():
    b = CFG.get("background")
    if not b:
        return None
    path = os.path.join(ROOT_OVERRIDE or ROOT, b.get("file", "assets/background.jpg"))
    if not os.path.isfile(path):
        return None
    try:
        import io
        from PIL import Image
        im = Image.open(path).convert("RGB")
        im.thumbnail((b.get("max_width", 1100), 1100))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=72, optimize=True, progressive=True)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    except Exception as e:
        print("background skipped (needs Pillow):", e, file=sys.stderr)
        return None


BGURI = embed_background()
DIM_A = (CFG.get("background") or {}).get("dim", 0.25)
bgimg = (f'<clipPath id="rc"><rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12"/></clipPath>'
         f'<g clip-path="url(#rc)"><image href="{BGURI}" x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>'
         f'<rect width="{W}" height="{H}" fill="{BG}" fill-opacity="{DIM_A}"/></g>') if BGURI else ""

uri = embed_image()
cx0, cy0 = BX, BY
if uri:
    fade = ' mask="url(#mv)"' if CEN.get("fade_edges", True) else ""
    fadeh = ' mask="url(#mh)"' if CEN.get("fade_edges", True) else ""
    center = (f'<g{fadeh}><g{fade}><image href="{uri}" x="{BX}" y="{BY}" width="{BW}" height="{BH}" preserveAspectRatio="xMidYMax meet"/></g></g>')
else:
    sx, sy = CX, BY
    center = f"""
<g opacity=".95">
 <rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" rx="14" fill="#0B130F" fill-opacity=".55" stroke="{GOLD}" stroke-opacity=".35" stroke-dasharray="6 6"/>
 <g fill="#122219" stroke="{GREEN}" stroke-opacity=".35" stroke-width="1.2">
  <path d="M{sx - 128},{BY + BH} C{sx - 128},{BY + 300} {sx - 96},{BY + 262} {sx - 50},{BY + 250} L{sx + 50},{BY + 250} C{sx + 96},{BY + 262} {sx + 128},{BY + 300} {sx + 128},{BY + BH} Z"/>
  <rect x="{sx - 17}" y="{BY + 214}" width="34" height="42" rx="12"/>
  <ellipse cx="{sx}" cy="{BY + 160}" rx="50" ry="62"/>
 </g>
 <text x="{sx}" y="{BY + 156}" text-anchor="middle" font-size="12" font-weight="700" fill="{GOLD}">YOUR IMAGE</text>
 <text x="{sx}" y="{BY + 172}" text-anchor="middle" font-size="10" fill="{MUTE}">{BW * 2}×{BH * 2} png</text>
 <text x="{sx}" y="{BY + 60}" text-anchor="middle" font-size="10.5" fill="{MUTE}">assets/center.png</text>
 <text x="{sx}" y="{BY + 76}" text-anchor="middle" font-size="9.5" fill="{DIM}">transparent background works best</text>
</g>"""

# gold corner brackets (always shown, frame the centerpiece)
def bracket(x, y, dx, dy):
    return f'<path d="M{x},{y + dy * 20} L{x},{y} L{x + dx * 20},{y}" fill="none" stroke="{GOLD}" stroke-width="1.4" stroke-opacity=".85"/>'


brackets = (bracket(BX - 8, BY - 8, 1, 1) + bracket(BX + BW + 8, BY - 8, -1, 1) +
            bracket(BX - 8, BY + BH + 8, 1, -1) + bracket(BX + BW + 8, BY + BH + 8, -1, -1))

# hand orbs: where the strands are actually held
def orb(p, k):
    return (f'<circle class="halo" cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="22" fill="url(#orb)" style="animation-delay:-{k}s"/>'
            f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="4.2" fill="{GLINT}"/>'
            f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="8.5" fill="none" stroke="{GOLD}" stroke-opacity=".7" stroke-width="1"/>')


def fire(p, seed):
    r = random.Random(seed)
    out = [f'<g transform="translate({p[0]:.1f},{p[1] - 4:.1f})" style="mix-blend-mode:screen" filter="url(#fblur)">']
    for i in range(9):
        ang = -58 + i * 14.5 + r.uniform(-5, 5)
        sc = r.uniform(.8, 1.5) * (1.25 - abs(ang) / 120)
        out.append(f'<g transform="rotate({ang:.1f}) scale({sc:.2f})"><path class="fl" style="animation-duration:{r.uniform(.8, 1.5):.2f}s;animation-delay:-{r.uniform(0, 1.5):.2f}s" '
                   f'fill="url(#fire)" d="M0,0 C-7,-9 -6,-22 0,-38 C6,-22 7,-9 0,0Z"/></g>')
    out.append("</g>")
    for i in range(10):
        ex, ey = p[0] + r.uniform(-22, 22), p[1] + r.uniform(-30, 6)
        cl = "em" if i % 2 else "emb"
        col = GOLD if i % 5 == 0 else GLINT
        out.append(f'<circle class="{cl}" cx="{ex:.1f}" cy="{ey:.1f}" r="{r.choice([1, 1.3, 1.7]):.1f}" fill="{col}" style="animation-delay:-{r.uniform(0, 2.9):.1f}s"/>')
    return "".join(out)


orbs = (fire(HL, 3) + fire(HR, 8) + orb(HL, 0) + orb(HR, 1.6)) if ANIM else ""

# rings + particles
rings = (f'<g><circle class="ring" cx="{CX}" cy="{MID}" r="{BH * .5 + 52:.0f}" fill="none" stroke="{GOLD}" stroke-opacity=".22" stroke-dasharray="2 9"/>'
         f'<circle class="ringr" cx="{CX}" cy="{MID}" r="{BH * .5 + 80:.0f}" fill="none" stroke="{GREEN}" stroke-opacity=".12" stroke-dasharray="14 10"/></g>')
parts = []
for i in range(46):
    x, y = rnd.uniform(20, W - 20), rnd.uniform(70, H - 60)
    r = rnd.choice([.8, 1, 1.3, 1.7])
    col = GOLD if i % 4 == 0 else GREEN
    parts.append(f'<circle class="pt" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" style="animation-duration:{rnd.uniform(5, 11):.1f}s;animation-delay:-{rnd.uniform(0, 11):.1f}s"/>')

# ---------------- header / footer -------------------------------------------
title = escape(HDR.get("title", "THE UNDERVERSE"))
sub = escape(HDR.get("subtitle", ""))
prompt = escape(HDR.get("prompt", "giiibbbs@github: ~$ ./underverse --sync"))
nl, nt = len([i for i in L if not i.get("ghost")]), len([i for i in R if not i.get("ghost")])
if EMPTY:
    foot = "awaiting first sync — run the “Update profile banners” workflow"
else:
    top = next((f"{i['name']} {i['sub']}" for i in L), "")
    foot = f"{DATA.get('scanned', 0)} repos scanned · {nl} languages detected · {nt} tools detected" + (f" · top: {top}" if top else "")
if SAMPLE:
    foot = "SAMPLE DATA — design preview only · " + foot

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" xml:space="preserve">
<title>The Underverse — tech stack, auto-synced from my GitHub repos</title>
<defs>{defs}</defs>
<style>{css}</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{BG}" stroke="#16251D"/>
{bgimg}
{('<ellipse cx="%s" cy="%s" rx="360" ry="%d" fill="url(#glow)"/>' % (CX, MID, BH * .62)) if ANIM else ''}
{rings if ANIM else ''}
{''.join(ambient)}
<rect x=".5" y=".5" width="{W - 1}" height="34" rx="12" fill="#0B120E"/><rect x=".5" y="22" width="{W - 1}" height="13" fill="#0B120E"/>
<circle cx="22" cy="18" r="5.5" fill="#C0453F"/><circle cx="42" cy="18" r="5.5" fill="#C99A2E"/><circle cx="62" cy="18" r="5.5" fill="#2FA84F"/>
<text x="{CX}" y="22" text-anchor="middle" font-size="12" fill="{MUTE}">{prompt}</text>
{''.join(strand)}
{center}
{''.join(pulses) if ANIM else ''}
{orbs}
{tiles}
{''.join(parts) if ANIM else ''}
</svg>"""
open(OUT, "w", encoding="utf-8").write(svg)
print("wrote", OUT, len(svg), "bytes;", nl, "langs,", nt, "tools; H =", H)
