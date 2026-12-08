#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c05_b09
(카페 주방·백오피스·청소·배달 10종)

Strict 3/4 orthographic projection (Form-Class A & C physical depth),
100% locked to fable-city.json, binary alpha (0 / 255), zero #000000,
material-colored dark outlines, top-left warm directional lighting.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for ramp, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {ramp}"
            cols.append((r, g, b, 255))
        pal[ramp] = cols
    return pal


P = load_palette()


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def box_outline(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
        cut_corners: bool = False,
    ) -> None:
        if fill is not None:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if cut_corners and (x in (x0, x1)) and (y in (y0, y1)):
                        continue
                    self.set(x, y, fill)
        for x in range(x0 + (1 if cut_corners else 0), x1 + 1 - (1 if cut_corners else 0)):
            self.set(x, y0, outline)
            self.set(x, y1, outline)
        for y in range(y0 + (1 if cut_corners else 0), y1 + 1 - (1 if cut_corners else 0)):
            self.set(x0, y, outline)
            self.set(x1, y, outline)

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c05-under-fridge-cf (3x2 = 48x32, Class A)
# Commercial brushed-steel under-counter cafe worktable refrigerator
# with milk cartons and pitchers on top
# ---------------------------------------------------------------------------
def draw_under_fridge_cf() -> Path:
    c = Canvas(3, 2)  # 48x32
    st = P["steel"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    wh = P["white"]
    bl = P["blue"]
    cr = P["cream"]
    og = P["orange"]
    tl = P["teal"]
    gr = P["green"]
    rd = P["red"]
    asph = P["asphalt"]

    # Ground shadow (bottom-right offset)
    c.rect(3, 30, 46, 30, asph[0])
    c.hline(4, 46, 31, asph[1])
    c.vline(46, 17, 30, asph[1])

    # Stainless backsplash lip at back of counter (y=5..6)
    c.box_outline(2, 5, 45, 7, st[1], st[5])
    c.hline(3, 44, 5, st[2])
    c.hline(3, 44, 6, cw[4])

    # Class A 3/4 brushed-steel worktop (y=7..14 = 8px deep plane)
    c.rect(2, 7, 45, 15, st[5])
    c.vline(2, 7, 15, st[1])
    c.vline(45, 7, 15, st[1])
    # Subtle brushed stainless grain + top-left sheen
    for y in range(8, 15):
        tone = st[6] if y in (8, 9, 10) else st[5]
        c.hline(3, 44, y, tone)
    # Brushed horizontal sheen streaks
    c.hline(5, 19, 9, cw[4])
    c.hline(14, 31, 11, st[6])
    c.hline(25, 42, 10, cw[4])
    c.hline(34, 43, 13, st[4])
    # 1px crisp front bevel highlight (y=15) + 1px under-counter eave shadow (y=16)
    c.hline(3, 44, 15, cw[5])
    c.set(2, 15, st[1])
    c.set(45, 15, st[1])
    c.hline(2, 45, 16, st[0])

    # Main refrigerated under-counter body (y=17..28)
    c.box_outline(2, 17, 45, 28, st[0], st[3])
    c.hline(3, 44, 17, st[2])  # deeper eave shadow under overhang

    # Left compressor & digital thermostat bay (x=3..14, y=18..27)
    c.rect(4, 18, 13, 27, st[2])
    c.vline(14, 17, 28, st[1])
    # Digital controller bezel (x=5..12, y=18..20)
    c.rect(5, 18, 12, 20, kr[0])
    c.set(6, 19, bl[5])   # "-2°C" glowing blue digits
    c.set(7, 19, bl[4])
    c.set(8, 19, cw[5])
    c.set(10, 19, gr[4])  # eco LED
    c.set(11, 19, rd[3])  # power switch
    # Louvered intake vents (y=22..26)
    for ly in (22, 24, 26):
        c.hline(5, 12, ly, kr[1])
        c.hline(5, 12, ly + 1 if ly < 26 else 26, st[3])
    c.hline(5, 12, 23, st[4])
    c.hline(5, 12, 25, st[4])

    # Two commercial refrigerated doors (Door 1: x=15..29, Door 2: x=30..44)
    for dx0, dx1, h_side in ((15, 29, "right"), (30, 44, "left")):
        c.box_outline(dx0, 18, dx1, 27, st[1], st[4])
        # Top door bevel + left highlight
        c.hline(dx0 + 1, dx1 - 1, 18, st[5])
        c.vline(dx0 + 1, 18, 26, st[5])
        c.hline(dx0 + 1, dx1 - 1, 26, st[3])
        # Diagonal brushed metal reflection
        for s in range(5):
            c.set(dx0 + 3 + s, 20 + (s // 2), st[6])
            c.set(dx0 + 4 + s, 20 + (s // 2), st[5])
        # Recessed vertical pocket handle
        hx = dx1 - 3 if h_side == "right" else dx0 + 2
        c.rect(hx, 19, hx + 1, 25, kr[1])
        c.vline(hx, 19, 25, st[0])
        c.vline(hx + 1, 19, 25, st[2])

    # Heavy-duty stainless legs / casters at y=29..30
    for lx in (4, 15, 29, 42):
        c.rect(lx, 29, lx + 2, 30, st[2])
        c.set(lx, 29, st[4])
        c.set(lx + 2, 30, st[0])

    # --- Props on top of the 8px deep worktable ---
    # Prop 1: Fresh whole milk gable-top carton (x=5..10, y=2..11)
    c.hline(6, 11, 12, st[3])  # contact shadow on steel
    c.box_outline(5, 4, 10, 11, bl[1], wh[5])
    # Gable roof top
    c.hline(6, 9, 2, bl[2])
    c.hline(5, 10, 3, bl[4])
    c.hline(6, 9, 3, wh[6])
    c.set(7, 3, bl[3])  # spout cap
    # Blue dairy stripe across front
    c.rect(6, 6, 9, 8, bl[4])
    c.set(6, 6, bl[5])
    c.hline(6, 9, 9, wh[6])
    c.hline(6, 9, 10, wh[4])

    # Prop 2: Oat / barista milk carton right behind/beside (x=11..15, y=3..12)
    c.hline(12, 16, 13, st[3])
    c.box_outline(11, 5, 15, 12, cr[0], cr[5])
    c.hline(12, 14, 3, cr[1])
    c.hline(11, 15, 4, cr[6])
    c.set(13, 4, og[3])  # amber screw cap
    c.hline(12, 14, 8, og[3])
    c.hline(12, 14, 9, og[4])
    c.hline(12, 14, 10, cr[4])

    # Prop 3: Folded teal barista microfiber wiping cloth (x=18..24, y=10..13)
    c.rect(18, 10, 24, 13, tl[2])
    c.hline(18, 23, 10, tl[4])
    c.hline(18, 23, 11, tl[3])
    c.hline(19, 24, 13, st[2])

    # Prop 4: Large stainless steaming milk pitcher (x=26..32, y=3..12)
    c.hline(27, 33, 13, st[3])  # contact shadow
    # Pitcher body
    c.box_outline(26, 5, 31, 12, st[1], st[5])
    # Top oval opening showing steamed white milk foam inside!
    c.hline(27, 30, 3, st[1])
    c.hline(26, 31, 4, st[6])
    c.hline(27, 30, 4, wh[6])  # frothy milk inside rim
    c.set(25, 4, st[5])        # pouring spout lip on left
    # Specular vertical highlight on cylinder
    c.vline(27, 5, 11, cw[5])
    c.vline(28, 5, 11, st[6])
    c.vline(30, 5, 11, st[3])
    # Ear handle on right (x=32..33, y=6..10)
    c.set(32, 6, st[2])
    c.vline(33, 7, 9, st[2])
    c.set(32, 7, cw[4])
    c.set(32, 10, st[1])

    # Prop 5: Smaller matte-black / steel espresso milk pitcher (x=36..41, y=5..13)
    c.hline(37, 42, 14, st[3])
    c.box_outline(36, 7, 40, 13, kr[0], kr[3])
    c.hline(37, 39, 6, kr[1])
    c.hline(37, 39, 7, wh[5])  # milk inside
    c.vline(37, 8, 12, kr[5])
    c.vline(39, 8, 12, kr[1])
    # Handle on right
    c.set(41, 8, kr[1])
    c.set(41, 9, kr[2])
    c.set(41, 11, kr[0])

    return c.save("mo2k-c05-under-fridge-cf")


# ---------------------------------------------------------------------------
# 2. mo2k-c05-sink-bar-rinser (2x2 = 32x32, Class A)
# Compact stainless cafe bar sink with built-in milk-pitcher rinser,
# tall faucet, and sanitizer bottle
# ---------------------------------------------------------------------------
def draw_sink_bar_rinser() -> Path:
    c = Canvas(2, 2)  # 32x32
    st = P["steel"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    gl = P["glass"]
    bl = P["blue"]
    rd = P["red"]
    wh = P["white"]
    yl = P["yellow"]
    asph = P["asphalt"]

    # Ground shadow
    c.rect(3, 30, 30, 30, asph[0])
    c.hline(4, 30, 31, asph[1])
    c.vline(30, 18, 30, asph[1])

    # Backsplash guard (x=2..29, y=6..7)
    c.box_outline(2, 6, 29, 8, st[1], st[5])
    c.hline(3, 28, 7, cw[4])

    # Class A 3/4 stainless sink deck (x=2..29, y=8..16 = 9px top plane)
    c.rect(2, 8, 29, 16, st[5])
    c.vline(2, 8, 16, st[1])
    c.vline(29, 8, 16, st[1])
    c.hline(3, 28, 8, st[6])
    # Front bevel edge (y=17) + under-lip shadow (y=18)
    c.hline(3, 28, 17, cw[5])
    c.set(2, 17, st[1])
    c.set(29, 17, st[1])
    c.hline(2, 29, 18, st[0])

    # Left recessed deep stainless sink basin (x=4..16, y=9..15)
    c.box_outline(4, 9, 16, 15, st[1], st[3])
    # Visible 3/4 north inner wall of basin (y=10..11)
    c.hline(5, 15, 10, st[2])
    c.hline(5, 15, 11, st[3])
    # Wet basin floor (y=12..14) with water glint & center drain
    c.hline(5, 15, 12, st[4])
    c.hline(5, 15, 13, gl[4])
    c.hline(5, 15, 14, gl[5])
    c.set(10, 13, kr[1])  # drain strainer
    c.set(7, 12, gl[6])   # water droplet sparkle
    c.set(13, 14, cw[5])

    # Tall arched commercial gooseneck chrome faucet (rising from x=10, y=8 up to y=1)
    # Faucet base mixer block (x=8..12, y=7..8)
    c.rect(8, 7, 12, 8, st[3])
    c.set(7, 7, rd[3])    # hot wing lever
    c.set(13, 7, bl[4])   # cold wing lever
    # Vertical neck (x=10, y=2..7) + outline/highlight
    c.vline(9, 2, 6, st[1])
    c.vline(10, 2, 7, cw[5])
    c.vline(11, 2, 6, st[3])
    # Top gooseneck arch curving forward-left over basin (y=1..4)
    c.hline(7, 10, 1, st[1])
    c.hline(7, 10, 2, cw[5])
    c.set(6, 2, st[1])
    c.set(6, 3, cw[4])
    c.set(7, 3, st[3])
    c.set(6, 4, st[2])    # aerator nozzle tip
    c.set(6, 6, gl[6])    # falling water drop!
    c.set(6, 9, gl[5])

    # Right recessed matte-black milk-pitcher rinser grate (x=18..26, y=10..15)
    c.box_outline(18, 10, 26, 15, kr[0], kr[1])
    # Slotted drainage ribs & central 5-point brass/steel star press actuator
    c.set(20, 11, kr[3])
    c.set(24, 11, kr[3])
    c.set(20, 14, kr[3])
    c.set(24, 14, kr[3])
    # Press star nozzle in center (x=22, y=12..13)
    c.hline(20, 24, 12, st[4])
    c.vline(22, 11, 14, st[4])
    c.set(22, 12, yl[4])  # brass spray jet pin

    # Sanitizer trigger-spray bottle at back-right corner (x=24..28, y=3..10)
    c.box_outline(25, 6, 28, 10, bl[1], bl[4])
    c.vline(26, 7, 9, gl[6])  # clear blue sanitizer highlight
    c.rect(26, 7, 27, 8, wh[6])  # white label patch
    # Trigger spray head (y=3..5)
    c.hline(25, 27, 3, wh[5])
    c.set(24, 4, wh[6])   # nozzle tip pointing left
    c.set(25, 4, rd[3])   # red trigger
    c.set(26, 4, wh[5])
    c.set(26, 5, wh[3])

    # Under-sink stainless cabinet front (x=2..29, y=19..28)
    c.box_outline(2, 19, 29, 28, st[0], st[4])
    c.hline(3, 28, 19, st[2])  # sink apron shadow
    c.hline(3, 28, 20, st[5])  # apron bevel
    c.hline(3, 28, 21, st[1])  # seam below apron
    # Double doors (x=3..15, x=16..28, y=22..27)
    c.vline(15, 22, 27, st[1])
    c.vline(16, 22, 27, st[2])
    c.vline(3, 22, 27, st[5])
    c.vline(17, 22, 27, st[5])
    # Handles
    c.vline(13, 23, 26, st[1])
    c.vline(18, 23, 26, st[1])
    # Small folded blue-striped bar towel hanging on left apron bar (x=5..9, y=21..26)
    c.hline(4, 10, 20, st[6])  # towel rail
    c.rect(5, 21, 9, 26, wh[5])
    c.vline(5, 21, 26, wh[6])
    c.vline(7, 21, 26, bl[4])  # bistro stripe
    c.vline(9, 21, 26, wh[3])
    c.hline(5, 9, 27, st[2])   # towel drop shadow

    # Stainless feet (y=29..30)
    for lx in (3, 27):
        c.rect(lx, 29, lx + 1, 30, st[2])
        c.set(lx, 29, st[5])

    return c.save("mo2k-c05-sink-bar-rinser")


# ---------------------------------------------------------------------------
# 3. mo2k-c05-dishwash-cafe (2x2 = 32x32, Class A)
# Brushed-steel front-door commercial glasswasher with steam gauge
# and blue cup rack resting on top
# ---------------------------------------------------------------------------
def draw_dishwash_cafe() -> Path:
    c = Canvas(2, 2)  # 32x32
    st = P["steel"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    bl = P["blue"]
    wh = P["white"]
    gl = P["glass"]
    gr = P["green"]
    og = P["orange"]
    rd = P["red"]
    asph = P["asphalt"]

    # Ground shadow
    c.rect(3, 30, 30, 30, asph[0])
    c.hline(4, 30, 31, asph[1])
    c.vline(30, 16, 30, asph[1])

    # Commercial glasswasher top surface (x=2..29, y=8..14 = 7px deep 3/4 top)
    c.box_outline(2, 8, 29, 15, st[1], st[5])
    c.hline(3, 28, 9, st[6])
    c.hline(3, 28, 10, st[5])
    # Front highlight bevel (y=15) + shadow (y=16)
    c.hline(3, 28, 15, cw[5])
    c.hline(2, 29, 16, st[0])

    # --- Blue commercial peg cup rack resting on top (x=5..26, y=2..13) ---
    c.hline(6, 27, 14, st[3])  # contact shadow on stainless top
    # Back & side rim of blue wash rack in 3/4 view (y=3..9 interior, y=9..13 front lattice)
    c.box_outline(5, 3, 26, 13, bl[0], bl[2])
    # Open 3/4 interior of rack (x=6..25, y=4..8) filled with upturned white mugs & glasses!
    c.rect(6, 4, 25, 8, bl[1])
    # Row 1 (back) & Row 2 (front) of clean sparkling cups inside rack
    cup_specs = [
        (7, 2, wh[5], wh[6]),    # white ceramic mug 1
        (12, 2, wh[5], wh[6]),   # white ceramic mug 2
        (17, 2, gl[4], gl[6]),   # clear glass tumbler 1
        (22, 2, gl[4], gl[6]),   # clear glass tumbler 2
        (8, 5, wh[4], wh[6]),    # front mug 1
        (13, 5, wh[4], wh[6]),   # front mug 2
        (18, 5, gl[5], cw[5]),   # front glass 1
        (22, 5, wh[4], wh[6]),   # front espresso cup
    ]
    for cx, cy, body_c, hi_c in cup_specs:
        c.rect(cx, cy, cx + 2, cy + 3, body_c)
        c.hline(cx, cx + 2, cy, hi_c)
        c.set(cx, cy + 1, hi_c)
        c.vline(cx - 1, cy + 1, cy + 2, bl[0])
        c.vline(cx + 3, cy + 1, cy + 2, bl[0])
    # Front blue polypropylene lattice wall of rack (y=9..13)
    c.hline(5, 26, 9, bl[4])   # bright front rim of rack
    c.hline(6, 25, 10, bl[3])
    # Molded ventilation grid slots on front of blue rack
    for gx in range(7, 25, 3):
        c.set(gx, 11, bl[0])
        c.set(gx + 1, 11, bl[1])
        c.set(gx, 12, bl[1])
        c.set(gx + 1, 12, bl[3])
    # Center ergonomic hand-grip slot
    c.hline(14, 17, 10, bl[0])

    # --- Control fascia header (x=2..29, y=17..20) ---
    c.box_outline(2, 17, 29, 20, kr[0], kr[2])
    c.hline(3, 28, 17, kr[3])
    # Round analog steam temperature gauge (x=5..8, y=18..19)
    c.rect(5, 18, 7, 19, wh[6])
    c.set(6, 18, rd[3])   # red temp needle
    c.set(5, 19, cw[3])
    # Digital wash cycle display + indicator LEDs
    c.rect(10, 18, 15, 19, kr[0])
    c.set(11, 18, gl[5])  # "82°" rinse temp readout
    c.set(12, 18, gl[6])
    c.set(14, 18, bl[4])
    # Cycle status buttons (READY green, HEAT amber, START blue)
    c.set(18, 18, gr[4])
    c.set(20, 18, og[4])
    c.set(22, 18, bl[4])
    c.rect(25, 18, 27, 19, rd[3])  # red master switch

    # --- Heavy insulated pull-down stainless door (x=2..29, y=21..28) ---
    c.box_outline(2, 21, 29, 28, st[0], st[4])
    c.hline(3, 28, 21, st[5])
    c.vline(3, 21, 27, st[5])
    c.vline(28, 21, 27, st[3])
    # Wide heavy tubular stainless bar handle across top of door (x=6..25, y=22..23)
    c.rect(6, 22, 7, 23, st[2])    # left mount bracket
    c.rect(24, 22, 25, 23, st[2])  # right mount bracket
    c.hline(6, 25, 22, cw[5])      # gleaming handle bar
    c.hline(6, 25, 23, st[1])      # cast shadow under handle bar
    # Diagonal brushed steel sheen on lower door panel
    for i in range(6):
        c.set(8 + i, 25 + (i // 3), st[6])
        c.set(9 + i, 25 + (i // 3), st[5])
        c.set(17 + i, 24 + (i // 3), st[5])
    # Tiny brand badge at bottom-right of door
    c.hline(23, 26, 26, kr[1])
    c.set(24, 26, bl[4])

    # Recessed dark toe-kick base + leveling feet (y=29..30)
    c.rect(3, 29, 28, 30, kr[1])
    c.hline(4, 27, 29, kr[0])
    c.rect(3, 29, 4, 30, st[2])
    c.rect(27, 29, 28, 30, st[2])

    return c.save("mo2k-c05-dishwash-cafe")


# ---------------------------------------------------------------------------
# 4. mo2k-c05-milk-crate-stack (2x2 = 32x32, Class A)
# Stacked blue plastic cafe milk crates filled with fresh milk cartons
# beside kraft coffee bean boxes
# ---------------------------------------------------------------------------
def draw_milk_crate_stack() -> Path:
    c = Canvas(2, 2)  # 32x32
    bl = P["blue"]
    nv = P["navy"]
    wh = P["white"]
    cr = P["cream"]
    gr = P["green"]
    cd = P["cedar"]
    wd = P["wood"]
    kr = P["kuro"]
    yl = P["yellow"]
    rd = P["red"]
    asph = P["asphalt"]

    # Ground shadow
    c.rect(3, 30, 30, 30, asph[0])
    c.hline(4, 30, 31, asph[1])
    c.vline(30, 14, 30, asph[1])

    # === LEFT COLUMN: 2-High Stack of Blue Plastic Milk Crates (x=2..15) ===
    # Bottom blue crate (x=2..15, y=19..29)
    c.box_outline(2, 19, 15, 29, nv[0], bl[2])
    c.hline(3, 14, 19, nv[1])  # shadow from upper crate
    c.vline(3, 20, 28, bl[3])  # corner post highlight
    c.vline(14, 20, 28, bl[1]) # right corner post
    # Handle cutout
    c.rect(7, 21, 10, 22, nv[0])
    # Diamond/square molded crate lattice on bottom crate front (y=23..28)
    for gy in (24, 26, 28):
        for gx in (5, 8, 11):
            c.rect(gx, gy - 1, gx + 1, gy, nv[1])
            c.set(gx, gy - 1, nv[0])
    # Glimpse of white milk cartons inside bottom crate lattice
    c.set(6, 24, wh[3])
    c.set(9, 24, wh[3])
    c.set(12, 24, wh[2])

    # Top blue crate (x=2..15, y=6..18)
    # 3/4 open top rim (y=6..12 = 7px deep top opening!)
    c.box_outline(2, 6, 15, 18, nv[0], bl[3])
    c.rect(3, 7, 14, 11, nv[1])  # inner crate cavity

    # 6 fresh gable-top milk cartons packed inside top crate (2 rows x 3 cartons, y=3..11)
    cartons = [
        # Back row (y=3..8)
        (3, 3, bl[4], wh[6]),   # whole milk (blue)
        (7, 3, bl[4], wh[6]),   # whole milk (blue)
        (11, 3, gr[3], wh[6]),  # low-fat / matcha milk (green)
        # Front row (y=5..11)
        (3, 6, bl[4], wh[5]),
        (7, 6, cr[4], cr[6]),   # barista oat milk (cream)
        (11, 6, bl[4], wh[5]),
    ]
    for mx, my, cap_c, body_c in cartons:
        c.box_outline(mx, my + 1, mx + 3, my + 5, nv[1], body_c)
        c.hline(mx + 1, mx + 2, my, cap_c)       # gable peak
        c.hline(mx + 1, mx + 2, my + 1, cap_c)   # colored roof slope
        c.set(mx + 2, my + 1, wh[6])             # round white spout cap

    # Front rim of top crate overlapping carton bottoms (y=12..18)
    c.hline(2, 15, 12, bl[5])  # bright 3/4 front top edge of crate
    c.set(2, 12, nv[0])
    c.set(15, 12, nv[0])
    c.rect(3, 13, 14, 17, bl[3])
    c.vline(3, 13, 17, bl[4])
    c.vline(14, 13, 17, bl[2])
    # Hand-grip oval slot (x=7..10, y=14)
    c.hline(7, 10, 14, nv[0])
    # Molded lattice cutouts (y=15..17)
    for gx in (5, 8, 11):
        c.rect(gx, 16, gx + 1, 17, nv[1])
        c.set(gx, 16, wh[4])  # white carton visible behind grid!

    # === RIGHT COLUMN: Stacked Kraft Coffee Bean Shipping Boxes (x=16..29) ===
    # Bottom larger corrugated kraft box (x=16..29, y=19..29)
    c.box_outline(16, 19, 29, 29, wd[0], cd[3])
    c.hline(17, 28, 20, wd[2])  # shadow under top box
    c.vline(17, 20, 28, cd[4])  # left lit edge
    c.vline(28, 20, 28, cd[2])  # right shaded edge
    # White shipping barcode label on front-left (x=18..22, y=22..25)
    c.rect(18, 22, 22, 25, wh[5])
    c.hline(19, 21, 23, kr[2])
    c.set(19, 24, rd[3])
    c.set(21, 24, kr[3])
    # Dark roasted coffee bean icon stamped on right (x=24..26, y=23..26)
    c.rect(24, 23, 26, 26, wd[1])
    c.vline(25, 23, 26, cd[4])  # bean center crease

    # Upper medium kraft box (x=17..29, y=10..19)
    # 3/4 box top plane (y=10..14 = 5px deep top) + front edge (y=15) + front face (y=16..19)
    c.box_outline(17, 10, 29, 19, wd[0], cd[4])
    c.rect(18, 11, 28, 14, cd[5])  # sunlit 3/4 cardboard top
    # Packing tape strip running across 3/4 top and down front flap!
    c.rect(22, 11, 24, 14, cd[6])
    c.hline(18, 28, 15, cd[6])     # crisp front cardboard crease highlight
    c.rect(18, 16, 28, 18, cd[3])  # front vertical face
    c.rect(22, 15, 24, 17, cd[5])  # tape flap hanging over front edge
    # Red roast-batch sticker on front
    c.rect(19, 16, 20, 17, rd[3])

    # Matte-black 1kg specialty whole-bean valve pouch perched on top box (x=20..26, y=4..12)
    c.hline(21, 27, 13, cd[3])  # contact shadow on box top
    c.box_outline(20, 5, 26, 12, kr[0], kr[2])
    c.hline(20, 26, 4, kr[1])   # heat-sealed top crimp fin
    c.hline(21, 25, 5, kr[4])   # top shoulder highlight
    c.vline(21, 6, 11, kr[3])
    # Gold foil specialty roaster label on bag front (x=22..24, y=7..10)
    c.rect(22, 7, 24, 10, yl[4])
    c.set(22, 7, yl[5])
    c.set(23, 8, wd[2])         # tiny degassing valve / text dot

    return c.save("mo2k-c05-milk-crate-stack")


# ---------------------------------------------------------------------------
# 5. mo2k-c05-apron-hook-wall (2x2 = 32x32, Class C)
# Wooden cafe backroom peg rail hung with denim and olive canvas
# barista aprons and kitchen towels
# ---------------------------------------------------------------------------
def draw_apron_hook_wall() -> Path:
    c = Canvas(2, 2)  # 32x32
    wd = P["wood"]
    cd = P["cedar"]
    nv = P["navy"]
    bl = P["blue"]
    ms = P["moss"]
    cr = P["cream"]
    wh = P["white"]
    br = P["brick"]
    yl = P["yellow"]
    kr = P["kuro"]
    st = P["steel"]

    # --- Top Oak/Walnut Wall Peg Rail + Mini Top Ledge (x=2..29, y=4..10) ---
    # Slim Class-C wall-shelf top plane (y=4..6, 3px deep) + front pegboard (y=7..9)
    c.box_outline(2, 4, 29, 10, wd[0], wd[4])
    c.hline(3, 28, 5, cd[5])    # shelf top surface
    c.hline(3, 28, 6, cd[6])    # front bevel of ledge
    c.hline(3, 28, 7, wd[2])    # shadow under ledge
    c.hline(3, 28, 8, wd[4])    # peg rail face
    c.hline(3, 28, 9, wd[3])
    c.hline(3, 29, 10, wd[1])   # bottom edge & wall shadow

    # Small backroom items sitting on the top ledge (y=1..5)
    # 1) Folded stack of clean white bar towels (x=5..10, y=2..5)
    c.box_outline(5, 2, 10, 5, wh[1], wh[5])
    c.hline(6, 9, 3, wh[6])
    c.hline(6, 9, 4, bl[4])
    # 2) Small brass espresso pin / clip tin (x=19..22, y=3..5)
    c.box_outline(19, 3, 22, 5, yl[0], yl[4])
    c.hline(20, 21, 3, yl[5])
    # 3) Barista cap / beanie resting on right end of shelf (x=23..27, y=2..5)
    c.box_outline(23, 2, 27, 5, kr[0], kr[3], cut_corners=True)
    c.hline(24, 26, 3, kr[4])

    # 4 Brass-tipped Shaker pegs along rail at x=7, 16, 22, 27 (y=8..9)
    for px in (7, 16, 22, 27):
        c.set(px, 8, yl[5])
        c.set(px, 9, yl[3])

    # --- Hanging Item 1: Indigo Raw-Denim Barista Bib Apron (x=3..11, y=9..29) ---
    # Tan leather neck loop angling out from peg x=7 to bib corners (5,13) & (9,13)
    c.set(6, 10, cd[5])
    c.set(8, 10, cd[3])
    c.vline(5, 11, 12, cd[4])
    c.vline(9, 11, 12, cd[3])
    # Bib upper chest (x=5..9, y=13..17)
    c.box_outline(5, 13, 9, 18, nv[0], nv[3])
    c.set(5, 13, yl[4])  # left brass grommet rivet
    c.set(9, 13, yl[4])  # right brass grommet rivet
    # Chest pen slot with silver milk-thermometer clip
    c.rect(6, 15, 8, 17, nv[2])
    c.set(7, 14, st[6])  # thermometer dial head peeking out!
    c.set(7, 15, yl[4])  # contrast stitch
    # Full lower denim skirt (x=3..11, y=18..28)
    c.box_outline(3, 18, 11, 28, nv[0], nv[3])
    # Vertical fabric drape folds (lit left ridges, deep indigo valleys)
    c.vline(4, 18, 27, nv[4])
    c.vline(5, 18, 27, bl[3])
    c.vline(7, 19, 27, nv[2])
    c.vline(9, 18, 27, nv[4])
    c.vline(10, 18, 27, nv[1])
    # Patch utility pocket with tan top-stitching (x=5..9, y=21..24)
    c.hline(5, 9, 21, cd[4])
    c.rect(5, 22, 9, 24, nv[2])
    c.vline(7, 22, 24, nv[1])
    # Dangling waist tie strap on left (x=2, y=19..24) + wall drop shadow
    c.vline(2, 19, 23, nv[1])
    c.hline(4, 11, 29, kr[1])

    # --- Hanging Item 2: Olive Waxed-Canvas Roaster Apron (x=12..20, y=9..28) ---
    # Brown leather neck strap angling out from centered peg x=16 to bib corners (14,13) & (18,13)
    c.set(15, 10, wd[5])
    c.set(17, 10, wd[3])
    c.vline(14, 11, 12, wd[4])
    c.vline(18, 11, 12, wd[3])
    # Bib chest (x=14..18, y=13..17)
    c.box_outline(14, 13, 18, 18, ms[0], ms[3])
    c.set(14, 13, yl[4])
    c.set(18, 13, yl[4])
    c.hline(15, 17, 15, cr[5])  # cream woven roastery patch label
    # Lower olive canvas skirt (x=12..20, y=18..27)
    c.box_outline(12, 18, 20, 27, ms[0], ms[3])
    c.vline(13, 18, 26, ms[4])
    c.vline(14, 18, 26, ms[4])
    c.vline(16, 19, 26, ms[2])
    c.vline(18, 18, 26, ms[3])
    c.vline(19, 18, 26, ms[1])
    # Leather-trimmed kangaroo pocket (x=14..18, y=21..24)
    c.hline(14, 18, 21, wd[4])
    c.rect(14, 22, 18, 24, ms[2])
    c.hline(13, 20, 28, kr[1])

    # --- Hanging Item 3: Striped Bistro Waffle Towel on Peg x=22 (x=21..24, y=9..23) ---
    c.box_outline(21, 10, 24, 22, cr[0], cr[5])
    c.set(22, 9, cr[4])
    c.vline(22, 11, 21, cr[6])
    c.vline(23, 11, 21, br[3])  # terracotta bistro stripe
    c.hline(22, 24, 23, kr[1])

    # --- Hanging Item 4: Black Canvas Waist Pouch / Portafilter Towel on Peg x=27 (x=25..29, y=9..20) ---
    c.vline(27, 10, 12, kr[2])
    c.box_outline(25, 12, 29, 19, kr[0], kr[2])
    c.hline(26, 28, 13, kr[4])
    c.set(27, 15, st[5])        # metal clip / tamper snap
    c.hline(26, 29, 20, kr[1])

    return c.save("mo2k-c05-apron-hook-wall")


# ---------------------------------------------------------------------------
# 6. mo2k-c05-cup-wash-rack (2x2 = 32x32, Class A)
# Rolling grey commercial dishwasher rack stacked high with sparkling
# inverted cafe ceramic mugs
# ---------------------------------------------------------------------------
def draw_cup_wash_rack() -> Path:
    c = Canvas(2, 2)  # 32x32
    ib = P["ibushi"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cr = P["cream"]
    md = P["midori"]
    tl = P["tile"]
    nv = P["navy"]
    asph = P["asphalt"]

    # Ground shadow under rolling dolly
    c.rect(4, 30, 29, 30, asph[0])
    c.hline(5, 29, 31, asph[1])

    # Optional slim stainless push-handle bar peeking behind back edge (x=5..26, y=2..5)
    c.vline(5, 3, 6, st[2])
    c.vline(6, 2, 6, st[5])
    c.vline(25, 2, 6, st[5])
    c.vline(26, 3, 6, st[2])
    c.hline(6, 25, 2, st[6])
    c.hline(6, 25, 3, st[2])

    # === TOP GREY DISHWASHER RACK (x=3..28, y=5..18) ===
    # Deep 3/4 open top compartment (y=5..13 = 9px visible top field!)
    c.box_outline(3, 5, 28, 18, ib[0], ib[4])
    c.rect(4, 6, 27, 12, ib[1])  # dark compartment divider grid inside

    # 3 rows x 4 columns = 12 sparkling inverted ceramic café mugs!
    # Evenly spaced across x=4..27 (mx = 5, 11, 17, 23: 3px mug + 1px handle + 2px divider)
    for div_x in (9, 15, 21):
        c.vline(div_x, 6, 12, ib[2])
        c.vline(div_x + 1, 6, 12, ib[0])

    mug_rows = [
        # y=4 (back row peeking slightly above back rim)
        [
            (5, 4, wh[5], wh[6], wh[3]),
            (11, 4, wh[5], wh[6], wh[3]),
            (17, 4, cr[5], cr[6], cr[3]),
            (23, 4, md[5], md[6], md[3]),
        ],
        # y=7 (middle row)
        [
            (5, 7, wh[5], wh[6], wh[3]),
            (11, 7, tl[5], tl[6], tl[3]),
            (17, 7, wh[5], wh[6], wh[3]),
            (23, 7, cr[5], cr[6], cr[3]),
        ],
        # y=10 (front row)
        [
            (5, 10, cr[5], cr[6], cr[3]),
            (11, 10, wh[5], wh[6], wh[3]),
            (17, 10, md[5], md[6], md[3]),
            (23, 10, wh[5], wh[6], wh[3]),
        ],
    ]
    for row in mug_rows:
        for mx, my, body_c, hi_c, ring_c in row:
            # 3x3 px upturned mug + 1px curved ear handle on right
            c.rect(mx, my, mx + 2, my + 2, body_c)
            c.set(mx + 1, my, ring_c)              # ceramic bottom foot-ring center
            c.set(mx, my, hi_c)                    # specular glaze glint
            c.set(mx, my + 1, hi_c)
            c.set(mx + 3, my + 1, body_c)          # tiny mug ear handle!

    # Front molded polypropylene wall of top grey rack (y=13..18)
    c.hline(3, 28, 13, ib[6])   # crisp 3/4 front top rim highlight
    c.set(3, 13, ib[0])
    c.set(28, 13, ib[0])
    c.rect(4, 14, 27, 17, ib[4])
    c.vline(4, 14, 17, ib[5])   # left corner post highlight
    c.vline(27, 14, 17, ib[2])  # right corner post shadow
    # Center handhold cutout
    c.hline(13, 18, 14, ib[0])
    # Molded commercial wash-rack honeycomb ribs (y=15..17)
    for gx in range(6, 26, 3):
        c.rect(gx, 15, gx + 1, 16, ib[1])
        c.set(gx, 15, wh[4])    # clean white mug glaze glinting through slots!
    c.hline(3, 28, 18, ib[0])

    # === SECOND STACKED GREY WASH RACK (x=3..28, y=19..24) ===
    c.box_outline(3, 19, 28, 24, ib[0], ib[3])
    c.hline(4, 27, 19, ib[2])   # seam shadow under upper rack
    c.vline(4, 20, 23, ib[4])
    c.vline(27, 20, 23, ib[2])
    c.hline(13, 18, 20, ib[0])  # lower rack handle slot
    for gx in range(6, 26, 3):
        c.rect(gx, 21, gx + 1, 22, ib[1])
        c.set(gx, 21, cr[4])    # saucers / cups inside second rack

    # === ROLLING DOLLY BASE + 4 SWIVEL CASTERS (x=3..28, y=25..30) ===
    c.box_outline(3, 25, 28, 27, nv[0], nv[2])
    c.hline(4, 27, 25, nv[4])   # bright blue-navy bumper dolly frame
    # Grey rubber corner bumpers
    c.rect(3, 25, 5, 27, kr[3])
    c.rect(26, 25, 28, 27, kr[2])
    # 4 swivel caster wheels (front-left x=5..7, back-left x=9..10, back-right x=21..22, front-right x=24..26)
    for wx in (5, 24):
        c.hline(wx, wx + 1, 28, st[5])  # chrome caster fork
        c.rect(wx, 29, wx + 1, 30, kr[1])
        c.set(wx, 29, kr[3])
    # Slightly higher/darker rear casters for 3/4 depth!
    for rwx in (10, 20):
        c.rect(rwx, 28, rwx + 1, 29, kr[0])

    return c.save("mo2k-c05-cup-wash-rack")


# ---------------------------------------------------------------------------
# 7. mo2k-c05-delivery-pack-st (2x2 = 32x32, Class A)
# Compact packing counter with kraft delivery bags, cup sealing tape,
# insulated pouches, and receipt printer
# ---------------------------------------------------------------------------
def draw_delivery_pack_st() -> Path:
    c = Canvas(2, 2)  # 32x32
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    tl = P["teal"]
    bl = P["blue"]
    gr = P["green"]
    og = P["orange"]
    asph = P["asphalt"]

    # Ground shadow
    c.rect(3, 30, 30, 30, asph[0])
    c.hline(4, 30, 31, asph[1])
    c.vline(30, 17, 30, asph[1])

    # Class A 3/4 warm oak & steel-edged packing table top (x=2..29, y=8..15 = 8px deep plane)
    c.box_outline(2, 8, 29, 16, wd[0], cd[4])
    for y in range(9, 15):
        c.hline(3, 28, y, cd[5] if y < 12 else cd[4])
    # Subtle wood grain streaks on tabletop
    c.hline(5, 14, 10, cd[6])
    c.hline(16, 26, 12, cd[3])
    # 1px crisp front bevel (y=15) + 1px dark frame edge (y=16) + eave shadow (y=17)
    c.hline(3, 28, 15, cd[6])
    c.hline(2, 29, 16, wd[1])

    # --- Top Plane Props ---
    # 1) Upright Kraft Paper Delivery Bag on left (x=4..10, y=1..12)
    c.hline(5, 11, 13, cd[2])  # contact shadow
    # Connected arched twisted kraft handle loop rising at y=1..2
    c.hline(6, 8, 1, cd[4])
    c.set(6, 2, cd[5])
    c.set(8, 2, cd[3])
    # Bag body (x=4..10, y=3..12)
    c.box_outline(4, 3, 10, 12, wd[1], cd[4])
    c.hline(5, 9, 3, wd[2])     # folded bag opening / inner crease
    c.hline(5, 9, 4, cd[6])     # folded top cuff
    c.vline(5, 5, 11, cd[5])    # left lit fold
    c.vline(9, 5, 11, cd[3])    # right shaded fold
    # Mint/teal delivery app tamper-seal sticker + tiny white receipt stapled to bag!
    c.rect(6, 5, 8, 6, tl[4])   # mint delivery seal sticker
    c.rect(7, 7, 9, 9, wh[6])   # attached order slip
    c.set(8, 8, kr[3])

    # 2) Matte-Black Thermal Delivery Order Receipt Printer in center (x=12..18, y=6..13)
    c.hline(13, 19, 14, cd[2])
    c.box_outline(12, 6, 18, 13, kr[0], kr[2])
    c.hline(13, 17, 7, kr[4])   # 3/4 top lid of thermal printer
    c.hline(13, 17, 8, kr[3])
    c.hline(13, 17, 9, kr[0])   # thermal cutter slot across front-top
    c.set(13, 11, gr[4])        # green online LED
    c.set(17, 11, og[4])        # order incoming LED
    # White paper order ticket printing out of slot and curling forward! (x=14..16, y=9..14)
    c.rect(14, 9, 16, 13, wh[6])
    c.hline(14, 16, 14, wh[4])
    c.set(15, 10, kr[3])        # printed barcode/items on slip
    c.set(14, 11, kr[3])
    c.set(16, 12, tl[3])

    # 3) Cup-Sealing Tape Dispenser & Roll of Spill-Proof Stickers on right (x=20..27, y=6..13)
    c.hline(21, 28, 14, cd[2])
    # Heavy blue desktop tape dispenser (x=20..25, y=8..13)
    c.box_outline(20, 8, 25, 13, bl[0], bl[3])
    c.hline(21, 24, 9, bl[4])
    # Green cup-sealing tape roll wheel inside dispenser
    c.rect(22, 7, 24, 10, tl[4])
    c.set(23, 8, wh[5])         # white tape core
    c.set(20, 10, st[5])        # serrated metal cutter blade
    # Small stack of silver thermal pouches at back-right (x=24..28, y=5..9)
    c.box_outline(24, 5, 28, 8, st[1], st[5])
    c.hline(25, 27, 6, cw[5])

    # --- Open Lower Packing Supply Shelving (x=2..29, y=17..29) ---
    c.box_outline(2, 17, 29, 29, kr[0], kr[2])
    c.hline(3, 28, 17, kr[0])   # under-counter shadow
    # Dark steel frame legs & center divider (x=15..16)
    c.vline(3, 18, 28, kr[3])
    c.vline(15, 18, 28, kr[2])
    c.vline(16, 18, 28, kr[1])
    c.vline(28, 18, 28, kr[2])
    c.hline(3, 28, 28, kr[3])

    # Left lower cubby (x=4..14, y=18..27): Stack of flat kraft bags & 4-cup carriers
    c.rect(4, 18, 14, 27, kr[0])
    # Flat kraft bag stack on bottom
    c.box_outline(5, 23, 13, 27, wd[1], cd[4])
    c.hline(6, 12, 24, cd[5])
    c.hline(6, 12, 26, cd[3])
    # Molded pulp 4-cup drink carriers nested on upper left
    c.box_outline(5, 19, 12, 22, wd[1], cd[3])
    c.hline(6, 11, 20, cd[5])

    # Right lower cubby (x=17..27, y=18..27): Quilted Silver & Teal Insulated Delivery Pouches
    c.rect(17, 18, 27, 27, kr[0])
    # Stack of silver foil thermal pouches (y=23..27)
    c.box_outline(18, 23, 26, 27, st[1], st[5])
    c.hline(19, 25, 24, cw[5])
    c.hline(19, 25, 25, st[4])
    c.hline(19, 25, 26, cw[4])
    # Mint-teal insulated courier bag/pouch above (y=19..22)
    c.box_outline(18, 19, 26, 22, tl[0], tl[3])
    c.hline(19, 25, 20, tl[4])

    # Leveling feet (y=29..30)
    c.rect(3, 29, 4, 30, kr[2])
    c.rect(27, 29, 28, 30, kr[2])

    return c.save("mo2k-c05-delivery-pack-st")


# ---------------------------------------------------------------------------
# 8. mo2k-c05-espresso-knockbox (1x2 = 16x32, Class A)
# Tall matte-black commercial barista espresso knock-box chute
# with rubber knock bar and coffee grounds
# ---------------------------------------------------------------------------
def draw_espresso_knockbox() -> Path:
    c = Canvas(1, 2)  # 16x32
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    dw = P["darkwood"]
    wd = P["wood"]
    yl = P["yellow"]
    asph = P["asphalt"]

    # Ground shadow around round rubber base
    c.hline(4, 13, 30, asph[0])
    c.hline(5, 13, 31, asph[1])
    c.set(13, 29, asph[0])
    c.set(14, 29, asph[1])

    # Tall matte-black cylindrical body (x=3..12, y=10..28)
    for y in range(10, 29):
        c.set(3, y, kr[0])   # left dark outline
        c.set(4, y, kr[3])   # left rim reflection
        c.set(5, y, kr[4])   # cylindrical specular highlight
        c.set(6, y, kr[3])
        c.set(7, y, kr[2])   # matte-black core body
        c.set(8, y, kr[2])
        c.set(9, y, kr[1])   # right shadow
        c.set(10, y, kr[1])
        c.set(11, y, kr[0])
        c.set(12, y, kr[0])  # right dark outline

    # Upper removable chute collar seam at y=14
    c.hline(4, 11, 14, kr[0])
    c.hline(4, 10, 15, kr[3])
    c.set(5, 15, kr[5])

    # Small brass/gold specialty portafilter emblem badge on front (x=6..9, y=18..20)
    c.rect(6, 18, 8, 20, kr[1])
    c.hline(6, 8, 19, yl[4])
    c.set(9, 19, yl[3])  # portafilter handle motif

    # Weighted flared rubber base ring (x=2..13, y=27..29, curved bottom matching top ellipse!)
    c.hline(3, 12, 27, kr[3])
    c.set(4, 27, kr[4])
    c.hline(2, 13, 28, kr[2])
    c.set(2, 28, kr[0])
    c.set(3, 28, kr[3])
    c.set(13, 28, kr[0])
    c.hline(3, 12, 29, kr[0])
    c.hline(4, 11, 29, kr[1])

    # --- 3/4 Elliptical Open Top Collar (x=2..13, y=4..11 = 8px tall ellipse cap!) ---
    # Outer sloped rubber collar ring
    c.hline(5, 10, 4, kr[0])
    c.hline(3, 12, 5, kr[4])
    c.set(3, 5, kr[0])
    c.set(12, 5, kr[0])
    for y in range(6, 10):
        c.set(2, y, kr[0])
        c.set(3, y, kr[4] if y < 8 else kr[3])
        c.set(12, y, kr[2])
        c.set(13, y, kr[0])
    c.hline(3, 12, 10, kr[4])
    c.set(3, 10, kr[0])
    c.set(12, 10, kr[0])
    c.hline(5, 10, 11, kr[0])
    c.hline(5, 9, 10, kr[5])  # bright front lip of ellipse

    # Deep recessed chute interior filled with rich dark-brown espresso pucks & coffee grounds!
    c.rect(4, 6, 11, 9, dw[1])
    # Crumbly spent espresso pucks inside (rich dark roast tones)
    c.set(5, 6, dw[3])
    c.set(6, 6, wd[2])
    c.set(9, 6, dw[2])
    c.set(5, 9, wd[3])
    c.set(7, 9, dw[4])
    c.set(8, 9, wd[2])
    c.set(10, 9, dw[2])

    # Heavy horizontal shock-absorbing rubber Knock Bar spanning across ellipse (x=2..13, y=7..8)
    # Stainless steel rod bolts protruding 1px on sides (x=2, x=13)
    c.set(2, 7, st[5])
    c.set(2, 8, st[2])
    c.set(13, 7, st[4])
    c.set(13, 8, st[1])
    # Thick rubber bumper sleeve across chute (x=3..12, y=7..8)
    c.hline(3, 12, 7, kr[5])   # top highlight of cylindrical rubber bar
    c.hline(3, 12, 8, kr[1])   # underside of rubber bar
    # Fresh espresso ground flecks dusted on the knock bar!
    c.set(6, 7, wd[3])
    c.set(7, 7, dw[4])
    c.set(9, 8, wd[2])
    c.set(5, 7, cw[4])         # clean metallic/rubber sheen

    return c.save("mo2k-c05-espresso-knockbox")


# ---------------------------------------------------------------------------
# 9. mo2k-c05-water-filter-sys (1x2 = 16x32, Class C)
# Triple vertical commercial cafe water-filtration cartridges mounted
# neatly with braided supply hoses
# ---------------------------------------------------------------------------
def draw_water_filter_sys() -> Path:
    c = Canvas(1, 2)  # 16x32
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    bl = P["blue"]
    tl = P["teal"]
    og = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    gr = P["green"]

    # --- Braided Stainless Flex Supply Hoses at top (y=1..6) ---
    # Left inlet braided hose (x=3..4) & Right outlet braided hose (x=11..12)
    for hx in (3, 11):
        c.set(hx, 1, st[4])
        c.set(hx + 1, 1, st[2])
        c.set(hx, 2, cw[4])
        c.set(hx + 1, 2, st[3])
        c.set(hx, 3, st[3])
        c.set(hx + 1, 3, cw[4])
        c.set(hx, 4, cw[4])
        c.set(hx + 1, 4, st[2])
        # Brass hex compression fitting nut at y=5..6
        c.set(hx, 5, yl[5])
        c.set(hx + 1, 5, yl[3])
        c.set(hx, 6, yl[3])
        c.set(hx + 1, 6, yl[1])

    # Blue quarter-turn ball shutoff valve handle on left inlet (x=1..2, y=4..5)
    c.hline(1, 2, 4, bl[5])
    c.hline(1, 2, 5, bl[3])

    # Central round analog water pressure gauge on manifold top (x=6..9, y=2..6)
    c.box_outline(6, 2, 9, 5, st[0], wh[6])
    c.set(7, 3, rd[3])    # pressure needle
    c.set(8, 4, gr[4] if "green" in P else tl[4])
    c.hline(7, 8, 6, yl[3])  # brass gauge stem

    # --- Stainless 3-Head Wall Mounting Manifold Bracket (x=1..14, y=7..11) ---
    # 3/4 top plane of manifold bracket (y=7..8) + front face (y=9..11)
    c.box_outline(1, 7, 14, 11, st[0], st[4])
    c.hline(2, 13, 7, cw[5])
    c.hline(2, 13, 8, st[5])
    c.hline(2, 13, 9, st[6])   # front bevel edge
    c.hline(2, 13, 10, st[3])
    # Mounting bolts & directional flow arrows
    c.set(2, 10, st[1])
    c.set(13, 10, st[1])

    # 3 bayonet filter head locking collars (y=11..13)
    # Head 1 (x=2..5): Blue pre-filter collar
    # Head 2 (x=6..9): Teal carbon-block collar
    # Head 3 (x=10..13): Orange scale-inhibitor collar
    cartridges = [
        (2, bl[4], bl[5], bl[2], bl[3]),
        (6, tl[3], tl[4], tl[1], tl[3]),
        (10, og[3], og[4], og[1], og[3]),
    ]

    for cx, col_mid, col_hi, col_sh, lbl_c in cartridges:
        # Bayonet twist-lock collar (y=11..13)
        c.set(cx, 11, st[0])
        c.set(cx + 1, 11, col_hi)
        c.set(cx + 2, 11, col_mid)
        c.set(cx + 3, 11, col_sh)

        c.set(cx, 12, col_hi)
        c.set(cx + 1, 12, col_hi)
        c.set(cx + 2, 12, col_mid)
        c.set(cx + 3, 12, col_sh)

        c.hline(cx, cx + 3, 13, st[1])

        # Vertical white commercial filter cylinder (y=14..27, 4px wide each)
        for y in range(14, 28):
            c.set(cx, y, cw[2])       # left cylinder contour edge
            c.set(cx + 1, y, wh[6])   # crisp white specular highlight
            c.set(cx + 2, y, cw[4])   # mid cylinder shade
            c.set(cx + 3, y, cw[1])   # right shadow / separator seam

        # Color-coded technical spec band & micron label on cartridge (y=17..21)
        c.set(cx + 1, 17, col_hi)
        c.set(cx + 2, 17, lbl_c)
        c.set(cx + 1, 18, col_hi)
        c.set(cx + 2, 18, lbl_c)
        c.set(cx + 1, 20, cw[3])
        c.set(cx + 2, 20, st[3])
        c.set(cx + 1, 22, cw[3])

        # Rounded sump bottom cap (y=28..29) + tiny flush nipple
        c.set(cx + 1, 28, wh[5])
        c.set(cx + 2, 28, cw[3])
        c.set(cx, 28, st[1])
        c.set(cx + 3, 28, st[0])
        c.set(cx + 1, 29, st[2])
        c.set(cx + 2, 29, kr[1])      # wall/floor drop shadow

    # Outer crisp dark steel vertical outline on far left (x=1) & far right (x=14)
    c.vline(1, 12, 27, st[1])
    c.vline(14, 12, 27, st[0])
    c.hline(3, 13, 30, kr[1])

    return c.save("mo2k-c05-water-filter-sys")


# ---------------------------------------------------------------------------
# 10. mo2k-c05-menu-stand-floor (1x2 = 16x32, Class C)
# Sleek brass-and-walnut floor podium stand displaying an open cafe
# brunch & dessert menu (follows view34-pairs.png RIGHT lectern anatomy!)
# ---------------------------------------------------------------------------
def draw_menu_stand_floor() -> Path:
    c = Canvas(1, 2)  # 16x32
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    rd = P["red"]
    og = P["orange"]
    ink = P["ink"]
    asph = P["asphalt"]

    # Ground shadow around base
    c.hline(4, 13, 30, asph[0])
    c.hline(5, 13, 31, asph[1])
    c.set(13, 29, asph[0])

    # --- Tilted Walnut & Brass Menu Lectern Board (x=1..14, y=3..16) ---
    # Shows full angled face of the open menu book clearly (12px tall tilted plane!)
    c.box_outline(1, 3, 14, 15, dw[0], wd[3])
    # Top walnut frame rail & side walnut borders
    c.hline(2, 13, 4, wd[5])
    c.vline(2, 4, 13, wd[4])
    c.vline(13, 4, 13, wd[2])
    # Brass corner inlays at top corners
    c.set(2, 4, yl[5])
    c.set(13, 4, yl[4])

    # Open Two-Page Cream Café Menu Spread resting on board (x=3..12, y=5..12)
    # Left page (x=3..7)
    c.rect(3, 5, 7, 12, cr[6])
    c.vline(3, 5, 12, wh[6])    # sunlit page edge
    # Right page (x=8..12)
    c.rect(8, 5, 12, 12, cr[5])
    # Center book spine valley crease (x=7..8)
    c.vline(7, 5, 12, cr[3])
    # Left page details: tiny coffee cup header icon + brunch text lines
    c.rect(4, 6, 5, 7, wd[4])   # cute espresso cup sketch
    c.hline(4, 6, 9, ink[2])    # menu text line 1
    c.hline(4, 5, 11, wd[3])    # menu text line 2
    # Right page details: golden croissant / tart photo box + dessert price lines
    c.rect(9, 6, 11, 7, og[3])  # pastry illustration
    c.set(10, 6, yl[4])
    c.hline(9, 11, 9, ink[2])   # menu text line 1
    c.hline(9, 11, 11, wd[3])   # menu text line 2
    # Bottom page thickness edge (y=13)
    c.hline(3, 12, 13, cr[2])

    # Sleek Brushed-Brass Front Book-Stopper Lip (y=14..15) + Dark Under-Board Edge (y=16)
    c.hline(2, 13, 14, yl[5])
    c.hline(2, 13, 15, yl[3])
    c.hline(2, 13, 16, dw[0])

    # Crimson Satin Ribbon Bookmark draping over the brass lip! (x=10, y=12..17)
    c.vline(10, 12, 16, rd[3])
    c.set(10, 14, rd[4])
    c.set(10, 17, rd[2])

    # --- Sleek Cylindrical Brushed-Brass Pedestal Column (x=6..9, y=17..25) ---
    # Upper walnut neck collar (y=17..18)
    c.hline(6, 9, 17, dw[1])
    c.set(6, 18, dw[0])
    c.set(7, 18, wd[4])
    c.set(8, 18, wd[3])
    c.set(9, 18, dw[0])
    # Brass tube shaft (y=19..24)
    for y in range(19, 25):
        c.set(6, y, yl[1])   # left dark brass contour
        c.set(7, y, yl[5])   # gleaming brass highlight
        c.set(8, y, yl[3])   # warm gold midtone
        c.set(9, y, yl[0])   # right shadow contour

    # --- Weighted 3/4 Walnut & Brass Podium Base (x=3..12, y=25..29) ---
    # 3/4 top surface of base (y=25..27) + brass front bevel (y=28) + dark bottom rim (y=29)
    c.box_outline(3, 25, 12, 29, dw[0], wd[3])
    c.hline(4, 11, 25, wd[5])   # back top edge of walnut base
    c.hline(4, 11, 26, wd[4])   # 3/4 walnut base top plane
    # Brass collar ring where shaft meets 3/4 base top
    c.hline(6, 9, 25, yl[4])
    c.set(7, 25, yl[5])
    c.hline(6, 9, 26, yl[2])
    # Front bevel highlight in brushed brass (y=27..28)
    c.hline(4, 11, 27, yl[5])
    c.hline(4, 11, 28, yl[3])
    c.set(4, 28, yl[4])

    return c.save("mo2k-c05-menu-stand-floor")


# ---------------------------------------------------------------------------
# Render 4x Visual QA Preview Sheet
# ---------------------------------------------------------------------------
def render_preview_4x(paths: list[Path]) -> None:
    scale = 4
    pad = 20
    cell_w = 48 * scale + 32
    cell_h = 32 * scale + 36
    cols = 5
    rows = 2
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (36, 34, 48, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        col_i = idx % cols
        row_i = idx // cols
        ox = pad + col_i * cell_w
        oy = pad + row_i * cell_h

        # Subtle card backdrop with 16px-tile checkerboard
        draw.rectangle([ox + 4, oy + 4, ox + cell_w - 8, oy + cell_h - 8], fill=(48, 46, 62, 255), outline=(76, 74, 94, 255))

        sp = Image.open(p).convert("RGBA")
        sw, sh = sp.width * scale, sp.height * scale
        sx = ox + (cell_w - 4 - sw) // 2
        sy = oy + 12 + (32 * scale - sh) // 2

        # Checkerboard behind exact sprite footprint (each square = 8x8 native px = 32x32 scaled)
        step = 8 * scale
        for cy in range(0, sh, step):
            for cx in range(0, sw, step):
                chk = (62, 60, 78, 255) if ((cx // step + cy // step) % 2 == 0) else (54, 52, 68, 255)
                draw.rectangle([sx + cx, sy + cy, sx + min(cx + step, sw) - 1, sy + min(cy + step, sh) - 1], fill=chk)

        up = sp.resize((sw, sh), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (sx, sy))

        label = p.stem.replace("mo2k-c05-", "")
        draw.text((ox + 10, oy + cell_h - 24), f"{idx + 1}. {label}", fill=(224, 220, 232, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    generators = [
        draw_under_fridge_cf,
        draw_sink_bar_rinser,
        draw_dishwash_cafe,
        draw_milk_crate_stack,
        draw_apron_hook_wall,
        draw_cup_wash_rack,
        draw_delivery_pack_st,
        draw_espresso_knockbox,
        draw_water_filter_sys,
        draw_menu_stand_floor,
    ]
    paths = [fn() for fn in generators]
    render_preview_4x(paths)
    print(f"Generated {len(paths)} sprites into {PIECES_DIR} and {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
