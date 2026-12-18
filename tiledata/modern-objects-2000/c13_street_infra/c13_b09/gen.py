#!/usr/bin/env python3
"""1-Pass blank-slate pixel-art generator for Modern Objects 2000 — Batch c13_b09.

Category: c13_street_infra / c13_b09 (주차장·차고·건물 외벽·옥상 설비 10종)
Palette:  harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, #000000=0px)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def load_ramps(path: Path) -> tuple[dict[str, list[RGBA]], set[ tuple[int, int, int] ]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hex_list:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette: {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps(PALETTE_PATH)


# ---------------------------------------------------------------------------
# Strict integer pixel-art primitives (zero anti-aliasing, binary alpha)
# ---------------------------------------------------------------------------

def new_canvas(tiles_w: int, tiles_h: int) -> Image.Image:
    return Image.new("RGBA", (tiles_w * 16, tiles_h * 16), TRANSPARENT)


def px(im: Image.Image, x: int, y: int, c: RGBA) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), c)


def px_if_empty(im: Image.Image, x: int, y: int, c: RGBA) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        if im.getpixel((x, y))[3] == 0:
            im.putpixel((x, y), c)


def hline(im: Image.Image, x0: int, x1: int, y: int, c: RGBA) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(im, x, y, c)


def vline(im: Image.Image, x: int, y0: int, y1: int, c: RGBA) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(im, x, y, c)


def rect(im: Image.Image, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(im, x, y, c)


def box_outline(im: Image.Image, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
    hline(im, x0, x1, y0, c)
    hline(im, x0, x1, y1, c)
    vline(im, x0, y0, y1, c)
    vline(im, x1, y0, y1, c)


def line(im: Image.Image, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(im, x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_ellipse(im: Image.Image, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                px(im, x, y, c)


def shadow_ellipse(im: Image.Image, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                px_if_empty(im, x, y, c)


def shadow_rect(im: Image.Image, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px_if_empty(im, x, y, c)


# ---------------------------------------------------------------------------
# 1. mo2k-c13-rooftop-water-tk (32x48, Class A)
#    Korean/Japanese rooftop cylindrical stainless-steel water tank on steel cradle + side ladder
# ---------------------------------------------------------------------------

def gen_rooftop_water_tk() -> Image.Image:
    im = new_canvas(2, 3)  # 32x48
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    co = R["concrete"]
    bl = R["blue"]
    rd = R["red"]
    yl = R["yellow"]
    gl = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow
    shadow_ellipse(im, 16.0, 44.0, 12.5, 2.8, asp[0])
    shadow_rect(im, 25, 43, 30, 45, asp[0])

    # Concrete footing pads (rear + front)
    # Rear pads (recessed & darker)
    rect(im, 6, 39, 9, 41, co[2])
    hline(im, 6, 9, 39, co[3])
    rect(im, 18, 39, 21, 41, co[2])
    hline(im, 18, 21, 39, co[3])

    # Rear steel cradle legs & X-brace under tank
    vline(im, 7, 32, 39, st[1])
    vline(im, 8, 32, 39, st[2])
    vline(im, 19, 32, 39, st[1])
    vline(im, 20, 32, 39, st[2])
    line(im, 8, 34, 19, 40, st[1])
    line(im, 19, 34, 8, 40, st[1])

    # Bottom discharge pipe & red gate valve in center-underneath
    rect(im, 12, 33, 14, 41, st[3])
    vline(im, 12, 33, 41, st[5])
    vline(im, 14, 33, 41, st[1])
    hline(im, 11, 18, 40, st[3])
    hline(im, 11, 18, 39, st[5])
    # Red valve handwheel
    rect(im, 15, 36, 17, 38, rd[3])
    px(im, 15, 36, rd[5])
    px(im, 16, 37, yl[4])
    px(im, 17, 38, rd[1])

    # Main cylindrical stainless tank body (x=4..23, y=9..33) with curved lower belly
    cx_t = 13.5
    col_ramp = [
        st[1],   # 4  left contour
        st[3],   # 5  bounce
        st[5],   # 6
        cw[4],   # 7
        cw[5],   # 8  specular highlight
        wh[6],   # 9  peak specular
        cw[5],   # 10
        st[6],   # 11
        cw[3],   # 12
        st[5],   # 13
        st[5],   # 14
        st[4],   # 15
        st[4],   # 16
        st[3],   # 17
        st[3],   # 18
        st[2],   # 19 core shadow
        st[2],   # 20 core shadow
        st[2],   # 21
        st[3],   # 22 reflected rim
        st[1],   # 23 right contour
    ]
    blue_ramp = [
        bl[0], bl[2], bl[3], bl[4], bl[5], wh[6], bl[5], bl[4], bl[4], bl[3],
        bl[3], bl[3], bl[2], bl[2], bl[2], bl[1], bl[1], bl[1], bl[2], bl[0],
    ]

    for idx, x in enumerate(range(4, 24)):
        dx_norm = (x - cx_t) / 10.0
        arc_drop = int(round(2.4 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))
        y_top = 9
        y_bot = 31 + arc_drop
        c_main = col_ramp[idx]
        for y in range(y_top, y_bot + 1):
            px(im, x, y, c_main)
        # Curved bottom contour
        px(im, x, y_bot, st[1] if idx > 10 else st[2])

        # Curved municipal blue water band (follows cylindrical curve!)
        yb = 19 + (1 if 7 <= x <= 20 else 0)
        px(im, x, yb - 1, cw[5] if 7 <= x <= 11 else st[5] if x < 16 else st[3])
        px(im, x, yb, blue_ramp[idx])
        px(im, x, yb + 1, blue_ramp[idx])
        px(im, x, yb + 2, bl[0] if x >= 15 else bl[1])

        # Horizontal pressed panel weld seams at y=15 & y=26 (curved +1px in center)
        for sy_base in (14, 26):
            sy = sy_base + (1 if 7 <= x <= 20 else 0)
            if idx not in (0, 19):
                px(im, x, sy, st[2] if idx < 15 else st[1])
                px(im, x, sy + 1, wh[6] if 8 <= x <= 10 else cw[4] if idx < 13 else st[3])

    # Crisp white water droplet emblem on blue band (x=12..14, y=19..21)
    px(im, 13, 19, wh[6])
    hline(im, 12, 14, 20, wh[6])
    hline(im, 12, 14, 21, cw[4])

    # Class A 3/4 Elliptical Domed Top Cap (cx=13.5, cy=8.5, rx=9.8, ry=4.3 -> 9px deep!)
    for y in range(4, 14):
        for x in range(4, 24):
            nx = (x - 13.5) / 9.8
            ny = (y - 8.5) / 4.3
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.80:
                    # Outer rim: dark upper contour, bright front-bottom rim!
                    if y <= 8:
                        px(im, x, y, st[1] if x > 14 else st[2])
                    else:
                        px(im, x, y, wh[6] if x <= 12 else cw[5] if x <= 17 else st[4])
                else:
                    # Domed top stainless shading (top-left bright sun!)
                    light = -0.55 * nx - 0.65 * ny
                    if light > 0.25:
                        px(im, x, y, wh[6])
                    elif light > 0.02:
                        px(im, x, y, cw[5])
                    elif light > -0.22:
                        px(im, x, y, cw[4])
                    else:
                        px(im, x, y, st[5])
    # 1px crisp dark eave crease right under front dome rim
    for x in range(5, 23):
        dx_norm = (x - 13.5) / 9.8
        y_rim = int(round(8.5 + 4.3 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))
        if 4 < x < 23:
            px(im, x, y_rim + 1, st[2] if x < 14 else st[1])

    # Top circular inspection manhole cover + bolts (x=11..16, y=6..9)
    fill_ellipse(im, 13.5, 7.5, 3.2, 1.7, st[2])
    fill_ellipse(im, 13.5, 7.2, 2.6, 1.3, cw[4])
    hline(im, 12, 14, 7, wh[6])
    px(im, 16, 7, st[1])  # hinge

    # Top gooseneck breather vent pipe (x=7..9, y=2..6)
    vline(im, 8, 2, 6, st[4])
    vline(im, 9, 2, 6, st[2])
    hline(im, 6, 8, 2, cw[5])
    px(im, 6, 3, st[2])

    # Front-left exterior water-level sight glass tube (x=6..7, y=14..28)
    px(im, 6, 14, yl[3])
    px(im, 6, 28, yl[3])
    for y in range(15, 21):
        px(im, 6, y, gl[6])
    for y in range(21, 28):
        px(im, 6, y, bl[4])

    # Front Heavy Steel H-Beam Cradle Frame & Concrete Pads
    # Horizontal cradle ring girder (y=34..36)
    hline(im, 4, 23, 34, cw[4])
    hline(im, 4, 23, 35, st[3])
    hline(im, 4, 23, 36, st[1])
    for rx_b in (6, 10, 17, 21):
        px(im, rx_b, 35, cw[5])

    # Front vertical H-beam legs (x=5..7 and x=20..22, y=35..42)
    for lx in (5, 20):
        vline(im, lx, 35, 42, st[5])
        vline(im, lx + 1, 35, 42, st[3])
        vline(im, lx + 2, 35, 42, st[1])
        hline(im, lx - 1, lx + 3, 42, st[4])

    # Front concrete mounting pads (y=43..45)
    for px0 in (4, 19):
        hline(im, px0, px0 + 4, 43, co[5])
        hline(im, px0, px0 + 4, 44, co[3])
        hline(im, px0, px0 + 4, 45, co[1])

    # Side Steel Maintenance Ladder & Safety Hoop (x=23..29, y=4..44)
    # Mounting brackets welding ladder to tank
    for by in (12, 21, 30):
        hline(im, 22, 25, by, st[2])
        hline(im, 22, 25, by - 1, st[4])

    # Top curved grab-rail arches looping onto tank dome
    hline(im, 20, 25, 4, st[4])
    hline(im, 21, 27, 5, cw[4])
    px(im, 20, 5, st[2])
    px(im, 25, 5, st[2])

    # Rear stile (x=25) & Front stile (x=28)
    vline(im, 25, 5, 42, st[2])
    vline(im, 27, 6, 43, cw[5])
    vline(im, 28, 6, 43, st[2])

    # Horizontal rungs every 4px
    for ry in range(9, 42, 4):
        hline(im, 25, 27, ry, cw[4])
        hline(im, 25, 27, ry + 1, st[1])

    # Wrap-around safety cage hoop bands on upper ladder (x=24..29)
    for cy_h in (11, 18, 25):
        hline(im, 24, 28, cy_h - 1, st[4])
        px(im, 29, cy_h, cw[4])
        px(im, 29, cy_h + 1, st[2])
        hline(im, 26, 28, cy_h + 1, st[2])

    # Ladder foot concrete pad
    hline(im, 25, 29, 43, co[5])
    hline(im, 25, 29, 44, co[3])

    return im


# ---------------------------------------------------------------------------
# 2. mo2k-c13-rooftop-hvac-ch (48x32, Class A)
#    Galvanized-steel HVAC twin-fan chiller unit with circular top fans & louvered sides
# ---------------------------------------------------------------------------

def gen_rooftop_hvac_ch() -> Image.Image:
    im = new_canvas(3, 2)  # 48x32
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    ku = R["kuro"]
    co = R["concrete"]
    yl = R["yellow"]
    rd = R["red"]
    gr = R["green"]
    or_ = R["orange"]
    bl = R["blue"]
    ch = R["cha"]
    asp = R["asphalt"]

    # Bottom-right contact shadow
    shadow_rect(im, 5, 28, 45, 30, asp[0])
    shadow_rect(im, 43, 14, 45, 29, asp[0])

    # Right-side insulated chilled-water header pipe stub (x=43..46, y=19..25)
    rect(im, 43, 20, 45, 24, bl[3])
    hline(im, 43, 45, 20, bl[4])
    hline(im, 43, 45, 24, bl[1])
    vline(im, 46, 19, 25, st[3])
    px(im, 46, 19, st[5])

    # Main Class A Rectangular Chiller Enclosure (x=3..42, y=3..27) - straight vertical sides!
    # 1) Deep 3/4 Top Deck: y=3..12 (10px parallel rectangular top face!)
    rect(im, 3, 3, 42, 12, st[5])
    rect(im, 4, 4, 22, 7, cw[3])
    box_outline(im, 3, 3, 42, 12, st[1])
    hline(im, 4, 41, 3, st[2])
    vline(im, 3, 4, 12, st[3])
    # Top deck panel seams
    vline(im, 19, 4, 11, st[3])
    vline(im, 34, 4, 11, st[3])
    vline(im, 35, 4, 11, cw[4])

    # 1px crisp front roof lip (y=12) + 1px dark eave overhang shadow (y=13)
    hline(im, 4, 34, 12, cw[5])
    hline(im, 35, 41, 12, cw[4])
    hline(im, 3, 42, 13, st[0])

    # Twin Circular/Elliptical Top Exhaust Fan Shrouds (cx=11 and cx=26.5, cy=7.5)
    for fcx in (11.0, 26.5):
        # Outer raised collar ring
        for y in range(4, 12):
            for x in range(int(fcx - 7), int(fcx + 8)):
                nx = (x - fcx) / 6.3
                ny = (y - 7.5) / 3.4
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    if d2 >= 0.68:
                        # Raised galvanized fan ring
                        if nx + ny < 0:
                            px(im, x, y, cw[5])
                        else:
                            px(im, x, y, st[2])
                    else:
                        # Deep dark plenum interior
                        px(im, x, y, ku[0])
        cx_i = int(round(fcx))
        # 4 sculpted angled metallic fan blades inside dark well
        hline(im, cx_i - 4, cx_i - 2, 7, st[4])
        hline(im, cx_i - 3, cx_i - 1, 6, cw[4])
        hline(im, cx_i + 2, cx_i + 4, 8, st[4])
        hline(im, cx_i + 1, cx_i + 3, 9, st[3])
        px(im, cx_i, 6, cw[4])
        px(im, cx_i + 1, 6, st[4])
        px(im, cx_i - 1, 9, st[4])
        px(im, cx_i, 9, st[3])
        # Wire mesh guard crosshairs
        hline(im, cx_i - 5, cx_i + 5, 7, st[3])
        vline(im, cx_i, 5, 10, st[3])
        # Central motor hub + orange warning cap
        rect(im, cx_i - 1, 7, cx_i + 1, 8, st[5])
        px(im, cx_i, 7, or_[4])

    # Right top compressor terminal housing & copper refrigerant loop (x=36..41, y=5..10)
    rect(im, 36, 5, 40, 9, st[4])
    hline(im, 36, 40, 5, cw[5])
    hline(im, 36, 40, 9, st[2])
    px(im, 37, 10, ch[5])
    px(im, 38, 10, ch[4])
    px(im, 39, 10, ku[2])

    # 2) Front Vertical Cabinet Face (x=3..42, y=14..25)
    rect(im, 3, 14, 42, 25, st[4])
    vline(im, 3, 14, 25, st[1])
    vline(im, 4, 14, 25, cw[4])
    vline(im, 42, 14, 25, st[0])
    vline(im, 41, 14, 25, st[3])
    # Structural vertical mullions separating the two louver bays & electrical bay
    vline(im, 18, 14, 25, st[2])
    vline(im, 19, 14, 25, cw[4])
    vline(im, 33, 14, 25, st[2])
    vline(im, 34, 14, 25, cw[4])

    # Twin Recessed Condenser Coil Louver Bays (x=5..17 and x=20..32, y=15..24)
    for bx0, bx1 in ((5, 17), (20, 32)):
        rect(im, bx0, 15, bx1, 24, ku[1])
        # Subtle vertical copper condenser coil tubes glinting behind louvers
        for cx_c in range(bx0 + 2, bx1, 4):
            vline(im, cx_c, 15, 24, ch[3])
        # Horizontal galvanized louver fins every 2px
        for ly in range(15, 25, 2):
            hline(im, bx0, bx1, ly, st[4] if ly > 17 else st[5])
            px(im, bx0, ly, cw[4])
        box_outline(im, bx0, 15, bx1, 24, st[2])

    # Right Electrical Control Service Door (x=35..40, y=15..24)
    rect(im, 35, 15, 40, 24, cw[3])
    box_outline(im, 35, 15, 40, 24, st[2])
    # High-voltage yellow warning sticker (y=16..18)
    px(im, 38, 16, yl[5])
    hline(im, 37, 39, 17, yl[4])
    px(im, 38, 17, rd[3])
    # Status LEDs (green run + amber standby)
    px(im, 36, 20, gr[4])
    px(im, 38, 20, or_[4])
    # Red emergency rotary disconnect switch
    rect(im, 37, 22, 38, 23, yl[4])
    px(im, 37, 22, rd[4])
    # Door latch
    vline(im, 36, 22, 23, st[1])

    # 3) Heavy Steel Vibration-Isolator Skid Base (y=26..29)
    hline(im, 3, 42, 26, ku[3])
    hline(im, 3, 42, 27, ku[1])
    for fx in (5, 16, 27, 37):
        rect(im, fx, 27, fx + 3, 28, ku[2])
        px(im, fx + 1, 27, yl[4])  # spring isolator coil
        hline(im, fx, fx + 3, 29, co[4])

    return im


# ---------------------------------------------------------------------------
# 3. mo2k-c13-rooftop-solar-p (48x32, Class C)
#    Tilted steel-rack rooftop deep-blue gridded photovoltaic solar panel array + inverter box
# ---------------------------------------------------------------------------

def gen_rooftop_solar_p() -> Image.Image:
    im = new_canvas(3, 2)  # 48x32
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    nv = R["navy"]
    bl = R["blue"]
    gl = R["glass"]
    co = R["concrete"]
    ku = R["kuro"]
    yl = R["yellow"]
    gr = R["green"]
    or_ = R["orange"]
    asp = R["asphalt"]

    # Ground shadow cast by open rack & inverter
    shadow_rect(im, 5, 24, 39, 29, asp[0])
    shadow_rect(im, 40, 26, 46, 29, asp[0])

    # Class C Rear Tall Galvanized Rack Legs & Diagonal Braces (visible behind/under panel!)
    for rx in (8, 20, 32):
        # Top strut tip peeking 1px at rear
        hline(im, rx, rx + 1, 3, st[3])
        # Rear vertical leg & rear concrete ballast block (higher & darker than front legs!)
        vline(im, rx, 20, 24, st[1])
        vline(im, rx + 1, 20, 24, st[2])
        hline(im, rx - 1, rx + 2, 24, co[3])
        hline(im, rx - 1, rx + 2, 25, co[1])
    # Under-rack steel cross-bar & diagonal braces
    hline(im, 6, 34, 22, st[2])
    line(im, 6, 26, 9, 21, st[2])
    line(im, 18, 26, 21, 21, st[2])
    line(im, 30, 26, 33, 21, st[2])

    # Tilted Rectangular 3-Panel Photovoltaic Array (x=2..37, y=4..21) - strict vertical left/right!
    # Slim Class C top anodized aluminum bezel (2px: y=4..5)
    hline(im, 2, 37, 4, st[2])
    hline(im, 2, 37, 5, wh[6])
    # Outer left/right aluminum side rails
    vline(im, 2, 4, 21, st[2])
    vline(im, 3, 5, 20, cw[5])
    vline(im, 36, 5, 20, cw[3])
    vline(im, 37, 4, 21, st[1])

    # 3 Gridded Deep-Blue Solar Modules: (4..13), (15..24), (26..35), y=6..19
    # Internal vertical aluminum module dividers at x=14 and x=25
    vline(im, 14, 5, 20, cw[4])
    vline(im, 25, 5, 20, cw[4])

    for mx0, mx1 in ((4, 13), (15, 24), (26, 35)):
        for y in range(6, 20):
            for x in range(mx0, mx1 + 1):
                # Rich silicon blue gradient
                if y <= 9:
                    c = nv[1] if (x + y) % 5 == 0 else nv[2]
                elif y <= 14:
                    c = bl[1] if y <= 11 else bl[2]
                else:
                    c = bl[2] if y <= 16 else bl[3]

                # Diagonal sunlit sky specular reflection band across glass!
                diag = (x - mx0) + (y - 6)
                if diag in (7, 8):
                    c = bl[5]
                elif diag in (6, 9):
                    c = bl[4]
                elif diag == 5:
                    c = bl[3]

                px(im, x, y, c)

        # Crisp silver photovoltaic cell busbars & grid nodes
        for gy in (9, 13, 16):
            for x in range(mx0, mx1 + 1):
                diag = (x - mx0) + (gy - 6)
                px(im, x, gy, wh[6] if diag in (7, 8) else bl[4] if gy >= 13 else bl[3])
        for gx in (mx0 + 3, mx0 + 6):
            for y in range(6, 20):
                px(im, gx, y, bl[4] if y >= 12 else bl[3])
            for gy in (9, 13, 16):
                px(im, gx, gy, cw[5])  # silver diamond cell tab node!

    # Slim front lower aluminum lip (y=20..21)
    hline(im, 3, 36, 20, cw[5])
    hline(im, 2, 37, 21, st[2])

    # Front Short Galvanized Legs & Concrete Ballast Blocks (lower & brighter than rear legs!)
    for fx in (5, 17, 29):
        vline(im, fx, 22, 26, cw[4])
        vline(im, fx + 1, 22, 26, st[3])
        # Concrete ballast block (y=26..28)
        hline(im, fx - 1, fx + 3, 26, co[5])
        hline(im, fx - 1, fx + 3, 27, co[4])
        hline(im, fx - 1, fx + 3, 28, co[2])

    # DC Conduit & String Cables linking array to right-side String Inverter
    hline(im, 35, 40, 22, ku[1])
    hline(im, 36, 41, 23, or_[3])
    vline(im, 40, 21, 23, ku[1])
    vline(im, 42, 21, 23, or_[3])

    # Right-Side String Inverter Unit on Galvanized Post (x=39..45, y=8..28)
    vline(im, 41, 8, 26, st[4])
    vline(im, 42, 8, 26, st[2])
    hline(im, 39, 44, 26, co[5])
    hline(im, 39, 44, 27, co[3])
    hline(im, 39, 44, 28, co[1])

    # Inverter housing (x=39..45, y=10..21) with 3px 3/4 top heatsink lid
    rect(im, 39, 10, 45, 12, cw[4])
    box_outline(im, 39, 10, 45, 12, st[2])
    px(im, 40, 11, st[2])
    px(im, 42, 11, st[2])
    px(im, 44, 11, st[2])
    hline(im, 39, 45, 13, wh[6])  # front lip
    rect(im, 39, 14, 45, 21, cw[3])
    box_outline(im, 39, 14, 45, 21, st[2])
    vline(im, 40, 14, 20, cw[5])
    # Blue brand stripe + dark LCD readout + green LED + yellow lightning badge
    hline(im, 40, 44, 15, bl[3])
    rect(im, 40, 16, 43, 17, gl[0])
    px(im, 44, 16, gr[4])
    rect(im, 41, 19, 42, 20, yl[4])

    return im


# ---------------------------------------------------------------------------
# 4. mo2k-c13-rooftop-sat-dish (32x48, Class C)
#    White parabolic satellite dish + slim 5G cellular relay mast with red aviation beacon
# ---------------------------------------------------------------------------

def gen_rooftop_sat_dish() -> Image.Image:
    im = new_canvas(2, 3)  # 32x48
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    co = R["concrete"]
    ku = R["kuro"]
    rd = R["red"]
    or_ = R["orange"]
    yl = R["yellow"]
    gr = R["green"]
    asp = R["asphalt"]

    # Ground contact shadows
    shadow_rect(im, 18, 41, 29, 44, asp[0])
    shadow_rect(im, 5, 43, 19, 46, asp[0])

    # Connecting galvanized cable tray between dish & 5G mast
    hline(im, 14, 20, 40, st[4])
    hline(im, 14, 20, 41, ku[1])

    # --- RIGHT/REAR: 5G Cellular Relay Mast + Red Aviation Beacon (x=18..28, y=2..42) ---
    # Concrete ballast pad for mast (x=18..27, y=38..42)
    rect(im, 18, 38, 27, 40, co[5])
    box_outline(im, 18, 38, 27, 40, co[2])
    hline(im, 19, 26, 40, co[6])
    hline(im, 18, 27, 41, co[3])
    hline(im, 18, 27, 42, co[1])

    # Mast tubular steel pole (x=22..24, y=6..39)
    vline(im, 22, 6, 39, cw[4])
    vline(im, 23, 6, 39, st[4])
    vline(im, 24, 6, 39, st[1])
    # Base gusset flange & diagonal tripod guy-struts
    rect(im, 21, 37, 25, 39, st[3])
    hline(im, 21, 25, 37, cw[4])
    line(im, 22, 31, 19, 38, st[3])
    line(im, 24, 31, 26, 38, st[2])

    # Top glowing Red Aviation Obstruction Beacon (x=21..25, y=2..5)
    hline(im, 21, 25, 5, st[2])
    rect(im, 22, 2, 24, 4, rd[3])
    px(im, 22, 2, rd[4])
    px(im, 23, 2, rd[5])
    px(im, 23, 3, yl[5])  # hot glowing core!
    px(im, 22, 3, or_[4])
    px(im, 21, 3, rd[4])  # subtle beacon glint
    px(im, 25, 3, rd[4])

    # Mounting brackets for 3-sector 5G MIMO panel antennas
    for by in (11, 18):
        hline(im, 20, 26, by, st[2])
        hline(im, 20, 26, by - 1, st[4])

    # Left 5G sector antenna (x=18..20, y=8..20)
    rect(im, 18, 8, 20, 9, wh[5])
    rect(im, 18, 10, 20, 20, cw[4])
    vline(im, 18, 9, 20, cw[2])
    vline(im, 19, 10, 19, wh[5])

    # Right 5G sector antenna (x=26..28, y=8..20)
    rect(im, 26, 8, 28, 9, cw[4])
    rect(im, 26, 10, 28, 20, cw[2])
    vline(im, 28, 8, 20, cw[0])
    vline(im, 26, 10, 19, cw[4])

    # Center-front 5G sector antenna (x=22..24, y=9..21)
    rect(im, 22, 9, 24, 10, wh[6])
    rect(im, 22, 11, 24, 21, wh[5])
    vline(im, 24, 9, 21, cw[2])
    px(im, 23, 20, gr[4])  # status LED

    # Black coax feeder cables & Mast-Mounted RRU Radio Unit (y=22..31)
    vline(im, 21, 20, 39, ku[1])
    vline(im, 25, 20, 26, ku[1])
    rect(im, 21, 24, 25, 30, st[4])
    hline(im, 21, 25, 24, cw[5])
    vline(im, 22, 25, 29, st[2])
    vline(im, 24, 25, 29, st[2])
    px(im, 23, 25, gr[4])

    # --- LEFT/FRONT: White Parabolic Satellite Dish on Concrete Pad (x=2..18, y=15..44) ---
    # Front concrete ballast block (x=4..16, y=40..44)
    rect(im, 4, 40, 16, 42, co[5])
    box_outline(im, 4, 40, 16, 42, co[2])
    hline(im, 5, 15, 42, co[6])
    hline(im, 4, 16, 43, co[3])
    hline(im, 4, 16, 44, co[1])

    # Heavy steel kingpost pedestal & elevation strut (x=8..13, y=32..41)
    rect(im, 8, 40, 13, 41, st[3])
    hline(im, 8, 13, 40, cw[4])
    vline(im, 9, 32, 40, cw[4])
    vline(im, 10, 32, 40, st[4])
    vline(im, 11, 32, 40, st[2])
    vline(im, 12, 33, 40, st[1])
    line(im, 7, 31, 9, 38, st[3])  # elevation jackscrew

    # Tilted Concave White Parabolic Dish (cx=10.5, cy=24.0, rx=8.0, ry=8.5)
    # Note: CONCAVE lighting from top-left -> upper-left inner wall is shaded, lower-right inner bowl catches direct sun!
    for y in range(15, 34):
        for x in range(2, 19):
            nx = (x - 10.5) / 8.0
            ny = (y - 24.0) / 8.5
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.81:
                    # Rolled outer rim contour
                    if nx + ny < -0.2:
                        px(im, x, y, wh[6])
                    elif nx + ny < 0.4:
                        px(im, x, y, cw[3])
                    else:
                        px(im, x, y, wh[0])
                elif d2 >= 0.64:
                    # Inner bevel lip
                    px(im, x, y, wh[5] if (nx + ny < 0) else cw[2])
                else:
                    # Concave parabolic bowl interior!
                    bowl_sun = 0.55 * nx + 0.60 * ny
                    if bowl_sun < -0.22:
                        c = cw[1]  # deep upper-left concave shadow!
                    elif bowl_sun < -0.04:
                        c = cw[2]
                    elif bowl_sun < 0.14:
                        c = wh[4]
                    elif bowl_sun < 0.30:
                        c = wh[5]
                    else:
                        c = wh[6]  # bright lower-right sunlit reflector!
                    px(im, x, y, c)

    # Subtle parabolic radial rib seams & central hub boss
    hline(im, 4, 16, 24, cw[2])
    vline(im, 10, 17, 31, cw[2])
    rect(im, 9, 23, 11, 25, cw[3])
    px(im, 10, 24, cw[1])

    # 3 Tripod Feed-Horn Struts converging to focal LNB at (14, 21)
    line(im, 5, 19, 13, 21, st[3])
    line(im, 16, 19, 14, 21, st[2])
    line(im, 10, 31, 14, 22, st[3])
    # Coax cable along lower strut down to tray
    line(im, 14, 23, 11, 31, ku[1])
    vline(im, 13, 33, 40, ku[1])

    # Focal LNB Feed Horn Assembly (x=13..16, y=20..22)
    rect(im, 13, 20, 15, 22, st[3])
    px(im, 13, 21, wh[6])  # white feed cap facing dish
    px(im, 14, 20, cw[5])
    px(im, 15, 22, st[1])

    return im


# ---------------------------------------------------------------------------
# 5. mo2k-c13-rooftop-vent-fan (32x32, Class C)
#    Pair of gleaming aluminum rooftop whirlybird turbine exhaust vents on square sheet-metal ducts
# ---------------------------------------------------------------------------

def _draw_single_whirlybird(im: Image.Image, x0: int, y_off: int, phase: int) -> None:
    """Draw one 13px-wide whirlybird turbine vent at x0..x0+12."""
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    ku = R["kuro"]
    asp = R["asphalt"]

    cx = x0 + 6  # center x

    # Ground contact shadow
    shadow_rect(im, x0 + 2, 24 + y_off, x0 + 14, 28 + y_off, asp[0])

    # 1) Square Sheet-Metal Roof Curb & Flashing Collar (x0..x0+12, y=20..26 + y_off)
    y_curb = 20 + y_off
    # 4px 3/4 top flashing flange
    rect(im, x0, y_curb, x0 + 12, y_curb + 3, st[5])
    box_outline(im, x0, y_curb, x0 + 12, y_curb + 3, st[2])
    hline(im, x0 + 1, x0 + 11, y_curb + 1, cw[4])
    # Corner rivets
    px(im, x0 + 1, y_curb + 1, st[2])
    px(im, x0 + 11, y_curb + 1, st[2])
    px(im, x0 + 1, y_curb + 2, st[2])
    px(im, x0 + 11, y_curb + 2, st[2])
    # 1px bright front metal lip + 3px vertical square duct riser
    hline(im, x0 + 1, x0 + 11, y_curb + 3, cw[5])
    for y in range(y_curb + 4, y_curb + 7):
        for dx in range(13):
            c = st[1] if dx in (0, 12) else cw[4] if dx <= 3 else st[4] if dx <= 7 else st[3] if dx <= 10 else st[2]
            px(im, x0 + dx, y, c)
    hline(im, x0, x0 + 12, y_curb + 6, st[1])

    # 2) Cylindrical Throat Neck (width 9px: cx-4..cx+4, y=15..21 + y_off)
    neck_cols = [st[1], st[4], cw[5], wh[6], st[5], st[4], st[3], st[2], st[1]]
    for y in range(15 + y_off, 22 + y_off):
        for i, dx in enumerate(range(-4, 5)):
            px(im, cx + dx, y, neck_cols[i])
    # Rolled neck bead seam + elliptical base collar
    hline(im, cx - 3, cx + 3, 18 + y_off, st[2])
    hline(im, cx - 3, cx + 1, 19 + y_off, cw[5])
    hline(im, cx - 3, cx + 3, 21 + y_off, st[2])

    # 3) Bulbous Whirlybird Spinning Turbine Head (y=4..15 + y_off)
    # Dark hollow interior visible through vane air-gaps
    row_half_w = {
        5: 3,
        6: 5,
        7: 5,
        8: 6,
        9: 6,
        10: 6,
        11: 6,
        12: 6,
        13: 5,
        14: 4,
    }
    for ry, hw in row_half_w.items():
        hline(im, cx - hw, cx + hw, ry + y_off, ku[1])

    # Top 3/4 Spun-Aluminum Elliptical Dome Cap (y=4..8 + y_off)
    hline(im, cx - 2, cx + 2, 4 + y_off, st[2])
    hline(im, cx - 4, cx + 4, 5 + y_off, cw[5])
    px(im, cx - 4, 5 + y_off, st[2])
    px(im, cx + 4, 5 + y_off, st[3])
    hline(im, cx - 2, cx, 5 + y_off, wh[6])
    hline(im, cx - 5, cx + 5, 6 + y_off, cw[4])
    hline(im, cx - 4, cx - 1, 6 + y_off, wh[6])
    px(im, cx - 5, 6 + y_off, st[2])
    px(im, cx + 5, 6 + y_off, st[2])
    hline(im, cx - 5, cx + 5, 7 + y_off, st[5])
    hline(im, cx - 3, cx + 1, 7 + y_off, cw[5])
    # Top spindle finial cap nut
    px(im, cx, 3 + y_off, st[2])
    px(im, cx, 4 + y_off, wh[6])

    # Curved Vertical Spinning Louver Vanes (y=8..14 + y_off)
    # Evenly spaced C-curved aluminum blades across the bulbous globe so both left & right read sleek & symmetric!
    vane_cols = [-4, -2, 0, 2, 4] if phase == 0 else [-4, -2, 1, 3, 4]
    for ry in range(8, 15):
        hw = row_half_w[ry]
        y = ry + y_off
        bow = -1 if ry in (10, 11, 12) else 0
        # Outer left & right silhouette blades
        px(im, cx - hw, y, st[2])
        px(im, cx - hw + 1, y, wh[6] if ry <= 11 else cw[5])
        px(im, cx + hw, y, st[1])
        px(im, cx + hw - 1, y, st[3])
        # Interior curved blades separated by crisp 1px dark ku[1] air-gap slots!
        for vo in vane_cols:
            vx = cx + vo + (bow if vo <= 0 else 0)
            if cx - hw + 1 < vx < cx + hw - 1:
                c_blade = wh[6] if vx <= cx - 2 else cw[5] if vx <= cx else st[5] if vx <= cx + 2 else st[4]
                px(im, vx, y, c_blade)

    # Lower rotor collar ring (y=14..15 + y_off)
    hline(im, cx - 4, cx + 4, 14 + y_off, st[4])
    hline(im, cx - 3, cx, 14 + y_off, cw[5])
    px(im, cx - 4, 14 + y_off, st[2])
    px(im, cx + 4, 14 + y_off, st[1])


def gen_rooftop_vent_fan() -> Image.Image:
    im = new_canvas(2, 2)  # 32x32
    _draw_single_whirlybird(im, 2, 1, phase=0)
    _draw_single_whirlybird(im, 17, 2, phase=1)
    return im


# ---------------------------------------------------------------------------
# 6. mo2k-c13-rooftop-access-h (48x32, Class A)
#    Flanged galvanized rooftop air duct run, red valve wheel, roof hatch door & metal ladder
# ---------------------------------------------------------------------------

def gen_rooftop_access_h() -> Image.Image:
    im = new_canvas(3, 2)  # 48x32
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    co = R["concrete"]
    ku = R["kuro"]
    yl = R["yellow"]
    rd = R["red"]
    asp = R["asphalt"]

    # Ground contact shadows
    shadow_rect(im, 4, 26, 22, 29, asp[0])
    shadow_rect(im, 21, 25, 46, 29, asp[0])

    # --- CENTER-RIGHT: Flanged Galvanized Rectangular Air Duct Run + Elbow Riser (x=19..44, y=8..27) ---
    # Concrete roof slab curb where right duct elbow drops into building (x=36..45, y=24..27)
    rect(im, 36, 24, 45, 25, co[5])
    hline(im, 36, 45, 26, co[3])
    hline(im, 36, 45, 27, co[1])

    # Steel angle-iron support pedestal under mid-duct (x=27..29, y=22..27)
    rect(im, 26, 26, 30, 27, co[4])
    vline(im, 27, 21, 25, cw[4])
    vline(im, 28, 21, 25, st[3])
    vline(im, 29, 21, 25, st[1])

    # Class A Horizontal Trunk Duct (x=19..43) + Right Vertical Drop Riser (x=37..43, y=15..25)
    # 1) Deep 6px 3/4 Top Plane (y=9..14)
    rect(im, 19, 9, 43, 14, st[5])
    hline(im, 19, 43, 9, st[2])
    vline(im, 43, 9, 24, st[1])
    # Sheet-metal X cross-break stiffening creases on top panels
    line(im, 22, 10, 28, 13, cw[4])
    line(im, 22, 13, 28, 10, st[4])
    line(im, 31, 10, 36, 13, cw[4])
    line(im, 31, 13, 36, 10, st[4])
    line(im, 39, 10, 42, 13, cw[4])

    # 1px crisp bright front lip (y=14) + 1px upper crease
    hline(im, 19, 42, 14, cw[5])

    # 2) Front Vertical Duct Face (y=15..21 horizontal, extending to y=24 on right riser x=37..43)
    rect(im, 19, 15, 37, 21, st[4])
    hline(im, 19, 36, 15, st[2])
    hline(im, 19, 36, 21, st[1])
    rect(im, 37, 15, 43, 24, st[4])
    hline(im, 37, 42, 15, st[2])
    vline(im, 42, 15, 24, st[3])
    vline(im, 43, 10, 24, st[1])
    hline(im, 37, 43, 24, st[1])
    # Subtle cross-break highlights on front face
    line(im, 22, 16, 28, 20, cw[3])
    line(im, 31, 16, 36, 20, cw[3])

    # 3) Raised Bolted Standing-Seam Flange Joints at x=21, x=29, x=37 (protruding 1px!)
    for fx in (21, 29, 37):
        vline(im, fx, 8, 22, cw[5])
        vline(im, fx + 1, 8, 22, st[2])
        px(im, fx, 8, st[3])
        px(im, fx, 11, wh[6])
        px(im, fx, 17, wh[6])
        px(im, fx, 20, wh[6])
    # Horizontal flange collar on right vertical riser at y=22
    hline(im, 36, 44, 22, cw[5])
    hline(im, 36, 44, 23, st[2])

    # 4) Auxiliary Pressurized Pipe & Red Cast-Iron Gate Valve Wheel (x=19..37, y=21..26)
    hline(im, 19, 36, 23, cw[4])
    hline(im, 19, 36, 24, st[3])
    hline(im, 19, 36, 25, st[1])
    vline(im, 35, 23, 26, st[3])
    vline(im, 36, 23, 26, st[1])
    # Crisp Circular Red Valve Handwheel centered at (24, 23)
    fill_ellipse(im, 24.0, 23.5, 2.6, 2.6, rd[2])
    fill_ellipse(im, 24.0, 23.3, 2.0, 2.0, rd[4])
    px(im, 23, 22, rd[5])
    px(im, 24, 23, yl[4])  # brass valve stem nut

    # --- LEFT: Raised Class A Roof Access Hatch Box + Metal Emergency Step-Ladder (x=2..19, y=4..28) ---
    # Concrete/steel insulated roof curb (x=3..19, y=13..26)
    rect(im, 3, 13, 19, 26, co[4])
    vline(im, 3, 13, 26, co[1])
    vline(im, 4, 14, 25, co[5])
    vline(im, 18, 14, 25, co[3])
    vline(im, 19, 13, 26, co[1])
    hline(im, 3, 19, 26, co[1])

    # Yellow & black hazard warning stripe along upper curb (y=14..15)
    for x in range(4, 19):
        c_hz = yl[4] if ((x + 1) // 2) % 2 == 0 else ku[1]
        px(im, x, 14, c_hz)
        px(im, x, 15, c_hz)

    # Class A Hinged Weatherproof Steel Hatch Lid (x=2..20, y=4..12 -> 9px deep 3/4 top!)
    rect(im, 2, 4, 20, 11, st[5])
    box_outline(im, 2, 4, 20, 11, st[1])
    rect(im, 4, 5, 18, 10, cw[3])
    # Stiffening bevel X-creases on hatch lid
    line(im, 4, 5, 18, 10, cw[5])
    line(im, 4, 10, 18, 5, st[4])
    # Rear heavy hinges
    rect(im, 5, 3, 6, 4, st[2])
    rect(im, 16, 3, 17, 4, st[2])
    # Protruding 1px front hatch drip lip (y=11..12) + 1px dark eave shadow (y=13)
    hline(im, 2, 20, 11, cw[5])
    hline(im, 2, 20, 12, st[3])
    hline(im, 3, 19, 13, st[0])
    # Chrome latch clasp & padlock on front-right of hatch lid (distinct from yellow ladder!)
    rect(im, 16, 11, 17, 13, cw[5])
    px(im, 17, 13, st[2])

    # Mounted Metal Emergency Step-Ladder with Safety-Yellow Side Rails (x=6..13, y=9..28)
    for lx in (6, 12):
        vline(im, lx, 10, 27, yl[5])
        vline(im, lx + 1, 10, 27, yl[2])
        px(im, lx, 9, yl[4])
        px(im, lx + 1, 9, st[2])
        # Rubber foot pad
        hline(im, lx, lx + 1, 28, ku[1])
    # Non-slip galvanized steel rungs casting 1px shadows onto concrete curb
    for ry in (16, 19, 22, 25):
        hline(im, 8, 11, ry, wh[6])
        hline(im, 8, 11, ry + 1, co[1])

    return im


# ---------------------------------------------------------------------------
# 7. mo2k-c13-parking-mirror-c (32x48, Class A)
#    B2 underground garage concrete pillar wrapped in yellow/black corner guards + convex mirror
# ---------------------------------------------------------------------------

def gen_parking_mirror_c() -> Image.Image:
    im = new_canvas(2, 3)  # 32x48
    co = R["concrete"]
    bl = R["blue"]
    wh = R["white"]
    yl = R["yellow"]
    ku = R["kuro"]
    or_ = R["orange"]
    gl = R["glass"]
    st = R["steel"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    shadow_rect(im, 5, 43, 27, 46, asp[0])

    # --- Class A Square Concrete Garage Pillar (x=4..21, width 18px, y=2..45) ---
    # 1) Deep 7px 3/4 Top Cross-Section Slab (y=2..8)
    rect(im, 4, 2, 21, 8, co[4])
    rect(im, 5, 3, 19, 7, co[5])
    box_outline(im, 4, 2, 21, 8, co[0])
    # Rebar/concrete texture specks on top cut
    px(im, 8, 5, co[3])
    px(im, 14, 4, co[3])
    px(im, 17, 6, co[3])
    # 1px bright front bevel edge (y=8) + 1px top crease (y=9)
    hline(im, 5, 20, 8, co[6])
    hline(im, 5, 20, 9, co[2])

    # 2) Concrete Column Shaft (x=4..21, y=9..43)
    rect(im, 4, 9, 21, 43, co[4])
    vline(im, 4, 9, 43, co[0])
    vline(im, 5, 9, 43, co[5])
    vline(im, 19, 9, 43, co[3])
    vline(im, 20, 9, 43, co[2])
    vline(im, 21, 9, 43, co[0])
    # Formwork tie-hole dimples on upper concrete
    px(im, 8, 11, co[2])
    px(im, 17, 11, co[2])

    # 3) Korean Underground Parking Blue Zone Band + Crisp 'B2' Stencil (y=14..26)
    hline(im, 5, 20, 14, wh[5])
    hline(im, 5, 20, 26, wh[5])
    for y in range(15, 26):
        for x in range(5, 21):
            c_b = bl[4] if x == 5 else bl[3] if x <= 14 else bl[2] if x <= 19 else bl[1]
            px(im, x, y, c_b)

    # Crisp 7px-tall 'B2' pixel stencil (x=7..18, y=17..23) with 1px bl[0] drop shadow!
    b_glyph = [
        (7, 17), (8, 17), (9, 17), (10, 17),
        (7, 18), (11, 18),
        (7, 19), (11, 19),
        (7, 20), (8, 20), (9, 20), (10, 20),
        (7, 21), (11, 21),
        (7, 22), (11, 22),
        (7, 23), (8, 23), (9, 23), (10, 23),
        # 2px bold left stem
        (8, 18), (8, 19), (8, 21), (8, 22),
    ]
    two_glyph = [
        (14, 17), (15, 17), (16, 17), (17, 17),
        (13, 18), (18, 18),
        (17, 19), (18, 19),
        (15, 20), (16, 20),
        (14, 21), (15, 21),
        (13, 22), (14, 22),
        (13, 23), (14, 23), (15, 23), (16, 23), (17, 23), (18, 23),
    ]
    for gx, gy in b_glyph + two_glyph:
        px(im, gx + 1, gy + 1, bl[0])
    for gx, gy in b_glyph + two_glyph:
        px(im, gx, gy, wh[6])

    # 4) Yellow-and-Black Rubber Corner Guard Bumpers wrapping left (x=4..8) & right (x=17..21), y=28..43
    hline(im, 4, 8, 28, ku[3])
    hline(im, 17, 21, 28, ku[3])
    for y in range(29, 44):
        # Left bumper chevron
        for x in range(4, 9):
            is_yl = ((x - 4) + (y - 29)) % 6 < 3
            if x == 4:
                px(im, x, y, yl[2] if is_yl else ku[0])
            elif x == 8:
                px(im, x, y, ku[1])
            else:
                px(im, x, y, (yl[5] if x == 5 else yl[4]) if is_yl else ku[1])
        # Right bumper chevron (mirrored V)
        for x in range(17, 22):
            is_yl = ((21 - x) + (y - 29)) % 6 < 3
            if x == 21:
                px(im, x, y, yl[1] if is_yl else ku[0])
            elif x == 17:
                px(im, x, y, ku[1])
            else:
                px(im, x, y, (yl[4] if x <= 19 else yl[3]) if is_yl else ku[1])

    # Center concrete bay directional plaque (x=11..14, y=32..35)
    rect(im, 11, 32, 14, 35, ku[2])
    hline(im, 12, 13, 33, yl[4])
    px(im, 13, 34, yl[4])

    # Heavy rubber base collar & amber reflectors (x=3..22, y=43..45)
    rect(im, 3, 43, 22, 45, ku[1])
    hline(im, 3, 22, 43, ku[3])
    hline(im, 3, 22, 45, ku[0])
    rect(im, 6, 44, 7, 44, yl[4])
    rect(im, 18, 44, 19, 44, yl[4])

    # 5) Side-Mounted Orange-Hooded Circular Convex Parking Mirror (cx=25.0, cy=17.0, r=5.0)
    # Steel bracket arm clamped to right column face
    hline(im, 21, 23, 16, st[4])
    hline(im, 21, 23, 17, st[2])
    hline(im, 21, 22, 18, st[1])

    for y in range(11, 24):
        for x in range(20, 31):
            nx = (x - 25.0) / 5.0
            ny = (y - 17.0) / 5.3
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.72:
                    # Safety-orange protective visor rim
                    if d2 >= 0.90 and (nx > 0.3 or ny > 0.4):
                        px(im, x, y, ink[0])
                    elif nx + ny < -0.1:
                        px(im, x, y, or_[5])
                    elif nx + ny < 0.4:
                        px(im, x, y, or_[3])
                    else:
                        px(im, x, y, or_[1])
                else:
                    # Convex dark-tinted safety mirror glass!
                    g_val = nx + ny
                    if g_val < -0.35:
                        px(im, x, y, gl[5])
                    elif g_val < 0.05:
                        px(im, x, y, gl[3])
                    elif g_val < 0.45:
                        px(im, x, y, gl[2])
                    else:
                        px(im, x, y, gl[1])

    # Crisp curved specular garage-light reflection on convex mirror
    px(im, 23, 14, wh[6])
    px(im, 24, 14, wh[6])
    px(im, 22, 15, wh[6])
    px(im, 23, 15, gl[6])
    px(im, 22, 16, gl[6])
    px(im, 26, 19, gl[4])

    return im


# ---------------------------------------------------------------------------
# 8. mo2k-c13-garage-exit-bell (32x48, Class C)
#    Driveway car-exit warning safety pole with flashing red/amber beacon, convex mirror & sign box
# ---------------------------------------------------------------------------

def gen_garage_exit_bell() -> Image.Image:
    im = new_canvas(2, 3)  # 32x48
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    ku = R["kuro"]
    yl = R["yellow"]
    rd = R["red"]
    or_ = R["orange"]
    gl = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow
    shadow_rect(im, 10, 43, 25, 46, asp[0])

    # 1) Bolted Hazard-Striped Base Plinth (x=9..19, y=40..45)
    # 3px 3/4 top steel baseplate
    rect(im, 9, 40, 19, 42, st[4])
    box_outline(im, 9, 40, 19, 42, st[1])
    hline(im, 10, 18, 41, cw[4])
    px(im, 10, 41, wh[6])
    px(im, 18, 41, wh[6])
    # 3px front hazard-striped curb base (y=43..45)
    for y in range(43, 46):
        for x in range(9, 20):
            is_yl = ((x - 9) + (y - 43)) % 4 < 2
            px(im, x, y, yl[4] if is_yl else ku[1])
    hline(im, 9, 19, 45, ku[0])

    # 2) Tubular Steel Safety Pole (x=13..15, y=10..40)
    vline(im, 13, 10, 40, cw[5])
    vline(im, 14, 10, 40, st[4])
    vline(im, 15, 10, 40, st[1])
    # Lower pole yellow/black chevron sleeve (y=34..40)
    for y in range(34, 41):
        for x in range(13, 16):
            is_yl = ((x - 13) + y) % 4 < 2
            c = (yl[5] if x == 13 else yl[4] if x == 14 else yl[2]) if is_yl else (ku[2] if x == 13 else ku[1])
            px(im, x, y, c)

    # 3) Top Rotating Crimson/Amber Car-Exit Warning Beacon (x=11..17, y=3..10)
    # Chrome motor base collar (y=9..10)
    hline(im, 11, 17, 9, cw[5])
    hline(im, 11, 17, 10, st[2])
    px(im, 11, 9, st[2])
    px(im, 17, 9, st[1])
    # Translucent glowing red dome (y=4..8)
    rect(im, 11, 5, 17, 8, rd[3])
    hline(im, 12, 16, 4, rd[4])
    hline(im, 13, 15, 3, rd[3])
    vline(im, 11, 5, 8, rd[2])
    vline(im, 17, 5, 8, rd[1])
    # Bright internal rotating amber/yellow reflector hot-spot!
    rect(im, 13, 5, 15, 7, or_[4])
    px(im, 14, 6, yl[5])
    px(im, 13, 6, yl[5])
    px(im, 12, 5, wh[6])  # specular dome highlight
    px(im, 14, 4, or_[5])  # top rim glow

    # 4) Left Megaphone Voice/Siren Speaker Horn (x=6..12, y=12..16)
    hline(im, 11, 12, 14, st[3])
    rect(im, 8, 13, 10, 15, cw[4])
    hline(im, 8, 10, 15, st[2])
    # Flared horn bell opening left
    vline(im, 7, 12, 16, cw[5])
    vline(im, 6, 12, 16, st[2])
    vline(im, 6, 13, 15, ku[1])  # dark speaker throat

    # 5) Right Mini Orange-Hooded Convex Driveway Mirror (cx=22.0, cy=14.5, r=4.2)
    hline(im, 16, 18, 14, st[4])
    hline(im, 16, 18, 15, st[2])
    for y in range(10, 20):
        for x in range(18, 27):
            nx = (x - 22.0) / 4.2
            ny = (y - 14.5) / 4.3
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.68:
                    px(im, x, y, or_[5] if (nx + ny < 0) else or_[3] if (nx + ny < 0.45) else or_[1])
                else:
                    px(im, x, y, gl[4] if (nx + ny < -0.2) else gl[2] if (nx + ny < 0.3) else gl[1])
    px(im, 20, 12, wh[6])
    px(im, 21, 12, wh[6])
    px(im, 20, 13, gl[6])

    # 6) Center Illuminated 'WATCH FOR CARS / 출차주의' Warning Sign Box (x=6..22, y=20..33)
    # 2px slim Class C/B 3/4 top steel bezel (y=20..21)
    rect(im, 6, 20, 22, 21, st[4])
    hline(im, 6, 22, 20, ku[2])
    hline(im, 7, 21, 21, cw[5])
    # Sign cabinet front frame (x=6..22, y=22..33)
    rect(im, 6, 22, 22, 33, ku[1])
    # Glowing crimson header band ('출차주의', y=23..25)
    rect(im, 7, 23, 21, 25, rd[3])
    hline(im, 7, 21, 23, rd[4])
    # Crisp white pixel warning text motif on red header
    for tx in (9, 10, 12, 13, 15, 16, 18, 19):
        px(im, tx, 24, wh[6])
    # Backlit canary-yellow lower placard (y=26..32)
    rect(im, 7, 26, 21, 32, yl[4])
    hline(im, 7, 21, 26, yl[5])
    # Crisp Front-Facing Exiting Car Silhouette Icon (x=10..18, y=27..31)
    hline(im, 12, 16, 27, ku[1])         # car roof
    hline(im, 11, 17, 28, gl[5])         # windshield
    px(im, 11, 28, ku[1])
    px(im, 17, 28, ku[1])
    rect(im, 10, 29, 18, 30, ku[1])      # bumper & grille
    px(im, 11, 29, wh[6])                # left headlight!
    px(im, 17, 29, wh[6])                # right headlight!
    hline(im, 13, 15, 30, rd[4])         # front plate accent
    px(im, 11, 31, ku[0])                # left tire
    px(im, 17, 31, ku[0])                # right tire

    return im


# ---------------------------------------------------------------------------
# 9. mo2k-c13-fire-dept-conn (16x32, Class C)
#    Polished brass twin-inlet fire-department siamese standpipe connection + red sign plate
# ---------------------------------------------------------------------------

def gen_fire_dept_conn() -> Image.Image:
    im = new_canvas(1, 2)  # 16x32
    rd = R["red"]
    yl = R["yellow"]
    or_ = R["orange"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow
    shadow_ellipse(im, 9.0, 28.5, 5.5, 2.0, asp[0])

    # 1) Upper Crimson Enameled '송수구 / FDC' Sign Plate (x=2..13, y=2..8)
    shadow_rect(im, 3, 9, 14, 9, asp[1])
    rect(im, 2, 2, 13, 8, rd[3])
    box_outline(im, 2, 2, 13, 8, rd[1])
    hline(im, 3, 12, 2, rd[4])
    # Crisp white inner border / 3-syllable Korean '송수구' pixel motif (y=4..6)
    rect(im, 4, 4, 5, 6, wh[6])
    px(im, 5, 5, rd[3])
    rect(im, 7, 4, 8, 6, wh[6])
    px(im, 7, 5, rd[3])
    rect(im, 10, 4, 11, 6, wh[6])
    px(im, 10, 6, rd[3])

    # 2) Base Cast-Iron/Red Flanged Escutcheon Collar on Ground (x=3..12, y=25..28)
    fill_ellipse(im, 7.5, 26.8, 5.0, 2.0, rd[1])
    fill_ellipse(im, 7.5, 26.3, 4.4, 1.5, rd[3])
    hline(im, 5, 9, 25, rd[4])
    px(im, 4, 26, cw[5])   # anchor bolt
    px(im, 11, 26, cw[5])  # anchor bolt

    # 3) Vertical Red Standpipe Riser Stem (x=6..9, y=19..26)
    vline(im, 6, 19, 26, rd[4])
    vline(im, 7, 19, 26, rd[3])
    vline(im, 8, 19, 26, rd[2])
    vline(im, 9, 19, 26, rd[0])

    # Threaded Hex Brass Collar Nut joining riser to Y-manifold (x=5..10, y=18..19)
    hline(im, 5, 10, 18, yl[4])
    hline(im, 5, 10, 19, yl[2])
    px(im, 5, 18, yl[5])
    px(im, 10, 19, yl[0])

    # 4) Polished Cast-Brass Y-Siamese Manifold Body (y=14..18)
    rect(im, 4, 15, 11, 17, yl[3])
    hline(im, 5, 10, 17, yl[2])
    px(im, 3, 15, yl[4])
    px(im, 4, 15, yl[5])
    px(im, 11, 16, yl[1])
    px(im, 12, 15, yl[1])

    # Hanging delicate brass cap security chains (y=17..20)
    px(im, 3, 17, yl[2])
    px(im, 3, 18, yl[3])
    px(im, 4, 19, yl[2])
    px(im, 12, 17, yl[2])
    px(im, 12, 18, yl[2])
    px(im, 11, 19, yl[1])

    # 5) Twin Angled Polished-Brass Swivel Inlet Couplings
    # Left Inlet (x=1..7, y=10..16), Right Inlet (x=8..14, y=10..16)
    for ix0 in (1, 8):
        # Outer brass swivel ring (6x6: ix0..ix0+5, y=10..15)
        rect(im, ix0 + 1, 10, ix0 + 4, 15, yl[3])
        rect(im, ix0, 11, ix0 + 5, 14, yl[3])
        # Brass contour & top-left gleaming highlight
        hline(im, ix0 + 1, ix0 + 4, 10, yl[5])
        vline(im, ix0, 11, 13, yl[4])
        px(im, ix0 + 1, 11, wh[6])  # polished brass specular glint!
        hline(im, ix0 + 1, ix0 + 4, 15, yl[0])
        vline(im, ix0 + 5, 12, 14, yl[0])
        px(im, ix0, 14, yl[1])
        # Pin lug ear on outer edge
        if ix0 == 1:
            px(im, 0, 12, yl[4])
        else:
            px(im, 15, 12, yl[2])
        # Crimson/brass center dust cap plug + brass hex wrench nut
        rect(im, ix0 + 2, 12, ix0 + 3, 13, rd[3])
        px(im, ix0 + 2, 12, yl[5])
        px(im, ix0 + 3, 13, rd[1])

    return im


# ---------------------------------------------------------------------------
# 10. mo2k-c13-electric-panel-w (16x32, Class A)
#     Weathered grey outdoor waterproof steel electrical breaker cabinet + padlock & lightning sticker
# ---------------------------------------------------------------------------

def gen_electric_panel_w() -> Image.Image:
    im = new_canvas(1, 2)  # 16x32
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    yl = R["yellow"]
    rd = R["red"]
    gr = R["green"]
    or_ = R["orange"]
    gl = R["glass"]
    ch = R["cha"]
    stn = R["stone"]
    asp = R["asphalt"]

    # Ground contact shadow
    shadow_rect(im, 3, 27, 14, 30, asp[0])

    # 1) Upper Rigid Galvanized Conduit Pipes & Cable Glands (y=1..4)
    for cx_p in (5, 9):
        vline(im, cx_p, 1, 3, cw[4])
        vline(im, cx_p + 1, 1, 3, st[2])
        hline(im, cx_p, cx_p + 1, 4, cw[5])

    # 2) Lower Mounting Legs / Power & Ground Conduits (y=25..29)
    # Left rigid steel conduit leg (x=4..5)
    vline(im, 4, 25, 29, cw[4])
    vline(im, 5, 25, 29, st[2])
    # Center-right flexible orange corrugated conduit (x=8..9)
    for y in range(25, 30):
        px(im, 8, y, or_[4] if y % 2 == 0 else or_[3])
        px(im, 9, y, or_[2] if y % 2 == 0 else or_[1])
    # Right steel support leg (x=11..12)
    vline(im, 11, 25, 29, st[4])
    vline(im, 12, 25, 29, st[1])

    # 3) Class A Deep 3/4 Sloped Waterproof Rain-Canopy Top Plane (x=2..13, y=4..9 -> 6px top assembly!)
    rect(im, 2, 4, 13, 8, st[5])
    rect(im, 3, 5, 11, 8, cw[3])
    box_outline(im, 2, 4, 13, 8, st[1])
    hline(im, 3, 10, 5, cw[4])
    # Subtle outdoor weather stain at rear-right roof corner
    px(im, 11, 5, stn[3])
    px(im, 12, 6, stn[3])
    # Protruding 1px rain-drip front visor lip (x=1..14, y=9) + 1px dark eave shadow (y=10)
    hline(im, 1, 14, 9, cw[5])
    px(im, 1, 9, st[3])
    px(im, 13, 9, cw[4])
    px(im, 14, 9, st[2])
    hline(im, 2, 13, 10, st[0])

    # 4) Front Hinged Weathered Steel Cabinet Door (x=2..13, y=11..25)
    rect(im, 2, 11, 13, 25, st[4])
    vline(im, 2, 11, 25, st[1])
    vline(im, 13, 11, 25, st[0])
    hline(im, 2, 13, 25, st[0])
    # Inner recessed door face
    rect(im, 3, 11, 12, 24, cw[2])
    vline(im, 3, 11, 24, cw[4])
    vline(im, 12, 11, 24, st[3])
    hline(im, 3, 12, 24, st[3])
    # Subtle weathered rust/rain streak near lower-left corner
    px(im, 4, 23, ch[5])
    px(im, 4, 24, ch[4])
    px(im, 11, 23, stn[3])

    # Left barrel hinges
    px(im, 2, 13, cw[4])
    px(im, 2, 14, st[2])
    px(im, 2, 21, cw[4])
    px(im, 2, 22, st[2])

    # High-Voltage Yellow Triangle Lightning Warning Sticker (x=5..9, y=12..16)
    px(im, 7, 12, yl[5])
    hline(im, 6, 8, 13, yl[5])
    hline(im, 6, 8, 14, yl[4])
    hline(im, 5, 9, 15, yl[4])
    hline(im, 5, 9, 16, yl[2])
    # Red lightning bolt pixel motif inside triangle
    px(im, 7, 13, rd[3])
    px(im, 6, 14, rd[3])
    px(im, 7, 14, rd[4])
    px(im, 7, 15, rd[3])

    # Breaker meter viewing window + green/red power pilot LEDs (x=4..8, y=18..19)
    rect(im, 4, 18, 8, 19, gl[1])
    px(im, 5, 18, gr[4])
    px(im, 7, 18, rd[4])
    px(im, 5, 19, gl[4])

    # Right Chrome Swing Latch + Hanging Brass Padlock (x=10..11, y=17..20)
    px(im, 10, 17, wh[6])
    px(im, 10, 18, st[2])
    px(im, 11, 18, cw[4])  # padlock shackle
    rect(im, 10, 19, 11, 20, yl[4])  # brass padlock body!
    px(im, 10, 19, yl[5])

    # Bottom stamped rain-proof breather louvers (x=5..9, y=21..23)
    hline(im, 5, 9, 21, st[2])
    hline(im, 5, 9, 22, cw[4])
    hline(im, 5, 9, 23, st[2])

    return im


# ---------------------------------------------------------------------------
# Batch registry & strict validation + 4x labeled QA preview sheet
# ---------------------------------------------------------------------------

SPECS = [
    ("mo2k-c13-rooftop-water-tk", 2, 3, "A", gen_rooftop_water_tk),
    ("mo2k-c13-rooftop-hvac-ch",  3, 2, "A", gen_rooftop_hvac_ch),
    ("mo2k-c13-rooftop-solar-p",  3, 2, "C", gen_rooftop_solar_p),
    ("mo2k-c13-rooftop-sat-dish", 2, 3, "C", gen_rooftop_sat_dish),
    ("mo2k-c13-rooftop-vent-fan", 2, 2, "C", gen_rooftop_vent_fan),
    ("mo2k-c13-rooftop-access-h", 3, 2, "A", gen_rooftop_access_h),
    ("mo2k-c13-parking-mirror-c", 2, 3, "A", gen_parking_mirror_c),
    ("mo2k-c13-garage-exit-bell", 2, 3, "C", gen_garage_exit_bell),
    ("mo2k-c13-fire-dept-conn",   1, 2, "C", gen_fire_dept_conn),
    ("mo2k-c13-electric-panel-w", 1, 2, "A", gen_electric_panel_w),
]


def assert_strict_qa(name: str, im: Image.Image, exp_w: int, exp_h: int) -> None:
    assert im.size == (exp_w, exp_h), f"{name}: expected {exp_w}x{exp_h}, got {im.size}"
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    pixels = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
    for r, g, b, a in pixels:
        if a not in (0, 255):
            av += 1
        if a > 0:
            opaque += 1
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            if (r, g, b) not in ALLOWED_RGB:
                pv += 1
    assert av == 0, f"{name}: alpha_violations={av}"
    assert pure_black == 0, f"{name}: pure_black={pure_black}"
    assert pv == 0, f"{name}: palette_violations={pv}"
    assert opaque > 0, f"{name}: empty sprite"


def build_preview_4x(generated: list[tuple[str, int, int, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    cell_w = 236
    cell_h = 248
    header_h = 34
    canvas = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(canvas)
    draw.text(
        (12, 10),
        "Modern Objects 2000 - c13_b09 (Rooftop & Parking Facility Props, 4x Nearest + 1x Inset)",
        fill=(235, 240, 248, 255),
    )

    for idx, (sid, tw, th, fcls, im) in enumerate(generated):
        c = idx % cols
        r = idx // cols
        x0 = c * cell_w
        y0 = header_h + r * cell_h

        draw.rectangle(
            [x0 + 6, y0 + 4, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(42, 46, 58, 255),
            outline=(74, 82, 102, 255),
        )
        short_id = sid.replace("mo2k-c13-", "")
        label = f"{idx + 1}. {short_id} [{fcls}] {im.width}x{im.height}"
        draw.text((x0 + 11, y0 + 10), label, fill=(232, 237, 246, 255))

        # 4x sprite centered with subtle 16px*4 (=64px) tile-grid guide
        im4 = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        stage_top = y0 + 30
        stage_h = cell_h - 42
        px0 = x0 + (cell_w - im4.width) // 2
        py0 = stage_top + (stage_h - im4.height) // 2

        draw.rectangle(
            [px0 - 1, py0 - 1, px0 + im4.width, py0 + im4.height],
            fill=(54, 59, 73, 255),
            outline=(86, 94, 116, 255),
        )
        for gx in range(1, tw):
            draw.line([(px0 + gx * 64, py0), (px0 + gx * 64, py0 + im4.height - 1)], fill=(66, 72, 88, 255))
        for gy in range(1, th):
            draw.line([(px0, py0 + gy * 64), (px0 + im4.width - 1, py0 + gy * 64)], fill=(66, 72, 88, 255))

        canvas.alpha_composite(im4, (px0, py0))

        # 1x inset in bottom-right of card
        ix = x0 + cell_w - 14 - im.width
        iy = y0 + cell_h - 14 - im.height
        draw.rectangle([ix - 2, iy - 2, ix + im.width + 1, iy + im.height + 1], fill=(32, 36, 46, 255), outline=(74, 82, 102, 255))
        canvas.alpha_composite(im, (ix, iy))

    canvas.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    generated: list[tuple[str, int, int, str, Image.Image]] = []
    for sid, tw, th, fcls, fn in SPECS:
        im = fn()
        assert_strict_qa(sid, im, tw * 16, th * 16)
        out_p = PIECES_DIR / f"{sid}.png"
        im.save(out_p)
        generated.append((sid, tw, th, fcls, im))
        print(f"Generated {out_p.name} ({im.width}x{im.height}, Class {fcls})")

    build_preview_4x(generated)
    print(f"Wrote 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
