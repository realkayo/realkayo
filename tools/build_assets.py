"""Builds the manga/zine SVG assets of the profile README.

Usage:  python tools/build_assets.py <photo.jpg>
Writes assets/header.svg, assets/ch01..ch04.svg and assets/footer.svg.
"""
import base64
import html
import io
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)

LATIN = "'Arial Black','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono',Consolas,'Courier New',monospace"
JP = "'Yu Gothic','Hiragino Kaku Gothic ProN','Noto Sans JP',Meiryo,sans-serif"
INK = "#0b0b0b"
PAPER = "#f1efe9"

GRAIN = """
  <filter id="grain" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.6 1.05" result="a"/>
    <feComposite in="SourceGraphic" in2="a" operator="in"/>
  </filter>"""

TONE = """
  <pattern id="tone" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <circle cx="4.5" cy="4.5" r="2.1" fill="{ink}"/>
  </pattern>"""


def photo_data_uri(src: Path) -> str:
    img = Image.open(src).convert("L")
    w, h = img.size
    # keep only the photo, without the poster captions
    img = img.crop((int(w * 0.025), int(h * 0.19), int(w * 0.975), int(h * 0.815)))
    img = ImageOps.autocontrast(img, cutoff=2)
    img = img.convert("1")  # Floyd-Steinberg, 1-bit xerox look
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def speed_lines(cx, cy, n, r_in, r_out, color, width=1.6):
    import math
    import random

    rnd = random.Random(3)
    parts = []
    for i in range(n):
        a = (i / n) * math.tau + rnd.uniform(-0.02, 0.02)
        r0 = r_in + rnd.uniform(0, 40)
        x0, y0 = cx + math.cos(a) * r0, cy + math.sin(a) * r0
        x1, y1 = cx + math.cos(a) * r_out, cy + math.sin(a) * r_out
        sw = width * rnd.uniform(0.4, 1.8)
        parts.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke-width="{sw:.2f}"/>')
    return f'<g stroke="{color}" stroke-linecap="round">' + "".join(parts) + "</g>"


def burst(cx, cy, spikes, r1, r2):
    import math

    pts = []
    for i in range(spikes * 2):
        r = r2 if i % 2 == 0 else r1
        a = i * math.pi / spikes
        pts.append(f"{cx + math.cos(a) * r:.1f},{cy + math.sin(a) * r:.1f}")
    return " ".join(pts)


def header(photo: str) -> str:
    W, H = 1280, 560
    # panel A (poster), panel B (sfx), panel C (name) with a slanted gutter
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{GRAIN}{TONE.format(ink=INK)}
  <linearGradient id="fade" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="1"/>
  </linearGradient>
  <mask id="toneFade"><rect x="0" y="0" width="{W}" height="{H}" fill="url(#fade)"/></mask>
  <clipPath id="pA"><rect x="28" y="28" width="828" height="504"/></clipPath>
  <clipPath id="pB"><polygon points="878,28 1252,28 1252,300 878,346"/></clipPath>
  <clipPath id="pC"><polygon points="878,366 1252,320 1252,532 878,532"/></clipPath>
  <clipPath id="photo"><rect x="44" y="124" width="796" height="312"/></clipPath>
</defs>
<style>
  .lat {{ font-family: {LATIN}; font-weight: 900; }}
  .jp  {{ font-family: {JP}; font-weight: 900; }}
  .mono {{ font-family: {MONO}; font-weight: 700; }}
  .flicker {{ animation: flicker 5s steps(1) infinite; }}
  .shake {{ animation: shake 3.2s infinite; transform-origin: 442px 280px; }}
  .flash {{ animation: flash 3.2s infinite; opacity: 0; transform-origin: 590px 238px; }}
  .bang {{ animation: bang 3.2s infinite; transform-origin: 1065px 190px; }}
  .lines {{ animation: lines 3.2s infinite; transform-origin: 1065px 190px; }}
  .caret {{ animation: caret 1s steps(1) infinite; }}
  @keyframes flicker {{ 0%{{opacity:1}} 37%{{opacity:.86}} 39%{{opacity:1}} 71%{{opacity:.92}} 72%{{opacity:1}} }}
  @keyframes shake {{ 0%,6%,100%{{transform:translate(0,0)}} 1%{{transform:translate(-5px,3px)}} 2%{{transform:translate(4px,-3px)}} 3%{{transform:translate(-2px,2px)}} 4%{{transform:translate(1px,-1px)}} }}
  @keyframes flash {{ 0%{{opacity:0;transform:scale(.3)}} 1%{{opacity:1;transform:scale(1.15)}} 4%{{opacity:1;transform:scale(1)}} 7%,100%{{opacity:0;transform:scale(.9)}} }}
  @keyframes bang {{ 0%{{transform:scale(.4) rotate(-8deg);opacity:0}} 2%{{transform:scale(1.25) rotate(-8deg);opacity:1}} 6%,100%{{transform:scale(1) rotate(-8deg);opacity:1}} }}
  @keyframes lines {{ 0%{{transform:scale(1.4)}} 8%,100%{{transform:scale(1)}} }}
  @keyframes caret {{ 0%{{opacity:1}} 50%{{opacity:0}} }}
</style>

<rect width="{W}" height="{H}" fill="{PAPER}"/>

<!-- panel A : the poster -->
<g clip-path="url(#pA)">
  <rect x="28" y="28" width="828" height="504" fill="#fff"/>
  <text x="442" y="100" text-anchor="middle" class="lat" font-size="62" fill="{INK}" textLength="790" lengthAdjust="spacingAndGlyphs">SOMETIMES YOU NEED</text>
  <g class="shake">
    <g clip-path="url(#photo)" class="flicker">
      <image href="{photo}" x="44" y="80" width="796" height="400" preserveAspectRatio="xMidYMid slice"/>
    </g>
    <g class="flash">
      <polygon points="{burst(590, 238, 11, 18, 62)}" fill="#fff" stroke="{INK}" stroke-width="3"/>
      <polygon points="{burst(590, 238, 9, 8, 30)}" fill="{INK}"/>
    </g>
  </g>
  <rect x="44" y="124" width="796" height="312" fill="none" stroke="{INK}" stroke-width="4"/>
  <text x="442" y="512" text-anchor="middle" class="lat" font-size="62" fill="{INK}" textLength="790" lengthAdjust="spacingAndGlyphs">TO PUSH IT ALL OUT</text>
</g>
<rect x="28" y="28" width="828" height="504" fill="none" stroke="{INK}" stroke-width="6"/>

<!-- panel B : sound effect -->
<g clip-path="url(#pB)">
  <rect x="870" y="20" width="400" height="340" fill="{INK}"/>
  <g class="lines">{speed_lines(1065, 190, 120, 70, 330, "#fff")}</g>
  <g class="bang">
    <text x="1065" y="222" text-anchor="middle" class="jp" font-size="104" fill="#fff" stroke="{INK}" stroke-width="14" paint-order="stroke" letter-spacing="-4">バン!!</text>
  </g>
  <text x="1238" y="56" text-anchor="end" class="mono" font-size="15" fill="#fff" letter-spacing="2">git push --force</text>
</g>
<polygon points="878,28 1252,28 1252,300 878,346" fill="none" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>

<!-- panel C : name -->
<g clip-path="url(#pC)">
  <rect x="870" y="310" width="400" height="230" fill="#fff"/>
  <rect x="870" y="310" width="400" height="230" fill="url(#tone)" mask="url(#toneFade)" opacity=".9"/>
  <text x="900" y="436" class="lat" font-size="49" fill="{INK}" letter-spacing="-1">REALKAYO<tspan class="caret">_</tspan></text>
  <rect x="900" y="452" width="214" height="30" fill="{INK}"/>
  <text x="910" y="473" class="mono" font-size="15" fill="#fff" letter-spacing="1.5">windows · rust · ps1</text>
  <text x="902" y="512" class="jp" font-size="17" fill="{INK}" letter-spacing="3">全部出し切れ。</text>
</g>
<polygon points="878,366 1252,320 1252,532 878,532" fill="none" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>

<!-- paper grain over everything -->
<rect width="{W}" height="{H}" fill="{INK}" filter="url(#grain)" opacity=".16"/>
</svg>
"""


def chapter(num: int, kanji: str, title: str, sub: str) -> str:
    W, H = 1280, 120
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{GRAIN}{TONE.format(ink=INK)}
  <linearGradient id="fade" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".55" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="1"/>
  </linearGradient>
  <mask id="toneFade"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
</defs>
<style>
  .lat {{ font-family: {LATIN}; font-weight: 900; }}
  .jp  {{ font-family: {JP}; font-weight: 900; }}
  .mono {{ font-family: {MONO}; font-weight: 700; }}
  .slide {{ animation: slide 1.1s cubic-bezier(.2,.9,.2,1) both; }}
  @keyframes slide {{ from {{ transform: translateX(-40px); opacity: 0; }} to {{ transform: none; opacity: 1; }} }}
</style>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<rect x="4" y="10" width="{W - 8}" height="{H - 20}" fill="#fff" stroke="{INK}" stroke-width="5"/>
<rect x="4" y="10" width="{W - 8}" height="{H - 20}" fill="url(#tone)" mask="url(#toneFade)"/>
<polygon points="4,10 236,10 206,110 4,110" fill="{INK}"/>
<text x="26" y="58" class="mono" font-size="15" fill="#fff" letter-spacing="3">CHAPTER</text>
<text x="26" y="98" class="lat" font-size="40" fill="#fff">{num:02d}</text>
<text x="108" y="96" class="jp" font-size="30" fill="#fff">{kanji}</text>
<g class="slide">
  <text x="262" y="74" class="lat" font-size="44" fill="{INK}" letter-spacing="1">{html.escape(title)}</text>
  <text x="264" y="98" class="mono" font-size="14" fill="{INK}" letter-spacing="3">{html.escape(sub)}</text>
</g>
<rect width="{W}" height="{H}" fill="{INK}" filter="url(#grain)" opacity=".14"/>
</svg>
"""


def footer() -> str:
    W, H = 1280, 140
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{GRAIN}</defs>
<style>
  .lat {{ font-family: {LATIN}; font-weight: 900; }}
  .jp  {{ font-family: {JP}; font-weight: 900; }}
  .push {{ animation: push 1.6s ease-in-out infinite; }}
  @keyframes push {{ 0%,100% {{ transform: translateX(0); }} 50% {{ transform: translateX(14px); }} }}
</style>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<text x="1236" y="96" text-anchor="end" class="jp" font-size="58" fill="{INK}">つづく</text>
<g class="push">
  <polygon points="40,42 700,42 700,22 770,70 700,118 700,98 40,98" fill="{INK}"/>
  <text x="74" y="84" class="lat" font-size="36" fill="{PAPER}" letter-spacing="2">TO BE CONTINUED</text>
</g>
<rect width="{W}" height="{H}" fill="{INK}" filter="url(#grain)" opacity=".14"/>
</svg>
"""


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    (OUT / "header.svg").write_text(header(photo_data_uri(Path(sys.argv[1]))), encoding="utf-8")
    chapters = [
        (1, "第一話", "WHO'S BEHIND THE SCREEN", "// THE PROTAGONIST"),
        (2, "第二話", "CURRENTLY BUILDING", "// ONGOING ARCS"),
        (3, "第三話", "WEAPONS OF CHOICE", "// STACK & TOOLS"),
        (4, "第四話", "THE NUMBERS", "// STATS, AUTO-UPDATED DAILY"),
        (5, "第五話", "SIDE STORIES", "// RECENT ACTIVITY & A PAGE OF MY CODE"),
    ]
    for n, k, t, s in chapters:
        (OUT / f"ch{n:02d}.svg").write_text(chapter(n, k, t, s), encoding="utf-8")
    (OUT / "footer.svg").write_text(footer(), encoding="utf-8")
    for f in sorted(OUT.glob("*.svg")):
        print(f"{f.name:12} {f.stat().st_size / 1024:7.1f} KB")


if __name__ == "__main__":
    main()
