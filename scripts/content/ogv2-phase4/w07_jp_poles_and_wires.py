#!/usr/bin/env python3
"""OGv2 P4-07: Japanese utility poles, overhead sagging wire spans, and all-orange curve mirror.

Pure 1-pass deterministic pixel generator locked to `palettes/fable-city.json`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "jp-city" / "ogv2-phase4-jp" / "pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def new_canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), TRANSPARENT)


def px(im: Image.Image, x: int, y: int, c: RGBA) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), c)


def hline(im: Image.Image, x0: int, x1: int, y: int, c: RGBA) -> None:
    for x in range(x0, x1 + 1):
        px(im, x, y, c)


def vline(im: Image.Image, x: int, y0: int, y1: int, c: RGBA) -> None:
    for y in range(y0, y1 + 1):
        px(im, x, y, c)


def row_strip(im: Image.Image, x0: int, y: int, colors: list[RGBA]) -> None:
    for i, c in enumerate(colors):
        px(im, x0 + i, y, c)


def build_pole_concrete_trans() -> Image.Image:
    """1. jp-ogv2-pole-concrete-trans.png (32x96, 2x6 tiles)."""
    im = new_canvas(32, 96)
    co = R["concrete"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    ku = R["kuro"]
    ye = R["yellow"]
    rd = R["red"]
    as_ = R["asphalt"]
    pv = R["pavement"]

    # Ground contact shadows (pole foot + guy-wire anchor foot)
    hline(im, 5, 14, 93, as_[1])
    hline(im, 6, 13, 94, pv[0])
    hline(im, 23, 28, 92, as_[1])
    hline(im, 24, 29, 93, pv[0])

    # Diagonal V-braces behind/around upper crossarm
    for i in range(5):
        px(im, 17 - i, 8 + i, st[2])
        px(im, 16 - i, 8 + i, st[4] if i < 2 else st[1])
    for i in range(4):
        px(im, 4 + i, 8 + i, st[2])

    # Tapered spun-concrete pole in left column (x=6..12, y=2..93)
    # 3/4 rounded top cap
    row_strip(im, 8, 2, [co[5], co[6], co[4]])
    row_strip(im, 7, 3, [co[2], co[6], co[5], co[4], co[1]])

    for y in range(4, 93):
        if y < 30:
            # 5px wide (x=7..11)
            cols = [co[1], co[5], co[4], co[2], co[0]]
            if y == 18:
                cols = [co[0], co[4], co[3], co[1], co[0]]
            row_strip(im, 7, y, cols)
        elif y < 62:
            # 6px wide (x=7..12)
            cols = [co[1], co[5], co[4], co[3], co[2], co[0]]
            if y in (38, 56):
                cols = [co[0], co[4], co[3], co[2], co[1], co[0]]
            row_strip(im, 7, y, cols)
        else:
            # 7px wide (x=6..12)
            cols = [co[1], co[5], co[4], co[4], co[3], co[2], co[0]]
            if y == 78:
                cols = [co[0], co[4], co[3], co[3], co[2], co[1], co[0]]
            elif y >= 91:
                cols = [co[0], co[3], co[3], co[2], co[2], co[1], co[0]]
            row_strip(im, 6, y, cols)

    # Base concrete bevel
    row_strip(im, 7, 93, [co[1], co[2], co[2], co[1], co[0]])

    # Climbing step bolts (staggered left & right)
    for by in (39, 49, 59):
        px(im, 5, by, st[4])
        px(im, 6, by, st[1])
    for by in (44, 55):
        px(im, 13, by, st[3])

    # Lower pole vertical yellow/dark reflector band (y=66..74)
    row_strip(im, 6, 65, [st[1], st[4], st[5], st[4], st[3], st[2], st[0]])
    for y in range(66, 75):
        row_strip(im, 7, y, [ye[4], ku[1], ye[3], ku[1], ye[1]])
    row_strip(im, 6, 75, [st[1], st[4], st[5], st[4], st[3], st[2], st[0]])

    # Upper HV steel crossarm (y=6..7, x=2..22) + porcelain insulators (y=3..5)
    hline(im, 2, 22, 6, st[5])
    hline(im, 2, 22, 7, st[2])
    px(im, 2, 6, st[3])
    px(im, 2, 7, st[0])
    px(im, 22, 6, st[3])
    px(im, 22, 7, st[0])
    # Pole clamp on upper crossarm
    row_strip(im, 7, 6, [st[3], st[6], st[5], st[3], st[1]])
    row_strip(im, 7, 7, [st[1], st[4], st[3], st[2], st[0]])

    for ix in (3, 14, 20):
        row_strip(im, ix, 3, [wh[6], wh[4]])
        row_strip(im, ix, 4, [cw[3], cw[1]])
        row_strip(im, ix, 5, [wh[5], wh[2]])
        px(im, ix + 1, 2, st[3])

    # Secondary LV steel crossarm (y=14..15, x=3..20) + spool insulators (y=11..13)
    hline(im, 3, 20, 14, st[5])
    hline(im, 3, 20, 15, st[2])
    px(im, 3, 15, st[0])
    px(im, 20, 15, st[0])
    row_strip(im, 7, 14, [st[3], st[6], st[5], st[3], st[1]])
    row_strip(im, 7, 15, [st[1], st[4], st[3], st[2], st[0]])

    for ix in (4, 13, 18):
        px(im, ix, 11, wh[6])
        px(im, ix + 1, 11, cw[3])
        px(im, ix, 12, cw[4])
        px(im, ix + 1, 12, cw[1])
        px(im, ix, 13, wh[5])
        px(im, ix + 1, 13, wh[2])

    # HV jumper wires dropping from crossarms to pole transformer bushings
    for wx, wy in [(15, 8), (15, 9), (14, 10), (14, 16), (14, 17)]:
        px(im, wx, wy, ku[1])
    for wx, wy in [(21, 8), (21, 9), (21, 10), (21, 11), (20, 12), (20, 13), (20, 16), (20, 17)]:
        px(im, wx, wy, ku[1])

    # Pole transformer mounting brackets (y=23, y=33)
    row_strip(im, 7, 23, [st[2], st[5], st[4], st[3], st[1]])
    row_strip(im, 7, 33, [st[2], st[5], st[4], st[3], st[1]])

    # Cylindrical light-grey pole transformer (y=20..36, x=12..21) + top bushings (y=18..20)
    for bx in (14, 17, 20):
        px(im, bx, 18, ku[2])
        px(im, bx, 19, wh[6])
        px(im, bx, 20, cw[2])

    # 3/4 elliptical top lid (y=20..23)
    row_strip(im, 14, 20, [st[2], cw[4], cw[4], st[2], cw[3], st[2]])
    row_strip(im, 13, 21, [st[2], wh[6], wh[5], cw[5], cw[4], cw[3], cw[2], st[1]])
    row_strip(im, 12, 22, [st[2], wh[5], cw[5], cw[5], cw[4], cw[4], cw[3], cw[2], cw[1], st[1]])
    row_strip(im, 12, 23, [st[1], cw[3], cw[4], cw[3], cw[2], cw[2], cw[1], st[3], st[2], st[0]])

    # Cylindrical drum body (y=24..35)
    for y in range(24, 35):
        if y == 24:
            # Under-lid rim shadow
            row_strip(im, 12, y, [st[1], cw[3], cw[3], cw[2], cw[2], cw[1], st[3], st[2], st[1], st[0]])
        else:
            row_strip(im, 12, y, [st[2], wh[5], cw[5], cw[4], cw[3], cw[3], cw[2], st[3], cw[1], st[0]])
            # Cooling fin shadow rib at x=19
            if 26 <= y <= 33:
                px(im, 19, y, st[2])

    # Tiny red oil-level / capacity mark dot + steel plate (zero text)
    px(im, 15, 28, rd[3])
    px(im, 16, 28, st[3])
    px(im, 15, 29, st[4])
    px(im, 16, 29, st[2])

    # Transformer rounded bottom pan (y=35..36) + LV secondary cable into pole
    row_strip(im, 12, 35, [st[1], cw[2], cw[2], cw[1], cw[1], st[3], st[2], st[2], st[1], st[0]])
    row_strip(im, 13, 36, [st[1], st[2], st[2], st[2], st[1], st[1], st[0], st[0]])
    px(im, 13, 37, ku[1])
    px(im, 12, 37, ku[1])

    # Coiled telecom drop box & slack cable loop (y=42..49)
    row_strip(im, 7, 44, [st[2], st[5], st[4], st[3], st[2], st[0]])
    # Black optical splice closure box on right (x=12..19, y=43..46)
    row_strip(im, 12, 43, [ku[1], ku[4], ku[3], ku[4], ku[3], ku[2], ku[2], ku[0]])
    row_strip(im, 12, 44, [ku[0], ku[3], ku[2], ku[3], ku[2], ku[1], ku[1], ku[0]])
    row_strip(im, 12, 45, [ku[0], ku[2], ku[1], ku[2], ku[1], ku[1], ku[0], ku[0]])
    row_strip(im, 13, 46, [ku[0], ku[1], ku[0], ku[1], ku[0], ku[0]])
    # Coiled slack loop on left of pole (x=3..6, y=42..48)
    for lx, ly in [
        (5, 42), (6, 42),
        (4, 43), (6, 43),
        (3, 44), (6, 44),
        (3, 45),
        (3, 46),
        (4, 47), (6, 47),
        (5, 48), (6, 48),
    ]:
        px(im, lx, ly, ku[1] if lx > 3 else ku[2])

    # Guy-wire pole band collar (y=51..52) + bare steel wire (y=53..57)
    row_strip(im, 7, 51, [st[2], st[5], st[4], st[3], st[2], st[0]])
    row_strip(im, 7, 52, [st[1], st[3], st[2], st[2], st[1], st[0]])
    for wy, wx in [(53, 12), (54, 12), (55, 13), (56, 13), (57, 14)]:
        px(im, wx, wy, st[4])
        px(im, wx + 1, wy, st[1])

    # Bright-yellow diagonal guy-wire protector sleeve (x=13..27, y=58..93)
    for y in range(58, 90):
        # Smooth diagonal from x=13..16 at y=58 to x=23..26 at y=89
        cx = 13 + ((y - 58) * 10) // 31
        if y in (64, 81):
            # Dark clamp bands on yellow guard sleeve
            row_strip(im, cx, y, [ku[2], ku[4], ku[2], ku[0]])
        elif y == 58:
            # Top cap of yellow guard
            row_strip(im, cx, y, [ye[2], ye[5], ye[4], ye[1]])
        else:
            row_strip(im, cx, y, [ye[1], ye[5], ye[4], ye[0]])
            if (y - 58) % 3 == 2:
                px(im, cx + 2, y, ye[3])

    # Galvanized ground-anchor rod + concrete eye at bottom-right (x=24..27, y=90..93)
    row_strip(im, 24, 90, [st[2], st[5], st[3], st[0]])
    row_strip(im, 24, 91, [st[1], st[4], st[2], st[0]])
    row_strip(im, 25, 92, [co[3], co[2], co[0]])
    row_strip(im, 25, 93, [co[1], co[0]])

    return im


def build_pole_streetlight() -> Image.Image:
    """2. jp-ogv2-pole-streetlight.png (16x80, 1x5 tiles)."""
    im = new_canvas(16, 80)
    co = R["concrete"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    ye = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    gl = R["glass"]
    ku = R["kuro"]
    as_ = R["asphalt"]
    pv = R["pavement"]

    # Ground contact shadow
    hline(im, 3, 10, 77, as_[1])
    hline(im, 4, 9, 78, pv[0])

    # 3/4 rounded concrete top cap (y=2..3)
    row_strip(im, 5, 2, [co[5], co[6], co[3]])
    row_strip(im, 5, 3, [co[2], co[5], co[4], co[1]])

    # Tapered concrete shaft (y=4..76)
    for y in range(4, 77):
        if y < 42:
            # 4px wide (x=5..8)
            cols = [co[1], co[5], co[3], co[0]]
            if y in (16, 36):
                cols = [co[0], co[4], co[2], co[0]]
            row_strip(im, 5, y, cols)
        else:
            # 5px wide (x=4..8)
            cols = [co[1], co[5], co[4], co[2], co[0]]
            if y == 64:
                cols = [co[0], co[4], co[3], co[1], co[0]]
            elif y >= 75:
                cols = [co[0], co[3], co[2], co[1], co[0]]
            row_strip(im, 4, y, cols)

    row_strip(im, 5, 77, [co[1], co[2], co[0]])

    # Residential LV cross-bracket + 2 white porcelain insulators at top (y=7..11)
    hline(im, 2, 10, 9, st[5])
    hline(im, 2, 10, 10, st[2])
    row_strip(im, 5, 9, [st[3], st[6], st[4], st[1]])
    for ix in (2, 9):
        px(im, ix, 7, wh[6])
        px(im, ix + 1, 7, cw[3])
        px(im, ix, 8, cw[4])
        px(im, ix + 1, 8, cw[1])

    # Telecom messenger clamp at y=19..20
    row_strip(im, 5, 19, [st[2], st[5], st[3], st[1]])
    row_strip(im, 8, 20, [ku[2], ku[1]])
    px(im, 4, 20, ku[1])

    # Angled white LED security streetlamp (y=24..34, x=5..15)
    # Pole mounting collars + lower diagonal strut + upper pipe arm
    row_strip(im, 5, 29, [st[2], st[5], st[3], st[1]])
    row_strip(im, 5, 33, [st[2], st[5], st[3], st[1]])
    # Twilight photo-sensor on pole bracket
    px(im, 7, 25, bl[3])
    px(im, 7, 26, cw[4])
    # Curved main arm from (8,29) up-right to (11,26)
    px(im, 8, 28, st[5])
    px(im, 9, 28, st[2])
    px(im, 9, 27, st[5])
    px(im, 10, 27, st[2])
    px(im, 10, 26, st[5])
    # Lower brace from (8,32) to (11,28)
    px(im, 9, 31, st[3])
    px(im, 10, 30, st[3])
    px(im, 11, 29, st[2])

    # Streamlined white LED luminaire head (x=10..15, y=24..28)
    row_strip(im, 11, 24, [cw[3], wh[6], wh[6], cw[4]])
    row_strip(im, 10, 25, [st[3], wh[6], wh[5], cw[4], cw[3], cw[1]])
    row_strip(im, 10, 26, [cw[2], wh[6], ye[5], wh[6], gl[6], st[2]])
    row_strip(im, 11, 27, [cw[2], wh[6], gl[6], ye[5], cw[1]])
    row_strip(im, 12, 28, [cw[1], cw[3], st[2]])

    # Vertical blue metal chome/banche address plate (y=46..58, x=5..8)
    row_strip(im, 4, 45, [st[1], st[4], st[5], st[3], st[0]])
    row_strip(im, 4, 59, [st[1], st[4], st[5], st[3], st[0]])

    for y in range(46, 59):
        if y == 46:
            row_strip(im, 5, y, [bl[4], bl[3], bl[2], nv[1]])
        elif y == 58:
            row_strip(im, 5, y, [bl[1], nv[2], nv[1], nv[0]])
        else:
            row_strip(im, 5, y, [bl[3], bl[2], bl[2], nv[1]])

    # Crisp pixel vertical Japanese address marks (zero English letters)
    for gx, gy in [(6, 48), (7, 48), (6, 50), (6, 52), (7, 52), (6, 54)]:
        px(im, gx, gy, wh[6])
    # Lower banche number block
    px(im, 6, 56, cw[5])
    px(im, 7, 56, wh[6])
    px(im, 6, 57, wh[5])

    # Step bolts below address plate
    px(im, 3, 62, st[3])
    px(im, 9, 68, st[3])

    return im


def build_wire_ew_sag() -> Image.Image:
    """3. jp-ogv2-wire-ew-sag.png (48x16, 3x1 tiles, tileable x=0..47)."""
    im = new_canvas(48, 16)
    ku = R["kuro"]
    st = R["steel"]

    for x in range(48):
        # Symmetric catenary curves matching y=3, 7, 11 at x=0 and x=47
        d = min(x, 47 - x)

        # Strand 1: y=3 at ends, dips 2px to y=5 in middle
        if d <= 6:
            y1 = 3
        elif d <= 16:
            y1 = 4
        else:
            y1 = 5

        # Strand 2: y=7 at ends, dips 2px to y=9 in middle
        if d <= 5:
            y2 = 7
        elif d <= 15:
            y2 = 8
        else:
            y2 = 9

        # Strand 3 (telecom messenger + cable): y=11 at ends, dips 3px to y=14 in middle
        if d <= 4:
            y3 = 11
        elif d <= 12:
            y3 = 12
        elif d <= 20:
            y3 = 13
        else:
            y3 = 14

        c1 = ku[3] if 9 <= d <= 13 else ku[1]
        c2 = ku[3] if 10 <= d <= 14 else ku[1]
        c3 = ku[2] if 6 <= d <= 11 else ku[0]

        px(im, x, y1, c1)
        px(im, x, y2, c2)
        px(im, x, y3, c3)

        # Tiny cable-hanger clips & sub-cable texture along bottom telecom span
        if x in (4, 10, 16, 22, 25, 31, 37, 43):
            px(im, x, min(15, y3 + 1), st[3] if x in (10, 37) else ku[2])

    # Compact black telecom splice sleeve in middle of bottom span (x=21..26, y=13..15)
    for sx in range(21, 27):
        px(im, sx, 13, ku[3] if sx in (22, 25) else ku[2])
        px(im, sx, 14, ku[1])
        if 22 <= sx <= 25:
            px(im, sx, 15, ku[0])

    # Vertical wire spacer rods between strands 1 & 2 at x=14 and x=33
    for sx in (14, 33):
        px(im, sx, 4, st[4])
        vline(im, sx, 5, 7, ku[2])
        px(im, sx, 8, st[4])

    return im


def build_wire_ns_span() -> Image.Image:
    """4. jp-ogv2-wire-ns-span.png (16x48, 1x3 tiles, tileable y=0..47)."""
    im = new_canvas(16, 48)
    ku = R["kuro"]
    st = R["steel"]

    for y in range(48):
        # Outer power strands at x=4 and x=12
        sheen = (y % 16) in (4, 5)
        px(im, 4, y, ku[3] if sheen else ku[1])
        px(im, 12, y, ku[3] if ((y + 8) % 16) in (4, 5) else ku[1])

        # Center heavier telecom/messenger strand at x=8
        px(im, 8, y, ku[2] if (y % 12) == 3 else ku[0])

        # Tiny spiral cable-hanger ticks along center telecom line (away from y=0,47 seams)
        if y in (5, 11, 17, 29, 35, 42):
            px(im, 9, y, st[3] if y in (11, 35) else ku[2])

    # Compact inline splice closure on center strand (x=7..9, y=21..25)
    for sy in range(21, 26):
        if sy in (21, 25):
            row_strip(im, 7, sy, [ku[2], st[3], ku[1]])
        else:
            row_strip(im, 7, sy, [ku[3], ku[1], ku[0]])

    # Subtle horizontal 3-wire spacer bars at y=13 and y=37 (x=4..12)
    for sy in (13, 37):
        hline(im, 4, 12, sy, ku[2])
        for ix in (4, 8, 12):
            px(im, ix, sy, st[5])

    return im


def build_wire_diag_drop() -> Image.Image:
    """5. jp-ogv2-wire-diag-drop.png (32x32, 2x2 tiles, overhead)."""
    im = new_canvas(32, 32)
    ku = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Pole-side attachment clamp at top-left (1..3, 2..5)
    px(im, 1, 2, st[3])
    px(im, 2, 2, wh[6])
    px(im, 1, 3, st[2])
    px(im, 2, 3, ku[0])
    px(im, 1, 5, st[2])
    px(im, 2, 5, wh[5])

    # Upper twisted DV power service drop from (2,3) to (25,25) with natural catenary slack
    upper_pts = [
        (2, 3), (3, 4), (4, 6), (5, 7), (6, 8), (7, 10), (8, 11), (9, 12),
        (10, 13), (11, 14), (12, 15), (13, 16), (14, 17), (15, 18), (16, 19),
        (17, 20), (18, 21), (19, 22), (20, 22), (21, 23), (22, 24), (23, 24),
        (24, 25), (25, 26),
        # Slack U-shaped rainwater drip-loop before house eaves (29,26)
        (26, 27), (26, 28), (27, 28), (28, 27), (29, 26),
    ]
    for i, (wx, wy) in enumerate(upper_pts):
        px(im, wx, wy, ku[3] if i in (6, 7, 16) else ku[0])

    # Secondary optical drop wire sagging slightly below upper line + drip-loop
    lower_pts = [
        (2, 5), (3, 7), (4, 8), (5, 10), (6, 11), (7, 13), (8, 14), (9, 15),
        (10, 16), (11, 17), (12, 18), (13, 19), (14, 20), (15, 21), (16, 22),
        (17, 23), (18, 23), (19, 24), (20, 25), (21, 25), (22, 26), (23, 27),
        (24, 28), (25, 29), (26, 30), (27, 29), (28, 28), (29, 27),
    ]
    for i, (wx, wy) in enumerate(lower_pts):
        px(im, wx, wy, ku[2] if (i % 5 == 2) else ku[1])

    # Mid-span lashing clips tying drop wires
    px(im, 10, 14, st[3])
    px(im, 19, 23, st[3])

    # House-eaves weatherhead & porcelain anchor bracket around (28..30, 25..27)
    px(im, 29, 25, wh[6])
    px(im, 30, 25, cw[2])
    px(im, 29, 26, st[5])
    px(im, 30, 26, st[2])
    px(im, 29, 27, st[3])
    px(im, 30, 27, st[1])

    return im


def build_curve_mirror_orange() -> Image.Image:
    """6. jp-ogv2-curve-mirror-orange.png (16x48, 1x3 tiles)."""
    im = new_canvas(16, 48)
    og = R["orange"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    st = R["steel"]
    co = R["concrete"]
    as_ = R["asphalt"]
    pv = R["pavement"]

    # Ground contact shadow & concrete socket base (y=44..46)
    row_strip(im, 6, 45, [co[2], co[4], co[3], co[1], as_[1]])
    row_strip(im, 6, 46, [pv[0], co[1], co[0], as_[1], as_[1], as_[0]])

    # Slender vivid safety-orange steel post (x=7..9, y=17..44) with white/orange collar bands
    for y in range(19, 45):
        if y in (27, 28, 31, 32, 35, 36):
            # Crisp reflective white collar stripes
            row_strip(im, 7, y, [wh[6], wh[4], wh[1]])
        elif y >= 43:
            row_strip(im, 7, y, [og[3], og[2], og[0]])
        else:
            row_strip(im, 7, y, [og[4], og[3], og[1]])

    # Steel neck clamp right under mirror head (y=17..18, x=6..9)
    row_strip(im, 6, 17, [st[2], st[5], st[3], st[0]])
    row_strip(im, 7, 18, [st[4], st[2], st[0]])

    # 3/4 Round vivid safety-orange visor hood & rim (y=3..16, x=2..13)
    row_strip(im, 5, 3, [og[2], og[5], og[5], og[4], og[3], og[1]])
    row_strip(im, 3, 4, [og[1], og[4], og[5], og[5], og[4], og[4], og[3], og[3], og[2], og[0]])
    row_strip(im, 2, 5, [og[1], og[4], og[3], gl[2], gl[3], gl[3], gl[2], gl[2], gl[1], og[3], og[2], og[0]])
    row_strip(im, 2, 6, [og[1], og[5], gl[4], wh[6], wh[6], gl[6], gl[5], gl[4], gl[3], gl[2], og[3], og[0]])
    row_strip(im, 2, 7, [og[1], og[4], gl[5], wh[6], gl[6], gl[5], gl[5], gl[4], gl[3], gl[2], og[3], og[0]])
    row_strip(im, 2, 8, [og[1], og[4], gl[4], gl[6], gl[5], gl[4], bl[4], gl[4], gl[3], gl[1], og[2], og[0]])
    row_strip(im, 2, 9, [og[1], og[4], gl[3], gl[5], cw[4], gl[4], gl[3], tl[2], gl[2], gl[1], og[2], og[0]])
    row_strip(im, 2, 10, [og[1], og[3], gl[2], st[4], st[5], as_[4], as_[3], st[3], gl[1], gl[0], og[2], og[0]])
    row_strip(im, 2, 11, [og[1], og[3], gl[1], as_[3], wh[4], as_[3], as_[2], as_[2], as_[1], gl[0], og[2], og[0]])
    row_strip(im, 2, 12, [og[1], og[3], gl[1], as_[2], as_[3], wh[3], as_[2], as_[1], as_[1], gl[0], og[1], og[0]])
    row_strip(im, 2, 13, [og[0], og[2], gl[0], gl[1], as_[2], as_[2], as_[1], as_[1], gl[0], gl[0], og[1], og[0]])
    row_strip(im, 3, 14, [og[1], og[3], gl[1], gl[2], gl[2], gl[1], gl[0], gl[0], og[2], og[0]])
    row_strip(im, 4, 15, [og[1], og[3], og[3], og[3], og[2], og[2], og[1], og[0]])
    row_strip(im, 5, 16, [og[0], og[2], og[2], og[1], og[1], og[0]])

    return im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("jp-ogv2-pole-concrete-trans.png", build_pole_concrete_trans),
        ("jp-ogv2-pole-streetlight.png", build_pole_streetlight),
        ("jp-ogv2-wire-ew-sag.png", build_wire_ew_sag),
        ("jp-ogv2-wire-ns-span.png", build_wire_ns_span),
        ("jp-ogv2-wire-diag-drop.png", build_wire_diag_drop),
        ("jp-ogv2-curve-mirror-orange.png", build_curve_mirror_orange),
    ]

    failed = False
    for filename, builder in specs:
        im = builder()
        out_path = OUT_DIR / filename
        im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({'; '.join(rep.errors)})"
        print(
            f"{filename}: {rep.width}x{rep.height} opaque={rep.opaque_pixels} "
            f"colors={rep.unique_colors} pv={rep.palette_violations} "
            f"av={rep.alpha_violations} pure_black={rep.pure_black_pixels} "
            f"pixel_sha256={rep.pixel_sha256} [{status}]"
        )
        if not rep.ok:
            failed = True

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
