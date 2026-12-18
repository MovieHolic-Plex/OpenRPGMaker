#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J15 Train Station Interior — Batch j15_b02
(도심 승강장·스크린도어·벤치·매점 10종)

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


def _draw_screen_door_housing(c: Canvas, x0: int, x1: int, side: str, door_open: bool) -> None:
    """Shared JR-style waist-high stainless platform screen door fixed pocket cabinet (Class B 5px top)."""
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    gr, yw, og, rd = P["green"], P["yellow"], P["orange"], P["red"]

    # Outer outline
    c.stroke_rect(x0, 4, x1, 28, st[0])
    # 5px 3/4 brushed silver top plane (y=5..8) + 1px bright front bevel (y=9) + 1px under-shadow (y=10)
    c.fill_rect(x0 + 1, 5, x1 - 1, 8, st[5])
    c.hline(x0 + 1, x1 - 2, 5, cw[5])
    c.hline(x0 + 1, x1 - 1, 8, st[4])
    # Top sensor pod & status lamp near inner doorway edge
    lamp_x = (x1 - 3) if side == "L" else (x0 + 2)
    c.fill_rect(lamp_x, 5, lamp_x + 1, 7, ku[1])
    c.set(lamp_x, 6, og[4] if door_open else gr[5])
    c.set(lamp_x + 1, 6, yw[5] if door_open else gr[4])
    # Panel seam on top cap
    mid_x = (x0 + x1) // 2
    c.vline(mid_x, 5, 8, st[3])

    # Crisp 1px front rim & eave shadow
    c.hline(x0 + 1, x1 - 1, 9, wh[6])
    c.hline(x0 + 1, x1 - 1, 10, st[2])

    # Front brushed stainless panel body (y=11..25)
    c.fill_rect(x0 + 1, 11, x1 - 1, 25, cw[4])
    if side == "L":
        c.vline(x0 + 1, 11, 25, wh[6])
        c.vline(x1 - 1, 11, 25, st[3])
    else:
        c.vline(x0 + 1, 11, 25, cw[5])
        c.vline(x1 - 1, 11, 25, st[2])

    # Signature JR Yamanote green horizontal line stripe (y=15..17)
    c.hline(x0 + 1, x1 - 1, 15, gr[5])
    c.hline(x0 + 1, x1 - 1, 16, gr[4])
    c.hline(x0 + 1, x1 - 1, 17, gr[2])

    # Car/Door number badge on left cabinet, emergency manual lever recess on right cabinet
    if side == "L":
        c.fill_rect(x0 + 3, 12, x0 + 7, 14, ku[1])
        c.set(x0 + 4, 13, wh[6])
        c.set(x0 + 6, 13, gr[5])
    else:
        c.fill_rect(x1 - 7, 12, x1 - 4, 14, ku[1])
        c.hline(x1 - 6, x1 - 5, 13, rd[4])

    # Lower yellow-and-dark caution warning band (y=23..24)
    for sx in range(x0 + 1, x1):
        is_yw = ((sx - x0) % 4) < 2
        c.set(sx, 23, yw[5] if is_yw else ku[1])
        c.set(sx, 24, yw[4] if is_yw else ku[0])

    # Heavy dark-steel kickplate & bolted platform threshold base (y=26..27)
    c.fill_rect(x0 + 1, 26, x1 - 1, 27, st[2])
    c.hline(x0 + 1, x1 - 1, 26, st[4])
    for bx in (x0 + 2, x1 - 2):
        c.set(bx, 27, st[5])


# ==============================================================================
# 1. jp-j15-platform-door-cl (4x2 = 64x32, Class B)
#    Modern waist-high silver-and-glass Japanese commuter platform safety
#    screen doors closed with green line stripe and yellow warning bands.
# ==============================================================================
def gen_platform_door_cl() -> None:
    c = Canvas(64, 32)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    gl, gr, yw, asph = P["glass"], P["green"], P["yellow"], P["asphalt"]

    # Ground shadow along platform floor
    c.ground_shadow(3, 28, 62, 30, asph[1])

    # Continuous threshold guide track across center doorway (x=15..48, y=27..28)
    c.hline(15, 48, 27, st[3])
    c.hline(15, 48, 28, st[0])

    # Left & Right fixed pocket cabinets (x=1..15 and x=48..62)
    _draw_screen_door_housing(c, 1, 15, "L", door_open=False)
    _draw_screen_door_housing(c, 48, 62, "R", door_open=False)

    # Twin closed sliding tempered-glass doors (Left leaf x=16..31, Right leaf x=32..47, y=6..27)
    # Class B physical step-down: slim 2px rounded dark/silver door top rail (y=6..8) below y=4 cabinet top
    for leaf, (lx0, lx1) in enumerate(((16, 30), (33, 47))):
        # Slim top door rail (y=6..8)
        c.hline(lx0, lx1, 6, ku[0])
        c.hline(lx0, lx1, 7, st[5])
        c.hline(lx0, lx1, 8, st[2])

        # Upper tempered glass window pane (y=9..14)
        c.fill_rect(lx0, 9, lx1, 14, gl[4])
        c.hline(lx0, lx1, 9, gl[2])
        c.vline(lx0, 9, 14, st[4])
        c.vline(lx1, 9, 14, st[3])
        # Diagonal glass reflection highlights
        for d in range(5):
            c.set(lx0 + 3 + d, 10 + (d // 2), gl[6])
            c.set(lx0 + 4 + d, 10 + (d // 2), wh[6] if d < 2 else gl[5])
            c.set(lx0 + 8 + d, 11 + (d // 2), gl[5])

        # Continuous JR green line belt across glass doors (y=15..17)
        c.hline(lx0, lx1, 15, gr[5])
        c.hline(lx0, lx1, 16, gr[4])
        c.hline(lx0, lx1, 17, gr[3])
        # Boarding arrow decal on green belt
        ax = lx0 + 7
        c.set(ax, 15, wh[6])
        c.hline(ax - 1, ax + 1, 16, wh[6])

        # Lower tempered glass pane (y=18..22)
        c.fill_rect(lx0, 18, lx1, 22, gl[3])
        c.hline(lx0, lx1, 18, gl[2])
        c.vline(lx0, 18, 22, st[4])
        c.vline(lx1, 18, 22, st[3])
        c.set(lx0 + 5, 19, gl[5])
        c.set(lx0 + 6, 20, gl[5])

        # Yellow caution stripe & brushed silver bottom door rail (y=23..26)
        c.hline(lx0, lx1, 23, yw[5])
        c.hline(lx0, lx1, 24, st[5])
        c.hline(lx0, lx1, 25, st[3])
        c.hline(lx0, lx1, 26, st[1])

    # Center twin rubber meeting cushions where the two sliding doors seal shut (x=31..32, y=6..27)
    c.vline(31, 6, 27, ku[1])
    c.vline(32, 6, 27, ku[0])
    # Yellow pinch-warning vertical tape beside center rubber edge
    c.vline(30, 9, 23, yw[4])
    c.vline(33, 9, 23, yw[4])

    c.save("jp-j15-platform-door-cl")


# ==============================================================================
# 2. jp-j15-plat-door-arch (4x2 = 64x32, Class B)
#    Modern waist-high silver-and-glass Japanese commuter platform safety
#    screen doors slid wide open for train boarding. Open walkthrough, NO people.
# ==============================================================================
def gen_plat_door_arch() -> None:
    c = Canvas(64, 32)
    st, ku, gl = P["steel"], P["kuro"], P["glass"]
    gr, yw, wh, asph = P["green"], P["yellow"], P["white"], P["asphalt"]

    # Ground shadows ONLY under left & right pocket cabinets (center x=20..43 stays completely open walkthrough!)
    c.ground_shadow(3, 28, 20, 30, asph[1])
    c.ground_shadow(44, 28, 62, 30, asph[1])

    # Left & Right fixed pocket cabinets (x=1..15 and x=48..62) with amber open-door status lights
    _draw_screen_door_housing(c, 1, 15, "L", door_open=True)
    _draw_screen_door_housing(c, 48, 62, "R", door_open=True)

    # Retracted sliding door edges peeking 4px out of the left & right pockets
    # Left retracted door leaf tip (x=16..19, y=6..27)
    c.hline(16, 18, 6, ku[0])
    c.hline(16, 18, 7, st[5])
    c.hline(16, 18, 8, st[2])
    c.fill_rect(16, 9, 17, 14, gl[5])
    c.set(17, 11, wh[6])
    c.hline(16, 18, 15, gr[5])
    c.hline(16, 18, 16, gr[4])
    c.hline(16, 18, 17, gr[3])
    c.fill_rect(16, 18, 17, 22, gl[3])
    c.hline(16, 18, 23, yw[5])
    c.fill_rect(16, 24, 18, 26, st[4])
    c.hline(16, 19, 27, st[1])
    # Yellow vertical anti-pinch strip & dark rubber nose on left door edge (x=18..19)
    c.vline(18, 8, 23, yw[4])
    c.vline(19, 6, 27, ku[0])

    # Right retracted door leaf tip (x=44..47, y=6..27)
    c.hline(45, 47, 6, ku[0])
    c.hline(45, 47, 7, st[5])
    c.hline(45, 47, 8, st[2])
    c.fill_rect(46, 9, 47, 14, gl[5])
    c.set(46, 11, wh[6])
    c.hline(45, 47, 15, gr[5])
    c.hline(45, 47, 16, gr[4])
    c.hline(45, 47, 17, gr[3])
    c.fill_rect(46, 18, 47, 22, gl[3])
    c.hline(45, 47, 23, yw[5])
    c.fill_rect(45, 24, 47, 26, st[3])
    c.hline(44, 47, 27, st[1])
    # Yellow vertical anti-pinch strip & dark rubber nose on right door edge (x=44..45)
    c.vline(45, 8, 23, yw[4])
    c.vline(44, 6, 27, ku[0])

    # Center x=20..43 (24px wide!) is completely clear open walkthrough for train boarding!
    c.save("jp-j15-plat-door-arch")


# ==============================================================================
# 3. jp-j15-plat-name-hang (4x2 = 64x32, Class A)
#    Classic white-and-green horizontal hanging Japanese railway platform
#    station-name signboard with previous and next station arrows.
# ==============================================================================
def gen_plat_name_hang() -> None:
    c = Canvas(64, 32)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    gr, yw, bl = P["green"], P["yellow"], P["blue"]

    # Twin ceiling suspension hanger brackets & rods (x=12..15 and x=48..51, y=0..5)
    for hx in (12, 48):
        # Ceiling mounting flange
        c.fill_rect(hx - 1, 0, hx + 4, 1, st[3])
        c.hline(hx - 1, hx + 3, 0, st[5])
        c.vline(hx - 1, 0, 1, st[0])
        c.vline(hx + 4, 0, 1, st[0])
        # Steel suspension strut
        c.vline(hx, 2, 5, st[1])
        c.vline(hx + 1, 2, 5, st[5])
        c.vline(hx + 2, 2, 5, st[3])
        c.vline(hx + 3, 2, 5, st[0])

    # Main illuminated hanging lightbox housing (x=2..61, y=5..29) - Class A 5px top plane
    c.stroke_rect(2, 5, 61, 29, ku[0])
    # 3/4 Dark-metallic lightbox roof plane (y=6..9) + 1px front bezel lip (y=10) + inner shadow (y=11)
    c.fill_rect(3, 6, 60, 9, st[3])
    c.hline(3, 58, 6, st[5])
    c.vline(3, 6, 9, st[5])
    # Structural roof seams & hanger bolt plates on top surface
    for sx in (13, 24, 39, 50):
        c.vline(sx, 6, 9, st[2])
    c.fill_rect(12, 6, 15, 8, st[4])
    c.fill_rect(48, 6, 51, 8, st[4])
    # Front aluminum bezel lip & shadow
    c.hline(3, 60, 10, st[6])
    c.hline(3, 60, 11, cw[2])

    # Illuminated white backlit signboard face (x=3..60, y=12..27)
    c.fill_rect(3, 12, 60, 27, wh[6])
    c.vline(3, 12, 27, cw[4])
    c.vline(60, 12, 27, cw[3])
    c.hline(3, 60, 28, st[4])  # bottom aluminum frame bar

    # JR Station Numbering Square Badge ("JY 15" green-rimmed icon at x=16..20, y=13..17)
    c.stroke_rect(16, 13, 20, 17, gr[3])
    c.fill_rect(17, 14, 19, 16, wh[6])
    c.hline(17, 19, 14, gr[4])
    c.set(18, 15, ku[0])

    # Crisp 2-Kanji Japanese Station Name in bold dark ink (center x=23..39, y=12..18)
    # Kanji 1 (x=23..29, y=12..18 — "新" / "桜" inspired structured kanji strokes)
    k1 = [
        "0010010",
        "1111011",
        "0101010",
        "1111111",
        "0010010",
        "0111010",
        "1010010",
    ]
    # Kanji 2 (x=32..38, y=12..18 — "宿" / "橋" inspired structured kanji strokes)
    k2 = [
        "0001000",
        "1111111",
        "1001001",
        "0101110",
        "0101010",
        "0101110",
        "0101010",
    ]
    for dy, row in enumerate(k1):
        for dx, ch in enumerate(row):
            if ch == "1":
                c.set(23 + dx, 12 + dy, ku[0])
    for dy, row in enumerate(k2):
        for dx, ch in enumerate(row):
            if ch == "1":
                c.set(32 + dx, 12 + dy, ku[0])

    # Small hiragana & romaji sub-caption right of kanji / below (x=41..51, y=15..18)
    for px in (41, 42, 44, 46, 47, 49, 51):
        c.set(px, 15, ku[2])
    for px in (25, 27, 29, 31, 33, 35, 37):
        c.set(px, 20, ku[3])

    # Signature JR East horizontal Green Line Band across lower face (y=21..23)
    # Extends into previous-station left arrow (◀ at x=5..8) and next-station right arrow (▶ at x=55..58)!
    c.fill_rect(8, 21, 55, 23, gr[4])
    c.hline(9, 54, 21, gr[5])
    c.hline(9, 54, 23, gr[3])

    # Left Previous-Station Arrowhead (◀ at x=5..8, y=20..24)
    c.set(5, 22, gr[4])
    c.vline(6, 21, 23, gr[4])
    c.vline(7, 20, 24, gr[3])
    c.set(7, 20, gr[5])
    c.vline(8, 20, 24, gr[4])

    # Right Next-Station Arrowhead (▶ at x=55..58, y=20..24)
    c.vline(55, 20, 24, gr[4])
    c.vline(56, 20, 24, gr[3])
    c.set(56, 20, gr[5])
    c.vline(57, 21, 23, gr[4])
    c.set(58, 22, gr[4])

    # Center white/yellow current-station node marker on the green band (x=29..34, y=21..23)
    c.fill_rect(29, 21, 34, 23, wh[6])
    c.fill_rect(30, 22, 33, 22, yw[4])

    # Previous station name (left bottom x=6..18, y=25..26) & Next station name (right bottom x=45..57, y=25..26)
    for px in (7, 8, 10, 11, 13, 15, 16):
        c.set(px, 25, ku[1])
        if px % 2 == 1:
            c.set(px, 26, ku[3])
    for px in (46, 48, 49, 51, 53, 54, 56):
        c.set(px, 25, ku[1])
        if px % 2 == 0:
            c.set(px, 26, ku[3])

    # Center city-zone badge ("山" / "[区]" tiny blue square at x=30..33, y=25..26)
    c.fill_rect(30, 25, 33, 26, bl[3])
    c.set(31, 25, wh[6])
    c.set(32, 26, wh[5])

    c.save("jp-j15-plat-name-hang")


# ==============================================================================
# 4. jp-j15-plat-bench-mod (4x2 = 64x32, Class B)
#    Modern Japanese commuter platform 4-seat contoured blue-and-grey
#    fiberglass bench bolted on silver legs. NO people.
# ==============================================================================
def gen_plat_bench_mod() -> None:
    c = Canvas(64, 32)
    bl, nv, gl = P["blue"], P["navy"], P["glass"]
    st, cw, wh, ku, asph = P["steel"], P["coolwhite"], P["white"], P["kuro"], P["asphalt"]

    # Ground contact shadow underneath bench
    c.ground_shadow(5, 26, 61, 30, asph[1])

    # Rear set-back steel support feet for 3/4 depth (darker, higher y=20..25)
    for rx in (12, 32, 52):
        c.fill_rect(rx, 21, rx + 2, 25, st[1])
        c.hline(rx - 1, rx + 3, 25, st[0])

    # Continuous heavy brushed-steel under-seat support beam (x=5..58, y=21..23)
    c.fill_rect(5, 21, 58, 23, st[3])
    c.hline(5, 58, 21, st[1])
    c.hline(5, 58, 22, st[5])
    c.hline(5, 58, 23, st[0])

    # Three sturdy bolted silver foreground legs (x=9..12, x=30..33, x=51..54, y=22..28)
    for lx in (9, 30, 51):
        c.vline(lx, 22, 28, st[0])
        c.vline(lx + 1, 22, 27, st[5])
        c.vline(lx + 2, 22, 27, st[3])
        c.vline(lx + 3, 22, 28, st[0])
        # Bolted floor flange plate
        c.fill_rect(lx - 1, 27, lx + 4, 28, st[4])
        c.hline(lx - 1, lx + 4, 28, st[1])
        c.set(lx - 1, 27, st[6])
        c.set(lx + 4, 27, st[2])

    # Four individual contoured blue-and-grey fiberglass bucket seats:
    # s0: x=5..16, s1: x=19..30, s2: x=33..44, s3: x=47..58
    seat_xs = [5, 19, 33, 47]
    for sx0 in seat_xs:
        sx1 = sx0 + 11
        # --- Moulded Vertical Backrest Shell (y=6..13, inset x=sx0+1..sx1-1 for L-profile 3/4 depth) ---
        c.hline(sx0 + 2, sx1 - 2, 6, nv[0])
        c.vline(sx0 + 1, 7, 13, nv[0])
        c.vline(sx1 - 1, 7, 13, nv[0])

        # Light-grey fiberglass outer backrest rim (y=7 and side borders)
        c.hline(sx0 + 2, sx1 - 2, 7, cw[4])
        c.vline(sx0 + 2, 8, 13, cw[3])
        c.vline(sx1 - 2, 8, 13, cw[2])

        # Vertical blue backrest cushion (shaded bl[2..3] so upward-facing seat pan pops brighter)
        c.fill_rect(sx0 + 3, 8, sx1 - 3, 12, bl[2])
        c.hline(sx0 + 3, sx1 - 4, 8, bl[3])
        c.vline(sx0 + 3, 8, 12, bl[3])
        c.hline(sx0 + 2, sx1 - 2, 13, nv[1])  # deep L-crease where vertical backrest meets seat pan

        # --- Class B 6px Jutting Horizontal 3/4 Seat Pan (x=sx0..sx1, y=14..19) + 1px Lip (y=20) ---
        c.vline(sx0, 15, 20, nv[0])
        c.vline(sx1, 15, 20, nv[0])
        c.set(sx0 + 1, 14, nv[0])
        c.set(sx1 - 1, 14, nv[0])
        # Grey fiberglass outer seat cradle borders
        c.vline(sx0 + 1, 15, 19, cw[5])
        c.vline(sx1 - 1, 15, 19, cw[3])
        # Upward-facing 3/4 horizontal blue seat top plane (brighter bl[4..5] catching top-left sky light)
        c.fill_rect(sx0 + 2, 14, sx1 - 2, 19, bl[4])
        c.hline(sx0 + 2, sx1 - 3, 15, bl[5])
        c.hline(sx0 + 2, sx0 + 6, 16, bl[5])
        # Subtle contoured seat scoop & tiny center drainage dot
        c.hline(sx0 + 3, sx1 - 3, 18, bl[3])
        c.set(sx0 + 5, 17, bl[2])
        c.set(sx0 + 6, 17, bl[2])
        # Crisp 1px bright front contoured seat lip (y=20) above dark under-seat beam (y=21)
        c.hline(sx0 + 1, sx1 - 1, 20, cw[5])
        c.hline(sx0 + 2, sx1 - 2, 20, gl[6])

    # Five curved brushed-silver anti-sleep armrests dividing the 4 seats (x=3..4, 17..18, 31..32, 45..46, 59..60)
    arm_xs = [3, 17, 31, 45, 59]
    for ax in arm_xs:
        # Curved top handrail bar (y=13..16) + vertical post into beam (y=17..21)
        c.hline(ax, ax + 1, 13, st[0])
        c.hline(ax, ax + 1, 14, st[6])
        c.hline(ax, ax + 1, 15, st[4])
        c.vline(ax, 14, 21, st[5])
        c.vline(ax + 1, 14, 21, st[2])
        c.hline(ax, ax + 1, 21, st[0])

    c.save("jp-j15-plat-bench-mod")


# ==============================================================================
# 5. jp-j15-plat-kiosk-news (4x3 = 64x48, Class A)
#    Unmanned compact bright Japanese train-platform KIOSK newsstand displaying
#    folded newspapers, bottled tea, mints and snack packs. NO people.
# ==============================================================================
def gen_plat_kiosk_news() -> None:
    c = Canvas(64, 48)
    bl, nv, gl, tl = P["blue"], P["navy"], P["glass"], P["teal"]
    rd, og, yw, gr = P["red"], P["orange"], P["yellow"], P["green"]
    wh, cw, st, ku = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    cr, wd, asph = P["cream"], P["wood"], P["asphalt"]

    # Ground shadow (bottom-right)
    c.ground_shadow(5, 42, 62, 46, asph[1])
    c.ground_shadow(60, 38, 62, 43, asph[1])

    # --- Class A 7px Roof Slab & Compact Rooftop Vent Unit (x=2..60, y=2..10) ---
    c.stroke_rect(2, 2, 60, 10, nv[0])
    c.fill_rect(3, 3, 59, 8, cw[4])
    c.hline(3, 55, 3, wh[6])
    c.vline(3, 3, 8, wh[6])
    c.hline(3, 59, 8, cw[3])
    # Recessed roof gravel/seam panel + compact AC condenser fan unit on right roof
    c.stroke_rect(6, 4, 34, 7, cw[2])
    c.fill_rect(7, 5, 33, 6, cw[3])
    c.stroke_rect(38, 3, 53, 7, st[1])
    c.fill_rect(39, 4, 52, 6, st[4])
    c.hline(39, 51, 4, st[5])
    # Fan grille circles on rooftop AC unit
    c.fill_rect(41, 5, 44, 6, ku[1])
    c.fill_rect(47, 5, 50, 6, st[2])

    # Crisp 1px front roof overhang lip (y=9) + 1px deep eave shadow (y=10)
    c.hline(3, 59, 9, wh[6])
    c.hline(3, 59, 10, nv[0])

    # --- Bright Illuminated "KIOSK" Fascia Header (x=3..59, y=11..17) ---
    c.vline(3, 11, 44, nv[0])
    c.vline(59, 11, 44, nv[0])
    c.fill_rect(4, 11, 58, 17, bl[3])
    c.hline(4, 58, 11, bl[4])
    c.hline(4, 58, 17, nv[1])
    # Left crimson-red Kiosk emblem block (x=5..13, y=12..16)
    c.fill_rect(5, 12, 13, 16, rd[3])
    c.hline(5, 13, 12, rd[5])
    c.fill_rect(7, 13, 11, 15, wh[6])
    c.fill_rect(8, 14, 10, 14, rd[4])
    # Crisp 3x5 pixel letters "K I O S K" (x=17..37, y=12..16) in bright white + 1px shadow
    kiosk_glyphs = [
        (17, ["101", "110", "101"]),  # K
        (22, ["111", "010", "111"]),  # I
        (27, ["111", "101", "111"]),  # O
        (32, ["011", "010", "110"]),  # S
        (37, ["101", "110", "101"]),  # K
    ]
    # Expand to 5px tall crisp glyphs:
    kiosk_5 = {
        "K": ["101", "101", "110", "101", "101"],
        "I": ["111", "010", "010", "010", "111"],
        "O": ["111", "101", "101", "101", "111"],
        "S": ["111", "100", "111", "001", "111"],
    }
    for gx, ch in ((17, "K"), (21, "I"), (25, "O"), (29, "S"), (33, "K")):
        for dy, row in enumerate(kiosk_5[ch]):
            for dx, bit in enumerate(row):
                if bit == "1":
                    c.set(gx + dx + 1, 12 + dy, nv[0])
                    c.set(gx + dx, 12 + dy, wh[6])
    # Right green IC-card accepted badge on fascia (x=45..56, y=12..16)
    c.fill_rect(45, 12, 56, 16, gr[4])
    c.hline(45, 56, 12, gr[5])
    for px in (47, 48, 50, 52, 53, 54):
        c.set(px, 14, wh[6])

    # --- Left/Center Unmanned Open Service Window & Snack Shelves (x=4..42, y=18..28) ---
    # Warmly lit unmanned interior (ZERO people!)
    c.fill_rect(5, 18, 41, 28, cr[3])
    c.hline(5, 41, 18, yw[5])  # warm LED ceiling strip light
    c.hline(5, 41, 19, cr[5])
    c.vline(4, 18, 28, cw[4])  # left steel pillar
    c.vline(42, 18, 28, st[3])  # center divider pillar

    # Back wall snack & mint shelves (2 rows: y=20..23 and y=24..27)
    c.hline(6, 33, 23, st[2])
    c.hline(6, 33, 27, st[2])
    # Top shelf colorful potato chip & cracker packs (red, yellow, green, orange, pink)
    snack_packs_top = [
        (7, rd[4], yw[5]),
        (11, yw[4], rd[4]),
        (15, gr[4], wh[6]),
        (19, og[4], wh[6]),
        (23, P["pink"][4], wh[6]),
        (27, bl[4], yw[5]),
        (31, tl[4], wh[6]),
    ]
    for sx, pc1, pc2 in snack_packs_top:
        c.fill_rect(sx, 20, sx + 2, 22, pc1)
        c.set(sx + 1, 21, pc2)
    # Second shelf mint tins, gum strips & chocolate boxes
    snack_packs_bot = [
        (7, gl[5], wh[6]),
        (10, wh[6], bl[4]),
        (13, gr[5], wh[6]),
        (17, rd[3], yw[5]),
        (21, wd[4], yw[4]),
        (25, og[5], rd[3]),
        (29, yw[5], ku[1]),
    ]
    for sx, pc1, pc2 in snack_packs_bot:
        c.fill_rect(sx, 24, sx + 2, 26, pc1)
        c.set(sx + 1, 25, pc2)

    # Unmanned Self-Checkout IC Touch Register on right side of counter bay (x=35..40, y=20..28)
    c.stroke_rect(35, 20, 40, 28, ku[0])
    c.fill_rect(36, 21, 39, 24, gl[5])  # glowing touch display
    c.hline(36, 38, 21, wh[6])
    c.fill_rect(36, 25, 39, 27, st[4])
    c.fill_rect(37, 26, 38, 26, gr[5])  # glowing green IC tap pad

    # --- Front Waist-High Display Counter & Angled Newspaper Racks (x=3..42, y=28..44) ---
    # Class A/B 4px 3/4 Countertop surface (y=28..31) + 1px front lip (y=32)
    c.stroke_rect(3, 28, 42, 44, nv[0])
    c.fill_rect(4, 29, 41, 31, cw[5])
    c.hline(4, 41, 32, wh[6])
    # Stacks of folded newspapers & mint trays lying flat on 3/4 countertop
    # Stack 1 (x=6..13, y=28..31) - morning broadsheet
    c.fill_rect(6, 28, 13, 31, wh[6])
    c.hline(6, 13, 28, cw[3])
    c.hline(7, 12, 29, bl[4])
    c.hline(7, 11, 30, ku[3])
    # Stack 2 (x=15..22, y=28..31) - sports newspaper w/ red headline
    c.fill_rect(15, 28, 22, 31, wh[5])
    c.hline(16, 21, 29, rd[4])
    c.hline(16, 20, 30, ku[3])
    # Candy & breath-mint counter tray (x=25..33, y=29..31)
    c.fill_rect(25, 29, 33, 31, bl[2])
    for mx, mc in ((26, wh[6]), (28, tl[5]), (30, P["pink"][4]), (32, yw[5])):
        c.vline(mx, 29, 30, mc)

    # Front Sloping 2-Tier Newspaper & Weekly Magazine Waterfall Rack (x=4..41, y=33..42)
    c.fill_rect(4, 33, 41, 43, bl[3])
    # Tier 1 newspapers (y=34..37) + chrome retainer bar (y=37)
    papers_t1 = [
        (6, wh[6], rd[4]),
        (13, wh[5], bl[4]),
        (20, wh[6], gr[4]),
        (27, cr[6], rd[3]),
        (34, wh[6], og[4]),
    ]
    for px0, bg_c, head_c in papers_t1:
        c.fill_rect(px0, 34, px0 + 5, 37, bg_c)
        c.hline(px0, px0 + 5, 34, head_c)
        c.hline(px0 + 1, px0 + 4, 36, ku[4])
    c.hline(5, 40, 37, st[5])  # chrome retainer wire

    # Tier 2 magazines & sports papers (y=38..41) + chrome retainer bar (y=41)
    papers_t2 = [
        (6, yw[5], rd[4]),
        (13, wh[6], rd[3]),
        (20, gl[6], bl[3]),
        (27, wh[5], ku[2]),
        (34, P["pink"][5], rd[4]),
    ]
    for px0, bg_c, head_c in papers_t2:
        c.fill_rect(px0, 38, px0 + 5, 41, bg_c)
        c.hline(px0, px0 + 5, 38, head_c)
        c.hline(px0 + 1, px0 + 4, 40, ku[3])
    c.hline(5, 40, 41, st[5])
    # Stainless base kickplate
    c.fill_rect(4, 42, 41, 43, st[3])
    c.hline(4, 36, 42, st[5])

    # --- Right Built-In Glass-Door Bottled Tea & Drink Cooler (x=43..59, y=18..44) ---
    c.stroke_rect(43, 18, 59, 44, st[0])
    c.fill_rect(44, 19, 58, 41, st[4])
    c.vline(44, 19, 41, cw[5])
    # Backlit chilled glass showcase window (x=45..57, y=20..39)
    c.stroke_rect(45, 20, 57, 39, ku[1])
    c.fill_rect(46, 21, 56, 38, gl[6])
    # Vertical chrome door handle on left of glass door
    c.vline(46, 27, 33, st[5])

    # 3 chilled shelves packed with Japanese bottled green tea (Ocha), mugicha, water & canned coffee!
    # Row 1 (y=22..25): Bottled green tea (green bottles w/ orange & yellow caps)
    c.hline(47, 56, 26, st[4])
    for bx, bc, cap in ((47, gr[4], og[4]), (50, gr[3], yw[5]), (53, gr[4], gr[5]), (55, tl[4], wh[6])):
        c.vline(bx, 23, 25, bc)
        c.set(bx, 22, cap)
        if bx < 55:
            c.vline(bx + 1, 23, 25, gr[5] if bc == gr[4] else gr[4])
            c.set(bx + 1, 24, wh[6])  # bottle label

    # Row 2 (y=28..31): Bottled mineral water & roasted barley tea
    c.hline(47, 56, 32, st[4])
    for bx, bc, cap in ((47, bl[4], bl[5]), (50, gl[4], wh[6]), (53, wd[4], yw[4]), (55, og[4], rd[4])):
        c.vline(bx, 29, 31, bc)
        c.set(bx, 28, cap)
        if bx < 55:
            c.vline(bx + 1, 29, 31, bc)
            c.set(bx + 1, 30, wh[6])

    # Row 3 (y=34..37): Warm/cold canned coffees & vitamin drinks
    c.hline(47, 56, 38, st[3])
    for bx, bc in ((47, rd[4]), (49, wd[3]), (51, yw[4]), (53, bl[3]), (55, ku[1])):
        c.fill_rect(bx, 35, bx + 1, 37, bc)
        c.set(bx, 35, wh[6])

    # Lower cooler compressor louver grille (y=41..43)
    c.fill_rect(44, 41, 58, 43, st[2])
    c.hline(45, 57, 42, ku[1])

    c.save("jp-j15-plat-kiosk-news")


# ==============================================================================
# 6. jp-j15-plat-soba-stand (4x3 = 64x48, Class A)
#    Unmanned nostalgic Japanese station-platform standing soba noodle stall
#    with dark-blue noren, steaming soup counter and ticket box. NO people.
# ==============================================================================
def gen_plat_soba_stand() -> None:
    c = Canvas(64, 48)
    kw, nv, bl, wh, cw = P["kawara"], P["navy"], P["blue"], P["white"], P["coolwhite"]
    cd, wd, dw, stn = P["cedar"], P["wood"], P["darkwood"], P["stone"]
    rd, og, yw, gr = P["red"], P["orange"], P["yellow"], P["green"]
    st, ku, cr, gl, asph = P["steel"], P["kuro"], P["cream"], P["glass"], P["asphalt"]

    # Ground shadow
    c.ground_shadow(5, 42, 62, 46, asph[1])
    c.ground_shadow(60, 38, 62, 43, asph[1])

    # --- Class A 8px Traditional Kawara Tiled Pent Roof Canopy (x=2..61, y=2..11) ---
    c.stroke_rect(2, 2, 61, 10, kw[0])
    # Top ridge beam (y=2..3)
    c.fill_rect(3, 2, 60, 3, kw[5])
    c.hline(3, 56, 2, kw[6])
    # Sloped kawara roof tile plane (y=4..9) with rhythmic vertical tile ribs every 4px
    for ry in range(4, 10):
        base_tone = kw[5] if ry < 6 else (kw[4] if ry < 8 else kw[3])
        rib_hi = kw[6] if ry < 7 else kw[5]
        rib_sh = kw[2]
        for rx in range(3, 61):
            mod = (rx - 3) % 4
            if mod == 0:
                c.set(rx, ry, rib_sh)
            elif mod == 1:
                c.set(rx, ry, rib_hi)
            else:
                c.set(rx, ry, base_tone)
        if ry == 9:
            # Round kawara eave end-caps (軒丸瓦)
            for rx in range(4, 60, 4):
                c.set(rx, 9, kw[6])
                c.set(rx + 1, 9, kw[5])

    # Warm cedar wooden roof fascia strip (y=10) + deep eave shadow (y=11)
    c.hline(2, 61, 10, cd[4])
    c.hline(3, 45, 10, cd[5])
    c.hline(3, 60, 11, dw[0])

    # Main stall timber outer walls & stone base plinth (x=3..60, y=12..44)
    c.vline(3, 12, 44, dw[0])
    c.vline(4, 12, 29, cd[3])
    c.vline(45, 12, 29, dw[2])  # post between open stall & right ticket machine wall
    c.fill_rect(46, 12, 59, 43, cr[4])  # right stucco/timber wall housing ticket machine
    c.vline(46, 12, 43, cd[2])
    c.vline(60, 12, 44, dw[0])

    # --- Dark-Blue Split Noren Curtain (暖簾, x=5..44, y=12..20) ---
    # Bamboo hanging rod at y=12
    c.hline(5, 44, 12, cd[5])
    # 4 indigo-navy fabric panels separated by 1px open slits at x=14, 24, 34
    noren_panels = [(5, 13), (15, 23), (25, 33), (35, 44)]
    for idx, (nx0, nx1) in enumerate(noren_panels):
        c.fill_rect(nx0, 13, nx1, 20, nv[2])
        c.hline(nx0, nx1, 13, nv[1])  # eave shadow on top of cloth
        c.vline(nx0, 14, 19, nv[3])   # warm left cloth fold highlight
        c.vline(nx1, 14, 20, nv[1])
        c.hline(nx0, nx1, 20, nv[0])  # crisp bottom cloth hem

        # Crisp white Japanese hiragana / crest motifs dyed onto each noren flap ("き そば")
        cx = (nx0 + nx1) // 2
        if idx == 0:
            # Traditional round white kamon crest
            c.stroke_rect(cx - 1, 15, cx + 1, 18, wh[5])
        elif idx == 1:
            # Hiragana 'そ' motif
            c.hline(cx - 1, cx + 1, 15, wh[6])
            c.set(cx, 16, wh[6])
            c.hline(cx - 1, cx + 1, 17, wh[6])
            c.set(cx, 18, wh[5])
        elif idx == 2:
            # Hiragana 'ば' motif
            c.vline(cx - 1, 15, 18, wh[6])
            c.hline(cx, cx + 1, 16, wh[6])
            c.fill_rect(cx, 17, cx + 1, 18, wh[5])
            c.set(cx + 2, 15, wh[6])
        else:
            # Bowl steam emblem
            c.hline(cx - 1, cx + 1, 17, wh[6])
            c.set(cx, 18, wh[5])
            c.set(cx - 1, 15, wh[5])
            c.set(cx + 1, 15, wh[5])

    # Warm glowing red paper Chochin Lantern hanging beside noren (x=42..46, y=14..22)
    c.hline(43, 45, 14, ku[1])  # top lantern cap
    c.fill_rect(42, 15, 46, 20, rd[4])
    c.vline(42, 15, 20, rd[3])
    c.vline(43, 15, 20, og[5])  # warm inner candle glow
    c.vline(44, 16, 19, yw[5])
    c.vline(46, 15, 20, rd[2])
    c.hline(43, 45, 21, ku[1])  # bottom lantern cap
    c.set(44, 22, yw[4])        # tassel

    # --- Unmanned Warm Kitchen Interior & Steaming Broth Cauldron (x=5..41, y=21..29) ---
    # Dark wood back wall & warm ceiling glow (ZERO people!)
    c.fill_rect(5, 21, 44, 29, dw[2])
    c.hline(15, 15, 13, dw[1])  # dark gap visible through noren slits
    c.hline(24, 24, 13, dw[1])
    c.hline(34, 34, 13, dw[1])
    # Wooden menu strips (短冊メニュー) hanging on back wall (x=6..18, y=21..24)
    for mx in (7, 10, 13, 16):
        c.vline(mx, 21, 24, cr[5])
        c.set(mx, 22, ku[2])
        c.set(mx, 23, rd[3] if mx == 10 else ku[2])

    # Stainless boiling dashi & noodle cauldron (x=9..21, y=25..29) + rising white steam wisps!
    c.fill_rect(9, 25, 21, 28, st[4])
    c.hline(9, 21, 25, st[6])
    c.fill_rect(11, 26, 19, 27, wd[4])  # simmering amber dashi broth visible in 3/4 pot opening
    # Gentle pixel steam wisps rising above pot (y=21..24)
    for sx, sy in ((12, 24), (11, 23), (12, 22), (16, 24), (17, 23), (16, 21), (19, 24), (20, 22)):
        c.set(sx, sy, wh[6] if sy % 2 == 0 else cw[4])

    # Acrylic Tempura Showcase on right of back counter (x=24..36, y=23..28)
    c.stroke_rect(24, 23, 36, 28, st[3])
    c.fill_rect(25, 24, 35, 27, gl[3])
    # Golden fried kakiage & shrimp tempura rounds inside case
    c.fill_rect(26, 25, 29, 27, og[4])
    c.set(27, 25, yw[5])
    c.fill_rect(31, 25, 34, 27, yw[4])
    c.set(32, 25, yw[5])
    c.set(33, 26, og[4])

    # Stacked ceramic soba bowls at x=38..41, y=24..28
    c.fill_rect(38, 24, 41, 28, wh[5])
    c.hline(38, 41, 24, rd[4])
    c.hline(38, 41, 26, bl[3])

    # --- Front Standing-Eat Hinoki Wood Counter (x=3..45, y=29..44) ---
    # Class A/B 5px 3/4 Hinoki Cedar Countertop (y=29..32) + 1px bright edge (y=33) + shadow (y=34)
    c.stroke_rect(3, 29, 45, 44, dw[0])
    c.fill_rect(4, 29, 44, 32, cd[5])
    c.hline(4, 40, 29, cd[6])
    c.hline(4, 44, 32, cd[4])
    c.hline(4, 44, 33, cd[6])  # crisp front counter edge
    c.hline(4, 44, 34, dw[1])  # under-counter overhang shadow

    # Props resting on the 3/4 standing counter:
    # 1) Steaming ceramic bowl of hot tempura soba (x=14..19, y=28..31)
    c.fill_rect(14, 29, 19, 31, ku[1])
    c.hline(14, 19, 29, rd[4])          # red lacquer bowl rim
    c.hline(15, 18, 29, og[4])          # broth & golden tempura
    c.set(16, 29, yw[5])
    c.set(17, 29, gr[4])                # chopped negi green onion
    c.set(16, 27, wh[5])                # tiny steam wisp

    # 2) Wooden chopstick box (x=23..26, y=29..31) + red shichimi pepper shaker (x=28..29, y=28..31)
    c.fill_rect(23, 29, 26, 31, wd[3])
    c.hline(24, 25, 29, cr[6])          # waribashi chopsticks
    c.vline(28, 29, 31, rd[4])          # red shichimi spice bottle
    c.set(28, 28, ku[1])

    # 3) Cold water pitcher & stacked tumblers (x=34..38, y=28..31)
    c.fill_rect(34, 28, 36, 31, gl[5])
    c.hline(34, 36, 28, wh[6])
    c.vline(38, 29, 31, gl[6])

    # Traditional vertical cedar lattice skirt below counter (y=35..41) + stone plinth (y=42..43)
    for lx in range(4, 45):
        mod = (lx - 4) % 3
        col = cd[3] if mod == 0 else (cd[4] if mod == 1 else wd[2])
        c.vline(lx, 35, 41, col)
    c.hline(4, 44, 38, wd[2])  # horizontal batten rail
    c.fill_rect(4, 42, 44, 43, stn[3])
    c.hline(4, 38, 42, stn[4])

    # --- Right Built-In Meal-Ticket Vending Box (食券機, x=47..59, y=16..44) ---
    c.stroke_rect(47, 16, 59, 44, ku[0])
    # 4px 3/4 steel top hood of ticket machine (y=17..19) + front lip (y=20)
    c.fill_rect(48, 17, 58, 19, st[4])
    c.hline(48, 57, 17, st[6])
    c.hline(48, 58, 20, og[5])
    # Orange "食券" header band (y=21..23)
    c.fill_rect(48, 21, 58, 23, og[4])
    for px in (50, 51, 54, 55):
        c.set(px, 22, wh[6])
    # White face with grid of colorful square meal-ticket push buttons (y=24..35)
    c.fill_rect(48, 24, 58, 41, cw[4])
    btn_colors = [
        [yw[5], yw[4], og[4], rd[4]],
        [wh[6], wh[6], gr[4], bl[4]],
        [wh[6], cr[5], wh[6], gr[4]],
    ]
    for r_idx, brow in enumerate(btn_colors):
        by = 25 + r_idx * 3
        for c_idx, bc in enumerate(brow):
            bx = 49 + c_idx * 2
            c.set(bx, by, bc)
            c.set(bx, by + 1, ku[2])
    # Bill acceptor, coin slot & blue illuminated ticket pickup tray (y=35..40)
    c.fill_rect(54, 35, 57, 36, ku[1])
    c.set(55, 35, gr[5])  # 1000-yen bill slot LED
    c.set(51, 35, st[2])  # coin slot
    c.fill_rect(49, 38, 55, 40, ku[0])
    c.hline(50, 54, 39, gl[5])  # dispensed ticket glint
    # Base plinth
    c.fill_rect(48, 42, 58, 43, st[2])

    c.save("jp-j15-plat-soba-stand")


# ==============================================================================
# 7. jp-j15-plat-vend-ic (3x3 = 48x48, Class A)
#    Sleek modern silver-and-white Japanese train-platform digital touch
#    beverage vending machine with IC card reader and recycling bin.
# ==============================================================================
def gen_plat_vend_ic() -> None:
    c = Canvas(48, 48)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    gl, bl, nv, tl = P["glass"], P["blue"], P["navy"], P["teal"]
    gr, rd, og, yw, wd = P["green"], P["red"], P["orange"], P["yellow"], P["wood"]
    pk, asph = P["pink"], P["asphalt"]

    # Ground shadow under machine & companion recycling bin
    c.ground_shadow(5, 42, 46, 46, asph[1])
    c.ground_shadow(44, 39, 46, 43, asph[1])

    # --- Main Digital Touch Acure-Style Vending Machine (x=3..31, y=3..44) ---
    c.stroke_rect(3, 3, 31, 44, st[0])
    # Class A 7px 3/4 Brushed-Silver Top Plane (y=4..9) + 1px front lip (y=10) + shadow (y=11)
    c.fill_rect(4, 4, 30, 9, cw[4])
    c.hline(4, 27, 4, wh[6])
    c.vline(4, 4, 9, wh[6])
    c.hline(4, 30, 9, cw[3])
    # Subtle top service hatch & rear exhaust louver on 3/4 top surface
    c.stroke_rect(8, 5, 26, 7, cw[2])
    c.fill_rect(9, 6, 25, 6, st[4])
    # Front bevel lip & shadow
    c.hline(4, 30, 10, wh[6])
    c.hline(4, 30, 11, cw[1])

    # Sleek silver-and-white front chassis (y=12..41)
    c.fill_rect(4, 12, 30, 41, wh[5])
    c.vline(4, 12, 41, wh[6])
    c.vline(30, 12, 41, cw[2])
    # Top brand header accent ("acure" teal/blue minimalist dot & logotype at y=12..13)
    c.set(6, 12, rd[4])
    for px in (8, 10, 12, 14):
        c.set(px, 12, st[2])

    # --- Large 47-inch Glowing Digital Touchscreen Display (x=6..22, y=14..33) ---
    c.stroke_rect(6, 14, 22, 33, ku[0])
    c.fill_rect(7, 15, 21, 32, gl[6])
    # Soft sky-blue digital wallpaper gradient across touchscreen
    c.hline(7, 21, 15, wh[6])
    c.fill_rect(7, 16, 21, 17, gl[5])
    c.hline(7, 21, 21, cw[4])  # virtual shelf 1 divider
    c.hline(7, 21, 27, cw[4])  # virtual shelf 2 divider
    c.fill_rect(7, 31, 21, 32, bl[3])  # bottom interactive touch menu bar

    # Virtual Row 1 digital drink bottles on screen (y=17..20)
    v_row1 = [
        (8, gr[4], og[4]),   # Green Tea PET
        (11, bl[4], wh[6]),  # Pocari / Sports drink
        (14, tl[4], bl[5]),  # Mineral Water
        (17, rd[4], rd[5]),  # Cola
        (20, pk[4], wh[6]),  # Peach water
    ]
    for vx, vc, cap_c in v_row1:
        c.set(vx, 17, cap_c)
        c.vline(vx, 18, 20, vc)
        if vx < 20:
            c.vline(vx + 1, 18, 20, vc)
            c.set(vx + 1, 19, wh[6])

    # Virtual Row 2 digital canned coffees, soups & juices on screen (y=23..26)
    v_row2 = [
        (8, wd[3], yw[5]),   # Gold Blend coffee
        (11, ku[1], wh[6]),  # Black coffee
        (14, yw[4], og[4]),  # Corn potage / lemon
        (17, og[4], gr[4]),  # Orange juice
        (20, gr[3], wh[6]),  # Matcha latte
    ]
    for vx, vc, hi_c in v_row2:
        c.vline(vx, 23, 25, vc)
        c.set(vx, 24, hi_c)
        c.set(vx, 26, rd[4] if vx in (8, 14) else bl[4])  # red "HOT" / blue "COLD" price pill!

    # Interactive touch category buttons at bottom of LCD (y=28..31)
    c.fill_rect(8, 29, 11, 30, wh[6])
    c.fill_rect(13, 29, 16, 30, gr[4])
    c.fill_rect(18, 29, 20, 30, og[4])

    # --- Right IC-Card Payment Panel (x=24..29, y=14..33) ---
    c.fill_rect(24, 14, 29, 33, cw[4])
    c.vline(24, 14, 33, cw[2])
    # Status LED screen
    c.fill_rect(25, 16, 28, 18, ku[0])
    c.hline(26, 27, 17, og[4])
    # Glowing Green/Aqua Suica / Pasmo IC Card Tap Reader Pad (x=25..28, y=20..25)
    c.stroke_rect(25, 20, 28, 25, tl[2])
    c.fill_rect(26, 21, 27, 24, gr[5])
    c.set(26, 22, wh[6])  # glowing IC contact wave mark
    c.set(27, 23, wh[6])
    # Coin-less IC badge & emergency return button below
    c.fill_rect(25, 27, 28, 28, bl[4])
    c.set(26, 30, st[2])

    # --- Illuminated Lower Pickup Flap & Dark Base Skirt (y=35..43) ---
    c.stroke_rect(6, 35, 28, 40, ku[0])
    c.fill_rect(7, 36, 27, 39, ku[1])
    c.hline(7, 27, 36, bl[4])  # cool blue LED pickup guide bar
    c.fill_rect(8, 37, 26, 38, gl[3])  # smoked transparent delivery flap
    c.hline(9, 16, 37, gl[5])
    # Dark steel base kickplate
    c.fill_rect(4, 42, 30, 43, ku[1])
    c.hline(4, 30, 42, st[3])

    # --- Companion Platform Bottle & Can Recycling Bin (x=33..44, y=17..44) ---
    c.stroke_rect(33, 17, 44, 44, st[0])
    # Class A 5px 3/4 Top Plane (y=18..21) + 1px front lip (y=22) + shadow (y=23)
    c.fill_rect(34, 18, 43, 21, st[4])
    c.hline(34, 42, 18, st[6])
    c.vline(34, 18, 21, st[6])
    c.hline(34, 43, 22, wh[6])
    c.hline(34, 43, 23, st[2])

    # Bin front body (y=24..43)
    c.fill_rect(34, 24, 43, 41, cw[4])
    c.vline(34, 24, 41, wh[6])
    c.vline(43, 24, 41, cw[2])
    # Twin circular bottle & can drop openings (x=35..37 and x=40..42, y=25..28)
    c.fill_rect(35, 25, 37, 28, bl[3])
    c.fill_rect(36, 26, 37, 27, ku[0])  # dark drop hole 1
    c.fill_rect(40, 25, 42, 28, gr[3])
    c.fill_rect(40, 26, 41, 27, ku[0])  # dark drop hole 2
    # Recycling arrow badge & anti-terror clear inspection window (y=30..39)
    c.hline(36, 41, 30, gr[4])
    c.stroke_rect(35, 32, 42, 39, st[2])
    c.fill_rect(36, 33, 41, 38, gl[5])
    # Glimpse of empty PET bottles inside clear security bin window
    c.set(37, 36, gr[4])
    c.set(38, 37, wh[6])
    c.set(40, 36, bl[4])
    # Dark base trim
    c.fill_rect(34, 42, 43, 43, ku[1])

    c.save("jp-j15-plat-vend-ic")


# ==============================================================================
# 8. jp-j15-plat-mirror-drv (2x3 = 32x48, Class A)
#    Platform-edge pole holding a bright hooded train-driver safety mirror
#    and dual CCTV platform monitoring screens.
# ==============================================================================
def gen_plat_mirror_drv() -> None:
    c = Canvas(32, 48)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    og, yw, rd, gr = P["orange"], P["yellow"], P["red"], P["green"]
    gl, bl, cc, asph = P["glass"], P["blue"], P["concrete"], P["asphalt"]

    # Ground shadow
    c.ground_shadow(10, 42, 27, 46, asph[1])

    # Concrete & bolted steel anchor pedestal at platform edge (x=10..21, y=40..45)
    c.stroke_rect(10, 40, 21, 45, cc[0])
    c.fill_rect(11, 41, 20, 42, cc[5])
    c.hline(11, 20, 43, cc[6])
    c.fill_rect(11, 44, 20, 44, cc[3])
    for bx in (12, 19):
        c.set(bx, 41, st[2])

    # Lower yellow-and-dark hazard warning sleeve around mast (x=13..18, y=33..41)
    c.stroke_rect(13, 33, 18, 41, ku[0])
    for sy in range(34, 41):
        is_yw = ((sy - 34) % 4) < 2
        c.hline(14, 17, sy, yw[5] if is_yw else ku[1])
        c.set(17, sy, yw[3] if is_yw else ku[0])

    # Central galvanized cylindrical steel mast (x=14..17, y=18..33)
    for my in range(18, 34):
        c.set(14, my, st[1])
        c.set(15, my, st[5])
        c.set(16, my, st[4])
        c.set(17, my, st[0])

    # --- Upper Dual CCTV Platform Monitoring Cabinet (x=2..29, y=2..18) - Class A 5px Top ---
    c.stroke_rect(2, 2, 29, 18, ku[0])
    # 3/4 Overhanging weatherproof sun-hood roof plane (y=3..6) + 1px high-vis orange rim (y=7) + shadow (y=8)
    c.fill_rect(3, 3, 28, 6, st[4])
    c.hline(3, 26, 3, st[6])
    c.vline(3, 3, 6, st[6])
    # Top mounting rib & cable junction box on cabinet roof
    c.fill_rect(13, 4, 18, 5, st[5])
    c.hline(13, 18, 4, wh[6])
    # High-visibility orange/yellow sun-visor front edge & deep interior hood shadow
    c.hline(3, 28, 7, og[4])
    c.hline(4, 18, 7, yw[5])
    c.hline(3, 28, 8, ku[0])

    # Dark recessed dual-monitor visor bay (y=9..17)
    c.fill_rect(3, 9, 28, 17, ku[1])
    c.vline(15, 9, 17, st[2])  # center bezel divider between Cam 1 & Cam 2
    c.vline(16, 9, 17, ku[0])

    # Left CCTV Screen (Cam 1: x=4..14, y=10..16) & Right CCTV Screen (Cam 2: x=17..27, y=10..16)
    for sx0 in (4, 17):
        sx1 = sx0 + 10
        c.fill_rect(sx0, 10, sx1, 15, gl[2])
        # Live miniature camera feed: grey platform, yellow tactile line, silver train side!
        c.fill_rect(sx0 + 1, 10, sx0 + 4, 14, st[5])      # train side in feed
        c.vline(sx0 + 4, 10, 14, gr[4])                   # green train stripe
        c.fill_rect(sx0 + 5, 11, sx1 - 1, 15, cw[3])      # platform floor in feed
        c.vline(sx0 + 6, 11, 15, yw[5])                   # yellow safety line in feed
        # Tiny green camera live indicator LED & channel tag
        c.set(sx0 + 1, 16, gr[5])
        c.set(sx1 - 1, 16, wh[5])

    # --- Lower Bright Orange-Hooded Convex Train-Driver Mirror (x=5..26, y=20..32) ---
    # Horizontal mounting arm clamping mirror to pole
    c.hline(7, 24, 20, og[1])
    # Class A 4px 3/4 Bright Orange Protective Hood Visor (y=21..23) + yellow lip (y=24)
    c.fill_rect(7, 21, 24, 23, og[4])
    c.hline(8, 22, 21, og[5])
    c.vline(6, 22, 30, og[3])
    c.vline(25, 22, 30, og[2])
    c.vline(5, 23, 29, rd[0])
    c.vline(26, 23, 29, rd[0])
    c.hline(6, 25, 24, yw[5])  # bright visor lip

    # Rounded convex safety mirror face inside orange bezel (x=7..24, y=25..31)
    c.hline(7, 24, 32, rd[0])
    c.hline(7, 24, 31, og[3])
    c.stroke_rect(7, 25, 24, 30, ku[1])
    c.fill_rect(8, 26, 23, 29, gl[5])
    # Convex curved horizon reflection + crisp diagonal white specular glare streaks
    c.hline(9, 22, 26, gl[6])
    c.hline(9, 22, 29, gl[3])
    for d in range(4):
        c.set(10 + d, 26 + d, wh[6])
        c.set(11 + d, 26 + d, wh[6])
        c.set(17 + d, 26 + min(d, 3), gl[6])

    # Small white diamond/square driver stop-target sign ("10" / "停") clamped on right of lower mast (x=19..24, y=34..38)
    c.stroke_rect(19, 34, 24, 38, ku[0])
    c.fill_rect(20, 35, 23, 37, wh[6])
    c.set(21, 36, rd[4])
    c.set(22, 36, ku[0])

    c.save("jp-j15-plat-mirror-drv")


# ==============================================================================
# 9. jp-j15-plat-emer-btn (2x3 = 32x48, Class A)
#    Bright red-and-yellow Japanese station platform emergency train-stop
#    push-button column with flashing amber beacon.
# ==============================================================================
def gen_plat_emer_btn() -> None:
    c = Canvas(32, 48)
    rd, mp, og, yw = P["red"], P["maple"], P["orange"], P["yellow"]
    wh, cw, st, ku = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    gl, cc, asph = P["glass"], P["concrete"], P["asphalt"]

    # Ground shadow
    c.ground_shadow(9, 42, 27, 46, asph[1])

    # Concrete & steel bolted floor plinth (x=7..24, y=40..45)
    c.stroke_rect(7, 40, 24, 45, cc[0])
    c.fill_rect(8, 41, 23, 42, st[4])
    c.hline(8, 21, 41, st[6])
    c.hline(8, 23, 43, cc[5])
    c.fill_rect(8, 44, 23, 44, cc[3])
    for bx in (9, 22):
        c.set(bx, 42, ku[1])

    # --- Main Square Emergency Column (x=8..23, y=7..41) - Class A 5px Top Cap ---
    c.stroke_rect(8, 7, 23, 41, mp[0])
    # 3/4 Top Cap Surface (y=8..11) + 1px front lip (y=12) + shadow (y=13)
    c.fill_rect(9, 8, 22, 11, rd[4])
    c.hline(9, 20, 8, rd[5])
    c.vline(9, 8, 11, rd[5])
    c.hline(9, 22, 12, og[5])
    c.hline(9, 22, 13, mp[1])

    # --- Flashing Amber Strobe Beacon Perched on 3/4 Top Cap (x=12..19, y=2..9) ---
    # Beacon chrome mounting collar on top plane (y=8..9)
    c.fill_rect(12, 8, 19, 9, st[4])
    c.hline(12, 19, 9, st[1])
    c.vline(12, 8, 9, st[6])
    # Amber dome lens (x=12..19, y=2..7)
    c.hline(14, 17, 2, og[2])
    c.vline(12, 4, 7, og[2])
    c.vline(19, 4, 7, og[2])
    c.set(13, 3, og[2])
    c.set(18, 3, og[2])
    c.fill_rect(13, 4, 18, 7, og[4])
    c.hline(14, 17, 3, yw[5])
    # Brilliant glowing amber-white strobe core
    c.fill_rect(14, 4, 16, 6, yw[5])
    c.fill_rect(14, 4, 15, 5, wh[6])
    # Tiny crisp beacon flash rays outside dome (100% opaque palette pixels)
    c.set(10, 4, yw[5])
    c.set(21, 4, yw[5])
    c.set(11, 2, yw[4])
    c.set(20, 2, yw[4])

    # --- Upper Crimson-Red "SOS / 非常ボタン" Signage Section (y=14..21) ---
    c.fill_rect(9, 14, 22, 21, rd[3])
    c.vline(9, 14, 21, rd[4])
    c.vline(22, 14, 21, mp[2])
    # Crisp white "SOS" / emergency kanji plaque (x=10..21, y=15..20)
    c.stroke_rect(10, 15, 21, 20, wh[6])
    c.fill_rect(11, 16, 20, 19, rd[3])
    # Bold white pixel symbol ("非常" / exclamation motif) inside red plaque
    c.vline(13, 16, 19, wh[6])
    c.set(12, 17, wh[6])
    c.set(14, 17, wh[5])
    c.fill_rect(16, 16, 19, 17, wh[6])
    c.vline(17, 16, 19, wh[6])
    c.hline(16, 19, 19, wh[5])

    # --- Central High-Visibility Bright Yellow Push-Button Section (y=22..33) ---
    c.vline(8, 22, 40, ku[0])
    c.vline(23, 22, 40, ku[0])
    c.fill_rect(9, 22, 22, 33, yw[4])
    c.hline(9, 22, 22, yw[5])
    c.vline(9, 22, 33, yw[5])
    c.vline(22, 22, 33, yw[2])

    # Recessed protective stainless & clear-hood button box (x=11..20, y=24..31)
    c.stroke_rect(11, 24, 20, 31, ku[0])
    c.fill_rect(12, 25, 19, 30, st[4])
    c.hline(12, 19, 25, gl[6])  # clear acrylic protective flip-cover top glint
    # Prominent round red mushroom emergency stop push-button in center (x=14..17, y=26..29)
    c.fill_rect(13, 26, 18, 29, yw[5])  # yellow target ring
    c.fill_rect(14, 26, 17, 29, rd[3])
    c.fill_rect(14, 26, 16, 28, rd[4])
    c.set(14, 26, wh[6])                # specular button highlight

    # Speaker intercom grille just below push button (x=13..18, y=32)
    for gx in range(13, 19, 2):
        c.set(gx, 32, ku[1])

    # --- Lower Diagonal Yellow-and-Red / Black Caution Hazard Stripes (y=34..40) ---
    for sy in range(34, 41):
        for sx in range(9, 23):
            band = (sx + sy) % 6
            if band < 3:
                tone = yw[5] if sx < 13 else (yw[3] if sx > 20 else yw[4])
            else:
                tone = ku[1] if sx < 20 else ku[0]
            c.set(sx, sy, tone)
    c.hline(9, 22, 34, ku[0])

    c.save("jp-j15-plat-emer-btn")


# ==============================================================================
# 10. jp-j15-plat-tactile-ln (4x1 = 64x16, Class C)
#     Walkable ground decal of bright yellow Japanese tactile warning paving
#     blocks alongside white-and-green painted train boarding queue marks.
# ==============================================================================
def gen_plat_tactile_ln() -> None:
    c = Canvas(64, 16)
    yw, og = P["yellow"], P["orange"]
    gr, wh, cw, ku, cc = P["green"], P["white"], P["coolwhite"], P["kuro"], P["concrete"]

    # --- Upper Continuous Row of 8 Bright Yellow Tenji Tactile Warning Blocks (x=0..63, y=1..7) ---
    # Thin subtle dark grout edge framing the walkable tactile strip so it reads crisply on any floor
    c.hline(0, 63, 0, cc[2])
    c.hline(0, 63, 7, yw[1])

    for tile_i in range(8):
        tx0 = tile_i * 8
        tx1 = tx0 + 7
        # Yellow tactile tile body (8x6 inside y=1..6)
        c.fill_rect(tx0, 1, tx1, 6, yw[4])
        c.hline(tx0, tx1 - 1, 1, yw[5])   # top bevel highlight
        c.vline(tx0, 1, 5, yw[5])         # left bevel highlight
        c.vline(tx1, 1, 6, yw[2])         # right tile seam groove
        c.hline(tx0, tx1, 6, yw[3])       # bottom bevel

        # Authentic raised Tenji warning blister dots (3x2 grid of crisp raised yellow blisters per block)
        for bx in (tx0 + 1, tx0 + 3, tx0 + 5):
            for by in (2, 4):
                c.set(bx, by, wh[6] if (bx == tx0 + 1 and by == 2) else yw[5])
                c.set(bx + 1, by + 1, og[3])  # micro bottom-right dot relief shadow

    # --- Lower Painted White-and-Green JR Boarding Queue Marks (y=8..15) ---
    # Two symmetrical 2-lane commuter boarding queue mats at x=5..26 and x=37..58
    # (leaving surrounding pixels transparent so the decal sits naturally on platform pavement!)
    for q_idx, qx0 in enumerate((5, 37)):
        qx1 = qx0 + 21  # 22px wide x 8px tall (y=8..15)
        # Crisp painted white outer boarding guide border
        c.stroke_rect(qx0, 8, qx1, 15, wh[5])
        c.hline(qx0, qx1 - 1, 8, wh[6])
        # Vibrant JR line-green painted interior mat (x=qx0+1..qx1-1, y=9..14)
        c.fill_rect(qx0 + 1, 9, qx1 - 1, 14, gr[3])
        c.hline(qx0 + 1, qx1 - 1, 9, gr[4])

        # Center painted white lane divider splitting left/right 2-abreast queue columns
        mid = qx0 + 10
        c.vline(mid, 9, 14, wh[5])
        c.vline(mid + 1, 9, 14, gr[2])

        # Left lane boarding chevron arrow (▲ pointing up toward train doors, x=qx0+3..qx0+7, y=10..13)
        lx = qx0 + 5
        c.set(lx, 10, wh[6])
        c.hline(lx - 1, lx + 1, 11, wh[6])
        c.set(lx - 2, 12, wh[5])
        c.set(lx + 2, 12, wh[5])
        c.hline(lx - 1, lx + 1, 13, gr[5])

        # Right lane car-number / boarding triangle mark (x=qx0+14..qx0+18, y=10..13)
        rx = qx0 + 16
        if q_idx == 0:
            # Crisp triangle + number bar ("△ 1")
            c.set(rx, 10, wh[6])
            c.hline(rx - 1, rx + 1, 11, wh[6])
            c.hline(rx - 2, rx + 2, 12, wh[5])
            c.hline(rx - 1, rx + 1, 14, yw[5])
        else:
            # Priority / 4-door queue chevron ("△ 2")
            c.set(rx, 10, yw[5])
            c.hline(rx - 1, rx + 1, 11, yw[5])
            c.hline(rx - 2, rx + 2, 12, wh[6])
            c.hline(rx - 1, rx + 1, 14, wh[5])

    # Crisp white dashed platform distance/door-stop ticks between mats (x=0..2, x=30..33, x=61..63 at y=9..10)
    c.fill_rect(0, 9, 2, 10, cw[5])
    c.fill_rect(30, 9, 33, 10, wh[6])
    c.hline(31, 32, 9, gr[4])
    c.fill_rect(61, 9, 63, 10, cw[5])

    c.save("jp-j15-plat-tactile-ln")


# ==============================================================================
# QA 4x Sheet Builder (with 1x corner thumbnails & labels)
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j15-platform-door-cl", 4, 2, "B"),
    ("jp-j15-plat-door-arch", 4, 2, "B"),
    ("jp-j15-plat-name-hang", 4, 2, "A"),
    ("jp-j15-plat-bench-mod", 4, 2, "B"),
    ("jp-j15-plat-kiosk-news", 4, 3, "A"),
    ("jp-j15-plat-soba-stand", 4, 3, "A"),
    ("jp-j15-plat-vend-ic", 3, 3, "A"),
    ("jp-j15-plat-mirror-drv", 2, 3, "A"),
    ("jp-j15-plat-emer-btn", 2, 3, "A"),
    ("jp-j15-plat-tactile-ln", 4, 1, "C"),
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
        "J15 Train Station Interior - Batch j15_b02 Urban Platform, Screen Doors, Bench & Kiosks (4x QA + 1x | fable-city.json)",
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
    gen_platform_door_cl()
    gen_plat_door_arch()
    gen_plat_name_hang()
    gen_plat_bench_mod()
    gen_plat_kiosk_news()
    gen_plat_soba_stand()
    gen_plat_vend_ic()
    gen_plat_mirror_drv()
    gen_plat_emer_btn()
    gen_plat_tactile_ln()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
