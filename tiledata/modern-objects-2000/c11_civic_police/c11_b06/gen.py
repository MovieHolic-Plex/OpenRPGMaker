#!/usr/bin/env python3
"""Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000 — c11_b06.

Batch c11_b06: 우체국·택배물류창구·관공서 민원실 10종
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"

PAL_DATA = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
RAMPS: dict[str, list[tuple[int, int, int, int]]] = {}
ALLOWED_RGB: set[tuple[int, int, int]] = set()

for ramp_name, hex_list in PAL_DATA["ramps"].items():
    cols: list[tuple[int, int, int, int]] = []
    for hx in hex_list:
        h = hx.lstrip("#")
        rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
        assert rgb != (0, 0, 0), f"Pure black found in palette {ramp_name}"
        ALLOWED_RGB.add(rgb)
        cols.append((rgb[0], rgb[1], rgb[2], 255))
    RAMPS[ramp_name] = cols


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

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

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def save(self, out_path: Path) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r, g, b)}"
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
        self.im.save(out_path, "PNG")


# ---------------------------------------------------------------------------
# 1. mo2k-c11-post-counter-red (4x2 = 64x32, Class B)
# Crisp crimson-and-white post office service counter with built-in digital
# parcel scale, slim monitor, and stamp tray
# ---------------------------------------------------------------------------
def draw_post_counter_red() -> Canvas:
    cv = Canvas(64, 32)
    sh0, sh1 = C("pavement", 0), C("pavement", 1)

    # Ground contact shadow (top-left light -> right & bottom)
    cv.rect(4, 30, 62, 30, sh0)
    cv.rect(61, 10, 62, 29, sh1)
    cv.vline(61, 12, 29, sh0)

    out_red = C("maple", 0)
    out_wht = C("white", 0)
    out_stl = C("steel", 0)

    # Unified counter silhouette (strictly vertical outer walls x=2..60, y=7..29)
    # Left reception counter x=2..41, right flush built-in parcel scale bay x=41..60
    cv.rect(3, 8, 40, 14, C("white", 5))
    cv.hline(3, 40, 8, C("white", 6))
    cv.vline(3, 8, 14, C("white", 6))
    cv.vline(22, 8, 14, C("white", 4))  # subtle stone slab seam
    cv.hline(3, 40, 14, C("white", 4))

    # Crimson customer writing mat + white envelope & chained pen on front-left
    cv.rect(6, 10, 21, 13, C("red", 2))
    cv.hline(6, 21, 10, C("red", 3))
    cv.rect(7, 11, 11, 12, C("white", 6))
    cv.set(10, 11, C("red", 3))  # postage stamp on envelope!
    cv.hline(18, 20, 12, C("steel", 6))

    # Front lip (y=15) & 1px under-counter eave shadow (y=16)
    cv.hline(3, 40, 15, C("white", 6))
    cv.hline(3, 40, 16, C("white", 2))

    # Front vertical apron (y=17..28)
    cv.rect(3, 17, 40, 28, C("white", 5))
    cv.vline(22, 17, 26, C("white", 3))
    cv.vline(23, 17, 26, C("white", 6))

    # Iconic Korea Post crimson fascia band (y=18..23)
    cv.rect(3, 18, 40, 23, C("red", 2))
    cv.hline(3, 40, 18, C("red", 4))
    cv.hline(3, 28, 19, C("red", 3))
    cv.hline(3, 40, 23, C("maple", 2))

    # Crisp double-wing Korea Post swallow emblem (x=6..13, y=19..22)
    cv.hline(8, 13, 19, C("white", 6))
    cv.hline(6, 11, 20, C("white", 6))
    cv.hline(8, 12, 21, C("white", 5))
    cv.hline(6, 9, 22, C("white", 6))

    # Clean spaced pixel lettering "KOREA POST" (x=16..37, y=20..21)
    for tx in (16, 17, 19, 21, 22, 24, 26, 30, 31, 33, 34, 36):
        cv.set(tx, 20, C("white", 6))
    for tx in (16, 19, 21, 22, 24, 26, 30, 33, 34, 37):
        cv.set(tx, 21, C("white", 5))

    # Lower recessed kickplate (y=27..29)
    cv.rect(3, 27, 59, 28, C("steel", 2))
    cv.hline(2, 60, 29, out_stl)

    cv.hline(2, 41, 7, out_wht)
    cv.vline(2, 8, 28, out_wht)
    cv.vline(2, 18, 23, out_red)

    # --- Right section: Flush Built-in Digital Parcel Scale Bay (x=41..60) ---
    cv.hline(41, 60, 7, out_stl)
    cv.vline(41, 8, 28, C("steel", 2))
    cv.vline(60, 8, 28, out_stl)

    # Stainless weighing platform top (y=8..14 -> 7px deep brushed steel platen)
    cv.rect(42, 8, 59, 14, C("steel", 5))
    cv.hline(42, 59, 8, C("steel", 6))
    cv.vline(42, 8, 14, C("steel", 6))
    cv.hline(42, 59, 14, C("steel", 3))
    for gx in (45, 49, 53, 57):
        cv.vline(gx, 9, 13, C("steel", 4))

    # Scale front housing aligned cleanly with counter lip (y=15..26)
    cv.hline(42, 59, 15, C("steel", 6))
    cv.hline(42, 59, 16, C("steel", 2))
    cv.rect(42, 17, 59, 26, C("white", 4))
    cv.rect(42, 18, 59, 23, C("red", 2))
    cv.hline(42, 59, 18, C("red", 4))
    # Embedded front customer LED weight display ("02.4 kg")
    cv.rect(45, 19, 56, 22, C("kuro", 0))
    for lx in (47, 49, 50, 52, 54):
        cv.set(lx, 20, C("green", 5))
        cv.set(lx, 21, C("green", 4))

    # Taped cardboard parcel sitting on the weighing scale (x=45..55, y=4..13)
    cv.hline(46, 56, 13, C("steel", 3))  # contact shadow on platen
    cv.box_outline(45, 3, 55, 12, C("wood", 1))
    cv.rect(46, 4, 54, 7, C("cedar", 6))   # 4px 3/4 top face
    cv.hline(46, 54, 7, C("cedar", 5))
    cv.rect(46, 8, 54, 11, C("cedar", 4))  # front face
    cv.vline(54, 8, 11, C("cedar", 3))
    cv.vline(50, 4, 11, C("yellow", 4))    # packing tape
    cv.rect(47, 9, 49, 10, C("white", 6))
    cv.set(47, 9, C("red", 3))

    # Slim digital weight readout head on stalk at back-right (Class B: 1px top bezel)
    cv.vline(57, 5, 8, C("steel", 2))
    cv.vline(58, 5, 8, C("steel", 1))
    cv.box_outline(53, 1, 60, 5, C("kuro", 0))
    cv.hline(54, 59, 1, C("kuro", 4))
    cv.rect(54, 2, 59, 4, C("kuro", 1))
    for lx in (55, 57, 58):
        cv.set(lx, 3, C("green", 5))

    # --- Slim LCD Monitor on Left Counter (Class B: 1px slim top bezel) ---
    cv.rect(13, 10, 17, 11, C("kuro", 2))
    cv.vline(15, 8, 10, C("kuro", 1))
    cv.box_outline(9, 1, 21, 8, C("kuro", 0))
    cv.hline(10, 20, 1, C("kuro", 4))  # 1px slim metallic top edge!
    cv.rect(10, 2, 20, 7, C("glass", 6))
    cv.hline(10, 20, 2, C("red", 3))
    cv.rect(11, 4, 16, 6, C("white", 6))
    cv.hline(12, 15, 5, C("blue", 3))
    cv.rect(18, 4, 19, 6, C("glass", 3))
    cv.set(20, 8, C("green", 4))

    # Handheld barcode scanner in dock (x=24..27, y=6..11)
    cv.rect(24, 9, 27, 11, C("kuro", 2))
    cv.rect(24, 6, 26, 8, C("kuro", 1))
    cv.set(25, 6, C("red", 4))

    # --- Stamp & Red Ink-Pad Organizer Tray (x=29..39, y=8..13) ---
    cv.hline(30, 39, 13, C("white", 3))
    cv.box_outline(29, 8, 38, 12, C("wood", 2))
    cv.rect(30, 9, 37, 11, C("cream", 5))
    cv.rect(30, 10, 33, 11, C("red", 3))
    cv.set(31, 10, C("red", 4))
    cv.vline(35, 6, 10, C("wood", 4))
    cv.set(35, 5, C("red", 3))
    cv.vline(37, 7, 10, C("wood", 5))
    cv.set(37, 6, C("blue", 3))

    return cv


# ---------------------------------------------------------------------------
# 2. mo2k-c11-post-pack-table (3x2 = 48x32, Class A)
# Post-office self-packing station stocked with red-printed official parcel
# boxes, tape dispenser, scissors, and bubble wrap
# ---------------------------------------------------------------------------
def draw_post_pack_table() -> Canvas:
    cv = Canvas(48, 32)
    sh0, sh1 = C("pavement", 0), C("pavement", 1)

    # Ground contact shadow
    cv.rect(4, 30, 46, 30, sh0)
    cv.rect(45, 9, 46, 29, sh1)
    cv.vline(45, 11, 29, sh0)

    out_wood = C("wood", 1)
    out_red = C("maple", 0)

    # Strict Class A rectangular packing station: x=2..44, y=6..29
    # 8px deep 3/4 tabletop (y=6..13)
    cv.box_outline(2, 6, 44, 14, out_wood)
    cv.rect(3, 7, 43, 13, C("cream", 5))
    cv.hline(3, 43, 7, C("cream", 6))
    cv.vline(3, 7, 13, C("cream", 6))
    cv.hline(3, 43, 13, C("cream", 4))

    # Green self-healing cutting mat on center of worktop (x=18..33, y=8..12)
    cv.rect(18, 8, 33, 12, C("teal", 3))
    cv.hline(18, 33, 8, C("teal", 4))
    for gx in (21, 25, 29, 32):
        cv.vline(gx, 9, 11, C("teal", 4))

    # Front lip (y=14..15) in Korea Post crimson bumper + 1px eave shadow (y=16)
    cv.hline(2, 44, 14, C("red", 4))
    cv.hline(2, 44, 15, C("red", 2))
    for ry in (14, 15):
        cv.set(2, ry, out_red)
        cv.set(44, ry, out_red)

    # Lower storage cabinet (y=16..29) with 3 open cubbies
    cv.rect(2, 16, 44, 29, out_wood)
    cv.hline(3, 43, 16, C("wood", 2))
    cv.rect(3, 17, 43, 28, C("cedar", 4))
    for bx0, bx1 in ((4, 15), (17, 29), (31, 42)):
        cv.rect(bx0, 17, bx1, 26, C("wood", 1))
        cv.hline(bx0, bx1, 26, C("cedar", 3))
    cv.vline(16, 17, 27, C("cedar", 5))
    cv.vline(30, 17, 27, C("cedar", 5))
    cv.hline(3, 43, 28, C("wood", 3))

    # Cubby 1 (x=4..15): Stacked flat-packed official red-printed Korea Post boxes
    for sy, c_main, c_red in ((24, 4, 2), (21, 5, 3), (18, 6, 3)):
        cv.hline(5, 14, sy, C("cedar", c_main))
        cv.hline(5, 14, sy + 1, C("red", c_red))

    # Cubby 2 (x=17..29): Spare small/medium assembled red-printed boxes
    cv.rect(18, 20, 23, 25, C("cedar", 4))
    cv.hline(18, 23, 20, C("cedar", 6))
    cv.hline(18, 23, 22, C("red", 3))
    cv.rect(24, 21, 28, 25, C("cedar", 5))
    cv.hline(24, 28, 21, C("cedar", 6))
    cv.hline(24, 28, 23, C("red", 3))

    # Cubby 3 (x=31..42): Translucent sky-cyan bubble-wrap roll + white packing twine
    cv.rect(32, 19, 39, 25, C("glass", 5))
    cv.hline(32, 39, 19, C("glass", 6))
    for bx in (33, 35, 37):
        cv.set(bx, 21, C("white", 6))
        cv.set(bx + 1, 23, C("white", 6))
    cv.vline(39, 19, 25, C("glass", 4))
    cv.rect(40, 21, 41, 25, C("white", 5))
    cv.hline(40, 41, 23, C("red", 3))

    # --- Items on top of the packing station ---
    # 1) Official red-printed parcel box being packed on left (x=4..15, y=2..12)
    cv.hline(5, 16, 12, C("cream", 3))  # tabletop contact shadow
    cv.vline(16, 8, 12, C("cream", 3))
    cv.box_outline(4, 2, 15, 11, C("wood", 1))
    cv.rect(5, 3, 14, 6, C("cedar", 6))
    cv.hline(5, 14, 4, C("yellow", 4))  # tan packing tape sealing top seam
    cv.hline(5, 14, 6, C("cedar", 5))
    cv.rect(5, 7, 14, 10, C("cedar", 4))
    cv.hline(5, 14, 8, C("red", 3))
    cv.hline(6, 9, 9, C("red", 2))
    cv.rect(11, 8, 13, 10, C("white", 6))
    cv.set(12, 9, C("red", 3))

    # 2) Heavy desktop packing-tape dispenser (x=19..24, y=7..11)
    cv.hline(20, 25, 11, C("teal", 2))
    cv.rect(19, 8, 24, 10, C("navy", 2))
    cv.hline(19, 23, 8, C("navy", 3))
    cv.rect(21, 7, 23, 9, C("yellow", 4))
    cv.set(22, 8, C("navy", 1))
    cv.set(19, 9, C("steel", 6))

    # 3) Crisp red-handled open scissors on cutting mat (x=26..32, y=8..11)
    cv.set(26, 9, C("red", 4))     # upper finger loop
    cv.set(27, 9, C("red", 3))
    cv.set(26, 11, C("red", 4))    # lower finger loop
    cv.set(27, 11, C("red", 3))
    cv.set(28, 10, C("steel", 5))  # pivot screw
    cv.set(29, 9, C("steel", 6))   # upper blade
    cv.set(30, 9, C("steel", 6))
    cv.set(31, 8, C("steel", 5))
    cv.set(29, 10, C("steel", 5))  # lower blade
    cv.set(30, 11, C("steel", 6))
    cv.set(31, 11, C("steel", 5))

    # 4) Upright bubble-wrap sheet roll & waybill form stack on right (x=35..42, y=4..12)
    cv.hline(36, 42, 12, C("cream", 3))
    cv.box_outline(36, 4, 42, 10, C("glass", 3))
    cv.rect(37, 5, 41, 9, C("glass", 6))
    cv.set(38, 6, C("white", 6))
    cv.set(40, 7, C("white", 6))
    cv.set(37, 8, C("white", 6))
    cv.rect(34, 10, 40, 12, C("white", 6))
    cv.hline(34, 40, 10, C("red", 3))

    return cv


# ---------------------------------------------------------------------------
# 3. mo2k-c11-post-po-boxes (3x3 = 48x48, Class A)
# Classic grid of brass-and-steel post-office P.O. Box lockers with small
# numbered glass windows showing envelopes inside
# ---------------------------------------------------------------------------
def draw_post_po_boxes() -> Canvas:
    cv = Canvas(48, 48)
    sh0, sh1 = C("pavement", 0), C("pavement", 1)

    # Ground contact shadow
    cv.rect(4, 46, 46, 46, sh0)
    cv.rect(45, 5, 46, 45, sh1)
    cv.vline(45, 7, 45, sh0)

    # Strict Class A vertical-walled cabinet x=2..44, y=2..45
    out_stl = C("steel", 0)
    cv.box_outline(2, 2, 44, 45, out_stl)

    # 7px deep brushed-steel cabinet top deck (y=2..8) with modular panel seams & metallic sheen
    cv.rect(3, 3, 43, 8, C("steel", 4))
    cv.hline(3, 43, 3, C("steel", 6))
    cv.vline(3, 3, 8, C("steel", 5))
    cv.hline(3, 43, 8, C("steel", 3))
    for sx in (16, 30):
        cv.vline(sx, 3, 8, C("steel", 3))
        cv.vline(sx + 1, 3, 8, C("steel", 5))
    # Subtle brushed-steel light band across top deck
    cv.hline(5, 14, 5, C("steel", 5))
    cv.hline(19, 28, 5, C("steel", 5))

    # Front cornice edge (y=9) + 1px eave shadow (y=10)
    cv.hline(3, 43, 9, C("steel", 6))
    cv.hline(3, 43, 10, C("steel", 1))

    # Post-office crimson & brass header fascia (y=11..14)
    cv.rect(3, 11, 43, 14, C("maple", 3))
    cv.hline(3, 43, 11, C("red", 3))
    cv.hline(3, 43, 14, C("maple", 1))
    # White swallow postal badge + crisp brass "P.O. BOX" glyphs
    cv.rect(5, 12, 8, 13, C("white", 6))
    cv.set(6, 12, C("red", 3))
    # P . O .   B O X
    for px in (12, 13, 17, 18, 24, 25, 28, 29, 32, 34):
        cv.set(px, 12, C("yellow", 5))
    for px in (12, 15, 17, 18, 20, 24, 25, 28, 29, 33):
        cv.set(px, 13, C("yellow", 4))

    # Inner steel grid frame (y=15..42)
    cv.rect(3, 15, 43, 42, C("steel", 1))

    has_mail = {
        (0, 0): "white",
        (1, 0): None,
        (2, 0): "airmail",
        (3, 0): "cream",
        (4, 0): None,
        (0, 1): None,
        (1, 1): "cream",
        (2, 1): "white",
        (3, 1): None,
        (4, 1): "airmail",
        (0, 2): "white",
        (1, 2): None,
        (2, 2): "cream",
        (3, 2): "white",
        (4, 2): None,
    }

    for r_idx, ry in enumerate((16, 23, 30)):
        for c_idx, cx in enumerate((4, 12, 20, 28, 36)):
            cv.rect(cx, ry, cx + 6, ry + 5, C("yellow", 3))
            cv.hline(cx, cx + 6, ry, C("yellow", 5))
            cv.vline(cx, ry, ry + 5, C("yellow", 4))
            cv.hline(cx, cx + 6, ry + 5, C("yellow", 1))
            cv.vline(cx + 6, ry, ry + 5, C("yellow", 2))
            cv.set(cx + 2, ry, C("white", 6))
            cv.set(cx + 3, ry, C("yellow", 2))

            cv.rect(cx + 1, ry + 1, cx + 4, ry + 3, C("glass", 1))
            cv.set(cx + 1, ry + 1, C("glass", 3))
            mail = has_mail[(c_idx, r_idx)]
            if mail == "white":
                cv.hline(cx + 1, cx + 4, ry + 3, C("white", 6))
                cv.hline(cx + 2, cx + 4, ry + 2, C("white", 4))
            elif mail == "cream":
                cv.hline(cx + 1, cx + 3, ry + 3, C("cream", 6))
                cv.set(cx + 2, ry + 2, C("cream", 4))
            elif mail == "airmail":
                cv.hline(cx + 1, cx + 4, ry + 3, C("white", 6))
                cv.set(cx + 1, ry + 3, C("red", 3))
                cv.set(cx + 3, ry + 3, C("blue", 4))
                cv.hline(cx + 2, cx + 4, ry + 2, C("white", 5))

            cv.set(cx + 5, ry + 2, C("steel", 5))
            cv.set(cx + 5, ry + 3, C("wood", 0))

    # Bottom row (y=37..42): 3 wider brass parcel P.O. lockers
    for idx, (lx0, lx1) in enumerate(((4, 15), (17, 29), (31, 42))):
        cv.rect(lx0, 37, lx1, 42, C("yellow", 3))
        cv.hline(lx0, lx1, 37, C("yellow", 5))
        cv.vline(lx0, 37, 42, C("yellow", 4))
        cv.hline(lx0, lx1, 42, C("yellow", 1))
        cv.rect(lx0 + 2, 39, lx1 - 4, 40, C("glass", 1))
        if idx != 1:
            cv.hline(lx0 + 3, lx1 - 5, 40, C("cedar", 6))
        else:
            cv.set(lx0 + 2, 39, C("glass", 3))
        cv.set(lx1 - 2, 39, C("steel", 6))
        cv.set(lx1 - 2, 40, C("wood", 0))

    cv.hline(3, 43, 43, C("steel", 3))
    cv.hline(3, 43, 44, C("steel", 2))

    return cv


# ---------------------------------------------------------------------------
# 4. mo2k-c11-post-mail-cage (2x3 = 32x48, Class C)
# Wheeled red-mesh postal sorting roll-cage piled high with taped cardboard
# parcels and canvas mail sacks
# ---------------------------------------------------------------------------
def draw_post_mail_cage() -> Canvas:
    cv = Canvas(32, 48)
    sh0, sh1 = C("pavement", 0), C("pavement", 1)

    # Ground contact shadow under base & 4 caster wheels
    cv.rect(4, 45, 29, 46, sh0)
    cv.rect(27, 41, 29, 45, sh1)

    red_out = C("maple", 0)
    red_dk = C("red", 1)
    red_mid = C("red", 2)
    red_lt = C("red", 3)
    red_hi = C("red", 4)

    # Open-topped Class C tubular roll-tainer frame:
    # Rear top horizontal rail sits at y=6..7 so top mail sack & parcel protrude OVER the rim (y=2..6)!
    cv.hline(5, 25, 6, red_out)
    cv.hline(5, 25, 7, red_mid)

    # Left & right vertical tubular side frames (x=3..4 and x=26..27, y=7..40)
    cv.rect(3, 7, 4, 40, red_out)
    cv.vline(4, 8, 39, red_lt)
    cv.vline(3, 8, 39, red_dk)
    cv.hline(3, 4, 7, red_hi)  # top post cap!

    cv.rect(26, 7, 27, 40, red_out)
    cv.vline(26, 8, 39, red_mid)
    cv.vline(27, 8, 39, red_out)
    cv.set(26, 7, red_hi)      # top post cap!

    # --- Piled Cargo Overflowing Above the Open Roll-Cage Rim ---
    # 1) Top-left bulging cream canvas mail sack protruding up to y=2 (x=6..15, y=2..17)
    cv.box_outline(6, 6, 14, 17, C("cream", 1))
    cv.rect(7, 6, 13, 16, C("cream", 5))
    cv.vline(7, 7, 15, C("cream", 6))
    cv.vline(13, 7, 15, C("cream", 3))
    # Tied mail-sack ears & crimson cord rising above the back rail at y=2..5!
    cv.rect(8, 2, 12, 4, C("cream", 6))
    cv.set(8, 2, C("cream", 4))
    cv.set(10, 2, C("cream", 3))
    cv.set(12, 2, C("cream", 4))
    cv.hline(8, 12, 5, C("red", 3))
    cv.rect(13, 5, 14, 6, C("white", 6))  # hanging shipping tag
    # Postal blue & red airmail stripe across mail sack
    cv.hline(7, 13, 11, C("blue", 3))
    cv.hline(7, 13, 12, C("red", 3))

    # 2) Top-right stacked cardboard parcel protruding above cage rim (x=15..25, y=4..16)
    cv.box_outline(15, 4, 25, 16, C("wood", 1))
    cv.rect(16, 5, 24, 8, C("cedar", 6))   # 4px 3/4 top face!
    cv.hline(16, 24, 8, C("cedar", 5))
    cv.rect(16, 9, 24, 15, C("cedar", 4))
    cv.vline(20, 5, 15, C("yellow", 4))    # packing tape strip
    cv.rect(17, 10, 19, 12, C("white", 6))
    cv.set(17, 10, C("red", 3))

    # 3) Middle row: White EMS/Express box (left x=5..13, y=17..26) + Kraft parcel (right x=14..25, y=17..27)
    cv.box_outline(5, 17, 13, 26, C("white", 1))
    cv.rect(6, 18, 12, 20, C("white", 6))
    cv.rect(6, 21, 12, 25, C("white", 5))
    cv.hline(6, 12, 22, C("red", 3))
    cv.hline(6, 10, 23, C("blue", 3))

    cv.box_outline(14, 17, 25, 27, C("wood", 1))
    cv.rect(15, 18, 24, 20, C("cha", 6))
    cv.rect(15, 21, 24, 26, C("cha", 5))
    cv.hline(15, 24, 23, C("red", 2))
    cv.rect(20, 22, 23, 24, C("white", 6))

    # 4) Bottom row: Heavy brown parcel (x=5..16, y=27..38) + second canvas mailbag (x=17..25, y=28..38)
    cv.box_outline(5, 27, 16, 38, C("wood", 1))
    cv.rect(6, 28, 15, 37, C("cedar", 4))
    cv.hline(6, 15, 28, C("cedar", 5))
    cv.vline(10, 28, 37, C("yellow", 3))
    cv.rect(12, 31, 14, 33, C("white", 6))

    cv.box_outline(17, 28, 25, 38, C("cream", 1))
    cv.rect(18, 29, 24, 37, C("cream", 4))
    cv.hline(18, 24, 33, C("red", 3))

    # --- Front Red Wire-Mesh Gate & Upper Retaining Strap ---
    cv.hline(4, 26, 13, red_hi)
    cv.rect(14, 12, 16, 14, C("steel", 5))  # metal latch buckle

    # Half-height red steel wire-mesh front gate (y=20..38)
    cv.hline(4, 26, 20, red_hi)
    cv.hline(4, 26, 21, red_out)
    for wx in (8, 13, 18, 22):
        for wy in range(22, 39):
            cv.set(wx, wy, red_lt if wy % 2 == 0 else red_dk)
    for wy in (26, 32):
        cv.hline(5, 25, wy, red_mid)

    # Clipboard sorting manifest hooked on front-left mesh (x=6..10, y=22..27)
    cv.box_outline(6, 22, 10, 27, C("steel", 1))
    cv.rect(7, 23, 9, 26, C("white", 6))
    cv.hline(7, 9, 22, C("red", 3))
    cv.set(8, 24, C("blue", 3))

    # --- Heavy Steel Base Platform (y=39..41) & 4 Offset Swivel Casters ---
    cv.box_outline(3, 39, 27, 41, red_out)
    cv.hline(4, 26, 39, red_hi)
    cv.hline(4, 26, 40, C("steel", 4))

    for rx in (7, 22):
        cv.rect(rx, 41, rx + 1, 43, C("kuro", 1))
    for fx in (4, 24):
        cv.hline(fx, fx + 2, 42, C("steel", 5))
        cv.rect(fx, 43, fx + 2, 45, C("kuro", 1))
        cv.set(fx + 1, 44, C("steel", 4))

    return cv


# ---------------------------------------------------------------------------
# 5. mo2k-c11-mailbox-red-kr (1x3 = 16x48, Class A)
# Iconic bright-crimson standing street postbox with twin mail slots,
# rounded weather hood, and white postal emblem
# ---------------------------------------------------------------------------
def draw_mailbox_red_kr() -> Canvas:
    cv = Canvas(16, 48)
    sh0, sh1 = C("pavement", 0), C("pavement", 1)

    # Ground contact shadow
    cv.rect(2, 45, 15, 46, sh0)
    cv.rect(14, 41, 15, 45, sh1)

    out_red = C("maple", 0)
    red_dk = C("red", 1)
    red_mid = C("red", 2)
    red_lt = C("red", 3)
    red_hi = C("red", 4)
    red_spec = C("red", 5)

    # Class A rounded 3/4 weather hood top cap (y=4..11 -> 8px deep 3/4 dome cap!)
    # Strictly vertical main postbox walls x=1..13 from y=6..41
    cv.hline(3, 11, 4, out_red)
    cv.hline(2, 12, 5, out_red)
    cv.hline(3, 11, 5, red_hi)
    cv.rect(2, 6, 12, 10, red_lt)
    cv.vline(1, 6, 41, out_red)
    cv.vline(13, 6, 41, out_red)
    # Warm top-left specular dome highlight
    cv.hline(3, 9, 6, red_spec)
    cv.hline(2, 8, 7, red_hi)
    cv.set(3, 8, red_spec)
    cv.vline(12, 6, 10, red_mid)
    # Front hood brim at y=11 + 1px under-hood eave shadow at y=12
    cv.hline(2, 12, 11, red_hi)
    cv.set(2, 11, red_spec)
    cv.hline(2, 12, 12, C("maple", 1))

    # Main vertical crimson postbox body (y=13..40, x=2..12)
    cv.rect(2, 13, 12, 40, red_lt)
    cv.vline(2, 13, 40, red_hi)
    cv.rect(10, 13, 12, 40, red_mid)
    cv.vline(12, 13, 40, red_dk)

    # --- Twin Mail Slots (y=14..18): Left Domestic (x=3..6) & Right Express (x=8..11) ---
    cv.hline(3, 6, 14, C("white", 6))
    cv.hline(8, 11, 14, C("yellow", 5))
    cv.rect(3, 15, 6, 16, out_red)
    cv.rect(8, 15, 11, 16, out_red)
    cv.vline(7, 14, 17, red_hi)  # crisp center divider between twin slots!
    cv.hline(3, 6, 17, red_hi)
    cv.hline(8, 11, 17, red_hi)
    cv.hline(2, 12, 19, red_dk)
    cv.hline(2, 11, 20, red_hi)

    # --- Crisp White Korean Postal Double-Wing Swallow Emblem (y=22..26) ---
    cv.hline(5, 11, 22, C("white", 6))
    cv.hline(3, 9, 23, C("white", 6))
    cv.hline(5, 10, 24, C("white", 5))
    cv.hline(3, 7, 25, C("white", 6))
    # Collection schedule plate below emblem (y=28..31)
    cv.rect(4, 28, 10, 31, C("white", 6))
    cv.hline(4, 10, 28, C("blue", 3))
    cv.hline(5, 9, 30, C("steel", 4))

    # Lower collection door seam (y=33..39)
    cv.box_outline(3, 33, 11, 39, red_dk)
    cv.set(10, 36, C("steel", 6))

    # Bolted granite/steel ground pedestal plinth (x=0..14, y=41..45)
    cv.box_outline(0, 41, 14, 45, C("steel", 0))
    cv.hline(1, 13, 41, C("steel", 4))
    cv.rect(1, 42, 13, 44, C("steel", 2))
    cv.vline(1, 42, 44, C("steel", 3))
    cv.set(2, 44, C("steel", 5))
    cv.set(12, 44, C("steel", 4))

    return cv


# ---------------------------------------------------------------------------
# 6. mo2k-c11-civic-desk-gov (4x2 = 64x32, Class B)
# Welcoming oak-and-blue municipal citizen-service counter with dual slim
# screens, glass divider, and 'CIVIL SERVICE' header
# ---------------------------------------------------------------------------
def draw_civic_desk_gov() -> Canvas:
    cv = Canvas(64, 32)
    sh0, sh1 = C("pavement", 0), C("pavement", 1)

    # Ground contact shadow
    cv.rect(4, 30, 62, 30, sh0)
    cv.rect(61, 11, 62, 29, sh1)
    cv.vline(61, 13, 29, sh0)

    out_oak = C("wood", 1)
    out_blu = C("blue", 0)
    out_stl = C("steel", 0)

    # --- Overhead Slim 'CIVIL SERVICE' Municipal Header Portal (Class B: 1px top bezel) ---
    for px in (5, 31, 57):
        cv.vline(px, 5, 11, C("steel", 5))
        cv.vline(px + 1, 5, 11, C("steel", 2))

    cv.box_outline(3, 0, 59, 5, out_blu)
    cv.hline(4, 58, 1, C("blue", 4))  # 1px slim top bezel highlight
    cv.rect(4, 2, 58, 4, C("blue", 2))

    # Bay number badges: [1] on left (x=5..8), [2] on right (x=54..57)
    cv.rect(5, 2, 8, 4, C("yellow", 5))
    cv.vline(6, 2, 4, C("blue", 1))
    cv.rect(54, 2, 57, 4, C("yellow", 5))
    cv.set(55, 2, C("blue", 1))
    cv.set(56, 3, C("blue", 1))
    cv.set(55, 4, C("blue", 1))

    # Crisp uncluttered micro-letter blocks: "CIVIL" (x=15..27) + "SERVICE" (x=33..49)
    # C(15..16) I(18) V(20..21) I(23) L(25..26)
    for lx in (15, 16, 18, 20, 21, 23, 25):
        cv.set(lx, 2, C("white", 6))
    for lx in (15, 18, 20, 21, 23, 25, 26):
        cv.set(lx, 3, C("white", 5))
    # S(33..34) E(36..37) R(39..40) V(42) I(44) C(46..47) E(49..50)
    for lx in (33, 34, 36, 37, 39, 40, 42, 44, 46, 47, 49, 50):
        cv.set(lx, 2, C("white", 6))
    for lx in (34, 36, 37, 39, 42, 44, 46, 49, 50):
        cv.set(lx, 3, C("white", 5))

    # --- Main Oak-and-Blue Counter Body (x=2..60, y=9..29) ---
    cv.box_outline(2, 9, 60, 29, out_oak)
    cv.rect(3, 10, 59, 15, C("cedar", 5))
    cv.hline(3, 59, 10, C("cedar", 6))
    cv.vline(3, 10, 15, C("cedar", 6))
    cv.hline(3, 59, 15, C("cedar", 4))

    cv.hline(3, 59, 16, C("cedar", 6))
    cv.hline(3, 59, 17, C("wood", 2))

    # Front vertical apron (y=18..28): Warm oak vertical slats + Royal-blue civic band
    cv.rect(3, 18, 59, 27, C("cedar", 4))
    for sx in range(5, 59, 4):
        cv.vline(sx, 18, 26, C("cedar", 5))
        cv.vline(sx + 2, 18, 26, C("cedar", 3))
    cv.rect(30, 18, 32, 27, C("white", 5))

    for bx0, bx1 in ((4, 29), (33, 58)):
        cv.rect(bx0, 20, bx1, 24, C("blue", 2))
        cv.hline(bx0, bx1, 20, C("blue", 4))
        cv.hline(bx0, bx1, 24, C("blue", 1))
        cv.rect(bx0 + 3, 21, bx0 + 5, 23, C("white", 6))
        cv.set(bx0 + 4, 22, C("teal", 4))
        cv.hline(bx0 + 8, bx1 - 4, 22, C("blue", 5))

    cv.rect(3, 27, 59, 28, C("steel", 3))
    cv.hline(2, 60, 29, out_stl)

    # --- Clear Glass Divider & Dual Slim Monitors on Countertop (Class B) ---
    for gx0, gx1 in ((7, 29), (33, 55)):
        cv.hline(gx0, gx1, 6, C("glass", 6))
        cv.vline(gx0, 7, 12, C("glass", 5))
        cv.vline(gx1, 7, 12, C("glass", 5))
        # Subtle glass glint
        cv.set(gx0 + 2, 8, C("white", 6))
        cv.set(gx0 + 3, 9, C("glass", 6))
        # Pass-through document slot arch at y=11..12
        cv.hline(gx0 + 5, gx1 - 5, 11, C("glass", 6))

    # Dual Slim LCD Screens (Bay 1: x=12..22, Bay 2: x=38..48, y=7..12)
    for mx0 in (12, 38):
        cv.box_outline(mx0, 7, mx0 + 10, 12, C("kuro", 0))
        cv.hline(mx0 + 1, mx0 + 9, 7, C("kuro", 4))
        cv.rect(mx0 + 1, 8, mx0 + 9, 11, C("glass", 6))
        cv.hline(mx0 + 1, mx0 + 9, 8, C("blue", 3))
        cv.hline(mx0 + 2, mx0 + 6, 10, C("blue", 4))
        cv.hline(mx0 + 4, mx0 + 6, 13, C("kuro", 2))

    # Citizen form trays & signature pads on the oak deck
    cv.rect(24, 11, 28, 14, C("white", 6))
    cv.set(27, 13, C("red", 3))
    cv.rect(8, 12, 10, 14, C("blue", 3))
    cv.rect(50, 11, 54, 14, C("yellow", 5))
    cv.rect(34, 12, 36, 14, C("blue", 3))

    return cv


# ---------------------------------------------------------------------------
# 7. mo2k-c11-civic-doc-kiosk (2x3 = 32x48, Class B)
# Official sky-blue and white government unattended certificate kiosk with
# fingerprint reader, screen, and paper tray
# ---------------------------------------------------------------------------
def draw_civic_doc_kiosk() -> Canvas:
    cv = Canvas(32, 48)
    sh0, sh1 = C("pavement", 0), C("pavement", 1)

    # Ground contact shadow
    cv.rect(6, 46, 28, 46, sh0)
    cv.rect(26, 6, 28, 45, sh1)
    cv.vline(26, 8, 45, sh0)

    out_blu = C("blue", 0)
    out_wht = C("coolwhite", 0)
    out_stl = C("steel", 0)

    # 1) Top 6px deep 3/4 sky-blue canopy hood (y=3..8)
    cv.box_outline(4, 3, 25, 9, out_blu)
    cv.rect(5, 4, 24, 8, C("blue", 4))
    cv.hline(5, 24, 4, C("blue", 5))
    cv.vline(5, 4, 8, C("blue", 5))
    cv.hline(7, 18, 5, C("blue", 5))  # top hood specular highlight
    cv.hline(5, 24, 8, C("blue", 3))
    cv.hline(5, 24, 9, C("blue", 5))

    # 2) Illuminated Government Header Sign ("무인민원발급기", y=10..14)
    cv.box_outline(4, 10, 25, 14, out_blu)
    cv.rect(5, 10, 24, 13, C("blue", 3))
    cv.hline(5, 24, 10, C("blue", 2))
    cv.rect(6, 11, 8, 13, C("white", 6))
    cv.set(7, 11, C("red", 3))
    cv.set(7, 12, C("blue", 3))
    for tx in (10, 11, 13, 14, 16, 17, 19, 20, 22, 23):
        cv.set(tx, 11, C("white", 6))
        cv.set(tx, 12, C("blue", 5))

    # 3) Upper Touchscreen Alcove (y=15..24)
    cv.vline(4, 15, 44, out_wht)
    cv.vline(25, 15, 44, out_blu)
    cv.rect(5, 15, 7, 24, C("white", 6))
    cv.rect(22, 15, 24, 24, C("blue", 4))
    cv.vline(23, 17, 22, C("blue", 3))  # subtle speaker/service seam
    cv.box_outline(8, 15, 21, 24, C("kuro", 0))
    cv.rect(9, 16, 20, 23, C("white", 6))
    cv.hline(9, 20, 16, C("blue", 3))
    cv.rect(10, 18, 14, 20, C("blue", 4))
    cv.rect(15, 18, 19, 20, C("teal", 4))
    cv.rect(10, 21, 14, 22, C("orange", 4))
    cv.rect(15, 21, 19, 22, C("blue", 5))

    # 4) Protruding 5px-deep 3/4 Biometric & Payment Shelf (y=25..29)
    cv.hline(5, 24, 25, C("coolwhite", 5))
    cv.rect(5, 26, 24, 28, C("coolwhite", 4))
    cv.hline(5, 24, 29, C("white", 6))
    cv.hline(5, 24, 30, C("coolwhite", 1))
    # Card reader (left), PIN keypad (center), glowing cyan Fingerprint Platen (right)
    cv.rect(6, 26, 10, 27, C("kuro", 1))
    cv.set(7, 26, C("green", 4))
    cv.rect(12, 26, 16, 28, C("steel", 4))
    cv.set(13, 27, C("steel", 6))
    cv.set(15, 27, C("steel", 6))
    cv.box_outline(18, 26, 22, 28, C("kuro", 1))
    cv.rect(19, 27, 21, 27, C("teal", 5))
    cv.set(20, 26, C("glass", 6))

    # 5) Lower Cabinet + Certificate Paper Output Tray (y=31..44)
    cv.rect(5, 31, 21, 42, C("white", 5))
    cv.vline(5, 31, 42, C("white", 6))
    cv.rect(22, 31, 24, 42, C("blue", 4))
    cv.vline(24, 31, 42, C("blue", 3))
    for vy in (35, 37, 39):
        cv.set(23, vy, C("blue", 2))  # cooling louver dots

    cv.box_outline(8, 33, 20, 40, C("steel", 1))
    cv.rect(9, 34, 19, 39, C("kuro", 1))
    cv.rect(11, 35, 17, 39, C("white", 6))
    cv.hline(12, 16, 36, C("blue", 3))
    cv.hline(12, 15, 37, C("steel", 4))
    cv.set(16, 38, C("red", 3))  # official red certificate seal!

    cv.box_outline(4, 43, 25, 45, out_stl)
    cv.hline(5, 24, 44, C("steel", 3))

    return cv


# ---------------------------------------------------------------------------
# 8. mo2k-c11-voting-booth-2p (3x3 = 48x48, Class C)
# Pair of clean white-and-navy civic election privacy voting booths with
# curtain flaps and ballot stamp ledge
# ---------------------------------------------------------------------------
def draw_voting_booth_2p() -> Canvas:
    cv = Canvas(48, 48)
    sh0, sh1 = C("pavement", 0), C("pavement", 1)

    # Ground contact shadow
    cv.rect(4, 45, 45, 46, sh0)
    cv.rect(43, 40, 45, 44, sh1)

    out_frm = C("coolwhite", 0)
    out_nvy = C("navy", 0)

    # Class C 6px deep 3/4 open top frame & translucent roof panels (y=3..8)
    cv.box_outline(3, 3, 43, 9, out_frm)
    cv.rect(4, 4, 22, 8, C("coolwhite", 5))
    cv.rect(24, 4, 42, 8, C("coolwhite", 5))
    cv.vline(23, 3, 9, out_frm)
    cv.rect(6, 5, 20, 7, C("coolwhite", 3))
    cv.rect(26, 5, 40, 7, C("coolwhite", 3))
    cv.hline(4, 42, 4, C("white", 6))

    # Front Navy Election Header Fascia (y=9..13)
    cv.box_outline(3, 9, 43, 13, out_nvy)
    cv.rect(4, 10, 22, 12, C("navy", 2))
    cv.rect(24, 10, 42, 12, C("navy", 2))
    cv.vline(23, 9, 13, out_nvy)
    cv.hline(4, 22, 10, C("navy", 3))
    cv.hline(24, 42, 10, C("navy", 3))
    for bx in (5, 25):
        cv.rect(bx, 10, bx + 3, 12, C("white", 6))
        cv.set(bx + 1, 11, C("red", 3))
        cv.hline(bx + 6, bx + 14, 11, C("white", 6))

    # Slender vertical tubular uprights extending down to front feet y=45
    for px in (3, 22, 42):
        cv.vline(px, 14, 45, out_frm)
        cv.vline(px + 1, 14, 45, C("white", 6))
        if px == 22:
            cv.vline(24, 14, 45, out_frm)
            cv.vline(23, 14, 45, C("coolwhite", 4))

    # Rear legs offset higher & darker (y=36..41) for Class C 3/4 depth!
    for rpx in (6, 20, 26, 40):
        cv.vline(rpx, 36, 41, C("steel", 1))
        cv.vline(rpx + 1, 36, 41, C("steel", 2))

    # --- Left Booth (x=5..21): Parted Navy Curtains revealing 3/4 Ballot Stamping Ledge! ---
    cv.rect(5, 14, 21, 21, C("coolwhite", 2))
    # Official "투표안내" instruction mini-poster on inner back wall (x=10..16, y=15..19)
    cv.rect(10, 15, 16, 19, C("white", 6))
    cv.hline(10, 16, 15, C("blue", 3))
    cv.set(11, 17, C("red", 3))
    cv.hline(13, 15, 17, C("steel", 3))
    cv.hline(11, 15, 18, C("steel", 4))

    cv.rect(5, 28, 21, 36, C("navy", 0))  # shaded interior below ledge
    # Interior 3/4 Ballot Stamping Ledge (y=22..27 -> 5px deep shelf!)
    cv.rect(7, 22, 19, 25, C("cream", 5))
    cv.hline(7, 19, 22, C("cream", 6))
    cv.hline(7, 19, 26, C("cream", 3))
    cv.hline(7, 19, 27, C("wood", 1))
    # White ballot paper + red Korean ballot stamp ("기표용구") + tether cord
    cv.rect(10, 23, 14, 25, C("white", 6))
    cv.set(12, 24, C("red", 3))
    cv.rect(16, 23, 17, 24, C("red", 3))
    cv.set(15, 25, C("kuro", 2))

    # Parted left & right navy privacy curtain drapes
    for cx0, cx1 in ((5, 8), (18, 21)):
        cv.rect(cx0, 14, cx1, 37, C("navy", 2))
        cv.vline(cx0, 14, 37, C("navy", 3))
        cv.vline(cx0 + 2, 14, 37, C("navy", 1))
        cv.vline(cx1, 14, 37, out_nvy)
        cv.hline(cx0, cx1, 25, C("white", 5))
        cv.hline(cx0, cx1, 36, C("white", 5))
        cv.hline(cx0, cx1, 37, out_nvy)

    # --- Right Booth (x=25..41): Closed Pleated Navy Privacy Curtain Flaps ---
    cv.rect(25, 14, 41, 37, C("navy", 2))
    cv.hline(25, 41, 14, C("navy", 1))
    for fx in (26, 29, 32, 35, 38, 40):
        cv.vline(fx, 15, 35, C("navy", 3))
        cv.vline(fx + 1, 15, 35, C("navy", 1))
    cv.vline(33, 15, 37, out_nvy)
    cv.vline(34, 15, 35, C("navy", 4))
    cv.set(29, 22, C("white", 5))
    cv.set(37, 22, C("white", 5))
    cv.hline(25, 32, 36, C("white", 5))
    cv.hline(34, 41, 36, C("white", 5))
    cv.hline(25, 41, 37, out_nvy)

    cv.hline(5, 21, 39, sh1)
    cv.hline(25, 41, 39, sh1)
    for fx in (3, 22, 24, 42):
        cv.set(fx, 45, C("kuro", 1))
        if fx + 1 <= 43:
            cv.set(fx + 1, 45, C("kuro", 1))

    return cv


# ---------------------------------------------------------------------------
# 9. mo2k-c11-ballot-box-seal (2x2 = 32x32, Class A)
# Official reinforced white-and-blue locked civic election ballot box with
# red security seal and top paper slot
# ---------------------------------------------------------------------------
def draw_ballot_box_seal() -> Canvas:
    cv = Canvas(32, 32)
    sh0, sh1 = C("pavement", 0), C("pavement", 1)

    # Ground contact shadow
    cv.rect(5, 30, 29, 30, sh0)
    cv.rect(28, 6, 29, 29, sh1)
    cv.vline(28, 8, 29, sh0)

    out_blu = C("blue", 0)
    out_wht = C("coolwhite", 0)

    # Strict Class A vertical-walled reinforced election ballot box: x=3..27, y=3..29
    # 7px deep reinforced lid top surface (y=3..9)
    cv.box_outline(3, 3, 27, 11, out_blu)
    cv.rect(4, 4, 26, 9, C("white", 5))
    cv.hline(4, 26, 4, C("white", 6))
    cv.vline(4, 4, 9, C("white", 6))
    cv.hline(4, 26, 9, C("coolwhite", 4))

    # Molded royal-blue reinforced lid corners on top deck
    for cx0, cx1 in ((4, 6), (24, 26)):
        cv.rect(cx0, 4, cx1, 5, C("blue", 4))
        cv.rect(cx0, 8, cx1, 9, C("blue", 3))

    # Top centered ballot insertion slot (x=9..21, y=5..7) + folded ballot entering!
    cv.box_outline(9, 5, 21, 7, C("steel", 2))
    cv.hline(10, 20, 6, C("navy", 0))
    cv.rect(14, 4, 18, 6, C("cream", 6))
    cv.set(16, 5, C("red", 3))

    # Lid front overhang rim (y=10..11) + metal side toggle clasps at x=8 and x=22
    cv.hline(4, 26, 10, C("blue", 4))
    cv.hline(7, 23, 10, C("white", 6))
    cv.hline(4, 26, 11, C("blue", 2))

    # Main vertical box body (x=3..27, y=12..29)
    cv.vline(3, 12, 29, out_wht)
    cv.vline(27, 12, 29, out_blu)
    cv.hline(3, 27, 29, out_blu)

    cv.hline(4, 26, 12, C("coolwhite", 1))  # 1px crisp under-lid eave shadow
    cv.rect(4, 13, 26, 27, C("white", 5))
    cv.vline(4, 13, 26, C("white", 6))
    cv.vline(26, 13, 26, C("coolwhite", 3))
    # Subtle structural vertical ribs on white reinforced body
    cv.vline(8, 13, 26, C("coolwhite", 4))
    cv.vline(22, 13, 26, C("coolwhite", 4))

    # Steel side toggle latches at lid seam (x=8, x=22, y=11..13)
    for lx in (8, 22):
        cv.vline(lx, 11, 13, C("steel", 5))
        cv.set(lx, 13, C("steel", 2))

    # Blue reinforced corner pilasters & bottom bumper skirt
    cv.rect(4, 13, 5, 28, C("blue", 3))
    cv.vline(4, 13, 27, C("blue", 4))
    cv.rect(25, 13, 26, 28, C("blue", 2))
    cv.hline(4, 26, 27, C("blue", 3))
    cv.hline(4, 26, 28, C("blue", 2))

    # Flush side carrying handles (x=2, x=28, y=15..18)
    cv.vline(2, 15, 18, C("steel", 2))
    cv.vline(28, 15, 18, C("steel", 1))

    # --- Brass Padlock + Bright Red Tamper-Evident Security Seal (x=13..17, y=11..17) ---
    cv.rect(13, 11, 17, 16, C("red", 3))
    cv.hline(13, 17, 11, C("red", 4))
    cv.set(15, 13, C("white", 6))
    cv.set(14, 14, C("white", 5))
    cv.set(16, 14, C("white", 5))
    cv.rect(14, 15, 16, 17, C("yellow", 4))
    cv.set(14, 15, C("yellow", 5))
    cv.set(15, 16, C("yellow", 1))

    # Official Civic Election Blue Banner & Ballot Emblem on Front (x=8..22, y=19..25)
    cv.box_outline(8, 19, 22, 25, C("blue", 1))
    cv.rect(9, 20, 21, 24, C("blue", 3))
    cv.hline(9, 21, 20, C("blue", 4))
    cv.rect(10, 21, 12, 23, C("white", 6))
    cv.set(11, 22, C("red", 3))
    cv.hline(14, 20, 21, C("white", 6))
    cv.hline(14, 19, 23, C("blue", 5))

    return cv


# ---------------------------------------------------------------------------
# 10. mo2k-c11-civic-brochure-rk (2x3 = 32x48, Class C)
# Clean metal municipal lobby literature stand neatly stocked with colorful
# public-service guides and city maps
# ---------------------------------------------------------------------------
def draw_civic_brochure_rk() -> Canvas:
    cv = Canvas(32, 48)
    sh0, sh1 = C("pavement", 0), C("pavement", 1)

    # Ground contact shadow under open metal stand legs
    cv.rect(5, 45, 28, 46, sh0)
    cv.rect(26, 40, 28, 44, sh1)

    out_stl = C("steel", 0)
    out_blu = C("blue", 0)

    # Class C rear stabilizer frame & legs offset higher & darker (y=2..4 top brace, y=38..41 rear feet)
    cv.hline(7, 23, 2, C("steel", 1))
    for rx in (7, 22):
        cv.vline(rx, 38, 41, C("steel", 1))
        cv.vline(rx + 1, 38, 41, C("steel", 2))

    # Main side tubular steel uprights extending forward/down to front curved feet at y=45
    cv.vline(5, 3, 45, out_stl)
    cv.vline(6, 3, 45, C("steel", 5))
    cv.vline(24, 3, 45, C("steel", 4))
    cv.vline(25, 3, 45, out_stl)
    cv.rect(4, 44, 7, 45, C("steel", 2))
    cv.set(5, 44, C("steel", 5))
    cv.rect(23, 44, 26, 45, C("steel", 2))
    cv.set(24, 44, C("steel", 4))

    # Slim Top Municipal Info Header Sign (y=3..8, x=5..25)
    cv.box_outline(5, 3, 25, 8, out_blu)
    cv.hline(6, 24, 3, C("blue", 5))  # 1px slim top rim
    cv.rect(6, 4, 24, 7, C("blue", 3))
    cv.rect(7, 4, 9, 7, C("white", 6))
    cv.set(8, 5, C("blue", 2))
    cv.set(8, 6, C("blue", 2))
    cv.hline(11, 22, 5, C("white", 6))
    cv.hline(11, 19, 6, C("blue", 5))

    # --- 4 Cascading Tiers of Colorful Brochures & City Maps (y=9..37, x=7..23) ---
    cv.rect(7, 9, 23, 37, C("steel", 2))

    tiers = [
        (9, [("blue", 4, "white"), ("green", 4, "yellow"), ("orange", 4, "white")]),
        (16, [("red", 3, "white"), ("white", 6, "navy"), ("teal", 4, "white")]),
        (23, [("yellow", 4, "blue"), ("navy", 3, "white"), ("pink", 4, "white")]),
    ]

    for ty, cols in tiers:
        for c_idx, (r_name, r_i, acc) in enumerate(cols):
            bx0 = 7 + c_idx * 6
            bx1 = bx0 + 4
            if c_idx > 0:
                cv.vline(bx0 - 1, ty, ty + 6, C("steel", 1))
            cv.rect(bx0, ty, bx1, ty + 5, C(r_name, r_i))
            cv.hline(bx0, bx1, ty, C(r_name, min(len(RAMPS[r_name]) - 1, r_i + 1)))
            if acc == "white":
                cv.hline(bx0 + 1, bx1 - 1, ty + 1, C("white", 6))
                cv.set(bx0 + 1, ty + 3, C("white", 5))
            elif acc == "yellow":
                cv.hline(bx0 + 1, bx1 - 1, ty + 1, C("yellow", 5))
                cv.set(bx0 + 2, ty + 2, C("blue", 4))
                cv.set(bx0 + 3, ty + 3, C("blue", 4))
            elif acc == "navy":
                cv.hline(bx0, bx1, ty + 1, C("navy", 3))
                cv.hline(bx0 + 1, bx1 - 1, ty + 3, C("steel", 4))
            elif acc == "blue":
                cv.hline(bx0 + 1, bx1 - 1, ty + 1, C("blue", 3))
        cv.hline(7, 23, ty + 4, C("glass", 6))
        cv.hline(7, 23, ty + 5, C("steel", 4))
        cv.hline(7, 23, ty + 6, C("steel", 1))

    # Tier 4 (y=30..37): Double-wide Folded City Map (x=7..16) + Civic Directory (x=18..23)
    cv.rect(7, 30, 16, 36, C("cream", 6))
    cv.hline(7, 16, 30, C("blue", 3))
    cv.rect(8, 32, 10, 34, C("green", 4))
    cv.rect(13, 33, 15, 34, C("green", 5))
    cv.set(10, 34, C("blue", 4))
    cv.set(11, 33, C("blue", 4))
    cv.set(12, 32, C("blue", 4))
    cv.set(12, 33, C("red", 3))
    cv.vline(12, 31, 35, C("cream", 4))

    cv.vline(17, 30, 36, C("steel", 1))
    cv.rect(18, 30, 23, 36, C("blue", 3))
    cv.hline(18, 23, 30, C("blue", 5))
    cv.hline(19, 22, 32, C("white", 6))
    cv.hline(19, 21, 33, C("yellow", 4))

    cv.hline(7, 23, 35, C("glass", 6))
    cv.hline(7, 23, 36, C("steel", 4))
    cv.hline(6, 24, 37, out_stl)

    # Lower wire storage shelf (y=40..42) holding spare stacked brochure bundles
    cv.hline(6, 24, 41, C("steel", 4))
    cv.hline(6, 24, 42, out_stl)
    cv.rect(8, 39, 14, 40, C("white", 5))
    cv.hline(8, 14, 39, C("blue", 4))
    cv.rect(16, 39, 22, 40, C("white", 5))
    cv.hline(16, 22, 39, C("red", 3))

    return cv


SPRITES = [
    ("mo2k-c11-post-counter-red", "B", "4x2", draw_post_counter_red),
    ("mo2k-c11-post-pack-table", "A", "3x2", draw_post_pack_table),
    ("mo2k-c11-post-po-boxes", "A", "3x3", draw_post_po_boxes),
    ("mo2k-c11-post-mail-cage", "C", "2x3", draw_post_mail_cage),
    ("mo2k-c11-mailbox-red-kr", "A", "1x3", draw_mailbox_red_kr),
    ("mo2k-c11-civic-desk-gov", "B", "4x2", draw_civic_desk_gov),
    ("mo2k-c11-civic-doc-kiosk", "B", "2x3", draw_civic_doc_kiosk),
    ("mo2k-c11-voting-booth-2p", "C", "3x3", draw_voting_booth_2p),
    ("mo2k-c11-ballot-box-seal", "A", "2x2", draw_ballot_box_seal),
    ("mo2k-c11-civic-brochure-rk", "C", "2x3", draw_civic_brochure_rk),
]


def build_preview_4x(rendered: list[tuple[str, str, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    cell_w = 292
    cell_h = 260
    pad = 16
    header_h = 46
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c11_b06 (Post Office, Parcel & Municipal Civil Service 10) [4x QA]",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, fcls, dims, im) in enumerate(rendered):
        c = idx % cols
        r = idx // cols
        x0 = pad + c * cell_w
        y0 = header_h + pad + r * cell_h

        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 6, y0 + cell_h - 6], fill=(42, 40, 56, 255), outline=(84, 76, 104, 255))

        im4 = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
        stage_cx = x0 + cell_w // 2
        stage_cy = y0 + 114
        sx = stage_cx - im4.width // 2
        sy = stage_cy - im4.height // 2

        for cy in range(sy - 8, sy + im4.height + 8, 8):
            for cx in range(sx - 8, sx + im4.width + 8, 8):
                chk = (56, 54, 72, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (48, 46, 62, 255)
                draw.rectangle([cx, cy, cx + 7, cy + 7], fill=chk)

        sheet.alpha_composite(im4, (sx, sy))
        sheet.alpha_composite(im, (x0 + cell_w - im.width - 14, y0 + 12))

        label1 = sid.replace("mo2k-c11-", "")
        label2 = f"{dims} ({im.width}x{im.height}px) | Class {fcls}"
        draw.text((x0 + 12, y0 + cell_h - 42), label1, fill=(252, 250, 244, 255), font=font)
        draw.text((x0 + 12, y0 + cell_h - 24), label2, fill=(160, 192, 224, 255), font=font)

    sheet.save(PREVIEW_PATH, "PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, Image.Image]] = []
    for sid, fcls, dims, fn in SPRITES:
        cv = fn()
        out_p = PIECES_DIR / f"{sid}.png"
        cv.save(out_p)
        rendered.append((sid, fcls, dims, cv.im))
        print(f"Wrote {out_p.name} ({cv.w}x{cv.h}, Class {fcls})")

    build_preview_4x(rendered)
    print(f"Wrote 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
