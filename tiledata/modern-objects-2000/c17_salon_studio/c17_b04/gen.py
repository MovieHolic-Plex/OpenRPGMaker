#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c17_b04 (사진관·셀프포토부스·촬영 스튜디오 10종)
Blank-slate 1-Pass pixel-art generator locked 100% to fable-city.json.
Enforces Form-Class A/B/C 3/4 orthographic physical depth, material-tinted outlines,
binary alpha (0 or 255), and zero #000000 pixels.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


RAW_PAL = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in cols] for k, cols in RAW_PAL.items()
}
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must never exist in palette"


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.dot(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.dot(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.dot(x, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.dot(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.5)
                ny = (y - cy) / max(ry, 0.5)
                if nx * nx + ny * ny <= 1.0:
                    self.dot(x, y, c)

    def save(self, out_path: Path) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(out_path)


# ---------------------------------------------------------------------------
# 1. mo2k-c17-photo-backdrop (4x3 = 64x48, FormClass C)
#    Photo studio heavy tripod crossbar system unrolling a smooth seamless
#    sky-blue paper backdrop curving cleanly onto the studio floor
# ---------------------------------------------------------------------------
def gen_photo_backdrop() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kuro = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    bl = P["blue"]
    cw = P["coolwhite"]
    wh = P["white"]
    yl = P["yellow"]
    rd = P["red"]
    asp = P["asphalt"]

    # Ground contact shadows under left/right tripods and front paper sweep
    c.ellipse_fill(7.5, 43.0, 5.5, 2.2, asp[1])
    c.ellipse_fill(56.5, 43.0, 5.5, 2.2, asp[1])
    c.rect(12, 44, 53, 45, asp[1])
    c.hline(13, 52, 46, asp[2])

    # Crossbar at top (y=5..6) spanning between stands
    c.hline(7, 56, 5, st[4])
    c.hline(7, 56, 6, kuro[1])

    # Left & Right tripod uprights + 3/4 offset tripod legs
    for sx in (7, 56):
        # Back leg (higher, darker for 3/4 depth)
        c.line(sx, 34, sx + (3 if sx < 32 else -3), 39, kuro[1])
        c.dot(sx + (3 if sx < 32 else -3), 39, kuro[0])
        # Outer front leg (lower, lit)
        ox = sx - 5 if sx < 32 else sx + 5
        c.line(sx, 34, ox, 43, kuro[2])
        c.line(sx, 35, ox, 44, kuro[0])
        c.dot(ox, 44, kuro[1])
        # Inner front leg
        ix = sx + 4 if sx < 32 else sx - 4
        c.line(sx, 34, ix, 43, kuro[2])
        c.line(sx, 35, ix, 44, kuro[0])
        # Spreader struts
        c.hline(min(sx, ox) + 2, max(sx, ix) - 2, 39, st[2])

        # Vertical telescoping column (3px cylinder)
        c.vline(sx - 1, 4, 36, st[3])
        c.vline(sx, 4, 36, kuro[2])
        c.vline(sx + 1, 4, 36, kuro[0])
        # Specular highlight on upper inner tube
        c.vline(sx - 1, 5, 19, st[5])
        # Height locking collars with yellow clamp knobs
        for cy in (19, 31):
            c.rect(sx - 2, cy, sx + 2, cy + 1, kuro[0])
            c.dot(sx - 2, cy, st[4])
            knob_x = sx - 3 if sx < 32 else sx + 3
            c.dot(knob_x, cy, yl[4])
            c.dot(knob_x, cy + 1, yl[2])
        # Top spigot cap
        c.rect(sx - 1, 3, sx + 1, 4, st[5])
        c.dot(sx + 1, 3, kuro[1])

    # Seamless sky-blue paper backdrop roll cylinder at top (x=12..51, y=3..9)
    # Cylindrical roll shading (7px tall roll showing 3/4 top curvature)
    c.hline(12, 51, 3, gl[3])      # top back edge outline
    c.hline(12, 51, 4, gl[6])      # top highlight
    c.hline(12, 51, 5, cw[5])      # bright specular crest
    c.hline(12, 51, 6, gl[5])      # upper mid
    c.hline(12, 51, 7, gl[4])      # mid
    c.hline(12, 51, 8, gl[3])      # roll underside curve
    c.hline(12, 51, 9, gl[2])      # roll shadow crease before drop
    # Cardboard core & end flanges on left/right of roll
    for rx in (11, 52):
        c.vline(rx, 4, 8, kuro[1])
        c.vline(rx, 5, 7, st[4])
    # Hanging roller pull-chain loop on right side (x=53..54, y=7..24)
    for y in range(7, 24, 2):
        c.dot(53, y, rd[3])
        c.dot(53, y + 1, rd[4])
    c.dot(54, 23, rd[2])
    c.rect(53, 24, 54, 26, rd[4])  # chain weight

    # Seamless vertical sky-blue backdrop drop + cyclorama cove + floor sweep
    # Strict vertical left/right edges (x=12..51), zero trapezoid!
    # Vertical drop (y=10..29)
    for y in range(10, 30):
        tone = gl[5] if y < 18 else (gl[4] if y < 26 else bl[4])
        c.hline(13, 50, y, tone)
        # Subtle upper-left studio soft light falloff on paper
        if 11 <= y <= 23:
            x_lit_end = max(16, 42 - (y - 11))
            c.hline(14, x_lit_end, y, gl[6] if y < 16 else gl[5])
    # Cyclorama cove curve transition (y=30..34) - darker concave shading then brightening onto floor!
    c.hline(13, 50, 30, gl[3])
    c.hline(13, 50, 31, bl[3])
    c.hline(13, 50, 32, gl[3])
    c.hline(13, 50, 33, gl[4])
    c.hline(13, 50, 34, gl[5])

    # Forward floor sweep plane (y=35..43, flat horizontal plane catching overhead strobe light!)
    for y in range(35, 43):
        tone = gl[6] if y in (36, 37, 38, 39) else gl[5]
        c.hline(13, 50, y, tone)
    # Soft studio oval strobe pool of light on floor sweep
    c.ellipse_fill(31.5, 38.5, 13.0, 2.3, cw[5])
    c.ellipse_fill(31.5, 38.5, 7.5, 1.3, wh[6])
    # Subject standing T-mark in center of floor sweep (studio gaffer tape mark!)
    c.hline(30, 33, 39, bl[3])
    c.vline(31, 39, 40, bl[3])

    # Left & right vertical paper edge borders (material-tinted blue-glass dark edge)
    c.vline(12, 4, 43, gl[2])
    c.vline(51, 4, 43, gl[1])

    # Front weight bar / gaffer-taped bottom edge keeping floor sweep flat (y=43..44)
    c.hline(12, 51, 43, st[3])
    c.hline(12, 51, 44, kuro[1])
    # Yellow gaffer tape tabs at corners of paper sweep
    c.rect(13, 42, 15, 43, yl[4])
    c.rect(48, 42, 50, 43, yl[4])

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c17-softbox-strobe (2x3 = 32x48, FormClass C)
#    Tall black aluminum C-stand supporting a large octagonal studio strobe
#    softbox diffuser angled gently downward
# ---------------------------------------------------------------------------
def gen_softbox_strobe() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kuro = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    rd = P["red"]
    asp = P["asphalt"]

    # Ground contact shadow (shifted down-right from top-left light)
    c.ellipse_fill(17.0, 44.0, 9.5, 2.5, asp[1])

    # Tripod base legs (3/4 depth offset: back leg higher, front 2 legs lower)
    cx = 16
    # Back leg (up-right, darker)
    c.line(cx, 36, 23, 40, kuro[1])
    c.line(cx, 37, 23, 41, kuro[0])
    # Front-left leg
    c.line(cx, 37, 7, 44, st[2])
    c.line(cx, 38, 7, 45, kuro[0])
    c.rect(6, 44, 7, 45, kuro[1])
    # Front-right leg
    c.line(cx, 37, 25, 44, kuro[2])
    c.line(cx, 38, 25, 45, kuro[0])
    c.rect(25, 44, 26, 45, kuro[1])
    # Leg spreader struts
    c.hline(11, 21, 41, kuro[2])
    c.rect(cx - 1, 40, cx + 1, 42, kuro[0])

    # Coiled power cord spiraling down stand & onto floor
    for py in (27, 30, 33, 36):
        c.dot(13, py, kuro[1])
        c.dot(14, py + 1, kuro[0])
    c.hline(9, 13, 43, kuro[1])

    # Vertical black aluminum riser column (x=15..17, y=22..41)
    c.vline(15, 22, 40, st[3])
    c.vline(16, 22, 40, kuro[2])
    c.vline(17, 22, 40, kuro[0])
    # Yellow/gold cushioned air-shock collar & lock knob
    c.rect(14, 30, 18, 31, kuro[0])
    c.dot(15, 30, yl[4])
    c.dot(19, 30, yl[3])

    # Large octagonal studio softbox head (y=2..24, x=4..27)
    # 3/4 top/back black fabric shroud & rear strobe monolight housing visible at top (y=2..8)
    # Rear strobe pack handle & cooling vents peeking at top-back
    c.rect(12, 2, 20, 4, kuro[1])
    c.hline(13, 19, 2, st[3])
    c.dot(18, 3, rd[4])  # red strobe ready LED
    c.dot(14, 3, yl[4])  # power level indicator

    # Top angled black nylon hood of octagonal softbox (5px 3/4 top depth before front diffuser!)
    hood_spans = [
        (4, 10, 21, kuro[0]),
        (5, 8, 23, kuro[2]),
        (6, 7, 24, st[2]),
        (7, 6, 25, kuro[2]),
        (8, 5, 26, kuro[1]),
    ]
    for y, x0, x1, col in hood_spans:
        c.hline(x0, x1, y, col)
        c.dot(x0, y, kuro[0])
        c.dot(x1, y, kuro[0])
    # Silver ribs / speedring seam lines on top hood
    c.line(10, 4, 8, 8, st[3])
    c.line(21, 4, 23, 8, kuro[0])
    c.hline(11, 20, 5, st[3])

    # Octagonal glowing front diffuser face (y=8..24, crisp 8-sided octabox geometry)
    oct_rows = [
        (8, 10, 21),
        (9, 9, 22),
        (10, 7, 24),
        (11, 6, 25),
        (12, 5, 26),
        (13, 4, 27),
        (14, 4, 27),
        (15, 4, 27),
        (16, 4, 27),
        (17, 4, 27),
        (18, 4, 27),
        (19, 5, 26),
        (20, 6, 25),
        (21, 7, 24),
        (22, 9, 22),
        (23, 10, 21),
        (24, 11, 20),
    ]
    # Outer black rim + silver reflective lip around the octagon
    for y, x0, x1 in oct_rows:
        c.hline(x0 - 1, x1 + 1, y, kuro[0])
        c.hline(x0, x1, y, st[5] if y < 12 else cw[3])

    # Inner glowing white diffuser fabric
    for y, x0, x1 in oct_rows[1:-1]:
        ix0, ix1 = x0 + 1, x1 - 1
        if ix0 <= ix1:
            base = wh[5] if 11 <= y <= 19 else cw[4]
            c.hline(ix0, ix1, y, base)

    # Subtle 8-spoke octabox rib seams + bright strobe center baffle hotspot
    c.line(10, 10, 21, 21, cw[4])
    c.line(21, 10, 10, 21, cw[4])
    c.hline(6, 25, 15, cw[4])
    c.vline(15, 9, 22, cw[4])
    c.ellipse_fill(15.5, 15.5, 5.8, 4.4, wh[6])
    c.rect(14, 14, 17, 17, cw[5])  # inner silver/white strobe flash baffle pad
    c.rect(15, 15, 16, 16, wh[6])

    # Bottom recessed black fabric lip & tilt bracket knuckle
    c.hline(10, 21, 24, kuro[0])
    c.rect(14, 24, 18, 25, kuro[1])
    c.dot(19, 25, st[4])

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c17-tripod-cinema (2x2 = 32x32, FormClass C)
#    Professional matte-box cinema video camera with telephoto lens and bright
#    top field monitor mounted on a sturdy fluid-head tripod
# ---------------------------------------------------------------------------
def gen_tripod_cinema() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kuro = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    tl = P["teal"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    gn = P["green"]
    kn = P["kinari"]
    asp = P["asphalt"]

    # Ground contact shadow
    c.ellipse_fill(16.5, 29.0, 9.0, 2.0, asp[1])

    # Dual-tube cinema tripod legs (y=17..29, 3/4 depth offset)
    # Back leg (up-right, ending at y=27)
    c.line(17, 17, 23, 27, kuro[1])
    c.line(18, 17, 24, 27, kuro[0])
    # Front-left twin-tube leg (ending at y=29)
    c.line(14, 17, 7, 29, st[3])
    c.line(15, 17, 8, 29, kuro[0])
    c.rect(6, 29, 8, 30, kuro[1])
    # Front-right twin-tube leg (ending at y=29)
    c.line(17, 17, 24, 29, kuro[2])
    c.line(18, 17, 25, 29, kuro[0])
    c.rect(24, 29, 26, 30, kuro[1])
    # Mid-level spreader
    c.hline(11, 21, 24, st[2])
    c.dot(16, 24, kuro[0])

    # Fluid head bowl & pan-bar handle extending right-down
    c.rect(13, 15, 19, 17, kuro[1])
    c.hline(14, 18, 15, st[3])
    c.line(19, 16, 26, 21, kuro[0])
    c.line(19, 15, 25, 20, st[3])
    c.rect(25, 20, 27, 21, rd[3])  # red rubber pan-handle grip

    # 15mm LWS rod support rail under camera & lens (x=7..23, y=14)
    c.hline(7, 23, 14, st[4])
    c.hline(7, 23, 15, kuro[0])

    # Cinema camera boxy body (RED/ARRI style, x=13..22, y=8..14)
    # 3/4 cheese-plate top surface (y=8..10, 3px top plate)
    c.rect(13, 8, 22, 10, st[3])
    c.hline(13, 22, 8, kuro[1])
    c.hline(14, 21, 9, st[4])
    # Side/front camera body (y=10..14)
    c.rect(13, 10, 22, 13, kuro[2])
    c.frame(13, 10, 22, 13, kuro[0])
    c.dot(15, 11, rd[4])  # glowing red REC button
    c.dot(17, 11, yl[4])  # status LED
    c.rect(16, 12, 19, 12, st[4])  # small side OLED timecode strip

    # Rear V-Mount battery pack (x=22..25, y=8..13)
    c.rect(22, 8, 25, 13, kuro[1])
    c.hline(22, 25, 8, st[2])
    c.vline(25, 8, 13, kuro[0])
    c.dot(24, 10, gn[4])  # green battery charge LED
    c.dot(24, 11, gn[3])

    # Follow-focus orange gear ring on telephoto barrel (x=10..13, y=10..13)
    c.rect(10, 10, 12, 13, st[2])
    c.vline(11, 10, 13, og[4])
    c.dot(11, 14, og[3])

    # Flared rectangular Cinema Matte-Box + French top flag facing front-left (x=4..10, y=7..14)
    # Top French flag visor angled out (3/4 top depth)
    c.rect(3, 6, 10, 8, kuro[2])
    c.hline(3, 10, 6, st[3])
    c.hline(3, 10, 8, kuro[0])
    # Matte box rectangular hood framing big cinema prime lens glass
    c.rect(4, 9, 10, 14, kuro[0])
    c.frame(4, 9, 10, 14, kuro[1])
    # Deep coated telephoto front glass element inside matte box
    c.rect(5, 10, 8, 13, gl[1])
    c.rect(6, 10, 8, 12, gl[3])
    c.dot(6, 10, gl[6])  # crisp lens reflection glint
    c.dot(7, 11, gl[5])

    # Slim 5-inch Top Field Monitor on magic arm (x=14..22, y=1..6, slim 1px bezel per Class C/B!)
    c.vline(18, 6, 8, st[4])  # monitor cold-shoe mount arm
    c.rect(14, 1, 22, 6, kuro[0])  # slim 1px monitor bezel
    c.hline(14, 22, 1, st[3])      # 1px top bezel highlight
    # Bright live-view screen (x=15..21, y=2..5)
    c.rect(15, 2, 21, 5, gl[2])
    c.rect(16, 2, 19, 4, kn[4])    # actor face preview in frame
    c.hline(15, 21, 5, tl[4])      # green/teal audio/waveform bar at bottom of monitor
    c.dot(20, 2, rd[4])            # REC tally dot on monitor

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c17-self-photo-booth (3x3 = 48x48, FormClass A)
#    Trendy pastel-pink and cream Korean 4-cut self-photo booth kiosk with
#    striped fabric curtain doorway, illuminated logo, and print slot
# ---------------------------------------------------------------------------
def gen_self_photo_booth() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    pk = P["pink"]
    kn = P["kinari"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    st = P["steel"]
    kuro = P["kuro"]
    ink = P["ink"]
    rd = P["red"]
    tl = P["teal"]
    yl = P["yellow"]
    bl = P["blue"]
    asp = P["asphalt"]

    # Ground contact shadow (shifted slightly right-down, no trapezoid walls!)
    c.rect(4, 45, 45, 46, asp[1])
    c.vline(45, 11, 45, asp[2])

    # Main Class A rectangular booth volume: x=3..44, y=2..45
    # 1) Deep 3/4 Top Roof Plane (y=2..8 = 7px flat roof + y=9 bright front edge + y=10 eave shadow)
    c.rect(3, 2, 44, 8, pk[4])
    c.hline(3, 44, 2, pk[2])       # back top outline
    c.vline(3, 2, 9, pk[2])
    c.vline(44, 2, 9, pk[1])
    # Inner cream roof deck panel & ventilation louver unit on top (proves 3/4 top view!)
    c.rect(6, 3, 41, 7, kn[4])
    c.hline(6, 41, 3, pk[3])
    c.rect(14, 4, 26, 6, st[4])    # top exhaust fan / AC low-profile box
    c.hline(15, 25, 5, st[2])
    c.rect(31, 4, 38, 6, kn[5])    # top electrical junction hatch
    # Front roof bevel & eave shadow
    c.hline(3, 44, 9, pk[5])       # 1px crisp front roof edge highlight
    c.hline(4, 43, 10, pk[2])      # 1px eave shadow under roof overhang

    #Outer vertical booth walls (strictly straight x=3 and x=44 from y=10..44)
    c.rect(3, 11, 44, 44, pk[4])
    c.vline(3, 10, 44, pk[1])
    c.vline(44, 10, 44, pk[1])
    c.vline(4, 11, 43, pk[5])      # left vertical highlight trim
    c.hline(3, 44, 44, pk[1])      # base kickplate border

    # 2) Illuminated Header Lightbox Sign (x=5..42, y=11..18)
    c.rect(5, 11, 42, 18, pk[2])   # sign frame
    c.rect(6, 12, 41, 17, wh[6])   # glowing cream-white acrylic lightbox
    c.hline(6, 41, 12, cr[5])
    # Cute pixel Camera Icon on left of sign (x=8..13, y=13..16)
    c.rect(8, 14, 13, 16, pk[2])
    c.rect(9, 13, 12, 13, pk[2])
    c.rect(10, 14, 11, 15, wh[6])
    # Bold pixel "PHOTO" / Korean 4-cut block letters + heart (x=16..39, y=13..16)
    # Heart badge on right (x=36..40, y=13..16)
    c.dot(37, 13, rd[3]); c.dot(39, 13, rd[3])
    c.hline(36, 40, 14, rd[4])
    c.hline(37, 39, 15, rd[3])
    c.dot(38, 16, rd[2])
    # Crisp pixel "4-CUT" motif (x=16..33, y=13..16)
    # '4'
    c.vline(16, 13, 15, pk[1]); c.hline(16, 18, 15, pk[1]); c.vline(18, 13, 16, pk[1])
    # '-'
    c.hline(20, 21, 14, pk[3])
    # 'C'
    c.vline(23, 13, 16, pk[1]); c.hline(23, 25, 13, pk[1]); c.hline(23, 25, 16, pk[1])
    # 'U'
    c.vline(27, 13, 16, pk[1]); c.vline(29, 13, 16, pk[1]); c.hline(27, 29, 16, pk[1])
    # 'T'
    c.hline(31, 33, 13, pk[1]); c.vline(32, 13, 16, pk[1])

    # Center vertical partition dividing Entrance Doorway (left) & Kiosk Panel (right)
    c.vline(24, 19, 43, pk[2])
    c.vline(25, 19, 43, pk[5])

    # 3) Left Side: Booth Doorway with Striped Pastel Curtain (x=5..23, y=19..43)
    # Recessed dark cozy booth interior
    c.rect(5, 19, 23, 43, ink[1])
    c.rect(6, 20, 22, 23, cr[5])   # warm overhead studio booth ceiling light glow inside!
    c.hline(6, 22, 24, cr[3])
    # Peek of round white posing stool & floor mat inside bottom-right of doorway
    c.rect(16, 41, 22, 43, kn[2])
    c.hline(18, 22, 37, wh[5])     # stool seat inside booth
    c.hline(18, 22, 38, kn[3])
    c.vline(20, 39, 42, st[3])     # stool leg

    # Chrome curtain rod across top of doorway (y=20)
    c.hline(5, 23, 20, st[5])
    c.hline(5, 23, 21, st[2])

    # Trendy vertical pink & cream striped pleated fabric curtain (x=6..18, y=21..42, gathered slightly left)
    for col_idx, cx in enumerate(range(6, 18)):
        is_pink = (col_idx // 2) % 2 == 0
        is_fold_shadow = (col_idx % 2 == 1)
        if is_pink:
            shade = pk[3] if is_fold_shadow else pk[4]
        else:
            shade = kn[4] if is_fold_shadow else cr[6]
        # Curtain gathers slightly around y=33 via tieback!
        max_x_at_waist = 15 if 31 <= 33 else 17
        for cy in range(21, 42):
            # Slight inward gather curve on right edge of curtain around y=32..35
            if cx == 17 and 30 <= cy <= 36:
                continue
            if cx == 16 and 32 <= cy <= 34:
                continue
            c.dot(cx, cy, shade)
        # Scalloped curtain bottom hem
        hem_y = 42 if (col_idx % 2 == 0) else 41
        if cx <= 16:
            c.dot(cx, hem_y, pk[2] if is_pink else kn[3])
    # Cute cream ribbon tieback holding curtain at y=33
    c.hline(6, 15, 33, rd[4])
    c.hline(6, 15, 34, pk[2])

    # 4) Right Side: Cream Self-Photo Kiosk Front Console (x=26..42, y=19..43)
    c.rect(26, 19, 42, 43, kn[5])
    c.frame(26, 19, 42, 43, kn[3])

    # Upper Ring-Light Camera Window (centered at x=34, y=23)
    c.rect(31, 20, 37, 26, wh[6])  # glowing square/round ring-light halo
    c.dot(31, 20, kn[5]); c.dot(37, 20, kn[5]); c.dot(31, 26, kn[5]); c.dot(37, 26, kn[5])
    c.rect(32, 21, 36, 25, kuro[1])  # dark DSLR camera window
    c.rect(33, 22, 35, 24, gl[2])
    c.dot(33, 22, gl[6])             # lens reflection sparkle

    # Live Touchscreen Display (x=28..40, y=28..35)
    c.rect(28, 28, 40, 35, kuro[1])
    c.rect(29, 29, 39, 34, gl[5])
    # 2x2 live 4-cut preview grid on touchscreen
    c.rect(30, 30, 33, 31, pk[4])
    c.rect(35, 30, 38, 31, yl[4])
    c.rect(30, 32, 33, 33, bl[4])
    c.rect(35, 32, 38, 33, pk[5])

    # Card / QR Payment Terminal on left (x=28..32, y=37..40)
    c.rect(28, 37, 32, 40, kuro[1])
    c.hline(29, 31, 38, tl[4])     # glowing payment reader bar
    c.dot(30, 39, yl[4])

    # Photo Print Dispensing Slot on right (x=34..40, y=37..42) with 4-cut photo strip!
    c.rect(34, 37, 40, 39, kuro[0])
    c.hline(34, 40, 37, st[3])
    # Tiny white 4-cut vertical photo strip hanging out of slot (x=36..38, y=38..42)
    c.rect(36, 38, 38, 42, wh[6])
    c.dot(37, 39, pk[3])
    c.dot(37, 40, bl[4])
    c.dot(37, 41, rd[3])

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c17-photo-prop-rack (3x2 = 48x32, FormClass A)
#    Fun photo-booth prep station with round LED vanity mirror, hair
#    straightener, funky sunglasses, and animal-ear headbands on pegs
# ---------------------------------------------------------------------------
def gen_photo_prop_rack() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pk = P["pink"]
    kn = P["kinari"]
    cr = P["cream"]
    wh = P["white"]
    gl = P["glass"]
    st = P["steel"]
    kuro = P["kuro"]
    cd = P["cedar"]
    rd = P["red"]
    yl = P["yellow"]
    gn = P["green"]
    bl = P["blue"]
    asp = P["asphalt"]

    # Ground contact shadow
    c.rect(4, 30, 45, 31, asp[1])

    # Upper Pegboard & Vanity Backboard (x=4..43, y=2..15)
    # 3px top cap shelf molding showing 3/4 depth
    c.rect(3, 1, 44, 3, pk[4])
    c.hline(3, 44, 1, pk[2])
    c.hline(4, 43, 2, pk[5])
    c.hline(3, 44, 3, pk[3])
    c.vline(3, 1, 15, pk[1])
    c.vline(44, 1, 15, pk[1])

    # Cream pegboard backing (x=4..43, y=4..15)
    c.rect(4, 4, 43, 15, cr[5])
    for py in (6, 10, 13):
        for px in range(22, 42, 4):
            c.dot(px, py, kn[3])

    # Left side: Glowing Round LED Vanity Mirror (center x=12, y=9, r=5.5)
    c.ellipse_fill(12.0, 9.5, 5.8, 5.5, pk[3])
    c.ellipse_fill(12.0, 9.5, 5.0, 4.8, wh[6])  # bright white LED vanity ring!
    c.ellipse_fill(12.0, 9.5, 3.6, 3.4, gl[4])  # mirror glass
    # Crisp diagonal mirror specular streaks
    c.line(10, 8, 12, 6, gl[6])
    c.line(11, 11, 14, 8, wh[6])
    c.line(13, 12, 15, 10, gl[5])

    # Right side of pegboard (x=21..42): Cute Animal-Ear & Crown Headbands on pegs!
    # 1) Bunny-ear headband (x=21..26, y=4..9) with crisp pink-cream contour so it pops!
    c.rect(21, 4, 22, 6, pk[3]); c.rect(24, 4, 25, 6, pk[3])
    c.vline(21, 4, 6, wh[6]); c.vline(25, 4, 6, wh[6])
    c.dot(22, 5, pk[4]); c.dot(24, 5, pk[4])
    c.hline(21, 25, 7, pk[3])
    c.hline(22, 24, 7, wh[6])
    c.vline(21, 7, 9, pk[2]); c.vline(25, 7, 9, pk[2])

    # 2) Brown Bear-ear headband (x=28..33, y=5..9)
    c.rect(28, 5, 29, 6, cd[3]); c.rect(32, 5, 33, 6, cd[3])
    c.dot(29, 6, cd[5]); c.dot(32, 6, cd[5])
    c.hline(29, 32, 7, cd[4])
    c.vline(28, 7, 9, cd[2]); c.vline(33, 7, 9, cd[2])

    # 3) Frog-eye green headband (x=36..41, y=5..9)
    c.rect(36, 5, 37, 6, gn[4]); c.rect(40, 5, 41, 6, gn[4])
    c.dot(37, 5, wh[6]); c.dot(40, 5, wh[6])
    c.hline(37, 40, 7, gn[3])
    c.vline(36, 7, 9, gn[2]); c.vline(41, 7, 9, gn[2])

    # Lower peg row (y=11..14): Gold party crown & red heart sunglasses hanging!
    # Gold crown headband (x=23..28, y=10..14)
    c.dot(24, 10, yl[5]); c.dot(26, 10, yl[5]); c.dot(28, 10, yl[5])
    c.hline(24, 28, 11, yl[4])
    c.vline(24, 12, 14, yl[3]); c.vline(28, 12, 14, yl[3])
    # Funky pixel sunglasses on peg (x=32..39, y=11..13)
    c.rect(32, 11, 34, 13, rd[4]); c.rect(36, 11, 38, 13, rd[4])
    c.dot(33, 12, kuro[1]); c.dot(37, 12, kuro[1])
    c.dot(35, 11, rd[3])

    # FormClass A Vanity Counter Base (x=3..44, y=15..29)
    # 1) Deep 3/4 Countertop Plane (y=15..20 = 6px flat top + y=21 front lip + y=22 eave shadow)
    c.rect(3, 15, 44, 20, wh[5])
    c.hline(3, 44, 15, kn[3])
    c.vline(3, 15, 29, pk[1])
    c.vline(44, 15, 29, pk[1])
    c.rect(4, 16, 43, 19, wh[6])
    c.hline(3, 44, 21, kn[4])      # 1px front lip bevel
    c.hline(4, 43, 22, pk[2])      # 1px eave shadow under counter overhang

    # Props resting on the 3/4 countertop surface (y=15..19):
    # Pink hair straightener / flat iron on heat mat (x=6..14, y=16..19)
    c.rect(6, 17, 14, 19, kn[3])   # silicone heat mat
    c.hline(7, 13, 17, pk[3])      # top tong of hair straightener
    c.hline(7, 13, 18, pk[2])      # bottom tong
    c.dot(12, 17, wh[6])           # ceramic plate glint
    c.line(6, 18, 4, 20, kuro[1])  # cord
    # Comb & hairbrush cup (x=17..20, y=14..18)
    c.rect(17, 16, 20, 19, pk[4])
    c.vline(18, 14, 16, yl[4])     # yellow comb sticking up
    c.vline(19, 13, 16, cd[4])     # wooden brush handle
    # Funky sunglasses display tray on right of counter (x=24..41, y=16..19)
    c.rect(24, 16, 41, 19, pk[5])
    c.frame(24, 16, 41, 19, pk[3])
    # Blue star shades + yellow shades inside tray
    c.rect(26, 17, 28, 18, bl[4]); c.rect(30, 17, 32, 18, bl[4]); c.dot(29, 17, st[5])
    c.rect(35, 17, 36, 18, yl[4]); c.rect(38, 17, 39, 18, yl[4]); c.dot(37, 17, yl[3])

    # 2) Front Vertical Cabinet Face (x=4..43, y=23..29)
    c.rect(4, 23, 43, 29, pk[4])
    c.hline(3, 44, 29, pk[1])
    # Left & Center pastel cream drawers + Right open cubby with extra mirror/tissues
    c.rect(6, 24, 17, 28, kn[5])
    c.frame(6, 24, 17, 28, pk[3])
    c.rect(11, 26, 12, 26, yl[4])  # brass pull knob

    c.rect(19, 24, 30, 28, kn[5])
    c.frame(19, 24, 30, 28, pk[3])
    c.rect(24, 26, 25, 26, yl[4])

    # Right open cubby with pastel tissue box / wipe bin
    c.rect(32, 24, 41, 28, pk[2])
    c.rect(34, 25, 39, 28, bl[5])
    c.hline(36, 37, 24, wh[6])     # white tissue puffing up

    # Pink hairdryer holstered on left side bracket (x=1..3, y=20..25)
    c.rect(1, 20, 2, 22, pk[3])
    c.dot(1, 20, st[5])
    c.vline(2, 22, 25, kuro[1])

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c17-reflector-cstand (2x3 = 32x48, FormClass C)
#    Chrome studio C-stand weighted with a sandbag holding a tilted
#    silver-white oval photo light reflector disc
# ---------------------------------------------------------------------------
def gen_reflector_cstand() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = P["steel"]
    kuro = P["kuro"]
    cw = P["coolwhite"]
    wh = P["white"]
    og = P["orange"]
    sw = P["straw"]
    asp = P["asphalt"]

    # Ground contact shadows (under C-stand base + projected oval shadow of reflector)
    c.ellipse_fill(13.0, 44.0, 6.5, 2.0, asp[1])
    c.ellipse_fill(20.0, 43.5, 7.5, 2.5, asp[1])

    # Chrome C-stand nested turtle-base legs (centered at x=21, y=38..45)
    bx = 21
    # Back tall nested C-leg (y=38..41)
    c.hline(16, 26, 39, st[3])
    c.vline(16, 39, 41, st[2]); c.vline(26, 39, 41, kuro[1])
    # Mid nested C-leg (y=41..43)
    c.hline(14, 27, 42, st[4])
    c.vline(14, 42, 44, st[2]); c.vline(27, 42, 44, kuro[1])
    # Front main C-leg (y=44..45)
    c.hline(13, 28, 44, st[5])
    c.hline(13, 28, 45, kuro[1])

    # Orange/tan studio Saddle Sandbag draped heavily over left-front C-stand leg (x=14..19, y=39..45)
    c.rect(14, 40, 19, 44, og[3])
    c.hline(15, 18, 39, og[4])     # top rounded fold of sandbag
    c.vline(14, 40, 44, og[1])
    c.vline(19, 40, 44, og[1])
    c.hline(14, 19, 44, og[1])
    c.vline(16, 40, 43, sw[4])     # canvas webbing strap down center of sandbag
    c.dot(16, 39, kuro[1])         # sandbag carry handle loop

    # Tall Chrome Riser Column on right-center (x=20..22, y=6..43)
    c.vline(20, 6, 43, st[6])      # bright chrome specular left edge
    c.vline(21, 6, 43, st[4])      # chrome mid
    c.vline(22, 6, 43, st[1])      # dark chrome right edge
    # Riser T-handle locks
    for ry in (18, 29):
        c.rect(19, ry, 23, ry + 1, st[2])
        c.dot(23, ry, kuro[1])
        c.dot(24, ry, kuro[0])

    # Top Gobo Grip Head & Angled Boom Grip Arm (y=5..13)
    c.rect(19, 6, 23, 9, st[3])
    c.frame(19, 6, 23, 9, kuro[1])
    c.dot(20, 7, st[6])
    # Boom arm extending diagonally from upper-right (24, 5) through gobo head down-left to (6, 13)
    c.line(25, 5, 5, 13, st[5])
    c.line(25, 6, 5, 14, st[1])
    # End gobo knuckle clamping top of reflector
    c.rect(10, 9, 13, 12, kuro[1])
    c.dot(11, 10, st[5])

    # Large Tilted Silver-White Oval 5-in-1 Reflector Disc (centered at x=13.5, y=22.5, rx=9.2, ry=11.0)
    # Drawn with slight 3/4 tilt & taut black spring-steel zippered rim!
    cx, cy, rx, ry = 13.0, 22.5, 9.2, 11.2
    for y in range(10, 36):
        for x in range(3, 24):
            # Slightly tilted ellipse equation for authentic 3/4 reflector angle
            dx = (x - cx)
            dy = (y - cy)
            u = (dx * 0.94 + dy * 0.34) / rx
            v = (-dx * 0.34 + dy * 0.94) / ry
            d2 = u * u + v * v
            if d2 <= 1.0:
                if d2 >= 0.80:
                    # Taut black spring-steel fabric rim
                    c.dot(x, y, kuro[0] if dx + dy > 0 else kuro[2])
                elif d2 >= 0.68:
                    # Inner silver seam ring
                    c.dot(x, y, st[4])
                else:
                    # Metallic silver-white diagonal sheen bands across taut reflector!
                    band = dx * 0.8 + dy * 0.9
                    if -3.5 <= band <= 1.5:
                        c.dot(x, y, wh[6])
                    elif -6.5 <= band < -3.5 or 1.5 < band <= 4.5:
                        c.dot(x, y, cw[5])
                    elif band < -6.5:
                        c.dot(x, y, cw[4])
                    else:
                        c.dot(x, y, st[5] if (x + y) % 2 == 0 else cw[3])

    # Bottom clip holding reflector edge to C-stand shaft for wind stability
    c.rect(19, 25, 22, 27, kuro[1])
    c.dot(20, 26, st[5])

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c17-darkroom-enlarge (3x2 = 48x32, FormClass A)
#    Analog film darkroom workbench with tall column photo enlarger, red
#    safelight glow, developing trays, and hanging negative strips
# ---------------------------------------------------------------------------
def gen_darkroom_enlarge() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = P["darkwood"]
    wd = P["wood"]
    pv = P["pavement"]
    st = P["steel"]
    kuro = P["kuro"]
    wh = P["white"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    tl = P["tile"]
    cha = P["cha"]
    asp = P["asphalt"]

    # Ground contact shadow
    c.rect(4, 30, 45, 31, asp[1])

    # Upper Right: Darkroom Drying Line + Hanging 35mm Film Negative Strips + Red Safelight!
    # Red Safelight lamp mounted upper-center-right (x=23..28, y=1..6)
    c.vline(25, 1, 2, kuro[1])
    c.rect(23, 2, 27, 3, kuro[2])  # metal hood
    c.rect(23, 4, 27, 6, rd[3])    # glowing crimson safelight dome!
    c.rect(24, 4, 26, 5, rd[5])
    c.dot(25, 4, og[5])            # warm safelight filament core
    # Subtle red safelight halo rim on nearby wire
    c.hline(21, 45, 3, st[3])      # taut steel film-drying wire across right wall

    # 3 hanging 35mm film negative strips clipped to wire (x=31..33, x=36..38, x=41..43)
    for fx, flen in ((31, 11), (36, 12), (41, 10)):
        c.dot(fx + 1, 2, st[5])    # silver film clip on wire
        c.dot(fx + 1, 3, st[4])
        c.rect(fx, 4, fx + 2, flen, cha[1])  # amber-brown 35mm negative strip
        for fy in range(4, flen + 1, 2):
            c.dot(fx, fy, cha[3])            # sprocket holes & negative frames
            c.dot(fx + 1, fy, cha[5])        # exposed negative frame density
            c.dot(fx + 2, fy, cha[2])
        c.hline(fx, fx + 2, flen, st[4])     # bottom weighted film clip

    # FormClass A Darkroom Workbench (x=3..44, y=13..29)
    # 1) Deep 3/4 Workbench Top Plane (y=13..19 = 7px flat top + y=20 front edge + y=21 eave shadow)
    c.rect(3, 13, 44, 19, pv[2])
    c.hline(3, 44, 13, dw[1])      # back top edge
    c.vline(3, 13, 29, dw[0])
    c.vline(44, 13, 29, dw[0])
    c.rect(4, 14, 43, 18, pv[3])   # chemical-resistant slate grey surface
    # Subtle crimson safelight bounce glow on upper-right tabletop!
    c.rect(22, 14, 29, 16, rd[1])
    c.hline(3, 44, 20, pv[4])      # 1px front tabletop edge bevel
    c.hline(4, 43, 21, dw[0])      # 1px deep eave shadow

    # 2) Lower Workbench Frame, Shelf & Darkroom Chemical Jugs (y=22..29)
    c.rect(4, 22, 43, 29, dw[2])
    # Sturdy front corner legs & center post
    c.rect(4, 22, 6, 29, dw[3]); c.vline(6, 22, 29, dw[1])
    c.rect(21, 22, 23, 29, dw[3])
    c.rect(41, 22, 43, 29, dw[3]); c.vline(41, 22, 29, dw[1])
    # Under-bench open chemical shelf (y=23..28)
    c.rect(7, 23, 20, 27, dw[1])
    c.rect(24, 23, 40, 27, dw[1])
    c.hline(7, 20, 28, dw[4])
    c.hline(24, 40, 28, dw[4])
    # Amber glass developer / stop / fixer chemical jugs on lower shelf
    for jx, cap_c in ((9, rd[4]), (14, yl[4]), (26, wh[5])):
        c.rect(jx, 24, jx + 3, 27, cha[3])
        c.vline(jx, 25, 27, og[4])
        c.rect(jx + 1, 25, jx + 2, 26, wh[5])  # white chemical label
        c.hline(jx + 1, jx + 2, 23, cap_c)     # color-coded bottle cap!
    # Box of Ilford photo paper on lower right shelf (x=32..39, y=25..27)
    c.rect(32, 25, 39, 27, wh[4])
    c.hline(32, 39, 25, rd[3])

    # Left on Workbench: Tall Column Analog Photo Enlarger (x=6..19, y=1..18)
    # White laminated enlarger baseboard on benchtop (x=6..18, y=15..18)
    c.rect(6, 15, 18, 18, wh[4])
    c.frame(6, 15, 18, 18, pv[1])
    # Yellow-masked printing easel with B&W print paper inside (x=9..16, y=16..17)
    c.rect(9, 16, 16, 17, yl[3])
    c.rect(10, 16, 15, 17, wh[6])
    # Tall calibrated steel enlarger column at rear-left (x=7..8, y=1..15)
    c.vline(7, 1, 15, st[5])
    c.vline(8, 1, 15, kuro[1])
    # Horizontal arm & black bellows condenser head (x=9..16, y=2..11)
    c.hline(8, 12, 5, st[4])
    c.rect(10, 2, 15, 5, kuro[2])  # lamp house top (3/4 cap)
    c.hline(10, 15, 2, st[4])
    c.frame(10, 2, 15, 5, kuro[0])
    # Accordion bellows & negative stage + red filter swing
    c.rect(11, 6, 14, 9, kuro[1])
    c.hline(10, 15, 7, st[4])      # 35mm negative carrier plate
    c.hline(11, 14, 9, kuro[0])
    c.rect(12, 10, 13, 11, st[3])  # enlarger lens
    c.dot(14, 11, rd[4])           # swing-away red safety filter!

    # Right on Workbench: Three 3/4 Developing Trays (Developer, Stop Bath, Fixer)
    trays = [
        (21, 27, rd[3], rd[4], rd[1]),   # Red tray (Developer)
        (29, 35, wh[5], wh[6], wh[2]),   # White tray (Stop bath)
        (37, 43, tl[4], tl[5], tl[1]),   # Blue tray (Fixer)
    ]
    for tx0, tx1, mid_c, hi_c, dk_c in trays:
        c.rect(tx0, 14, tx1, 18, mid_c)
        c.hline(tx0, tx1, 14, hi_c)      # top back tray rim
        c.vline(tx0, 14, 18, hi_c)       # left tray rim
        c.vline(tx1, 14, 18, dk_c)
        c.hline(tx0, tx1, 18, dk_c)      # front tray wall
        # Liquid bath + submerged B&W photo print developing inside!
        c.rect(tx0 + 1, 15, tx1 - 1, 17, dk_c)
        c.rect(tx0 + 2, 15, tx1 - 1, 17, wh[5])
        c.dot(tx0 + 3, 16, pv[2])        # emerging B&W portrait silhouette!
        c.dot(tx0 + 4, 16, pv[3])
    # Bamboo darkroom print tongs resting across edge of first tray
    c.line(26, 13, 28, 16, yl[4])

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c17-photo-retouch-pc (3x2 = 48x32, FormClass A)
#    Color-calibrated photo studio editing desk with hooded wide-gamut monitor,
#    pen tablet, and wide-format ink photo printer
# ---------------------------------------------------------------------------
def gen_photo_retouch_pc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    kuro = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    gl = P["glass"]
    kn = P["kinari"]
    bl = P["blue"]
    pk = P["pink"]
    tl = P["teal"]
    yl = P["yellow"]
    rd = P["red"]
    gn = P["green"]
    asp = P["asphalt"]

    # Ground contact shadow
    c.rect(4, 30, 45, 31, asp[1])

    # FormClass A Studio Editing Desk (x=2..45, y=13..29)
    # 1) Deep 3/4 Walnut/Birch Desktop Plane (y=13..19 = 7px flat top + y=20 front lip + y=21 shadow)
    c.rect(2, 13, 45, 19, cd[4])
    c.hline(2, 45, 13, wd[2])      # back edge outline
    c.vline(2, 13, 20, wd[1])
    c.vline(45, 13, 20, wd[1])
    c.rect(3, 14, 44, 18, cd[5])   # warm studio birch/cedar desktop surface
    # Subtle wood grain streaks on desktop
    c.hline(5, 16, 15, cd[4]); c.hline(22, 34, 17, cd[4])
    c.hline(2, 45, 20, cd[6])      # 1px crisp front bevel highlight
    c.hline(3, 44, 21, dw[1])      # 1px under-desk eave shadow

    # 2) Lower Desk Legs, Workstation PC Tower & Storage Pedestal (y=22..29)
    # Dark steel leg frames + knee space
    c.rect(3, 22, 4, 29, kuro[1])
    c.rect(43, 22, 44, 29, kuro[1])
    c.rect(5, 22, 42, 28, dw[1])   # recessed knee space shadow
    # Left under-desk Workstation Tower PC (x=5..12, y=22..29)
    c.rect(5, 22, 12, 29, kuro[2])
    c.frame(5, 22, 12, 29, kuro[0])
    c.vline(6, 23, 28, st[2])      # brushed front mesh
    c.dot(10, 23, bl[5])           # glowing blue power LED
    c.hline(8, 10, 25, st[3])      # SD card reader slot
    # Right under-desk 2-drawer cabinet holding photo paper boxes (x=32..42, y=22..29)
    c.rect(32, 22, 42, 29, cd[3])
    c.frame(32, 22, 42, 29, wd[1])
    c.hline(33, 41, 25, wd[1])
    c.hline(36, 38, 23, st[5])     # drawer handle 1
    c.hline(36, 38, 27, st[5])     # drawer handle 2

    # Upper Left/Center: Hooded Color-Calibrated Wide-Gamut Monitor (x=5..24, y=2..15)
    # Monitor stand base on desk (x=12..17, y=13..15)
    c.rect(12, 14, 17, 15, st[3])
    c.vline(14, 12, 14, st[4]); c.vline(15, 12, 14, kuro[1])
    # Slim Shading Hood (2px anti-glare top hood visor + side blinders per Class B/A rule!)
    c.rect(5, 2, 24, 3, kuro[2])
    c.hline(5, 24, 2, st[2])       # 2px slim sun-hood top highlight
    c.rect(5, 4, 24, 12, kuro[0])  # matte-black anti-glare hood & slim bezel
    c.vline(5, 3, 12, kuro[1])     # left shading wing
    c.vline(24, 3, 12, kuro[0])    # right shading wing
    # Calibrated Wide-Gamut Screen (x=7..22, y=4..11) — Lightroom / Capture One UI!
    c.rect(7, 4, 22, 11, asp[1])
    # Left thumbnail filmstrip (x=7..8)
    c.dot(8, 5, bl[4]); c.dot(8, 7, pk[4]); c.dot(8, 9, gn[4])
    # Center portrait retouch canvas (x=10..17, y=5..10)
    c.rect(10, 5, 17, 10, bl[5])   # sky/studio backdrop in photo
    c.rect(12, 6, 15, 8, kn[4])    # subject face
    c.hline(12, 15, 5, dw[2])      # hair
    c.rect(11, 9, 16, 10, pk[3])   # pastel outfit
    # Right RGB histogram & color wheels panel (x=19..22, y=4..10)
    c.dot(19, 5, rd[4]); c.dot(20, 5, gn[4]); c.dot(21, 5, bl[4])  # RGB histogram peaks
    c.hline(19, 21, 7, yl[4])      # slider 1
    c.hline(19, 21, 9, tl[4])      # slider 2
    # Colorimeter calibration puck hanging / resting by monitor base (x=6..7, y=14..15)
    c.rect(6, 14, 7, 15, kuro[1]); c.dot(6, 14, wh[5])

    # Compact Keyboard + Wacom Pen Tablet on 3/4 desktop (y=15..19)
    # Compact aluminum keyboard (x=8..16, y=16..18)
    c.rect(8, 16, 16, 18, st[5])
    c.hline(9, 15, 17, st[3])
    # Wacom graphic pen tablet + stylus (x=18..25, y=15..18)
    c.rect(18, 15, 25, 18, kuro[1])
    c.rect(19, 16, 24, 17, asp[3])  # active drawing area
    c.dot(18, 16, wh[6])            # tablet power LED
    c.line(22, 17, 25, 14, st[5])   # angled stylus pen

    # Right on Desk: Wide-Format Inkjet Photo Printer (x=27..43, y=7..18)
    # 4px 3/4 top lid of boxy wide-format photo printer (y=7..10)
    c.rect(27, 7, 43, 10, kuro[2])
    c.hline(27, 43, 7, st[3])
    c.rect(29, 8, 41, 9, kuro[3])   # top paper feed smoked cover
    c.hline(27, 43, 11, st[4])      # 1px front bevel of printer top
    # Rear upright glossy photo paper sheet loaded in top feeder (x=31..39, y=4..7)
    c.rect(31, 4, 39, 7, wh[5])
    c.frame(31, 4, 39, 7, st[3])
    c.rect(32, 5, 38, 6, wh[6])
    # Printer front body (y=12..16) with CMYK ink level LEDs
    c.rect(27, 12, 43, 16, kuro[1])
    c.frame(27, 12, 43, 16, kuro[0])
    c.dot(39, 13, tl[4])            # Cyan ink LED
    c.dot(40, 13, pk[4])            # Magenta ink LED
    c.dot(41, 13, yl[4])            # Yellow ink LED
    # Freshly printed glossy color portrait emerging onto front output tray (x=30..40, y=15..19)
    c.rect(30, 15, 40, 19, wh[6])
    c.rect(32, 16, 38, 18, bl[4])
    c.rect(34, 16, 36, 17, kn[4])
    c.hline(33, 37, 18, pk[4])

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c17-camera-dry-cab (2x3 = 32x48, FormClass A)
#    Matte-black glass-door electronic camera dry-cabinet with glowing
#    humidity gauge neatly displaying DSLR bodies and white zoom lenses
# ---------------------------------------------------------------------------
def gen_camera_dry_cab() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kuro = P["kuro"]
    st = P["steel"]
    asp = P["asphalt"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    tl = P["teal"]
    rd = P["red"]
    bl = P["blue"]
    yl = P["yellow"]

    # Ground contact shadow
    c.rect(5, 45, 28, 46, asp[1])
    c.vline(28, 10, 45, asp[2])

    # FormClass A Tall Matte-Black Cabinet (x=4..27, y=2..45)
    # 1) Strict 3/4 Top Plane (y=2..8 = 7px flat horizontal steel top + y=9 front highlight + y=10 eave)
    c.rect(4, 2, 27, 8, kuro[2])
    c.hline(4, 27, 2, kuro[0])
    c.vline(4, 2, 9, kuro[1])
    c.vline(27, 2, 9, kuro[0])
    c.rect(5, 3, 26, 7, asp[2])    # powder-coated matte top panel
    # Subtle lens pouch & yellow SD card case resting on top surface (proves horizontal top!)
    c.rect(7, 4, 12, 6, kuro[1])
    c.hline(8, 11, 4, st[3])
    c.rect(18, 4, 22, 6, yl[3])
    c.hline(18, 22, 4, yl[4])
    # Front top bevel & eave shadow
    c.hline(4, 27, 9, st[3])       # 1px crisp front steel edge
    c.hline(5, 26, 10, kuro[0])    # 1px eave shadow

    # 2) Front Cabinet Body (x=4..27, y=11..44, strict vertical outer walls!)
    c.rect(4, 11, 27, 44, kuro[1])
    c.frame(4, 11, 27, 44, kuro[0])
    # Leveling rubber feet at y=45
    c.rect(5, 44, 7, 45, kuro[0]); c.rect(24, 44, 26, 45, kuro[0])

    # Digital Hygrometer Control Header Bar (x=5..26, y=11..14)
    c.rect(5, 11, 26, 14, kuro[2])
    c.hline(5, 26, 14, kuro[0])
    # Glowing cyan/teal LED humidity display ("38%" RH)
    c.rect(11, 12, 18, 13, gl[0])
    c.dot(12, 12, tl[5]); c.dot(13, 13, tl[4])
    c.dot(15, 12, tl[5]); c.dot(15, 13, tl[5])
    c.dot(17, 12, bl[4])           # dehumidifier active blue LED
    c.dot(24, 12, st[5])           # silver key lock cylinder

    # Framed Tempered Glass Door (x=5..26, y=15..43)
    c.frame(5, 15, 26, 43, st[2])
    # Vertical brushed-silver door handle on left stile (x=6, y=25..32)
    c.vline(6, 25, 32, st[5])
    c.dot(6, 25, wh[6])
    # Dark dehumidified interior background with subtle cool LED cabinet strip glow at top
    c.rect(7, 16, 25, 42, gl[0])
    c.hline(8, 24, 16, gl[3])      # interior top cool LED strip

    # --- Shelf 1 (y=17..24): Twin Pro DSLR / Mirrorless Camera Bodies ---
    c.hline(7, 25, 24, st[3])      # sliding perforated steel shelf 1
    # Left DSLR body with red L-ring mount
    c.rect(8, 19, 14, 23, kuro[2])
    c.rect(10, 18, 12, 19, kuro[3])  # pentaprism hump + hotshoe
    c.dot(11, 18, st[5])
    c.rect(10, 20, 12, 22, rd[3])    # red lens mount ring
    c.dot(11, 21, gl[5])             # front lens glass
    # Right Pro Mirrorless body with silver prime lens
    c.rect(17, 19, 23, 23, kuro[2])
    c.rect(19, 18, 21, 19, st[4])    # vintage silver top plate
    c.rect(19, 20, 21, 22, st[4])
    c.dot(20, 21, gl[6])

    # --- Shelf 2 (y=25..33): Signature White Telephoto Zoom Lenses (70-200mm & 400mm) ---
    c.hline(7, 25, 33, st[3])      # shelf 2
    # Standing white telephoto L-lens on left (x=9..12, y=26..32)
    c.rect(9, 26, 12, 32, wh[5])
    c.vline(9, 26, 32, wh[6])
    c.hline(9, 12, 27, rd[4])      # iconic red luxury lens ring!
    c.hline(9, 12, 29, kuro[1])    # black rubber focus ring
    c.hline(9, 12, 26, kuro[1])    # lens hood rim
    # Horizontal white telephoto zoom lens resting on foam cradle on right (x=14..24, y=28..32)
    c.rect(14, 29, 24, 31, wh[5])
    c.hline(14, 24, 29, wh[6])
    c.vline(16, 29, 31, rd[4])     # red ring
    c.vline(19, 29, 31, kuro[1])   # black zoom ring
    c.vline(14, 29, 31, gl[4])     # front glass element
    c.hline(15, 23, 32, asp[3])    # wave-foam lens cradle pad

    # --- Shelf 3 (y=34..42): Medium-Format Camera + Prime Lens + Blue Rocket Air Blower ---
    c.hline(7, 25, 42, st[2])      # bottom floor liner
    # Medium format boxy camera body (x=8..14, y=36..41)
    c.rect(8, 36, 14, 41, kuro[2])
    c.hline(8, 14, 36, st[4])
    c.rect(10, 38, 12, 40, gl[4])
    c.dot(10, 38, gl[6])
    # Wide prime lens standing (x=16..19, y=37..41)
    c.rect(16, 37, 19, 41, kuro[2])
    c.hline(16, 19, 37, gl[5])
    c.hline(16, 19, 38, yl[4])     # gold nikkor-style ring
    # Blue rocket dust air-blower standing upright on right (x=21..24, y=36..41)
    c.vline(22, 36, 37, rd[4])     # red nozzle tip
    c.rect(21, 38, 23, 40, bl[4])  # blue rubber bulb
    c.dot(21, 38, bl[5])
    c.hline(21, 23, 41, bl[2])

    # Crisp diagonal tempered-glass door specular reflection glint (subtle 1px)
    c.line(8, 21, 13, 16, cw[5])
    c.line(18, 37, 23, 32, gl[5])

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c17-chroma-greenscr (4x3 = 64x48, FormClass B)
#     Taut bright chroma-key emerald green studio backdrop frame with clean
#     corner tracking crosses and floor edge sweep
# ---------------------------------------------------------------------------
def gen_chroma_greenscr() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kuro = P["kuro"]
    st = P["steel"]
    gn = P["green"]
    lw = P["lawn"]
    wh = P["white"]
    og = P["orange"]
    yl = P["yellow"]
    asp = P["asphalt"]

    # Ground contact shadow beneath frame feet and forward green floor sweep
    c.rect(3, 43, 61, 45, asp[1])
    c.hline(7, 58, 46, asp[2])

    # Rear & Front 3/4 stabilizing outrigger feet of modular aluminum frame (x=4..5, x=58..59)
    for fx in (4, 59):
        # Back outrigger foot (higher/darker for 3/4 depth)
        bx = fx - 2 if fx < 32 else fx + 2
        c.line(fx, 33, bx, 36, kuro[1])
        c.dot(bx, 36, kuro[0])
        # Forward outrigger foot alongside floor sweep (y=34..43)
        c.rect(fx - 1, 34, fx + 1, 43, kuro[2])
        c.vline(fx - 1, 34, 43, st[3])
        c.vline(fx + 1, 34, 43, kuro[0])
        # Heavy orange/black studio sandbag symmetrically draped over outer outrigger foot
        sx0 = 2 if fx < 32 else 58
        c.rect(sx0, 37, sx0 + 3, 40, og[3])
        c.hline(sx0, sx0 + 3, 37, og[4])
        c.hline(sx0, sx0 + 3, 40, kuro[0])

    # FormClass B Slim Aluminum Modular Truss Frame (x=4..59, y=3..34)
    # Slim 2px 3/4 top frame rail (y=3..4) — thin aluminum tube per Class B rule!
    c.hline(4, 59, 3, st[4])
    c.hline(4, 59, 4, kuro[1])
    # Left & Right vertical aluminum frame posts (x=4..5 and x=58..59, y=3..34)
    c.vline(4, 3, 34, st[3]); c.vline(5, 3, 34, kuro[1])
    c.vline(58, 3, 34, st[3]); c.vline(59, 3, 34, kuro[0])
    # Corner cast-metal gusset brackets
    c.rect(4, 3, 6, 5, kuro[2]); c.dot(4, 3, st[5])
    c.rect(57, 3, 59, 5, kuro[2]); c.dot(58, 3, st[5])

    # Elastic bungee tension cords lacing the green fabric taut inside the frame (1px gap/ties)
    c.hline(6, 57, 5, kuro[0])
    c.vline(6, 5, 33, kuro[0])
    c.vline(57, 5, 33, kuro[0])
    for tx in range(9, 56, 6):
        c.dot(tx, 5, st[4])        # silver grommet & bungee tie along top
    for ty in range(8, 33, 6):
        c.dot(6, ty, st[4])        # left grommets
        c.dot(57, ty, st[4])       # right grommets

    # Taut Bright Chroma-Key Emerald Green Studio Fabric Wall (x=7..56, y=6..32)
    for y in range(6, 33):
        base = gn[4] if y < 24 else lw[4]
        c.hline(7, 56, y, base)
        # Smooth upper-left studio key-light illumination gradient (no blotchy noise)
        if y < 20:
            lit_w = max(10, 44 - (y - 6) * 2)
            c.hline(8, min(55, 8 + lit_w), y, gn[5] if y < 12 else gn[4])
    # Subtle soft highlight core upper-left
    c.rect(10, 8, 34, 14, gn[5])

    # Smooth Cove Curve at Wall-to-Floor Sweep (y=33..35)
    c.hline(7, 56, 33, gn[3])
    c.hline(7, 56, 34, gn[2])      # concave cove crease shadow showing 3/4 wall-to-floor bend!
    c.hline(7, 56, 35, gn[3])

    # Forward Chroma-Key Floor Edge Sweep Pad (x=7..56, y=36..43, strict vertical sides!)
    for y in range(36, 44):
        c.hline(7, 56, y, gn[4] if y in (36, 43) else gn[5])
    c.vline(6, 34, 44, gn[2])
    c.vline(57, 34, 44, gn[1])
    # Black & yellow gaffer-taped front floor lip keeping chroma mat flat (y=44)
    c.hline(6, 57, 44, kuro[1])
    for gx in (9, 23, 39, 52):
        c.rect(gx, 43, gx + 2, 44, yl[4])

    # Crisp VFX Motion-Tracking Crosses ('+') in corners, center grid, and floor sweep!
    def draw_tracker(cx: int, cy: int, main_c: tuple[int, int, int, int], center_c: tuple[int, int, int, int]) -> None:
        c.hline(cx - 1, cx + 1, cy, main_c)
        c.vline(cx, cy - 1, cy + 1, main_c)
        c.dot(cx, cy, center_c)

    # 4 corner tracking crosses + 3 inner wall crosses
    wall_trackers = [
        (11, 10), (31, 10), (52, 10),
        (21, 19), (42, 19),
        (11, 28), (31, 28), (52, 28),
    ]
    for tx, ty in wall_trackers:
        draw_tracker(tx, ty, wh[6], gn[1])

    # 3 perspective floor tracking crosses on the green floor sweep
    for tx in (16, 31, 47):
        c.hline(tx - 1, tx + 1, 39, wh[6])
        c.dot(tx, 38, wh[6])
        c.dot(tx, 39, og[4])

    return c


ITEMS = [
    ("mo2k-c17-photo-backdrop", "Class C", "4x3", gen_photo_backdrop),
    ("mo2k-c17-softbox-strobe", "Class C", "2x3", gen_softbox_strobe),
    ("mo2k-c17-tripod-cinema", "Class C", "2x2", gen_tripod_cinema),
    ("mo2k-c17-self-photo-booth", "Class A", "3x3", gen_self_photo_booth),
    ("mo2k-c17-photo-prop-rack", "Class A", "3x2", gen_photo_prop_rack),
    ("mo2k-c17-reflector-cstand", "Class C", "2x3", gen_reflector_cstand),
    ("mo2k-c17-darkroom-enlarge", "Class A", "3x2", gen_darkroom_enlarge),
    ("mo2k-c17-photo-retouch-pc", "Class A", "3x2", gen_photo_retouch_pc),
    ("mo2k-c17-camera-dry-cab", "Class A", "2x3", gen_camera_dry_cab),
    ("mo2k-c17-chroma-greenscr", "Class B", "4x3", gen_chroma_greenscr),
]


def build_preview_4x(saved: list[tuple[str, str, str, Path]]) -> None:
    cols = 5
    rows = 2
    cell_w, cell_h = 356, 276
    header_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Modern Objects 2000 - Batch c17_b04 (Photo Studio & Korean Self-Photo Booth, 4x + 1x QA)",
        fill=(235, 240, 250, 255),
    )

    for idx, (item_id, fclass, dims, png_path) in enumerate(saved):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        # Card background + subtle checkerboard stage
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 26, x0 + cell_w - 8, y0 + cell_h - 8
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(38, 43, 56, 255), outline=(72, 80, 100, 255))
        for cy in range(sy0 + 2, sy1 - 1, 16):
            for cx in range(sx0 + 2, sx1 - 1, 16):
                if ((cx - sx0) // 16 + (cy - sy0) // 16) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 15, sx1 - 2), min(cy + 15, sy1 - 2)],
                        fill=(44, 50, 65, 255),
                    )

        im = Image.open(png_path).convert("RGBA")
        short_id = item_id.replace("mo2k-c17-", "")
        label = f"{idx + 1}. {short_id} [{dims} {fclass}]"
        draw.text((x0 + 10, y0 + 7), label, fill=(226, 232, 244, 255))

        # 4x scaled sprite centered
        im4 = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - im4.width) // 2 - 14
        py = sy0 + ((sy1 - sy0) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x reference thumbnail in bottom-right corner of stage
        bx0 = sx1 - im.width - 10
        by0 = sy1 - im.height - 10
        draw.rectangle([bx0 - 3, by0 - 3, sx1 - 5, sy1 - 5], fill=(28, 32, 42, 255), outline=(88, 96, 118, 255))
        sheet.alpha_composite(im, (bx0, by0))

    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[tuple[str, str, str, Path]] = []
    for item_id, fclass, dims, fn in ITEMS:
        canvas = fn()
        exp_w, exp_h = (int(v) * 16 for v in dims.split("x"))
        assert (canvas.w, canvas.h) == (exp_w, exp_h), f"{item_id}: expected {exp_w}x{exp_h}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        saved.append((item_id, fclass, dims, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}, {fclass})")
    build_preview_4x(saved)
    print(f"Wrote 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
