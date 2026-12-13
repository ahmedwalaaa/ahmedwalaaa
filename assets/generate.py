"""Draws the SVGs for Ahmed Walaa's GitHub profile.

Run on Windows (uses the installed Bahnschrift and Segoe UI fonts):
    pip install fonttools uharfbuzz
    python generate.py

Text is converted to outlines so it looks the same on every device.
The robot arm is solved with two-link inverse kinematics, then baked into CSS keyframes.
"""
import io, math, pathlib
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

OUT = pathlib.Path(__file__).parent
GREEN, FLOOR, YELLOW, AMBER, RED, DEEP, INK, WHITE, PALE = (
    "#1F5C4D", "#174539", "#F4BC1C", "#D49A0B", "#D63A2B", "#A92A1E", "#10241E", "#FFFFFF", "#DCE9E4")


# ---------- text as outlines ----------
def _font(path, **axes):
    f = TTFont(path)
    if axes:
        f = instancer.instantiateVariableFont(f, axes)
    b = io.BytesIO(); f.save(b)
    return hb.Font(hb.Face(b.getvalue()))

FONTS = {
    "name": _font("C:/Windows/Fonts/bahnschrift.ttf", wght=700, wdth=80),
    "bold": _font("C:/Windows/Fonts/bahnschrift.ttf", wght=600, wdth=92),
    "text": _font("C:/Windows/Fonts/bahnschrift.ttf", wght=400, wdth=96),
    "arabic": _font("C:/Windows/Fonts/segoeuib.ttf"),
}

def text(s, x, y, size, font="text", fill=INK, anchor="start"):
    f = FONTS[font]; k = size / f.face.upem
    buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties()
    hb.shape(f, buf)
    width = sum(p.x_advance for p in buf.glyph_positions) * k
    cx = x - {"start": 0, "middle": width / 2, "end": width}[anchor]
    d = []
    for g, p in zip(buf.glyph_infos, buf.glyph_positions):
        ox, oy = cx + p.x_offset * k, y - p.y_offset * k
        pt = lambda a, b: f"{ox + a * k:.1f} {oy - b * k:.1f}"
        fn = hb.DrawFuncs()
        fn.set_move_to_func(lambda a, b, _: d.append("M" + pt(a, b)))
        fn.set_line_to_func(lambda a, b, _: d.append("L" + pt(a, b)))
        fn.set_quadratic_to_func(lambda a, b, c, e, _: d.append("Q" + pt(a, b) + " " + pt(c, e)))
        fn.set_cubic_to_func(lambda a, b, c, e, g, h, _: d.append("C" + pt(a, b) + " " + pt(c, e) + " " + pt(g, h)))
        fn.set_close_path_func(lambda _: d.append("Z"))
        f.draw_glyph(g.codepoint, fn, None)
        cx += p.x_advance * k
    return f'<path fill="{fill}" d="{"".join(d)}"/>'

def save(name, w, h, label, css, body):
    (OUT / name).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">
<style>{css}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important }} }}</style>
{body}
</svg>
''', encoding="utf-8", newline="\n")


# ---------- robot arm ----------
SHOULDER, UPPER, FORE, WRIST = (250, -74), 176, 168, 38
REST, LIFT, AWAY = (0, -113), (0, -188), (95, -222)

def solve(grip):
    """Joint angles (degrees, 0 = pointing up) that put the gripper at `grip`, elbow up."""
    dx, dy = grip[0] - SHOULDER[0], grip[1] - WRIST - SHOULDER[1]
    r = math.hypot(dx, dy)
    elbow = math.acos((r * r - UPPER**2 - FORE**2) / (2 * UPPER * FORE))
    a = math.atan2(dx, -dy) + math.atan2(FORE * math.sin(elbow), UPPER + FORE * math.cos(elbow))
    return math.degrees(a), -math.degrees(elbow)

def ease(t): return t * t * (3 - 2 * t)
def mix(a, b, t): return tuple(p + (q - p) * ease(max(0, min(1, t))) for p, q in zip(a, b))

CYCLE = 11.0
def pose(t):
    """(gripper point, how closed 0..1, is the handset held) at second t."""
    if t < 1.7: return AWAY, 0, False
    if t < 2.8: return mix(AWAY, REST, (t - 1.7) / 1.1), 0, False
    if t < 3.1: return REST, ease((t - 2.8) / .3), False
    if t < 4.1: return mix(REST, LIFT, (t - 3.1) / 1.0), 1, True
    if t < 8.4: return LIFT, 1, True
    if t < 9.3: return mix(LIFT, REST, (t - 8.4) / .9), 1, True
    if t < 9.6: return REST, 1 - ease((t - 9.3) / .3), False
    return mix(REST, AWAY, (t - 9.6) / 1.1), 0, False

CORD_FROM = (-72, -12)
def transforms(t):
    grip, closed, held = pose(t)
    a, b = solve(grip)
    hx, hy = grip if held else REST
    ex, ey = hx - 62 - CORD_FROM[0], hy + 18 - CORD_FROM[1]
    return {
        "upper": f"rotate({a:.2f}deg)", "fore": f"rotate({b:.2f}deg)", "wrist": f"rotate({-a - b:.2f}deg)",
        "fl": f"translateX({closed * 13:.1f}px)", "fr": f"translateX({-closed * 13:.1f}px)",
        "hand": f"translate({hx:.1f}px,{hy:.1f}px)",
        "cord": f"rotate({math.degrees(math.atan2(ex, -ey)):.1f}deg) scaleY({math.hypot(ex, ey) / 100:.3f})",
    }

def arm_css():
    times = [0, 1.7]
    for lo, hi in ((1.7, 2.8), (2.8, 3.1), (3.1, 4.1), (8.4, 9.3), (9.3, 9.6), (9.6, 10.7)):
        n = max(3, round((hi - lo) * 12)); times += [lo + (hi - lo) * i / n for i in range(n + 1)]
    times = sorted({round(t, 4) for t in times} | {CYCLE})
    frames = [(t, transforms(t)) for t in times]
    hold = transforms(5)
    run = f"{CYCLE}s linear .4s 2.45 both"   # two full calls, then it stops on the answered pose
    css = ""
    for key in hold:
        ks, last = "", None
        for i, (t, f) in enumerate(frames):
            nxt = frames[i + 1][1][key] if i + 1 < len(frames) else None
            if f[key] != last or f[key] != nxt:
                ks += f"{t / CYCLE * 100:.2f}%{{transform:{f[key]}}}"
            last = f[key]
        css += f".{key}{{transform:{hold[key]};animation:{key} {run}}}@keyframes {key}{{{ks}}}\n"
    p = lambda s: f"{s / CYCLE * 100:.2f}%"
    shake = "".join(f"{p(s + i * .06)}{{transform:rotate({(-1)**i * 1.6}deg)}}" for s in (.2, 1.1) for i in range(8))
    shake = "0%{transform:none}" + shake.replace(p(1.1) + "{transform:rotate(1.6deg)}", p(.68) + "," + p(1.1) + "{transform:none}") + f"{p(1.58)},100%{{transform:none}}"
    arcs = f"0%,{p(.15)}{{opacity:0}}{p(.2)},{p(.65)}{{opacity:1}}{p(.75)},{p(1.05)}{{opacity:0}}{p(1.1)},{p(1.55)}{{opacity:1}}{p(1.65)},100%{{opacity:0}}"
    say = f"0%,{p(4.2)}{{opacity:0;transform:scale(.7)}}{p(4.5)},{p(8.0)}{{opacity:1;transform:scale(1)}}{p(8.2)},100%{{opacity:0;transform:scale(.7)}}"
    return css + (f".ring{{animation:ring {run}}}@keyframes ring{{{shake}}}\n"
                  f".arcs{{opacity:0;animation:arcs {run}}}@keyframes arcs{{{arcs}}}\n"
                  f".say{{transform-origin:-30px -236px;animation:say {run}}}@keyframes say{{{say}}}")

def scene():
    coil = "M0 0" + "".join(f"q{7 if i % 2 else -7} -5 0 -10" for i in range(10))
    holes = "".join(f'<circle cx="{21 * math.cos(math.radians(a)):.1f}" cy="{-42 + 21 * math.sin(math.radians(a)):.1f}" r="4.4" fill="{RED}"/>' for a in range(-230, 60, 32))
    sx, sy = SHOULDER
    joint = lambda r: f'<circle r="{r}" fill="{INK}"/><circle r="{r * .42:.1f}" fill="{YELLOW}"/>'
    return f'''<g class="arcs" fill="none" stroke="{YELLOW}" stroke-width="6" stroke-linecap="round"><path d="M-98 -118q-14 -22 0 -44M-118 -108q-24 -34 0 -66M98 -118q14 -22 0 -44M118 -108q24 -34 0 -66"/></g>
<g class="ring">
<g transform="translate({CORD_FROM[0]} {CORD_FROM[1]})"><path class="cord" d="{coil}" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round" vector-effect="non-scaling-stroke"/></g>
<path d="M-40 -80v-18h12v18zM28 -80v-18h12v18z" fill="{INK}"/>
<path d="M-82 0L-64 -62Q-58 -86 -34 -86H34Q58 -86 64 -62L82 0Z" fill="{RED}"/><path d="M-82 0L-78.500 -12H78.500L82 0Z" fill="{DEEP}"/>
<circle cy="-42" r="31" fill="{WHITE}"/>{holes}<circle cy="-42" r="9" fill="{INK}"/>
<g class="hand"><path d="M-78 22V4Q-78 -11 -62 -11H62Q78 -11 78 4V22Q78 28 72 28H50Q44 28 44 22V17Q44 11 36 11H-36Q-44 11 -44 17V22Q-44 28 -50 28H-72Q-78 28 -78 22Z" fill="{RED}"/><path d="M-78 18H-44V22Q-44 28 -50 28H-72Q-78 28 -78 22ZM44 18H78V22Q78 28 72 28H50Q44 28 44 22Z" fill="{DEEP}"/></g>
</g>
<path d="M{sx - 48} 0L{sx - 30} -62H{sx + 30}L{sx + 48} 0Z" fill="{INK}"/><path d="M{sx - 48} 0L{sx - 44.500} -12H{sx + 44.500}L{sx + 48} 0Z" fill="#0A1814"/>
<g transform="translate({sx} {sy})"><g class="upper"><path d="M-19 0L-14 {-UPPER}H14L19 0Z" fill="{YELLOW}"/><path d="M5 0L4 {-UPPER}H14L19 0Z" fill="{AMBER}"/>
<g transform="translate(0 {-UPPER})"><g class="fore"><path d="M-15 0L-10 {-FORE}H10L15 0Z" fill="{YELLOW}"/><path d="M-15 0L-10 {-FORE}H-3L-4 0Z" fill="{AMBER}"/>
<g transform="translate(0 {-FORE})"><g class="wrist"><path d="M-30 8H30V20H-30Z" fill="{INK}"/><path class="fl" d="M-30 18H-20V44L-25 52H-30Z" fill="{INK}"/><path class="fr" d="M30 18H20V44L25 52H30Z" fill="{INK}"/>{joint(13)}</g></g></g>{joint(19)}</g></g>{joint(25)}</g>
<g class="say"><path d="M-138 -338H56Q72 -338 72 -322V-272Q72 -256 56 -256H-16L-34 -234L-42 -256H-138Q-154 -256 -154 -272V-322Q-154 -338 -138 -338Z" fill="{WHITE}"/>
{text("أهلاً بحضرتك", -41, -300, 31, "arabic", anchor="middle")}{text("Hello, how can I help?", -41, -270, 18, "text", anchor="middle")}</g>'''

def hero():
    label = "Ahmed Walaa, mechatronics engineering student in Cairo. A robot arm picks up a ringing red telephone and says hello in Egyptian Arabic."
    css, art = arm_css(), scene()
    lines = ["Mechatronics engineering student", "in Cairo. I build phone agents,", "online stores and automations."]
    save("hero.svg", 880, 430, label, css, f'''<clipPath id="r"><rect width="880" height="430" rx="18"/></clipPath><g clip-path="url(#r)"><rect width="880" height="430" fill="{GREEN}"/><rect y="372" width="880" height="58" fill="{FLOOR}"/>
{text("Ahmed", 40, 132, 112, "name", WHITE)}{text("Walaa", 40, 230, 112, "name", WHITE)}
{"".join(text(l, 43, 278 + i * 28, 21, "text", PALE) for i, l in enumerate(lines))}
<g transform="translate(554 388)">{art}</g></g>''')
    save("hero-mobile.svg", 440, 590, label, css, f'''<clipPath id="r"><rect width="440" height="590" rx="18"/></clipPath><g clip-path="url(#r)"><rect width="440" height="590" fill="{GREEN}"/><rect y="536" width="440" height="54" fill="{FLOOR}"/>
{text("Ahmed Walaa", 26, 84, 72, "name", WHITE)}
{"".join(text(l, 28, 126 + i * 30, 23, "text", PALE) for i, l in enumerate(lines))}
<g transform="translate(158 552) scale(.88)">{art}</g></g>''')


# ---------- projects ----------
def steps(names, cycle, reps=5):
    """Each name appears at its second, holds, and the loop ends with everything visible."""
    css = ""
    for n, at in names.items():
        a, b = at / cycle * 100, (at + .35) / cycle * 100
        css += f".{n}{{animation:{n} {cycle}s ease-out {reps - .1} both}}@keyframes {n}{{0%,{a:.1f}%{{opacity:0}}{b:.1f}%,96%{{opacity:1}}100%{{opacity:0}}}}\n"
    return css

def bubble(x, y, w, h, fill, side):
    t = f"M{x + 26} {y + h - 2}L{x + 14} {y + h + 18}L{x + 52} {y + h - 2}Z" if side == "left" else f"M{x + w - 26} {y + h - 2}L{x + w - 14} {y + h + 18}L{x + w - 52} {y + h - 2}Z"
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}"/><path d="{t}" fill="{fill}"/>'

def receptionist():
    slots = ""
    for i, (t, who) in enumerate([("4:30", "Booked"), ("5:00", "Booked"), ("5:30", "Booked"), ("6:00", ""), ("6:30", "Booked")]):
        y = 82 + i * 48
        slots += text(t, 574, y + 29, 24, "bold")
        slots += f'<rect x="640" y="{y}" width="190" height="40" rx="5" fill="{"#E3E8E5" if who else "none"}" {"" if who else f"""stroke="{INK}" stroke-width="2" stroke-dasharray="6 5" """}/>'
        if who: slots += text(who, 654, y + 28, 22, "text", "#4C5F58")
        else: slots += f'<g class="d"><rect x="638" y="{y - 2}" width="194" height="44" rx="6" fill="{RED}"/>{text("Sam, check-up", 654, y + 28, 22, "bold", WHITE)}</g>'
    save("receptionist.svg", 880, 350, "Example call: a caller asks for a dentist on Saturday, the receptionist offers six o'clock, the caller accepts, and the booking appears in the calendar.",
         steps({"a": .4, "b": 1.8, "c": 3.4, "d": 4.4}, 11), f'''<rect width="880" height="350" rx="18" fill="{YELLOW}"/>
<g class="a">{bubble(40, 34, 300, 58, WHITE, "left")}{text("A dentist on Saturday?", 60, 72, 27)}</g>
<g class="b">{bubble(118, 130, 382, 58, INK, "right")}{text("Dr Sara is free at six. Book it?", 138, 168, 27, "text", WHITE)}</g>
<g class="c">{bubble(40, 226, 174, 58, WHITE, "left")}{text("Yes, please.", 60, 264, 27)}</g>
<rect x="548" y="28" width="300" height="300" rx="8" fill="{WHITE}"/>{text("Saturday", 574, 64, 27, "bold")}{slots}''')

def igbot():
    rows = ""
    for i, (k, v) in enumerate([("Keyword", "Message"), ("price", "Price list"), ("size", "Size guide"), ("where", "Store map")]):
        y = 66 + i * 54; f = "bold" if i == 0 else "text"
        if i == 1: rows += f'<rect class="b" x="302" y="{y}" width="296" height="54" fill="{YELLOW}"/>'
        rows += text(k, 318, y + 36, 25, f) + text(v, 450, y + 36, 25, f)
    grid = "".join(f"M302 {66 + i * 54}H598" for i in range(1, 4))
    save("instagram-bot.svg", 880, 350, "Someone comments the word price, the bot finds that keyword in a Google Sheet, and sends the matching message as a DM.",
         steps({"a": .4, "b": 1.5, "c": 2.6}, 9), f'''<rect width="880" height="350" rx="18" fill="{RED}"/>
<g class="a"><circle cx="66" cy="196" r="26" fill="{YELLOW}"/><circle cx="66" cy="189" r="9" fill="{INK}"/><path d="M49 211a17 14 0 0 1 34 0Z" fill="{INK}"/>{bubble(100, 124, 146, 66, WHITE, "left")}{text("price?", 122, 168, 34, "bold")}</g>
<rect x="302" y="66" width="296" height="216" rx="6" fill="{WHITE}"/>{rows}<path d="{grid}M434 66V282" stroke="#B9C6C0" stroke-width="2"/>
<g class="c">{bubble(646, 96, 198, 112, INK, "right")}{text("Here's our", 668, 144, 29, "text", WHITE)}{text("price list", 668, 180, 29, "bold", WHITE)}{text("Sent as a DM", 845, 262, 22, "text", WHITE, "end")}</g>
<path d="M256 157H290M610 157H636" stroke="{WHITE}" stroke-width="4" stroke-linecap="round" stroke-dasharray="1 11"/>''')

if __name__ == "__main__":
    hero(); receptionist(); igbot()
