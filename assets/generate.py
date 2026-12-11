"""Generate animated SVG assets for the ahmedwalaaa GitHub profile README.

Design system (UI/UX Pro Max): HUD / Sci-Fi FUI, dark.
  bg #0B0B10, card #111118, border #1E293B, fg #F8FAFC, muted #94A3B8, accent #3B82F6, cyan #22D3EE
Effects: glow, scanning line, blinking markers, line drawing, typing ticker. Reduced motion respected.
"""
import sys, os

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

BG, CARD, BORDER, FG, MUTED, ACCENT, CYAN, GREEN = (
    "#0B0B10", "#111118", "#1E293B", "#F8FAFC", "#94A3B8", "#3B82F6", "#22D3EE", "#34D399")
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

REDUCED = """
@media (prefers-reduced-motion: reduce) {
  * { animation: none !important; }
  .reveal, .typed, .draw { opacity: 1 !important; stroke-dashoffset: 0 !important; clip-path: none !important; }
}"""

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def corners(x, y, w, h, l=18, color=ACCENT, cls="corner"):
    return f"""
  <g class="{cls}" stroke="{color}" stroke-width="2" fill="none" stroke-linecap="square">
    <path d="M{x} {y+l} V{y} H{x+l}"/><path d="M{x+w-l} {y} H{x+w} V{y+l}"/>
    <path d="M{x} {y+h-l} V{y+h} H{x+l}"/><path d="M{x+w-l} {y+h} H{x+w} V{y+h-l}"/>
  </g>"""

def grid(w, h, step=32, id_="grid"):
    return f"""
  <defs>
    <pattern id="{id_}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">
      <path d="M{step} 0 H0 V{step}" fill="none" stroke="{BORDER}" stroke-width="1" opacity="0.55"/>
    </pattern>
    <radialGradient id="{id_}-fade" cx="50%" cy="45%" r="65%">
      <stop offset="0%" stop-color="#fff" stop-opacity="1"/><stop offset="100%" stop-color="#fff" stop-opacity="0"/>
    </radialGradient>
    <mask id="{id_}-mask"><rect width="{w}" height="{h}" fill="url(#{id_}-fade)"/></mask>
  </defs>
  <rect width="{w}" height="{h}" fill="url(#{id_})" mask="url(#{id_}-mask)"/>"""


# ---------------------------------------------------------------- header
def header():
    W, H = 1200, 380
    roles = [
        "Mechatronics Engineering student @ AASTMT Cairo",
        "Building AI voice receptionists for clinics",
        "Building websites, online stores &amp; automations",
        "Robotics · Embedded · IoT",
    ]
    n = len(roles); cycle = 3.2 * n
    role_css, role_svg = [], []
    for i, r in enumerate(roles):
        start = i / n * 100; end = (i + 1) / n * 100
        role_css.append(f"""
.r{i} {{ animation: r{i} {cycle}s linear infinite; opacity: 0; }}
@keyframes r{i} {{
  0%, {start:.2f}% {{ opacity: 0; transform: translateY(8px); }}
  {start+2:.2f}% {{ opacity: 1; transform: translateY(0); }}
  {end-2:.2f}% {{ opacity: 1; transform: translateY(0); }}
  {end:.2f}%, 100% {{ opacity: 0; transform: translateY(-8px); }}
}}""")
        role_svg.append(f'<text class="r{i}" x="96" y="252" font-family="{MONO}" font-size="22" fill="{CYAN}">&gt; {r}<tspan class="caret">_</tspan></text>')

    # voice waveform bars on the right
    bars = []
    import math
    bx0, base, count = 790, 190, 40
    for i in range(count):
        h = 14 + 70 * abs(math.sin(i * 0.55)) * (0.4 + 0.6 * abs(math.sin(i * 0.17 + 1)))
        delay = (i * 0.07) % 1.4
        bars.append(f'<rect class="bar" x="{bx0 + i*8}" y="{base - h/2:.1f}" width="4" height="{h:.1f}" rx="2" '
                    f'style="animation-delay:-{delay:.2f}s; transform-origin:{bx0 + i*8 + 2}px {base}px"/>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
  <title id="t">Ahmed Walaa</title>
  <desc id="d">Mechatronics Engineering student at AASTMT Cairo. Builds AI voice receptionists, websites and automations.</desc>
  <style>
    .reveal {{ opacity: 0; animation: reveal .7s cubic-bezier(.2,.8,.2,1) forwards; }}
    @keyframes reveal {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    .scan {{ animation: scan 6s ease-in-out infinite; }}
    @keyframes scan {{ 0% {{ transform: translateY(-40px); opacity: 0; }} 10% {{ opacity: .9; }} 90% {{ opacity: .9; }} 100% {{ transform: translateY({H}px); opacity: 0; }} }}
    .blink {{ animation: blink 1.4s steps(2, start) infinite; }}
    @keyframes blink {{ to {{ visibility: hidden; }} }}
    .caret {{ animation: blink 1s steps(2, start) infinite; }}
    .bar {{ fill: {ACCENT}; animation: wave 1.4s ease-in-out infinite; }}
    .bar:nth-child(3n) {{ fill: {CYAN}; }}
    @keyframes wave {{ 0%,100% {{ transform: scaleY(.35); }} 50% {{ transform: scaleY(1); }} }}
    .draw {{ stroke-dasharray: 1200; stroke-dashoffset: 1200; animation: draw 2.2s .4s ease-out forwards; }}
    @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
    .pulse {{ animation: pulse 2.4s ease-in-out infinite; transform-origin: 1110px 52px; }}
    @keyframes pulse {{ 0% {{ transform: scale(1); opacity: .8; }} 100% {{ transform: scale(3); opacity: 0; }} }}
    {''.join(role_css)}
    {REDUCED}
    @media (prefers-reduced-motion: reduce) {{ .r0 {{ opacity: 1 !important; }} .r1,.r2,.r3 {{ display: none; }} .bar {{ transform: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0E1424"/><stop offset="55%" stop-color="{BG}"/><stop offset="100%" stop-color="#07131A"/>
    </linearGradient>
    <linearGradient id="name" x1="0" x2="1">
      <stop offset="0%" stop-color="{FG}"/><stop offset="100%" stop-color="#BFD3FF"/>
    </linearGradient>
    <linearGradient id="scanline" x1="0" x2="1">
      <stop offset="0%" stop-color="{CYAN}" stop-opacity="0"/><stop offset="50%" stop-color="{CYAN}" stop-opacity=".55"/><stop offset="100%" stop-color="{CYAN}" stop-opacity="0"/>
    </linearGradient>
    <filter id="glow" x="-20%" y="-50%" width="140%" height="200%">
      <feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="frame"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    {grid(W, H)}
    <circle cx="980" cy="60" r="220" fill="{ACCENT}" opacity=".08"/>
    <circle cx="140" cy="360" r="200" fill="{CYAN}" opacity=".05"/>
    <rect class="scan" x="0" y="0" width="{W}" height="2" fill="url(#scanline)"/>
  </g>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="none" stroke="{BORDER}" stroke-width="2"/>
  {corners(24, 24, W-48, H-48)}

  <!-- top HUD row -->
  <g font-family="{MONO}" font-size="13" fill="{MUTED}" letter-spacing="2">
    <text x="96" y="70" class="reveal" style="animation-delay:.05s">SYS://AHMEDWALAAA</text>
    <text x="1060" y="57" text-anchor="end" class="reveal" style="animation-delay:.05s">AVAILABLE · EGYPT &amp; UAE</text>
  </g>
  <circle class="pulse" cx="1110" cy="52" r="5" fill="{GREEN}"/>
  <circle cx="1110" cy="52" r="5" fill="{GREEN}"/>

  <!-- name -->
  <g class="reveal" style="animation-delay:.15s">
    <text x="92" y="168" font-family="{SANS}" font-size="84" font-weight="700" letter-spacing="-2" fill="url(#name)" filter="url(#glow)">Ahmed Walaa</text>
  </g>
  <path class="draw" d="M96 196 H560" stroke="{ACCENT}" stroke-width="3" stroke-linecap="round" fill="none"/>
  <circle class="blink" cx="572" cy="196" r="4" fill="{CYAN}"/>

  <!-- rotating roles -->
  <g>{''.join(role_svg)}</g>

  <!-- tags -->
  <g font-family="{MONO}" font-size="13" class="reveal" style="animation-delay:.5s">
    {''.join(f'<g transform="translate({96 + sum(len(t)*8.6+34 for t in ["VOICE AI","AUTOMATION","WEB","ROBOTICS"][:i])},290)"><rect width="{len(t)*8.6+22}" height="30" rx="6" fill="{CARD}" stroke="{BORDER}"/><text x="11" y="20" fill="{FG}" letter-spacing="1">{t}</text></g>' for i, t in enumerate(["VOICE AI","AUTOMATION","WEB","ROBOTICS"]))}
  </g>

  <!-- voice wave module -->
  <g class="reveal" style="animation-delay:.35s">
    <rect x="770" y="110" width="350" height="160" rx="12" fill="{CARD}" fill-opacity=".75" stroke="{BORDER}"/>
    <text x="790" y="138" font-family="{MONO}" font-size="12" fill="{MUTED}" letter-spacing="2">VOICE.STREAM</text>
    <circle class="blink" cx="1098" cy="134" r="4" fill="#EF4444"/>
    <text x="1088" y="138" text-anchor="end" font-family="{MONO}" font-size="12" fill="{MUTED}">LIVE</text>
    <g>{''.join(bars)}</g>
    <text x="790" y="256" font-family="{MONO}" font-size="12" fill="{MUTED}">latency ~1.0s · 24/7</text>
  </g>
</svg>"""
    open(os.path.join(OUT, "header.svg"), "w", encoding="utf-8").write(svg)


# ---------------------------------------------------------------- section title
def section(name, label, index):
    W, H = 900, 56
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(label)}">
  <style>
    .reveal {{ opacity: 0; animation: reveal .6s ease-out forwards; }}
    @keyframes reveal {{ from {{ opacity: 0; transform: translateX(-10px); }} to {{ opacity: 1; transform: none; }} }}
    .draw {{ stroke-dasharray: 900; stroke-dashoffset: 900; animation: draw 1.6s .3s ease-out forwards; }}
    @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
    .blink {{ animation: blink 1.4s steps(2, start) infinite; }}
    @keyframes blink {{ to {{ visibility: hidden; }} }}
    {REDUCED}
  </style>
  <g class="reveal">
    <text x="0" y="36" font-family="{MONO}" font-size="16" fill="{ACCENT}" letter-spacing="2">{index:02d}</text>
    <text x="38" y="37" font-family="{SANS}" font-size="26" font-weight="700" fill="#8FB4FF">{esc(label)}</text>
  </g>
  <rect class="blink" x="{54 + len(label)*15:.0f}" y="18" width="10" height="22" fill="{CYAN}"/>
  <path class="draw" d="M{84 + len(label)*15:.0f} 29 H{W-4}" stroke="{BORDER}" stroke-width="2" fill="none"/>
  <circle cx="{W-4}" cy="29" r="3" fill="{ACCENT}"/>
</svg>"""
    open(os.path.join(OUT, f"section-{name}.svg"), "w", encoding="utf-8").write(svg)


# ---------------------------------------------------------------- capability cards (what I build)
ICONS = {
    # simple line icons, 24x24 grid, stroke based (Lucide-like)
    "mic": '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10v1a7 7 0 0 0 14 0v-1"/><path d="M12 18v4"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15 15 0 0 1 0 20a15 15 0 0 1 0-20"/>',
    "cpu": '<rect x="5" y="5" width="14" height="14" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/>',
    "zap": '<path d="M13 2L3 14h9l-1 8l10-12h-9l1-8z"/>',
    "store": '<path d="M3 9l1.5-5h15L21 9"/><path d="M3 9h18v2a3 3 0 0 1-6 0a3 3 0 0 1-6 0a3 3 0 0 1-6 0z"/><path d="M5 13v8h14v-8"/>',
}

def capabilities():
    W, H = 900, 200
    items = [
        ("mic", "AI Voice Agents", ["Phone receptionists that", "answer & book 24/7"], ACCENT),
        ("globe", "Web & E-commerce", ["Fast bilingual stores", "and business sites"], CYAN),
        ("cpu", "Embedded & Robotics", ["Mechatronics, IoT and", "real-world hardware"], GREEN),
    ]
    cw, gap = 282, 24
    cards = []
    for i, (ic, title, lines, col) in enumerate(items):
        x = i * (cw + gap) + 2
        d = 0.15 + i * 0.12
        cards.append(f"""
  <g class="reveal" style="animation-delay:{d:.2f}s">
    <rect x="{x}" y="2" width="{cw}" height="{H-4}" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.5"/>
    <rect class="glowbar" x="{x+20}" y="2" width="{cw-40}" height="2" fill="{col}" style="animation-delay:{i*0.8:.1f}s"/>
    <rect x="{x+22}" y="26" width="48" height="48" rx="12" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".4"/>
    <g transform="translate({x+34} 38)" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONS[ic]}</g>
    <text x="{x+22}" y="112" font-family="{SANS}" font-size="21" font-weight="700" fill="{FG}">{esc(title)}</text>
    <text x="{x+22}" y="142" font-family="{SANS}" font-size="15" fill="{MUTED}">{esc(lines[0])}</text>
    <text x="{x+22}" y="164" font-family="{SANS}" font-size="15" fill="{MUTED}">{esc(lines[1])}</text>
    <circle class="blink" cx="{x+cw-24}" cy="28" r="3.5" fill="{col}" style="animation-delay:{i*0.4:.1f}s"/>
  </g>""")
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="What I build: AI voice agents, web and e-commerce, embedded and robotics">
  <style>
    .reveal {{ opacity: 0; animation: reveal .6s cubic-bezier(.2,.8,.2,1) forwards; }}
    @keyframes reveal {{ from {{ opacity: 0; transform: translateY(14px) scale(.98); }} to {{ opacity: 1; transform: none; }} }}
    .glowbar {{ animation: glowbar 2.4s ease-in-out infinite; }}
    @keyframes glowbar {{ 0%,100% {{ opacity: .25; }} 50% {{ opacity: 1; }} }}
    .blink {{ animation: blink 1.6s steps(2, start) infinite; }}
    @keyframes blink {{ to {{ visibility: hidden; }} }}
    {REDUCED}
  </style>
  {''.join(cards)}
</svg>"""
    open(os.path.join(OUT, "capabilities.svg"), "w", encoding="utf-8").write(svg)


# ---------------------------------------------------------------- project cards
def project(name, kicker, title, lines, chips, stats, col, icon):
    W, H = 900, 210
    chip_svg, cx = [], 32
    for c in chips:
        w = len(c) * 7.9 + 22
        chip_svg.append(f'<g transform="translate({cx:.0f} 160)"><rect width="{w:.0f}" height="28" rx="6" fill="{BG}" stroke="{BORDER}"/><text x="11" y="19" font-family="{MONO}" font-size="13" fill="{FG}">{esc(c)}</text></g>')
        cx += w + 10
    stat_svg = []
    for i, (v, l) in enumerate(stats):
        y = 58 + i * 46
        stat_svg.append(f'<text x="{W-40}" y="{y}" text-anchor="end" font-family="{SANS}" font-size="26" font-weight="700" fill="{FG}">{esc(v)}</text>'
                        f'<text x="{W-40}" y="{y+18}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUTED}" letter-spacing="1.5">{esc(l)}</text>')
    text_svg = ''.join(f'<text x="32" y="{106 + i*24}" font-family="{SANS}" font-size="16" fill="{MUTED}">{esc(t)}</text>' for i, t in enumerate(lines))
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}: {esc(' '.join(lines))}">
  <style>
    .reveal {{ opacity: 0; animation: reveal .7s cubic-bezier(.2,.8,.2,1) forwards; }}
    @keyframes reveal {{ from {{ opacity: 0; transform: translateY(12px); }} to {{ opacity: 1; transform: none; }} }}
    .border {{ stroke-dasharray: 2200; stroke-dashoffset: 2200; animation: draw 2s .2s ease-out forwards; }}
    @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
    .sweep {{ animation: sweep 5s ease-in-out infinite; }}
    @keyframes sweep {{ 0% {{ transform: translateX(-300px); }} 60%,100% {{ transform: translateX({W+300}px); }} }}
    .blink {{ animation: blink 1.4s steps(2, start) infinite; }}
    @keyframes blink {{ to {{ visibility: hidden; }} }}
    {REDUCED}
  </style>
  <defs>
    <linearGradient id="sw" x1="0" x2="1"><stop offset="0%" stop-color="{col}" stop-opacity="0"/><stop offset="50%" stop-color="{col}" stop-opacity=".10"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/></linearGradient>
    <linearGradient id="edge" x1="0" x2="1"><stop offset="0%" stop-color="{col}"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/></linearGradient>
    <clipPath id="c"><rect x="2" y="2" width="{W-4}" height="{H-4}" rx="16"/></clipPath>
  </defs>
  <g clip-path="url(#c)">
    <rect width="{W}" height="{H}" fill="{CARD}"/>
    <circle cx="{W-120}" cy="40" r="160" fill="{col}" opacity=".07"/>
    <rect class="sweep" x="0" y="0" width="260" height="{H}" fill="url(#sw)"/>
    <rect x="0" y="0" width="{W}" height="3" fill="url(#edge)"/>
  </g>
  <rect x="2" y="2" width="{W-4}" height="{H-4}" rx="16" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
  <rect class="border" x="2" y="2" width="{W-4}" height="{H-4}" rx="16" fill="none" stroke="{col}" stroke-opacity=".55" stroke-width="1.5"/>
  <g class="reveal" style="animation-delay:.1s">
    <g transform="translate(32 26)" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><g transform="scale(.75)">{ICONS[icon]}</g></g>
    <text x="60" y="41" font-family="{MONO}" font-size="12" fill="{col}" letter-spacing="2.5">{esc(kicker)}</text>
    <text x="32" y="78" font-family="{SANS}" font-size="28" font-weight="700" fill="{FG}">{esc(title)}</text>
    {text_svg}
  </g>
  <g class="reveal" style="animation-delay:.3s">{''.join(chip_svg)}</g>
  <g class="reveal" style="animation-delay:.45s">{''.join(stat_svg)}</g>
  <g class="reveal" style="animation-delay:.6s">
    <text x="{W-40}" y="186" text-anchor="end" font-family="{MONO}" font-size="13" fill="{col}">VIEW PROJECT  →</text>
  </g>
  <circle class="blink" cx="{W-28}" cy="22" r="3.5" fill="{col}"/>
</svg>"""
    open(os.path.join(OUT, f"project-{name}.svg"), "w", encoding="utf-8").write(svg)


# ---------------------------------------------------------------- footer
def footer():
    W, H = 900, 150
    import math
    pts = " ".join(f"{x},{75 + 22*math.sin(x/38)*math.sin(x/170):.1f}" for x in range(0, W+1, 6))
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Open to freelance projects and internships in Egypt and the UAE">
  <style>
    .wave {{ stroke-dasharray: 14 10; animation: flow 3s linear infinite; }}
    @keyframes flow {{ to {{ stroke-dashoffset: -96; }} }}
    .wave2 {{ animation: flow 5s linear infinite reverse; stroke-dasharray: 4 14; }}
    .reveal {{ opacity: 0; animation: reveal .7s .2s ease-out forwards; }}
    @keyframes reveal {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
    .pulse {{ animation: pulse 2.4s ease-in-out infinite; transform-origin: 300px 114px; }}
    @keyframes pulse {{ 0% {{ transform: scale(1); opacity: .8; }} 100% {{ transform: scale(3); opacity: 0; }} }}
    {REDUCED}
  </style>
  <polyline class="wave" points="{pts}" fill="none" stroke="{ACCENT}" stroke-width="2" opacity=".55"/>
  <polyline class="wave2" points="{pts}" fill="none" stroke="{CYAN}" stroke-width="2" opacity=".5" transform="translate(0 6)"/>
  <rect x="270" y="24" width="360" height="104" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>
  {corners(270, 24, 360, 104, l=12)}
  <g class="reveal" text-anchor="middle">
    <text x="450" y="64" font-family="{SANS}" font-size="22" font-weight="700" fill="{FG}">Let's build something real.</text>
    <text x="450" y="96" font-family="{MONO}" font-size="12" fill="{MUTED}" letter-spacing="1.5">OPEN TO FREELANCE &amp; INTERNSHIPS</text>
    <text x="450" y="114" font-family="{MONO}" font-size="12" fill="{MUTED}" letter-spacing="1.5">EGYPT · UAE · REMOTE</text>
  </g>
  <circle class="pulse" cx="300" cy="114" r="4" fill="{GREEN}"/>
  <circle cx="300" cy="114" r="4" fill="{GREEN}"/>
</svg>"""
    open(os.path.join(OUT, "footer.svg"), "w", encoding="utf-8").write(svg)


header()
section("build", "What I build", 1)
section("work", "Featured work", 2)
section("experience", "Experience", 3)
section("stack", "Tech I use", 4)
section("contact", "Work with me", 5)
capabilities()
project("receptionist", "VOICE AI · HEALTHCARE", "AI Clinic Receptionist",
        ["Answers a clinic's phone 24/7, books real appointments,", "detects emergencies and prepares a pre-visit PDF for the doctor."],
        ["Twilio", "Deepgram", "Groq LLM", "Render"], [("35", "FEATURES"), ("32", "TESTS PASSING")], ACCENT, "mic")
project("igbot", "AUTOMATION · INSTAGRAM", "Instagram Comment-to-DM Bot",
        ["Comment a keyword, get a DM instantly, replies answered", "automatically. Run from a Google Sheet, free on Vercel."],
        ["Node.js", "Graph API", "Vercel", "CI"], [("$0", "TO RUN"), ("9", "UNIT TESTS")], CYAN, "zap")
project("shwy", "E-COMMERCE · DEMO PROJECT", "shwy Streetwear Store",
        ["A full streetwear store built from scratch: collections,", "product drops, wishlist, cart and dark mode."],
        ["Next.js", "React", "Vercel"], [("DEMO", "FICTIONAL BRAND"), ("LIVE", "ON VERCEL")], "#F59E0B", "store")
footer()
print("ok", sorted(os.listdir(OUT)))
