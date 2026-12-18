#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c12_b02
(지하철 역사 안전·편의·자판기·입구 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px).
Perspective: Strict Form-Class A/B/C 3/4 top-down orthographic (no isometric diagonals, no trapezoids).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            if rgb != (0, 0, 0):
                allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def shadow_band(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """2-tone opaque bottom-right ground contact shadow."""
        self.rect(x0, y0, x1, y1, R["pavement"][0])
        if x1 - x0 >= 4:
            self.hline(x0 + 1, x1 - 1, y0, R["asphalt"][0])

    def bitmap(self, x0: int, y0: int, rows: list[str], cmap: dict[str, tuple[int, int, int, int]]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in cmap:
                    self.set(x0 + dx, y0 + dy, cmap[ch])

    def save(self, out_path: Path) -> None:
        # Strict self-audit before write
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
        self.img.save(out_path)


def draw_brushed_steel(c: Canvas, x0: int, y0: int, x1: int, y1: int, dark_shift: int = 0) -> None:
    """Subtle top-left lit brushed stainless steel surface texture."""
    st = R["steel"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            val = 5 - dark_shift
            if (x + y * 2) % 7 == 0:
                val = min(6, 6 - dark_shift)
            elif (x * 3 + y) % 9 == 0:
                val = max(2, 4 - dark_shift)
            if x > (x0 + x1) // 2 + 2 and (x + y) % 5 == 0:
                val = max(2, val - 1)
            c.set(x, y, st[val])


def draw_glass_pane(c: Canvas, x0: int, y0: int, x1: int, y1: int, bright: bool = False) -> None:
    """Tempered blue-cyan glass panel with diagonal specular sheen."""
    gl = R["glass"]
    base = gl[3] if bright else gl[2]
    shade = gl[2] if bright else gl[1]
    c.rect(x0, y0, x1, y1, base)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = (x - x0) + (y - y0)
            if d in (3, 4, 9):
                c.set(x, y, gl[5])
            elif d == 5:
                c.set(x, y, gl[6])
            elif x >= x1 - 1 or y >= y1 - 1:
                c.set(x, y, shade)


# ---------------------------------------------------------------------------
# 1. mo2k-c12-subway-canopy-ent (3x3 = 48x48, Class C)
# Street-level subway entrance glass railing and tall illuminated station-number
# totem pole sign (Line 2 green circle)
# ---------------------------------------------------------------------------
def gen_subway_canopy_ent() -> Canvas:
    c = Canvas(48, 48)
    st, gl, cn, yl, gr, kr, wh = (
        R["steel"], R["glass"], R["concrete"], R["yellow"], R["green"], R["kuro"], R["white"]
    )

    # Ground contact shadows for entrance enclosure & totem pedestal
    c.shadow_band(3, 43, 33, 45)
    c.shadow_band(35, 43, 46, 45)

    # --- Stairwell interior & descending granite steps (x=4..31, y=24..42) ---
    # Deep subway stairwell pit on left/back, descending steps from right-front entry (x=14..30) going left/down
    c.rect(4, 24, 31, 41, kr[0])
    c.rect(5, 25, 16, 39, kr[1])
    # Descending steps seen from 3/4 view (entering from front-right threshold x=14..30, descending leftward/down)
    # Front tactile sidewalk threshold & entry step platform (x=13..31, y=38..42)
    c.rect(13, 39, 31, 42, cn[5])
    c.hline(13, 31, 38, cn[6])
    # Yellow tactile warning blocks across entrance threshold
    for tx in range(14, 30, 2):
        c.rect(tx, 40, tx, 41, yl[4])
        c.set(tx + 1, 40, yl[3])
    c.hline(13, 31, 42, cn[2])

    # Descending horizontal/stepped stairs receding inside enclosure (y=26..37)
    step_specs = [
        (35, 37, cn[4], yl[4]),
        (32, 34, cn[3], yl[3]),
        (29, 31, cn[2], yl[2]),
        (26, 28, cn[1], yl[1]),
    ]
    for y0, y1, tread_col, nose_col in step_specs:
        c.rect(6, y0, 30, y1, tread_col)
        c.hline(6, 30, y0, nose_col)
        c.hline(6, 30, y1, cn[0])
    # Dark inner side wall shadow on left of stairwell
    c.rect(5, 25, 8, 37, cn[0])
    c.vline(9, 26, 37, cn[1])
    # Center stainless handrail divider pipe descending down stairwell (x=21..22, y=26..40)
    c.vline(21, 26, 40, st[6])
    c.vline(22, 26, 40, st[2])
    c.hline(21, 22, 25, st[5])

    # --- Back Glass Balustrade Railing (Class C open frame, x=2..32, y=14..28) ---
    # Back granite curb plinth (y=25..28)
    c.rect(3, 25, 31, 26, cn[4])
    c.hline(3, 31, 27, cn[2])
    c.hline(3, 31, 28, cn[0])

    # 3 back tempered glass panels between 4 cylindrical stainless stanchions
    post_xs = [3, 12, 21, 30]
    for i in range(3):
        gx0 = post_xs[i] + 2
        gx1 = post_xs[i + 1] - 1
        draw_glass_pane(c, gx0, 17, gx1, 24, bright=False)
        c.hline(gx0, gx1, 17, gl[4])
        c.hline(gx0, gx1, 24, gl[0])

    # Back top continuous tubular stainless handrail (y=14..16) + green Line-2 accent stripe
    c.hline(2, 32, 13, st[1])
    c.hline(2, 32, 14, st[6])
    c.hline(2, 32, 15, st[4])
    c.hline(2, 32, 16, gr[3])  # Metro Line-2 green band along balustrade header

    # Back vertical cylindrical stainless posts (2-3px shaded pipes)
    for px in post_xs:
        c.vline(px, 14, 26, st[5])
        c.vline(px + 1, 14, 26, st[2])

    # Left side connecting curb & glass return post (vertical silhouette x=2..4, y=15..42)
    c.vline(2, 14, 42, st[0])
    c.vline(3, 15, 39, st[5])
    c.vline(4, 16, 39, st[3])

    # --- Front-Left Glass Balustrade Wing (offset lower & brighter for 3/4 depth! x=2..14, y=24..43) ---
    # Granite low curb wall at front-left (x=2..14, y=37..43)
    c.frame(2, 37, 14, 43, cn[0])
    c.rect(3, 37, 13, 39, cn[5])  # 3px curb top deck
    c.hline(3, 13, 39, cn[6])     # crisp front lip
    c.rect(3, 40, 13, 42, cn[3])  # front vertical granite face

    # Front glass panel (x=5..11, y=27..36) — brighter than back panel
    draw_glass_pane(c, 5, 27, 11, 36, bright=True)
    c.hline(5, 11, 27, gl[6])
    # Front stainless tubular rail & front newel post (x=12..14)
    c.hline(2, 14, 23, st[1])
    c.hline(2, 14, 24, st[6])
    c.hline(2, 14, 25, st[4])
    c.hline(3, 13, 26, gr[4])  # Line-2 green trim on front wing
    # Front-left end post (x=12..13, y=24..38)
    c.vline(12, 24, 38, st[6])
    c.vline(13, 24, 38, st[3])
    c.vline(14, 24, 38, st[0])

    # Right entrance front corner bollard post (x=30..32, y=24..42) framing the open stairway entry
    c.frame(29, 37, 32, 43, cn[0])
    c.rect(30, 37, 31, 39, cn[5])
    c.rect(30, 40, 31, 42, cn[3])
    c.vline(29, 23, 37, st[0])
    c.vline(30, 23, 37, st[6])
    c.vline(31, 23, 37, st[3])
    c.vline(32, 23, 37, st[0])
    c.hline(30, 31, 22, st[5])
    # Tiny glowing green entry indicator on right bollard
    c.rect(30, 27, 31, 29, gr[4])
    c.set(30, 27, gr[5])

    # --- Tall Illuminated Subway Station Totem Pole Sign (Right: x=34..45, y=2..43) ---
    # Granite & steel pedestal base (x=35..44, y=38..43)
    c.frame(35, 38, 44, 43, cn[0])
    c.rect(36, 38, 43, 39, cn[5])
    c.hline(36, 43, 40, cn[6])
    c.rect(36, 41, 43, 42, cn[3])

    # Twin/thick brushed steel support column below lightbox (x=38..41, y=31..38)
    c.vline(37, 31, 38, st[0])
    c.vline(38, 31, 38, st[5])
    c.vline(39, 31, 38, st[6])
    c.vline(40, 31, 38, st[3])
    c.vline(41, 31, 38, st[1])
    c.vline(42, 31, 38, st[0])

    # Illuminated Totem Box (x=34..45, y=3..31) — slim 3px top cap + backlit dark navy/charcoal totem face
    c.frame(34, 3, 45, 31, kr[0])
    # Top 3/4 stainless cap with glowing green beacon strip (y=3..6)
    c.rect(35, 3, 44, 5, st[5])
    c.hline(35, 44, 3, st[3])
    c.hline(35, 44, 5, st[6])
    c.hline(35, 44, 6, gr[4])  # glowing Line-2 green crown strip

    # Dark charcoal backlit signboard body (x=35..44, y=7..30)
    c.rect(35, 7, 44, 30, kr[1])
    c.vline(35, 7, 30, st[4])
    c.vline(44, 7, 30, st[2])

    # Iconic Line 2 Green Circle Emblem (8x8 circle at x=36..43, y=8..15) with crisp white '2'!
    line2_rows = [
        "..GGGG..",
        ".GLLLLG.",
        "GL.WW.LG",
        "GL...WLG",
        "GL..W.LG",
        "GL.WWWLG",
        ".GLLLLG.",
        "..GGGG..",
    ]
    c.bitmap(36, 8, line2_rows, {
        "G": gr[3],
        "L": gr[4],
        "W": wh[6],
    })
    c.set(37, 9, gr[5])
    c.set(38, 8, gr[5])

    # Illuminated white station name panel (x=36..43, y=17..22)
    c.rect(36, 17, 43, 22, wh[6])
    c.hline(37, 42, 18, kr[1])  # crisp Korean station name pixel stroke bar 1
    c.set(39, 18, wh[6])
    c.hline(37, 41, 20, kr[2])  # English subtitle bar
    c.hline(36, 43, 22, gr[4])  # green underline

    # Yellow Exit Number '3' Square + Down-Left Stair Icon (x=36..43, y=24..29)
    c.rect(36, 24, 39, 28, yl[4])
    c.set(36, 24, yl[5])
    # tiny dark '3' inside yellow square
    c.hline(37, 38, 25, kr[0])
    c.set(38, 26, kr[0])
    c.hline(37, 38, 27, kr[0])
    # glowing white/green stair arrow icon on right (x=41..42, y=25..28)
    c.set(42, 25, wh[6])
    c.set(41, 26, wh[6])
    c.hline(40, 42, 27, gr[5])

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c12-escalator-landing (3x3 = 48x48, Class C)
# Stainless-and-glass station escalator entry portal with black moving handrail,
# yellow comb plate, and green go-arrow
# ---------------------------------------------------------------------------
def gen_escalator_landing() -> Canvas:
    c = Canvas(48, 48)
    st, gl, yl, gr, kr, wh = R["steel"], R["glass"], R["yellow"], R["green"], R["kuro"], R["white"]

    # Ground contact shadow
    c.shadow_band(4, 43, 45, 45)

    # --- Front Brushed Stainless Floor Access Landing Plate (x=5..42, y=34..43) ---
    c.frame(5, 34, 42, 43, st[0])
    draw_brushed_steel(c, 6, 35, 41, 41, dark_shift=0)
    # Machined anti-slip horizontal ribs & panel seam on landing plate
    for ry in (36, 38, 40):
        c.hline(13, 34, ry, st[3])
    c.vline(23, 35, 41, st[3])
    c.vline(24, 35, 41, st[6])
    # Front 1px threshold bevel & 1px base lip
    c.hline(6, 41, 41, st[6])
    c.hline(6, 41, 42, st[2])
    # Corner mounting bolts on floor plate
    for bx in (14, 33):
        c.set(bx, 35, st[2])
        c.set(bx, 40, st[2])

    # --- Bright Yellow Safety Comb Plate (x=13..34, y=31..34) ---
    c.rect(13, 31, 34, 33, yl[4])
    c.hline(13, 34, 33, yl[5])
    # Interlocking comb teeth engaging the moving step grooves
    for tx in range(14, 34, 2):
        c.set(tx, 31, yl[2])
        c.set(tx + 1, 31, yl[5])
        c.set(tx, 32, yl[3])

    # --- Receding Horizontal Escalator Steps Descending Away (x=13..34, y=9..30) ---
    # Strictly horizontal & parallel 3/4 orthographic steps descending into the lower level pit
    c.rect(12, 8, 35, 30, kr[0])
    # Deep lower stairway destination shadow at top (y=9..13)
    c.rect(13, 9, 34, 13, kr[1])
    c.hline(14, 33, 10, kr[0])
    # Visible descending steps from comb plate (y=30) receding away toward y=12
    steps = [
        # (y_top, y_bot, tread_shade, cleat_shade, yellow_idx)
        (27, 30, kr[3], st[3], 4),
        (23, 26, kr[2], st[2], 4),
        (19, 22, kr[2], kr[4], 3),
        (15, 18, kr[1], kr[3], 2),
        (12, 14, kr[0], kr[2], 1),
    ]
    for yt, yb, tread_c, cleat_c, yi in steps:
        c.rect(13, yt, 34, yb, tread_c)
        # Cleated metal vertical grooves
        for gx in range(15, 33, 2):
            c.vline(gx, yt + 1, yb, cleat_c)
        # Iconic yellow safety border along step nosing and left/right edges!
        c.hline(13, 34, yt, yl[yi])
        c.vline(13, yt, yb, yl[yi])
        c.vline(34, yt, yb, yl[yi])
        # Step riser shadow directly below nosing
        if yb < 30:
            c.hline(14, 33, yb, kr[0])

    # Glowing green skirt safety brush LEDs along inner step wall!
    for sy in range(16, 31, 3):
        c.set(12, sy, gr[4])
        c.set(35, sy, gr[4])

    # --- Left & Right Stainless + Tempered Glass Balustrades & Moving Black Handrails ---
    # Left balustrade: x=4..12, Right balustrade: x=35..43 (strictly vertical outer walls!)
    for side, (bx0, bx1) in enumerate([(4, 12), (35, 43)]):
        # Outer dark contour
        c.frame(bx0, 7, bx1, 42, kr[0])
        # Brushed stainless side decking & lower bullnose housing (y=21..41)
        draw_brushed_steel(c, bx0 + 1, 21, bx1 - 1, 41, dark_shift=0 if side == 0 else 1)
        c.vline(bx0 + 1, 21, 41, st[6])
        c.vline(bx1 - 1, 21, 41, st[2])

        # Tempered glass inner balustrade cheek visible at upper-mid zone (y=11..22)
        gx0 = bx0 + 2 if side == 0 else bx0 + 1
        gx1 = bx1 - 1 if side == 0 else bx1 - 2
        draw_glass_pane(c, gx0, 11, gx1, 21, bright=True)

        # Moving Black Rubber Handrail Belt!
        # Runs along the 3/4 top deck (y=6..20) and loops smoothly around the front curved newel (y=20..34)
        hx0 = bx0 + 2
        hx1 = bx1 - 2
        # Rear handrail anchor cap
        c.rect(hx0 - 1, 6, hx1 + 1, 8, st[4])
        c.hline(hx0 - 1, hx1 + 1, 6, kr[0])
        # Moving black rubber belt top surface (y=7..22)
        c.rect(hx0, 7, hx1, 23, kr[1])
        c.vline(hx0, 7, 23, kr[4])      # glossy left rubber sheen
        c.vline(hx0 + 1, 8, 21, kr[5])  # bright specular rubber highlight
        c.vline(hx1, 7, 23, kr[0])      # right rubber shadow
        # Front bullnose curve where black handrail loops over and returns underneath (y=22..27)
        c.hline(hx0, hx1, 22, kr[6])    # bright crest of the front handrail curve!
        c.hline(hx0, hx1, 23, kr[4])
        c.hline(hx0, hx1, 24, kr[2])
        c.hline(hx0, hx1, 25, kr[0])
        # Stainless handrail entry throat collar at y=26
        c.hline(bx0 + 1, bx1 - 1, 26, st[5])

        # Front Newel Post Status LED Window (y=28..38, 7px outer / 5px inner for razor-sharp 5px arrow!)
        lx0, lx1 = bx0 + 1, bx1 - 1
        c.rect(lx0, 28, lx1, 38, kr[0])
        c.rect(lx0 + 1, 29, lx1 - 1, 37, kr[1])
        # Glowing 5px-wide GREEN GO-ARROW pointing onto the escalator landing
        arrow_rows = [
            "..W..",
            "..G..",
            "..G..",
            "LGGGL",
            ".GGG.",
            "..G..",
        ]
        c.bitmap(lx0 + 1, 30, arrow_rows, {"W": wh[6], "G": gr[5], "L": gr[4]})

        # Stainless base kickplate at bottom of newel post (y=39..41)
        c.hline(bx0 + 1, bx1 - 1, 39, st[4])
        c.hline(bx0 + 1, bx1 - 1, 41, st[2])

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c12-elevator-doors-st (2x3 = 32x48, Class A)
# Brushed stainless-steel passenger elevator doorway with glowing amber floor
# indicator above and up/down call buttons
# ---------------------------------------------------------------------------
def gen_elevator_doors_st() -> Canvas:
    c = Canvas(32, 48)
    st, gl, kr, yl, og, bl, wh = (
        R["steel"], R["glass"], R["kuro"], R["yellow"], R["orange"], R["blue"], R["white"]
    )

    # Ground contact shadow
    c.shadow_band(3, 45, 30, 46)

    # Outer Class A portal casing (x=2..29, y=3..44) — strictly vertical left/right walls!
    c.frame(2, 3, 29, 44, st[0])

    # --- 7px deep 3/4 Top Architectural Deck (y=3..9) + 1px bright front edge (y=10) + 1px eave shadow (y=11) ---
    c.rect(3, 4, 28, 9, st[5])
    c.hline(3, 28, 4, st[4])
    c.hline(4, 25, 5, st[6])  # top-left warm highlight band
    # Subtle top inspection hatch seam on elevator shaft header
    c.frame(8, 5, 23, 8, st[4])
    c.hline(3, 28, 10, st[6])  # 1px crisp front edge
    c.hline(3, 28, 11, st[1])  # 1px under-eave shadow

    # --- Front Stainless Portal Surround (y=12..43, x=3..28) ---
    draw_brushed_steel(c, 3, 12, 28, 43, dark_shift=0)
    c.vline(3, 12, 43, st[6])   # lit left outer frame edge
    c.vline(28, 12, 43, st[3])  # shaded right outer frame edge

    # --- Upper Transom Header with Glowing Amber Floor Indicator (y=13..18) ---
    # Blue wheelchair accessibility emblem on left of transom (x=4..7, y=13..16)
    c.rect(4, 13, 7, 16, bl[3])
    c.set(5, 13, wh[6])
    c.vline(5, 14, 15, wh[6])
    c.set(6, 15, wh[6])
    c.set(5, 16, bl[5])

    # Dark LED floor indicator display bezel (x=9..24, y=13..18)
    c.rect(9, 13, 24, 18, kr[0])
    # Glowing amber up-arrow (x=10..12) + crisp 5px-tall 'B1' floor digits (x=15..22)
    b1_rows = [
        ".Y...YY..Y.",
        "YYY..Y.O.YY",
        ".O...YY...Y",
        ".....Y.O..Y",
        ".....YY..YY",
    ]
    c.bitmap(10, 13, b1_rows, {"Y": yl[5], "O": og[4]})

    # --- Recessed Doorway Jamb & Center-Parting Twin Stainless Doors (x=5..24, y=20..43) ---
    c.frame(5, 20, 24, 43, st[1])
    c.hline(6, 23, 21, st[2])  # deep top jamb soffit shadow
    c.vline(6, 21, 43, st[2])  # inner left jamb reveal

    # Left Door Leaf (x=7..14, y=22..42) & Right Door Leaf (x=16..23, y=22..42)
    draw_brushed_steel(c, 7, 22, 14, 42, dark_shift=0)
    draw_brushed_steel(c, 16, 22, 23, 42, dark_shift=1)
    # Crisp center parting rubber door seam at x=15
    c.vline(15, 22, 42, kr[0])
    c.vline(14, 22, 42, st[3])
    c.vline(16, 22, 42, st[5])

    # Slim vertical safety vision glass windows in both elevator doors (iconic Korean metro elevator!)
    for wx0 in (10, 18):
        c.frame(wx0 - 1, 24, wx0 + 2, 36, st[2])
        draw_glass_pane(c, wx0, 25, wx0 + 1, 35, bright=True)
        # Warm lit elevator cab interior hint inside glass
        c.set(wx0, 26, yl[5])
        c.set(wx0 + 1, 34, gl[1])

    # Lower stainless door kickplate band & grooved aluminum floor sill track
    c.hline(7, 14, 41, st[3])
    c.hline(16, 23, 41, st[2])
    c.hline(6, 23, 43, st[4])
    for sx in range(7, 23, 2):
        c.set(sx, 43, st[2])

    # --- Right Jamb Up/Down Call Button Faceplate (x=25..27, y=28..35) ---
    c.rect(25, 28, 27, 35, st[2])
    c.rect(26, 29, 26, 34, st[6])
    c.set(26, 30, yl[5])  # glowing amber UP call button pressed!
    c.set(26, 31, og[4])
    c.set(26, 33, kr[2])  # unlit DOWN button

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c12-subway-vending-2 (3x3 = 48x48, Class A)
# Side-by-side white-and-red cold canned beverage vending machine and
# paper-cup hot coffee vending machine
# ---------------------------------------------------------------------------
def gen_subway_vending_2() -> Canvas:
    c = Canvas(48, 48)
    wh, cw, rd, cr, ch, kr, st, gl, yl, og, gr, bl, pk = (
        R["white"], R["coolwhite"], R["red"], R["cream"], R["cha"], R["kuro"],
        R["steel"], R["glass"], R["yellow"], R["orange"], R["green"], R["blue"], R["pink"]
    )

    # Ground contact shadow beneath both machines
    c.shadow_band(3, 45, 46, 46)

    # =======================================================================
    # LEFT MACHINE (x=2..25, y=4..44): White & Red Cold Canned Drink Vending
    # =======================================================================
    c.frame(2, 4, 25, 44, kr[0])

    # 6px deep 3/4 Top Deck (y=4..9) + 1px front edge (y=10) + 1px eave shadow (y=11)
    c.rect(3, 5, 24, 9, wh[5])
    c.hline(3, 24, 5, wh[4])
    c.rect(21, 5, 24, 9, rd[3])  # red right livery wrap on roof
    c.rect(6, 6, 16, 7, cw[2])   # top exhaust vent grille
    c.hline(3, 20, 10, wh[6])    # crisp bright white front roof edge
    c.hline(21, 24, 10, rd[4])   # crisp bright red front roof edge
    c.hline(3, 20, 11, cw[1])    # eave shadow
    c.hline(21, 24, 11, rd[1])

    # Main Front Cabinet Body (y=12..43)
    c.rect(3, 12, 20, 32, wh[5])
    c.vline(3, 12, 32, wh[6])    # warm left highlight
    c.rect(21, 12, 24, 43, rd[3])
    c.vline(24, 12, 43, rd[1])   # shaded right red edge
    # Lower red skirt fascia (y=32..43, x=3..24)
    c.rect(3, 32, 24, 43, rd[3])
    c.hline(3, 24, 32, rd[4])
    # Dynamic white/pink refreshing wave stripe across lower red panel
    c.hline(3, 12, 33, wh[6])
    c.hline(10, 20, 34, wh[5])

    # Illuminated Glass Sample Display Window (x=4..18, y=13..30)
    c.frame(4, 13, 18, 30, cw[1])
    c.rect(5, 14, 17, 29, cw[5])  # bright backlit interior

    # 3 Shelves of colorful miniature drink cans & PET bottles!
    # Shelf 1 (y=14..18): Blue sports bottles, green tea, red cola
    shelf1_cols = [bl[4], bl[3], gr[4], gr[3], rd[3], rd[4]]
    for i, col in enumerate(shelf1_cols):
        cx = 5 + i * 2
        c.vline(cx, 15, 17, col)
        c.set(cx, 14, wh[6])  # bottle cap / can rim
        c.vline(cx + 1, 15, 17, cw[4])
    c.hline(5, 17, 18, st[3])
    for bx in range(5, 17, 2):
        c.set(bx, 18, rd[4] if bx >= 13 else bl[4])  # tiny push buttons!

    # Shelf 2 (y=19..23): Orange juice, lemon soda, peach pink tea
    shelf2_cols = [og[4], og[3], yl[4], yl[3], pk[3], pk[4]]
    for i, col in enumerate(shelf2_cols):
        cx = 5 + i * 2
        c.vline(cx, 20, 22, col)
        c.set(cx, 21, wh[6])  # label band
        c.vline(cx + 1, 20, 22, cw[4])
    c.hline(5, 17, 23, st[3])
    for bx in range(5, 17, 2):
        c.set(bx, 23, yl[4])

    # Shelf 3 (y=24..29): Mineral water, canned coffee, cola cans
    shelf3_cols = [gl[4], gl[5], ch[3], ch[4], rd[3], bl[3]]
    for i, col in enumerate(shelf3_cols):
        cx = 5 + i * 2
        c.vline(cx, 25, 27, col)
        c.set(cx, 25, st[6])
        c.vline(cx + 1, 25, 27, cw[4])
    c.hline(5, 17, 28, st[3])
    for bx in range(5, 17, 2):
        c.set(bx, 28, rd[4] if bx >= 9 else gr[4])

    # Subtle diagonal glass sheen over drink window
    c.set(6, 15, wh[6])
    c.set(7, 16, wh[6])
    c.set(8, 17, wh[6])

    # Right Payment & Selection Control Strip (x=19..23, y=14..31)
    c.rect(19, 14, 23, 30, kr[1])
    c.hline(20, 22, 15, rd[4])   # glowing red price LED '1500'
    c.rect(20, 17, 22, 19, bl[4])  # glowing blue T-money / IC card tap pad
    c.set(21, 18, wh[6])
    c.hline(20, 22, 21, gr[4])   # glowing green bill slot indicator
    c.set(21, 23, st[5])         # coin slot
    c.rect(20, 26, 21, 28, kr[0])  # coin return pocket

    # Recessed Bottom Can Delivery Chute Flap (x=6..18, y=36..41)
    c.frame(6, 36, 18, 41, rd[0])
    c.rect(7, 37, 17, 40, kr[1])
    c.hline(7, 17, 37, kr[0])
    c.hline(8, 16, 38, st[4])    # clear/stainless push-flap bar
    # Leveling feet
    c.hline(4, 7, 44, kr[1])
    c.hline(20, 23, 44, kr[1])

    # =======================================================================
    # RIGHT MACHINE (x=26..45, y=5..44): Paper-Cup Hot Coffee Vending Machine
    # =======================================================================
    c.frame(26, 5, 45, 44, ch[0])

    # 6px deep 3/4 Top Deck (y=5..10) + 1px front edge (y=11) + 1px eave shadow (y=12)
    c.rect(27, 6, 44, 10, cr[4])
    c.hline(27, 44, 6, cr[3])
    c.rect(30, 7, 38, 8, ch[3])  # top steam exhaust vent
    c.hline(27, 44, 11, cr[6])   # 1px crisp front edge
    c.hline(27, 44, 12, ch[2])   # 1px eave shadow

    # Warm Cream & Espresso-Brown Front Cabinet Body (y=13..43)
    c.rect(27, 13, 44, 43, cr[5])
    c.vline(27, 13, 43, cr[6])   # left highlight
    c.vline(44, 13, 43, cr[3])   # right shade
    # Rich espresso brown side trims & lower band
    c.rect(27, 13, 44, 15, ch[3])
    c.hline(28, 43, 14, og[4])   # warm golden-amber header stripe
    c.rect(27, 31, 44, 43, ch[3])
    c.vline(44, 31, 43, ch[1])

    # Illuminated Upper Coffee Menu Poster & Cup Illustration (x=28..43, y=16..24)
    c.frame(28, 16, 43, 24, ch[2])
    c.rect(29, 17, 42, 23, cr[6])
    # Cute pixel steaming white coffee cup on left (x=30..34, y=18..22)
    c.set(31, 17, og[4])         # warm steam wisp
    c.set(33, 18, og[4])
    c.rect(30, 19, 33, 21, wh[6])  # porcelain cup
    c.hline(31, 32, 19, ch[3])     # dark roast coffee surface
    c.set(34, 20, wh[5])           # cup handle
    c.hline(30, 33, 22, cr[3])     # saucer
    # 2 rows of glowing hot/ice coffee selection buttons on right (x=36..41, y=18..22)
    for bx in (36, 38, 40):
        c.set(bx, 18, og[4])       # hot milk/black coffee buttons
        c.set(bx, 19, rd[3])
        c.set(bx, 21, bl[4] if bx == 40 else yl[4])  # cocoa / ice coffee
        c.set(bx, 22, ch[4])

    # Middle Payment & Price LED Bar (x=28..43, y=26..30)
    c.rect(28, 26, 43, 29, kr[1])
    c.hline(29, 32, 27, og[4])     # '400' glowing amber LED
    c.rect(35, 27, 37, 28, bl[4])  # T-money card reader
    c.set(40, 27, gr[4])           # Ready green LED
    c.set(41, 27, st[5])           # 100-won coin slot

    # Recessed Illuminated Paper-Cup Dispensing Alcove (x=31..40, y=33..41)
    c.frame(30, 33, 41, 41, ch[1])
    c.rect(31, 34, 40, 40, kr[1])
    c.hline(31, 40, 34, yl[5])     # warm interior cup-lamp glow at top of alcove!
    # Tiny dispensed white paper coffee cup waiting inside! (x=34..37, y=36..39)
    c.hline(34, 37, 36, wh[6])
    c.rect(35, 37, 36, 39, wh[5])
    c.set(35, 37, og[4])           # sleeve band on paper cup
    c.hline(31, 40, 40, st[4])     # stainless drip grate

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c12-metro-ad-lightbox (3x2 = 48x32, Class B)
# Glowing backlit subway corridor billboard lightbox showcasing a vibrant
# pastel pop-concert/birthday poster ad
# ---------------------------------------------------------------------------
def gen_metro_ad_lightbox() -> Canvas:
    c = Canvas(48, 32)
    st, kr, wh, cw, pk, bl, nv, gl, yl, og, kn, rd, gr = (
        R["steel"], R["kuro"], R["white"], R["coolwhite"], R["pink"], R["blue"],
        R["navy"], R["glass"], R["yellow"], R["orange"], R["kinari"], R["red"], R["green"]
    )

    # Wall/floor drop shadow under slim wall-mounted lightbox
    c.rect(4, 29, 46, 30, R["pavement"][0])
    c.vline(46, 6, 29, R["pavement"][0])

    # Class B Slim Brushed-Aluminum Lightbox Frame (x=2..45, y=3..28)
    # Slim 2px 3/4 top edge (y=3..4) + 1px bright front rim (y=5) — NO bulky 6px Class-A roof!
    c.frame(2, 3, 45, 28, kr[0])
    c.hline(3, 44, 3, st[4])
    c.hline(3, 44, 4, st[5])
    c.hline(3, 44, 5, st[6])   # crisp 1px front aluminum bezel top edge
    c.vline(3, 5, 27, st[6])   # left aluminum bezel
    c.vline(44, 5, 27, st[3])  # right aluminum bezel
    c.hline(3, 44, 27, st[4])  # bottom aluminum bezel
    # Tiny metro ad frame number plaque at bottom-right frame
    c.hline(40, 42, 27, yl[4])

    # --- Glowing Backlit Poster Canvas (x=4..43, y=6..26, 40x21 px) ---
    # Bright inner LED halo edge
    c.frame(4, 6, 43, 26, wh[6])

    # Left half (x=5..22, y=7..25): Dreamy Pastel Stage Sky/Pink Gradient Backdrop + Pop Idol Portrait!
    for y in range(7, 26):
        for x in range(5, 23):
            if y < 11:
                col = bl[4] if (x + y) % 3 else gl[5]
            elif y < 16:
                col = gl[6] if (x + y) % 2 == 0 else pk[5]
            else:
                col = pk[4] if (x + y) % 3 == 0 else pk[5]
            c.set(x, y, col)

    # Right half (x=23..42, y=7..25): Glowing Pastel Cream-Pink Celebration Poster Field
    c.rect(23, 7, 42, 25, wh[6])
    c.rect(23, 7, 42, 11, pk[4])
    c.hline(23, 42, 12, pk[5])
    c.rect(23, 22, 42, 25, gl[6])

    # Sparkling concert stage stars on left backdrop
    for sx, sy, scol in [(6, 8, wh[6]), (7, 9, yl[5]), (20, 8, yl[5]), (21, 13, wh[6]), (6, 17, wh[6])]:
        c.set(sx, sy, scol)

    # Stylized Pop-Idol / Singer Bust Portrait (x=8..20, y=8..25)
    idol_rows = [
        "....NNNNN....",
        "...NNHHNNN...",
        "..NNHHHHNNN..",
        "..NHKSSSKHN..",
        "..NKESKSEKN..",
        "..NKSSSSSKN..",
        "...NKSMSSKN..",
        "....NKKKNN...",
        "...PPWWWWPP..",
        "..PPPWRRWPPP.",
        ".PPPPWWWWPPPP",
        ".PPPPWWWWPPPP",
        ".PPPP.WW.PPPP",
        "......WW..MM.",
        ".....WWWW.MM.",
        ".....WWWW.S..",
        "....PPPPPP...",
    ]
    c.bitmap(8, 9, idol_rows, {
        "N": nv[2],   # deep navy-indigo idol hair contour
        "H": nv[4],   # lavender-blue hair highlight
        "K": kn[3],   # soft skin contour
        "S": kn[5],   # bright warm skin
        "E": nv[1],   # sparkling idol eyes
        "M": pk[3],   # coral smile / mic accent
        "P": pk[3],   # pastel stage jacket
        "W": wh[6],   # crisp white stage blouse
        "R": rd[4],   # ribbon tie
    })
    # Silver microphone & floating pink heart beside idol
    c.rect(18, 21, 19, 22, st[6])
    c.vline(18, 23, 25, st[3])
    # Floating pixel heart at (x=20..22, y=15..17)
    c.set(20, 15, pk[3])
    c.set(22, 15, pk[3])
    c.hline(20, 22, 16, pk[3])
    c.set(21, 17, pk[3])

    # Right Poster Typography & Birthday/Concert Graphics (x=24..41)
    # Top Coral Ribbon: crisp pixel 'HAPPY' / star crown header (y=8..10)
    header_rows = [
        "W.W.WWW.WW..WW..W.W",
        "WWW.WWW.WW..WW...W.",
        "W.W.W.W.W...W....W.",
    ]
    c.bitmap(24, 8, header_rows, {"W": wh[6]})

    # Bold Navy/Magenta '12.07' Concert / Birthday Date (x=23..35, y=14..18 — 13px wide, zero overlap with cake!)
    date_rows = [
        "N.NNN..NNN.NN",
        "N...N..N.N..N",
        "N.NNN..N.N..N",
        "N.N....N.N..N",
        "N.NNN.PNNN..N",
    ]
    c.bitmap(23, 14, date_rows, {"N": nv[2], "P": pk[3]})

    # Cute Mini 2-Tier Birthday Cake with Glowing Candle on Right (x=37..42, y=13..20)
    c.set(39, 13, yl[5])          # candle flame
    c.set(40, 13, og[4])
    c.vline(39, 14, 15, pk[3])    # candle
    c.rect(38, 16, 41, 17, wh[6]) # upper cake tier
    c.hline(38, 41, 16, pk[3])    # strawberry icing
    c.rect(37, 18, 42, 20, R["cream"][5])
    c.hline(37, 42, 18, rd[4])    # berry frosting trim
    c.hline(37, 42, 20, R["cream"][3])

    # Bottom Cyan Fan-Club Station Pill Badge + Mini QR Square (y=22..25)
    c.rect(24, 23, 35, 24, bl[4])
    c.hline(25, 33, 23, wh[6])
    # Mini 3x3 QR code at x=38..40, y=22..24
    c.rect(38, 22, 40, 24, kr[1])
    c.set(39, 23, wh[6])
    c.set(40, 22, wh[6])

    # Diagonal glass reflection streak across top-left of backlit glass
    for i in range(6):
        c.set(5 + i, 12 - i, wh[6])
        c.set(8 + i, 12 - i, gl[6])

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c12-gasmask-cab-sub (2x3 = 32x48, Class A)
# Bright green-and-yellow metro safety cabinet behind glass filled with boxed
# emergency smoke-escape gas masks
# ---------------------------------------------------------------------------
def gen_gasmask_cab_sub() -> Canvas:
    c = Canvas(32, 48)
    gr, yl, st, gl, wh, kr, rd, og = (
        R["green"], R["yellow"], R["steel"], R["glass"], R["white"], R["kuro"], R["red"], R["orange"]
    )

    # Ground contact shadow
    c.shadow_band(4, 45, 29, 46)

    # Outer Class A Safety Cabinet Silhouette (x=3..28, y=4..44) — strictly vertical left/right walls!
    c.frame(3, 4, 28, 44, gr[0])

    # --- 6px deep 3/4 Top Cabinet Deck (y=4..9) + 1px front lip (y=10) + 1px eave shadow (y=11) ---
    c.rect(4, 5, 27, 9, gr[4])
    c.hline(4, 27, 5, gr[3])
    c.hline(5, 22, 6, gr[5])   # warm top-left sheen
    # Glowing green emergency location dome lamp mounted on top deck (x=14..17, y=3..6)
    c.rect(14, 3, 17, 5, gr[5])
    c.hline(15, 16, 3, wh[6])
    c.hline(14, 17, 6, st[4])
    c.hline(4, 27, 10, gr[5])  # 1px crisp front edge
    c.hline(4, 27, 11, gr[1])  # 1px eave shadow

    # --- High-Visibility Green & Yellow Emergency Header (y=12..17) ---
    c.rect(4, 12, 27, 16, gr[3])
    c.vline(4, 12, 38, gr[4])  # lit left frame post
    c.vline(27, 12, 38, gr[2]) # shaded right frame post
    # Crisp white safety cross badge on left (x=6..8, y=13..15)
    c.hline(6, 8, 14, wh[6])
    c.vline(7, 13, 15, wh[6])
    # Bold yellow/white 'EMERGENCY MASK' header bar (x=10..25, y=13..15)
    c.hline(10, 24, 13, yl[5])
    c.hline(10, 22, 15, wh[6])
    # Yellow-and-dark hazard chevron safety stripe at y=17!
    for hx in range(4, 28):
        c.set(hx, 17, yl[4] if (hx // 2) % 2 == 0 else kr[1])

    # --- Twin-Door Clear Glass Cabinet Window Housing Boxed Gas Masks (x=5..26, y=18..37) ---
    c.frame(5, 18, 26, 37, yl[3])
    c.rect(6, 19, 25, 36, gl[1])  # deep dark glass cabinet interior

    # 3 Steel Shelves Inside (y=24, y=30, y=36) stocked with Boxed Smoke-Escape Gas Masks!
    for sy in (24, 30):
        c.hline(6, 25, sy, st[4])

    # Shelf 1 (y=20..23): 4 neat yellow-and-white boxed smoke-escape gas masks
    for bx in (7, 11, 17, 21):
        c.rect(bx, 20, bx + 2, 23, yl[4])
        c.hline(bx, bx + 2, 20, wh[6])
        c.set(bx + 1, 22, gr[3])  # green mask emblem on box

    # Shelf 2 (y=26..29): 4 neat orange/silver vacuum-foil gas mask boxes
    for bx in (7, 11, 17, 21):
        c.rect(bx, 26, bx + 2, 29, wh[5])
        c.hline(bx, bx + 2, 26, og[4])
        c.set(bx + 1, 28, kr[2])

    # Shelf 3 (y=32..35): Emergency red fire/rescue flashlights + 2 reserve mask canisters
    c.rect(7, 32, 9, 35, rd[4])    # emergency red rescue lantern/kit
    c.set(8, 32, wh[6])
    c.rect(11, 32, 13, 35, yl[4])
    c.set(12, 33, gr[3])
    c.rect(17, 32, 19, 35, yl[4])
    c.set(18, 33, gr[3])
    c.rect(21, 32, 23, 35, st[5])  # silver oxygen/filter canister
    c.hline(21, 23, 33, rd[3])

    # Center Vertical Stainless Door Mullion & Chrome Latch Handle (x=15..16, y=19..36)
    c.vline(15, 19, 36, st[5])
    c.vline(16, 19, 36, st[2])
    c.rect(14, 27, 17, 28, st[6])  # dual door handle

    # Crisp diagonal glass reflection streaks on both glass doors
    for d in range(3):
        c.set(7 + d, 22 - d, gl[6])
        c.set(18 + d, 23 - d, gl[5])

    # --- Lower Safety-Yellow Base Drawer & Plinth (y=38..43) ---
    c.rect(4, 38, 27, 42, yl[4])
    c.hline(4, 27, 38, yl[5])
    c.vline(27, 38, 42, yl[2])
    # Green safety instruction decal strip on lower yellow panel
    c.rect(7, 40, 24, 41, gr[3])
    c.hline(9, 15, 40, wh[6])
    # Dark steel plinth base at y=43
    c.hline(4, 27, 43, st[2])

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c12-phone-charge-ksk (1x3 = 16x48, Class A)
# Slim white-and-cyan transit lounge smartphone locker charging tower with
# tiny transparent charging cubbies
# ---------------------------------------------------------------------------
def gen_phone_charge_ksk() -> Canvas:
    c = Canvas(16, 48)
    cw, wh, gl, tl, kr, st, gr, og, yl, pk, bl = (
        R["coolwhite"], R["white"], R["glass"], R["teal"], R["kuro"],
        R["steel"], R["green"], R["orange"], R["yellow"], R["pink"], R["blue"]
    )

    # Ground contact shadow
    c.shadow_band(2, 45, 15, 46)

    # Outer Class A Slim Kiosk Tower (x=1..14, y=3..44) — strictly vertical outer walls!
    c.frame(1, 3, 14, 44, cw[0])

    # --- 5px deep 3/4 Top Deck (y=3..7) + 1px front lip (y=8) + 1px eave shadow (y=9) ---
    c.rect(2, 4, 13, 7, cw[5])
    c.hline(2, 13, 4, cw[3])
    c.hline(2, 13, 7, tl[4])   # cyan front trim on top deck
    c.hline(2, 13, 8, wh[6])   # 1px crisp bright front edge
    c.hline(2, 13, 9, tl[1])   # 1px eave shadow

    # --- Glowing Cyan Header Crown with Lightning-Battery Icon (y=10..15) ---
    c.rect(2, 10, 13, 15, tl[3])
    c.rect(3, 11, 12, 14, gl[4])
    c.vline(2, 10, 43, wh[6])  # crisp lit white left frame
    c.vline(13, 10, 43, cw[3]) # shaded right frame
    # Crisp glowing yellow/white battery + lightning bolt icon (x=6..9, y=11..14)
    c.set(8, 11, yl[5])
    c.hline(7, 8, 12, wh[6])
    c.hline(7, 9, 13, yl[5])
    c.set(7, 14, yl[4])

    # --- Mini Touchscreen UI Bar (y=16..20) ---
    c.rect(3, 16, 12, 20, cw[5])
    c.rect(4, 17, 11, 19, kr[1])
    c.hline(5, 8, 18, gl[5])   # glowing cyan screen prompt
    c.set(10, 18, gr[5])       # active green reader dot

    # --- 6 Transparent Smartphone Charging Locker Cubbies (2 cols x 3 rows, y=21..37) ---
    c.rect(3, 21, 12, 37, cw[2])
    # Cubby coordinates: left col x=3..7, right col x=8..12; rows y=21..25, 27..31, 33..37
    cubbies = [
        # (x0, y0, status_col, phone_col)
        (3, 21, og[4], pk[4]),   # charging pink phone
        (8, 21, gr[5], None),    # available green LED
        (3, 27, gr[5], wh[6]),   # fully charged white phone
        (8, 27, og[4], bl[4]),   # charging blue phone
        (3, 33, gr[5], None),    # available green LED
        (8, 33, og[4], yl[4]),   # charging gold phone
    ]
    for cx0, cy0, led_c, ph_c in cubbies:
        c.rect(cx0, cy0, cx0 + 3, cy0 + 4, gl[1])
        c.hline(cx0, cx0 + 3, cy0, gl[3])
        c.set(cx0, cy0, led_c)        # tiny corner status LED (green=free/done, amber=charging)
        c.set(cx0 + 3, cy0 + 1, gl[6])  # clear acrylic door specular glint
        if ph_c is not None:
            # Tiny resting smartphone + white USB cord inside cubby!
            c.hline(cx0 + 1, cx0 + 2, cy0 + 3, ph_c)
            c.set(cx0 + 1, cy0 + 2, wh[5])

    # Horizontal white dividers between cubby rows
    c.hline(3, 12, 26, wh[5])
    c.hline(3, 12, 32, wh[5])
    c.vline(7, 21, 37, wh[5])

    # --- Clean White & Cyan Lower Base Cabinet (y=38..43) ---
    c.rect(3, 38, 12, 42, wh[5])
    c.hline(3, 12, 39, tl[4])  # cyan accent stripe
    c.hline(5, 10, 41, cw[3])  # lower vent Louver
    c.hline(2, 13, 43, st[2])  # dark steel plinth

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c12-subway-trash-pair (2x2 = 32x32, Class A)
# Clean silver-framed clear-acrylic anti-terror transit station waste &
# plastic-cup recycling bin pair
# ---------------------------------------------------------------------------
def gen_subway_trash_pair() -> Canvas:
    c = Canvas(32, 32)
    st, gl, cw, wh, kr, bl, og, gr, rd, ch, yl = (
        R["steel"], R["glass"], R["coolwhite"], R["white"], R["kuro"],
        R["blue"], R["orange"], R["green"], R["red"], R["cha"], R["yellow"]
    )

    # Ground contact shadow
    c.shadow_band(3, 29, 30, 30)

    # Outer Class A Dual Bin Frame (x=2..29, y=3..28) — strictly vertical outer posts!
    c.frame(2, 3, 29, 28, st[0])

    # --- 6px deep 3/4 Stainless Top Hood Deck (y=3..8) + 1px front rim (y=9) ---
    # Left Bin (x=3..15: General Waste), Right Bin (x=16..28: Cup/Bottle Recycling)
    c.rect(3, 4, 15, 8, st[5])
    c.rect(16, 4, 28, 8, st[5])
    c.hline(3, 28, 4, st[4])
    c.vline(15, 4, 27, st[2])  # center divider seam
    c.vline(16, 4, 27, st[6])

    # Left lid rectangular waste drop opening seen in 3/4 view (x=5..13, y=5..7)
    c.rect(5, 5, 13, 7, kr[0])
    c.hline(5, 13, 7, st[3])
    c.hline(5, 13, 5, og[4])   # orange waste color coding rim

    # Right lid twin circular cup/can recycling drop holes (x=18..20 & x=23..25, y=5..7)
    c.rect(18, 5, 20, 7, kr[0])
    c.rect(23, 5, 25, 7, kr[0])
    c.hline(17, 27, 5, bl[4])  # blue recycling color coding rim

    # Crisp 1px bright stainless front edge at y=9 + color-coded signage collar (y=10..12)
    c.hline(3, 28, 9, st[6])
    # Left signage band: dark charcoal + orange waste badge
    c.rect(3, 10, 14, 12, st[2])
    c.rect(7, 10, 11, 11, og[4])
    c.set(9, 10, wh[6])
    # Right signage band: vibrant blue recycling collar + white cycle dots
    c.rect(17, 10, 28, 12, bl[3])
    c.hline(21, 23, 10, wh[6])
    c.set(22, 11, gl[6])

    # --- Clear-Acrylic Anti-Terror Transparent Body (y=13..26) ---
    # Vertical brushed stainless corner frame posts (x=3, x=14..16, x=28)
    c.vline(3, 10, 27, st[6])
    c.vline(14, 13, 26, st[4])
    c.vline(17, 13, 26, st[5])
    c.vline(28, 10, 27, st[3])

    # Transparent acrylic chambers & clear vinyl bag rim (left: x=4..13, right: x=18..27, y=13..26)
    for ax0, ax1 in [(4, 13), (18, 27)]:
        # Translucent pale-blue/coolwhite acrylic interior backdrop
        c.rect(ax0, 13, ax1, 25, gl[5])
        c.rect(ax0 + 1, 14, ax1 - 1, 24, gl[6])
        # Clear plastic liner bag top gather ring at y=13..14
        c.hline(ax0, ax1, 13, wh[5])
        c.hline(ax0, ax1, 14, cw[3])
        # Inner rear stainless frame lines faintly visible through clear acrylic!
        c.vline(ax0 + 1, 15, 24, cw[4])
        c.vline(ax1 - 1, 15, 24, gl[4])

    # Visible Trash Contents Inside Left Clear Acrylic Bin (x=5..12, y=19..25):
    # Crumpled white tissues, brown paper bag, orange snack wrapper
    c.rect(5, 21, 7, 24, R["cedar"][4])  # brown paper bag
    c.set(6, 20, R["cedar"][5])
    c.rect(8, 22, 10, 25, wh[6])         # crumpled white tissue/receipt
    c.set(9, 23, cw[3])
    c.rect(10, 20, 12, 24, og[4])        # orange snack pouch
    c.set(11, 21, yl[5])
    c.hline(5, 12, 25, cw[3])

    # Visible Recyclables Inside Right Clear Acrylic Bin (x=19..26, y=18..25):
    # Clear iced-coffee takeout cups with green straw, blue PET water bottle, red soda can
    c.rect(19, 20, 20, 24, wh[6])        # takeout iced coffee cup
    c.hline(19, 20, 22, ch[4])           # iced coffee liquid
    c.vline(20, 18, 19, gr[4])           # green straw!
    c.rect(22, 19, 23, 24, bl[4])        # blue PET bottle
    c.set(22, 19, wh[6])
    c.rect(24, 21, 26, 24, rd[4])        # red cola can
    c.set(25, 21, st[6])
    c.hline(19, 26, 25, gl[4])

    # Crisp diagonal acrylic front-sheet specular highlights over contents
    for i in range(4):
        c.set(5 + i, 18 - i, wh[6])
        c.set(19 + i, 18 - i, wh[6])

    # Shared Brushed Stainless Plinth Base (y=26..27)
    c.hline(3, 28, 26, st[5])
    c.hline(3, 28, 27, st[3])

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c12-umbrella-loan-st (2x3 = 32x48, Class A)
# Modern bright-orange shared umbrella & portable power-bank rental station
# with QR screen
# ---------------------------------------------------------------------------
def gen_umbrella_loan_st() -> Canvas:
    c = Canvas(32, 48)
    og, yl, wh, cw, kr, st, gr, bl, gl = (
        R["orange"], R["yellow"], R["white"], R["coolwhite"], R["kuro"],
        R["steel"], R["green"], R["blue"], R["glass"]
    )

    # Ground contact shadow
    c.shadow_band(4, 45, 29, 46)

    # Outer Class A Kiosk Silhouette (x=3..28, y=4..44) — strictly vertical outer walls!
    c.frame(3, 4, 28, 44, og[0])

    # --- 6px deep 3/4 Bright-Orange Top Deck (y=4..9) + 1px front lip (y=10) + 1px eave shadow (y=11) ---
    c.rect(4, 5, 27, 9, og[4])
    c.hline(4, 27, 5, og[3])
    c.hline(5, 22, 6, og[5])   # warm top-left sheen
    c.hline(4, 27, 10, og[5])  # 1px crisp front edge
    c.hline(4, 27, 11, og[1])  # 1px eave shadow

    # --- Main Bright-Orange Body Frame (y=12..43, x=4..27) ---
    c.rect(4, 12, 27, 43, og[3])
    c.vline(4, 12, 43, og[5])  # lit left frame cheek
    c.vline(27, 12, 43, og[2]) # shaded right frame cheek

    # --- Upper Half: Left Umbrella/Bolt Emblem & QR Screen + Right Power-Bank Matrix (y=12..25) ---
    # Cute pixel umbrella + lightning logo header on top-left (x=6..14, y=12..15)
    c.hline(7, 11, 13, wh[6])  # tiny open umbrella dome
    c.hline(6, 12, 14, wh[6])
    c.set(9, 12, yl[5])
    c.set(9, 15, yl[5])        # handle
    c.set(14, 13, yl[5])       # lightning spark
    c.set(13, 14, yl[5])

    # Glowing QR Touchscreen (x=6..14, y=16..24)
    c.frame(5, 16, 14, 24, kr[0])
    c.rect(6, 17, 13, 23, gl[6])
    # Crisp 5x5 pixel QR code square centered on screen (x=7..11, y=18..22)
    qr_rows = [
        "KK.KK",
        "K.K.K",
        "..K..",
        "KK.K.",
        "K..KK",
    ]
    c.bitmap(7, 18, qr_rows, {"K": kr[1]})
    c.set(12, 18, og[4])       # orange UI scan button

    # Portable Power-Bank Rental Slot Matrix on Right (x=16..26, y=13..24)
    c.frame(16, 13, 26, 24, kr[0])
    c.rect(17, 14, 25, 23, kr[1])
    # 2 columns x 4 rows of docked white/green portable battery packs (1 slot empty)
    slot_ys = [15, 17, 19, 21]
    for r_idx, sy in enumerate(slot_ys):
        # Left battery column (x=18..20)
        c.hline(18, 19, sy, wh[6])
        c.set(20, sy, gr[5])  # glowing green charged LED!
        # Right battery column (x=22..24) — row 1 rented/empty dark slot
        if r_idx == 1:
            c.hline(22, 24, sy, kr[0])
        else:
            c.hline(22, 23, sy, wh[5])
            c.set(24, sy, gr[5] if r_idx != 3 else yl[5])

    # Horizontal divider bar at y=25..26
    c.hline(4, 27, 25, og[4])
    c.hline(5, 26, 26, og[1])

    # --- Lower Half: Shared Umbrella Docking Rack Bay (x=5..26, y=27..41) ---
    c.rect(5, 27, 26, 40, kr[1])
    c.hline(5, 26, 27, kr[0])

    # Brushed stainless smart-lock rail across y=30 with green slot LEDs
    c.hline(5, 26, 30, st[5])
    c.hline(5, 26, 31, st[3])

    # 5 Upright Shared Umbrellas Docked in the Slots!
    umb_specs = [
        (7, og[4], og[5], wh[6]),
        (11, yl[4], yl[5], wh[6]),
        (15, og[4], og[5], wh[6]),
        (19, bl[4], bl[5], cw[5]),
        (23, og[3], og[4], yl[5]),
    ]
    for ux, body_c, hi_c, hnd_c in umb_specs:
        # Curved J-hook umbrella handle above locking rail (y=28..29)
        c.hline(ux, ux + 1, 28, hnd_c)
        c.set(ux + 1, 29, hnd_c)
        # Green unlock LED dot on the stainless locking rail
        c.set(ux, 30, gr[5])
        # Folded vertical umbrella canopy neatly strapped (y=32..39)
        c.vline(ux, 32, 39, hi_c)
        c.vline(ux + 1, 32, 39, body_c)
        c.set(ux, 35, wh[6])       # white strap band around folded umbrella!
        c.set(ux + 1, 35, wh[5])
        c.set(ux + 1, 40, st[4])   # metal ferrule tip resting in drip tray

    # Stainless rainwater drip grate & bright-orange base skirt (y=41..43)
    c.hline(5, 26, 41, st[4])
    for dx in range(6, 26, 2):
        c.set(dx, 41, st[2])
    c.hline(4, 27, 42, og[4])
    c.hline(4, 27, 43, og[2])

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c12-transit-help-ph (1x3 = 16x48, Class A)
# High-visibility yellow-and-red subway emergency call pillar with flashing
# beacon, speaker grille, and SOS button
# ---------------------------------------------------------------------------
def gen_transit_help_ph() -> Canvas:
    c = Canvas(16, 48)
    yl, rd, og, st, kr, wh, gr = (
        R["yellow"], R["red"], R["orange"], R["steel"], R["kuro"], R["white"], R["green"]
    )

    # Ground contact shadow
    c.shadow_band(2, 45, 15, 46)

    # Outer Class A Emergency Pillar (x=1..14, y=6..44) — strictly vertical left/right walls!
    c.frame(1, 6, 14, 44, yl[0])

    # --- 5px deep 3/4 Safety-Yellow Top Deck (y=6..10) + 1px front lip (y=11) + 1px eave shadow (y=12) ---
    c.rect(2, 7, 13, 10, yl[4])
    c.hline(2, 13, 7, yl[3])
    c.hline(2, 13, 11, yl[5])  # 1px crisp front edge
    c.hline(2, 13, 12, rd[1])  # 1px eave shadow

    # --- Glowing Red Flashing Strobe Beacon Mounted on Center of Top Deck (x=5..10, y=2..8) ---
    c.frame(5, 2, 10, 7, rd[0])
    c.rect(6, 3, 9, 6, rd[4])
    c.rect(7, 4, 8, 5, og[5])  # blazing hot beacon core
    c.set(6, 3, wh[6])         # bright specular lens flash
    c.hline(5, 10, 7, st[5])   # stainless strobe base ring sitting on the 3/4 top deck!
    c.hline(6, 9, 8, st[3])

    # --- Bold Crimson 'SOS' Header Band (y=13..19) ---
    c.rect(2, 13, 13, 19, rd[3])
    c.vline(2, 13, 19, rd[4])
    c.vline(13, 13, 19, rd[2])
    # Crisp white pixel 'SOS' lettering with hollow 'O' (x=3..12, y=14..18)
    sos_rows = [
        "WW.WWWW.WW",
        "W..W..W.W.",
        "WW.W..W.WW",
        ".W.W..W..W",
        "WW.WWWW.WW",
    ]
    c.bitmap(3, 14, sos_rows, {"W": wh[6]})

    # --- High-Visibility Safety-Yellow Main Body & Brushed Steel Intercom Plate (y=20..36) ---
    c.rect(2, 20, 13, 36, yl[4])
    c.vline(2, 20, 36, yl[5])  # warm lit left edge
    c.vline(13, 20, 36, yl[2]) # shaded right edge

    # Recessed brushed stainless intercom faceplate (x=4..11, y=21..34)
    c.frame(4, 21, 11, 34, st[2])
    c.rect(5, 22, 10, 33, st[5])

    # Perforated Speaker & Microphone Grille (x=5..10, y=22..25)
    for gy in (23, 25):
        for gx in (6, 8, 9):
            c.set(gx, gy, kr[1])
    c.set(7, 24, kr[1])

    # CCTV pinhole camera & green power LED (y=27)
    c.set(6, 27, kr[0])
    c.set(9, 27, gr[5])

    # Big Glowing Red Mushroom SOS Push-Button (x=6..9, y=29..32)
    c.frame(6, 29, 9, 32, yl[5])   # yellow protective collar ring
    c.rect(7, 30, 8, 31, rd[4])    # red SOS button cap
    c.set(7, 30, og[5])            # button highlight

    # --- Lower Red/Yellow Hazard Chevron Stripes & Heavy Bolted Steel Base Flange (y=37..44) ---
    for y in range(37, 41):
        for x in range(2, 14):
            c.set(x, y, yl[4] if ((x + y) // 2) % 2 == 0 else rd[3])

    # Heavy bolted steel base flange (x=1..14, y=41..44)
    c.frame(1, 41, 14, 44, st[0])
    c.hline(2, 13, 41, st[5])
    c.hline(2, 13, 42, st[6])
    c.hline(2, 13, 43, st[3])
    c.set(3, 42, st[2])
    c.set(12, 42, st[2])

    return c


SPRITES = [
    ("mo2k-c12-subway-canopy-ent", "3x3 Class C", "Subway Canopy Ent & Line-2 Totem", gen_subway_canopy_ent),
    ("mo2k-c12-escalator-landing", "3x3 Class C", "Escalator Portal & Yellow Comb", gen_escalator_landing),
    ("mo2k-c12-elevator-doors-st", "2x3 Class A", "Stainless Elevator & Amber LED", gen_elevator_doors_st),
    ("mo2k-c12-subway-vending-2",  "3x3 Class A", "Drink & Paper-Cup Coffee Vending", gen_subway_vending_2),
    ("mo2k-c12-metro-ad-lightbox", "3x2 Class B", "Backlit Idol Birthday Ad Box", gen_metro_ad_lightbox),
    ("mo2k-c12-gasmask-cab-sub",   "2x3 Class A", "Metro Gas-Mask Safety Cabinet", gen_gasmask_cab_sub),
    ("mo2k-c12-phone-charge-ksk",  "1x3 Class A", "Phone Locker Charging Tower", gen_phone_charge_ksk),
    ("mo2k-c12-subway-trash-pair", "2x2 Class A", "Clear-Acrylic Security Bins", gen_subway_trash_pair),
    ("mo2k-c12-umbrella-loan-st",  "2x3 Class A", "Orange Umbrella & Battery Loan", gen_umbrella_loan_st),
    ("mo2k-c12-transit-help-ph",   "1x3 Class A", "Yellow-Red SOS Intercom Pillar", gen_transit_help_ph),
]


def build_preview_4x(rendered: list[tuple[str, str, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    card_w = 248
    card_h = 282
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * 12
    sheet_h = header_h + pad + rows * card_h + (rows - 1) * 12 + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 26, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c12_b02 (Subway Safety, Convenience, Vending & Entrance 10) @ 4x + 1x | fable-city.json",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, meta, desc, im) in enumerate(rendered):
        r = idx // cols
        col_i = idx % cols
        cx = pad + col_i * (card_w + 12)
        cy = header_h + r * (card_h + 12)

        draw.rounded_rectangle([cx, cy, cx + card_w, cy + card_h], radius=6, fill=(42, 40, 56, 255), outline=(84, 76, 104, 255))

        # Checkerboard stage for 4x sprite
        stage_x, stage_y = cx + 10, cy + 10
        stage_w, stage_h = card_w - 20, 208
        for ty in range(stage_y, stage_y + stage_h, 8):
            for tx in range(stage_x, stage_x + stage_w, 8):
                chk = (54, 52, 68, 255) if ((tx // 8 + ty // 8) % 2 == 0) else (46, 44, 60, 255)
                draw.rectangle([tx, ty, min(tx + 7, stage_x + stage_w), min(ty + 7, stage_y + stage_h)], fill=chk)

        up = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        ox = stage_x + (stage_w - up.width) // 2
        oy = stage_y + (stage_h - up.height) // 2
        sheet.alpha_composite(up, (ox, oy))

        # Dedicated 1x inset box at bottom-right of metadata footer (never overlaps 4x art!)
        box_1x_x = cx + card_w - 58
        box_1x_y = cy + 224
        draw.rectangle([box_1x_x, box_1x_y, box_1x_x + 50, box_1x_y + 50], fill=(34, 32, 46, 255), outline=(72, 68, 90, 255))
        sheet.alpha_composite(im, (box_1x_x + (50 - im.width) // 2, box_1x_y + (50 - im.height) // 2))

        draw.text((cx + 8, cy + 225), sid, fill=(252, 250, 244, 255), font=font)
        draw.text((cx + 8, cy + 241), f"{meta} ({im.width}x{im.height})", fill=(160, 220, 160, 255), font=font)
        draw.text((cx + 8, cy + 257), desc, fill=(196, 202, 214, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, Image.Image]] = []
    for sid, meta, desc, fn in SPRITES:
        canvas = fn()
        out_file = PIECES_DIR / f"{sid}.png"
        canvas.save(out_file)
        rendered.append((sid, meta, desc, canvas.img))
        print(f"Wrote {out_file.relative_to(ROOT)} ({canvas.w}x{canvas.h})")

    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
