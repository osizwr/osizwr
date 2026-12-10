"""Generate dark/light banner + talker SVGs for the GitHub profile README."""
import os, sys
from xml.sax.saxutils import escape

OUT = sys.argv[1]
os.makedirs(f"{OUT}/assets", exist_ok=True)

THEMES = {
    "dark":  dict(bg="#0d1117", card="#161b22", border="#30363d", text="#e6edf3", muted="#8b949e",
                  accent="#f5b301", accent2="#2f81f7", skin="#f1c7a0", ink="#0d1117"),
    "light": dict(bg="#ffffff", card="#f6f8fa", border="#d0d7de", text="#1f2328", muted="#59636e",
                  accent="#e3a008", accent2="#0969da", skin="#f1c7a0", ink="#1f2328"),
}
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

# ---------- talker ----------
MESSAGES = [
    ("Hey! I'm Marvin.", "I build the web side of Safety Systems."),
    ("Laravel, PHP and MySQL by day:", "portals, shops and training sites."),
    ("After hours: a Ragnarok Online", "client for Android, written in Rust."),
    ("Most of it built with Claude Code.", "Have a look around below."),
]
CYCLE = 16.0          # seconds for all messages
SLOT = CYCLE / len(MESSAGES)
CPS = 28              # typed characters per second
FS = 19               # bubble font size
CHAR_W = FS * 0.61    # monospace advance width estimate
TX, TY1, TY2 = 262, 112, 146


def kt(*secs):
    return ";".join(f"{min(s / CYCLE, 1):.4f}" for s in secs)


def talker(t):
    clips, texts, talk_windows = [], [], []
    for i, (l1, l2) in enumerate(MESSAGES):
        a = i * SLOT
        end = a + SLOT - 0.25
        d1, d2 = len(l1) / CPS, len(l2) / CPS
        for j, (line, y, start, dur) in enumerate(((l1, TY1, a, d1), (l2, TY2, a + d1 + 0.15, d2))):
            w = len(line) * CHAR_W + 6
            cid = f"c{i}{j}"
            # width: 0 until start, grows to w, holds, snaps to 0 at end
            clips.append(
                f'<clipPath id="{cid}"><rect x="{TX - 2}" y="{y - FS - 4}" height="{FS + 12}" width="0">'
                f'<animate attributeName="width" dur="{CYCLE}s" repeatCount="indefinite" calcMode="linear" '
                f'values="0;0;{w:.0f};{w:.0f};0;0" keyTimes="0;{kt(start, start + dur, end, end)};1"/>'
                f"</rect></clipPath>")
            texts.append(f'<text x="{TX}" y="{y}" clip-path="url(#{cid})" class="{"l1" if j == 0 else "l2"}">'
                         f"{escape(line)}</text>")
        talk_windows.append((a, a + d1 + 0.15 + d2))

    # talking mouth visible only while typing (discrete on/off)
    times, vals = [0.0], ["0"]
    for s, e in talk_windows:
        times += [s, e]
        vals += ["1", "0"]
    if times[1] == 0.0:          # first window starts at 0 → drop the leading "off"
        times, vals = times[1:], vals[1:]
    talk_kt = ";".join(f"{x / CYCLE:.4f}" for x in times)
    talk_vals = ";".join(vals)
    caret_x = TX

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="230" viewBox="0 0 860 230" role="img" aria-label="Animated cartoon of Marvin in a hard hat, saying: {escape(" ".join(" ".join(m) for m in MESSAGES))}">
<title>Marvin says hi</title>
<style>
  .l1 {{ font: 600 {FS}px {MONO}; fill: {t["text"]}; }}
  .l2 {{ font: 400 {FS}px {MONO}; fill: {t["muted"]}; }}
  .tag {{ font: 600 12px {SANS}; fill: {t["muted"]}; letter-spacing: 2px; }}
  .bob {{ animation: bob 3.2s ease-in-out infinite; transform-origin: 120px 120px; }}
  @keyframes bob {{ 0%,100% {{ transform: translateY(0) rotate(0deg); }} 50% {{ transform: translateY(-4px) rotate(-2deg); }} }}
  .caret {{ animation: blink 1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ .bob, .caret {{ animation: none; }} }}
</style>
<defs>{"".join(clips)}</defs>

<rect x="1" y="1" width="858" height="228" rx="16" fill="{t["card"]}" stroke="{t["border"]}"/>

<!-- character -->
<g class="bob">
  <ellipse cx="120" cy="205" rx="52" ry="8" fill="{t["border"]}" opacity=".6"/>
  <path d="M62 200 q58 -58 116 0 z" fill="{t["accent2"]}"/>
  <path d="M104 160 l16 18 l16 -18 z" fill="{t["card"]}"/>
  <circle cx="120" cy="118" r="46" fill="{t["skin"]}"/>
  <!-- hard hat -->
  <path d="M70 108 q0 -52 50 -52 q50 0 50 52 z" fill="{t["accent"]}"/>
  <rect x="62" y="102" width="116" height="10" rx="5" fill="{t["accent"]}"/>
  <rect x="114" y="58" width="12" height="44" rx="5" fill="#000" opacity=".12"/>
  <!-- eyes (blink) -->
  <g fill="{t["ink"]}">
    <ellipse cx="104" cy="126" rx="4.5" ry="5.5"><animate attributeName="ry" values="5.5;5.5;0.6;5.5" keyTimes="0;0.92;0.96;1" dur="4s" repeatCount="indefinite"/></ellipse>
    <ellipse cx="136" cy="126" rx="4.5" ry="5.5"><animate attributeName="ry" values="5.5;5.5;0.6;5.5" keyTimes="0;0.92;0.96;1" dur="4s" repeatCount="indefinite"/></ellipse>
  </g>
  <circle cx="94" cy="140" r="6" fill="#e8806b" opacity=".35"/>
  <circle cx="146" cy="140" r="6" fill="#e8806b" opacity=".35"/>
  <!-- mouth: closed smile -->
  <path d="M110 145 q10 8 20 0" stroke="{t["ink"]}" stroke-width="3" fill="none" stroke-linecap="round"/>
  <!-- mouth: talking, shown only while typing -->
  <g opacity="0">
    <animate attributeName="opacity" dur="{CYCLE}s" repeatCount="indefinite" calcMode="discrete" values="{talk_vals}" keyTimes="{talk_kt}"/>
    <rect x="106" y="138" width="28" height="18" fill="{t["skin"]}"/>
    <ellipse cx="120" cy="147" rx="8" ry="6" fill="{t["ink"]}">
      <animate attributeName="ry" values="2;7;3;6;1.5;2" dur="0.45s" repeatCount="indefinite"/>
    </ellipse>
  </g>
</g>

<!-- speech bubble -->
<path d="M232 44 h584 a16 16 0 0 1 16 16 v110 a16 16 0 0 1 -16 16 h-584 a16 16 0 0 1 -16 -16 v-46 l-26 -10 l26 -10 v-44 a16 16 0 0 1 16 -16 z"
      fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>
<text x="{TX}" y="76" class="tag">MARVIN.SAYS</text>
<rect x="{TX + 114}" y="66" width="8" height="12" rx="1" fill="{t["accent"]}" class="caret"/>
{"".join(texts)}
</svg>
'''


# ---------- banner ----------
def banner(t):
    dots = "".join(
        f'<circle cx="{x}" cy="{y}" r="1.6" fill="{t["border"]}"/>'
        for x in range(760, 1190, 26) for y in range(24, 290, 26))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300" role="img" aria-label="Marvin. Web developer at Safety Systems, based in the Philippines. Laravel, PHP, Rust.">
<title>Marvin · Safety Systems</title>
<style>
  .name {{ font: 800 84px {SANS}; fill: {t["text"]}; letter-spacing: -2px; }}
  .sub  {{ font: 500 26px {SANS}; fill: {t["muted"]}; }}
  .mono {{ font: 500 18px {MONO}; fill: {t["accent2"]}; }}
  .caret {{ animation: blink 1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  .stripe {{ animation: slide 6s linear infinite; }}
  @keyframes slide {{ to {{ transform: translateX(-56px); }} }}
  .pulse {{ animation: pulse 2.4s ease-in-out infinite; transform-origin: 990px 150px; }}
  @keyframes pulse {{ 0%,100% {{ transform: scale(1); opacity: .9; }} 50% {{ transform: scale(1.06); opacity: 1; }} }}
  @media (prefers-reduced-motion: reduce) {{ .caret, .stripe, .pulse {{ animation: none; }} }}
</style>
<defs>
  <clipPath id="card"><rect x="1" y="1" width="1198" height="298" rx="20"/></clipPath>
  <pattern id="hazard" width="56" height="16" patternUnits="userSpaceOnUse">
    <rect width="56" height="16" fill="{t["accent"]}"/>
    <path d="M0 16 L16 0 H44 L28 16 Z" fill="{t["ink"]}"/>
  </pattern>
</defs>
<g clip-path="url(#card)">
  <rect width="1200" height="300" fill="{t["card"]}"/>
  {dots}
  <g class="stripe"><rect x="0" y="284" width="1260" height="16" fill="url(#hazard)"/></g>
  <!-- shield badge -->
  <g class="pulse">
    <path d="M990 66 l70 26 v52 c0 44 -32 72 -70 88 c-38 -16 -70 -44 -70 -88 v-52 z" fill="{t["accent"]}"/>
    <path d="M958 150 l22 22 l44 -48" stroke="{t["ink"]}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <text x="72" y="140" class="name">Marvin</text>
  <text x="76" y="184" class="sub">Web developer · Safety Systems · Philippines</text>
  <text x="76" y="232" class="mono">$ php artisan serve &amp;&amp; cargo run</text>
  <rect x="430" y="216" width="11" height="20" fill="{t["accent2"]}" class="caret"/>
</g>
<rect x="1" y="1" width="1198" height="298" rx="20" fill="none" stroke="{t["border"]}"/>
</svg>
'''


for name, t in THEMES.items():
    open(f"{OUT}/assets/talker-{name}.svg", "w").write(talker(t))
    open(f"{OUT}/assets/banner-{name}.svg", "w").write(banner(t))
print("ok")
