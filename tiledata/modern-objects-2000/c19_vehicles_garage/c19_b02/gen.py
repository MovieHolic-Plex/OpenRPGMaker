#!/usr/bin/env python3
"""Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000 Batch c19_b02.

Category: c19_vehicles_garage — Batch c19_b02
Title: 현대 승용·택시·경찰·SUV 정면/후면 주차(car-nose 2×3) 10종
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0)
Standard: Urban Vehicle Footprint `car-nose` (2×3 = 32×48 px, body width 26~28 px),
          Class A 3/4 top-down orthographic projection anchored to `mc-prop-kr-porter-nose.png`.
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

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Strict binary-alpha, palette-locked 32x48 pixel buffer."""

    def __init__(self, w: int = 32, h: int = 48) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def diag(self, x0: int, y0: int, length: int, dx: int, dy: int, c: RGBA) -> None:
        for i in range(length):
            self.set(x0 + i * dx, y0 + i * dy, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared micro-assembly helpers for authentic Korean 3/4 car-nose anatomy
# ---------------------------------------------------------------------------
def draw_ground_shadow_and_tires(
    c: Canvas,
    bx0: int,
    bx1: int,
    y_top_shadow: int = 12,
    tire_w: int = 4,
    y_tire0: int = 42,
    y_tire1: int = 45,
) -> None:
    """Top-left light source -> crisp opaque right/bottom cast shadow + rubber tires."""
    asp, tar, ku = R["asphalt"], R["tarmac"], R["kuro"]

    # Right-side cast ground shadow strip (+1..2px right)
    if bx1 + 1 < c.w:
        c.vline(bx1 + 1, y_top_shadow, y_tire1, asp[1])
    if bx1 + 2 < c.w:
        c.vline(bx1 + 2, y_top_shadow + 3, y_tire1 - 1, tar[0])

    # Bottom contact shadow under chassis & tires
    c.hline(bx0 + 1, min(c.w - 1, bx1 + 1), y_tire1, asp[0])
    c.hline(bx0 + 2, min(c.w - 1, bx1 + 1), y_tire1 + 1, tar[0])

    # Undercarriage shadow apron
    c.rect(bx0 + tire_w, y_tire0 + 1, bx1 - tire_w, y_tire1 - 1, ku[0])
    c.hline(bx0 + tire_w + 1, bx1 - tire_w - 1, y_tire1, asp[0])

    # Left & Right front/rear rubber tires with subtle tread groove
    lx0, lx1 = bx0, bx0 + tire_w - 1
    rx0, rx1 = bx1 - tire_w + 1, bx1
    for tx0, tx1 in ((lx0, lx1), (rx0, rx1)):
        c.rect(tx0, y_tire0, tx1, y_tire1, ku[0])
        c.rect(tx0 + 1, y_tire0, tx1 - 1, y_tire1 - 1, ku[1])
        c.vline(tx0 + 1, y_tire0 + 1, y_tire1 - 2, ku[2])


def draw_windshield_front(
    c: Canvas,
    gx0: int,
    gx1: int,
    gy0: int,
    gy1: int,
    mirror_c_hi: RGBA,
    mirror_c_sh: RGBA,
    body_x0: int,
    body_x1: int,
    meter_dot: RGBA | None = None,
) -> None:
    """Angled 3/4 front windshield with dashboard depth, wipers, diagonal glints & wing mirrors."""
    gl, ku, cw = R["glass"], R["kuro"], R["coolwhite"]

    # Dark rubber window seal
    c.rect(gx0, gy0, gx1, gy1, ku[1])
    c.hline(gx0 + 1, gx1 - 1, gy0, ku[0])

    # Interior glass gradient (top reflects sky, bottom shows dark dashboard & steering wheel)
    mid_y = (gy0 + gy1) // 2
    c.rect(gx0 + 1, gy0 + 1, gx1 - 1, mid_y, gl[2])
    c.hline(gx0 + 1, gx1 - 1, gy0 + 1, gl[3])
    c.rect(gx0 + 1, mid_y + 1, gx1 - 1, gy1 - 1, gl[1])
    c.hline(gx0 + 1, gx1 - 1, gy1 - 1, gl[0])

    # Rear-view mirror & passenger-side steering wheel (LHD -> driver on right x in front view)
    cx = (gx0 + gx1) // 2
    c.hline(cx - 1, cx + 2, gy0 + 1, ku[1])
    # Steering wheel arch on driver side (x = gx1 - 5 .. gx1 - 2)
    c.hline(gx1 - 5, gx1 - 2, gy1 - 2, ku[2])
    c.set(gx1 - 6, gy1 - 1, ku[1])
    c.set(gx1 - 1, gy1 - 1, ku[1])
    # Passenger headrest hint on left
    c.hline(gx0 + 3, gx0 + 5, mid_y, ku[2])

    if meter_dot is not None:
        c.set(cx + 1, gy1 - 2, meter_dot)

    # Crisp twin 45-degree diagonal specular glints (signature urban standard)
    span = gy1 - gy0 - 1
    for i in range(span):
        y = gy1 - 1 - i
        x_main = gx0 + 2 + i
        if x_main <= gx1 - 2:
            c.set(x_main, y, gl[5])
        if x_main + 1 <= gx1 - 2:
            c.set(x_main + 1, y, cw[5] if i % 2 == 0 else gl[6])
        x_sec = gx0 + 7 + i
        if x_sec <= gx1 - 3:
            c.set(x_sec, y, gl[5])

    # Resting windshield wipers along cowl
    c.hline(gx0 + 2, cx - 1, gy1, ku[0])
    c.hline(cx + 1, gx1 - 3, gy1, ku[0])

    # Protruding left & right side wing mirrors (balanced 2px caps + dark underside)
    my0 = gy0 + 3
    lx0 = max(0, body_x0 - 2)
    rx1 = min(c.w - 1, body_x1 + 2)
    # Left mirror
    c.rect(lx0, my0, body_x0 - 1, my0 + 1, mirror_c_hi)
    c.hline(lx0, body_x0 - 1, my0 + 2, mirror_c_sh)
    c.set(body_x0 - 1, my0 + 2, ku[1])
    # Right mirror
    c.rect(body_x1 + 1, my0, rx1, my0 + 1, mirror_c_hi)
    c.set(rx1, my0 + 1, mirror_c_sh)
    c.hline(body_x1 + 1, rx1, my0 + 2, ku[1])


def draw_rear_glass(
    c: Canvas,
    gx0: int,
    gx1: int,
    gy0: int,
    gy1: int,
) -> None:
    """Sloped 3/4 rear backlight window with defroster tone, brake bar & diagonal glints."""
    gl, ku, cw, rd = R["glass"], R["kuro"], R["coolwhite"], R["red"]
    c.rect(gx0, gy0, gx1, gy1, ku[1])
    c.rect(gx0 + 1, gy0 + 1, gx1 - 1, gy1 - 1, gl[1])
    c.hline(gx0 + 1, gx1 - 1, gy0 + 1, gl[2])
    c.hline(gx0 + 1, gx1 - 1, gy1 - 1, gl[0])

    # Subtle defroster band & rear headrests
    c.hline(gx0 + 2, gx1 - 2, (gy0 + gy1) // 2, gl[2])
    c.hline(gx0 + 3, gx0 + 5, gy0 + 2, ku[2])
    c.hline(gx1 - 5, gx1 - 3, gy0 + 2, ku[2])

    # Center high-mount stop lamp (CHMSL)
    cx = (gx0 + gx1) // 2
    c.hline(cx - 2, cx + 3, gy0 + 1, rd[4])

    # Crisp diagonal glass glints
    span = gy1 - gy0 - 1
    for i in range(span):
        y = gy1 - 1 - i
        x1 = gx0 + 3 + i
        if x1 <= gx1 - 2:
            c.set(x1, y, gl[5])
        if x1 + 1 <= gx1 - 2:
            c.set(x1 + 1, y, cw[5])
        x2 = gx0 + 8 + i
        if x2 <= gx1 - 3:
            c.set(x2, y, gl[4])


def draw_korean_plate(c: Canvas, y0: int, kind: str = "white") -> None:
    """Authentic 10x3 Korean license plate centered at x=11..20 (frame x=10..21)."""
    ku, wh, cw, yl, bl, gl = (
        R["kuro"], R["white"], R["coolwhite"], R["yellow"], R["blue"], R["glass"]
    )
    c.rect(10, y0 - 1, 21, y0 + 2, ku[1])
    if kind == "yellow":
        bg_hi, bg_lo, ink = yl[5], yl[4], ku[1]
    elif kind == "ev":
        bg_hi, bg_lo, ink = gl[5], bl[4], ku[0]
    else:
        bg_hi, bg_lo, ink = wh[6], cw[4], ku[1]

    c.hline(11, 20, y0, bg_hi)
    c.hline(11, 20, y0 + 1, bg_lo)
    if kind == "white":
        # Modern Korean euro-band blue left tab hint
        c.set(11, y0, bl[4])
        c.set(11, y0 + 1, bl[3])
    # Crisp number rhythm "12가 3456"
    for dx in (13, 15, 17, 19):
        c.set(dx, y0 + 1, ink)
    c.set(14, y0, ink)
    c.set(18, y0, ink)


# ---------------------------------------------------------------------------
# 1. mo2k-c19-sedan-white-n (32x48, car-nose, body 26px: x=3..28)
# Pearl-white modern Korean sedan parked facing down
# ---------------------------------------------------------------------------
def gen_sedan_white_n() -> Path:
    c = Canvas(32, 48)
    wh, cw, st, ku, gl, yl = (
        R["white"], R["coolwhite"], R["steel"], R["kuro"], R["glass"], R["yellow"]
    )
    bx0, bx1 = 3, 28  # 26px body width
    draw_ground_shadow_and_tires(c, bx0, bx1, y_top_shadow=13)

    # 1) Rear trunk peek at north edge (3-box sedan anatomy, y=3..6)
    c.hline(6, 25, 3, cw[1])
    c.hline(5, 26, 4, wh[4])
    c.hline(5, 26, 5, wh[5])
    c.hline(5, 26, 6, ku[2])  # rear window top edge slit

    # 2) Deep 3/4 Pearl-White Roof Deck (y=7..17, 11px deep)
    c.rect(4, 7, 27, 17, cw[0])  # side roof rail border
    c.rect(5, 7, 26, 16, wh[5])
    c.rect(6, 8, 20, 15, wh[6])  # top-left bright pearl sun plane
    c.rect(22, 8, 26, 16, cw[4])  # right side subtle shading
    # Tinted panoramic sunroof inset (x=8..23, y=9..13)
    c.rect(8, 9, 23, 13, ku[2])
    c.rect(9, 10, 22, 12, gl[1])
    c.diag(11, 12, 3, 1, -1, gl[4])
    # Crisp 1px front roof header highlight above windshield
    c.hline(5, 24, 17, wh[6])
    c.hline(25, 26, 17, cw[4])

    # 3) Angled Windshield & Pearl Wing Mirrors (y=18..26)
    c.rect(3, 18, 28, 26, cw[1])
    c.vline(4, 18, 26, wh[5])
    c.vline(5, 18, 26, wh[6])   # left A-pillar lit
    c.vline(26, 18, 26, cw[4])  # right A-pillar shaded
    c.vline(27, 18, 26, cw[2])
    draw_windshield_front(c, 6, 25, 18, 26, wh[6], cw[2], bx0, bx1)

    # 4) Sculpted 3/4 Front Hood / Bonnet Deck (y=27..33, 7px deep)
    c.rect(3, 27, 28, 33, cw[1])
    c.rect(4, 27, 27, 32, wh[5])
    c.rect(5, 27, 21, 31, wh[6])
    c.rect(23, 27, 27, 32, cw[4])
    # Sculpted aerodynamic hood creases converging slightly toward grille
    c.vline(8, 28, 32, cw[3])
    c.vline(9, 28, 32, wh[6])
    c.vline(23, 28, 32, cw[2])
    # Front hood leading nose bevel highlight
    c.hline(4, 23, 33, wh[6])
    c.hline(24, 27, 33, cw[4])

    # 5) Front Fascia: Parametric Grille, Glowing LED Headlights, White Plate (y=34..42)
    c.rect(3, 34, 28, 42, cw[1])
    c.rect(4, 34, 27, 41, wh[4])
    c.rect(24, 34, 27, 41, cw[3])

    # Left & Right crisp LED Headlights (x=4..8, x=23..27, y=34..37)
    for hx0, hx1, turn_x in ((4, 8, 4), (23, 27, 27)):
        c.rect(hx0, 34, hx1, 37, ku[2])
        c.hline(hx0, hx1, 34, wh[6])       # LED DRL brow
        c.rect(hx0 + 1, 35, hx1 - 1, 36, cw[5])
        c.set(hx0 + 2, 36, gl[5])          # projector blue glint
        c.set(turn_x, 35, yl[4])           # amber corner marker

    # Wide dark-chrome parametric radiator grille (x=9..22, y=35..38)
    c.rect(9, 35, 22, 38, ku[1])
    for gx in range(10, 22, 2):
        c.set(gx, 36, st[3])
        c.set(gx + 1, 37, ku[2])
    # Silver oval brand emblem
    c.hline(15, 16, 35, st[6])

    # Lower sporty air-intake & Korean white plate
    c.rect(5, 40, 26, 41, ku[1])
    c.hline(4, 8, 40, ku[2])
    c.hline(23, 27, 40, ku[2])
    c.hline(4, 27, 42, cw[2])
    draw_korean_plate(c, 39, kind="white")

    return c.save("mo2k-c19-sedan-white-n")


# ---------------------------------------------------------------------------
# 2. mo2k-c19-sedan-black-b (32x48, car-nose, body 26px: x=3..28)
# Charcoal-black executive sedan parked facing away (REAR view)
# ---------------------------------------------------------------------------
def gen_sedan_black_b() -> Path:
    c = Canvas(32, 48)
    ku, ib, st, rd, cw, or_ = (
        R["kuro"], R["ibushi"], R["steel"], R["red"], R["coolwhite"], R["orange"]
    )
    bx0, bx1 = 3, 28  # 26px body width
    draw_ground_shadow_and_tires(c, bx0, bx1, y_top_shadow=12)

    # 1) Far-north Front Hood Peek (car facing away/up, y=3..9)
    c.hline(6, 25, 3, ku[0])
    c.rect(5, 4, 26, 8, ku[2])
    c.rect(6, 4, 20, 7, ku[3])
    c.vline(8, 4, 8, ku[4])     # hood rib sheen
    c.vline(23, 4, 8, ku[1])
    # Tiny headlamp wrap hint at very top corners
    c.set(5, 4, cw[4])
    c.set(26, 4, cw[3])
    # Top edge of front windshield peek (y=9)
    c.hline(5, 26, 9, R["glass"][1])
    # Forward wing mirrors sticking out near front doors (y=10..12)
    c.rect(1, 10, 3, 12, ku[2])
    c.set(1, 10, ku[4])
    c.rect(28, 10, 30, 12, ku[1])
    c.set(29, 10, ku[3])

    # 2) Deep 3/4 Executive Charcoal-Black Roof Deck (y=10..20, 11px deep)
    c.rect(4, 10, 27, 20, ku[0])
    c.vline(4, 11, 20, st[4])   # luxury chrome greenhouse trim left
    c.vline(27, 11, 20, st[3])  # luxury chrome greenhouse trim right
    c.rect(5, 10, 26, 19, ku[2])
    c.rect(6, 11, 20, 18, ku[3])
    c.rect(7, 11, 15, 15, ku[4])  # glossy obsidian clearcoat sheen
    # Shark-fin roof antenna at rear center of roof (x=15..16, y=17..19)
    c.rect(15, 17, 16, 19, ku[1])
    c.set(15, 17, ku[5])
    # Crisp rear roof header line
    c.hline(5, 23, 20, ku[4])
    c.hline(24, 26, 20, ku[2])

    # 3) Sloped Rear Backlight Glass + Thick Executive C-Pillars (y=21..28)
    c.rect(3, 21, 28, 28, ku[0])
    c.rect(4, 21, 5, 28, ku[3])   # left C-pillar
    c.rect(26, 21, 27, 28, ku[1]) # right C-pillar
    draw_rear_glass(c, 6, 25, 21, 28)

    # 4) 3/4 Rear Trunk Deck + Chrome Lip Garnish (y=29..34, 6px deep)
    c.rect(3, 29, 28, 34, ku[0])
    c.rect(4, 29, 27, 33, ku[2])
    c.rect(5, 29, 21, 32, ku[3])
    c.hline(6, 18, 30, ku[4])     # upper trunk highlight
    # Sleek chrome trunk garnish & executive emblem at y=34
    c.hline(4, 27, 34, st[4])
    c.hline(14, 17, 33, st[5])

    # 5) Vertical Rear Fascia: Full-Width Crimson LED Light Bar, Plate & Chrome Exhausts (y=35..42)
    c.rect(3, 35, 28, 42, ku[0])
    c.rect(4, 35, 27, 41, ku[1])

    # Full-width glowing crimson LED taillight bar (y=35..37)
    c.rect(4, 35, 9, 37, rd[2])
    c.rect(22, 35, 27, 37, rd[2])
    c.hline(4, 27, 36, rd[4])     # continuous horizon LED bar
    c.hline(5, 8, 35, rd[5])      # hot LED core left
    c.hline(23, 26, 35, rd[4])    # hot LED core right
    c.set(6, 36, or_[5])
    c.set(25, 36, or_[4])
    # Crisp white LED reverse backup lamps
    c.hline(7, 9, 37, cw[5])
    c.hline(22, 24, 37, cw[4])

    # Rear Korean white plate (y=38..40)
    draw_korean_plate(c, 38, kind="white")

    # Executive chrome lower bumper trim & dual rectangular exhaust tips (y=41..42)
    c.hline(4, 27, 41, ib[2])
    for ex0 in (5, 23):
        c.rect(ex0, 41, ex0 + 3, 42, st[5])
        c.hline(ex0 + 1, ex0 + 2, 42, ku[0])

    return c.save("mo2k-c19-sedan-black-b")


# ---------------------------------------------------------------------------
# 3. mo2k-c19-taxi-orange-n (32x48, car-nose, body 26px: x=3..28)
# Iconic Seoul vivid-orange municipal taxi with glowing 'TAXI' cap & yellow plate
# ---------------------------------------------------------------------------
def gen_taxi_orange_n() -> Path:
    c = Canvas(32, 48)
    or_, cr, wh, cw, ku, st, yl, tl = (
        R["orange"], R["cream"], R["white"], R["coolwhite"],
        R["kuro"], R["steel"], R["yellow"], R["teal"]
    )
    bx0, bx1 = 3, 28  # 26px body width
    draw_ground_shadow_and_tires(c, bx0, bx1, y_top_shadow=13)

    # 1) Rear trunk peek (y=3..6)
    c.hline(6, 25, 3, or_[1])
    c.hline(5, 26, 4, or_[3])
    c.hline(5, 26, 5, or_[4])
    c.hline(5, 26, 6, ku[1])

    # 2) Deep 3/4 Vivid-Orange Roof Deck (y=7..17) + Glowing Seoul 'TAXI' Cap
    c.rect(4, 7, 27, 17, or_[1])
    c.rect(5, 7, 26, 16, or_[3])
    c.rect(6, 8, 21, 15, or_[4])
    c.hline(6, 18, 8, or_[5])
    c.hline(5, 23, 17, or_[5])
    c.hline(24, 26, 17, or_[3])

    # Rooftop glowing 'TAXI' sign lantern with roof-bar strap (x=10..21, y=9..13)
    c.hline(5, 9, 12, ku[2])             # roof mounting strap left
    c.hline(22, 26, 12, ku[2])           # roof mounting strap right
    c.hline(10, 21, 14, or_[2])          # cast shadow on orange roof
    c.hline(11, 20, 9, ku[1])            # rounded top cap border
    c.rect(10, 10, 21, 13, ku[1])        # lantern housing frame
    c.hline(11, 20, 10, wh[6])           # top dome highlight
    c.rect(11, 11, 20, 12, cr[6])        # illuminated warm-white lantern face
    # Pixel micro-glyph hint for "TAXI" (4 crisp dark ticks)
    for lx in (12, 14, 17, 19):
        c.set(lx, 11, or_[1])

    # 3) Angled Windshield (with glowing green vacant/meter LED) & Orange Mirrors (y=18..26)
    c.rect(3, 18, 28, 26, or_[0])
    c.vline(4, 18, 26, or_[4])
    c.vline(5, 18, 26, or_[5])
    c.vline(26, 18, 26, or_[3])
    c.vline(27, 18, 26, or_[2])
    draw_windshield_front(c, 6, 25, 18, 26, or_[4], or_[1], bx0, bx1, meter_dot=tl[5])

    # 4) Sculpted Orange Hood + Checkered Fender Shoulder Hint (y=27..33)
    c.rect(3, 27, 28, 33, or_[0])
    c.rect(4, 27, 27, 32, or_[3])
    c.rect(5, 27, 21, 31, or_[4])
    c.rect(7, 28, 18, 30, or_[5])
    c.vline(8, 28, 32, or_[2])
    c.vline(23, 28, 32, or_[2])
    # Iconic taxi checkered shoulder accent hint on left/right upper fender edge
    for cy in (27, 29, 31):
        c.set(4, cy, wh[6])
        c.set(4, cy + 1, ku[1])
        c.set(27, cy, cw[4])
        c.set(27, cy + 1, ku[1])
    c.hline(4, 23, 33, or_[5])
    c.hline(24, 27, 33, or_[3])

    # 5) Front Fascia: Headlights, Grille, Commercial Yellow Plate (y=34..42)
    c.rect(3, 34, 28, 42, or_[0])
    c.rect(4, 34, 27, 41, or_[3])
    c.rect(24, 34, 27, 41, or_[2])

    for hx0, hx1 in ((4, 8), (23, 27)):
        c.rect(hx0, 34, hx1, 37, ku[1])
        c.hline(hx0, hx1, 34, yl[5])
        c.rect(hx0 + 1, 35, hx1 - 1, 36, wh[6])
        c.set(hx0 + 2, 36, cw[4])

    c.rect(9, 35, 22, 38, ku[1])
    c.hline(10, 21, 36, st[3])
    c.hline(15, 16, 35, st[5])

    c.rect(5, 40, 26, 41, ku[1])
    c.set(5, 40, yl[4])   # fog lamp left
    c.set(26, 40, yl[4])  # fog lamp right
    c.hline(4, 27, 42, or_[1])
    draw_korean_plate(c, 39, kind="yellow")

    return c.save("mo2k-c19-taxi-orange-n")


# ---------------------------------------------------------------------------
# 4. mo2k-c19-taxi-black-n (32x48, car-nose, body 26px: x=3..28)
# Upscale matte-black Korean deluxe Mobeom taxi with gold stripe & amber roof light
# ---------------------------------------------------------------------------
def gen_taxi_black_n() -> Path:
    c = Canvas(32, 48)
    ku, st, yl, or_, wh, cw = (
        R["kuro"], R["steel"], R["yellow"], R["orange"], R["white"], R["coolwhite"]
    )
    bx0, bx1 = 3, 28  # 26px body width
    draw_ground_shadow_and_tires(c, bx0, bx1, y_top_shadow=13)

    # 1) Rear trunk peek (y=3..6)
    c.hline(6, 25, 3, ku[0])
    c.hline(5, 26, 4, ku[2])
    c.hline(5, 26, 5, ku[3])
    c.hline(5, 26, 6, ku[0])

    # 2) Matte-Black Deluxe Roof (y=7..17) + Amber-Gold Mobeom Roof Beacon
    c.rect(4, 7, 27, 17, ku[0])
    c.rect(5, 7, 26, 16, ku[2])
    c.rect(6, 8, 19, 15, ku[3])
    # Gold roof trim pipings along side gutters
    c.vline(4, 8, 16, yl[3])
    c.vline(27, 8, 16, yl[2])
    c.hline(5, 23, 17, ku[4])
    c.hline(24, 26, 17, ku[2])

    # Wide Deluxe Amber-Gold Mobeom Taxi Cap with mounting bar (x=9..22, y=9..13)
    c.hline(5, 8, 12, ku[1])
    c.hline(23, 26, 12, ku[1])
    c.hline(9, 22, 14, ku[0])
    c.hline(10, 21, 9, ku[1])
    c.rect(9, 10, 22, 13, ku[1])
    c.hline(11, 20, 10, yl[5])
    c.rect(10, 11, 21, 12, yl[4])
    c.rect(10, 11, 11, 12, or_[4])   # amber end caps
    c.rect(20, 11, 21, 12, or_[3])
    for lx in (13, 15, 18):
        c.set(lx, 11, ku[0])

    # 3) Windshield + Black/Gold Wing Mirrors (y=18..26)
    c.rect(3, 18, 28, 26, ku[0])
    c.vline(4, 18, 26, yl[3])   # gleaming gold belt/pillar accent
    c.vline(5, 18, 26, ku[3])
    c.vline(26, 18, 26, ku[2])
    c.vline(27, 18, 26, yl[2])
    draw_windshield_front(c, 6, 25, 18, 26, ku[3], ku[0], bx0, bx1, meter_dot=yl[5])
    c.set(1, 22, yl[4])         # gold mirror turn-signal strip
    c.set(30, 22, yl[3])

    # 4) Prestige Black Hood + Gold Waist/Shoulder Stripe (y=27..33)
    c.rect(3, 27, 28, 33, ku[0])
    c.rect(4, 27, 27, 32, ku[2])
    c.rect(6, 27, 20, 31, ku[3])
    # Gleaming gold Mobeom side shoulder stripes & hood ornament
    c.vline(4, 27, 33, yl[4])
    c.vline(27, 27, 33, yl[3])
    c.vline(9, 28, 32, ku[4])
    c.vline(22, 28, 32, ku[1])
    c.set(15, 32, yl[5])        # gold hood stand-up emblem
    c.set(16, 32, yl[4])
    c.hline(5, 22, 33, ku[4])
    c.hline(23, 26, 33, ku[2])

    # 5) Front Fascia: Chrome Waterfall Prestige Grille, Gold Bumper Trim & Yellow Plate (y=34..42)
    c.rect(3, 34, 28, 42, ku[0])
    c.rect(4, 34, 27, 41, ku[1])

    # Warm prestige LED headlights
    for hx0, hx1 in ((4, 8), (23, 27)):
        c.rect(hx0, 34, hx1, 37, st[2])
        c.hline(hx0, hx1, 34, yl[5])
        c.rect(hx0 + 1, 35, hx1 - 1, 36, wh[6])
        c.set(hx0 + 2, 36, cw[4])

    # Chrome vertical-bar luxury grille (x=9..22, y=34..38)
    c.rect(9, 34, 22, 38, st[4])
    c.rect(10, 35, 21, 37, ku[0])
    for gx in range(11, 21, 2):
        c.vline(gx, 35, 37, st[5])

    # Gleaming gold front bumper molding stripe (y=40) + Korean yellow commercial plate
    c.hline(4, 9, 40, yl[4])
    c.hline(22, 27, 40, yl[3])
    c.hline(4, 27, 42, ku[2])
    draw_korean_plate(c, 39, kind="yellow")

    return c.save("mo2k-c19-taxi-black-n")


# ---------------------------------------------------------------------------
# 5. mo2k-c19-police-kr-n (32x48, car-nose, body 26px: x=3..28)
# Authentic white-and-navy Korean Police cruiser with red/blue lightbar & yellow stripe
# ---------------------------------------------------------------------------
def gen_police_kr_n() -> Path:
    c = Canvas(32, 48)
    wh, cw, nv, bl, rd, yl, st, ku = (
        R["white"], R["coolwhite"], R["navy"], R["blue"],
        R["red"], R["yellow"], R["steel"], R["kuro"]
    )
    bx0, bx1 = 3, 28  # 26px body width
    draw_ground_shadow_and_tires(c, bx0, bx1, y_top_shadow=13)

    # 1) Rear navy/white trunk peek (y=3..6)
    c.hline(6, 25, 3, nv[1])
    c.hline(5, 26, 4, wh[5])
    c.hline(5, 26, 5, wh[6])
    c.hline(5, 26, 6, ku[1])

    # 2) Crisp White Roof Deck (y=7..17) + Red/Blue Korean Police Siren Lightbar
    c.rect(4, 7, 27, 17, cw[1])
    c.rect(5, 7, 26, 16, wh[5])
    c.rect(6, 8, 21, 15, wh[6])
    c.hline(5, 23, 17, wh[6])
    c.hline(24, 26, 17, cw[4])

    # Wide Red / Silver-Speaker / Blue Police Lightbar (x=6..25, y=9..12)
    c.hline(7, 24, 13, cw[2])         # lightbar shadow on white roof
    c.set(7, 13, ku[1])               # mounting foot left
    c.set(24, 13, ku[1])              # mounting foot right
    c.rect(6, 9, 25, 12, ku[1])
    # Left half: vivid crimson-red strobe
    c.rect(7, 9, 13, 11, rd[3])
    c.hline(8, 12, 10, rd[5])
    c.set(9, 10, wh[6])               # hot strobe flash
    # Center speaker module
    c.rect(14, 9, 17, 12, st[4])
    c.rect(15, 10, 16, 11, st[6])
    # Right half: vivid cobalt-blue strobe
    c.rect(18, 9, 24, 11, bl[3])
    c.hline(19, 23, 10, bl[5])
    c.set(21, 10, wh[6])              # hot strobe flash

    # 3) Windshield + Navy/White Wing Mirrors (y=18..26)
    c.rect(3, 18, 28, 26, nv[1])
    c.vline(4, 18, 26, wh[5])
    c.vline(5, 18, 26, wh[6])
    c.vline(26, 18, 26, cw[4])
    c.vline(27, 18, 26, cw[2])
    draw_windshield_front(c, 6, 25, 18, 26, wh[6], nv[2], bx0, bx1)

    # 4) White Hood with Korean Police Emblem + High-Vis Yellow & Blue Stripe (y=27..33)
    c.rect(3, 27, 28, 33, nv[1])
    c.rect(4, 27, 27, 30, wh[5])
    c.rect(5, 27, 21, 30, wh[6])
    # Central Korean Police gold/blue eagle hood crest (x=14..17, y=28..29)
    c.rect(14, 28, 17, 29, bl[3])
    c.hline(15, 16, 28, yl[5])
    c.hline(14, 17, 29, yl[4])
    # Signature Korean Police yellow + blue hood chevron band (y=31..33)
    c.hline(4, 27, 31, bl[4])
    c.hline(4, 27, 32, yl[5])
    c.hline(4, 23, 33, yl[4])
    c.hline(24, 27, 33, yl[3])

    # 5) Deep Navy Lower Police Bumper, Emergency Grille Strobes & White Plate (y=34..42)
    c.rect(3, 34, 28, 42, nv[0])
    c.rect(4, 34, 27, 41, nv[2])
    c.rect(5, 34, 18, 40, nv[3])

    # Crisp Police Headlights
    for hx0, hx1 in ((4, 8), (23, 27)):
        c.rect(hx0, 34, hx1, 37, ku[1])
        c.hline(hx0, hx1, 34, wh[6])
        c.rect(hx0 + 1, 35, hx1 - 1, 36, cw[5])

    # Black grille with red & blue emergency pursuit strobes inside
    c.rect(9, 35, 22, 38, ku[1])
    c.rect(11, 36, 12, 37, rd[4])
    c.rect(19, 36, 20, 37, bl[4])
    c.hline(15, 16, 35, st[5])

    # High-vis yellow lower bumper reflectors + Korean white plate
    c.hline(4, 8, 41, yl[4])
    c.hline(23, 27, 41, yl[3])
    c.hline(4, 27, 42, nv[1])
    draw_korean_plate(c, 39, kind="white")

    return c.save("mo2k-c19-police-kr-n")


# ---------------------------------------------------------------------------
# 6. mo2k-c19-suv-silver-n (32x48, car-nose, body 28px: x=2..29)
# Metallic-silver urban SUV with black roof rack rails, wide grille & DRLs
# ---------------------------------------------------------------------------
def gen_suv_silver_n() -> Path:
    c = Canvas(32, 48)
    st, cw, wh, ku, gl, yl = (
        R["steel"], R["coolwhite"], R["white"], R["kuro"], R["glass"], R["yellow"]
    )
    bx0, bx1 = 2, 29  # 28px wide muscular SUV stance
    draw_ground_shadow_and_tires(c, bx0, bx1, y_top_shadow=11, tire_w=5)

    # 1) Long 2-Box Metallic-Silver SUV Roof Deck (y=3..17, 15px deep) + Roof Rack Rails
    c.hline(5, 26, 3, st[2])
    c.rect(3, 4, 28, 17, st[2])
    c.rect(4, 4, 27, 16, st[5])
    c.rect(5, 5, 21, 15, st[6])
    c.rect(22, 5, 27, 16, st[4])
    # Subtle longitudinal roof stamping ribs
    for rx in (10, 15, 20):
        c.vline(rx, 6, 14, cw[4])
    # Matte-black raised longitudinal roof rack rails (x=5..6, x=25..26, y=4..16) + crossbars
    for rail_x in (5, 25):
        c.rect(rail_x, 4, rail_x + 1, 16, ku[1])
        c.vline(rail_x, 5, 15, ku[2])
    c.hline(7, 24, 7, st[3])
    c.hline(7, 24, 14, st[3])
    # Crisp SUV front roof header edge
    c.hline(4, 23, 17, wh[6])
    c.hline(24, 27, 17, st[5])

    # 2) Tall Upright SUV Windshield + Wide Wing Mirrors (y=18..26)
    c.rect(2, 18, 29, 26, st[1])
    c.vline(3, 18, 26, st[5])
    c.vline(4, 18, 26, st[6])
    c.vline(27, 18, 26, st[4])
    c.vline(28, 18, 26, st[3])
    draw_windshield_front(c, 5, 26, 18, 26, st[5], ku[1], bx0, bx1)

    # 3) Muscular Clamshell SUV Hood Deck (y=27..33, 7px deep)
    c.rect(2, 27, 29, 33, st[1])
    c.rect(3, 27, 28, 32, st[5])
    c.rect(4, 27, 22, 31, st[6])
    c.rect(23, 27, 28, 32, st[4])
    # Power-dome hood creases
    c.vline(7, 27, 32, st[3])
    c.vline(8, 27, 32, wh[6])
    c.vline(24, 27, 32, st[2])
    c.hline(3, 23, 33, wh[6])
    c.hline(24, 28, 33, st[5])

    # 4) Bold SUV Front Fascia: Wide Black Honeycomb Grille, Split LED DRLs & Silver Skid Plate (y=34..42)
    c.rect(2, 34, 29, 42, ku[1])
    c.rect(3, 34, 28, 39, st[4])
    c.rect(3, 34, 18, 39, st[5])

    # Split SUV Headlights: sharp upper LED DRL brow (y=34) + lower projector cube (y=36..38)
    for hx0, hx1 in ((3, 7), (24, 28)):
        c.hline(hx0, hx1, 34, wh[6])
        c.hline(hx0, hx1, 35, gl[5])
        c.rect(hx0, 36, hx1, 38, ku[1])
        c.rect(hx0 + 1, 36, hx1 - 1, 37, cw[5])
        c.set(hx0 + 2, 37, yl[4])

    # Wide black octagonal SUV grille (x=8..23, y=34..38)
    c.rect(8, 34, 23, 38, ku[0])
    c.rect(9, 35, 22, 37, ku[1])
    for gx in range(10, 22, 2):
        c.set(gx, 35, st[3])
        c.set(gx + 1, 36, st[2])
        c.set(gx, 37, st[3])
    c.hline(14, 17, 35, st[6])  # bold chrome SUV emblem

    # Rugged matte-black cladding + brushed-silver lower skid plate (y=40..42)
    c.rect(3, 40, 28, 42, ku[1])
    c.hline(8, 23, 42, st[5])
    c.set(8, 41, st[4])
    c.set(23, 41, st[4])
    draw_korean_plate(c, 39, kind="white")

    return c.save("mo2k-c19-suv-silver-n")


# ---------------------------------------------------------------------------
# 7. mo2k-c19-ev-mint-n (32x48, car-nose, body 26px: x=3..28)
# Modern pastel-mint Korean EV with dark floating solar roof, pixel LEDs & blue EV plate
# ---------------------------------------------------------------------------
def gen_ev_mint_n() -> Path:
    c = Canvas(32, 48)
    tl, ku, gl, wh, cw, st = (
        R["teal"], R["kuro"], R["glass"], R["white"], R["coolwhite"], R["steel"]
    )
    bx0, bx1 = 3, 28  # 26px body width
    draw_ground_shadow_and_tires(c, bx0, bx1, y_top_shadow=12)

    # 1) Sleek Pastel-Mint 3/4 Roof Deck with Flush Dark Solar Sunroof (y=4..17)
    c.hline(6, 25, 4, tl[2])
    c.rect(4, 5, 27, 17, tl[2])
    c.rect(5, 5, 26, 16, tl[4])
    c.rect(6, 6, 21, 15, tl[5])
    c.vline(5, 6, 16, ku[1])          # sleek blacked-out roof side rails
    c.vline(26, 6, 16, ku[1])
    # Compact flush solar glass sunroof inset (x=9..22, y=8..12)
    c.rect(9, 8, 22, 12, ku[1])
    c.rect(10, 9, 21, 11, gl[1])
    c.diag(12, 11, 3, 1, -1, gl[5])
    # Crisp pastel-mint front roof header edge
    c.hline(5, 23, 17, wh[6])
    c.hline(24, 26, 17, tl[4])

    # 2) Aerodynamic Raked Windshield + Mint Aero Camera Mirrors (y=18..26)
    c.rect(3, 18, 28, 26, tl[1])
    c.vline(4, 18, 26, ku[1])   # floating-roof blacked-out A-pillar outer trim
    c.vline(5, 18, 26, tl[5])
    c.vline(26, 18, 26, tl[4])
    c.vline(27, 18, 26, ku[1])
    draw_windshield_front(c, 6, 25, 18, 26, tl[5], ku[1], bx0, bx1)

    # 3) Clean Clamshell EV Frunk Hood (y=27..33, smooth aero surface)
    c.rect(3, 27, 28, 33, tl[1])
    c.rect(4, 27, 27, 32, tl[4])
    c.rect(5, 27, 21, 31, tl[5])
    c.vline(8, 28, 32, tl[3])
    c.vline(23, 28, 32, tl[3])
    # Minimalist flat silver EV badge on nose of hood (x=15..16, y=31)
    c.hline(15, 16, 31, cw[5])
    c.hline(4, 22, 33, wh[6])   # crisp mint-white specular hood lip
    c.hline(23, 27, 33, tl[4])

    # 4) Futuristic EV Front Fascia: Parametric Pixel LED Visor, Closed Aero Nose & Blue EV Plate (y=34..42)
    c.rect(3, 34, 28, 42, tl[1])

    # Dark full-width Ioniq-style pixel-LED visor band (y=34..35)
    c.rect(4, 34, 27, 35, ku[1])
    # Twin glowing square Parametric Pixel headlights on left (x=5..9) & right (x=22..26)
    for px0 in (5, 8, 22, 25):
        c.hline(px0, px0 + 1, 34, wh[6])
        c.hline(px0, px0 + 1, 35, gl[6])
    # Subtle illuminated center horizon pixel dots
    for dx in range(12, 20, 2):
        c.set(dx, 35, gl[5])

    # Smooth closed body-colored aerodynamic nose (NO open radiator grille! y=36..38)
    c.rect(4, 36, 27, 38, tl[4])
    c.rect(5, 36, 21, 37, tl[5])
    c.hline(4, 9, 39, tl[4])
    c.hline(22, 27, 39, tl[3])

    # Lower silver aero valence & slim active cooling flap + Korean BLUE EV license plate
    c.rect(4, 40, 27, 41, ku[1])
    c.hline(4, 27, 42, st[5])
    draw_korean_plate(c, 39, kind="ev")

    return c.save("mo2k-c19-ev-mint-n")


# ---------------------------------------------------------------------------
# 8. mo2k-c19-hatch-red-n (32x48, car-nose, body 26px: x=3..28)
# Cheerful crimson compact hatchback with rounded headlights & black side mirrors
# ---------------------------------------------------------------------------
def gen_hatch_red_n() -> Path:
    c = Canvas(32, 48)
    rd, ak, wh, cw, ku, st, yl = (
        R["red"], R["aka"], R["white"], R["coolwhite"], R["kuro"], R["steel"], R["yellow"]
    )
    bx0, bx1 = 3, 28  # 26px body width
    draw_ground_shadow_and_tires(c, bx0, bx1, y_top_shadow=13)

    # 1) Compact 2-Box Rounded Crimson Roof Deck (y=4..17, 14px deep, glossy)
    c.hline(7, 24, 4, rd[1])
    c.hline(6, 25, 5, rd[3])
    c.rect(4, 6, 27, 17, rd[1])
    c.rect(5, 6, 26, 16, rd[3])
    c.rect(6, 7, 21, 15, rd[4])
    c.rect(7, 8, 16, 12, rd[5])   # bright glossy cherry highlight
    # Short sporty roof bee-sting antenna at rear top (x=15..16, y=5..6)
    c.vline(15, 5, 6, ku[1])
    c.hline(5, 22, 17, rd[5])
    c.hline(23, 26, 17, rd[3])

    # 2) Windshield + Contrasting Gloss-Black Sporty Side Mirrors (y=18..26)
    c.rect(3, 18, 28, 26, rd[0])
    c.vline(4, 18, 26, rd[3])
    c.vline(5, 18, 26, rd[4])
    c.vline(26, 18, 26, rd[2])
    c.vline(27, 18, 26, rd[1])
    draw_windshield_front(c, 6, 25, 18, 26, ku[3], ku[0], bx0, bx1)

    # 3) Snappy Rounded Short Hatchback Hood (y=27..33)
    c.rect(3, 27, 28, 33, rd[0])
    c.rect(4, 27, 27, 32, rd[3])
    c.rect(5, 27, 21, 31, rd[4])
    c.hline(7, 18, 28, rd[5])
    c.vline(8, 28, 32, rd[2])
    c.vline(23, 28, 32, rd[2])
    c.hline(4, 22, 33, rd[5])
    c.hline(23, 27, 33, rd[3])

    # 4) Friendly Compact Front Fascia: Rounded Headlights, Smiling Honeycomb Grille & White Plate (y=34..42)
    c.rect(3, 34, 28, 42, rd[0])
    c.rect(4, 34, 27, 41, rd[3])
    c.rect(23, 34, 27, 41, rd[2])

    # Rounded friendly oval headlights (x=4..8, x=23..27, y=34..37 with clipped crimson corners)
    for hx0, hx1 in ((4, 8), (23, 27)):
        c.rect(hx0 + 1, 34, hx1 - 1, 37, ku[2])
        c.rect(hx0, 35, hx1, 36, ku[2])
        c.rect(hx0 + 1, 35, hx1 - 1, 36, wh[6])
        c.set(hx0 + 2, 34, cw[5])
        c.set(hx0 + 2, 36, R["glass"][5])

    # Compact upper badge slot & smiling lower honeycomb mesh intake
    c.hline(10, 21, 35, ku[1])
    c.hline(15, 16, 35, st[6])
    c.rect(8, 37, 23, 40, ku[1])
    for gx in range(9, 23, 2):
        c.set(gx, 38, ku[2])
    # Round yellow fog lamps flanking lower mesh
    c.set(5, 39, yl[5])
    c.set(26, 39, yl[4])
    c.hline(4, 27, 42, ak[2])
    draw_korean_plate(c, 39, kind="white")

    return c.save("mo2k-c19-hatch-red-n")


# ---------------------------------------------------------------------------
# 9. mo2k-c19-coupe-yellow-b (32x48, car-nose, body 28px: x=2..29)
# Vibrant yellow sports coupe parked facing away (REAR view) with wing, circular taillights & dual exhaust
# ---------------------------------------------------------------------------
def gen_coupe_yellow_b() -> Path:
    c = Canvas(32, 48)
    yl, or_, ku, st, rd, wh, cw = (
        R["yellow"], R["orange"], R["kuro"], R["steel"], R["red"], R["white"], R["coolwhite"]
    )
    bx0, bx1 = 2, 29  # 28px wide low-slung muscular rear haunches
    draw_ground_shadow_and_tires(c, bx0, bx1, y_top_shadow=12, tire_w=6)

    # 1) Sculpted Aero Yellow Front Nose Peek at North End (car facing away, y=4..9)
    c.hline(7, 24, 4, yl[2])
    c.rect(5, 5, 26, 8, yl[4])
    c.rect(7, 5, 20, 7, yl[5])
    # Twin hood aero vents
    c.hline(9, 11, 7, ku[1])
    c.hline(20, 22, 7, ku[1])
    c.hline(6, 25, 9, R["glass"][1])
    # Sleek aero wing mirrors forward (y=11..12)
    c.rect(0, 11, 2, 12, yl[4])
    c.set(0, 12, ku[1])
    c.rect(29, 11, 31, 12, yl[3])
    c.set(31, 12, ku[1])

    # 2) Compact Teardrop Cabin Roof Over Wide Muscular Haunches (y=10..18)
    # Muscular wide yellow rear fenders flare out to x=2..29 from y=14 downward
    c.rect(3, 10, 28, 13, yl[2])
    c.rect(2, 14, 29, 34, yl[1])
    c.rect(3, 14, 28, 34, yl[4])
    c.rect(3, 14, 6, 33, yl[5])    # lit left muscular rear haunch shoulder
    c.rect(25, 14, 28, 33, yl[3])  # shaded right rear haunch shoulder
    # Side rear-fender brake cooling air-scoop vents
    c.vline(4, 17, 20, ku[1])
    c.vline(27, 17, 20, ku[1])

    # Teardrop racing-yellow cabin roof (x=6..25, y=10..18, 9px deep)
    c.rect(5, 10, 26, 18, ku[1])
    c.rect(6, 10, 25, 17, yl[4])
    c.rect(7, 11, 20, 16, yl[5])
    c.vline(11, 11, 17, yl[3])     # double-bubble roof contour lines
    c.vline(20, 11, 17, yl[3])
    c.hline(6, 22, 18, yl[5])

    # 3) Fastback Sloped Rear Glass (x=7..24, y=19..26)
    draw_rear_glass(c, 7, 24, 19, 26)

    # 4) Visible Yellow Rear Decklid (y=27..34) + Elevated 3D Dark Carbon Rear Wing (y=29..30)
    c.rect(4, 27, 27, 34, yl[4])
    c.hline(5, 22, 27, yl[5])      # yellow decklid visible IN FRONT of wing
    c.hline(5, 22, 28, yl[4])
    c.hline(5, 21, 34, yl[5])      # yellow decklid lip visible UNDER wing

    # Cast shadow of elevated wing onto yellow trunk deck (y=33) + twin swan-neck pylons
    c.hline(6, 25, 33, or_[3])
    c.rect(9, 31, 10, 33, ku[0])
    c.rect(21, 31, 22, 33, ku[0])

    # Elevated 3D Carbon-Fiber Rear Wing Blade & Endplates (x=3..28, y=29..30)
    c.rect(4, 29, 27, 30, ku[1])
    c.hline(5, 25, 29, st[4])      # crisp silver/carbon top leading-edge glint
    c.rect(3, 28, 4, 31, ku[0])    # sculpted left wing endplate
    c.set(3, 28, ku[3])
    c.rect(27, 28, 28, 31, ku[0])  # sculpted right wing endplate
    c.set(27, 28, ku[2])

    # 5) Rear Fascia: Glowing Quad Circular Red Taillights, Plate, Aero Diffuser & Dual Exhausts (y=35..42)
    c.rect(2, 35, 29, 42, ku[0])
    c.rect(3, 35, 28, 38, yl[3])
    c.rect(10, 35, 21, 37, yl[4])

    # Iconic quad circular glowing red taillights (2 rings on left x=3..9, 2 rings on right x=22..28)
    c.rect(3, 35, 9, 37, ku[1])
    c.rect(22, 35, 28, 37, ku[1])
    for cx0 in (3, 7, 22, 26):
        c.rect(cx0, 35, cx0 + 2, 37, rd[3])
        c.set(cx0 + 1, 35, rd[5])
        c.set(cx0 + 1, 36, or_[5])  # glowing hot ring core
        c.set(cx0 + 1, 37, rd[4])

    # Korean white plate nested above aggressive matte-dark diffuser
    c.rect(3, 39, 28, 42, ku[1])
    # Vertical aero diffuser strakes
    for fx in (4, 10, 21, 27):
        c.vline(fx, 40, 42, ku[2])
    draw_korean_plate(c, 38, kind="white")

    # Gleaming Dual Chrome Sport Exhaust Tips (x=6..8 and x=23..25, y=40..42)
    for ex0 in (6, 23):
        c.rect(ex0, 40, ex0 + 2, 42, st[5])
        c.set(ex0, 40, wh[6])
        c.set(ex0 + 1, 41, ku[0])   # hollow exhaust bore

    return c.save("mo2k-c19-coupe-yellow-b")


# ---------------------------------------------------------------------------
# 10. mo2k-c19-kei-box-cream-n (32x48, car-nose, body 26px: x=3..28)
# Boxy pastel-cream Korean kei mini-MPV (Kia Ray style) with tall flat roof & square headlights
# ---------------------------------------------------------------------------
def gen_kei_box_cream_n() -> Path:
    c = Canvas(32, 48)
    cr, ki, wh, cw, ku, st, yl = (
        R["cream"], R["kinari"], R["white"], R["coolwhite"], R["kuro"], R["steel"], R["yellow"]
    )
    bx0, bx1 = 3, 28  # 26px body width
    draw_ground_shadow_and_tires(c, bx0, bx1, y_top_shadow=10, tire_w=4)

    # 1) Signature Tall Upright Boxy Flat Roof Deck (y=2..17, 16px deep spacious box roof!)
    c.hline(5, 26, 2, cr[1])
    c.rect(3, 3, 28, 17, cr[1])
    c.rect(4, 3, 27, 16, cr[5])
    c.rect(5, 4, 22, 15, cr[6])
    c.rect(23, 4, 27, 16, cr[4])
    # Authentic kei box-car stamped roof stiffening beads
    for rx in (8, 13, 18, 23):
        c.vline(rx, 5, 14, cr[4] if rx < 22 else cr[3])
    c.hline(4, 23, 17, wh[6])
    c.hline(24, 27, 17, cr[5])

    # 2) Tall Nearly-Vertical Panoramic Kei Windshield + Blacked-Out A-Pillars (y=18..27)
    c.rect(3, 18, 28, 27, cr[1])
    c.vline(4, 18, 27, ku[2])     # signature Ray wraparound dark pillar look
    c.vline(5, 18, 27, cr[5])
    c.vline(26, 18, 27, cr[4])
    c.vline(27, 18, 27, ku[1])
    draw_windshield_front(c, 6, 25, 18, 27, cr[6], cr[2], bx0, bx1)

    # 3) Cute Short Upright Snub-Nose Hood (y=28..32, 5px compact hood)
    c.rect(3, 28, 28, 32, cr[1])
    c.rect(4, 28, 27, 31, cr[5])
    c.rect(5, 28, 21, 30, cr[6])
    c.hline(4, 23, 32, wh[6])
    c.hline(24, 27, 32, cr[4])

    # 4) Charming Boxy Kei Front Face: Square LED Headlights, Compact Garnish Grille & White Plate (y=33..42)
    c.rect(3, 33, 28, 42, cr[1])
    c.rect(4, 33, 27, 41, cr[5])
    c.rect(23, 33, 27, 41, cr[4])

    # Charming rounded-square headlights (x=4..8, x=23..27, y=33..37)
    for hx0, hx1 in ((4, 8), (23, 27)):
        c.rect(hx0, 33, hx1, 37, ku[1])
        c.rect(hx0 + 1, 34, hx1 - 1, 36, wh[6])
        c.hline(hx0 + 1, hx1 - 1, 33, yl[5])  # cute LED eyebrow
        c.set(hx0 + 2, 35, cw[4])

    # Kia Ray-inspired clean closed/asymmetric upper garnish grille (x=9..22, y=34..36)
    c.rect(9, 34, 22, 36, ku[1])
    c.hline(10, 21, 35, st[4])
    c.rect(11, 34, 13, 36, cr[4])  # cute asymmetric body-color garnish tab
    c.hline(15, 16, 35, st[6])

    # Compact lower bumper intake & warm fog lights + Korean white plate
    c.rect(6, 40, 25, 41, ku[1])
    c.set(5, 40, yl[5])
    c.set(26, 40, yl[4])
    c.hline(4, 27, 42, ki[2])
    draw_korean_plate(c, 39, kind="white")

    return c.save("mo2k-c19-kei-box-cream-n")


# ---------------------------------------------------------------------------
# 4x Labeled QA Contact Sheet (preview_4x.png)
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c19-sedan-white-n", "car-nose | 2x3 Front", gen_sedan_white_n),
    ("mo2k-c19-sedan-black-b", "car-nose | 2x3 Rear", gen_sedan_black_b),
    ("mo2k-c19-taxi-orange-n", "car-nose | 2x3 Taxi", gen_taxi_orange_n),
    ("mo2k-c19-taxi-black-n", "car-nose | 2x3 Mobeom", gen_taxi_black_n),
    ("mo2k-c19-police-kr-n", "car-nose | 2x3 Police", gen_police_kr_n),
    ("mo2k-c19-suv-silver-n", "car-nose | 2x3 SUV", gen_suv_silver_n),
    ("mo2k-c19-ev-mint-n", "car-nose | 2x3 EV", gen_ev_mint_n),
    ("mo2k-c19-hatch-red-n", "car-nose | 2x3 Hatch", gen_hatch_red_n),
    ("mo2k-c19-coupe-yellow-b", "car-nose | 2x3 Rear", gen_coupe_yellow_b),
    ("mo2k-c19-kei-box-cream-n", "car-nose | 2x3 Ray", gen_kei_box_cream_n),
]


def build_preview(paths: list[tuple[str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w, cell_h = 228, 260
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h + 36), (26, 30, 40, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (12, 10),
        "Modern Objects 2000 - c19_b02 (Korean Urban Parked Cars car-nose 2x3 = 32x48) | 4x QA Sheet",
        fill=(235, 240, 250, 255),
    )

    for idx, (item_id, meta, png_path) in enumerate(paths):
        col, row = idx % cols, idx // cols
        x0 = col * cell_w
        y0 = 36 + row * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 34, x0 + cell_w - 6, y0 + cell_h - 8],
            fill=(44, 50, 64, 255),
            outline=(76, 86, 108, 255),
        )
        stage_x0, stage_y0 = x0 + 14, y0 + 42
        stage_x1, stage_y1 = x0 + cell_w - 14, y0 + cell_h - 16
        for ty in range(stage_y0, stage_y1, 16):
            for tx in range(stage_x0, stage_x1, 16):
                shade = (58, 65, 80, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (50, 56, 70, 255)
                draw.rectangle([tx, ty, min(tx + 15, stage_x1), min(ty + 15, stage_y1)], fill=shade)

        im = Image.open(png_path).convert("RGBA")
        w, h = im.size
        short = item_id.replace("mo2k-c19-", "")
        draw.text((x0 + 8, y0 + 4), f"{idx + 1}. {short}", fill=(240, 244, 252, 255))
        draw.text((x0 + 8, y0 + 18), f"{meta} ({w}x{h}px)", fill=(164, 184, 212, 255))

        scaled = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - scaled.width) // 2
        py = y0 + 38 + ((cell_h - 46) - scaled.height) // 2
        sheet.alpha_composite(scaled, (px, py))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generated: list[tuple[str, str, Path]] = []
    for item_id, meta, fn in ITEMS:
        p = fn()
        generated.append((item_id, meta, p))
        print(f"Generated {p.relative_to(ROOT)}")
    prev = build_preview(generated)
    print(f"Generated 4x preview -> {prev.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
