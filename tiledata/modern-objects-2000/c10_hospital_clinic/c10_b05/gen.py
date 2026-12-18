#!/usr/bin/env python3
"""Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000 Batch c10_b05.

Batch c10_b05: 약국 조제실·처방카운터·일반약 매대 10종
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0px #000000).
Perspective: Strict Form-Class A/B/C 3/4 top-down orthographic projection.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PIECES_DIR = HERE / "pieces"
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            rgb = (int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            allowed.add(rgb)
            cols.append((*rgb, 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        """Inclusive fill rectangle [x0..x1] x [y0..y1]."""
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def border(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)


def draw_ground_shadow(cv: Canvas, x0: int, x1: int, y_base: int, right_ext: int = 2) -> None:
    """Crisp opaque bottom-right ground contact shadow without creating a side wall."""
    sh_dark = R["pavement"][0]
    sh_soft = R["pavement"][1]
    cv.hline(x0 + 1, min(cv.w - 1, x1 + right_ext), min(cv.h - 1, y_base + 1), sh_dark)
    if right_ext >= 1 and y_base - 1 >= 0:
        cv.rect(x1 + 1, max(0, y_base - 1), min(cv.w - 1, x1 + right_ext), y_base, sh_soft)


# ---------------------------------------------------------------------------
# 1. mo2k-c10-pharm-counter (64x32, Class B)
# Bright clean green-and-white pharmacy dispensing counter with slim POS screen,
# paper medicine envelopes, and vitamin display
# ---------------------------------------------------------------------------
def make_pharm_counter() -> Image.Image:
    cv = Canvas(64, 32)
    W = R["white"]
    CW = R["coolwhite"]
    G = R["green"]
    T = R["teal"]
    ST = R["steel"]
    GL = R["glass"]
    Y = R["yellow"]
    O = R["orange"]
    CR = R["cream"]
    B = R["blue"]
    RD = R["red"]

    # Ground contact shadow (bottom-right)
    draw_ground_shadow(cv, 2, 60, 29, right_ext=2)

    # Main Class-B counter body: strictly vertical sides x=2..60, y=7..29
    cv.rect(2, 7, 60, 29, CW[0])  # outer clinical contour

    # 7px deep 3/4 countertop plane (y=7..13)
    cv.hline(3, 59, 7, CW[3])  # back rim
    cv.rect(3, 8, 59, 13, W[5])  # main clean white counter surface
    cv.hline(3, 45, 8, W[6])  # top-left sunlit highlight
    cv.vline(3, 8, 13, W[6])
    cv.vline(59, 8, 13, CW[4])
    # Subtle dispensing mat zone in center (x=28..45, y=9..12)
    cv.rect(29, 9, 44, 12, T[5])
    cv.hline(29, 44, 9, T[4])

    # 1px crisp front lip (y=14) + 1px under-counter eave shadow (y=15)
    cv.hline(3, 59, 14, W[6])
    cv.hline(3, 59, 15, G[1])

    # Emerald-green pharmacy upper fascia band (y=16..19)
    cv.hline(3, 59, 16, G[4])
    cv.rect(3, 17, 59, 18, G[3])
    cv.hline(3, 59, 19, G[2])
    # Crisp white decorative accents on fascia
    for dx in (8, 10, 52, 54):
        cv.set(dx, 17, G[5])

    # White clinical front panels (y=20..27) divided into 3 bays
    cv.rect(3, 20, 59, 27, W[5])
    cv.hline(3, 59, 20, CW[3])
    cv.vline(3, 20, 27, W[6])
    cv.vline(59, 20, 27, W[3])
    # Panel seam dividers at x=20 and x=42
    for sx in (20, 42):
        cv.vline(sx, 20, 27, CW[2])
        cv.vline(sx + 1, 20, 27, W[6])

    # Left & right recessed front panel bevels
    cv.border(5, 21, 18, 26, CW[4])
    cv.hline(6, 17, 22, W[6])
    cv.border(44, 21, 57, 26, CW[4])
    cv.hline(45, 56, 22, W[6])

    # Center panel: crisp glowing emerald pharmacy cross emblem (x=27..35, y=19..27)
    cv.rect(26, 19, 36, 27, W[6])
    cv.border(26, 19, 36, 27, G[4])
    # Green cross (arms 3px thick)
    cv.rect(30, 20, 32, 26, G[3])
    cv.rect(28, 22, 34, 24, G[3])
    cv.rect(30, 22, 32, 24, G[4])
    cv.set(30, 21, G[5])
    cv.set(29, 22, G[5])

    # Recessed kickplate plinth (y=28..29)
    cv.hline(3, 59, 28, ST[2])
    cv.hline(3, 59, 29, ST[1])
    cv.hline(6, 56, 28, T[2])  # subtle LED kickplate strip

    # --- Upper Counter Props (Class B slim proportions!) ---
    # A) Far-left: Small acrylic "처방전 접수" green-header plaque (x=5..11, y=5..11) + sanitizer pump (x=13..15)
    cv.rect(5, 5, 11, 11, CW[1])
    cv.rect(6, 5, 10, 6, G[3])
    cv.set(6, 5, G[5])
    cv.rect(6, 7, 10, 10, W[6])
    cv.hline(7, 9, 8, G[4])
    cv.hline(7, 9, 9, CW[3])
    cv.hline(5, 11, 11, ST[3])
    # Sanitizer pump bottle
    cv.rect(13, 8, 15, 12, T[4])
    cv.vline(13, 8, 12, T[5])
    cv.vline(15, 8, 12, T[2])
    cv.set(14, 7, W[6])
    cv.hline(13, 15, 6, W[5])

    # B) Left-center: Slim flat POS touch monitor (x=17..27, y=2..11) — 1-2px slim bezel!
    # Stand base on counter
    cv.rect(20, 10, 24, 12, ST[3])
    cv.hline(20, 24, 12, ST[1])
    cv.vline(22, 9, 11, ST[4])
    # Slim OLED/LCD screen panel (1px top bezel, zero bulky CRT forehead!)
    cv.rect(17, 2, 27, 9, ST[1])
    cv.hline(17, 27, 2, ST[4])  # 1px slim top edge highlight
    cv.rect(18, 3, 26, 8, GL[2])  # active POS screen
    cv.rect(18, 3, 21, 8, W[6])  # prescription list pane
    cv.hline(19, 20, 4, G[3])
    cv.hline(19, 20, 6, B[4])
    cv.rect(22, 4, 25, 5, G[4])  # green total box
    cv.rect(22, 7, 25, 7, Y[4])  # action button
    # Compact barcode/card terminal beside POS (x=28..31, y=9..12)
    cv.rect(28, 9, 31, 12, ST[2])
    cv.rect(29, 9, 30, 10, GL[5])
    cv.set(29, 11, G[4])

    # C) Center-right: Paper medicine envelopes (약봉투) stand & flat slips (x=34..46)
    # Flat paper medicine envelope lying on counter mat (x=33..38, y=10..12)
    cv.rect(33, 10, 38, 12, W[6])
    cv.hline(33, 38, 10, G[4])
    cv.set(35, 11, B[3])
    # Upright clear/white envelope holder packed with paper medicine bags (x=40..47, y=4..12)
    cv.rect(40, 6, 47, 12, CW[1])
    cv.rect(41, 4, 46, 10, CR[6])  # crisp paper bags sticking up
    cv.hline(41, 46, 4, W[6])
    cv.hline(41, 46, 5, G[3])  # green pharmacy header printed on envelopes
    cv.set(42, 7, G[4])  # mini cross on bag
    cv.hline(44, 45, 7, B[3])
    cv.rect(41, 9, 46, 11, T[4])  # mint front pocket of holder
    cv.hline(41, 46, 9, W[6])

    # D) Far-right: Charming 2-tier mini vitamin impulse display box (x=49..58, y=2..12)
    cv.rect(49, 4, 58, 12, O[1])
    cv.rect(50, 4, 57, 6, Y[4])  # sunny yellow top tier
    # Mini vitamin C tubes & orange bottles standing inside with soft contour caps
    for vx, col_top, col_mid in ((50, Y[5], Y[3]), (52, O[5], O[3]), (54, Y[5], Y[4]), (56, RD[4], O[4])):
        cv.hline(vx, vx + 1, 2, CW[1])  # soft cap top contour
        cv.set(vx, 3, W[6])  # cap
        cv.set(vx + 1, 3, CW[3])
        cv.rect(vx, 4, vx + 1, 7, col_mid)
        cv.set(vx, 5, col_top)
    # Front display tray box
    cv.rect(50, 8, 57, 11, Y[4])
    cv.hline(50, 57, 8, W[6])
    cv.hline(51, 56, 10, O[3])

    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c10-pharm-pill-wall (48x48, Class A)
# Dense clinical pharmacy shelving packed with color-coded prescription pill
# bottles, ointment boxes, and labeled bins
# ---------------------------------------------------------------------------
def make_pharm_pill_wall() -> Image.Image:
    cv = Canvas(48, 48)
    W = R["white"]
    CW = R["coolwhite"]
    G = R["green"]
    T = R["teal"]
    B = R["blue"]
    O = R["orange"]
    Y = R["yellow"]
    RD = R["red"]
    PK = R["pink"]
    ST = R["steel"]
    K = R["kuro"]

    draw_ground_shadow(cv, 2, 44, 45, right_ext=2)

    # Strictly vertical Class-A shelving cabinet: x=2..44, y=2..45
    cv.rect(2, 2, 44, 45, CW[0])

    # 6px 3/4 top deck (y=2..7) + 1px front lip (y=8) + 2px eave shadow (y=9..10)
    cv.hline(3, 43, 2, CW[2])
    cv.rect(3, 3, 43, 7, CW[4])
    cv.hline(3, 42, 3, CW[5])
    cv.vline(3, 3, 7, W[6])
    cv.vline(43, 3, 7, CW[3])
    # Small neat clinical archive boxes resting flat inside top rim (keeping 3/4 top unmistakable)
    cv.rect(7, 4, 15, 6, W[6])
    cv.hline(7, 15, 6, B[3])
    cv.rect(28, 4, 37, 6, W[6])
    cv.hline(28, 37, 6, G[3])

    cv.hline(3, 43, 8, W[6])  # bright front edge
    cv.hline(3, 43, 9, T[3])  # thin clinical mint top strip
    cv.hline(3, 43, 10, CW[1])  # eave shadow

    # Side stiles & 2 vertical dividers -> 3 bays: [4..15], [17..29], [31..42]
    cv.vline(3, 10, 44, W[5])
    cv.vline(43, 10, 44, CW[3])

    bays = [(4, 15), (17, 29), (31, 42)]

    # 3 upper bottle/box shelves + 1 bottom bin drawer bank
    shelf_rows = [
        (11, 18, G[3]),   # Tier 1: bulk prescription pill jars
        (20, 27, B[3]),   # Tier 2: color-coded tablet cartons
        (29, 36, O[3]),   # Tier 3: ointments, syrups & vials
    ]

    for y0, y1, tag_col in shelf_rows:
        for bx0, bx1 in bays:
            cv.rect(bx0, y0, bx1, y1 - 1, K[2])  # deep recessed interior
            cv.hline(bx0, bx1, y0, K[1])  # under-shelf shadow
        # Crisp white shelf plank at y1..y1+1
        cv.hline(4, 42, y1, W[6])
        cv.hline(4, 42, y1 + 1, CW[3])
        # Color-coded index bar segments on shelf edge
        for bx0, bx1 in bays:
            cv.hline(bx0 + 1, bx0 + 4, y1 + 1, tag_col)

    # Vertical column dividers
    for dx in (16, 30):
        cv.vline(dx, 10, 43, W[5])

    # Populate Tier 1 (y=11..17): Bulk white & amber prescription pill jars
    tier1_specs = [
        # Bay 1: White square prescription jars with blue & green caps
        (5, 3, W[5], W[6], B[3], B[4]),
        (9, 3, W[5], W[6], B[3], G[4]),
        (13, 2, O[2], O[4], W[5], Y[4]),
        # Bay 2: Amber glass reagent/pill bottles & white jars
        (18, 3, O[2], O[4], W[6], W[5]),
        (22, 3, O[2], O[4], W[6], B[4]),
        (26, 3, W[5], W[6], G[3], G[4]),
        # Bay 3: Tall clinical bottles with red/teal caps
        (32, 3, W[5], W[6], T[3], T[4]),
        (36, 3, W[5], W[6], RD[3], RD[4]),
        (40, 2, O[2], O[4], W[6], G[4]),
    ]
    for x, bw, body, hi, cap, lbl in tier1_specs:
        cv.hline(x, x + bw - 1, 12, cap)  # bottle cap
        cv.rect(x, 13, x + bw - 1, 17, body)
        cv.vline(x, 13, 17, hi)
        cv.hline(x, x + bw - 1, 15, W[6])  # crisp label band
        cv.set(x + (1 if bw > 2 else 0), 15, lbl)

    # Populate Tier 2 (y=20..26): Neatly stacked color-coded Rx tablet cartons
    tier2_boxes = [
        (5, 3, W[6], G[3]), (8, 3, T[5], T[3]), (11, 4, W[5], B[3]),
        (18, 4, W[6], B[4]), (22, 3, Y[5], O[3]), (25, 4, W[5], PK[3]),
        (32, 3, PK[5], RD[3]), (35, 4, W[6], G[4]), (39, 3, B[5], B[2]),
    ]
    for x, bw, box_c, stripe_c in tier2_boxes:
        top_y = 21 if (x % 2 == 0) else 22
        cv.rect(x, top_y, x + bw - 1, 26, box_c)
        cv.hline(x, x + bw - 1, top_y, W[6])
        cv.hline(x, x + bw - 1, top_y + 1, stripe_c)
        cv.vline(x + bw - 1, top_y, 26, CW[2])

    # Populate Tier 3 (y=29..35): Ointment boxes & pediatric syrup bottles
    tier3_items = [
        # Bay 1: Ointment tube boxes (horizontal stacked!)
        (5, 10, "stack", G[4], T[4]),
        # Bay 2: Syrup bottles
        (18, 3, "syr", PK[3], PK[5]),
        (22, 3, "syr", O[3], Y[4]),
        (26, 3, "syr", B[3], B[5]),
        # Bay 3: Horizontal ointment & eye-drop cartons
        (32, 10, "stack", B[4], O[4]),
    ]
    for spec in tier3_items:
        if spec[2] == "stack":
            x, bw, _, c1, c2 = spec
            # 2 stacked flat ointment cartons on left + 1 tall box on right
            cv.rect(x, 33, x + 5, 35, W[6])
            cv.hline(x, x + 5, 34, c1)
            cv.rect(x, 30, x + 5, 32, W[5])
            cv.hline(x, x + 5, 31, c2)
            cv.rect(x + 7, 30, x + 9, 35, c1)
            cv.hline(x + 7, x + 9, 30, W[6])
            cv.rect(x + 7, 32, x + 8, 34, W[6])
        else:
            x, bw, _, body_c, hi_c = spec
            cv.set(x + 1, 30, W[6])  # measuring cap
            cv.rect(x, 31, x + 2, 35, body_c)
            cv.vline(x, 31, 35, hi_c)
            cv.hline(x, x + 2, 33, W[6])

    # Tier 4 (y=38..43): 6 Angled labeled pharmacist pull-out bins (2 per bay)
    bin_tags = [G[4], G[3], B[4], T[4], O[4], RD[4]]
    bi = 0
    for bx0, bx1 in bays:
        mid = (bx0 + bx1) // 2
        for sx0, sx1 in ((bx0, mid - 1), (mid + 1, bx1)):
            cv.rect(sx0, 38, sx1, 43, CW[4])
            cv.hline(sx0, sx1, 38, W[6])
            cv.hline(sx0, sx1, 43, CW[2])
            # Label card + color code
            cv.rect(sx0 + 1, 40, sx1 - 1, 41, W[6])
            cv.set(sx0 + 1, 40, bin_tags[bi])
            cv.hline(sx0 + 2, sx1 - 1, 39, ST[3])  # pull lip
            bi += 1

    # Solid clinical plinth (y=44..45)
    cv.hline(3, 43, 44, CW[2])
    cv.hline(2, 44, 45, CW[0])

    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c10-pharm-atc-mach (32x48, Class A)
# Modern Korean pharmacy automated pill-pouch packaging machine with digital
# panel and continuous strip of white pill packets
# ---------------------------------------------------------------------------
def make_pharm_atc_mach() -> Image.Image:
    cv = Canvas(32, 48)
    W = R["white"]
    CW = R["coolwhite"]
    T = R["teal"]
    G = R["green"]
    GL = R["glass"]
    ST = R["steel"]
    O = R["orange"]
    Y = R["yellow"]
    B = R["blue"]
    PK = R["pink"]
    RD = R["red"]
    K = R["kuro"]

    draw_ground_shadow(cv, 3, 28, 45, right_ext=2)

    # Strictly vertical Class-A tower housing: x=3..28, y=2..45
    cv.rect(3, 2, 28, 45, CW[0])

    # 6px 3/4 top deck (y=2..7)
    cv.hline(4, 27, 2, CW[2])
    cv.rect(4, 3, 27, 7, CW[4])
    cv.hline(4, 26, 3, W[6])
    cv.vline(4, 3, 7, W[6])
    cv.vline(27, 3, 7, CW[3])
    # Top ventilation louvers + green status tower light
    for vx in range(7, 19, 3):
        cv.hline(vx, vx + 1, 5, CW[2])
    cv.rect(22, 3, 24, 5, G[4])
    cv.set(22, 3, G[5])
    cv.set(23, 6, ST[3])

    # 1px crisp front edge (y=8) + 1px shadow seam (y=9)
    cv.hline(4, 27, 8, W[6])
    cv.hline(4, 27, 9, T[3])

    # Upper body frame around tinted rotary cassette window (y=10..24)
    cv.rect(4, 10, 27, 24, W[5])
    cv.vline(4, 10, 43, W[6])
    cv.vline(27, 10, 43, CW[3])

    # Tinted clinical viewing window (x=6..25, y=11..23)
    cv.border(6, 11, 25, 23, ST[2])
    cv.rect(7, 12, 24, 22, GL[1])
    # Internal rotary drug canisters (2 rows x 4 columns of cute color-coded pill cassettes!)
    cap_cols = [
        [O[4], B[4], G[4], Y[4]],
        [PK[4], T[4], O[4], B[4]],
    ]
    for row_i, ry in enumerate((13, 18)):
        for col_i, cx in enumerate((8, 12, 16, 20)):
            cc = cap_cols[row_i][col_i]
            cv.hline(cx, cx + 2, ry, cc)
            cv.rect(cx, ry + 1, cx + 2, ry + 3, W[5])
            cv.vline(cx, ry + 1, ry + 3, W[6])
            cv.set(cx + 1, ry + 2, cc)
    # Crisp diagonal glass reflection on viewing pane
    for d in range(5):
        cv.set(8 + d, 17 - d, GL[5])
        cv.set(9 + d, 17 - d, GL[6])

    # Middle emerald/teal control band & digital touch screen (y=25..31)
    cv.rect(4, 25, 27, 31, T[3])
    cv.hline(4, 27, 25, T[4])
    cv.hline(4, 27, 31, T[1])
    # Brand/model badge on left (x=6..14, y=27..29)
    cv.rect(6, 27, 13, 29, W[6])
    cv.set(7, 28, G[3])
    cv.set(9, 28, G[3])
    cv.set(11, 28, B[4])
    # Digital touch screen on right (x=16..25, y=26..30)
    cv.rect(16, 26, 25, 30, K[1])
    cv.rect(17, 27, 24, 29, GL[2])
    cv.hline(18, 21, 27, G[5])  # digital pouch count
    cv.hline(18, 23, 28, GL[6])
    cv.set(23, 27, Y[4])

    # Lower dispensing section (y=32..43)
    cv.rect(4, 32, 27, 43, W[5])
    cv.hline(4, 27, 32, CW[3])

    # Left: Recessed pill-pouch dispensing chute (x=6..16, y=33..42)
    cv.rect(6, 33, 16, 41, K[1])
    cv.border(6, 33, 16, 41, ST[3])
    # Catch basket lip at bottom of chute (y=40..42)
    cv.rect(6, 41, 16, 42, T[4])
    cv.hline(6, 16, 41, T[5])

    # Continuous strip of white cellophane pill packets (약포지) cascading out! (x=8..14, y=34..42)
    cv.rect(8, 34, 14, 41, W[6])
    cv.vline(8, 34, 41, CW[4])
    cv.vline(14, 34, 41, CW[3])
    # Perforation lines every 3px + visible tiny pastel pills sealed inside each pouch!
    cv.hline(8, 14, 36, CW[3])
    cv.hline(8, 14, 39, CW[3])
    # Pouch 1 pills
    cv.set(10, 35, Y[4])
    cv.set(12, 35, PK[4])
    # Pouch 2 pills
    cv.set(9, 37, O[4])
    cv.set(11, 38, G[4])
    cv.set(12, 37, B[4])
    # Pouch 3 pills draping over basket lip
    cv.rect(9, 40, 14, 42, W[6])
    cv.set(10, 41, Y[4])
    cv.set(12, 41, RD[4])

    # Right: Cellophane roll maintenance door (x=18..25, y=34..42)
    cv.border(18, 34, 25, 42, CW[3])
    cv.vline(19, 36, 39, ST[3])  # recessed door handle
    cv.set(23, 35, G[4])  # ready LED

    # Heavy steel caster plinth (y=44..45)
    cv.hline(4, 27, 44, ST[2])
    cv.hline(3, 28, 45, ST[1])
    cv.rect(5, 44, 7, 45, K[2])
    cv.rect(24, 44, 26, 45, K[2])

    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c10-pharm-otc-shelf (48x48, Class A)
# Bright illuminated pharmacy customer gondola stocked with yellow vitamin
# bottles, cold-syrup boxes, and pain-relief patches
# ---------------------------------------------------------------------------
def make_pharm_otc_shelf() -> Image.Image:
    cv = Canvas(48, 48)
    W = R["white"]
    CW = R["coolwhite"]
    G = R["green"]
    T = R["teal"]
    Y = R["yellow"]
    O = R["orange"]
    RD = R["red"]
    PK = R["pink"]
    B = R["blue"]
    CR = R["cream"]
    ST = R["steel"]

    draw_ground_shadow(cv, 2, 44, 45, right_ext=2)

    # Strictly vertical Class-A customer gondola: x=2..44, y=2..45
    cv.rect(2, 2, 44, 45, G[0])

    # 6px 3/4 emerald-green illuminated canopy top deck (y=2..7)
    cv.hline(3, 43, 2, G[2])
    cv.rect(3, 3, 43, 7, G[4])
    cv.hline(3, 41, 3, G[5])
    cv.vline(3, 3, 7, G[5])
    cv.vline(43, 3, 7, G[3])
    # Recessed bright white LED skylight diffuser strip on canopy top
    cv.rect(8, 4, 38, 5, W[5])
    cv.hline(8, 38, 4, W[6])

    # 1px crisp front canopy edge (y=8) + illuminated pharmacy header fascia (y=9..12)
    cv.hline(3, 43, 8, G[5])
    cv.rect(3, 9, 43, 11, G[3])
    cv.hline(3, 43, 12, G[1])
    # Mini white cross + bright category pills on header
    cv.rect(7, 9, 7, 11, W[6])
    cv.hline(6, 8, 10, W[6])
    cv.hline(12, 20, 10, W[6])  # clean white lettering bar
    cv.rect(25, 9, 31, 10, Y[5])  # "VITAMIN" yellow badge
    cv.rect(34, 9, 40, 10, T[5])  # "OTC" mint badge

    # Side frame upright panels (crisp white exterior trim)
    cv.rect(3, 13, 4, 43, W[6])
    cv.rect(42, 13, 43, 43, CW[4])

    # Warm backlit customer gondola backboard (y=13..42) — bright & inviting!
    cv.rect(5, 13, 41, 42, CR[5])
    cv.vline(5, 13, 41, CR[3])  # subtle left inner-stile depth shadow
    # Warm LED under-canopy & under-shelf glow lines
    for ly in (13, 23, 33):
        cv.hline(5, 41, ly, Y[5])
        cv.hline(5, 41, ly + 1, CR[6])

    # 3 shelf ledges with green price-tag strips & yellow promo Wobblers
    for sy in (21, 31, 42):
        cv.hline(4, 42, sy, W[6])
        cv.hline(4, 42, sy + 1, G[3])
        for px in (9, 21, 33):
            cv.hline(px, px + 3, sy + 1, Y[5])  # yellow price tag

    # --- Tier 1 (y=14..20): Yellow Vitamin C tins ("레모나") & multivitamin jars ---
    # Iconic round/oval yellow vitamin tins on left
    for vx in (6, 11, 16):
        cv.hline(vx, vx + 3, 15, RD[4])  # red rim lid
        cv.rect(vx, 16, vx + 3, 20, Y[4])
        cv.vline(vx, 16, 20, Y[5])
        cv.vline(vx + 3, 16, 20, Y[3])
        cv.hline(vx + 1, vx + 2, 18, RD[3])  # red center badge
    # Orange & golden vitamin bottles in center/right
    vit_bottles = [
        (22, O[4], O[5], W[6]),
        (26, O[3], O[5], Y[5]),
        (30, Y[4], Y[5], G[4]),
        (34, G[4], G[5], W[6]),
        (38, O[4], Y[5], W[6]),
    ]
    for vx, bc, hc, capc in vit_bottles:
        cv.hline(vx, vx + 2, 14, capc)
        cv.rect(vx, 15, vx + 2, 20, bc)
        cv.vline(vx, 15, 20, hc)
        cv.hline(vx, vx + 2, 17, W[6])
        cv.set(vx + 1, 18, O[3])

    # --- Tier 2 (y=24..30): Cold-syrup boxes, throat sprays & fever remedies ---
    syrup_boxes = [
        (6, 4, RD[4], RD[5], W[6]),   # red cold syrup box
        (10, 4, RD[3], RD[4], Y[5]),  # red cold syrup box 2
        (15, 4, PK[4], PK[5], W[6]),  # pink children's fever syrup
        (19, 4, B[4], B[5], W[6]),    # blue night cold tabs
        (24, 4, B[3], B[5], Y[5]),    # blue nasal spray
        (29, 4, G[4], G[5], W[6]),    # green herbal digestive box
        (33, 4, G[3], G[5], Y[5]),    # green cough box
        (38, 3, O[4], O[5], W[6]),    # orange throat lozenges
    ]
    for bx, bw, bc, hc, lbl in syrup_boxes:
        top = 24 if (bx % 2 == 0) else 25
        cv.rect(bx, top, bx + bw - 1, 30, bc)
        cv.hline(bx, bx + bw - 1, top, hc)
        cv.vline(bx, top, 30, hc)
        cv.rect(bx + 1, top + 2, bx + bw - 2, top + 3, lbl)

    # --- Tier 3 (y=34..41): Wide flat pain-relief patch boxes (파스) ---
    patch_packs = [
        (6, 7, W[6], O[4], RD[4]),    # warm heat patch (케토톱/신신파스 style)
        (14, 7, T[5], T[3], B[4]),    # cool mint gel patch
        (22, 8, W[6], G[4], O[4]),    # herbal joint patch
        (31, 9, B[5], B[3], Y[5]),    # wide cooling poultice pack
    ]
    for px, pw, bg, hdr, dot in patch_packs:
        cv.rect(px, 35, px + pw - 1, 41, bg)
        cv.hline(px, px + pw - 1, 35, hdr)
        cv.hline(px, px + pw - 1, 36, hdr)
        cv.vline(px + pw - 1, 35, 41, CW[3])
        # Little shoulder/joint target circle emblem on patch packet
        cv.rect(px + 2, 38, px + 3, 39, dot)
        cv.hline(px + 5, px + pw - 2, 38, CW[3])

    # Emerald & steel gondola base kickplate (y=44..45)
    cv.hline(3, 43, 44, G[2])
    cv.hline(2, 44, 45, ST[1])

    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c10-pharm-drink-cool (32x48, Class A)
# Glass-door pharmacy beverage cooler lined with amber glass tonic energy
# bottles and golden vitamin drinks
# ---------------------------------------------------------------------------
def make_pharm_drink_cool() -> Image.Image:
    cv = Canvas(32, 48)
    W = R["white"]
    CW = R["coolwhite"]
    B = R["blue"]
    G = R["green"]
    GL = R["glass"]
    O = R["orange"]
    Y = R["yellow"]
    RD = R["red"]
    CD = R["cedar"]
    ST = R["steel"]
    K = R["kuro"]

    draw_ground_shadow(cv, 3, 28, 45, right_ext=2)

    # Strictly vertical Class-A commercial tonic cooler: x=3..28, y=2..45
    cv.rect(3, 2, 28, 45, B[0])

    # 6px 3/4 top deck (y=2..7)
    cv.hline(4, 27, 2, CW[2])
    cv.rect(4, 3, 27, 7, CW[4])
    cv.hline(4, 26, 3, W[6])
    cv.vline(4, 3, 7, W[6])
    cv.vline(27, 3, 7, CW[3])
    # Top condenser vent plate
    cv.rect(8, 4, 23, 6, CW[3])
    for vx in range(9, 23, 3):
        cv.vline(vx, 4, 6, CW[1])

    # 1px crisp front edge (y=8)
    cv.hline(4, 27, 8, W[6])

    # Illuminated Korean pharmacy tonic header signbox (y=9..13)
    cv.rect(4, 9, 27, 13, B[3])
    cv.hline(4, 27, 9, B[4])
    cv.hline(4, 27, 13, B[1])
    # Glowing golden tonic bottle icon + crisp white/yellow banner inside header
    cv.rect(6, 10, 9, 12, Y[5])
    cv.set(7, 11, O[4])
    cv.hline(11, 21, 10, W[6])
    cv.hline(11, 19, 11, Y[4])
    cv.rect(23, 10, 25, 12, G[4])  # pharmacy green cross badge
    cv.set(24, 11, W[6])

    # Glass door outer frame (x=4..27, y=14..39)
    cv.rect(4, 14, 27, 39, W[5])
    cv.vline(4, 14, 39, W[6])
    cv.vline(27, 14, 39, CW[3])
    cv.border(5, 15, 26, 38, ST[3])

    # Backlit chilled interior (x=6..24, y=16..37)
    cv.rect(6, 16, 24, 37, GL[2])
    cv.hline(6, 24, 16, W[6])  # bright top LED tube inside cooler
    cv.hline(6, 24, 17, GL[5])

    # Wire shelves at y=22, y=29, y=37
    for sy in (22, 29, 37):
        cv.hline(6, 24, sy, ST[5])

    # Row 1 (y=17..21): Iconic dark-amber glass Bacchus tonic bottles (blue/white label, silver cap)
    for bx in (7, 10, 13, 16, 19, 22):
        cv.set(bx, 17, W[6])  # silver cap
        cv.set(bx + 1, 17, ST[4])
        cv.rect(bx, 18, bx + 1, 21, CD[1])  # dark amber glass
        cv.set(bx, 18, O[2])  # amber highlight
        cv.set(bx, 19, W[6])  # crisp white label
        cv.set(bx + 1, 19, B[4])  # iconic royal-blue tonic band
        cv.set(bx, 20, O[3])

    # Row 2 (y=24..28): Golden Vitamin C drink bottles ("비타500" amber glass + bright orange-yellow label)
    for bx in (7, 10, 13, 16, 19, 22):
        cv.set(bx, 24, O[4])  # orange cap
        cv.set(bx + 1, 24, O[3])
        cv.rect(bx, 25, bx + 1, 28, CD[2])  # amber bottle
        cv.set(bx, 26, Y[5])  # bright yellow-orange vitamin label
        cv.set(bx + 1, 26, O[4])
        cv.set(bx, 27, O[4])

    # Row 3 (y=31..36): 10-bottle gift cartons (Blue tonic 10-pack & Orange vitamin 10-pack!)
    # Left carton: Blue Bacchus 10-pack box (x=7..14, y=31..36)
    cv.rect(7, 31, 14, 36, B[3])
    cv.hline(7, 14, 31, W[6])
    cv.rect(8, 33, 13, 34, W[6])
    cv.hline(9, 12, 34, RD[4])
    # Right carton: Orange-gold Vitamin 10-pack box (x=16..23, y=31..36)
    cv.rect(16, 31, 23, 36, O[4])
    cv.hline(16, 23, 31, Y[5])
    cv.rect(17, 33, 22, 34, Y[5])
    cv.hline(18, 21, 34, W[6])

    # Subtle diagonal glass sheen over door without obscuring bottles
    for d in range(6):
        cv.set(8 + d, 28 - d, GL[6])
    for d in range(4):
        cv.set(17 + d, 22 - d, GL[5])

    # Slim vertical silver pull handle on right frame (x=25..26, y=22..30)
    cv.vline(25, 22, 30, ST[6])
    cv.vline(26, 22, 30, ST[3])

    # Lower compressor grille & power indicator (y=40..45)
    cv.rect(4, 40, 27, 44, ST[2])
    for gy in (41, 43):
        cv.hline(6, 21, gy, K[1])
    cv.set(24, 42, G[5])  # green cooling status LED
    cv.hline(3, 28, 45, K[1])

    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c10-pharm-worktable (48x32, Class A)
# Clean white pharmacist compounding table with pill counting tray, mortar &
# pestle, electronic scale, and prescription slips
# ---------------------------------------------------------------------------
def make_pharm_worktable() -> Image.Image:
    cv = Canvas(48, 32)
    W = R["white"]
    CW = R["coolwhite"]
    T = R["teal"]
    G = R["green"]
    ST = R["steel"]
    CR = R["cream"]
    Y = R["yellow"]
    O = R["orange"]
    B = R["blue"]
    PK = R["pink"]
    K = R["kuro"]

    draw_ground_shadow(cv, 3, 44, 29, right_ext=2)

    # Under-table recessed knee bay & lower storage shelf (x=4..26, y=16..29)
    # Rear legs (depth-offset higher & darker: y=16..27)
    cv.rect(6, 16, 7, 27, CW[1])
    cv.rect(24, 16, 25, 27, CW[1])
    # Stainless lower supply shelf between legs (x=5..25, y=22..25)
    cv.rect(5, 22, 25, 24, CW[2])
    cv.hline(5, 25, 22, CW[3])
    cv.hline(5, 25, 25, CW[0])
    # Clean white bottle bins stored on lower shelf
    cv.rect(8, 19, 13, 22, W[4])
    cv.hline(8, 13, 19, T[3])
    cv.rect(16, 19, 21, 22, W[4])
    cv.hline(16, 21, 19, G[3])

    # Front left table leg (x=3..5, y=15..29) — strictly vertical left edge x=3!
    cv.rect(3, 15, 5, 29, CW[0])
    cv.vline(4, 16, 28, W[5])

    # Right 2-drawer clinical pedestal cabinet (x=26..44, y=15..29) — strictly vertical right edge x=44!
    cv.rect(26, 15, 44, 29, CW[0])
    cv.rect(27, 16, 43, 28, W[4])
    cv.vline(27, 16, 28, W[5])
    # Top drawer (y=17..21) & bottom drawer (y=23..27)
    for dy0, dy1 in ((17, 21), (23, 27)):
        cv.rect(28, dy0, 42, dy1, W[5])
        cv.hline(28, 42, dy0, W[6])
        cv.hline(28, 42, dy1, CW[2])
        cv.hline(33, 37, dy0 + 2, ST[3])  # stainless drawer pull
    cv.set(41, 18, G[3])  # key lock / clinical green dot

    # Class-A 9px deep 3/4 Tabletop (x=2..45, y=5..13) + 1px front lip (y=14) + 1px apron (y=15)
    cv.rect(2, 5, 45, 15, CW[0])
    cv.hline(3, 44, 5, CW[3])  # back raised clinical splash lip
    cv.rect(3, 6, 44, 13, W[5])  # clean white compounding laminate
    cv.hline(3, 42, 6, W[6])
    cv.vline(3, 6, 13, W[6])
    cv.vline(44, 6, 13, CW[4])
    cv.hline(3, 44, 14, W[6])  # bright front edge
    cv.hline(3, 44, 15, T[3])  # clean mint clinical trim band under lip

    # --- Compounding Props on Tabletop ---
    # 1) Left (x=5..14, y=7..12): Teal pharmacist pill-counting tray (알약 계수판) + spatula
    cv.rect(5, 7, 13, 12, T[1])
    cv.rect(6, 8, 12, 11, T[4])
    cv.hline(6, 12, 7, T[5])
    # Corner funnel channel at top-left/bottom-left
    cv.rect(5, 10, 6, 12, T[3])
    cv.set(5, 11, T[5])
    # Tiny pills on counting tray + silver counting spatula
    for px, py, pc in ((7, 9, Y[5]), (9, 8, W[6]), (10, 10, Y[5]), (8, 10, PK[5]), (11, 9, W[6])):
        cv.set(px, py, pc)
    cv.hline(11, 15, 11, ST[5])  # spatula blade
    cv.hline(14, 15, 11, O[3])   # wooden spatula handle

    # 2) Center-left (x=16..24, y=2..12): Ceramic mortar & pestle (유발·유봉) with crisp contour
    # Pestle angled up-right (y=2..5)
    cv.hline(22, 23, 2, CW[1])
    cv.set(22, 3, W[6])
    cv.set(23, 3, CW[3])
    cv.set(24, 3, CW[1])
    cv.set(21, 4, W[6])
    cv.set(22, 4, CW[3])
    cv.set(20, 5, W[5])
    # Mortar bowl with elliptical 4px top rim (y=5..8) + curved base (y=9..11) + tabletop shadow
    cv.hline(17, 22, 5, CW[1])
    cv.rect(16, 6, 23, 10, CW[1])  # soft ceramic outer contour against white tabletop
    cv.rect(17, 6, 22, 8, W[6])
    cv.rect(18, 6, 21, 7, CR[3])  # bowl interior powder hollow
    cv.hline(19, 20, 7, W[6])     # white compounded powder inside
    cv.rect(17, 9, 22, 10, CW[5])
    cv.vline(17, 6, 10, W[6])
    cv.vline(22, 7, 10, CW[3])
    cv.hline(17, 23, 11, CW[2])   # grounding shadow on white tabletop

    # 3) Center-right (x=26..33, y=6..12): Electronic precision scale
    cv.rect(26, 7, 33, 12, CW[1])
    cv.rect(27, 7, 32, 11, CW[4])
    # Brushed steel weighing pan with white powder paper
    cv.rect(28, 7, 31, 9, ST[5])
    cv.rect(29, 8, 30, 8, W[6])
    # Glowing green digital gram LCD at front of scale
    cv.rect(27, 10, 30, 11, K[1])
    cv.hline(28, 29, 10, G[5])
    cv.set(31, 10, G[4])

    # 4) Far-right (x=35..43, y=4..12): Amber reagent bottle + prescription clipboard (처방전)
    # Amber dropper bottle (x=35..37, y=4..9)
    cv.set(36, 4, K[2])  # rubber dropper bulb
    cv.hline(35, 37, 5, W[6])
    cv.rect(35, 6, 37, 9, O[2])
    cv.vline(35, 6, 9, O[4])
    cv.set(36, 7, W[6])
    # Clipped prescription slip pad (x=38..43, y=6..12) with distinct dark-mint clipboard backing
    cv.rect(38, 7, 43, 12, T[2])
    cv.hline(39, 41, 6, ST[3])  # metal clipboard clip
    cv.rect(39, 7, 42, 11, W[6])
    cv.hline(39, 42, 7, G[3])  # green Rx header
    cv.hline(39, 41, 9, B[4])
    cv.hline(39, 40, 10, CW[3])

    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c10-pharm-cross-sign (16x48, Class C)
# Bright glowing emerald-green illuminated pharmacy cross sidewalk sign pedestal
# ---------------------------------------------------------------------------
def make_pharm_cross_sign() -> Image.Image:
    cv = Canvas(16, 48)
    W = R["white"]
    CW = R["coolwhite"]
    G = R["green"]
    T = R["teal"]
    ST = R["steel"]
    K = R["kuro"]

    # Crisp ground contact shadow on sidewalk
    draw_ground_shadow(cv, 2, 13, 44, right_ext=2)

    # --- Top Glowing 3D Emerald LED Pharmacy Cross (x=1..14, y=2..21) ---
    # 3/4 subtle top bezel thickness (2px slim cap on vertical top & horizontal shoulders)
    cv.rect(5, 2, 10, 3, ST[5])
    cv.hline(5, 10, 2, W[6])
    cv.rect(1, 7, 4, 8, ST[5])
    cv.rect(11, 7, 14, 8, ST[4])

    # Cross outer dark-steel weatherproof casing
    cv.rect(5, 3, 10, 21, ST[1])
    cv.rect(1, 8, 14, 16, ST[1])

    # Crisp white inner reflector frame
    cv.rect(6, 4, 9, 20, W[5])
    cv.rect(2, 9, 13, 15, W[5])

    # Rich multi-stage glowing emerald LED matrix inside cross
    cv.rect(6, 5, 9, 19, G[3])
    cv.rect(3, 10, 12, 14, G[3])
    # Bright inner emerald glow
    cv.rect(6, 6, 9, 18, G[4])
    cv.rect(4, 10, 11, 14, G[4])
    # Radiant neon-mint core + white-hot center cross LEDs!
    cv.rect(7, 6, 8, 18, G[5])
    cv.rect(4, 11, 11, 13, G[5])
    cv.rect(7, 9, 8, 15, W[6])
    cv.rect(5, 12, 10, 12, W[6])

    # --- Middle Support Post & Compact "약" Sign Plaque (y=22..37) ---
    # Steel collar neck (y=22..23)
    cv.rect(6, 22, 9, 37, ST[2])
    cv.vline(7, 22, 37, ST[5])
    cv.vline(8, 22, 37, ST[4])

    # Crisp mini white & green "약" sign box mounted on post (x=2..13, y=23..33)
    cv.rect(2, 23, 13, 33, G[2])
    cv.hline(2, 13, 23, G[4])  # 1px slim top rim
    cv.hline(2, 13, 33, G[1])  # 1px bottom rim shadow
    cv.rect(3, 24, 12, 32, W[6])  # 10x9 white interior -> 1px clean white margin around 7x7 "약"!
    # Crystal-clear Korean "약" glyph in emerald green (x=4..10, y=25..31):
    # ㅇ at x=4..6, y=25..27 (with 1px white gap at x=7!)
    cv.rect(4, 25, 6, 27, G[2])
    cv.set(5, 26, W[6])
    # ㅑ at x=8..10, y=25..28
    cv.vline(8, 25, 28, G[2])
    cv.hline(9, 10, 25, G[3])
    cv.hline(9, 10, 27, G[3])
    # ㄱ at x=5..8, y=29..31 (with 1px white gap below ㅇ at y=28!)
    cv.hline(5, 8, 29, G[2])
    cv.vline(8, 29, 31, G[2])

    # --- Weighted Sidewalk Pedestal Base (x=2..13, y=38..44) ---
    # Upper stepped 3/4 base plate (3px top surface y=38..40)
    cv.rect(4, 37, 11, 38, ST[4])
    cv.hline(4, 11, 37, ST[6])
    cv.rect(2, 39, 13, 41, ST[5])
    cv.hline(3, 12, 39, W[6])
    # Front base thickness + dark rubber bumper ring (y=42..44)
    cv.rect(2, 42, 13, 43, ST[3])
    cv.hline(2, 13, 42, T[3])  # emerald accent stripe around base
    cv.hline(2, 13, 44, K[1])

    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c10-pharm-bandaid-rk (32x32, Class A)
# Compact pharmacy impulse stand holding boxes of white KF94 masks, adhesive
# bandages, and compact first-aid kits
# ---------------------------------------------------------------------------
def make_pharm_bandaid_rk() -> Image.Image:
    cv = Canvas(32, 32)
    W = R["white"]
    CW = R["coolwhite"]
    G = R["green"]
    T = R["teal"]
    B = R["blue"]
    O = R["orange"]
    Y = R["yellow"]
    RD = R["red"]
    KN = R["kinari"]
    ST = R["steel"]

    draw_ground_shadow(cv, 3, 28, 29, right_ext=2)

    # Strictly vertical Class-A compact floor stand: x=3..28, y=2..29
    cv.rect(3, 2, 28, 29, CW[0])

    # 5px 3/4 top deck (y=2..6) + 1px front edge (y=7) + green header bar (y=8)
    cv.hline(4, 27, 2, G[2])
    cv.rect(4, 3, 27, 6, G[4])
    cv.hline(4, 26, 3, G[5])
    cv.vline(4, 3, 6, G[5])
    cv.vline(27, 3, 6, G[3])
    # White promo card inset flat on top deck
    cv.rect(8, 4, 23, 5, W[6])
    cv.hline(4, 27, 7, W[6])
    cv.hline(4, 27, 8, G[3])
    # Tiny red first-aid cross on center header
    cv.set(15, 7, RD[3])
    cv.hline(14, 16, 8, W[6])
    cv.set(15, 8, RD[4])

    # White side walls (x=4, x=27) & bright clinical interior
    cv.vline(4, 9, 27, W[6])
    cv.vline(27, 9, 27, CW[3])
    cv.rect(5, 9, 26, 27, CW[2])

    # Shelf ledges at y=14, y=21, y=27
    for sy in (14, 21, 27):
        cv.hline(4, 27, sy, W[6])
        cv.hline(5, 26, sy + 1 if sy < 27 else sy, T[3])

    # --- Tier 1 (y=9..13): Crisp white KF94 Mask boxes ---
    mask_boxes = [
        (6, 6, W[6], B[4]),    # Blue KF94 50-pack box
        (13, 6, W[6], T[4]),   # Mint KF94 kids/dental mask box
        (20, 6, CW[5], B[3]),  # Navy-accent KF94 pouch pack
    ]
    for mx, mw, bg, acc in mask_boxes:
        cv.rect(mx, 9, mx + mw - 1, 13, bg)
        cv.hline(mx, mx + mw - 1, 9, acc)
        # Tiny mask silhouette pixel art on box front
        cv.rect(mx + 2, 11, mx + 3, 12, acc)
        cv.set(mx + 1, 11, CW[3])
        cv.set(mx + 4, 11, CW[3])

    # --- Tier 2 (y=16..20): Adhesive bandage boxes (대일밴드 / waterproof patches) ---
    bandaid_boxes = [
        (6, 5, O[5], RD[3], KN[3]),   # Classic orange/red band-aid box
        (12, 4, Y[5], O[3], KN[3]),   # Waterproof yellow band-aid pack
        (17, 4, W[6], RD[4], KN[4]),  # Hydrocolloid spot patch box
        (22, 4, T[5], G[3], KN[3]),   # Soothing aloe bandage box
    ]
    for bx, bw, bg, hdr, strip in bandaid_boxes:
        cv.rect(bx, 16, bx + bw - 1, 20, bg)
        cv.hline(bx, bx + bw - 1, 16, hdr)
        # Cute little flesh-toned adhesive strip icon on front
        cv.hline(bx + 1, bx + bw - 2, 18, strip)
        cv.set(bx + 2, 19, W[6])

    # --- Tier 3 (y=23..26): Compact First-Aid Kits (구급함) ---
    # Left & center: Crisp white hard-case first-aid kits with red cross (x=6..12, x=14..19)
    for kx, kw in ((6, 6), (13, 6)):
        cv.rect(kx, 23, kx + kw - 1, 26, W[6])
        cv.hline(kx, kx + kw - 1, 23, CW[4])
        cv.vline(kx + kw - 1, 23, 26, CW[3])
        # Red cross
        cx = kx + kw // 2 - 1
        cv.vline(cx, 24, 26, RD[3])
        cv.hline(cx - 1, cx + 1, 25, RD[3])
    # Right: Bright red zipper emergency first-aid pouch with white cross (x=20..25)
    cv.rect(20, 23, 25, 26, RD[3])
    cv.hline(20, 25, 23, RD[4])
    cv.vline(22, 24, 26, W[6])
    cv.hline(21, 23, 25, W[6])

    # Mint-green & steel base kickplate (y=28..29)
    cv.hline(4, 27, 28, G[3])
    cv.hline(3, 28, 29, ST[1])

    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c10-pharm-wait-chair (48x32, Class A)
# Clean curved-frame mint-and-white 3-seat pharmacy waiting chair with small
# health-brochure side holder
# ---------------------------------------------------------------------------
def make_pharm_wait_chair() -> Image.Image:
    cv = Canvas(48, 32)
    W = R["white"]
    CW = R["coolwhite"]
    T = R["teal"]
    G = R["green"]
    ST = R["steel"]
    O = R["orange"]
    Y = R["yellow"]
    B = R["blue"]

    # Ground shadow under legs & brochure caddy
    draw_ground_shadow(cv, 3, 44, 29, right_ext=2)

    # Rear legs (offset higher & darker for crisp 3/4 depth: y=22..27)
    for lx in (6, 20, 33, 41):
        cv.rect(lx, 22, lx + 1, 27, ST[1])

    # --- 3-Seat Mint-and-White Bench Section (x=2..36) ---
    # White curved outer backrest frame bar
    cv.rect(3, 5, 36, 14, CW[0])
    cv.hline(4, 35, 4, CW[0])
    cv.hline(4, 35, 5, W[6])  # white top frame rim

    # 3 ergonomic mint-upholstered backrests: [4..13], [15..24], [26..35]
    seat_spans = [(4, 13), (15, 24), (26, 35)]
    for x0, x1 in seat_spans:
        # 3px curved top thickness of backrest cushion (y=5..7)
        cv.hline(x0 + 1, x1 - 1, 5, T[5])
        cv.rect(x0, 6, x1, 7, T[5])
        # Front vertical cushion face (y=8..13)
        cv.rect(x0, 8, x1, 13, T[4])
        cv.vline(x0, 7, 13, T[5])
        cv.vline(x1, 7, 13, T[3])
        cv.hline(x0, x1, 13, T[2])  # lumbar crease shadow
        # Subtle clean white center piping badge
        cv.hline(x0 + 3, x1 - 3, 9, W[6])

    # White vertical dividers between seats
    for dx in (14, 25):
        cv.vline(dx, 6, 20, W[5])

    # Deep 6px 3/4 Horizontal Seat Plane (y=14..19) — anchored to view34-guide "OK seat top 5 + legs"!
    cv.rect(2, 14, 36, 22, CW[0])
    for x0, x1 in seat_spans:
        cv.rect(x0, 14, x1, 19, T[4])
        cv.hline(x0, x1, 14, T[3])  # shadow right against backrest
        cv.rect(x0 + 1, 15, x1 - 1, 18, T[5])  # sunlit horizontal seat cushion top!
        # 1px bright front seat lip (y=20) + 1px front cushion thickness (y=21)
        cv.hline(x0, x1, 20, W[6])
        cv.hline(x0, x1, 21, T[3])

    # Left & center white curved armrests (x=2..3, x=35..36, y=11..20)
    for ax in (2, 36):
        cv.rect(ax, 11, ax + 1 if ax == 2 else ax, 20, CW[0])
    cv.vline(3, 11, 20, W[6])
    cv.set(3, 11, W[6])
    cv.vline(36, 11, 20, W[5])

    # Under-seat white/chrome support beam (y=22..23)
    cv.hline(3, 36, 22, W[5])
    cv.hline(3, 36, 23, ST[3])

    # Front bench legs (y=23..29)
    for lx in (4, 19, 34):
        cv.rect(lx, 23, lx + 1, 29, ST[2])
        cv.vline(lx, 23, 28, W[5])
        cv.hline(lx, lx + 1, 29, CW[0])

    # --- Attached Small Health-Brochure Side Table & Holder (x=37..45, y=10..29) ---
    cv.rect(37, 10, 45, 25, CW[0])
    # 5px 3/4 side-table top plane (y=10..14) holding upright health brochures!
    cv.rect(38, 11, 44, 14, W[5])
    cv.hline(38, 44, 11, W[6])
    cv.hline(38, 44, 15, W[6])  # front lip
    # Colorful mini health brochures standing in top slot (y=8..13)
    cv.rect(39, 8, 40, 12, G[4])
    cv.hline(39, 40, 8, W[6])
    cv.rect(41, 9, 42, 13, O[4])
    cv.hline(41, 42, 9, Y[5])
    cv.rect(43, 8, 44, 12, B[4])
    # Front brochure pocket face (y=16..24)
    cv.rect(38, 16, 44, 24, W[5])
    cv.rect(39, 17, 43, 19, T[4])  # mint leaflet peeking out of front pocket
    cv.hline(39, 43, 17, W[6])
    cv.rect(39, 20, 43, 23, G[3])  # green pharmacy pocket shield
    cv.set(41, 21, W[6])
    # Front leg of side caddy (x=43..44, y=25..29)
    cv.rect(43, 25, 44, 29, ST[2])
    cv.vline(43, 25, 28, W[5])

    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c10-pharm-med-fridge (32x32, Class A)
# Compact medical-grade glass vaccine & insulin cold-storage fridge with
# digital 4C temperature gauge
# ---------------------------------------------------------------------------
def make_pharm_med_fridge() -> Image.Image:
    cv = Canvas(32, 32)
    W = R["white"]
    CW = R["coolwhite"]
    T = R["teal"]
    G = R["green"]
    B = R["blue"]
    GL = R["glass"]
    O = R["orange"]
    Y = R["yellow"]
    ST = R["steel"]
    K = R["kuro"]

    draw_ground_shadow(cv, 3, 28, 29, right_ext=2)

    # Strictly vertical Class-A compact medical cold-storage fridge: x=3..28, y=2..29
    cv.rect(3, 2, 28, 29, CW[0])

    # 5px 3/4 top deck (y=2..6)
    cv.hline(4, 27, 2, CW[2])
    cv.rect(4, 3, 27, 6, CW[4])
    cv.hline(4, 26, 3, W[6])
    cv.vline(4, 3, 6, W[6])
    cv.vline(27, 3, 6, CW[3])
    # Small external cold-chain temperature logger module resting on top-right
    cv.rect(20, 3, 24, 5, T[3])
    cv.set(21, 4, G[5])
    cv.hline(17, 19, 4, CW[2])

    # 1px crisp front top edge (y=7)
    cv.hline(4, 27, 7, W[6])

    # Medical control header fascia with digital "4°C" gauge (y=8..12)
    cv.rect(4, 8, 27, 12, T[2])
    cv.hline(4, 27, 8, T[3])
    # Left clinical cross + cold-chain blue badge (x=5..11, y=9..11)
    cv.rect(5, 9, 9, 11, W[6])
    cv.vline(7, 9, 11, G[3])
    cv.hline(6, 8, 10, G[3])
    cv.set(11, 10, G[5])  # green alarm-OK LED
    # Right digital 4°C temperature display window with 1px dark bezel (x=14..26, y=8..12)
    cv.rect(14, 8, 26, 12, K[1])
    # Crisp pixel "4" at x=16..18, y=9..11
    cv.set(16, 9, G[5])
    cv.set(16, 10, G[5])
    cv.set(17, 10, G[5])
    cv.vline(18, 9, 11, G[5])
    # Degree dot + "C" at x=20, x=22..24, y=9..11
    cv.set(20, 9, GL[6])
    cv.hline(22, 24, 9, GL[6])
    cv.vline(22, 9, 11, GL[6])
    cv.hline(22, 24, 11, GL[6])

    # Insulated double-pane glass door (x=4..27, y=13..26)
    cv.rect(4, 13, 27, 26, W[5])
    cv.vline(4, 13, 26, W[6])
    cv.vline(27, 13, 26, CW[3])
    cv.border(6, 14, 24, 25, ST[3])

    # Sterile blue-lit cold interior (x=7..23, y=15..24)
    cv.rect(7, 15, 23, 24, GL[2])
    cv.hline(7, 23, 15, GL[5])  # cold LED top illumination

    # Stainless shelf at y=19
    cv.hline(7, 23, 19, ST[5])

    # Upper shelf (y=16..18): Vaccine vial trays (rows of tiny glass vials with color flip-off caps!)
    cv.hline(8, 14, 18, CW[4])  # white clinical vial tray
    for vx, capc in ((8, B[4]), (10, B[4]), (12, B[5]), (14, T[4])):
        cv.set(vx, 16, capc)
        cv.set(vx, 17, GL[6])
    cv.hline(16, 22, 18, CW[4])
    for vx, capc in ((16, O[4]), (18, O[4]), (20, G[4]), (22, G[4])):
        cv.set(vx, 16, capc)
        cv.set(vx, 17, GL[6])

    # Lower shelf (y=20..24): Insulin pen boxes (crisp white cartons with blue/green bands)
    cv.rect(8, 21, 14, 24, W[6])
    cv.hline(8, 14, 22, B[4])
    cv.vline(14, 21, 24, CW[3])

    cv.rect(16, 20, 22, 24, W[6])
    cv.hline(16, 22, 21, G[4])
    cv.hline(16, 22, 23, T[4])
    cv.vline(22, 20, 24, CW[3])

    # Diagonal glass reflection
    for d in range(4):
        cv.set(9 + d, 22 - d, GL[6])

    # Safety lock & vertical silver door handle on right stile (x=25..26)
    cv.set(25, 14, ST[2])  # key lock cylinder
    cv.vline(25, 17, 23, ST[6])
    cv.vline(26, 17, 23, ST[3])

    # Lower base plinth & leveling feet (y=27..29)
    cv.rect(4, 27, 27, 28, CW[3])
    cv.hline(6, 16, 28, ST[2])
    cv.set(24, 28, G[4])
    cv.hline(3, 28, 29, CW[0])

    return cv.im


SPRITES: list[tuple[str, str, tuple[int, int], callable]] = [
    ("mo2k-c10-pharm-counter", "4x2 Class B", (64, 32), make_pharm_counter),
    ("mo2k-c10-pharm-pill-wall", "3x3 Class A", (48, 48), make_pharm_pill_wall),
    ("mo2k-c10-pharm-atc-mach", "2x3 Class A", (32, 48), make_pharm_atc_mach),
    ("mo2k-c10-pharm-otc-shelf", "3x3 Class A", (48, 48), make_pharm_otc_shelf),
    ("mo2k-c10-pharm-drink-cool", "2x3 Class A", (32, 48), make_pharm_drink_cool),
    ("mo2k-c10-pharm-worktable", "3x2 Class A", (48, 32), make_pharm_worktable),
    ("mo2k-c10-pharm-cross-sign", "1x3 Class C", (16, 48), make_pharm_cross_sign),
    ("mo2k-c10-pharm-bandaid-rk", "2x2 Class A", (32, 32), make_pharm_bandaid_rk),
    ("mo2k-c10-pharm-wait-chair", "3x2 Class A", (48, 32), make_pharm_wait_chair),
    ("mo2k-c10-pharm-med-fridge", "2x2 Class A", (32, 32), make_pharm_med_fridge),
]


def verify_inline(name: str, im: Image.Image, expected_size: tuple[int, int]) -> None:
    assert im.size == expected_size, f"{name}: size {im.size} != {expected_size}"
    opaque = 0
    pixels = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
    for r, g, b, a in pixels:
        assert a in (0, 255), f"{name}: non-binary alpha {a}"
        if a == 255:
            opaque += 1
            assert (r, g, b) != (0, 0, 0), f"{name}: pure black pixel detected"
            assert (r, g, b) in ALLOWED_RGB, f"{name}: unlocked color {(r, g, b)}"
    assert opaque > 0, f"{name}: empty sprite"


def build_preview_sheet(rendered: list[tuple[str, str, Image.Image]], scale: int = 4) -> Image.Image:
    cols = 5
    rows = 2
    cell_w = 280
    cell_h = 260
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 38, 48, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c10_b05 (Pharmacy Dispensing, OTC & Cold-Chain 10pc) @ 4x QA",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, meta, im) in enumerate(rendered):
        c = idx % cols
        r = idx // cols
        x0 = pad + c * cell_w
        y0 = header_h + pad + r * cell_h

        # Card background + subtle 16px*scale checker grid
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 6, y0 + cell_h - 6], fill=(48, 53, 66, 255), outline=(84, 92, 110, 255))

        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 24 + (196 - up.height) // 2

        # Tile grid backdrop behind sprite
        ts = 16 * scale
        for gy in range(0, up.height, ts):
            for gx in range(0, up.width, ts):
                chk = (60, 66, 82, 255) if ((gx // ts + gy // ts) % 2 == 0) else (53, 58, 72, 255)
                draw.rectangle([sx + gx, sy + gy, sx + gx + ts - 1, sy + gy + ts - 1], fill=chk)

        sheet.alpha_composite(up, (sx, sy))
        short_id = sid.replace("mo2k-c10-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), short_id, fill=(160, 220, 160, 255), font=font)
        draw.text((x0 + 12, y0 + cell_h - 22), f"{meta} ({im.width}x{im.height}px)", fill=(196, 202, 214, 255), font=font)

    return sheet


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for sid, meta, sz, fn in SPRITES:
        im = fn()
        verify_inline(sid, im, sz)
        out_path = PIECES_DIR / f"{sid}.png"
        im.save(out_path, format="PNG")
        rendered.append((sid, meta, im))
        print(f"Wrote {out_path.name} ({im.width}x{im.height})")

    preview = build_preview_sheet(rendered, scale=4)
    preview_path = HERE / "preview_4x.png"
    preview.save(preview_path, format="PNG")
    print(f"Wrote {preview_path}")


if __name__ == "__main__":
    main()
