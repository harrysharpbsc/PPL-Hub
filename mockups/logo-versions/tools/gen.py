"""Build the logo versions from the geometry of docs/icon.svg (the in-app logo).

Every version reuses the original's ring, ticks, heading bug and aircraft paths; only the
stated thing changes. Text in lockups is Barlow Semi Condensed 600 (the app's display font)
converted to outlines.
"""
import math, os, sys, json
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = sys.argv[1]
FONT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)

NAVY, CREAM, MAG, BLUE = "#16284A", "#F4F1E6", "#E0479E", "#1F4FA3"

# --- the original aircraft (group units; drawn at scale 0.7 about the centre) ---
WING = "M-20 -66 L20 -66 L176 -60 Q186 -59 186 -50 L186 -27 Q186 -19 177 -19 L20 -14 L-20 -14 L-177 -19 Q-186 -19 -186 -27 L-186 -50 Q-186 -59 -176 -60 Z"
TAIL = "M-8 104 L8 104 L54 109 Q62 110 62 117 L62 125 Q62 132 54 132 L8 134 L-8 134 L-54 132 Q-62 132 -62 125 L-62 117 Q-62 110 -54 109 Z"
FUS = "M0 -140 C10 -140 16 -133 17 -120 C19 -100 22 -80 23 -60 C24 -30 23 -10 21 10 C17 50 11 95 6 138 L-6 138 C-11 95 -17 50 -21 10 C-23 -10 -24 -30 -23 -60 C-22 -80 -19 -100 -17 -120 C-16 -133 -10 -140 0 -140 Z"
PROP = "M-34 -146 Q0 -150 34 -146 Q0 -142.5 -34 -146 Z"
WSCR = "M-17 -96 Q0 -106 17 -96 L19 -80 Q0 -87 -19 -80 Z"


def ticks(angles, col, sw, r_out=184, long_len=28, short_len=15):
    out = []
    for a in angles:
        ln = long_len if a % 90 == 0 else short_len
        t = math.radians(a)
        x1, y1 = 256 + r_out * math.sin(t), 256 - r_out * math.cos(t)
        x2, y2 = 256 + (r_out - ln) * math.sin(t), 256 - (r_out - ln) * math.cos(t)
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>')
    return "".join(out)


def mark(tile=NAVY, fg=CREAM, bug=MAG, wscr=BLUE, heading=30, tick_angles=None, ring_sw=7,
         prop=True, plane_scale=0.7, bug_scale=1.0, line_plane=False, radius=112):
    """The symbol in a 512 box. wscr=None cuts the windscreen out as a hole (one-colour use)."""
    if tick_angles is None:
        tick_angles = [a for a in range(0, 360, 30) if a != heading % 360]
    s = []
    if tile:
        s.append(f'<rect width="512" height="512" rx="{radius}" fill="{tile}"/>')
    s.append(f'<circle cx="256" cy="256" r="184" fill="none" stroke="{fg}" stroke-width="{ring_sw}"/>')
    s.append(ticks(tick_angles, fg, ring_sw))
    # heading bug: original triangle (apex at r=144, base at r=176), optionally enlarged about its base centre
    bs = bug_scale
    tri = f"M256 {176 - 32 * bs:.1f} L{256 - 18 * bs:.1f} 176 L{256 + 18 * bs:.1f} 176 Z" if bs != 1 else "M256 112 L238 80 L274 80 Z"
    if bs != 1:  # keep the base on the original line (y=80), apex inwards
        tri = f"M256 {80 + 32 * bs:.1f} L{256 - 18 * bs:.1f} 80 L{256 + 18 * bs:.1f} 80 Z"
    s.append(f'<g transform="rotate({heading} 256 256)"><path d="{tri}" fill="{bug}"/></g>')
    g = f'<g transform="translate(256 256) rotate({heading}) scale({plane_scale})">'
    if line_plane:
        # outline of the union: thick stroke under, fill on top hides the inner half and the overlaps
        sw = 20
        parts = [WING, TAIL, FUS]
        g += "".join(f'<path d="{p}" fill="{fg}" stroke="{fg}" stroke-width="{sw}" stroke-linejoin="round"/>' for p in parts)
        g += "".join(f'<path d="{p}" fill="{tile}"/>' for p in parts)
        if prop:
            g += f'<path d="{PROP}" fill="{fg}"/><circle cx="0" cy="-140" r="7" fill="{fg}"/>'
        g += f'<path d="{WSCR}" fill="{fg}"/>'
    else:
        g += f'<path d="{WING}" fill="{fg}"/><path d="{TAIL}" fill="{fg}"/>'
        if wscr:
            g += f'<path d="{FUS}" fill="{fg}"/>'
        else:
            g += f'<path d="{FUS} {WSCR}" fill="{fg}" fill-rule="evenodd"/>'
        if prop:
            g += f'<path d="{PROP}" fill="{fg}"/><circle cx="0" cy="-140" r="7" fill="{fg}"/>'
        if wscr:
            g += f'<path d="{WSCR}" fill="{wscr}"/>'
    g += "</g>"
    s.append(g)
    return "".join(s)


def svg(body, w=512, h=512, title="PPL Study Hub logo"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<title>{title}</title>{body}</svg>\n')


# --- text to outlines ---
font = TTFont(FONT)
gs = font.getGlyphSet()
cmap = font.getBestCmap()
upm = font["head"].unitsPerEm
CAP = font["OS/2"].sCapHeight


def text_path(txt, size, x, baseline, tracking=0.0):
    """Return (path d, width) for txt set at size px, left edge x, on baseline."""
    k = size / upm
    pen = SVGPathPen(gs)
    cx = 0.0
    for ch in txt:
        gn = cmap[ord(ch)]
        tp = TransformPen(pen, (k, 0, 0, -k, x + cx, baseline))
        gs[gn].draw(tp)
        cx += gs[gn].width * k + tracking * size
    return pen.getCommands(), cx - tracking * size


def lockup(kind, tile=NAVY, fg=CREAM, bug=MAG, wscr=BLUE, ink=NAVY, bg=None, name="PPL Study Hub"):
    sym = mark(tile=tile, fg=fg, bug=bug, wscr=wscr)
    if kind == "h":
        # symbol 256 high; cap height = 0.42 of symbol, gap = one ring-stroke unit x 8
        size = 0.42 * 256 / (CAP / upm)
        gap = 56
        d, tw = text_path(name, size, 256 + gap, 128 + 0.42 * 256 / 2, tracking=-0.005)
        W, H = int(256 + gap + tw + 8), 256
        body = (f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else "")
        body += f'<g transform="scale(0.5)">{sym}</g><path d="{d}" fill="{ink}"/>'
        return svg(body, W, H, f"{name} logo, horizontal")
    else:
        size = 0.20 * 512 / (CAP / upm)
        d, tw = text_path(name, size, 0, 0, tracking=-0.005)
        W = int(max(512, tw) + 16)
        H = 512 + 64 + int(0.20 * 512 - font["OS/2"].sTypoDescender * size / upm) + 8
        x0 = (W - tw) / 2
        d, _ = text_path(name, size, x0, 512 + 64 + 0.20 * 512, tracking=-0.005)
        body = (f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else "")
        body += f'<g transform="translate({(W - 512) / 2:.1f} 0)">{sym}</g><path d="{d}" fill="{ink}"/>'
        return svg(body, W, H, f"{name} logo, stacked")


V = []  # (file, title, note)


def put(fn, content, title, note):
    open(os.path.join(OUT, fn), "w").write(content)
    V.append({"file": fn, "title": title, "note": note})


ORIG = open(os.path.join(os.path.dirname(OUT.rstrip("/")), "..", "docs", "icon.svg")).read().strip()
assert svg(mark()).strip().replace("<title>PPL Study Hub logo</title>", "") == ORIG.replace("\n", ""), "geometry differs from docs/icon.svg"
put("01-original.svg", ORIG.replace(">", "><title>PPL Study Hub logo</title>", 1) + "\n", "Original",
    "Unchanged copy of docs/icon.svg (the reference); only a <title> added.")
put("02-light.svg", svg(mark(tile=CREAM, fg=NAVY, bug="#A2186F", wscr=CREAM)), "Light",
    "Colours swapped: cream tile, navy ring and aircraft, deeper magenta bug (--warm) so it shows on cream.")
put("03-dark.svg", svg(mark(tile="#0E1A2E", fg="#E8EDF6", bug="#F07ABF", wscr="#82B4F0")), "Dark theme",
    "Recoloured with the app's dark-theme tokens (--bg, --ink, --warm, --accent).")
put("04-mono-navy.svg", svg(mark(tile=None, fg=NAVY, bug=NAVY, wscr=None)), "One colour, navy",
    "No tile; everything navy on transparent; windscreen cut out as a hole. For print and light backgrounds.")
put("05-mono-reversed.svg", svg(mark(tile=None, fg="#FFFFFF", bug="#FFFFFF", wscr=None)), "One colour, reversed",
    "No tile; everything white on transparent; windscreen cut out. For dark or photo backgrounds.")
put("06-small.svg", svg(mark(tick_angles=[0, 90, 180, 270], ring_sw=16, prop=False, plane_scale=0.8, bug_scale=1.6, wscr=None)),
    "Small-size cut (16–48 px)",
    "For favicons: only the 4 cardinal ticks, ring twice as thick, aircraft about 15% bigger, bug 60% bigger, no propeller or windscreen.")
put("07-north-up.svg", svg(mark(heading=0)), "North up (style)",
    "Aircraft and heading bug on 360 instead of 030; the tick moves from 030 to 360. Everything else identical.")
put("08-line-aircraft.svg", svg(mark(line_plane=True)), "Line aircraft (style)",
    "Aircraft drawn as a 7 px outline (same weight as the ring) instead of solid, to match the app's line icons.")
put("09-horizontal.svg", lockup("h"), "Horizontal lockup",
    "Original symbol with \"PPL Study Hub\" to its right in Barlow Semi Condensed 600 (the app's header font), as outlines.")
put("10-stacked.svg", lockup("v"), "Stacked lockup",
    "Original symbol with the name centred underneath, same font; for square spaces such as a splash screen.")
put("11-horizontal-reversed.svg", lockup("h", ink="#FFFFFF"), "Horizontal lockup, reversed",
    "The horizontal lockup with white lettering, for the navy header or dark mode.")
json.dump(V, open(os.path.join(OUT, "versions.json"), "w"), indent=1)
print("\n".join(v["file"] for v in V))
