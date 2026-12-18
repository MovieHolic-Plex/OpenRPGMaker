#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se02_b10.

World: sengoku_edo / Category: se02_jokamachi_inn_market / Batch: se02_b10
Title: 에도 공중목욕탕(센토)·이발소·길거리 화원 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_organic_foliage_cluster(
    c: Canvas,
    lobes: list[tuple[float, float, float, float]],
    shades: tuple[RGBA, RGBA, RGBA, RGBA, RGBA],
    tufts: list[tuple[int, int]] | None = None,
) -> None:
    """Paint an organic irregular multi-lobed puff cluster (never a single oval).

    lobes: list of (cx, cy, rx, ry) overlapping asymmetric cloud/foliage puffs.
    shades: (deep_crevice, dark_under, mid_leaf, bright_leaf, specular_tip)
    """
    c_deep, c_dark, c_mid, c_lit, c_tip = shades
    occupied: set[tuple[int, int]] = set()
    lobe_owner: dict[tuple[int, int], int] = {}

    for idx, (cx, cy, rx, ry) in enumerate(lobes):
        x0 = max(0, int(cx - rx - 2))
        x1 = min(c.w - 1, int(cx + rx + 2))
        y0 = max(0, int(cy - ry - 2))
        y1 = min(c.h - 1, int(cy + ry + 2))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.25)
                dy = (y - cy) / max(ry, 0.25)
                # Irregular scalloped edge modulation so silhouette is naturally bumpy
                ang_hash = ((x * 7 + y * 13 + idx * 5) % 7) - 3
                thresh = 1.0 + ang_hash * 0.055
                if dx * dx + dy * dy <= thresh:
                    occupied.add((x, y))
                    lobe_owner[(x, y)] = idx

    if tufts:
        for tx, ty in tufts:
            if 0 <= tx < c.w and 0 <= ty < c.h:
                occupied.add((tx, ty))
                lobe_owner.setdefault((tx, ty), 0)

    if not occupied:
        return

    for x, y in sorted(occupied, key=lambda p: (p[1], p[0])):
        idx = lobe_owner.get((x, y), 0)
        cx, cy, rx, ry = lobes[min(idx, len(lobes) - 1)]
        nx = (x - cx) / max(rx, 0.5)
        ny = (y - cy) / max(ry, 0.5)

        on_bottom = (x, y + 1) not in occupied
        on_right = (x + 1, y) not in occupied
        on_top = (x, y - 1) not in occupied
        on_left = (x - 1, y) not in occupied

        # Inter-lobe overlap crevice line (under-hang between puffs)
        below_owner = lobe_owner.get((x, y + 1), idx)
        crevice = (below_owner != idx and ny > 0.25)

        light = -0.55 * nx - 0.72 * ny
        dither = ((x * 3 + y * 5 + idx) % 4) * 0.08 - 0.12
        score = light + dither

        if on_bottom or (on_right and ny > -0.1):
            col = c_deep
        elif crevice:
            col = c_deep if (x + y) % 2 == 0 else c_dark
        elif (on_top and nx <= 0.2) or score > 0.52:
            col = c_tip if (score > 0.68 or (on_top and on_left)) else c_lit
        elif score > 0.10:
            col = c_lit if (x + y) % 3 == 0 else c_mid
        elif score > -0.28:
            col = c_mid
        else:
            col = c_dark
        c.px(x, y, col)


# ---------------------------------------------------------------------------
# 1. se-w02-snt-desk (3x3 = 48x48, Class A)
# 목욕탕 높은 감시 카운터(반다이)·돈통
# Elevated Edo bathhouse attendant podium with wooden coin drawer and hanging towels.
# ---------------------------------------------------------------------------
def make_snt_desk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dwd = R["darkwood"]
    kur = R["kuro"]
    mid = R["midori"]
    nav = R["navy"]
    blu = R["blue"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    stl = R["steel"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow under elevated bandai podium & left mounting steps
    c.rect(3, 44, 45, 46, asp[0])
    c.hline(5, 43, 47, asp[1])

    # --- 1) Rear Curved Hinoki Backrest Partition & Price Plaque (x=12..44, y=4..14) ---
    c.rect(12, 6, 44, 14, dwd[1])
    # Top arched/stepped cedar rail of bandai backrest
    c.rect(14, 4, 42, 6, dwd[1])
    c.hline(15, 41, 4, ced[5])
    c.hline(13, 43, 6, flw[4])
    c.rect(13, 7, 43, 13, wod[3])
    # Recessed decorative lattice backrest panels
    for px0, px1 in ((15, 26), (30, 41)):
        c.rect(px0, 8, px1, 12, wod[2])
        c.frame(px0, 8, px1, 12, dwd[2])
        for gx in range(px0 + 2, px1, 2):
            c.vline(gx, 9, 11, ced[4])
    # Brass corner fittings on backrest posts
    for bx, by in ((13, 6), (43, 6)):
        c.rect(bx, by, bx, by + 1, cha[6])
        c.px(bx, by, cha[7])

    # Hanging wooden bath-fee plaque ("湯" / 8 mon tag) in center of backrest (x=26..30, y=5..12)
    c.rect(26, 5, 30, 12, dwd[1])
    c.rect(27, 6, 29, 11, ced[6])
    c.px(28, 5, cha[6])  # brass nail
    c.px(28, 7, kur[0])
    c.px(27, 8, kur[1])
    c.px(28, 9, kur[0])
    c.px(28, 10, red[3])  # red stamp seal

    # --- 2) Elevated Attendant Seating Deck (3/4 Tatami + Zabuton Cushion, x=12..44, y=13..24) ---
    c.rect(12, 13, 44, 24, dwd[1])
    # Left & right raised wooden side armrests of podium box
    c.rect(12, 11, 14, 23, wod[3])
    c.vline(12, 11, 23, ced[5])
    c.vline(13, 11, 23, flw[4])
    c.rect(42, 11, 44, 23, wod[2])
    c.vline(42, 11, 23, flw[3])

    # Woven pale-green igusa tatami platform inside elevated booth (x=15..41, y=13..23)
    c.rect(15, 13, 41, 22, mid[5])
    for ty in range(13, 23):
        for tx in range(15, 42):
            if (ty - 13) % 2 == 0:
                c.px(tx, ty, mid[6] if (tx + ty) % 4 != 0 else mid[4])
            elif (tx + ty) % 5 == 0:
                c.px(tx, ty, yel[4])
    c.hline(15, 41, 13, mid[3])  # backrest cast shadow onto tatami

    # Plump indigo cotton zabuton attendant cushion (x=22..34, y=14..20)
    c.rect(22, 14, 34, 20, nav[0])
    c.rect(23, 15, 33, 19, nav[2])
    c.hline(23, 31, 15, nav[4])
    c.vline(23, 15, 18, nav[3])
    c.px(28, 17, whi[5])  # center stitched tuft
    c.px(22, 14, whi[5])
    c.px(34, 14, whi[4])

    # --- 3) Two-Step Wooden Side Mounting Stairs on Left (x=3..11, y=26..44) ---
    # Upper step (x=7..11, y=26..44)
    c.rect(7, 26, 11, 44, dwd[1])
    c.rect(7, 26, 11, 29, flw[4])   # 3/4 top tread
    c.hline(7, 10, 26, ced[6])      # top-left bevel highlight
    c.hline(7, 11, 29, flw[5])      # crisp front tread nose
    c.rect(7, 30, 11, 43, wod[2])   # front riser
    # Lower step protruding further left/forward (x=3..10, y=34..44)
    c.rect(3, 34, 10, 44, dwd[0])
    c.rect(4, 34, 10, 37, flw[4])   # 3/4 top tread
    c.hline(4, 9, 34, ced[6])
    c.hline(4, 10, 37, flw[5])
    c.rect(4, 38, 10, 43, wod[3])
    c.vline(4, 38, 43, wod[4])
    # Pair of wooden geta clogs neatly left below stairs (x=4..6, y=42..44)
    c.rect(4, 43, 6, 44, ced[5])
    c.px(5, 43, red[3])

    # --- 4) Broad Wrap-Around 3/4 Bandai Countertop & Props (x=10..45, y=21..28) ---
    c.rect(10, 21, 45, 28, dwd[1])
    c.rect(11, 22, 44, 26, flw[4])
    c.hline(11, 42, 22, ced[6])     # sunlit top-left counter edge
    c.vline(11, 22, 26, ced[5])
    c.hline(11, 44, 26, flw[5])     # front counter arris
    c.hline(11, 44, 27, wod[3])     # counter overhang lip

    # Prop A: Slotted wooden Zeni-bako coin box & gleaming Edo brass/gold coins (x=13..23, y=18..25)
    c.rect(13, 18, 22, 25, dwd[0])
    c.rect(14, 19, 21, 22, wod[4])  # 3/4 top of coin box
    c.hline(14, 20, 19, ced[5])
    # Iron/brass coin drop grate & slot on top of zeni-bako
    c.rect(15, 20, 20, 21, stl[3])
    c.hline(16, 19, 20, kur[0])     # coin slot opening
    c.frame(14, 23, 21, 24, wod[2]) # front face of coin box with brass corner plates
    c.px(14, 23, cha[6])
    c.px(21, 23, cha[6])
    # Small stacks of brass mon & oval gold koban coins beside box (x=23..26, y=22..25)
    c.rect(23, 22, 24, 24, org[4])
    c.px(23, 22, yel[5])
    c.px(24, 23, cha[7])
    c.px(25, 24, cha[6])
    c.px(26, 24, yel[4])

    # Prop B: Wooden Soroban Abacus & Bound Guest Fee Ledger (x=27..35, y=20..25)
    c.rect(27, 21, 34, 25, dwd[1])
    c.frame(27, 21, 34, 25, dwd[2])
    for ax in range(28, 34):
        c.px(ax, 22, cha[7] if ax % 2 == 0 else yel[4])
        c.px(ax, 23, dwd[0])
        c.px(ax, 24, cha[6] if ax % 2 == 1 else org[4])

    # Prop C: Crisp folded white & indigo cotton bath towels stacked on right counter (x=36..43, y=17..25)
    # Bottom indigo towel
    c.rect(36, 22, 43, 25, nav[1])
    c.hline(37, 42, 22, blu[3])
    c.hline(37, 42, 23, nav[3])
    # Middle white tenugui towel
    c.rect(36, 19, 43, 22, crm[3])
    c.rect(37, 19, 42, 21, whi[6])
    c.hline(37, 42, 21, crm[4])
    # Top folded white towel with blue wave crest stripe
    c.rect(37, 17, 42, 19, whi[6])
    c.hline(38, 41, 18, blu[3])

    # --- 5) Tall Front Wainscot Podium Body, Coin Drawer & Hanging Towels (x=11..44, y=28..44) ---
    c.rect(11, 28, 44, 44, dwd[1])
    # Vertical hinoki tongue-and-groove timber paneling
    for vx in range(12, 44):
        if (vx - 12) % 4 == 0:
            col_v = wod[2]
        elif vx < 26:
            col_v = flw[3] if (vx % 2 == 0) else ced[3]
        else:
            col_v = wod[4] if (vx % 2 == 0) else wod[3]
        c.vline(vx, 29, 42, col_v)
    # Shadow immediately under countertop overhang
    c.hline(12, 43, 28, dwd[0])
    c.hline(12, 43, 29, wod[1])

    # Left-center Lockable Coin Drawer built into front podium (x=14..26, y=30..36)
    c.rect(14, 30, 26, 36, dwd[1])
    c.rect(15, 31, 25, 35, wod[3])
    c.hline(15, 25, 31, flw[4])
    # Brass keyhole escutcheon & drop-ring pull
    c.rect(19, 32, 21, 34, kur[1])
    c.px(20, 32, cha[7])
    c.px(19, 33, org[4])
    c.px(21, 33, cha[6])
    c.px(20, 34, cha[7])

    # Lower carved wooden kickboard & corner bracket feet (y=41..44)
    c.hline(12, 43, 41, dwd[2])
    c.rect(12, 42, 43, 43, wod[2])
    for gap0, gap1 in ((16, 25), (30, 39)):
        c.rect(gap0, 43, gap1, 44, asp[0])

    # Right-front Brass Towel Rod & Two Hanging Sento Tenugui Hand Towels (x=28..42, y=31..42)
    c.hline(28, 42, 31, cha[6])
    c.px(28, 31, cha[7])
    c.px(42, 31, org[4])

    # Hanging Towel 1: Crisp white cotton tenugui with blue "ゆ" / wave band (x=30..34, y=31..41)
    c.vline(35, 32, 41, wod[1])     # cast shadow on wood behind towel
    c.rect(30, 31, 34, 40, crm[4])
    c.rect(30, 31, 33, 39, whi[6])
    c.vline(32, 32, 39, crm[5])     # soft cloth fold
    c.hline(30, 33, 37, blu[3])     # classic sento blue dye stripe
    c.hline(30, 33, 38, nav[2])
    for fx in (30, 32, 34):
        c.px(fx, 41, whi[5])        # cotton fringe

    # Hanging Towel 2: Indigo-dyed shibori towel (x=37..41, y=31..40)
    c.vline(42, 32, 40, dwd[1])
    c.rect(37, 31, 41, 39, nav[1])
    c.rect(37, 31, 40, 38, nav[3])
    c.vline(37, 31, 38, blu[3])
    # White shibori polka-dot motifs
    for dx, dy in ((38, 33), (40, 35), (38, 37)):
        c.px(dx, dy, whi[6])
    c.hline(37, 40, 39, whi[5])

    return c


# ---------------------------------------------------------------------------
# 2. se-w02-snt-mural (4x3 = 64x48, Class A)
# 후지산·파도 그려진 목욕탕 벽화 타일 패널
# Framed blue-and-white painted bathhouse wall panel depicting snow-capped Mount Fuji.
# ---------------------------------------------------------------------------
def make_snt_mural() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dwd = R["darkwood"]
    stn = R["stone"]
    con = R["concrete"]
    kaw = R["kawara"]
    blu = R["blue"]
    nav = R["navy"]
    glas = R["glass"]
    tel = R["teal"]
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    fol = R["foliage"]
    mid = R["midori"]
    cha = R["cha"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow beneath freestanding bathhouse mural wall & front wash bench
    c.rect(2, 45, 61, 46, asp[0])
    c.hline(4, 59, 47, asp[1])

    # --- 1) 3/4 Architectural Timber Cap Beam & Tiled Coping Roof (x=2..61, y=2..9) ---
    # Deep 3/4 top cap plane (y=2..6) so wall reads with strong 3D architectural thickness
    c.rect(2, 2, 61, 9, dwd[0])
    # Upper dark ibushi/kawara protective ridge cap (y=2..4)
    c.rect(3, 2, 60, 4, kaw[2])
    c.hline(3, 58, 2, kaw[5])       # top-left sunlit tile bevel
    for kx in range(6, 59, 4):
        c.vline(kx, 2, 4, kaw[1])   # roof coping tile seams
        c.px(kx + 1, 3, kaw[4])
    # Broad 3/4 hinoki timber crown beam top & front molding (y=5..8)
    c.rect(3, 5, 60, 7, flw[4])
    c.hline(3, 59, 5, ced[6])       # sunlit top timber plane
    c.hline(3, 60, 7, flw[5])       # crisp front cornice edge
    c.hline(3, 60, 8, wod[2])

    # --- 2) Thick 3/4 Left Side Pillar Cheek & Outer Hinoki Wall Stile Frame (y=8..38) ---
    # Left 3/4 side thickness cheek (x=2..4) + front timber stiles (x=5..7, x=58..61)
    c.rect(2, 5, 4, 41, wod[3])
    c.vline(2, 5, 40, ced[5])
    c.rect(5, 8, 7, 38, flw[3])
    c.vline(5, 8, 38, ced[5])
    c.vline(7, 9, 37, dwd[1])
    c.rect(58, 8, 61, 38, wod[2])
    c.vline(58, 9, 37, dwd[2])
    c.vline(59, 8, 38, flw[3])
    # Brass decorative bracket plates at frame corners
    for bx, by in ((5, 9), (59, 9), (5, 36), (59, 36)):
        c.rect(bx, by, bx + 1, by + 1, cha[6])
        c.px(bx, by, cha[7])

    # --- 3) Glazed Ceramic Tile Mural Field (x=8..57, y=9..36 = 50x28 px) ---
    MX0, MX1, MY0, MY1 = 8, 57, 9, 36

    # Base sky: luminous pale glazed porcelain sky with subtle 5x5 ceramic tile grout sheen
    for y in range(MY0, MY1 + 1):
        for x in range(MX0, MX1 + 1):
            is_grout = ((x - MX0) % 6 == 0) or ((y - MY0) % 6 == 0)
            if y < 16:
                base = blu[5] if (x + y) % 5 != 0 else cwh[4]
                grout = cwh[3]
            elif y < 23:
                base = cwh[5] if (x + y) % 4 != 0 else whi[5]
                grout = cwh[4]
            else:
                base = whi[6] if y < 27 else glas[5]
                grout = cwh[4]
            c.px(x, y, grout if is_grout else base)

    # Drifting painted porcelain clouds in upper left & right sky
    cloud_spans = [
        (11, 20, 12, whi[6]), (13, 23, 13, whi[6]), (10, 18, 14, cwh[5]),
        (43, 53, 11, whi[6]), (41, 55, 12, whi[6]), (45, 54, 13, cwh[5]),
    ]
    for cx0, cx1, cy, ccol in cloud_spans:
        c.hline(cx0, cx1, cy, ccol)

    # Distant Suruga Bay horizon band (y=26..29)
    for y in range(26, 30):
        for x in range(MX0, MX1 + 1):
            c.px(x, y, blu[4] if y == 26 else (glas[4] if (x + y) % 3 == 0 else blu[3]))

    # Majestic Snow-Capped Mount Fuji centered at cx=33 (peak y=12..13, sweeping skirts to y=28)
    fuji_cx = 33.0
    for y in range(12, 29):
        dy = y - 12
        # Authentic concave volcano profile widening gracefully toward base
        if dy == 0:
            half_w = 2.2
        else:
            half_w = 2.2 + 0.75 * dy + 0.048 * (dy * dy)
        lx = max(MX0, int(round(fuji_cx - half_w)))
        rx = min(MX1, int(round(fuji_cx + half_w)))
        for x in range(lx, rx + 1):
            rel_x = x - fuji_cx
            # Jagged 3-prong snowline around y=17..20
            jag = int(1.6 * math.sin((x - 19) * 0.9))
            snow_y = 18 + (1 if abs(rel_x) < 4 else 0) + (1 if jag > 0 else 0)
            on_slope_edge = (x == lx or x == rx)

            if y == 12:
                # Crater rim silhouette
                fcol = blu[3] if abs(rel_x) > 1.2 else whi[6]
            elif y <= snow_y:
                if on_slope_edge:
                    fcol = blu[3] if rel_x < 0 else blu[2]
                elif rel_x < -1.0:
                    fcol = whi[6]   # sunlit NW snow face
                elif abs(rel_x) <= 1.2 and y >= 15:
                    fcol = cwh[4]   # central snow ravine ridge
                else:
                    fcol = cwh[5] if (x + y) % 2 == 0 else whi[5]
            else:
                # Deep indigo-cobalt painted Fuji slopes with tile-grout subtle hint
                is_tile_line = ((x - MX0) % 6 == 0) or ((y - MY0) % 6 == 0)
                if on_slope_edge:
                    fcol = nav[2]
                elif rel_x < -2.0:
                    fcol = blu[4] if not is_tile_line else blu[3]
                elif rel_x < 3.0:
                    fcol = blu[3] if (x + y) % 3 != 0 else blu[2]
                else:
                    fcol = blu[2] if not is_tile_line else nav[2]
            c.px(x, y, fcol)

    # Green Miho-no-Matsubara pine spits framing left & right shores (y=24..30)
    draw_organic_foliage_cluster(
        c,
        [(10.5, 26.5, 3.2, 2.2), (14.5, 27.2, 3.0, 2.0), (18.0, 28.0, 2.4, 1.6)],
        (fol[1], fol[2], mid[3], fol[4], mid[5]),
    )
    draw_organic_foliage_cluster(
        c,
        [(54.5, 26.5, 3.0, 2.2), (50.5, 27.5, 3.0, 1.9)],
        (fol[1], fol[2], mid[3], fol[4], mid[5]),
    )

    # Dynamic Edo Blue-and-White Rolling Waves & Frothy Seafoam Crests (y=28..36)
    for y in range(29, MY1 + 1):
        for x in range(MX0, MX1 + 1):
            wave = math.sin(x * 0.36 + (y - 29) * 0.9)
            if y <= 31:
                wcol = blu[2] if wave < 0 else glas[3]
            elif y <= 34:
                wcol = nav[2] if wave < -0.2 else blu[2]
            else:
                wcol = nav[1] if wave < 0 else blu[1]
            c.px(x, y, wcol)

    # Crisp Hokusai-style curling white foam wave crests across foreground
    wave_crests = [
        (11, 29), (12, 28), (13, 28), (14, 29), (15, 28),
        (23, 30), (24, 29), (25, 29), (26, 29), (27, 30), (28, 29),
        (37, 30), (38, 29), (39, 28), (40, 28), (41, 29), (42, 28),
        (15, 33), (16, 32), (17, 32), (18, 32), (19, 33),
        (30, 34), (31, 33), (32, 32), (33, 32), (34, 33), (35, 32),
        (46, 33), (47, 32), (48, 32), (49, 33), (50, 32),
    ]
    for wx, wy in wave_crests:
        c.px(wx, wy, whi[6])
        if wy + 1 <= MY1:
            c.px(wx, wy + 1, cwh[5] if wx % 2 == 0 else glas[5])

    # Top inner frame shadow over tile mural
    c.hline(MX0, MX1, MY0, cwh[3])

    # --- 4) Protruding 3/4 Granite Bathhouse Wash Ledge & Hinoki Buckets at Base (y=37..45) ---
    # Ledge extends forward (x=2..61, y=37..45) giving strong 3/4 floor grounding!
    c.rect(2, 37, 61, 45, stn[0])
    # 3/4 Top granite shelf plane (y=37..40)
    c.rect(3, 37, 60, 40, stn[5])
    c.hline(3, 59, 37, con[6])      # sunlit top-left granite bevel
    c.hline(3, 60, 40, stn[6])      # crisp front granite shelf arris
    for sx in range(12, 56, 11):
        c.vline(sx, 37, 40, stn[3]) # dressed granite slab joints
        c.vline(sx, 41, 44, stn[1])
    # Front granite plinth riser face (y=41..44) with recessed drainage shadow slots
    c.rect(3, 41, 60, 44, stn[2])
    c.hline(3, 60, 41, stn[3])
    for dx0 in (10, 28, 46):
        c.rect(dx0, 43, dx0 + 6, 44, stn[0])

    # Two small hinoki wooden wash buckets (oke) + folded blue/white towel resting on the granite ledge!
    for ox in (14, 23):
        c.rect(ox, 35, ox + 5, 39, dwd[1])
        c.rect(ox + 1, 35, ox + 4, 36, glas[5])  # water inside oke
        c.hline(ox + 1, ox + 4, 35, flw[5])      # rim
        c.rect(ox + 1, 37, ox + 4, 39, flw[4])   # cypress staves
        c.hline(ox + 1, ox + 4, 38, cha[6])      # brass hoop
    # Folded white & blue washcloth on right side of granite ledge (x=45..51, y=37..39)
    c.rect(45, 37, 51, 39, whi[6])
    c.hline(45, 51, 38, blu[3])
    c.hline(45, 51, 39, crm[4])

    return c


# ---------------------------------------------------------------------------
# 3. se-w02-snt-bath (4x3 = 64x48, Class A)
# 김 서린 목욕탕 대형 석조·목재 욕조 코너
# Steaming traditional bathhouse hot soaking pool rimmed with smooth pale granite.
# ---------------------------------------------------------------------------
def make_snt_bath() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dwd = R["darkwood"]
    glas = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    asp = R["asphalt"]

    # Ground contact shadow & damp floor perimeter
    c.rect(2, 43, 61, 45, asp[0])
    c.hline(4, 59, 46, asp[1])
    c.rect(18, 45, 46, 47, asp[0])

    # --- 1) Outer Dressed Pale Granite Soaking-Pool Coping Rim (3/4 Top Plane, x=2..61, y=6..36) ---
    c.rect(2, 6, 61, 43, stn[0])
    c.px(2, 6, None)
    c.px(61, 6, None)

    # Top granite coping deck: back rim (y=7..11), left rim (x=3..8), right rim (x=55..60), front rim (y=31..35)
    c.rect(3, 7, 60, 35, stn[5])
    # Sunlit outer top-left bevel
    c.hline(3, 59, 7, con[6])
    c.vline(3, 7, 34, con[6])
    c.hline(3, 60, 35, con[5])      # crisp front granite coping arris

    # Cut granite block masonry joints & wet darker splash patches along rim
    for jx in (16, 30, 44):
        c.vline(jx, 7, 11, stn[3])
        c.vline(jx + 2, 31, 35, stn[3])
    for jy in (15, 24):
        c.hline(3, 8, jy, stn[3])
        c.hline(55, 60, jy, stn[3])
    # Wet water-darkened granite patches on front & right coping
    c.rect(34, 32, 43, 34, stn[4])
    c.rect(56, 18, 59, 25, stn[4])

    # --- 2) Inner Hinoki Cypress Pool Liner & Steaming Hot Mineral Bathwater (x=9..54, y=11..30) ---
    c.frame(8, 11, 55, 31, stn[2])  # inner granite rebate lip

    # Visible rear (y=12..15) and left (x=9..12) warm hinoki cypress wood inner bath walls
    c.rect(9, 12, 54, 15, flw[3])
    c.hline(9, 54, 12, wod[2])      # overhang shadow under granite lip
    c.hline(9, 54, 15, wod[3])      # wet waterline darkened wood
    for hx in range(13, 53, 6):
        c.vline(hx, 12, 15, wod[2])
    c.rect(9, 13, 11, 30, flw[4])
    c.vline(11, 15, 30, wod[3])

    # Steaming Emerald-Turquoise Hot Bathwater Surface (x=12..54, y=16..30)
    for y in range(16, 31):
        for x in range(12, 55):
            # Submerged inner hinoki sitting bench visible along rear (y=16..19) & left (x=12..16)
            if y <= 18 or x <= 15:
                wcol = tel[3] if (x + y) % 3 != 0 else glas[4]
            elif y >= 28 or x >= 51:
                wcol = glas[3] if (x + y) % 4 != 0 else tel[2]
            else:
                wcol = glas[4] if ((x // 2 + y) % 3 != 0) else tel[4]
            c.px(x, y, wcol)

    # Shimmering concentric & horizontal hot-water surface ripples
    ripple_spans = [
        (22, 31, 18, glas[5]), (36, 46, 17, glas[5]), (26, 37, 22, glas[5]),
        (17, 25, 25, glas[5]), (33, 42, 27, glas[5]), (24, 30, 29, tel[4]),
        (25, 28, 18, whi[6]), (39, 42, 17, cwh[5]), (29, 33, 22, cwh[5]),
    ]
    for rx0, rx1, ry, rcol in ripple_spans:
        c.hline(rx0, rx1, ry, rcol)

    # --- 3) Corner Wooden Hinoki Hot-Water Spout Box (Yu-guchi) Pouring into Pool (x=5..18, y=4..19) ---
    # Heavy hinoki box spout mounted at top-left corner of granite curb
    c.rect(5, 4, 15, 13, dwd[1])
    c.rect(6, 5, 14, 9, flw[4])     # 3/4 top lid of hot-water box
    c.hline(6, 13, 5, ced[6])
    c.rect(7, 6, 13, 8, wod[2])     # inner water trough
    c.rect(8, 6, 12, 8, glas[4])
    # Protruding wooden trough chute extending over water (x=11..18, y=9..13)
    c.rect(11, 9, 18, 13, dwd[1])
    c.hline(11, 17, 9, ced[5])
    c.hline(12, 17, 10, glas[5])    # hot water channel inside chute
    c.hline(12, 17, 11, whi[6])
    c.hline(11, 17, 12, flw[3])
    # Pouring waterfall stream & frothy splash rings in pool (x=15..20, y=11..19)
    c.rect(16, 11, 18, 17, whi[6])
    c.vline(15, 12, 17, glas[6])
    c.vline(19, 13, 17, cwh[5])
    # Frothy bubbling splash ring at impact (cx=17, cy=18)
    for sx, sy, scol in (
        (14, 17, whi[6]), (15, 18, whi[6]), (16, 19, whi[6]), (17, 19, whi[6]),
        (18, 19, whi[6]), (19, 18, whi[6]), (20, 17, cwh[5]), (13, 18, glas[5]),
        (21, 18, glas[5]), (16, 20, glas[6]), (18, 20, glas[5]),
    ):
        c.px(sx, sy, scol)

    # --- 4) Floating Hinoki Bath Bucket (Oke) & Fragrant Yuzu Citrus in Pool ---
    # Floating wooden bucket at right-center (x=42..49, y=21..26)
    c.ellipse(45.5, 23.5, 3.6, 2.4, flw[4])
    c.ellipse(45.5, 23.2, 2.5, 1.4, glas[5])
    c.hline(43, 48, 25, cha[6])     # copper hoop
    c.hline(42, 49, 26, tel[2])     # water contact ring
    # Two floating golden yuzu citrus fruits (classic Edo yuzu-yu solstice bath!)
    for yx, yy in ((29, 25), (32, 24)):
        c.rect(yx, yy, yx + 1, yy + 1, org[4])
        c.px(yx, yy, yel[5])

    # --- 5) Crisp Binary-Alpha Rising Steam Wisps (zero semi-transparency!) ---
    steam_wisps = [
        # Left steam curl rising near hot spout
        [(21, 14, whi[6]), (22, 13, whi[6]), (22, 12, cwh[5]), (21, 11, whi[6]),
         (21, 10, cwh[5]), (22, 9, whi[5]), (23, 8, cwh[4])],
        # Center-left S-curve steam plume
        [(31, 20, whi[6]), (32, 19, whi[6]), (32, 18, cwh[5]), (31, 17, whi[6]),
         (30, 16, cwh[5]), (31, 15, whi[6]), (32, 14, cwh[4]), (32, 13, whi[5])],
        # Right steam wisp rising above warm pool
        [(47, 18, whi[6]), (48, 17, cwh[5]), (48, 16, whi[6]), (47, 15, cwh[5]),
         (47, 14, whi[5]), (48, 13, cwh[4])],
    ]
    for wisp in steam_wisps:
        for wx, wy, wcol in wisp:
            c.px(wx, wy, wcol)

    # --- 6) Front Vertical Granite + Hinoki Bath Wall & Wooden Step-Up Bench (y=36..46) ---
    # Front stone curb fascia (y=36..42) with recessed warm cypress panels
    c.rect(3, 36, 60, 42, stn[2])
    c.hline(3, 60, 36, stn[3])
    for px0, px1 in ((6, 17), (46, 57)):
        c.rect(px0, 38, px1, 41, wod[2])
        c.rect(px0 + 1, 38, px1 - 1, 40, flw[3])

    # Front Hinoki Step-Up Bathing Bench (x=19..45, y=39..46)
    c.rect(19, 39, 45, 45, dwd[1])
    c.rect(20, 39, 44, 42, flw[4])  # 3/4 slatted wooden step top
    c.hline(20, 43, 39, ced[6])     # sunlit top plank edge
    c.hline(20, 44, 41, wod[3])     # slat groove between two step planks
    c.hline(20, 44, 42, flw[5])     # front edge of step
    # Bench legs & open shadow gap underneath (y=43..45)
    c.rect(20, 43, 44, 44, wod[2])
    c.rect(24, 44, 30, 45, asp[0])
    c.rect(34, 44, 40, 45, asp[0])

    return c


# ---------------------------------------------------------------------------
# 4. se-w02-snt-lock (3x3 = 48x48, Class A)
# 나무 자물쇠 열쇠 꽂힌 목욕탕 옷장
# Grid of warm-wood bathhouse locker cubbies fitted with classic carved wooden key tags.
# ---------------------------------------------------------------------------
def make_snt_lock() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dwd = R["darkwood"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    nav = R["navy"]
    blu = R["blue"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 44, 44, 46, asp[0])
    c.hline(5, 42, 47, asp[1])

    # --- 1) 3/4 Top Cabinet Roof Plane & Woven Bamboo Clothes Baskets on Top (y=2..11) ---
    c.rect(3, 5, 44, 44, dwd[1])
    # Deep 3/4 top hinoki cabinet deck (x=4..43, y=5..10)
    c.rect(4, 5, 43, 10, flw[4])
    c.hline(4, 42, 5, ced[6])       # sunlit top-left cabinet edge
    c.vline(4, 5, 10, ced[5])
    c.hline(4, 43, 10, flw[5])      # crisp front top cornice edge
    c.hline(4, 43, 11, dwd[0])      # cornice overhang shadow

    # Woven bamboo Datsui-kago clothes basket on Top-Left (x=7..19, y=2..8) holding folded indigo yukata
    c.rect(7, 3, 19, 8, dwd[2])
    c.rect(8, 4, 18, 8, cha[5])
    for bx in range(8, 19):
        for by in range(5, 8):
            c.px(bx, by, yel[4] if (bx + by) % 2 == 0 else cha[6])
    # Folded indigo & white yukata peeking inside left basket
    c.rect(9, 2, 17, 4, nav[2])
    c.hline(10, 16, 2, blu[4])
    c.hline(11, 15, 3, whi[6])

    # Second bamboo basket on Top-Right (x=28..40, y=3..8) holding folded crimson kimono & white towel
    c.rect(28, 3, 40, 8, dwd[2])
    for bx in range(29, 40):
        for by in range(5, 8):
            c.px(bx, by, cha[6] if (bx + by) % 2 == 0 else cha[4])
    c.rect(30, 3, 35, 4, red[3])
    c.hline(30, 34, 3, red[4])
    c.rect(35, 3, 38, 4, whi[6])

    # --- 2) Left/Right Outer Hinoki Stile Posts & Kick-Plinth Base (y=11..44) ---
    c.vline(4, 11, 42, ced[5])
    c.vline(5, 11, 41, flw[4])
    c.vline(42, 11, 41, flw[3])
    c.vline(43, 11, 42, wod[2])

    # --- 3) 4x3 Grid of 12 Edo Sento Wooden Cubby Lockers (x=6..41, y=12..40) ---
    # 4 columns: (6..13), (15..22), (24..31), (33..40) -> each 8px wide, 1px darkwood rail between
    # 3 rows:    (12..20), (22..30), (32..40)          -> each 9px tall, 1px darkwood shelf between
    col_ranges = [(6, 13), (15, 22), (24, 31), (33, 40)]
    row_ranges = [(12, 20), (22, 30), (32, 40)]

    for r_idx, (ry0, ry1) in enumerate(row_ranges):
        for c_idx, (cx0, cx1) in enumerate(col_ranges):
            # Make cubby (row=1, col=2) open/ajar showing folded blue yukata & towel inside!
            if r_idx == 1 and c_idx == 2:
                c.rect(cx0, ry0, cx1, ry1, dwd[0])
                c.hline(cx0, cx1, ry1, wod[3])       # visible interior cubby floor
                # Folded blue cotton yukata & white towel neatly tucked inside open locker
                c.rect(cx0 + 1, ry0 + 5, cx1 - 1, ry1 - 1, nav[2])
                c.hline(cx0 + 1, cx1 - 1, ry0 + 5, blu[4])
                c.rect(cx0 + 2, ry0 + 3, cx1 - 2, ry0 + 4, whi[6])
                continue

            # Warm hinoki wood cubby door panel with top-left bevel lighting
            door_base = flw[4] if (c_idx + r_idx) % 2 == 0 else ced[4]
            c.rect(cx0, ry0, cx1, ry1, door_base)
            c.hline(cx0, cx1 - 1, ry0, ced[6] if c_idx < 2 else ced[5])
            c.vline(cx0, ry0, ry1 - 1, flw[5] if c_idx < 2 else ced[5])
            c.hline(cx0, cx1, ry1, wod[2])
            c.vline(cx1, ry0, ry1, wod[2])

            # Subtle vertical woodgrain accent & top ventilation slit
            c.hline(cx0 + 2, cx1 - 2, ry0 + 1, dwd[2])

            # Iconic Edo wooden sliding paddle lock (ochiai-jo) & protruding carved Kifuda key tag!
            # Darkwood lock block on right half of door
            lx = cx1 - 3
            ly = ry0 + 3
            c.rect(lx, ly, lx + 2, ly + 3, dwd[2])
            c.px(lx, ly, wod[4])
            # Upright pale-boxwood carved key tag (kifuda 木札) slotted vertically into lock
            c.rect(lx + 1, ly - 1, lx + 1, ly + 2, yel[5])
            c.px(lx + 1, ly, kur[1])  # tiny branded kanji mark on key tag
            # Alternating crimson & indigo braided cord loop dangling below key tag
            cord_col = red[3] if (r_idx + c_idx) % 2 == 0 else blu[3]
            c.px(lx + 1, ly + 3, cord_col)
            c.px(lx, ly + 4, cord_col)

            # Small white painted porcelain/wood number plaque at top-left of door
            c.px(cx0 + 1, ry0 + 2, crm[5])

    # --- 4) Elevated Bottom Timber Apron & Corner Feet (y=41..44) ---
    c.hline(5, 42, 41, dwd[2])
    c.rect(4, 42, 43, 43, wod[2])
    for gap0, gap1 in ((9, 20), (27, 38)):
        c.rect(gap0, 43, gap1, 44, asp[0])

    return c


# ---------------------------------------------------------------------------
# 5. se-w02-snt-bar (3x2 = 48x32, Class A)
# 에도 이발소(카미유이도코) 의자·면도 세면대
# Traditional Edo barber station with wooden stool, copper wash basin, and razor box.
# ---------------------------------------------------------------------------
def make_snt_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dwd = R["darkwood"]
    kur = R["kuro"]
    aka = R["aka"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    stl = R["steel"]
    glas = R["glass"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadows under customer stool (left) and barber washstand chest (right)
    c.rect(3, 28, 19, 29, asp[0])
    c.hline(5, 17, 30, asp[1])
    c.rect(21, 28, 45, 29, asp[0])
    c.hline(23, 43, 30, asp[1])

    # --- 1) Left: Edo Customer Grooming Stool (Koshikake, x=3..19, y=10..29) ---
    # Low curved wooden backrest bar supported by twin rear spindles (x=4..17, y=10..15)
    c.rect(4, 10, 17, 12, dwd[1])
    c.hline(5, 16, 10, ced[5])
    c.hline(5, 16, 11, flw[4])
    c.vline(6, 12, 15, dwd[2])
    c.vline(15, 12, 15, dwd[1])

    # 3/4 Padded Indigo-Cloth & Rush Barber Stool Seat (x=4..18, y=15..20)
    c.rect(4, 15, 18, 20, dwd[1])
    # Wooden seat frame with plump indigo cotton seat pad
    c.rect(5, 15, 17, 18, nav[2])
    c.hline(5, 15, 15, blu[3])      # sunlit top-left cushion edge
    c.vline(5, 15, 17, nav[3])
    c.hline(6, 16, 17, nav[4])      # front cushion highlight
    # Brass upholstery tacks & warm wood seat apron (y=19..20)
    c.hline(5, 17, 19, flw[4])
    c.px(5, 19, cha[7])
    c.px(11, 19, cha[6])
    c.px(17, 19, cha[6])

    # Four sturdy splayed wooden legs & H-stretcher rails (y=21..28)
    # Rear legs (slightly shorter/darker in 3/4 depth)
    c.rect(5, 21, 6, 26, dwd[2])
    c.rect(16, 21, 17, 26, dwd[1])
    # Side & front horizontal stretcher rungs
    c.hline(6, 16, 24, wod[3])
    c.hline(6, 16, 25, dwd[1])
    # Front legs
    c.rect(4, 20, 6, 28, wod[2])
    c.vline(4, 20, 28, flw[4])
    c.rect(16, 20, 18, 28, dwd[1])
    c.vline(17, 20, 28, wod[3])

    # --- 2) Right: Edo Kamiyuidoko Barber Washstand & Grooming Chest (x=21..45, y=3..29) ---
    # Main cedar washstand cabinet body (x=22..44, y=10..28)
    c.rect(22, 10, 44, 28, dwd[1])
    # 3/4 Top wooden washstand deck (x=23..43, y=10..15)
    c.rect(23, 10, 43, 15, flw[4])
    c.hline(23, 42, 10, ced[6])
    c.vline(23, 10, 15, ced[5])
    c.hline(23, 43, 15, flw[5])     # front deck arris

    # Front drawers & open lower towel/bucket shelf (y=16..27)
    c.hline(23, 43, 16, dwd[0])
    # Two side-by-side upper barber drawers for combs, motoyui cord & binzuke hair wax
    for dx0, dx1 in ((24, 32), (34, 42)):
        c.rect(dx0, 17, dx1, 20, wod[3])
        c.hline(dx0, dx1, 17, flw[4])
        c.px((dx0 + dx1) // 2, 18, cha[7])  # brass drawer pull
        c.px((dx0 + dx1) // 2, 19, org[4])
    # Lower open shelf recess (x=24..42, y=22..26) storing ceramic hot-water ewer & folded towels
    c.rect(24, 22, 42, 26, dwd[0])
    c.hline(24, 42, 26, wod[3])
    # White ceramic shaving mugs & folded towels on lower shelf
    c.rect(26, 23, 29, 25, whi[6])
    c.hline(26, 29, 24, blu[3])
    c.rect(32, 24, 37, 25, crm[5])
    c.rect(39, 23, 41, 25, aka[5])  # small copper oil pot
    # Cabinet corner feet cutouts at y=28
    c.rect(26, 27, 40, 28, asp[0])
    c.rect(22, 26, 25, 28, wod[2])
    c.rect(41, 26, 44, 28, dwd[1])

    # Crisp white barber steaming towel draped on a peg on left side of stand (x=20..23, y=15..24)
    c.px(21, 15, cha[6])
    c.rect(20, 16, 22, 23, whi[6])
    c.vline(22, 16, 23, crm[4])
    c.hline(20, 22, 21, red[3])     # red barber stripe on hand towel
    c.px(20, 24, whi[5])
    c.px(22, 24, crm[4])

    # --- 3) Gleaming Hammered Copper Wash Basin (Kanadarai) on Left of Stand (x=23..33, y=7..14) ---
    # Outer hammered copper bowl & rolled rim in 3/4 ellipse
    c.ellipse(28.0, 11.2, 5.2, 3.3, dwd[1])
    c.ellipse(28.0, 10.8, 4.8, 2.9, aka[4])
    # Copper bowl front belly highlight
    c.hline(25, 31, 13, aka[5])
    c.hline(26, 29, 12, aka[6])
    # Rolled burnished copper rim
    c.ellipse(28.0, 10.2, 4.6, 2.3, cha[6])
    c.hline(25, 30, 8, aka[7])
    # Clear warm shaving water inside basin + white specular glint
    c.ellipse(28.0, 10.3, 3.5, 1.5, glas[4])
    c.hline(26, 29, 10, glas[5])
    c.px(26, 9, whi[6])
    c.px(27, 9, whi[6])

    # --- 4) Black-Lacquer Kamiyui Razor Box, Bronze Mirror & Straight Razor on Right (x=34..44, y=3..14) ---
    # Tiered black-urushi kamiyui-bako grooming caddy (x=35..43, y=8..14)
    c.rect(35, 8, 43, 14, kur[0])
    c.rect(36, 9, 42, 11, kur[3])   # 3/4 top tray
    c.hline(36, 41, 9, kur[4])
    c.rect(36, 12, 42, 13, kur[1])
    c.px(39, 12, cha[7])            # tiny gold clasp
    # Upright round bronze/silvered barber mirror mounted on rear of caddy (cx=39, cy=5.5)
    c.ellipse(39.0, 5.5, 3.2, 3.0, cha[5])
    c.ellipse(39.0, 5.5, 2.2, 2.0, glas[5])
    c.px(38, 4, whi[6])             # mirror reflection glint
    c.px(39, 5, whi[6])
    c.vline(39, 8, 9, cha[6])       # mirror neck stand

    # Japanese steel straight razor (kamisori) & boxwood comb laid out ready on cloth pad (x=33..37, y=12..14)
    c.line(33, 13, 35, 12, stl[6])  # gleaming steel razor blade
    c.px(36, 12, kur[1])            # wrapped black handle
    c.hline(34, 36, 14, yel[5])     # carved tsuge boxwood comb

    return c


# ---------------------------------------------------------------------------
# 6. se-w02-snt-bons (3x3 = 48x48, Class A)
# 소나무·단풍 분재 진열 에도 화원 계단 선반
# Three-tier outdoor nursery shelf packed with sculpted bonsai pines and red maples.
# ---------------------------------------------------------------------------
def make_snt_bons() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dwd = R["darkwood"]
    kur = R["kuro"]
    fol = R["foliage"]
    mid = R["midori"]
    mos = R["moss"]
    grn = R["green"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    pnk = R["pink"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    brk = R["brick"]
    kaw = R["kawara"]
    aka = R["aka"]
    cha = R["cha"]
    stl = R["steel"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath 3-tier nursery stand
    c.rect(2, 44, 45, 46, asp[0])
    c.hline(4, 43, 47, asp[1])

    # Helper to draw a glazed 3/4 bonsai pot with rim highlight & mossy soil
    def draw_pot(x0: int, y0: int, x1: int, y1: int, rim_c: RGBA, body_c: RGBA, shd_c: RGBA) -> None:
        c.rect(x0, y0, x1, y1, dwd[1])
        c.hline(x0, x1, y0, rim_c)
        c.hline(x0 + 1, x1 - 1, y0, mos[3])  # mossy bonsai soil top
        c.px(x0, y0, rim_c)
        c.px(x1, y0, body_c)
        if y1 - y0 >= 2:
            c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, body_c)
            c.px(x0 + 1, y0 + 1, rim_c)      # glazed left highlight
            c.vline(x1 - 1, y0 + 1, y1 - 1, shd_c)
        # Tiny bonsai pot corner feet at y1
        c.hline(x0 + 2, x1 - 2, y1, shd_c)
        c.px(x0 + 1, y1, body_c)
        c.px(x1 - 1, y1, shd_c)

    # --- 1) Rear Posts & Tier 1 (Top/Rear) Nursery Shelf (x=4..43, y=13..19) ---
    # Rear vertical support posts descending behind lower shelves
    for px0 in (5, 41):
        c.rect(px0, 14, px0 + 1, 43, dwd[2])
    # Tier 1 3/4 wooden plank shelf (y=13..17 top, y=18..19 front fascia)
    c.rect(4, 13, 43, 19, dwd[1])
    c.rect(5, 13, 42, 17, flw[4])
    c.hline(5, 41, 13, ced[6])
    c.hline(5, 42, 15, wod[3])      # two-plank slat seam
    c.hline(5, 42, 17, flw[5])
    c.hline(5, 42, 18, wod[3])

    # [Top-Left Bonsai]: Sculpted Windswept Black Pine (Kuromatsu) in Cobalt Pot (x=4..22, y=2..16)
    draw_pot(8, 12, 18, 16, blu[4], blu[3], nav[1])
    # Gnarled sweeping S-curved pine trunk & branches
    for tx, ty, tc in (
        (12, 12, wod[4]), (13, 12, wod[3]), (14, 12, dwd[2]),
        (12, 11, wod[5]), (13, 11, wod[3]), (11, 10, wod[4]), (12, 10, dwd[2]),
        (11, 9, wod[5]), (12, 9, wod[3]), (13, 8, wod[4]), (14, 8, dwd[2]),
        (9, 9, wod[3]), (8, 8, dwd[2]), (15, 9, wod[3]), (17, 9, dwd[2]),
        (13, 7, wod[4]), (12, 6, wod[3]),
    ):
        c.px(tx, ty, tc)
    # Organic irregular multi-lobed horizontal cloud pads (zero lollipop ovals!)
    draw_organic_foliage_cluster(
        c,
        [
            (7.5, 7.5, 3.2, 1.8),
            (12.5, 4.2, 4.2, 2.2),
            (16.0, 5.2, 3.0, 1.9),
            (18.2, 8.2, 3.3, 1.8),
        ],
        (fol[0], fol[1], fol[3], fol[5], fol[6]),
        tufts=[(4, 7), (9, 2), (14, 2), (21, 8), (11, 6)],
    )

    # [Top-Right Bonsai]: Vibrant Autumn Red Maple (Momiji) in Terracotta Pot (x=25..44, y=2..16)
    draw_pot(29, 12, 39, 16, brk[5], brk[3], brk[1])
    # Graceful forked maple trunk
    for tx, ty, tc in (
        (33, 12, ced[4]), (34, 12, wod[3]), (34, 11, ced[4]), (35, 11, dwd[2]),
        (33, 10, ced[5]), (34, 10, wod[3]), (32, 9, wod[3]), (31, 8, dwd[2]),
        (35, 9, ced[4]), (37, 8, wod[3]), (34, 7, wod[3]),
    ):
        c.px(tx, ty, tc)
    # Multi-lobed irregular crimson & scarlet autumn maple puffs
    draw_organic_foliage_cluster(
        c,
        [
            (29.5, 7.5, 3.4, 2.1),
            (33.5, 4.3, 3.8, 2.3),
            (37.8, 5.5, 3.4, 2.1),
            (40.2, 8.0, 2.8, 1.8),
        ],
        (mapl[0], mapl[2], red[2], mapl[4], org[4]),
        tufts=[(26, 7), (31, 2), (36, 2), (43, 8), (28, 9)],
    )

    # --- 2) Tier 2 (Middle) Nursery Shelf Advancing Forward (x=3..44, y=24..30) ---
    c.rect(3, 24, 44, 30, dwd[1])
    c.rect(4, 24, 43, 28, flw[4])
    c.hline(4, 42, 24, ced[6])
    c.hline(4, 43, 26, wod[3])
    c.hline(4, 43, 28, flw[5])
    c.hline(4, 43, 29, wod[3])

    # [Mid-Left Bonsai]: Cascading Emerald Shimpaku Juniper in Celadon Pot (x=4..17, y=16..27)
    draw_pot(7, 23, 15, 27, tel[4], tel[3], tel[1])
    for tx, ty, tc in (
        (11, 23, ced[5]), (12, 23, wod[3]), (10, 22, ced[5]), (11, 21, wod[3]),
        (12, 20, ced[4]), (8, 22, wod[3]),
    ):
        c.px(tx, ty, tc)
    draw_organic_foliage_cluster(
        c,
        [
            (7.0, 21.0, 2.8, 1.8),
            (10.8, 18.0, 3.4, 2.1),
            (14.5, 19.5, 2.7, 1.8),
        ],
        (grn[0], grn[1], grn[3], grn[4], grn[5]),
        tufts=[(4, 21), (9, 16), (17, 19)],
    )

    # [Mid-Center Bonsai]: Blooming Pink Satsuki Azalea / Ume Plum Bonsai in Cream Pot (x=19..30, y=16..27)
    draw_pot(20, 23, 28, 27, crm[5], crm[4], crm[1])
    for tx, ty, tc in ((24, 23, dwd[3]), (25, 23, dwd[1]), (23, 22, wod[3]), (24, 21, dwd[2]), (26, 21, dwd[2])):
        c.px(tx, ty, tc)
    draw_organic_foliage_cluster(
        c,
        [
            (21.2, 19.8, 2.8, 1.9),
            (24.5, 17.8, 3.2, 2.1),
            (27.8, 19.5, 2.6, 1.8),
        ],
        (pnk[0], mid[2], pnk[3], pnk[4], pnk[5]),
        tufts=[(18, 20), (23, 16), (30, 19)],
    )
    # Crisp white-and-crimson blossom centers scattered across multi-lobed canopy
    for bx, by, bc in ((21, 19, whi[6]), (24, 17, whi[6]), (26, 18, red[4]), (28, 19, whi[6]), (23, 19, red[3])):
        c.px(bx, by, bc)

    # [Mid-Right Bonsai]: Upright Five-Needle Pine (Goyomatsu) in Slate Pot (x=32..44, y=15..27)
    draw_pot(33, 23, 41, 27, kaw[5], kaw[3], kaw[1])
    for tx, ty, tc in (
        (37, 23, wod[4]), (38, 23, dwd[2]), (37, 22, wod[4]), (37, 21, wod[3]),
        (36, 20, wod[4]), (38, 19, dwd[2]),
    ):
        c.px(tx, ty, tc)
    draw_organic_foliage_cluster(
        c,
        [
            (34.2, 19.5, 2.8, 1.7),
            (37.5, 17.0, 3.3, 2.0),
            (40.8, 19.2, 2.8, 1.7),
        ],
        (fol[0], mid[1], mid[3], mos[4], mos[5]),
        tufts=[(32, 19), (37, 15), (43, 19)],
    )

    # --- 3) Tier 3 (Bottom/Front) Nursery Shelf & Sturdy Trestle Legs (x=2..45, y=35..44) ---
    c.rect(2, 35, 45, 41, dwd[1])
    c.rect(3, 35, 44, 39, flw[4])
    c.hline(3, 43, 35, ced[6])
    c.hline(3, 44, 37, wod[3])
    c.hline(3, 44, 39, flw[5])
    c.hline(3, 44, 40, wod[3])
    # Front wooden trestle legs at left (x=4..6), center (x=23..24), right (x=41..43)
    for lx0, lx1 in ((4, 6), (23, 24), (41, 43)):
        c.rect(lx0, 41, lx1, 44, wod[2])
        c.vline(lx0, 41, 44, flw[3])

    # [Bottom-Left]: Rock-Clinging Miniature Scarlet Maple & Moss Tray (Ishitsuki, x=4..16, y=28..38)
    draw_pot(5, 35, 15, 38, kaw[5], kaw[3], kaw[1])
    # Craggy grey garden rock + green moss cushion inside tray
    c.rect(8, 32, 12, 35, kaw[4])
    c.px(9, 32, kaw[6])
    c.hline(7, 13, 35, mos[3])
    draw_organic_foliage_cluster(
        c,
        [(7.5, 31.2, 2.6, 1.8), (11.5, 29.8, 3.0, 1.9), (14.0, 31.8, 2.3, 1.6)],
        (mapl[1], red[1], red[3], mapl[4], org[4]),
        tufts=[(5, 31), (11, 28)],
    )

    # [Bottom-Center]: Lush Multi-Lobed Nandina / Bamboo-Fern Seedling Pot with Red Berries (x=18..30, y=28..38)
    draw_pot(20, 34, 28, 38, cha[6], cha[4], cha[2])
    draw_organic_foliage_cluster(
        c,
        [(21.0, 31.8, 2.7, 1.9), (24.2, 29.8, 3.1, 2.1), (27.5, 31.5, 2.7, 1.8)],
        (fol[1], grn[1], grn[3], fol[5], grn[5]),
        tufts=[(18, 32), (24, 28), (30, 31)],
    )
    for rx, ry in ((22, 30), (25, 29), (26, 31)):
        c.px(rx, ry, red[4])

    # [Bottom-Right]: Long-Spouted Copper Bonsai Watering Can (Mizusashi) & Pruning Shears (x=31..43, y=31..38)
    # Slender diagonal copper spout reaching left (x=31..36, y=32..36)
    c.line(31, 32, 36, 36, aka[6])
    c.px(31, 32, cha[7])            # brass rose tip
    # Copper cylindrical watering body & loop handle (x=36..41, y=32..38)
    c.rect(36, 33, 40, 38, dwd[1])
    c.rect(37, 34, 39, 37, aka[5])
    c.vline(37, 34, 37, aka[6])
    c.hline(37, 39, 33, cha[7])
    c.vline(41, 34, 36, cha[6])     # side handle
    # Iron warabi-style bonsai shears lying beside can (x=41..43, y=36..38)
    c.px(42, 36, stl[5])
    c.px(42, 37, kur[1])
    c.px(43, 37, kur[1])

    return c


# ---------------------------------------------------------------------------
# 7. se-w02-snt-well (2x2 = 32x32, Class A)
# 화원 물뿌리개·옹기 물항아리·모종 화분
# Cluster of glazed garden watering jugs, bamboo ladle, and potted chrysanthemum seedlings.
# ---------------------------------------------------------------------------
def make_snt_well() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]
    soi = R["soil"]
    glas = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    fol = R["foliage"]
    grn = R["green"]
    yel = R["yellow"]
    org = R["orange"]
    pnk = R["pink"]
    whi = R["white"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadows unifying the 3-piece nursery cluster
    c.ellipse(10.5, 25.5, 7.8, 3.0, asp[0])
    c.ellipse(22.0, 26.5, 7.5, 3.0, asp[0])
    c.ellipse(9.5, 28.0, 5.5, 2.0, asp[0])

    # --- 1) Rear-Left: Plump Dark-Glazed Stoneware Water Jar (Mizugame, x=2..18, y=4..25) ---
    for y in range(7, 25):
        # Swelling traditional stoneware belly profile
        t = (y - 7) / 17.0
        half_w = 5.2 + 2.5 * math.sin(t * math.pi * 0.92)
        lx = int(round(10.0 - half_w))
        rx = int(round(10.0 + half_w))
        for x in range(lx, rx + 1):
            nx = (x - 10.0) / max(half_w, 1.0)
            if x == lx or x == rx or y == 24:
                col = dwd[0]
            elif y <= 12 and ((x * 3 + y) % 4 != 0):
                # Rich amber-ochre ash drip glaze around upper shoulder
                col = cha[6] if nx < -0.2 else (cha[4] if nx < 0.35 else cha[2])
            else:
                # Glossy dark umber stoneware body with top-left specular sheen
                if nx < -0.45 and 10 <= y <= 18:
                    col = cha[5]
                elif nx < 0.0:
                    col = cha[3]
                elif nx < 0.45:
                    col = cha[2]
                else:
                    col = cha[0]
            c.px(x, y, col)

    # Wide rolled 3/4 stoneware mouth rim & cool brimming water (cx=10.0, cy=7.2)
    c.ellipse(10.0, 7.4, 6.2, 3.0, cha[1])
    c.ellipse(10.0, 7.1, 5.6, 2.5, cha[5])
    c.hline(6, 13, 5, cha[6])
    c.hline(7, 11, 5, cha[7])       # sunlit glazed rim gleam
    # Clear blue water filling the jar mouth
    c.ellipse(10.0, 7.3, 4.4, 1.7, glas[3])
    c.hline(7, 12, 7, glas[5])
    c.px(8, 6, whi[6])              # crisp water ripple glint
    c.px(9, 7, glas[6])

    # Long-handled Bamboo Water Ladle (Hishaku) resting diagonally across jar rim (x=4..19, y=3..9)
    # Bamboo cup dipping at left-center of mouth (x=6..9, y=5..8)
    c.rect(6, 5, 9, 8, cha[3])
    c.rect(7, 5, 8, 7, yel[4])
    c.px(7, 6, glas[5])             # water inside bamboo scoop
    # Slender bamboo handle extending up-right past rim (x=10..19, y=3..6)
    c.line(10, 6, 19, 3, yel[5])
    c.line(10, 7, 19, 4, cha[5])

    # --- 2) Right: Cluster of Potted Chrysanthemum (Kiku) Seedlings (x=15..30, y=10..29) ---
    # Pot A (Rear-Right, x=19..29, y=10..24): Golden-yellow & orange Edo Chrysanthemums in blue pot
    c.rect(21, 19, 28, 24, nav[0])
    c.hline(20, 29, 19, blu[4])
    c.rect(22, 20, 27, 23, blu[3])
    c.vline(22, 20, 23, blu[5])
    c.hline(22, 27, 19, soi[1])
    # Organic multi-lobed serrated green chrysanthemum foliage
    draw_organic_foliage_cluster(
        c,
        [(21.2, 16.5, 2.7, 2.0), (24.8, 14.5, 3.2, 2.3), (27.8, 16.5, 2.6, 1.9)],
        (fol[0], fol[1], fol[3], grn[4], fol[5]),
        tufts=[(18, 16), (24, 12), (30, 16)],
    )
    # Ruffled golden-yellow chrysanthemum blossom clusters (irregular multi-petal puffs)
    for bx, by, bc in (
        (21, 14, org[4]), (22, 13, yel[5]), (22, 14, yel[4]), (20, 15, yel[5]),
        (25, 12, yel[5]), (26, 12, org[5]), (25, 13, org[4]), (24, 13, yel[5]),
        (27, 14, yel[5]), (28, 14, org[4]), (28, 15, yel[4]),
    ):
        c.px(bx, by, bc)

    # Pot B (Front-Right, x=15..25, y=17..29): Pink & White Chrysanthemum seedlings in terracotta pot
    c.rect(17, 24, 24, 29, dwd[1])
    c.hline(16, 25, 24, brk[5])
    c.rect(18, 25, 23, 28, brk[3])
    c.vline(18, 25, 28, brk[5])
    c.hline(18, 23, 24, soi[1])
    draw_organic_foliage_cluster(
        c,
        [(17.5, 22.0, 2.5, 1.8), (20.8, 20.2, 3.0, 2.1), (23.8, 22.0, 2.5, 1.8)],
        (fol[0], grn[1], grn[3], fol[4], grn[5]),
        tufts=[(15, 22), (20, 18), (26, 22)],
    )
    for bx, by, bc in (
        (17, 20, pnk[4]), (18, 19, pnk[5]), (18, 20, pnk[3]),
        (21, 18, whi[6]), (22, 18, pnk[5]), (21, 19, pnk[4]),
        (23, 20, whi[6]), (24, 20, pnk[4]),
    ):
        c.px(bx, by, bc)

    # --- 3) Front-Left: Copper & Tin Garden Watering Pitcher (Jouro, x=2..14, y=18..29) ---
    # Long angled watering spout & perforated brass rose nozzle on left (x=2..7, y=19..24)
    c.line(3, 20, 7, 24, aka[5])
    c.line(3, 21, 7, 25, aka[3])
    # Flared brass sprinkler rose head at (2..3, 19..21)
    c.rect(2, 19, 3, 21, cha[6])
    c.px(2, 19, cha[7])
    c.px(2, 20, yel[5])
    # Plump cylindrical copper watering can body (x=7..13, y=21..28)
    c.rect(7, 21, 13, 28, dwd[1])
    c.rect(8, 22, 12, 27, aka[4])
    c.vline(8, 22, 27, aka[6])      # sunlit copper gleam
    c.vline(9, 22, 27, aka[5])
    # 3/4 Top opening & arched top carrying handle (y=18..21)
    c.hline(8, 12, 21, cha[6])
    c.hline(9, 11, 21, glas[4])
    c.hline(8, 12, 18, stl[5])      # arched top loop handle
    c.px(8, 19, stl[4])
    c.px(12, 19, stl[3])
    c.vline(14, 22, 26, aka[5])     # rear pouring grip handle

    return c


# ---------------------------------------------------------------------------
# 8. se-w02-snt-bird (2x3 = 32x48, Class A)
# 대나무 새장 매단 풍류 쉼터 기둥
# Tall carved garden post suspending a finely crafted bamboo songbird cage.
# ---------------------------------------------------------------------------
def make_snt_bird() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dwd = R["darkwood"]
    kur = R["kuro"]
    stn = R["stone"]
    con = R["concrete"]
    kaw = R["kawara"]
    mos = R["moss"]
    mid = R["midori"]
    grn = R["green"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    blu = R["blue"]
    whi = R["white"]
    crm = R["cream"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow under carved granite post plinth + subtle ambient drop shadow under hanging cage
    c.rect(4, 44, 19, 46, asp[0])
    c.hline(6, 17, 47, asp[1])
    c.ellipse(22.5, 44.5, 4.5, 1.5, asp[1])

    # --- 1) Carved Granite Foundation Plinth Block & Moss Tufts at Base (x=5..18, y=36..45) ---
    c.rect(5, 36, 18, 45, stn[0])
    # 3/4 Top beveled granite plinth surface (y=36..39)
    c.rect(6, 36, 17, 39, stn[5])
    c.hline(6, 16, 36, con[6])
    c.hline(6, 17, 39, stn[6])
    # Chiseled front granite block face (y=40..44)
    c.rect(6, 40, 17, 44, stn[3])
    c.vline(6, 40, 44, stn[4])
    c.vline(17, 40, 44, stn[2])
    # Organic emerald moss tufts clinging to stone base & smallglazed birdseed jar on right
    for mx, my, mc in ((6, 43, mos[3]), (7, 44, mos[2]), (8, 44, mos[4]), (15, 39, mos[3])):
        c.px(mx, my, mc)
    # Small glazed ceramic birdseed jar tucked beside plinth (x=16..20, y=40..45)
    c.rect(16, 41, 20, 45, dwd[1])
    c.rect(17, 42, 19, 44, cha[5])
    c.px(17, 42, cha[7])
    c.hline(17, 19, 40, yel[4])     # wooden cork stopper

    # --- 2) Tall Carved Cedar Post, Roofed Finial Cap & Hanging Arm (x=7..27, y=2..38) ---
    # Iron collar shoe fastening post into granite plinth (x=8..14, y=35..38)
    c.rect(8, 35, 14, 38, kur[0])
    c.rect(9, 35, 13, 37, stl[3])
    c.px(9, 36, cha[7])
    c.px(13, 36, cha[6])

    # Vertical 3/4 carved hinoki/cedar square post (x=9..13, y=5..35)
    c.rect(9, 5, 13, 35, dwd[1])
    c.vline(9, 5, 34, ced[5])       # sunlit left timber arris
    c.vline(10, 5, 34, flw[4])      # lit left face
    c.vline(11, 5, 34, wod[4])      # front center grain
    c.vline(12, 5, 34, wod[3])      # shaded right face
    # Decorative carved wood rings along shaft
    for ry in (15, 26):
        c.hline(9, 13, ry, dwd[2])
        c.hline(9, 12, ry + 1, ced[5])

    # Miniature copper-and-kawara hipped pyramid weather cap atop post (x=7..15, y=1..6)
    c.px(11, 1, cha[7])             # brass giboshi finial tip
    c.hline(10, 12, 2, cha[6])
    c.hline(9, 13, 3, kaw[4])
    c.hline(8, 14, 4, kaw[3])
    c.hline(7, 15, 5, kaw[2])
    c.hline(8, 12, 4, kaw[6])       # sunlit left roof slope

    # Horizontal mortised cross-arm & curved knee brace extending right (x=7..27, y=7..15)
    c.rect(7, 7, 27, 9, dwd[1])
    c.hline(7, 26, 7, ced[6])       # 3/4 top edge of arm
    c.hline(7, 26, 8, flw[4])
    # Upward-curled cloud-carved beam tip at x=26..27
    c.px(27, 6, ced[5])
    c.px(27, 7, flw[4])
    # Diagonal wooden knee-brace from (14, 14) to (19, 9)
    c.line(14, 14, 19, 9, flw[4])
    c.line(14, 15, 20, 9, wod[2])

    # Wrought-iron S-hook & brass swivel suspending the cage at x=22, y=9..12
    c.vline(22, 9, 11, stl[4])
    c.px(22, 12, cha[7])

    # --- 3) Finely Crafted Edo Split-Bamboo Songbird Cage (Torikago, x=15..29, y=12..31) ---
    # Delicate hipped/domed bamboo-lattice cage roof (x=16..28, y=13..16)
    c.hline(20, 24, 13, cha[7])
    c.hline(18, 26, 14, yel[5])
    c.hline(17, 27, 15, cha[6])
    c.hline(16, 28, 16, dwd[2])
    for rx in (19, 22, 25):
        c.px(rx, 15, yel[4])

    # Fine vertical split-bamboo cage body (x=16..28, y=17..27) with dark interior depth
    c.rect(16, 17, 28, 27, dwd[0])
    # Rear cage silhouette hints & horizontal bamboo binding rail at mid-height (y=21)
    c.hline(17, 27, 21, cha[4])

    # Wooden perch bar inside cage (x=18..26, y=23)
    c.hline(18, 26, 23, ced[5])

    # Charming Japanese Uguisu / Mejiro green songbird perched inside (x=20..24, y=19..23)!
    bird_px = [
        (21, 19, mid[6]), (22, 19, grn[4]),              # olive-green head
        (21, 20, whi[6]), (22, 20, mid[5]),              # white eye-ring!
        (20, 20, org[5]),                                 # tiny beak facing left
        (21, 21, crm[5]), (22, 21, mid[5]), (23, 21, grn[3]),  # plump breast & wing
        (22, 22, crm[4]), (23, 22, mid[4]), (24, 22, mid[3]),  # tail feather
        (25, 23, mid[2]),
    ]
    for bx, by, bc in bird_px:
        c.px(bx, by, bc)

    # Miniature blue-and-white Arita porcelain water & millet cups clipped inside lower cage (y=25..26)
    c.rect(18, 25, 19, 26, whi[6])
    c.px(18, 26, blu[4])
    c.rect(25, 25, 26, 26, whi[6])
    c.px(26, 26, blu[4])

    # Foreground golden split-bamboo bars (x=16, 18, 20, 22, 24, 26, 28) — thin crisp 1px bars
    # leaving bird head/eye clearly readable between bars!
    for bx in (16, 18, 20, 23, 25, 28):
        bar_col = yel[5] if bx <= 20 else (cha[6] if bx <= 25 else cha[4])
        for by in range(17, 28):
            # Let the songbird gleam behind thin bars while keeping front bars believable
            if (bx, by) == (20, 20):
                continue
            c.px(bx, by, bar_col)

    # Glossy black-and-vermilion lacquered bottom tray & dangling crimson silk tassel (x=15..29, y=28..34)
    c.rect(15, 28, 29, 30, kur[0])
    c.hline(16, 28, 28, red[3])     # vermilion urushi tray rim
    c.hline(16, 28, 29, kur[2])
    c.px(16, 29, cha[7])            # tiny gold maki-e corner dot
    c.px(22, 29, cha[6])
    c.px(28, 29, cha[5])
    # Dangling crimson ornamental knot below cage center (x=22, y=31..33)
    c.px(22, 31, cha[7])
    c.px(22, 32, red[4])
    c.px(22, 33, red[3])

    return c


# ---------------------------------------------------------------------------
# 9. se-w02-snt-bell (3x2 = 48x32, Class A)
# 유리 풍경(후린) 주렁주렁 매단 여름 노점
# Timber summer street rack hung with shimmering colorful glass wind chimes and strips.
# ---------------------------------------------------------------------------
def make_snt_bell() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    glas = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    red = R["red"]
    pnk = R["pink"]
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath street wind-chime stall
    c.rect(3, 28, 44, 30, asp[0])
    c.hline(6, 41, 31, asp[1])

    # --- 1) 3/4 Slatted Cedar & Bamboo Summer Street Stall Frame (x=3..44, y=1..29) ---
    # Trestle shoe bases at left (x=3..9) & right (x=38..44)
    for sx0 in (3, 38):
        c.rect(sx0, 26, sx0 + 6, 29, dwd[1])
        c.hline(sx0 + 1, sx0 + 5, 26, flw[4])
        c.hline(sx0 + 1, sx0 + 5, 27, wod[3])

    # Twin upright cedar posts (x=5..7 and x=40..42, y=5..28)
    c.rect(5, 5, 7, 28, dwd[1])
    c.vline(5, 5, 27, ced[5])
    c.vline(6, 5, 27, flw[4])
    c.rect(40, 5, 42, 28, dwd[1])
    c.vline(40, 5, 27, flw[3])
    c.vline(41, 5, 27, wod[3])

    # Slanted 3/4 bamboo-and-shingle eave canopy across top (x=2..45, y=1..6)
    c.rect(2, 1, 45, 6, dwd[1])
    c.rect(3, 2, 44, 5, flw[3])
    c.hline(3, 43, 2, ced[6])       # sunlit upper roof ridge
    for rx in range(5, 44, 3):
        c.vline(rx, 2, 5, yel[4] if rx % 6 == 5 else wod[3])  # golden bamboo rafters
    c.hline(2, 45, 5, cha[6])       # front bamboo drip pole
    c.hline(4, 43, 6, dwd[0])

    # Small red-and-white vertical wooden vendor sign tag on left post ("風鈴", x=3..6, y=8..16)
    c.rect(3, 8, 5, 16, dwd[1])
    c.rect(4, 9, 5, 15, whi[6])
    c.px(4, 10, red[3])
    c.px(4, 12, nav[2])
    c.px(4, 14, nav[2])

    # --- 2) Lower Display Shelf Draped with Indigo Summer Wave Cloth (x=8..39, y=22..28) ---
    c.rect(8, 22, 39, 28, dwd[1])
    # 3/4 Top display plank (y=22..24)
    c.rect(8, 22, 39, 24, flw[4])
    c.hline(8, 39, 22, ced[5])
    # Indigo-dyed front cloth apron (y=25..27) with crisp white Edo Seigaiha wave arcs
    c.rect(8, 25, 39, 27, nav[2])
    c.hline(8, 39, 25, blu[3])
    for wx in range(10, 38, 4):
        c.px(wx, 26, whi[6])
        c.px(wx + 1, 26, cwh[5])
        c.px(wx + 2, 27, blu[4])

    # Small paulownia gift boxes & spare wrapped chimes resting on lower counter (y=20..23)
    c.rect(10, 21, 15, 23, ced[6])
    c.hline(10, 15, 22, red[3])     # red ribbon tie on gift box
    c.rect(32, 21, 37, 23, yel[5])
    c.hline(32, 37, 22, blu[3])
    # Two boxed glass chimes displayed on center counter
    c.rect(20, 21, 22, 23, glas[5])
    c.px(20, 21, whi[6])
    c.rect(25, 21, 27, 23, red[4])
    c.px(25, 21, whi[6])

    # --- 3) Two Horizontal Bamboo Hanging Poles & Shimmering Edo Furin Wind Chimes ---
    # Upper bamboo hanging pole at y=7; staggered rear/mid bamboo pole at y=12
    c.hline(8, 39, 7, yel[5])
    c.hline(8, 39, 13, cha[5])

    def draw_furin(cx: int, bell_y: int, glass_cols: tuple[RGBA, RGBA, RGBA], strip_col: RGBA, mark_col: RGBA, sway: int) -> None:
        dark_g, mid_g, lit_g = glass_cols
        # Hanging thread from bar
        c.px(cx, bell_y - 1, whi[5])
        # Blown-glass round Edo Furin dome (5x4 px: cx-2..cx+2, bell_y..bell_y+3)
        c.hline(cx - 1, cx + 1, bell_y, mid_g)
        c.rect(cx - 2, bell_y + 1, cx + 2, bell_y + 2, mid_g)
        c.hline(cx - 2, cx + 2, bell_y + 3, dark_g)
        # Top-left blown-glass specular highlight & hand-painted motif inside glass
        c.px(cx - 1, bell_y, whi[6])
        c.px(cx - 2, bell_y + 1, lit_g)
        c.px(cx - 1, bell_y + 1, whi[6])
        c.px(cx + 1, bell_y + 2, mark_col)
        c.px(cx + 2, bell_y + 2, dark_g)
        # Clapper string & swaying paper Tanzaku wish-strip fluttering in summer breeze
        c.px(cx, bell_y + 4, crm[4])
        sx = cx + sway
        for dy in range(5, 10):
            tx = sx if dy >= 7 else cx
            c.px(tx, bell_y + dy, strip_col)
            if dy in (6, 8):
                c.px(tx + 1, bell_y + dy, mark_col if dy == 7 else strip_col)
            else:
                c.px(tx + 1, bell_y + dy, crm[5])
        c.px(sx, bell_y + 7, mark_col)

    # Upper front row: 5 vivid blown-glass Edo wind chimes (y=8)
    draw_furin(11, 8, (glas[3], glas[5], glas[6]), whi[6], red[4], 1)     # Ice-blue glass + red goldfish motif
    draw_furin(17, 8, (red[2], red[4], red[5]), pnk[5], red[3], 1)        # Crimson goldfish glass
    draw_furin(23, 8, (tel[2], tel[4], tel[5]), whi[6], tel[3], 1)        # Emerald jade glass
    draw_furin(29, 8, (blu[2], blu[4], blu[5]), cwh[5], nav[3], 1)        # Cobalt morning-glory glass
    draw_furin(35, 8, (pnk[2], pnk[4], org[5]), whi[6], org[4], 1)        # Sakura-amber glass

    # Lower staggered row: 4 smaller background chimes hanging from y=14 (short strips to y=20)
    for bcx, g1, g2, sc in (
        (14, blu[4], blu[5], whi[6]),
        (20, glas[4], glas[6], pnk[5]),
        (26, org[3], org[5], whi[6]),
        (32, tel[3], tel[5], cwh[5]),
    ):
        c.rect(bcx - 1, 14, bcx + 1, 16, g1)
        c.px(bcx - 1, 14, whi[6])
        c.px(bcx, 15, g2)
        c.vline(bcx, 17, 19, sc)

    return c


# ---------------------------------------------------------------------------
# 10. se-w02-snt-tile (3x2 = 48x32, Class C, decal: true)
# 목욕탕 물 빠지는 화강암 석판 바닥(바닥)
# Walkable damp pale-grey bathhouse granite floor tiles with neat drainage grooves.
# ---------------------------------------------------------------------------
def make_snt_tile() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    cwh = R["coolwhite"]
    glas = R["glass"]

    # Walkable Class C ground decal: calm, cohesive mid-pale grey granite lightness
    # so characters standing on top keep crisp figure-ground readability!
    # Stepped natural dressed-stone perimeter (transparent corner nicks at outer 1px)
    for y in range(1, 31):
        for x in range(1, 47):
            # Organic stepped ashlar corner cutouts so decal sits naturally on bathhouse floors
            if (x == 1 and y in (1, 2, 29, 30)) or (x == 2 and y in (1, 30)):
                continue
            if (x == 46 and y in (1, 2, 29, 30)) or (x == 45 and y in (1, 30)):
                continue
            if y in (1, 30) and (x % 15 == 0):
                continue

            # Ashlar dressed Mikage granite slab grid:
            # Rows: y=1..10, y=11..20, drainage trough y=21..23, front apron y=24..30
            if 21 <= y <= 23:
                # Recessed horizontal bathhouse water-drainage channel (mizo)
                if y == 21:
                    col = pav[2]
                elif y == 22:
                    col = glas[3] if (x % 5 in (1, 2)) else pav[3]
                else:
                    col = stn[4]
                c.px(x, y, col)
                continue

            row_id = 0 if y <= 10 else (1 if y <= 20 else 2)
            x_shift = 7 if row_id == 1 else 0
            gx = x + x_shift
            is_v_joint = (gx % 15 == 0)
            is_h_joint = (y in (10, 20))

            if x == 1 or y == 1:
                col = stn[5]
            elif x == 46 or y == 30:
                col = pav[3]
            elif is_h_joint or is_v_joint:
                # Neat mortar/stone joint seam
                col = pav[3]
            elif y in (11, 24) or (gx % 15 == 1):
                # Subtle top-left dressed slab bevel highlight
                col = con[5] if (x + y) % 3 != 0 else stn[5]
            else:
                # Dressed granite slab interior with shallow parallel non-slip runoff grooves
                if y % 3 == 0:
                    col = stn[3]
                else:
                    speck = (x * 7 + y * 11) % 9
                    if speck == 0:
                        col = con[5]
                    elif speck in (1, 2):
                        col = pav[4]
                    else:
                        col = stn[4]
            c.px(x, y, col)

    # Subtle damp bathwater sheen patches across left-center & right slabs (calm low-contrast wet film)
    damp_zones = [
        (8, 5, 17, 8),
        (29, 13, 39, 18),
        (13, 25, 22, 28),
    ]
    for x0, y0, x1, y1 in damp_zones:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if c.get_alpha(x, y) == 255 and y not in (10, 20):
                    if (x + y) % 4 == 0:
                        c.px(x, y, cwh[4])
                    else:
                        c.px(x, y, glas[4] if (x + y) % 5 == 0 else cwh[3])

    # Recessed carved stone/iron drainage grate set flush into center of mizo channel (x=20..28, y=20..24)
    c.rect(20, 20, 28, 24, pav[2])
    c.frame(20, 20, 28, 24, stn[3])
    for gx in range(21, 28):
        if gx % 2 == 1:
            c.vline(gx, 21, 23, pav[1])     # drainage grate slot
        else:
            c.vline(gx, 21, 23, stn[4])     # stone grate bar

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w02-snt-desk", 3, 3, "Class A", make_snt_desk),
    ("se-w02-snt-mural", 4, 3, "Class A", make_snt_mural),
    ("se-w02-snt-bath", 4, 3, "Class A", make_snt_bath),
    ("se-w02-snt-lock", 3, 3, "Class A", make_snt_lock),
    ("se-w02-snt-bar", 3, 2, "Class A", make_snt_bar),
    ("se-w02-snt-bons", 3, 3, "Class A", make_snt_bons),
    ("se-w02-snt-well", 2, 2, "Class A", make_snt_well),
    ("se-w02-snt-bird", 2, 3, "Class A", make_snt_bird),
    ("se-w02-snt-bell", 3, 2, "Class A", make_snt_bell),
    ("se-w02-snt-tile", 3, 2, "Class C (decal)", make_snt_tile),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se02_jokamachi_inn_market - Batch se02_b10 Edo Sento Bathhouse, Barber & Bonsai Nursery (4x QA + 1x | sengoku-edo.json)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 28, 38, 255),
            outline=(76, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 54, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(108, 96, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 40, 54, 255),
            outline=(104, 94, 118, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
