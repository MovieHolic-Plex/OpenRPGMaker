#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J15 Train Station Interior — Batch j15_b04
(통근 전철 객차 내부·좌석·손잡이·운전실 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B/C physical depth rules)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def ground_shadow(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set_if_empty(x, y, c)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


# ==============================================================================
# 1. jp-j15-train-long-seat (4x2 = 64x32, Class B)
#    Classic Japanese commuter train interior plush green upholstered 7-person
#    long bench seat with chrome divider bars and overhead luggage rack. NO people.
# ==============================================================================
def gen_train_long_seat() -> None:
    c = Canvas(64, 32)
    gr, md, fl = P["green"], P["midori"], P["foliage"]
    st, cw, wh, ku, cr, asph = P["steel"], P["coolwhite"], P["white"], P["kuro"], P["cream"], P["asphalt"]

    # Ground contact shadow beneath seat heater plinth
    c.ground_shadow(4, 28, 61, 30, asph[1])

    # --- Cream FRP Interior Backing Wall Strip behind seat & rack (x=3..60, y=1..15) ---
    c.stroke_rect(3, 1, 60, 15, st[1])
    c.fill_rect(4, 2, 59, 14, cr[5])
    c.hline(4, 59, 6, cr[3])  # shadow beneath overhead luggage rack
    c.hline(4, 59, 9, cw[3])  # window sill molding behind backrest

    # --- 3/4 Overhead Chrome Tubular Luggage Rack (網棚, x=3..60, y=1..5) ---
    c.hline(3, 60, 1, st[1])  # rear wall mounting bar
    # 3/4 top mesh rods & transverse support ribs
    c.hline(4, 59, 2, cw[5])
    c.hline(4, 59, 3, st[4])
    for rx in range(5, 59, 3):
        c.set(rx, 2, st[3])
        c.set(rx + 1, 3, cw[4])
    for bx in (5, 20, 32, 43, 58):
        c.vline(bx, 1, 5, st[5])
        c.set(bx + 1, 2, st[2])
    # Gleaming front tubular chrome lip of luggage rack (y=4..5)
    c.hline(3, 60, 4, wh[6])
    c.hline(3, 60, 5, st[2])

    # --- Under-seat Brushed-Aluminum Heater Skirt Box (x=5..58, y=24..28) ---
    c.stroke_rect(5, 24, 58, 28, st[0])
    c.fill_rect(6, 25, 57, 27, st[3])
    c.hline(6, 57, 25, st[4])
    # Four dark recessed heater grille vents under the 7-person bench
    for gx0 in (9, 22, 35, 48):
        c.fill_rect(gx0, 26, gx0 + 6, 27, ku[1])
        for sx in range(gx0 + 1, gx0 + 6, 2):
            c.set(sx, 26, st[2])

    # --- Plush Green 7-Person Upholstered Long Bench (2 + 3 + 2 layout, x=5..58) ---
    # Seat widths across x=6..57 (52px total -> 7 seats: [6..12, 13..19 | 21..27, 28..35, 36..42 | 44..50, 51..57])
    seat_spans = [
        (6, 12), (13, 19),
        (21, 27), (28, 35), (36, 42),
        (44, 50), (51, 57),
    ]

    # Backrest outer contour (x=5..58, y=9..16)
    c.stroke_rect(5, 9, 58, 16, gr[0])
    for sx0, sx1 in seat_spans:
        # Rounded top plush bolster roll (y=10)
        c.hline(sx0, sx1, 10, gr[4])
        c.set(sx0, 10, gr[5])
        # Vertical plush green moquette backrest cushion (y=11..15)
        c.fill_rect(sx0, 11, sx1, 15, gr[2])
        c.vline(sx0, 11, 14, gr[3])
        c.hline(sx0 + 1, sx1 - 1, 11, gr[3])
        # Subtle moquette velvet weave fleck
        c.set((sx0 + sx1) // 2, 13, md[4])
        # Deep L-crease shadow at base of backrest (y=16)
        c.hline(sx0, sx1, 16, gr[0])
        if sx1 < 57:
            c.vline(sx1 + 1, 10, 16, gr[1])

    # --- Class B 6px Upward-Facing 3/4 Horizontal Plush Green Seat Pan (x=4..59, y=17..23) ---
    # Juts 1px further forward/outward than backrest with bright sky-lit plush green plane
    c.stroke_rect(4, 17, 59, 23, gr[0])
    c.fill_rect(5, 17, 58, 22, gr[4])
    for sx0, sx1 in seat_spans:
        # Bright upward-facing plush cushion top (y=17..21)
        c.fill_rect(sx0, 17, sx1, 21, gr[4])
        c.hline(sx0, sx1 - 1, 18, gr[5])
        c.hline(sx0 + 1, sx1 - 2, 19, gr[5])
        # Contoured ergonomic thigh scoop & moquette texture
        c.hline(sx0 + 1, sx1 - 1, 20, gr[3])
        c.set(sx0 + 2, 17, md[4])
        # Crisp 1px rounded front seat cushion roll (y=22) + dark underside trim (y=23)
        c.hline(sx0, sx1, 22, gr[3])
        c.set(sx0 + 1, 22, gr[5])
        c.hline(sx0, sx1, 23, gr[1])
        # Stitched seam channel between adjacent seat buckets
        if sx1 < 57:
            c.vline(sx1 + 1, 17, 22, gr[2])
            c.set(sx1 + 1, 21, gr[1])

    # --- Two Chrome Vertical Stanchion Divider Poles (握り棒, 2-3-2 split at x=19..20 & x=42..43) ---
    # Curve forward from overhead rack (y=5) down to front edge of seat pan (y=24)!
    for px in (20, 43):
        # Upper vertical pole (y=5..15)
        c.vline(px, 5, 15, wh[6])
        c.vline(px + 1, 5, 15, st[3])
        # Forward 3/4 elbow bend over seat cushion (y=15..17 -> shifts 1px forward visually via bright specular highlight)
        c.set(px - 1, 16, st[2])
        c.vline(px, 16, 24, wh[6])
        c.vline(px + 1, 16, 24, st[4])
        # Chrome mounting bracket under front seat lip (y=23..25)
        c.fill_rect(px - 1, 23, px + 1, 24, st[5])
        c.hline(px - 1, px + 1, 25, st[0])

    # --- Left & Right Curved Stainless End Baffles (袖仕切り, x=2..5 and x=58..61, y=5..28) ---
    for side, bx in (("L", 2), ("R", 58)):
        # Vertical chrome pole rising all the way to overhead luggage rack (y=5..12)
        px = bx + 2 if side == "L" else bx + 1
        c.vline(px, 5, 12, wh[6] if side == "L" else cw[5])
        c.vline(px + 1, 5, 12, st[3])
        # 3/4 Curved translucent-insert & brushed-steel armrest partition baffle (y=12..27)
        c.stroke_rect(bx, 12, bx + 3, 27, st[0])
        c.fill_rect(bx + 1, 13, bx + 2, 26, cw[4])
        # 4px upward-facing sloped top armrest cap of baffle (y=12..15)
        c.fill_rect(bx + 1, 12, bx + 2, 15, wh[6] if side == "L" else cw[5])
        c.hline(bx + 1, bx + 2, 16, st[4])
        # Frosted glass upper insert dot
        c.fill_rect(bx + 1, 14, bx + 2, 15, P["glass"][5])

    c.save("jp-j15-train-long-seat")


# ==============================================================================
# 2. jp-j15-train-prior-seat (3x2 = 48x32, Class B)
#    Japanese commuter train priority seating bench upholstered in distinct
#    blue-and-silver pattern with overhead priority window decals. NO people.
# ==============================================================================
def gen_train_prior_seat() -> None:
    c = Canvas(48, 32)
    bl, nv, gl = P["blue"], P["navy"], P["glass"]
    rd, og, yw = P["red"], P["orange"], P["yellow"]
    st, cw, wh, ku, cr, asph = P["steel"], P["coolwhite"], P["white"], P["kuro"], P["cream"], P["asphalt"]

    # Ground shadow
    c.ground_shadow(3, 28, 45, 30, asph[1])

    # --- Upper Train Window Wall & 3/4 Interior Header Trim (x=2..45, y=1..13) ---
    c.stroke_rect(2, 1, 45, 13, st[1])
    # 3px 3/4 top interior window header & chrome luggage lip (y=2..4)
    c.hline(3, 44, 2, cw[5])
    c.hline(3, 44, 3, cw[4])
    c.hline(3, 44, 4, st[5])
    # Cream window pillars left & right
    c.fill_rect(3, 5, 5, 12, cr[5])
    c.fill_rect(42, 5, 44, 12, cr[4])

    # Tinted commuter train window pane (x=6..41, y=5..12)
    c.stroke_rect(6, 5, 41, 12, st[2])
    c.fill_rect(7, 6, 40, 11, gl[5])
    c.hline(7, 40, 6, gl[4])
    # Soft diagonal sky reflection across glass
    for d in range(5):
        c.set(26 + d, 6 + d, gl[6])
        c.set(27 + d, 6 + d, wh[6] if d < 2 else gl[6])

    # --- Iconic Japanese Priority Seat Window Decals (優先席ステッカー) ---
    # 1) Rectangular Red/White 4-Pictogram Priority Seat Decal (x=9..24, y=6..10)
    c.fill_rect(9, 6, 24, 10, wh[6])
    c.hline(9, 24, 6, rd[4])  # red "優先席 PRIORITY SEAT" top header bar
    c.hline(10, 22, 7, rd[3])
    # Four crisp navy/blue priority pictograms (elderly, injured, pregnant, parent+child)
    for px in (10, 14, 18, 22):
        c.fill_rect(px, 8, px + 1, 9, nv[2])
        c.set(px, 8, bl[3])
    # 2) Round Yellow/Orange Heart-Mark / Pacemaker Manner Decal (x=33..38, y=6..10)
    c.fill_rect(33, 7, 38, 9, yw[5])
    c.hline(34, 37, 6, yw[5])
    c.hline(34, 37, 10, og[4])
    # Tiny red/navy cross-heart symbol inside manner badge
    c.hline(35, 36, 8, rd[4])
    c.set(35, 7, nv[2])
    c.set(36, 9, rd[3])

    # --- Under-Seat Brushed Aluminum Heater Plinth (x=5..42, y=24..28) ---
    c.stroke_rect(5, 24, 42, 28, st[0])
    c.fill_rect(6, 25, 41, 27, st[3])
    c.hline(6, 41, 25, st[4])
    for gx0 in (10, 27):
        c.fill_rect(gx0, 26, gx0 + 9, 27, ku[1])
        for sx in range(gx0 + 1, gx0 + 9, 2):
            c.set(sx, 26, st[2])

    # --- 3-Person Blue-and-Silver Patterned Priority Bench (x=5..42, y=11..23) ---
    seat_spans = [(6, 17), (18, 29), (30, 41)]

    # Vertical Backrest (x=5..42, y=11..16)
    c.stroke_rect(5, 11, 42, 16, nv[0])
    for idx, (sx0, sx1) in enumerate(seat_spans):
        # Silver-white headrest anti-macassar / priority pattern header band (y=12)
        c.hline(sx0, sx1, 12, cw[5])
        for px in range(sx0 + 1, sx1, 3):
            c.set(px, 12, bl[4])
        # Deep priority blue backrest with crisp silver-white geometric diamond weave (y=13..15)
        c.fill_rect(sx0, 13, sx1, 15, bl[2])
        for py in range(13, 16):
            for px in range(sx0 + 1, sx1):
                if (px + py) % 4 == 0:
                    c.set(px, py, cw[4])
                elif (px - py) % 4 == 0:
                    c.set(px, py, bl[3])
        c.hline(sx0, sx1, 16, nv[0])  # L-crease shadow
        if idx < 2:
            c.vline(sx1 + 1, 12, 16, nv[1])

    # --- Class B 6px Upward-Facing 3/4 Blue-and-Silver Priority Seat Cushion (x=4..43, y=17..23) ---
    c.stroke_rect(4, 17, 43, 23, nv[0])
    c.fill_rect(5, 17, 42, 22, bl[4])
    for idx, (sx0, sx1) in enumerate(seat_spans):
        c.fill_rect(sx0, 17, sx1, 21, bl[4])
        c.hline(sx0, sx1 - 1, 18, bl[5])
        # Signature Japanese Priority-Seat Silver & Light-Blue Geometric Weave Pattern
        for py in range(17, 22):
            for px in range(sx0 + 1, sx1):
                if (px + py) % 4 == 0:
                    c.set(px, py, wh[6] if py <= 19 else cw[4])
                elif (px - py) % 3 == 0 and py <= 19:
                    c.set(px, py, gl[6])
        # Ergonomic front cushion roll (y=22) + bottom shadow trim (y=23)
        c.hline(sx0, sx1, 22, bl[3])
        c.hline(sx0 + 2, sx1 - 2, 22, cw[4])
        c.hline(sx0, sx1, 23, nv[1])
        if idx < 2:
            c.vline(sx1 + 1, 17, 22, bl[2])

    # --- Signature High-Visibility Yellow-Orange Priority Grab Bars & Side Baffles (袖仕切り, x=2..5 & x=42..45) ---
    for side, bx in (("L", 2), ("R", 42)):
        # High-visibility orange-yellow coated priority vertical grab stanchion (y=5..13)
        px = bx + 2 if side == "L" else bx + 1
        c.vline(px, 5, 13, yw[5])
        c.vline(px + 1, 5, 13, og[4])
        # Lower stainless & yellow-trimmed side armrest partition (y=13..27)
        c.stroke_rect(bx, 13, bx + 3, 27, st[0])
        c.fill_rect(bx + 1, 14, bx + 2, 26, cw[4])
        # 3/4 Sloped yellow-orange priority top armrest cap (y=13..16)
        c.fill_rect(bx + 1, 13, bx + 2, 16, yw[5] if side == "L" else og[4])
        c.set(bx + 1, 13, wh[6])
        c.hline(bx + 1, bx + 2, 17, st[4])

    c.save("jp-j15-train-prior-seat")


# ==============================================================================
# 3. jp-j15-train-door-pair (4x3 = 64x48, Class A)
#    Gleaming brushed-stainless Japanese commuter train sliding double doors
#    with glass windows, yellow safety edge tape and overhead LCD route screen.
# ==============================================================================
def gen_train_door_pair() -> None:
    c = Canvas(64, 48)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    gl, gr, bl, nv, yw, rd, asph = (
        P["glass"], P["green"], P["blue"], P["navy"], P["yellow"], P["red"], P["asphalt"]
    )

    # Ground shadow along car floor
    c.ground_shadow(4, 44, 61, 46, asph[1])

    # --- Class A 6px 3/4 Top Carbody Ceiling & Door-Engine Header Bulkhead (x=2..61, y=2..9) ---
    c.stroke_rect(2, 2, 61, 9, st[0])
    c.fill_rect(3, 3, 60, 7, cw[4])
    c.hline(3, 58, 3, wh[6])
    c.vline(3, 3, 7, wh[6])
    c.hline(3, 60, 7, st[4])
    # Brushed roof/ceiling access seams & AC return vent grille on 3/4 top surface
    c.stroke_rect(14, 4, 49, 6, st[3])
    c.fill_rect(15, 5, 48, 5, cw[3])
    for sx in (12, 31, 51):
        c.vline(sx, 3, 7, st[3])
    # Crisp 1px bright stainless front lip (y=8) + 1px under-lintel eave shadow (y=9)
    c.hline(3, 60, 8, wh[6])
    c.hline(3, 60, 9, st[1])

    # --- Main Doorway Frame & Overhead Twin LCD Route Header (x=2..61, y=10..44) ---
    c.stroke_rect(2, 10, 61, 44, st[0])
    # Left & Right interior cream/stainless door-pocket wall jambs (x=3..12 and x=51..60)
    c.fill_rect(3, 10, 12, 43, cw[4])
    c.vline(3, 10, 43, cw[5])
    c.vline(12, 18, 43, st[1])
    c.fill_rect(51, 10, 60, 43, cw[3])
    c.vline(51, 18, 43, st[1])
    c.vline(60, 10, 43, st[3])

    # Vertical stainless commuter grab rails mounted beside doorway (x=9..10 and x=53..54, y=19..41)
    for gx in (9, 53):
        c.hline(gx - 1, gx + 1, 19, st[2])
        c.hline(gx - 1, gx + 1, 41, st[2])
        c.vline(gx, 19, 41, wh[6])
        c.vline(gx + 1, 19, 41, st[3])

    # Small emergency door-cock red plaque (left x=5..7, y=13..15) & car-door sticker (right x=55..58, y=13..15)
    c.fill_rect(5, 13, 7, 15, rd[4])
    c.set(6, 14, wh[6])
    c.fill_rect(55, 13, 58, 15, gr[4])
    c.hline(56, 57, 14, wh[6])

    # --- Overhead Brushed-Stainless Door-Engine Cover & Dual LCD Route Screens (x=12..51, y=10..17) ---
    c.fill_rect(12, 10, 51, 17, st[5])
    c.hline(12, 51, 10, cw[5])
    c.hline(12, 51, 17, st[1])  # lintel shadow over recessed sliding doors

    # Left LCD Screen (Train Channel info/weather display, x=14..29, y=11..15)
    c.stroke_rect(14, 11, 29, 15, ku[0])
    c.fill_rect(15, 12, 28, 14, bl[4])
    c.fill_rect(15, 12, 20, 14, gl[6])
    c.set(17, 13, P["orange"][4])  # weather sun icon
    c.hline(22, 27, 12, wh[6])
    c.hline(22, 26, 14, cw[4])

    # Right LCD Route Screen (JR Next-Station Route Display, x=34..49, y=11..15)
    c.stroke_rect(34, 11, 49, 15, ku[0])
    c.fill_rect(35, 12, 48, 14, wh[6])
    # Green JR line header bar + yellow JY station number square
    c.hline(35, 48, 12, gr[4])
    c.fill_rect(36, 12, 38, 13, yw[5])
    c.set(37, 13, ku[0])
    # Station name dark pixels & green route arrow dots along bottom row
    for tx in (40, 41, 43, 45, 47):
        c.set(tx, 13, ku[0])
    c.hline(36, 47, 14, gr[5])
    for nx in (38, 42, 46):
        c.set(nx, 14, wh[6])

    # --- Gleaming Brushed-Stainless Sliding Double Doors (x=13..50, y=18..42) ---
    # Left Door Leaf (x=13..30) & Right Door Leaf (x=33..50)
    for leaf_idx, (lx0, lx1) in enumerate(((13, 30), (33, 50))):
        # Brushed vertical stainless metallic sheen across door leaf
        for dx in range(lx0, lx1 + 1):
            rel = dx - lx0
            if rel in (0, 1):
                col = cw[5] if leaf_idx == 0 else st[5]
            elif rel in (4, 5, 12):
                col = cw[4]
            elif rel in (8, 9):
                col = st[6]
            elif rel >= (lx1 - lx0 - 1):
                col = st[3]
            else:
                col = st[5]
            c.vline(dx, 18, 42, col)

        # Top recessed shadow from door lintel (y=18) & horizontal lower press-rib seam (y=36)
        c.hline(lx0, lx1, 18, st[2])
        c.hline(lx0, lx1, 36, st[3])
        c.hline(lx0, lx1, 37, cw[5])

        # Rounded-Corner Tempered Glass Door Window (wx0..wx1, y=20..33)
        wx0, wx1 = lx0 + 3, lx1 - 3
        c.stroke_rect(wx0, 20, wx1, 33, ku[1])
        # Soft rounded metallic rubber gasket corners
        for cx_c, cy_c in ((wx0, 20), (wx1, 20), (wx0, 33), (wx1, 33)):
            c.set(cx_c, cy_c, st[3])
        # Tinted train window glass with crisp diagonal reflections
        c.fill_rect(wx0 + 1, 21, wx1 - 1, 32, gl[3])
        c.hline(wx0 + 1, wx1 - 1, 21, gl[2])
        c.fill_rect(wx0 + 1, 22, wx1 - 1, 26, gl[4])
        for d in range(6):
            rx = wx0 + 2 + d
            ry = 22 + d
            if rx <= wx1 - 1 and ry <= 31:
                c.set(rx, ry, gl[6])
                if rx + 1 <= wx1 - 1:
                    c.set(rx + 1, ry, wh[6] if d < 3 else gl[5])
        # Authentic Japanese round "指づめ注意" (Watch Your Fingers) decal sticker on glass!
        st_x = wx1 - 2 if leaf_idx == 0 else wx0 + 2
        c.fill_rect(st_x, 29, st_x + 1, 30, yw[5])
        c.set(st_x, 29, rd[4])

        # Interior recessed stainless pocket finger-pull handle
        hx = lx0 + 2 if leaf_idx == 0 else lx1 - 2
        c.vline(hx, 30, 33, st[2])

    # --- Signature Yellow Safety Edge Tape & Center Rubber Meeting Seal (x=30..33, y=18..42) ---
    c.vline(30, 18, 42, yw[5])  # left leaf yellow safety edge tape
    c.vline(31, 18, 42, ku[1])  # left rubber seal cushion
    c.vline(32, 18, 42, ku[0])  # right rubber seal cushion
    c.vline(33, 18, 42, yw[4])  # right leaf yellow safety edge tape
    # Alternating tiny black-ink hazard ticks along the yellow vertical safety tape
    for ty in range(20, 42, 4):
        c.set(30, ty, ku[1])
        c.set(33, ty + 2, ku[1])

    # --- Bottom Grooved Stainless Threshold Plate & Yellow Safety Step Strip (x=12..51, y=43..45) ---
    c.fill_rect(12, 43, 51, 44, st[4])
    c.hline(13, 50, 43, yw[5])  # bright yellow threshold anti-slip safety strip
    for tx in range(15, 50, 4):
        c.set(tx, 43, yw[3])
    c.hline(12, 51, 44, st[5])
    c.hline(12, 51, 45, st[0])

    c.save("jp-j15-train-door-pair")


# ==============================================================================
# 4. jp-j15-train-cab-desk (4x3 = 64x48, Class A)
#    Unmanned Japanese commuter train driver's cab interior showing dual-handle
#    master controller, analog pressure gauges, brake valve and front windshield.
#    NO people.
# ==============================================================================
def gen_train_cab_desk() -> None:
    c = Canvas(64, 48)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    md, gl, gr, bl, yw, og, rd = (
        P["midori"], P["glass"], P["green"], P["blue"], P["yellow"], P["orange"], P["red"]
    )
    cd, nv, asph = P["cedar"], P["navy"], P["asphalt"]

    # Ground shadow beneath heavy cab console
    c.ground_shadow(4, 44, 61, 46, asph[1])

    # --- Class A 6px 3/4 Cab Ceiling & Overhead Signal Housing (x=2..61, y=2..9) ---
    c.stroke_rect(2, 2, 61, 9, st[0])
    c.fill_rect(3, 3, 60, 7, st[4])
    c.hline(3, 58, 3, cw[5])
    c.vline(3, 3, 7, cw[5])
    c.hline(3, 60, 7, st[3])
    # Overhead cab ATS chime speaker grille & roof panel seams
    c.stroke_rect(22, 4, 41, 6, st[2])
    for sx in range(24, 40, 2):
        c.set(sx, 5, ku[1])
    c.hline(3, 60, 8, cw[5])  # 1px crisp front trim
    c.hline(3, 60, 9, ku[0])  # 1px interior cab header shadow

    # --- Panoramic Front Cab Windshield & Heavy Steel A-Pillars (x=2..61, y=10..23) ---
    c.vline(2, 10, 44, st[0])
    c.vline(61, 10, 44, st[0])
    # Left & Right interior cab olive-slate pillars (classic JR/JNR cab interior pale midori/steel)
    c.fill_rect(3, 10, 6, 24, md[4])
    c.vline(3, 10, 24, md[5])
    c.fill_rect(57, 10, 60, 24, md[3])
    # Off-center windshield divider mullion (x=40..41)
    c.fill_rect(40, 10, 41, 22, ku[1])

    # Left Main Driver Windshield Pane (x=7..39, y=10..22) & Right Pane (x=42..56, y=10..22)
    for wx0, wx1 in ((7, 39), (42, 56)):
        c.stroke_rect(wx0, 10, wx1, 22, ku[1])
        # Bright daytime sky & receding trackbed horizon through front glass (NO people!)
        c.fill_rect(wx0 + 1, 11, wx1 - 1, 17, gl[6])
        c.hline(wx0 + 1, wx1 - 1, 11, gl[4])
        c.fill_rect(wx0 + 1, 18, wx1 - 1, 21, gl[5])
        # Subtle distant overhead catenary beam & green signal dot outside
        c.hline(wx0 + 2, wx1 - 2, 14, gl[5])
        for d in range(5):
            if wx0 + 4 + d < wx1:
                c.set(wx0 + 4 + d, 12 + d, wh[6])
    # Translucent dark anti-glare sun visor rolled halfway down on driver side (x=9..28, y=11..12)
    c.fill_rect(9, 11, 28, 12, ku[2])
    c.hline(9, 28, 12, st[2])
    # Overhead in-cab ATS signal aspect indicator box (x=31..38, y=11..13)
    c.fill_rect(31, 11, 38, 13, ku[0])
    c.set(33, 12, gr[5])
    c.set(36, 12, yw[5])
    # Resting windshield wiper blade along bottom of driver pane
    c.hline(12, 26, 21, ku[1])
    c.set(19, 20, ku[1])

    # --- Deep 3/4 Instrument Binnacle Hood & Recessed Gauge Cluster (x=6..57, y=22..32) ---
    # 4px 3/4 Matte-Slate Instrument Binnacle Top Hood (y=22..25)
    c.stroke_rect(6, 22, 57, 32, ku[0])
    c.fill_rect(7, 22, 56, 25, st[3])
    c.hline(7, 55, 22, st[5])
    c.hline(7, 56, 25, st[2])
    # Recessed dark instrument cluster panel beneath hood (y=26..31)
    c.fill_rect(7, 26, 56, 31, ku[1])

    # 1) Three Round White-Faced Analog Air-Pressure Gauges & Speedometer (x=9..27, y=27..30)
    for gx, needle_c in ((9, rd[4]), (15, ku[0]), (21, og[4])):
        c.fill_rect(gx, 27, gx + 4, 30, wh[6])
        c.set(gx, 27, st[3])
        c.set(gx + 4, 27, st[3])
        # Crisp gauge needle & red pressure mark
        c.set(gx + 2, 29, ku[0])
        c.set(gx + 3, 28, needle_c)
        c.set(gx + 1, 28, rd[3])

    # 2) Glowing Digital TIMS / Train Monitor Screen (x=28..39, y=27..30)
    c.stroke_rect(28, 26, 39, 31, st[1])
    c.fill_rect(29, 27, 38, 30, nv[1])
    c.hline(30, 37, 27, gl[5])
    c.fill_rect(30, 29, 34, 29, gr[5])
    c.fill_rect(36, 28, 37, 29, yw[5])

    # 3) Iconic Japanese Driver's Pocket Timetable Holder (スタフ差し, x=42..49, y=26..31)
    # Crisp white paper timetable card illuminated by a tiny hooded brass/silver clip light!
    c.fill_rect(42, 26, 49, 26, st[5])  # hood lamp
    c.fill_rect(43, 27, 48, 31, wh[6])
    for ty in (28, 30):
        c.hline(44, 47, ty, bl[3])
    c.set(44, 29, rd[4])

    # 4) Pilot indicator lamps & switches on far right panel (x=51..55, y=27..30)
    c.set(52, 28, gr[5])
    c.set(54, 28, og[4])
    c.hline(52, 54, 30, st[4])

    # --- Wide 7px Upward-Facing 3/4 Control Desk Deck (x=3..60, y=32..39) ---
    # Classic Japanese railway pale green-grey / brushed metal control desk surface
    c.stroke_rect(3, 32, 60, 44, ku[0])
    c.fill_rect(4, 32, 59, 38, md[5])
    c.hline(4, 58, 32, md[6])
    c.hline(4, 59, 38, md[4])
    # Crisp 1px bright desk front edge (y=39) + 1px shadow (y=40)
    c.hline(4, 59, 39, cw[5])
    c.hline(4, 59, 40, md[2])

    # Left Control: Master Controller (マスコンハンドル, x=8..18, y=33..37)
    c.fill_rect(9, 34, 17, 37, st[3])     # notched quadrant base plate
    c.stroke_rect(9, 34, 17, 37, st[1])
    c.vline(11, 35, 36, ku[1])            # travel slot
    c.vline(15, 35, 36, ku[1])
    # Raised black T-bar grip & chrome lever arm
    c.hline(10, 16, 33, ku[0])
    c.hline(10, 15, 34, ku[2])
    c.vline(13, 34, 36, wh[6])

    # Center-Right Control: Brass & Wood Dual-Handle Brake Valve (ブレーキ弁, x=26..37, y=32..37)
    # Cylindrical rotary brake valve turret (x=27..32, y=34..37)
    c.fill_rect(27, 34, 32, 37, st[4])
    c.hline(28, 31, 33, st[6])
    c.stroke_rect(27, 34, 32, 37, st[1])
    # Jutting horizontal brass arm & warm wooden grip handle (x=32..38, y=33..35)
    c.hline(31, 34, 34, yw[5])
    c.fill_rect(35, 33, 38, 35, cd[4])
    c.hline(35, 37, 33, cd[6])
    c.hline(35, 38, 35, cd[2])

    # Emergency Red Mushroom Stop Button (x=42..44, y=34..36) & Horn/Door Switches
    c.fill_rect(42, 34, 44, 35, rd[4])
    c.set(42, 34, rd[5])
    c.hline(42, 44, 36, yw[5])
    for sx in (47, 49, 51):
        c.set(sx, 35, st[5])
        c.set(sx, 36, ku[1])

    # Right Cab Intercom Microphone Handset in Cradle (x=54..57, y=33..37)
    c.fill_rect(54, 33, 57, 37, ku[1])
    c.vline(55, 33, 37, ku[3])

    # --- Front Vertical Knee-Space Cabinet & Foot-Pedal Niche (x=4..59, y=41..43) ---
    c.fill_rect(4, 41, 59, 43, md[3])
    # Center recessed dark driver knee/pedal alcove (x=19..40, y=40..44) — completely unmanned!
    c.fill_rect(19, 40, 40, 44, ku[1])
    c.hline(19, 40, 40, ku[0])
    # Deadman / horn brass foot pedal inside alcove
    c.fill_rect(27, 42, 31, 43, st[4])
    c.hline(27, 31, 42, yw[4])
    # Left & Right bolted access panels
    c.stroke_rect(6, 41, 16, 43, md[2])
    c.stroke_rect(43, 41, 56, 43, md[2])

    c.save("jp-j15-train-cab-desk")


# ==============================================================================
# 5. jp-j15-train-window-ad (4x2 = 64x32, Class A)
#    Commuter train interior side window framing bright sky, chrome overhead
#    parcel rack and hanging paper nakazuri advertisements.
# ==============================================================================
def gen_train_window_ad() -> None:
    c = Canvas(64, 32)
    st, cw, wh, ku, cr = P["steel"], P["coolwhite"], P["white"], P["kuro"], P["cream"]
    gl, bl, gr, tl, yw, og, rd, pk = (
        P["glass"], P["blue"], P["green"], P["teal"], P["yellow"], P["orange"], P["red"], P["pink"]
    )

    # --- Class A 5px 3/4 Car Ceiling & AC Diffuser Header (x=2..61, y=1..7) ---
    c.stroke_rect(2, 1, 61, 7, st[1])
    c.fill_rect(3, 2, 60, 5, cw[4])
    c.hline(3, 58, 2, wh[6])
    c.vline(3, 2, 5, wh[6])
    # Ceiling AC diffuser slot vents along 3/4 top surface
    for vx in (7, 25, 43):
        c.hline(vx, vx + 11, 3, st[3])
        c.hline(vx, vx + 11, 4, cw[3])
    # Crisp 1px bright ceiling cove light rim (y=6) + 1px inner car shadow (y=7)
    c.hline(3, 60, 6, wh[6])
    c.hline(3, 60, 7, cw[2])

    # --- Commuter Train Interior Cream Wall & Twin Panoramic Side Windows (x=2..61, y=8..30) ---
    c.stroke_rect(2, 8, 61, 30, st[1])
    c.fill_rect(3, 8, 60, 29, cr[5])
    c.vline(3, 8, 29, cr[6])
    c.vline(60, 8, 29, cr[3])
    # Center FRP window pillar (x=30..33) with small car-number plate
    c.fill_rect(30, 15, 33, 28, cr[4])
    c.fill_rect(31, 19, 32, 20, bl[3])

    # Twin Wide Commuter Train Side Windows framing bright daytime sky (x=6..28 & x=35..57, y=17..28)
    for wx0, wx1 in ((6, 28), (35, 57)):
        c.stroke_rect(wx0, 17, wx1, 28, st[2])
        # Rounded aluminum window frame corners
        for cx_c, cy_c in ((wx0, 17), (wx1, 17), (wx0, 28), (wx1, 28)):
            c.set(cx_c, cy_c, cr[4])
        # Bright blue daytime sky gradient (y=18..25) + soft distant horizon greenery/town (y=26..27)
        c.fill_rect(wx0 + 1, 18, wx1 - 1, 21, gl[5])
        c.fill_rect(wx0 + 1, 22, wx1 - 1, 25, gl[6])
        # Fluffy white summer clouds drifting across sky
        c.fill_rect(wx0 + 4, 19, wx0 + 9, 20, wh[6])
        c.hline(wx0 + 5, wx0 + 8, 18, wh[6])
        c.fill_rect(wx0 + 14, 20, wx0 + 18, 21, wh[5])
        # Distant sunny green treeline & pale town horizon at bottom of glass
        c.hline(wx0 + 1, wx1 - 1, 26, tl[5])
        c.hline(wx0 + 1, wx1 - 1, 27, gr[4])
        for hx in range(wx0 + 3, wx1 - 2, 5):
            c.set(hx, 26, wh[5])
        # Horizontal aluminum upper drop-sash transom bar across window (y=21)
        c.hline(wx0 + 1, wx1 - 1, 21, st[5])

    # Bottom 3/4 Interior Window Sill Ledge (y=29..30)
    c.hline(3, 60, 29, wh[6])
    c.hline(2, 61, 30, st[2])

    # --- 3/4 Projecting Chrome Overhead Parcel Rack (網棚, x=3..60, y=14..17) ---
    c.hline(4, 59, 14, st[3])   # rear wall rod
    c.hline(4, 59, 15, cw[5])   # 3/4 wire mesh plane
    for rx in range(5, 59, 3):
        c.set(rx, 15, st[4])
    for bx in (5, 19, 31, 44, 58):
        c.vline(bx, 14, 17, st[5])
    c.hline(3, 60, 16, wh[6])   # gleaming front chrome tubular lip
    c.hline(4, 59, 17, st[2])   # rack underside shadow over window top

    # --- Foreground Hanging Paper Nakazuri Advertisements (中吊り広告, y=7..15) ---
    # Suspended from chrome ceiling clamps in front of the upper wall/rack!
    # Poster 1 (Left x=8..27, y=7..15): Vibrant Weekly Magazine / Rail Campaign Nakazuri
    c.fill_rect(10, 7, 25, 7, st[5])  # chrome hanger clamp bar
    c.set(12, 6, st[4])
    c.set(23, 6, st[4])
    c.ground_shadow(9, 9, 28, 16, st[2])
    c.stroke_rect(8, 8, 27, 15, cw[2])
    c.fill_rect(9, 9, 26, 14, wh[6])
    # Bold red & yellow Japanese weekly-magazine headline blocks!
    c.fill_rect(9, 9, 26, 10, rd[4])
    c.hline(10, 18, 9, yw[5])
    c.fill_rect(10, 11, 14, 14, gr[4])   # scenic travel photo inset
    c.set(12, 12, wh[6])
    # Crisp vertical/horizontal headline text bars
    for tx in (16, 18, 20, 22, 24):
        c.vline(tx, 11, 13, ku[0] if tx % 4 == 0 else rd[3])
    c.hline(16, 25, 14, yw[4])

    # Poster 2 (Right x=36..55, y=7..15): Refreshing Seaside / Beverage Nakazuri Poster
    c.fill_rect(38, 7, 53, 7, st[5])  # chrome hanger clamp bar
    c.set(40, 6, st[4])
    c.set(51, 6, st[4])
    c.stroke_rect(36, 8, 55, 15, cw[2])
    c.fill_rect(37, 9, 54, 14, gl[6])
    # Blue wave / sky promo graphic + pink & orange burst badge
    c.fill_rect(37, 9, 44, 14, bl[4])
    c.hline(38, 43, 10, wh[6])
    c.hline(38, 42, 12, yw[5])
    c.fill_rect(46, 10, 49, 13, pk[4])
    c.set(47, 11, wh[6])
    c.fill_rect(51, 10, 53, 13, og[4])
    c.vline(52, 11, 12, wh[6])

    c.save("jp-j15-train-window-ad")


# ==============================================================================
# 6. jp-j15-train-straps-row (4x2 = 64x32, Class A)
#    Overhead commuter train stainless handrail bar hung with a neat rhythmic
#    row of white triangular and circular plastic hanging straps.
# ==============================================================================
def gen_train_straps_row() -> None:
    c = Canvas(64, 32)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    gr, bl = P["green"], P["blue"]

    # --- Class A 6px 3/4 Overhead Train Ceiling AC Plenum & Fluorescent Cove (x=2..61, y=1..8) ---
    c.stroke_rect(2, 1, 61, 8, st[1])
    c.fill_rect(3, 2, 60, 6, cw[4])
    c.hline(3, 58, 2, wh[6])
    c.vline(3, 2, 6, wh[6])
    c.hline(3, 60, 6, cw[3])
    # Longitudinal ceiling air-conditioning louver slots on 3/4 top surface
    for sx in (6, 25, 44):
        c.hline(sx, sx + 12, 4, st[3])
        c.hline(sx, sx + 12, 5, st[4])
    for jx in (21, 42):
        c.vline(jx, 2, 6, cw[2])
    # Crisp 1px glowing fluorescent ceiling diffuser lip (y=7) + 1px under-shadow (y=8)
    c.hline(3, 60, 7, wh[6])
    c.hline(3, 60, 8, st[2])

    # --- Recessed Background Parallel Pipe & 3/4 Depth Ghost Straps (y=9..19) ---
    # Subtle rear-row stainless bar 3px higher/deeper to convey true 3/4 car-aisle depth
    c.hline(5, 58, 10, st[3])
    c.hline(5, 58, 11, st[1])
    for bg_x in (15, 32, 49):
        c.vline(bg_x, 11, 14, st[2])
        c.stroke_rect(bg_x - 2, 15, bg_x + 2, 18, cw[1])
        c.hline(bg_x - 1, bg_x + 1, 15, cw[3])

    # --- Cast-Aluminum Drop Brackets (x=6, 23, 40, 57, y=8..13) ---
    for bx in (6, 23, 40, 57):
        c.vline(bx, 8, 12, st[4])
        c.vline(bx + 1, 8, 12, st[1])
        c.set(bx, 9, wh[6])

    # --- Main Foreground Gleaming Stainless Handrail Pipe (x=2..61, y=12..14) ---
    c.hline(2, 61, 12, st[1])
    c.hline(2, 61, 13, wh[6])   # crisp cylindrical specular highlight
    c.hline(2, 61, 14, st[3])   # cylindrical lower shadow
    c.vline(2, 12, 14, st[0])
    c.vline(61, 12, 14, st[0])

    # --- Neat Rhythmic Row of 6 White Hanging Tsurikawa Straps (つり革) ---
    # Alternating Circular -> Triangular -> Circular -> Triangular -> Circular -> Triangular!
    strap_centers = [9, 18, 27, 36, 45, 54]
    for idx, cx in enumerate(strap_centers):
        # 1) Top strap collar clamp wrapped over stainless pipe (y=12..15)
        c.fill_rect(cx - 1, 12, cx + 1, 15, ku[2])
        c.hline(cx - 1, cx, 13, st[5])  # silver rivet highlight

        # 2) Nylon belt & tiny commuter ad-sleeve collar (y=16..19)
        c.vline(cx, 16, 19, cw[3])
        c.vline(cx + 1, 16, 19, st[2])
        if idx in (1, 4):
            # Authentic JR green/blue miniature ad-wrap sleeve on strap belt
            ad_c = gr[4] if idx == 1 else bl[4]
            c.fill_rect(cx - 1, 16, cx + 1, 18, ad_c)
            c.set(cx, 17, wh[6])

        # 3) Crisp White Molded Plastic Hand Ring (y=20..28, hollow transparent center!)
        is_triangle = (idx % 2 == 1)
        if not is_triangle:
            # --- White Circular Ring (7x7 px true round loop y=21..27, 3x3 hollow center) ---
            c.vline(cx, 19, 20, cw[3])  # slightly longer strap into circle top
            # Top & bottom rounded circle caps (width 3 outer, width 5 inner step)
            c.hline(cx - 1, cx + 1, 20, cw[1])
            c.set(cx - 2, 21, cw[1])
            c.hline(cx - 1, cx + 1, 21, wh[6])
            c.set(cx + 2, 21, cw[1])

            # Middle circular arc walls (y=22..25, outer x = cx-3..cx+3)
            for ry in (22, 25):
                c.set(cx - 3, ry, cw[1])
                c.set(cx - 2, ry, wh[6])
                c.set(cx - 1, ry, cw[3] if ry == 22 else wh[5])
                c.set(cx, ry, TRANSPARENT)
                c.set(cx + 1, ry, cw[3] if ry == 22 else cw[4])
                c.set(cx + 2, ry, cw[4])
                c.set(cx + 3, ry, cw[1])
            for ry in (23, 24):
                c.set(cx - 3, ry, cw[1])
                c.set(cx - 2, ry, wh[6])
                for hx in range(cx - 1, cx + 2):
                    c.set(hx, ry, TRANSPARENT)
                c.set(cx + 2, ry, cw[4])
                c.set(cx + 3, ry, cw[1])

            c.set(cx - 2, 26, cw[1])
            c.hline(cx - 1, cx + 1, 26, cw[4])
            c.set(cx - 1, 26, wh[6])
            c.set(cx + 2, 26, cw[1])
            c.hline(cx - 1, cx + 1, 27, cw[1])
        else:
            # --- White Triangular Ring (9px-wide base △, sharp apex at y=20 -> wide flat bar at y=27..28) ---
            # Sharp apex (y=20: width 1..3)
            c.set(cx, 20, cw[1])
            c.set(cx - 1, 21, cw[1])
            c.set(cx, 21, wh[6])
            c.set(cx + 1, 21, cw[1])

            # Diagonal widening triangle sides (1px step outward every 2 rows!)
            # y=22..23: outer +-2, hollow center 1px
            for ry in (22, 23):
                c.set(cx - 2, ry, cw[1])
                c.set(cx - 1, ry, wh[6])
                c.set(cx, ry, TRANSPARENT)
                c.set(cx + 1, ry, cw[4])
                c.set(cx + 2, ry, cw[1])
            # y=24..25: outer +-3, hollow center 3px
            for ry in (24, 25):
                c.set(cx - 3, ry, cw[1])
                c.set(cx - 2, ry, wh[6])
                for hx in range(cx - 1, cx + 2):
                    c.set(hx, ry, TRANSPARENT)
                c.set(cx + 2, ry, cw[4])
                c.set(cx + 3, ry, cw[1])
            # y=26: outer +-4 corner flare, hollow center 5px!
            c.set(cx - 4, 26, cw[1])
            c.set(cx - 3, 26, wh[6])
            for hx in range(cx - 2, cx + 3):
                c.set(hx, 26, TRANSPARENT)
            c.set(cx + 3, 26, cw[4])
            c.set(cx + 4, 26, cw[1])
            # Wide flat horizontal triangle bottom grip bar (y=27..28, width 9px: cx-4..cx+4)
            c.set(cx - 4, 27, cw[1])
            c.hline(cx - 3, cx + 2, 27, wh[6])
            c.set(cx + 3, 27, cw[4])
            c.set(cx + 4, 27, cw[1])
            c.hline(cx - 3, cx + 3, 28, cw[1])

    c.save("jp-j15-train-straps-row")


# ==============================================================================
# 7. jp-j15-train-gangway (3x3 = 48x48, Class A)
#    Japanese train inter-car stainless sliding bulkhead door with narrow glass
#    window and pleated dark-grey accordion gangway passage.
# ==============================================================================
def gen_train_gangway() -> None:
    c = Canvas(48, 48)
    st, cw, wh, ku, cr = P["steel"], P["coolwhite"], P["white"], P["kuro"], P["cream"]
    gl, bl, yw, asph = P["glass"], P["blue"], P["yellow"], P["asphalt"]

    # Ground shadow
    c.ground_shadow(5, 44, 44, 46, asph[1])

    # --- Outer Pleated Dark-Grey Rubber Accordion Gangway Bellows (貫通幌, x=3..44, y=2..44) ---
    # Class A 7px 3/4 Top Plane (y=2..8): Pleated top accordion folds (y=2..6) + bulkhead header (y=7..8)!
    for py, col in ((2, ku[0]), (3, ku[4]), (4, ku[1]), (5, ku[5]), (6, ku[1])):
        inset = 1 if py in (2, 4, 6) else 0
        c.hline(5 + inset, 42 - inset, py, col)
        c.set(5 + inset, py, ku[0])
        c.set(42 - inset, py, ku[0])

    # Left & Right Pleated Dark-Grey Accordion Bellows Walls (x=3..10 & x=37..44, y=5..43)
    # Notched 3D accordion rib silhouette every 3px!
    for ry in range(5, 44):
        pleat = (ry - 5) % 3
        if pleat == 0:
            # Deep crease notch (1px narrower outer silhouette)
            c.hline(4, 10, ry, ku[1])
            c.set(4, ry, ku[0])
            c.hline(37, 43, ry, ku[1])
            c.set(43, ry, ku[0])
        elif pleat == 1:
            # Lit upper ridge of rubber fold (full outer width x=3..10 and x=37..44)
            c.set(3, ry, ku[0])
            c.hline(4, 9, ry, ku[4])
            c.set(5, ry, ku[5])
            c.set(10, ry, ku[2])

            c.set(37, ry, ku[2])
            c.hline(38, 43, ry, ku[3])
            c.set(39, ry, ku[4])
            c.set(44, ry, ku[0])
        else:
            # Mid-shaded lower half of rubber fold
            c.set(3, ry, ku[0])
            c.hline(4, 10, ry, ku[2])
            c.hline(37, 43, ry, ku[2])
            c.set(44, ry, ku[0])
    c.hline(4, 10, 44, ku[0])
    c.hline(37, 43, 44, ku[0])

    # --- Inner Carbody Bulkhead Frame (妻面壁, x=10..37, y=7..44) ---
    c.stroke_rect(10, 7, 37, 44, st[0])
    # 3/4 Top stainless/cream bulkhead header cap (y=7..8) + 1px bright lip (y=9) + 1px shadow (y=10)
    c.hline(11, 36, 7, cw[5])
    c.hline(11, 36, 8, cw[4])
    c.hline(11, 36, 9, wh[6])
    c.hline(11, 36, 10, st[2])

    # Cream interior bulkhead wall around sliding door (x=11..36, y=11..43)
    c.fill_rect(11, 11, 36, 43, cr[5])
    c.vline(11, 11, 43, cr[6])
    c.vline(36, 11, 43, cr[4])
    # Overhead Car-Number & Non-Smoking Plaques ("4号車", x=19..28, y=11..13)
    c.fill_rect(19, 11, 24, 13, bl[3])
    c.set(20, 12, wh[6])
    c.set(22, 12, wh[5])
    c.fill_rect(26, 11, 28, 13, P["red"][4])
    c.set(27, 12, wh[6])

    # --- Center Brushed-Stainless Inter-Car Sliding Bulkhead Door (貫通扉, x=15..32, y=15..42) ---
    c.stroke_rect(15, 15, 32, 42, st[1])
    # Recessed top sliding door track (y=15..16)
    c.hline(16, 31, 15, ku[1])
    c.hline(16, 31, 16, st[3])

    # Brushed-stainless vertical door sheen (x=16..31, y=17..42)
    for dx in range(16, 32):
        if dx in (16, 17):
            col = cw[5]
        elif dx in (21, 22):
            col = st[6]
        elif dx in (29, 30):
            col = cw[4]
        elif dx == 31:
            col = st[3]
        else:
            col = st[5]
        c.vline(dx, 17, 42, col)

    # Narrow Vertical Tempered-Glass Bulkhead Window (x=20..27, y=18..32)
    c.stroke_rect(20, 18, 27, 32, ku[1])
    for cx_c, cy_c in ((20, 18), (27, 18), (20, 32), (27, 32)):
        c.set(cx_c, cy_c, st[3])
    c.fill_rect(21, 19, 26, 31, gl[3])
    c.hline(21, 26, 19, gl[2])
    # Warm glimpse of next car's ceiling light & diagonal glass highlights
    c.hline(22, 25, 20, cr[6])
    for d in range(5):
        c.set(21 + d, 22 + d, gl[6])
        if 22 + d <= 26:
            c.set(22 + d, 22 + d, wh[6] if d < 2 else gl[5])

    # Recessed Vertical Stainless Door Pull Handle (x=29..30, y=26..31)
    c.fill_rect(29, 26, 30, 31, st[2])
    c.vline(29, 26, 31, ku[1])
    c.vline(30, 27, 30, wh[6])

    # Lower Door Return-Air Louver Grille (x=20..27, y=35..39)
    c.stroke_rect(20, 35, 27, 39, st[3])
    for ly in (36, 38):
        c.hline(21, 26, ly, st[1])

    # --- Hinged Steel Diamond-Plate Crossover Footplate (渡り板, x=13..34, y=43..45) ---
    c.stroke_rect(13, 43, 34, 45, st[0])
    c.hline(14, 33, 43, yw[5])  # yellow step-caution safety edge
    for tx in range(15, 33, 2):
        c.set(tx, 44, st[5])
        c.set(tx + 1, 44, st[3])

    c.save("jp-j15-train-gangway")


# ==============================================================================
# 8. jp-j15-train-box-seat (4x2 = 64x32, Class B)
#    Nostalgic Japanese regional train 4-person facing blue-plush box-seat booth
#    with tiny window sill table and metal bottle opener. NO people.
# ==============================================================================
def gen_train_box_seat() -> None:
    c = Canvas(64, 32)
    bl, nv, gl = P["blue"], P["navy"], P["glass"]
    cr, cd, wd, st, cw, wh, ku = (
        P["cream"], P["cedar"], P["wood"], P["steel"], P["coolwhite"], P["white"], P["kuro"]
    )
    gr, tl, asph = P["green"], P["teal"], P["asphalt"]

    # Ground shadows under left & right facing benches (leaving center legroom aisle clear!)
    c.ground_shadow(4, 28, 25, 30, asph[1])
    c.ground_shadow(39, 28, 61, 30, asph[1])

    # --- Nostalgic JNR Cream Carbody Side Wall & Scenic Regional Window (x=3..60, y=1..25) ---
    c.stroke_rect(3, 1, 60, 25, st[1])
    # 4px 3/4 Top Interior Wall & Luggage Rail Molding (y=2..5)
    c.fill_rect(4, 2, 59, 4, cr[6])
    c.hline(4, 59, 4, cr[4])
    c.hline(4, 59, 5, st[4])
    # Nostalgic JNR warm beige/cream lower wall wainscoting (y=6..24)
    c.fill_rect(4, 6, 59, 24, cr[5])
    c.hline(4, 59, 15, cr[3])
    # Under-window floor heater duct along rear wall base (x=23..40, y=22..25)
    c.fill_rect(23, 22, 40, 24, st[3])
    c.hline(23, 40, 22, st[5])

    # Aluminum-Sash Regional Train Window centered behind booth (x=15..48, y=5..14)
    c.stroke_rect(15, 5, 48, 14, st[2])
    c.stroke_rect(16, 6, 47, 13, st[5])
    # Bright nostalgic countryside sky, distant emerald mountain hills & white clouds
    c.fill_rect(17, 7, 46, 10, gl[6])
    c.fill_rect(22, 8, 28, 9, wh[6])
    c.fill_rect(37, 8, 42, 9, wh[5])
    c.hline(17, 46, 11, tl[4])
    c.hline(17, 46, 12, gr[4])
    # Center vertical & horizontal unit-sash aluminum window mullions (二段上昇窓)
    c.hline(17, 46, 10, st[5])
    c.vline(31, 7, 12, st[4])
    c.vline(32, 7, 12, st[3])

    # --- Tiny Window-Sill Table & Iconic JNR Metal Bottle Opener (x=27..36, y=14..22) ---
    # 1) Protruding 3/4 Tiny Wood-Grain/Cream Half-Oval Window Sill Table (x=27..36, y=14..17)
    c.hline(27, 36, 14, st[1])
    c.fill_rect(27, 15, 36, 16, cd[6])   # 3/4 tabletop surface
    c.hline(28, 35, 15, cr[6])
    c.hline(27, 36, 17, st[5])           # gleaming chrome table edge trim
    c.hline(28, 35, 18, cr[2])           # under-table shadow on cream wall

    # 2) Iconic Nostalgic JNR Metal Bottle Opener (国鉄ボックス席の栓抜き, x=30..33, y=19..22)!
    c.stroke_rect(30, 19, 33, 22, st[1])
    c.fill_rect(31, 19, 32, 22, st[5])
    c.set(31, 19, wh[6])                 # gleaming metal bracket top
    c.hline(31, 32, 21, ku[0])           # dark bottle-cap pry slot!

    # --- Helper for Facing 2-Person JNR Blue-Plush Box Benches (NO people!) ---
    # Left bench (x=4..24) faces RIGHT; Right bench (x=39..59) faces LEFT.
    # Each bench is 2 passengers deep in 3/4 Y-depth (window seat y=14..17 + aisle seat y=18..22),
    # showing a thick 3/4 top backrest bolster, chrome aisle grab loop, broad upward-facing
    # 2-seat plush blue horizontal cushion, and foreground padded aisle armrest + front face!
    def draw_facing_bench(side: str) -> None:
        if side == "L":
            bx0, bx1 = 4, 10    # thick 3/4 backrest block
            sx0, sx1 = 10, 24   # broad 15px jutting 2-person horizontal seat cushion
            grab_x = 8
        else:
            bx0, bx1 = 53, 59
            sx0, sx1 = 39, 53
            grab_x = 54

        # 1) Thick 3/4 Plush Blue Backrest Block (y=7..23) with 5px 3/4 Top Headrest Plane (y=7..11)!
        c.stroke_rect(bx0, 7, bx1, 24, nv[0])
        # Crisp white/silver vinyl headrest cover top plane (y=8..11)
        c.fill_rect(bx0 + 1, 8, bx1 - 1, 11, cw[5])
        c.hline(bx0 + 1, bx1 - 1, 8, wh[6])
        c.hline(bx0 + 1, bx1 - 1, 11, bl[4])
        # Front vertical face of backrest column facing viewer (y=12..23)
        c.fill_rect(bx0 + 1, 12, bx1 - 1, 23, bl[2])
        c.vline(bx0 + 1, 12, 23, bl[3])

        # Iconic JNR Chrome Corner Grab Handle (通路側取っ手) perched on aisle top corner of backrest!
        c.stroke_rect(grab_x, 5, grab_x + 2, 8, st[1])
        c.hline(grab_x, grab_x + 2, 5, wh[6])
        c.set(grab_x + 1, 6, cr[5])  # hollow handle loop

        # Inner cushioned backrest face turned toward booth table (visible 2px inner padding)
        inner_x = bx1 if side == "L" else bx0
        c.vline(inner_x, 9, 16, bl[3] if side == "R" else nv[2])

        # 2) Broad Upward-Facing 3/4 Horizontal 2-Person Blue-Plush Seat Cushion (sx0..sx1, y=14..23)
        c.stroke_rect(sx0, 14, sx1, 23, nv[0])
        # Rear/Window Passenger Cushion Bay (y=15..18)
        c.fill_rect(sx0 + 1, 15, sx1 - 1, 18, bl[3])
        c.hline(sx0 + 1, sx1 - 2, 15, bl[4])
        # Stitched seam dividing Window Seat vs Aisle Seat (y=18)
        c.hline(sx0 + 1, sx1 - 1, 18, nv[2])
        # Foreground/Aisle Passenger Cushion Bay (y=19..22, brighter sky-lit plush blue)
        c.fill_rect(sx0 + 1, 19, sx1 - 1, 22, bl[4])
        c.hline(sx0 + 1, sx1 - 2, 19, bl[5])
        c.hline(sx0 + 2, sx1 - 3, 20, bl[5])

        # 3) Foreground Aisle-Side Padded Wooden/Chrome Armrest & Front Seat Base (y=19..28)
        arm_x0 = sx0 + 1 if side == "L" else sx0 + 2
        arm_x1 = sx1 - 2 if side == "L" else sx1 - 1
        # Warm varnished wood/dark-blue armrest cap (y=20..21) + chrome brackets (y=22..24)
        c.fill_rect(arm_x0, 20, arm_x1, 21, wd[5])
        c.hline(arm_x0, arm_x1, 20, cd[5])
        c.vline(arm_x0, 21, 24, st[5])
        c.vline(arm_x1, 21, 24, st[4])

        # Sturdy dark-steel under-seat pedestal & heater grille (bx0..sx1, y=24..28)
        px0 = min(bx0, sx0)
        px1 = max(bx1, sx1)
        c.stroke_rect(px0, 24, px1, 28, st[0])
        c.fill_rect(px0 + 1, 25, px1 - 1, 27, st[2])
        c.hline(px0 + 1, px1 - 1, 25, st[4])
        c.fill_rect(px0 + 4, 26, px1 - 4, 27, ku[1])

    draw_facing_bench("L")
    draw_facing_bench("R")

    c.save("jp-j15-train-box-seat")


# ==============================================================================
# 9. jp-j15-train-fare-box (2x3 = 32x48, Class A)
#    Rural Japanese one-man local train front boarding fare box, orange numbered
#    boarding-ticket dispenser and digital fare chart.
# ==============================================================================
def gen_train_fare_box() -> None:
    c = Canvas(32, 48)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    og, yw, rd, bl, nv, gr, gl, asph = (
        P["orange"], P["yellow"], P["red"], P["blue"], P["navy"], P["green"], P["glass"], P["asphalt"]
    )

    # Ground shadow under fare box & ticket pole
    c.ground_shadow(4, 44, 29, 46, asph[1])

    # --- Twin Chrome Stanchion Support Poles connecting Overhead Fare Chart to Floor (x=5..6 & x=25..26) ---
    for px in (5, 25):
        c.vline(px, 15, 44, wh[6])
        c.vline(px + 1, 15, 44, st[3])
    # Floor flange under right pole
    c.fill_rect(24, 43, 27, 44, st[4])
    c.hline(24, 27, 44, st[0])

    # --- 1) Overhead Digital One-Man Train Fare Chart (ワンマン運賃表示器, x=2..29, y=2..15) ---
    # Class A 4px 3/4 Dark-Steel Top Case (y=2..5) + 1px front bezel (y=6)
    c.stroke_rect(2, 2, 29, 15, ku[0])
    c.fill_rect(3, 3, 28, 5, st[3])
    c.hline(3, 27, 3, st[5])
    c.hline(3, 28, 6, st[5])

    # Recessed Dark LED Matrix Fare Table Screen (x=3..28, y=7..14)
    c.fill_rect(3, 7, 28, 14, ku[1])
    # Top "ワンマン 次は (Next Stop)" green/blue header & scrolling orange LED text (y=7..8)
    c.fill_rect(3, 7, 10, 8, gr[4])
    for tx in (4, 6, 8):
        c.set(tx, 7, wh[6])
    for tx in (12, 13, 15, 17, 18, 20, 22, 24, 26):
        c.set(tx, 8, og[5])

    # 4-Column Numbered Zone Grid ("1 | 2 | 3 | 4" blue zone cells at y=10, glowing amber fares at y=11..13)
    for col_i, zx in enumerate((4, 10, 16, 22)):
        # Zone number header cell
        c.fill_rect(zx, 10, zx + 4, 10, bl[4])
        c.set(zx + 2, 10, wh[6])
        # Glowing digital amber/yellow yen digits (190, 240, 320, 410...)
        c.set(zx + 1, 12, yw[5])
        c.set(zx + 2, 12, og[4])
        c.set(zx + 3, 12, yw[5])
        c.hline(zx + 1, zx + 3, 13, og[5] if col_i % 2 == 0 else yw[4])

    # --- 2) Stainless-Steel Front Boarding Fare Box (ワンマン運賃箱, x=3..20, y=18..44) ---
    c.stroke_rect(3, 18, 20, 44, st[0])
    # Class A 6px 3/4 Top Hopper & Coin-Converter Deck (y=19..23) + 1px lip (y=24) + 1px shadow (y=25)
    c.fill_rect(4, 19, 19, 23, st[4])
    c.hline(4, 18, 19, cw[5])
    # Clear acrylic coin-inspection hopper chute on left top (x=5..11, y=19..22)
    c.stroke_rect(5, 19, 11, 22, st[2])
    c.fill_rect(6, 20, 10, 21, gl[6])
    c.set(7, 20, wh[6])
    c.set(9, 21, ku[1])  # coin drop slot
    # Red fare drop funnel & blue IC reader pad on right top (x=13..18, y=19..22)
    c.fill_rect(13, 20, 15, 22, rd[4])
    c.set(14, 21, ku[0])
    c.fill_rect(16, 20, 18, 22, bl[4])
    c.set(17, 21, gl[6])

    # Crisp 1px front stainless bevel & eave shadow
    c.hline(4, 19, 24, wh[6])
    c.hline(4, 19, 25, st[1])

    # Brushed-Stainless Front Cabinet Body (x=4..19, y=26..41)
    c.fill_rect(4, 26, 19, 41, st[5])
    c.vline(4, 26, 41, cw[5])
    c.vline(19, 26, 41, st[3])

    # Blue-and-white "運賃・両替 (FARE / CHANGE)" front instruction plaque (x=6..17, y=27..30)
    c.fill_rect(6, 27, 17, 30, wh[6])
    c.hline(6, 17, 27, bl[3])
    for px in (8, 10, 13, 15):
        c.set(px, 29, nv[2])

    # 1000-Yen Banknote Exchange Slot w/ glowing green LED (x=12..17, y=32..34)
    c.fill_rect(12, 32, 17, 34, ku[1])
    c.hline(13, 16, 33, ku[0])
    c.set(12, 32, gr[5])
    # Coin-exchange slot on left (x=6..9, y=32..34)
    c.fill_rect(6, 32, 9, 34, st[3])
    c.set(7, 33, ku[0])

    # Recessed Dark-Metal Change Return Cup (x=6..11, y=36..39)
    c.stroke_rect(6, 36, 11, 39, st[2])
    c.fill_rect(7, 37, 10, 38, ku[1])

    # Heavy bolted dark-steel pedestal base (y=42..43)
    c.fill_rect(4, 42, 19, 43, st[2])
    c.hline(4, 19, 42, st[4])

    # --- 3) Side-Mounted Orange Numbered Boarding-Ticket Dispenser (整理券発行機, x=21..29, y=22..36) ---
    c.stroke_rect(21, 22, 29, 36, og[0])
    # 4px 3/4 Bright Orange Top Cap (y=23..25) + 1px yellow-orange front lip (y=26)
    c.fill_rect(22, 23, 28, 25, og[5])
    c.hline(22, 27, 23, yw[5])
    c.hline(22, 28, 26, yw[5])
    # Vibrant orange vertical front body (y=27..35)
    c.fill_rect(22, 27, 28, 35, og[4])
    c.vline(22, 27, 35, og[5])
    c.vline(28, 27, 35, og[2])
    # Crisp white "整理券 (TICKET)" header badge (x=23..27, y=28..29)
    c.fill_rect(23, 28, 27, 29, wh[6])
    c.set(24, 28, ku[0])
    c.set(26, 28, ku[0])
    # Dark ticket dispense mouth (y=31) with white numbered paper ticket peeking out (y=32..33)!
    c.hline(23, 27, 31, ku[0])
    c.fill_rect(24, 32, 26, 33, wh[6])
    c.set(25, 32, ku[1])  # printed ticket zone number

    c.save("jp-j15-train-fare-box")


# ==============================================================================
# 10. jp-j15-train-floor-st (4x2 = 64x32, Class C)
#     Walkable ground decal of a clean speckled grey-and-cream Japanese commuter
#     train interior non-slip linoleum floor strip with yellow door threshold.
# ==============================================================================
def gen_train_floor_st() -> None:
    c = Canvas(64, 32)
    cn, ln, cr, cw = P["concrete"], P["lane"], P["cream"], P["coolwhite"]
    st, yw, og = P["steel"], P["yellow"], P["orange"]

    # Horizontally tileable x=0..63 walkable train interior floor strip (y=1..30; y=0 & y=31 transparent)
    # 1) Top brushed-stainless under-seat kick molding strip (y=1..2)
    c.hline(0, 63, 1, st[3])
    c.hline(0, 63, 2, st[5])

    # 2) Upper Warm-Cream Side-Seat Border Linoleum Zone (y=3..8) — gentle low-contrast floor tones!
    c.fill_rect(0, 3, 63, 8, cr[5])
    c.hline(0, 63, 3, cr[4])
    for py in range(4, 8):
        for px in range(0, 64):
            h = (px * 7 + py * 13) % 19
            if h == 0:
                c.set(px, py, cr[6])
            elif h == 5:
                c.set(px, py, cn[5])
            elif h == 11:
                c.set(px, py, cr[4])

    # Clean stainless inlaid floor seam strip separating seat zone & center aisle (y=9)
    c.hline(0, 63, 9, cn[4])

    # 3) Center Speckled Grey-and-Cream Non-Slip Commuter Aisle Linoleum (y=10..23)
    # Strictly calm, low-contrast terrazzo speckles (concrete[3..5] + lane[3..5] + cream[5]) so characters pop!
    c.fill_rect(0, 10, 63, 23, ln[3])
    for py in range(10, 24):
        for px in range(0, 64):
            h = (px * 11 + py * 17 + (px ^ py)) % 23
            if h in (0, 1):
                c.set(px, py, cn[5])   # warm cream-grey terrazzo fleck
            elif h == 4:
                c.set(px, py, cr[5])   # soft cream speckle
            elif h in (8, 9):
                c.set(px, py, ln[4])
            elif h == 14:
                c.set(px, py, ln[2])   # subtle darker grey non-slip granule
            elif h == 19:
                c.set(px, py, cw[3])

    # Authentic Flush Aluminum Underfloor Motor-Inspection Hatch Seam (点検蓋, x=22..41, y=12..21)
    c.stroke_rect(22, 12, 41, 21, ln[1])
    c.hline(23, 40, 13, ln[5])
    # Two flush recessed ring-latch pockets inside the inspection hatch
    for lx in (25, 37):
        c.fill_rect(lx, 16, lx + 1, 17, ln[1])
        c.set(lx, 16, st[5])

    # Vertical floor-sheet weld seams at x=16 and x=48
    for wx in (16, 48):
        c.vline(wx, 10, 23, ln[2])

    # 4) Lower Yellow Non-Slip Doorway Threshold & Grooved Stainless Sill (y=24..30)
    # Left & Right interior wall kick-base trim flanking the doorway (x=0..11 and x=52..63)
    for kx0, kx1 in ((0, 11), (52, 63)):
        c.fill_rect(kx0, 24, kx1, 26, cr[5])
        c.hline(kx0, kx1, 24, cn[4])
        c.hline(kx0, kx1, 27, st[5])
        c.fill_rect(kx0, 28, kx1, 29, st[4])
        c.hline(kx0, kx1, 30, st[2])

    # Center 40px Commuter Doorway Yellow Ribbed Safety Threshold Mat (黄色い出入口滑り止め, x=12..51, y=24..30)
    c.stroke_rect(12, 24, 51, 30, st[2])
    c.fill_rect(13, 25, 50, 28, yw[4])
    c.hline(13, 50, 25, yw[5])
    # Anti-slip horizontal & vertical safety tread grooves across yellow threshold
    for gx in range(14, 50, 3):
        c.set(gx, 26, og[3])
        c.set(gx + 1, 26, yw[5])
        c.set(gx, 28, og[3])
    c.hline(13, 50, 27, yw[5])
    # Center door-leaf seam notch
    c.vline(31, 25, 29, st[3])
    c.vline(32, 25, 29, yw[3])
    # Gleaming grooved stainless sliding-door bottom track sill (y=29..30)
    c.hline(13, 50, 29, st[5])
    c.hline(12, 51, 30, st[2])

    c.save("jp-j15-train-floor-st")


# ==============================================================================
# QA 4x Sheet Builder (with 1x corner thumbnails & labels)
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j15-train-long-seat", 4, 2, "B"),
    ("jp-j15-train-prior-seat", 3, 2, "B"),
    ("jp-j15-train-door-pair", 4, 3, "A"),
    ("jp-j15-train-cab-desk", 4, 3, "A"),
    ("jp-j15-train-window-ad", 4, 2, "A"),
    ("jp-j15-train-straps-row", 4, 2, "A"),
    ("jp-j15-train-gangway", 3, 3, "A"),
    ("jp-j15-train-box-seat", 4, 2, "B"),
    ("jp-j15-train-fare-box", 2, 3, "A"),
    ("jp-j15-train-floor-st", 4, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 312
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J15 Train Station Interior - Batch j15_b04 Commuter Train Car Interior, Seats, Straps & Cab (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (216 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j15-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_train_long_seat()
    gen_train_prior_seat()
    gen_train_door_pair()
    gen_train_cab_desk()
    gen_train_window_ad()
    gen_train_straps_row()
    gen_train_gangway()
    gen_train_box_seat()
    gen_train_fare_box()
    gen_train_floor_st()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
