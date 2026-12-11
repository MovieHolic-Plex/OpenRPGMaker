#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu02_b05.

World: murim_wuxia / Wave: mu02_inn_teahouse_market / Batch: mu02_b05
Title: 한의원·약방·영약 창고·탕약실 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic East Asian wuxia RPG top-down (distinct top plane + front face, top-left directional light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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


# ---------------------------------------------------------------------------
# 1. mu-w02-med-cab — 64x48px (4x3, Class A)
# 백자관(100칸 약재 서랍장) 대형 약장 — Iconic towering dark wood Chinese
# medicine cabinet with dozens of brass-ringed drawers.
# ---------------------------------------------------------------------------
def make_med_cab() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    ced = R["cedar"]
    org = R["orange"]
    crm = R["cream"]
    kin = R["kinari"]
    red = R["red"]
    tel = R["teal"]
    mid = R["midori"]
    kur = R["kuro"]

    # Ground contact shadow
    c.hline(3, 60, 46, kur[0])
    c.hline(5, 58, 47, kur[0])
    c.rect(4, 44, 59, 45, kur[1])

    # --- 3/4 Top Cabinet Roof Plane (y=4..10, x=2..61) ---
    # Overhanging walnut cornice & visible top horizontal surface
    c.rect(2, 4, 61, 10, dwd[0])
    c.px(2, 4, None)
    c.px(61, 4, None)
    # Top surface planks (y=5..8) lit from top-left
    c.rect(3, 5, 60, 8, wod[3])
    c.hline(3, 60, 5, wod[5])
    c.hline(4, 34, 6, wod[4])
    c.hline(3, 59, 7, wod[3])
    c.hline(3, 60, 8, wod[4])  # front top chamfer highlight
    # Subtle wood plank seam on top plane
    c.hline(4, 59, 6, wod[2])
    c.hline(5, 28, 6, wod[4])
    # Cornice front molding edge (y=9..10)
    c.hline(2, 61, 9, cha[3])
    c.hline(3, 30, 9, cha[4])
    c.hline(2, 61, 10, dwd[1])
    # Brass corner caps on cornice
    for bx in (3, 59):
        c.rect(bx, 9, bx + 1, 10, org[4])
        c.px(bx, 9, org[5])

    # --- Small Apothecary Items Perched on Top Plane (enhances 3/4 depth) ---
    # 1) Left: Celadon ginger jar (x=8..13, y=1..7)
    c.rect(8, 2, 13, 7, tel[0])
    c.px(8, 2, None)
    c.px(13, 2, None)
    c.rect(9, 3, 12, 6, tel[3])
    c.px(9, 3, tel[5])
    c.px(10, 3, tel[4])
    c.px(9, 4, tel[4])
    c.px(12, 5, tel[1])
    c.px(12, 6, tel[1])
    c.rect(9, 1, 12, 2, red[1])  # crimson cloth seal lid
    c.hline(10, 11, 1, red[3])
    c.px(10, 5, crm[5])  # tiny label

    # 2) Center-left: Stack of paper-wrapped bulk herb bundles (x=21..31, y=2..7)
    for bx0, by0 in ((21, 3), (26, 4)):
        c.rect(bx0, by0, bx0 + 5, 7, wod[1])
        c.rect(bx0 + 1, by0 + 1, bx0 + 4, 6, kin[4])
        c.hline(bx0 + 1, bx0 + 4, by0 + 1, crm[6])
        c.vline(bx0 + 2, by0 + 1, 6, red[3])  # red hemp string
        c.hline(bx0 + 1, bx0 + 4, by0 + 2, red[2])
        c.px(bx0 + 2, by0 + 2, red[4])

    # 3) Right: Polished amber gourd & lacquered pill box (x=45..55, y=1..7)
    c.rect(45, 4, 50, 7, dwd[0])
    c.rect(46, 4, 49, 6, red[2])
    c.hline(46, 49, 4, red[4])
    c.px(47, 5, org[4])
    # Small gourd beside box (x=52..56, y=1..7)
    c.rect(52, 4, 56, 7, cha[1])
    c.rect(53, 4, 55, 6, org[3])
    c.px(53, 4, org[5])
    c.rect(53, 2, 55, 3, org[4])
    c.px(54, 1, red[3])

    # --- Main Cabinet Frame (x=3..60, y=11..43) ---
    c.rect(3, 11, 60, 43, dwd[0])
    # Left & Right outer structural stiles (x=4..5 and x=58..59)
    c.vline(4, 11, 43, wod[3])
    c.vline(5, 11, 43, dwd[2])
    c.vline(58, 11, 43, dwd[2])
    c.vline(59, 11, 43, dwd[1])
    # Central vertical dividing stile (x=31..32) for classic twin-bay 백자관 structure
    c.vline(31, 11, 37, wod[2])
    c.vline(32, 11, 37, dwd[1])

    # Brass corner reinforcement L-brackets on main frame
    for bx, by in ((4, 12), (58, 12), (4, 36), (58, 36)):
        c.rect(bx, by, bx + 1, by + 1, org[3])
        c.px(bx, by, org[5])

    # --- 100-Drawer Apothecary Grid (백자관: 8 columns x 5 rows = 40 crisp drawers) ---
    # Left bay: 4 cols at x = 6, 12, 18, 24 (each 5px wide: x..x+4, 1px rail gap)
    # Right bay: 4 cols at x = 34, 40, 46, 52 (each 5px wide: x..x+4, 1px rail gap)
    # Rows: 5 rows at y = 12, 17, 22, 27, 32 (each 4px tall: y..y+3, 1px divider rail)
    col_xs = [6, 12, 18, 24, 34, 40, 46, 52]
    row_ys = [12, 17, 22, 27, 32]

    # Fill interior grid rails with rich dark walnut
    c.rect(6, 11, 30, 36, dwd[1])
    c.rect(33, 11, 57, 36, dwd[1])

    for r_idx, dy in enumerate(row_ys):
        # Horizontal rail highlight just above each row
        c.hline(6, 30, dy - 1, dwd[2])
        c.hline(33, 57, dy - 1, dwd[2])
        for c_idx, dx in enumerate(col_xs):
            # Subtle wood variation across drawers so cabinet feels alive & handcrafted
            is_upper_left = (r_idx + c_idx) % 3 == 0
            is_slightly_open = (r_idx == 2 and c_idx == 2) or (r_idx == 3 and c_idx == 5)
            face_hi = cha[4] if is_upper_left else wod[4]
            face_mid = cha[3] if is_upper_left else wod[3]
            face_lo = dwd[3] if is_upper_left else wod[2]

            # 5x4 drawer face
            c.rect(dx, dy, dx + 4, dy + 3, face_mid)
            c.hline(dx, dx + 3, dy, face_hi)
            c.vline(dx, dy, dy + 2, face_hi)
            c.hline(dx + 1, dx + 4, dy + 3, face_lo)
            c.vline(dx + 4, dy + 1, dy + 3, dwd[2])

            if is_slightly_open:
                # Slightly pulled-out drawer showing 3/4 top herb glimpse & drop shadow!
                c.hline(dx, dx + 4, dy, mid[4])
                c.px(dx + 1, dy, red[3])
                c.hline(dx, dx + 4, dy + 1, cha[5])
                c.hline(dx, dx + 4, dy + 4, dwd[0])

            # Tiny white xuan-paper medicine name label (백자관 약재명 표찰)
            c.px(dx + 1, dy + 1, crm[6])
            c.px(dx + 3, dy + 1, crm[5])

            # Gleaming brass ring pull in lower-center of drawer
            c.px(dx + 2, dy + 2, org[5])
            c.px(dx + 2, dy + 3, org[3])

    # Mid-waist molding rail separating drawers from lower bulk-herb cupboards (y=37)
    c.hline(4, 59, 37, wod[4])
    c.hline(32, 59, 37, wod[3])

    # --- Lower Bulk-Herb Sliding/Hinged Cupboards (y=38..42, 4 panels) ---
    cup_xs = [(6, 17), (19, 30), (33, 44), (46, 57)]
    for idx_p, (px0, px1) in enumerate(cup_xs):
        c.rect(px0, 38, px1, 42, dwd[2])
        c.frame(px0, 38, px1, 42, wod[3] if idx_p < 2 else wod[2])
        c.hline(px0, px1 - 1, 38, cha[4] if idx_p < 2 else wod[3])
        c.rect(px0 + 1, 39, px1 - 1, 41, dwd[3])
        # Brass circular/square escutcheon plate & drop pull
        mx = (px0 + px1) // 2
        c.rect(mx, 39, mx + 1, 41, org[3])
        c.px(mx, 39, org[5])
        c.px(mx + 1, 40, org[4])

    # --- Base Apron & Sturdy Carved Bracket Feet (y=43..46) ---
    c.hline(3, 60, 43, dwd[0])
    # Three heavy bracket feet (left, center, right)
    for fx0, fx1 in ((3, 10), (28, 35), (53, 60)):
        c.rect(fx0, 43, fx1, 46, dwd[0])
        c.rect(fx0 + 1, 43, fx1 - 1, 45, wod[2])
        c.hline(fx0 + 1, fx1 - 2, 43, wod[4])
        c.px(fx0 + 1, 44, org[4])  # brass foot trim

    # Scalloped dark wood apron between feet (y=43..44)
    c.hline(11, 27, 43, wod[2])
    c.hline(36, 52, 43, wod[2])
    c.hline(11, 27, 44, dwd[0])
    c.hline(36, 52, 44, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w02-med-cnt — 48x32px (3x2, Class A)
# 약방 진맥 쿠션·약봉지 조제 카운터 — Clean wooden apothecary counter with
# silk pulse-pillow, small brass scale, and paper wraps.
# ---------------------------------------------------------------------------
def make_med_cnt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    ced = R["cedar"]
    org = R["orange"]
    red = R["red"]
    crm = R["cream"]
    kin = R["kinari"]
    grn = R["green"]
    tel = R["teal"]
    kur = R["kuro"]

    # Ground contact shadow
    c.hline(2, 45, 30, kur[0])
    c.hline(4, 43, 31, kur[0])
    c.rect(3, 28, 44, 29, kur[1])

    # --- Counter Front Vertical Body (x=3..44, y=17..29) ---
    c.rect(3, 17, 44, 29, dwd[0])
    # Corner stiles & intermediate stiles
    for sx in (4, 17, 30, 43):
        c.vline(sx, 18, 28, wod[3] if sx < 30 else wod[2])
    # Top shadow directly under overhanging counter lip
    c.hline(4, 43, 17, dwd[1])
    # Bottom base rail & corner feet
    c.hline(4, 43, 28, wod[2])
    for fx0 in (3, 41):
        c.rect(fx0, 28, fx0 + 3, 30, dwd[0])
        c.rect(fx0 + 1, 28, fx0 + 2, 29, wod[3])

    # Three recessed carved front panels (left, center medallion, right)
    panels = [(5, 16), (18, 29), (31, 42)]
    for idx_p, (px0, px1) in enumerate(panels):
        c.rect(px0, 18, px1, 27, dwd[2])
        c.frame(px0, 18, px1, 27, dwd[3])
        c.rect(px0 + 1, 19, px1 - 1, 26, wod[2])
        c.hline(px0 + 1, px1 - 1, 19, dwd[1])
        c.hline(px0 + 1, px1 - 1, 26, wod[3])
        if idx_p == 1:
            # Central crimson & gold apothecary longevity/gourd emblem
            c.rect(21, 20, 26, 25, red[1])
            c.rect(22, 21, 25, 24, red[3])
            c.px(23, 21, org[5])
            c.px(24, 22, org[4])
            c.px(23, 23, org[4])
            c.px(24, 24, org[3])
        else:
            # Subtle lattice corner brackets inside side panels
            c.px(px0 + 2, 20, cha[4])
            c.px(px1 - 2, 20, cha[3])
            c.px(px0 + 2, 25, cha[3])
            c.px(px1 - 2, 25, cha[2])

    # --- Spacious 3/4 Countertop Plane (x=2..45, y=6..17) ---
    c.rect(2, 6, 45, 17, dwd[0])
    c.px(2, 6, None)
    c.px(45, 6, None)
    # Polished warm timber top surface (y=7..15)
    c.rect(3, 7, 44, 15, flw[3])
    c.hline(3, 44, 7, flw[5])   # top-left bright bevel
    c.vline(3, 7, 15, flw[5])
    c.hline(4, 36, 8, flw[4])
    # Plank seams & warm woodgrain across 3/4 top
    c.hline(4, 43, 10, flw[2])
    c.hline(5, 28, 11, flw[4])
    c.hline(4, 43, 13, flw[2])
    c.hline(4, 43, 15, ced[4])  # front lip top highlight
    # Countertop thick front edge molding (y=16)
    c.hline(3, 44, 16, cha[3])
    c.hline(3, 22, 16, cha[4])
    # Brass corner trim on countertop
    for cx0 in (3, 43):
        c.px(cx0, 7, org[4])
        c.px(cx0, 15, org[5])
        c.px(cx0, 16, org[3])

    # --- Prop 1 (Left): Silk Pulse-Diagnosis Cushion (진맥 쿠션, x=5..14, y=9..14) ---
    c.rect(5, 10, 14, 14, dwd[0])  # cushion base shadow
    # Plump crimson brocade cylinder with gold embroidered end caps
    c.rect(5, 9, 14, 13, red[1])
    c.px(5, 9, None)
    c.px(14, 9, None)
    c.rect(6, 9, 13, 12, red[3])
    c.hline(7, 12, 9, red[4])
    c.hline(7, 11, 10, red[5])  # silk sheen
    c.hline(6, 13, 12, red[2])
    # Gold brocade end trim & central stitch
    c.vline(6, 10, 12, org[4])
    c.vline(13, 10, 12, org[3])
    c.px(6, 10, org[5])
    c.px(9, 10, org[4])
    c.px(10, 11, org[4])

    # Small celadon brush/acupuncture cup behind cushion (x=14..17, y=5..9)
    c.rect(14, 5, 17, 9, tel[0])
    c.rect(15, 5, 16, 8, tel[4])
    c.px(15, 5, tel[5])
    c.px(16, 7, tel[2])

    # --- Prop 2 (Center): Herbal Paper Wraps (약봉지 조제, x=18..32, y=7..15) ---
    # Open square wrapping paper sheet with measured raw herbs (x=19..26, y=9..14)
    c.rect(19, 9, 26, 14, kin[2])
    c.rect(19, 9, 25, 13, crm[5])
    c.hline(19, 24, 9, crm[6])
    c.vline(19, 9, 12, crm[6])
    # Mound of sliced green/brown herbs & red goji berries in middle of sheet
    c.rect(21, 10, 24, 12, grn[2])
    c.px(21, 10, grn[4])
    c.px(22, 11, cha[5])
    c.px(23, 10, red[4])
    c.px(22, 12, grn[3])
    c.px(24, 11, red[3])

    # Two neatly folded & red-twine-tied triangular/square medicine packets (x=27..32, y=7..14)
    for px0, py0 in ((27, 7), (28, 11)):
        c.rect(px0, py0, px0 + 4, py0 + 3, kin[1])
        c.rect(px0, py0, px0 + 3, py0 + 2, crm[6])
        c.px(px0 + 3, py0 + 2, crm[4])
        # Red string cross-tie
        c.hline(px0, px0 + 3, py0 + 1, red[3])
        c.vline(px0 + 1, py0, py0 + 2, red[3])
        c.px(px0 + 1, py0 + 1, red[4])

    # --- Prop 3 (Right): Small Brass Apothecary Balance Scale (약저울, x=34..43, y=2..14) ---
    # Wooden/brass scale base on counter (x=36..41, y=12..14)
    c.rect(36, 12, 41, 14, dwd[0])
    c.rect(37, 12, 40, 13, org[3])
    c.px(37, 12, org[5])
    # Vertical brass pillar (x=38..39, y=3..12)
    c.vline(38, 3, 12, org[5])
    c.vline(39, 3, 12, dwd[1])
    # Top finial & horizontal balance beam (x=34..43, y=4)
    c.px(38, 2, org[5])
    c.px(39, 2, org[3])
    c.hline(34, 43, 4, org[5])
    c.hline(34, 43, 5, dwd[1])
    # Suspension cords & two gleaming brass weighing pans (left pan x=33..36, right pan x=41..44)
    for pan_cx in (34, 42):
        c.vline(pan_cx, 5, 9, kin[3])
        c.vline(pan_cx + 1, 5, 9, dwd[2])
        # Brass pan bowl (y=10..11)
        c.hline(pan_cx - 1, pan_cx + 2, 10, org[5])
        c.hline(pan_cx, pan_cx + 1, 11, org[3])
        c.hline(pan_cx, pan_cx + 1, 12, dwd[0])
    # White powdered herb inside left pan, brass weight on right pan
    c.px(34, 9, crm[6])
    c.px(35, 9, crm[5])
    c.px(42, 9, org[4])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w02-med-pot — 48x32px (3x2, Class A)
# 한약 달이는 약탕기 3구 화덕 — Brick decoction stove simmering three clay
# herbal medicine pots with rising steam.
# ---------------------------------------------------------------------------
def make_med_pot() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    flg = R["flagstone"]
    kaw = R["kawara"]
    brk = R["brick"]
    cha = R["cha"]
    dwd = R["darkwood"]
    org = R["orange"]
    red = R["red"]
    aka = R["aka"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    kur = R["kuro"]

    # Ground contact shadow + warm hearth glow spill on stone floor
    c.hline(2, 45, 30, kur[0])
    c.hline(4, 43, 31, kur[0])
    c.rect(3, 28, 44, 29, kur[1])

    # --- Masonry 3-Burner Brick Decoction Stove (화덕, x=3..44, y=12..29) ---
    # 3/4 Top Stove Deck (x=3..44, y=12..19)
    c.rect(3, 12, 44, 29, kur[0])
    c.px(3, 12, None)
    c.px(44, 12, None)

    # Top masonry slab (y=13..18) in blue-gray stone/brick
    c.rect(4, 13, 43, 18, stn[3])
    c.hline(4, 43, 13, stn[5])   # top-left lit rim
    c.vline(4, 13, 18, stn[5])
    c.hline(5, 35, 14, stn[4])
    # Mortar joint grid on top deck
    for gx in (16, 31):
        c.vline(gx, 13, 18, stn[2])
    c.hline(4, 43, 18, stn[4])   # front edge bevel highlight
    c.hline(4, 43, 19, kaw[2])   # overhanging lip shadow

    # Front vertical brick masonry wall (x=4..43, y=20..28)
    for y in range(20, 29):
        row_idx = (y - 20) // 2
        is_mortar_h = (y - 20) % 2 == 1
        for x in range(4, 44):
            if is_mortar_h:
                c.px(x, y, flg[1])
            else:
                brick_offset = 3 if (row_idx % 2 == 1) else 0
                if (x + brick_offset) % 6 == 0:
                    c.px(x, y, kaw[1])  # vertical mortar seam
                else:
                    b_shade = flg[3] if ((x + row_idx) % 5 != 0) else kaw[3]
                    if x < 12:
                        b_shade = flg[4] if b_shade == flg[3] else flg[3]
                    c.px(x, y, b_shade)

    # Three arched firebox openings (아궁이) glowing with live charcoal embers!
    burner_xs = [10, 24, 38]
    for bx in burner_xs:
        # Stone arch surround
        c.rect(bx - 3, 22, bx + 3, 28, kaw[1])
        c.hline(bx - 2, bx + 2, 22, flg[4])
        # Deep firebox interior
        c.rect(bx - 2, 23, bx + 2, 28, dwd[0])
        # Glowing red/amber charcoal bed & flickering flame tongue
        c.hline(bx - 2, bx + 2, 27, red[2])
        c.hline(bx - 1, bx + 1, 26, org[3])
        c.px(bx, 25, org[5])
        c.px(bx - 1, 27, org[4])
        c.px(bx + 1, 27, red[3])
        c.px(bx, 26, aka[7])  # hot white-gold ember core
        # Warm ash/glow on hearth lip (y=29)
        c.hline(bx - 2, bx + 2, 29, brk[2])
        c.px(bx, 29, org[3])

    # --- Three Simmering Earthenware Herbal Medicine Pots (약탕기) ---
    for idx_b, bx in enumerate(burner_xs):
        # Dark cast-iron burner ring under pot on top deck (y=14..17)
        c.ellipse(bx, 15.5, 5.2, 2.3, kur[0])
        c.ellipse(bx, 15.5, 4.3, 1.7, red[2])  # subtle heat rim glow

        # Bulbous glazed clay decoction pot body (cx=bx, y=8..16)
        c.ellipse(bx, 12.2, 5.0, 4.0, dwd[0])
        # Rich terracotta-walnut glazed clay shading (top-left lit)
        c.ellipse(bx, 12.2, 4.1, 3.1, brk[2] if idx_b != 1 else cha[3])
        c.ellipse(bx - 0.8, 11.5, 2.8, 2.1, brk[4] if idx_b != 1 else cha[4])
        # Glaze specular highlight at upper-left shoulder
        c.px(bx - 2, 10, brk[6] if idx_b != 1 else cha[6])
        c.px(bx - 1, 10, brk[5] if idx_b != 1 else cha[5])
        c.px(bx - 2, 11, brk[5] if idx_b != 1 else cha[5])
        # Core shadow on lower-right belly
        c.px(bx + 2, 13, dwd[1])
        c.px(bx + 3, 12, dwd[1])
        c.px(bx + 1, 14, dwd[1])

        # Short clay pouring spout jutting forward-left (x=bx-6..bx-4, y=10..12)
        c.rect(bx - 6, 10, bx - 4, 12, dwd[0])
        c.px(bx - 5, 10, brk[5])
        c.px(bx - 6, 10, crm[5])  # tiny steam/brew droplet at spout tip
        c.px(bx - 4, 11, brk[3])

        # Curved side ear handle on right (x=bx+4..bx+6, y=10..13)
        c.vline(bx + 5, 10, 12, dwd[0])
        c.px(bx + 4, 10, cha[4])
        c.px(bx + 5, 11, cha[3])
        c.px(bx + 4, 12, dwd[1])

        # Pot neck & domed lid / white cotton filter wrap (y=6..9)
        c.rect(bx - 3, 7, bx + 3, 9, dwd[0])
        if idx_b == 1:
            # Middle pot wrapped with traditional white ramie herb-straining cloth collar
            c.hline(bx - 2, bx + 2, 8, crm[5])
            c.px(bx - 1, 8, wht[6])
            c.hline(bx - 2, bx + 2, 7, cha[4])
            c.px(bx, 6, cha[6])  # lid knob
            c.px(bx - 1, 6, dwd[0])
            c.px(bx + 1, 6, dwd[0])
        else:
            c.hline(bx - 2, bx + 2, 8, brk[3])
            c.hline(bx - 2, bx + 1, 7, brk[5])
            c.px(bx, 6, cha[6])  # clay knob
            c.px(bx - 1, 6, dwd[0])
            c.px(bx + 1, 6, dwd[0])

    # --- Fragrant White Herbal Steam Wisps Curling Above Each Pot (y=0..5) ---
    # Crisp binary-alpha pixel wisps using coolwhite & white
    steam_patterns = [
        # Pot 1 (bx=10)
        [(9, 5, cwh[3]), (10, 4, wht[5]), (9, 4, cwh[4]), (8, 3, wht[6]), (9, 2, cwh[4]), (10, 1, cwh[3])],
        # Pot 2 (bx=24) — tallest central steam plume
        [(24, 5, cwh[4]), (23, 4, wht[6]), (24, 4, cwh[4]), (25, 3, wht[5]), (24, 2, wht[6]), (23, 1, cwh[4]), (24, 0, cwh[3])],
        # Pot 3 (bx=38)
        [(37, 5, cwh[3]), (38, 4, wht[5]), (39, 3, wht[6]), (38, 3, cwh[4]), (37, 2, cwh[4]), (38, 1, cwh[3])],
    ]
    for plume in steam_patterns:
        for sx, sy, scol in plume:
            c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# 4. mu-w02-med-dry — 48x32px (3x2, Class A)
# 인삼·영지·약초 말리는 대나무 채반 — Timber trestle holding round woven
# bamboo trays of drying ginseng and red herbs.
# ---------------------------------------------------------------------------
def make_med_dry() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    ced = R["cedar"]
    ear = R["earth"]
    crm = R["cream"]
    red = R["red"]
    aka = R["aka"]
    org = R["orange"]
    grn = R["green"]
    fol = R["foliage"]
    kur = R["kuro"]

    # Ground contact shadow beneath A-frame trestle legs
    c.hline(3, 44, 29, kur[0])
    c.hline(5, 42, 30, kur[0])
    for lx in (5, 23, 41):
        c.rect(lx - 1, 27, lx + 2, 29, kur[1])

    # --- Two-Tier Stepped Timber & Bamboo Drying Trestle (x=3..44, y=7..29) ---
    # Rear high crossbar (y=9..10) & front low crossbar (y=19..20)
    c.rect(4, 9, 43, 11, dwd[0])
    c.hline(5, 42, 10, cha[5])
    c.rect(3, 19, 44, 21, dwd[0])
    c.hline(4, 43, 20, cha[5])

    # Lower stabilizing stretcher bar near ground (y=25..26)
    c.rect(5, 25, 42, 26, dwd[1])
    c.hline(6, 41, 25, flw[3])

    # Left, Center, Right trestle legs (back leg + angled front leg)
    for lx in (5, 23, 41):
        # Back upright post (y=8..27)
        c.rect(lx, 8, lx + 2, 27, dwd[0])
        c.vline(lx + 1, 9, 26, flw[3])
        # Front stepped leg (y=18..29)
        fx = lx - 1 if lx < 24 else (lx + 1 if lx > 24 else lx)
        c.rect(fx, 18, fx + 2, 29, dwd[0])
        c.vline(fx + 1, 19, 28, cha[5])
        c.px(fx + 1, 19, cha[7])  # hemp lashing knot

    def draw_bamboo_tray(cx: float, cy: float, rx: float, ry: float) -> None:
        """Render a 3/4 round woven bamboo winnowing basket (채반)."""
        # Drop shadow on rack
        c.ellipse(cx, cy + 1.2, rx + 0.4, ry + 0.4, dwd[0])
        # Outer darkwood outline
        c.ellipse(cx, cy, rx, ry, dwd[0])
        # Thick rolled bamboo rim (top-left bright, bottom-right warm shade)
        c.ellipse(cx, cy, rx - 0.9, ry - 0.8, cha[6])
        c.ellipse(cx + 0.4, cy + 0.4, rx - 1.1, ry - 0.9, cha[4])
        # Woven flat interior mat
        ix_r, iy_r = rx - 2.1, ry - 1.7
        x0, x1 = int(cx - ix_r - 1), int(cx + ix_r + 1)
        y0, y1 = int(cy - iy_r - 1), int(cy + iy_r + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(ix_r, 0.1)
                dy = (y - cy) / max(iy_r, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    # Crisp woven bamboo herringbone texture
                    weave = ((x + y) % 2 == 0)
                    if dy < -0.55:
                        col = ear[1]  # inner rim cast shadow at top interior wall
                    else:
                        col = cha[6] if weave else ear[4]
                        if (x * 3 + y) % 7 == 0:
                            col = cha[5]
                    c.px(x, y, col)

    # --- Tray 1 (Upper-Left): Drying Pale-Gold Branched Wild Ginseng (인삼) ---
    draw_bamboo_tray(13.0, 10.5, 10.0, 6.2)
    # 3 distinct forked ginseng roots laid neatly on bamboo weave
    ginseng_roots = [
        # (head_x, head_y, body_len)
        (8, 9),
        (12, 8),
        (16, 9),
    ]
    for gx, gy in ginseng_roots:
        c.px(gx, gy - 1, grn[3])      # dried stem crown
        c.px(gx, gy, crm[6])          # plump root shoulder
        c.px(gx + 1, gy, cha[7])
        c.px(gx, gy + 1, crm[6])
        c.px(gx + 1, gy + 1, crm[5])
        c.px(gx - 1, gy + 2, crm[5])  # left root leg
        c.px(gx + 1, gy + 2, cha[7])  # right root leg
        c.px(gx - 1, gy + 3, cha[6])
        c.px(gx + 2, gy + 3, crm[5])

    # --- Tray 2 (Upper-Right): Glossy Crimson Lingzhi Mushrooms (영지버섯) ---
    draw_bamboo_tray(34.5, 10.5, 10.0, 6.2)
    # Kidney-shaped glossy red-lacquer lingzhi caps with golden growth-ring margins
    lingzhi_caps = [(30, 9), (35, 8), (39, 10), (33, 12), (37, 12)]
    for mx, my in lingzhi_caps:
        c.rect(mx - 1, my, mx + 2, my + 1, red[1])
        c.hline(mx - 1, mx + 1, my, red[3])
        c.px(mx, my, aka[5])          # glossy cap highlight
        c.px(mx - 1, my - 1, cha[7])  # pale gold cap margin
        c.px(mx, my - 1, cha[7])
        c.px(mx + 1, my - 1, aka[6])
        c.px(mx + 1, my + 2, dwd[2])  # short dark woody stem

    # --- Tray 3 (Front-Center Lower Tier): Green Medicinal Leaves & Red Goji/Jujube ---
    draw_bamboo_tray(23.5, 19.5, 11.2, 6.6)
    # Cluster of sliced green mugwort/angelica leaves on left half + crimson jujubes/goji on right
    leaf_pts = [
        (17, 18, grn[4]), (18, 18, grn[3]), (19, 17, fol[5]), (20, 18, grn[2]),
        (16, 19, grn[3]), (17, 19, fol[4]), (18, 20, grn[4]), (20, 19, fol[3]),
        (19, 20, grn[2]), (21, 20, grn[4]), (17, 21, grn[2]), (19, 21, fol[4]),
        (21, 18, fol[5]), (22, 19, grn[3]),
    ]
    for lx, ly, lcol in leaf_pts:
        c.px(lx, ly, lcol)
    berry_pts = [
        (24, 17, red[4]), (25, 18, red[3]), (27, 18, org[4]), (28, 19, red[4]),
        (24, 19, org[5]), (26, 19, red[2]), (25, 20, red[4]), (27, 20, red[3]),
        (29, 20, org[4]), (23, 21, red[3]), (26, 21, aka[5]), (28, 21, red[2]),
        (30, 19, red[3]),
    ]
    for bx, by, bcol in berry_pts:
        c.px(bx, by, bcol)

    return c


# ---------------------------------------------------------------------------
# 5. mu-w02-med-mill — 32x32px (2x2, Class A)
# 약재 갈아내는 배 모양 무쇠 약연(약갈이) — Traditional boat-shaped cast-iron
# herb grinder with rolling iron wheel on a table.
# ---------------------------------------------------------------------------
def make_med_mill() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    grn = R["green"]
    fol = R["foliage"]
    crm = R["cream"]
    org = R["orange"]

    # Ground contact shadow
    c.ellipse(15.5, 28.5, 12.5, 2.2, kur[0])
    c.hline(5, 26, 29, kur[0])

    # --- Sturdy Low Wooden Apothecary Workbench (x=3..28, y=14..29) ---
    # Rear legs (visible under table apron at x=6..8, x=23..25, y=21..26)
    for rlx in (6, 23):
        c.rect(rlx, 21, rlx + 2, 26, dwd[0])
        c.vline(rlx + 1, 22, 25, wod[1])

    # Lower H-stretcher crossbar connecting legs (y=25..26)
    c.rect(5, 25, 26, 26, dwd[0])
    c.hline(6, 25, 25, flw[2])

    # Front legs (x=4..7 and x=24..27, y=20..29)
    for flx in (4, 24):
        c.rect(flx, 20, flx + 3, 29, dwd[0])
        c.vline(flx + 1, 21, 28, flw[3])
        c.vline(flx + 2, 21, 28, flw[1])

    # Table apron front rail (x=7..24, y=20..22)
    c.rect(7, 20, 24, 22, dwd[0])
    c.hline(7, 24, 21, wod[2])

    # 3/4 Thick Wooden Tabletop (x=3..28, y=13..20)
    c.rect(3, 13, 28, 20, dwd[0])
    c.px(3, 13, None)
    c.px(28, 13, None)
    c.rect(4, 14, 27, 18, flw[3])
    c.hline(4, 27, 14, flw[5])
    c.vline(4, 14, 18, flw[5])
    c.hline(5, 22, 15, flw[4])
    c.hline(4, 27, 16, flw[2])  # plank joint
    c.hline(4, 27, 18, ced[4])  # front bevel highlight
    c.hline(4, 27, 19, cha[2])  # front edge thickness

    # Small white porcelain herb saucer + brush on left corner of tabletop (x=5..9, y=15..17)
    c.rect(5, 15, 8, 17, ibu[2])
    c.rect(5, 15, 7, 16, crm[6])
    c.px(6, 15, grn[4])  # pinch of ground green herb powder

    # --- Boat-Shaped Cast-Iron Herb Trough (약연 / 藥碾, x=5..26, y=9..17) ---
    # Cast shadow on tabletop
    c.hline(8, 23, 17, dwd[1])

    # Boat hull profile: upturned prow on left (x=5..8, y=9..14) & stern on right (x=23..26, y=9..14)
    # Central belly rests at y=12..16 (x=8..23)
    # Draw outer dark iron silhouette
    c.rect(8, 11, 23, 16, kur[0])
    # Upturned left horn (x=5..8, y=9..14)
    c.rect(6, 10, 8, 15, kur[0])
    c.rect(5, 9, 7, 13, kur[0])
    # Upturned right horn (x=23..26, y=9..14)
    c.rect(23, 10, 25, 15, kur[0])
    c.rect(24, 9, 26, 13, kur[0])

    # 3/4 Open Cast-Iron Trough Interior & Metallic Rim Highlights
    # Left prow highlight
    c.px(5, 9, stl[5])
    c.px(6, 10, stl[4])
    c.px(6, 11, ibu[3])
    c.px(7, 11, stl[4])
    c.px(7, 14, kur[2])
    # Right stern highlight & shadow
    c.px(25, 9, stl[4])
    c.px(25, 10, ibu[3])
    c.px(24, 11, ibu[3])
    c.px(24, 14, kur[1])

    # Back rim of iron boat trough (y=11)
    c.hline(8, 23, 11, stl[4])
    # Recessed dark V-channel inside trough (x=8..23, y=12..13) filled with crushed herbs!
    c.hline(8, 23, 12, kur[1])
    for hx in range(9, 23):
        hcol = grn[4] if (hx % 3 == 0) else (cha[6] if hx % 3 == 1 else fol[4])
        c.px(hx, 13, hcol)
        if hx % 2 == 0:
            c.px(hx, 12, grn[3])

    # Front curved cast-iron exterior wall of boat trough (y=14..15)
    c.hline(8, 23, 14, stl[4])  # front rim bevel catching top-left light
    c.hline(9, 15, 14, stl[5])
    c.hline(8, 23, 15, ibu[2])  # heavy iron belly
    c.hline(10, 21, 16, kur[0])

    # --- Heavy Cast-Iron Rolling Grinding Wheel + Wooden Axle Handle (cx=15.5, cy=9.0) ---
    # Iron disc wheel sitting deep inside the boat trough (x=12..19, y=4..13)
    c.ellipse(15.5, 8.8, 3.8, 4.6, kur[0])
    c.ellipse(15.5, 8.8, 2.9, 3.7, ibu[3])
    # Metallic bevel sheen along upper-left curve of iron disc
    c.px(14, 5, stl[5])
    c.px(15, 5, stl[6])
    c.px(13, 6, stl[5])
    c.px(13, 7, stl[4])
    c.px(13, 8, stl[4])
    # Lower-right iron wheel shadow & herb dust clinging to bottom edge
    c.px(17, 10, kur[2])
    c.px(17, 11, kur[1])
    c.px(15, 12, grn[4])
    c.px(16, 12, cha[6])

    # Turned hardwood axle rod passing horizontally/3/4 through wheel hub (x=10..21, y=8..9)
    # Left handle grip (in front-left of wheel: x=10..14, y=8..10)
    c.rect(10, 8, 14, 10, dwd[0])
    c.hline(11, 14, 8, cha[7])
    c.hline(11, 14, 9, cha[5])
    # Central iron/brass hub collar (x=15..16, y=8..9)
    c.rect(15, 8, 16, 9, org[4])
    c.px(15, 8, org[5])
    # Right handle grip extending behind-right (x=17..21, y=7..9)
    c.rect(17, 7, 21, 9, dwd[0])
    c.hline(17, 20, 7, cha[6])
    c.hline(17, 20, 8, cha[4])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w02-med-jar — 48x48px (3x3, Class A)
# 영약·단약 보관 청자·백자 유리병 선반 — Wooden shelf lined with labeled
# ceramic jars and pickled-ginseng glass vessels.
# ---------------------------------------------------------------------------
def make_med_jar() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    tel = R["teal"]
    mid = R["midori"]
    gls = R["glass"]
    wht = R["white"]
    crm = R["cream"]
    blu = R["blue"]
    red = R["red"]
    org = R["orange"]
    kur = R["kuro"]

    # Ground contact shadow
    c.hline(3, 44, 45, kur[0])
    c.hline(5, 42, 46, kur[0])
    c.rect(4, 43, 43, 44, kur[1])

    # --- Tall 3-Tier Open Walnut Apothecary Shelf Frame (x=4..43, y=5..45) ---
    # Recessed dark slatted back wall so luminous jars & glass vessels pop cleanly
    c.rect(5, 7, 42, 42, dwd[0])
    for y in range(8, 42):
        for x in range(6, 42):
            c.px(x, y, dwd[1] if (x % 6 != 0) else dwd[0])

    # 3/4 Top Horizontal Shelf Cap Plane (x=3..44, y=5..9)
    c.rect(3, 5, 44, 9, dwd[0])
    c.px(3, 5, None)
    c.px(44, 5, None)
    c.rect(4, 6, 43, 8, wod[4])
    c.hline(4, 43, 6, wod[5])
    c.hline(4, 43, 8, cha[4])
    c.hline(3, 44, 9, dwd[2])

    # Small reserve items sitting on top roof board (y=1..6):
    # Left: small wooden pill chest (x=8..16, y=3..6)
    c.rect(8, 3, 16, 6, dwd[0])
    c.rect(9, 4, 15, 5, cha[4])
    c.hline(9, 15, 3, cha[6])
    c.px(12, 4, org[5])
    # Right: twin small celadon vials (x=32..39, y=2..6)
    for vx in (32, 36):
        c.rect(vx, 3, vx + 3, 6, tel[0])
        c.rect(vx + 1, 3, vx + 2, 5, tel[4])
        c.px(vx + 1, 2, red[3])

    # Left & Right heavy vertical side posts (x=4..6 and x=41..43, y=9..45)
    for px0, is_l in ((4, True), (41, False)):
        c.rect(px0, 9, px0 + 2, 45, dwd[0])
        c.vline(px0 + 1, 9, 44, wod[4] if is_l else wod[3])
        if is_l:
            c.vline(px0 + 2, 9, 44, wod[2])
        else:
            c.vline(px0, 9, 44, wod[2])

    # Central vertical support divider (x=23..24, y=9..42)
    c.vline(23, 9, 42, wod[2])
    c.vline(24, 9, 42, dwd[1])

    # Three deep 3/4 shelf planks (top plane + front thickness):
    # Tier 1 shelf at y=19..21, Tier 2 shelf at y=30..32, Tier 3 base shelf at y=41..43
    for sy in (19, 30, 41):
        c.rect(6, sy, 41, sy + 2, dwd[0])
        c.hline(6, 41, sy, flw[4])      # visible 3/4 shelf floor lip
        c.hline(6, 41, sy + 1, cha[3])  # front plank edge
        # Brass peg accents on posts
        c.px(5, sy + 1, org[4])
        c.px(42, sy + 1, org[3])

    # --- Helper for Labeled Ceramic Elixir Jars ---
    def draw_ceramic_jar(x0: int, y_base: int, w: int, h: int, style: str) -> None:
        y0 = y_base - h + 1
        c.rect(x0, y0 + 1, x0 + w - 1, y_base, dwd[0])
        if style == "celadon":
            hi, mid_c, lo = tel[5], tel[3], tel[1]
        elif style == "white":
            hi, mid_c, lo = wht[6], wht[4], wht[1]
        else:  # jade-midori
            hi, mid_c, lo = mid[6], mid[4], mid[2]
        c.rect(x0 + 1, y0 + 2, x0 + w - 2, y_base - 1, mid_c)
        c.vline(x0 + 1, y0 + 2, y_base - 2, hi)
        c.px(x0 + 2, y0 + 2, hi)
        c.vline(x0 + w - 2, y0 + 2, y_base - 1, lo)
        if style == "white":
            # Blue-and-white porcelain shoulder band
            c.hline(x0 + 1, x0 + w - 2, y0 + 2, blu[3])
            c.px(x0 + 1, y0 + 2, blu[4])
        # Crimson silk cloth stopper lid overhanging neck
        c.rect(x0 + 1, y0, x0 + w - 2, y0 + 1, red[1])
        c.hline(x0 + 1, x0 + w - 3, y0, red[4])
        c.px(x0 + 2, y0 + 1, red[3])
        # Square/diamond paper elixir label (단/영약 표찰) on belly
        lx = x0 + (w // 2) - 1
        ly = y0 + (h // 2)
        c.rect(lx, ly, lx + 1, ly + 1, crm[6])
        c.px(lx, ly, red[3])  # red cinnabar seal mark

    # --- Helper for Tall Glass Pickled-Ginseng Elixir Vessels (인삼주 유리병) ---
    def draw_ginseng_glass(x0: int, y_base: int) -> None:
        # 6px wide x 9px tall translucent-look aqua glass cylinder with amber liquor & pale ginseng root
        y0 = y_base - 8
        c.rect(x0, y0 + 1, x0 + 5, y_base, gls[0])
        # Stopper cork + red wax seal (y0..y0+1)
        c.rect(x0 + 1, y0, x0 + 4, y0 + 1, red[2])
        c.hline(x0 + 1, x0 + 3, y0, red[4])
        # Glass shoulder & amber medicinal spirit interior
        c.hline(x0 + 1, x0 + 4, y0 + 2, gls[5])
        c.rect(x0 + 1, y0 + 3, x0 + 4, y_base - 1, org[3])
        # Suspended pale forked ginseng root inside golden amber liquid!
        c.vline(x0 + 2, y0 + 3, y_base - 2, crm[6])
        c.px(x0 + 3, y0 + 4, cha[7])
        c.px(x0 + 3, y_base - 2, crm[5])
        # Sharp cyan-white vertical glass specular reflection along left edge & rim
        c.vline(x0 + 1, y0 + 2, y_base - 2, gls[6])
        c.px(x0 + 1, y0 + 3, wht[6])
        c.vline(x0 + 4, y0 + 3, y_base - 1, gls[2])

    # --- Tier 1 Vessels (sitting on shelf y=19, so y_base=18) ---
    draw_ceramic_jar(8, 18, 6, 8, "celadon")
    draw_ceramic_jar(15, 18, 7, 9, "white")
    draw_ginseng_glass(26, 18)
    draw_ceramic_jar(33, 18, 7, 8, "celadon")

    # --- Tier 2 Vessels (sitting on shelf y=30, so y_base=29) ---
    draw_ginseng_glass(8, 29)
    draw_ginseng_glass(15, 29)
    draw_ceramic_jar(26, 29, 7, 8, "jade")
    draw_ginseng_glass(34, 29)

    # --- Tier 3 Vessels (sitting on shelf y=41, so y_base=40) ---
    draw_ceramic_jar(8, 40, 7, 8, "white")
    draw_ceramic_jar(16, 40, 6, 7, "celadon")
    # Heavy double-gourd golden elixir flask + large celadon crock on lower-right
    # Golden gourd flask (x=26..31, y=32..40)
    c.rect(26, 36, 31, 40, dwd[0])
    c.rect(27, 36, 30, 39, org[4])
    c.px(27, 36, org[5])
    c.rect(27, 33, 30, 35, org[4])
    c.px(27, 33, org[5])
    c.hline(27, 30, 35, red[3])  # red waist cord
    c.px(28, 32, red[4])
    draw_ceramic_jar(33, 40, 7, 8, "white")

    return c


# ---------------------------------------------------------------------------
# 7. mu-w02-med-bed — 48x32px (3x2, Class A)
# 침술·진료용 나무 침상·병풍 — Tidy clinic treatment cot with white linen
# sheet and small acupuncture needle box.
# ---------------------------------------------------------------------------
def make_med_bed() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    kin = R["kinari"]
    tel = R["teal"]
    mid = R["midori"]
    til = R["tile"]
    red = R["red"]
    org = R["orange"]
    stl = R["steel"]
    kur = R["kuro"]

    # Ground contact shadow beneath clinic cot & folding screen
    c.hline(3, 44, 29, kur[0])
    c.hline(5, 42, 30, kur[0])
    for lx in (5, 40):
        c.rect(lx - 1, 27, lx + 3, 29, kur[1])

    # --- Rear 3-Panel Low Folding Clinic Screen (병풍, x=4..39, y=1..14) ---
    # Panel 1 (left, x=4..15), Panel 2 (center, x=16..27), Panel 3 (right, x=28..39)
    # Slight 1px zig-zag top heights (y=2, y=1, y=2) to convey 3/4 folded accordion angle!
    screen_panels = [
        (4, 15, 2),
        (16, 27, 1),
        (28, 39, 2),
    ]
    for idx_s, (sx0, sx1, sy0) in enumerate(screen_panels):
        c.rect(sx0, sy0, sx1, 14, dwd[0])
        # Walnut wood frame border
        c.frame(sx0 + 1, sy0 + 1, sx1 - 1, 13, wod[3] if idx_s != 1 else wod[4])
        c.hline(sx0 + 1, sx1 - 1, sy0 + 1, cha[5] if idx_s != 1 else cha[6])
        # Warm xuan-paper silk painting interior
        p_bg = crm[5] if idx_s != 2 else kin[4]
        c.rect(sx0 + 2, sy0 + 2, sx1 - 2, 12, p_bg)
        c.hline(sx0 + 2, sx1 - 2, sy0 + 2, crm[6])

        # Delicate celadon mountain & bamboo ink-wash motif on each folding screen leaf
        if idx_s == 0:
            # Bamboo stalks + red seal
            c.vline(sx0 + 5, sy0 + 3, 10, mid[3])
            c.px(sx0 + 4, sy0 + 4, mid[4])
            c.px(sx0 + 6, sy0 + 5, mid[4])
            c.px(sx0 + 7, sy0 + 7, mid[5])
            c.px(sx0 + 3, sy0 + 3, red[3])  # artist cinnabar seal
        elif idx_s == 1:
            # Distant misty peak
            c.hline(sx0 + 4, sx0 + 7, sy0 + 7, mid[5])
            c.hline(sx0 + 5, sx0 + 6, sy0 + 6, tel[3])
            c.hline(sx0 + 3, sx0 + 8, sy0 + 8, mid[6])
            c.px(sx1 - 3, sy0 + 4, red[3])
        else:
            # Pine branch motif
            c.hline(sx0 + 4, sx0 + 7, sy0 + 5, mid[3])
            c.hline(sx0 + 3, sx0 + 6, sy0 + 6, mid[4])
            c.vline(sx0 + 7, sy0 + 5, 10, wod[3])

    # --- Wooden Clinic Treatment Cot (침상, x=3..44, y=11..29) ---
    # Four sturdy hardwood legs (rear hints + front corner posts at x=5..7, x=40..42, y=23..29)
    for lx in (5, 40):
        c.rect(lx, 23, lx + 3, 29, dwd[0])
        c.vline(lx + 1, 24, 28, flw[3])
        c.vline(lx + 2, 24, 28, wod[2])

    # Carved wooden bed rail & apron below mattress (x=4..43, y=22..25)
    c.rect(4, 22, 43, 25, dwd[0])
    c.hline(5, 42, 23, cha[4])
    c.hline(5, 42, 24, wod[2])
    # Brass rail corner fittings & small footstool step in front-center (x=19..27, y=26..29)
    c.px(6, 23, org[4])
    c.px(41, 23, org[4])
    c.rect(19, 25, 28, 29, dwd[0])
    c.rect(20, 26, 27, 27, flw[4])
    c.hline(20, 27, 28, wod[2])

    # --- 3/4 Mattress Top Plane Draped in Crisp White Clinic Linen (x=3..44, y=11..22) ---
    c.rect(3, 11, 44, 22, cwh[0])
    c.px(3, 11, None)
    c.px(44, 11, None)
    # Top horizontal white linen sheet plane (y=12..19)
    c.rect(4, 12, 43, 19, wht[5])
    c.hline(4, 43, 12, wht[6])
    c.vline(4, 12, 19, wht[6])
    c.hline(5, 36, 13, wht[6])
    # Subtle clean linen crease lines
    c.hline(14, 33, 16, cwh[4])
    c.hline(4, 43, 19, wht[6])  # bright top-front mattress fold
    # Draped front overhang skirt of white sheet (y=20..21)
    c.hline(4, 43, 20, cwh[3])
    c.hline(4, 43, 21, cwh[2])
    for px_pleat in (11, 18, 26, 34):
        c.px(px_pleat, 20, cwh[4])
        c.px(px_pleat + 1, 21, cwh[1])

    # --- Prop 1 (Head of Cot, Left): Celadon Medical Bolster Pillow (침베개, x=6..12, y=12..18) ---
    c.rect(6, 12, 12, 18, tel[0])
    c.px(6, 12, None)
    c.px(12, 12, None)
    c.rect(7, 12, 11, 17, tel[3])
    c.vline(7, 13, 16, tel[5])
    c.vline(8, 12, 17, tel[4])
    c.vline(11, 13, 17, tel[2])
    c.hline(8, 10, 14, crm[5])  # woven band detail

    # --- Prop 2 (Center-Right on Sheet): Acupuncture Needle Box & Open Silver-Needle Roll ---
    # Open lacquered walnut needle case (x=22..27, y=13..17)
    c.rect(22, 13, 27, 17, dwd[0])
    c.rect(23, 14, 26, 16, cha[4])
    c.hline(23, 26, 13, cha[6])
    c.px(24, 15, red[3])  # red velvet lining inside box
    c.px(25, 15, org[5])  # moxa cone / brass clasp

    # Unrolled cloth acupuncture roll beside box with gleaming fine silver needles (은침, x=27..33, y=14..18)
    c.rect(27, 14, 33, 18, cwh[1])
    c.rect(28, 14, 32, 17, kin[4])
    c.hline(28, 32, 16, red[2])  # red holder ribbon stitching needles in place
    for nx in (28, 30, 32):
        c.px(nx, 14, wht[6])     # gleaming silver needle tip
        c.px(nx, 15, stl[5])
        c.px(nx, 17, org[4])     # coiled copper/gold needle handle

    # --- Prop 3 (Foot of Cot, Right): Neatly Folded Slate-Blue Clinic Blanket (x=35..42, y=12..21) ---
    c.rect(35, 12, 42, 21, til[0])
    c.rect(36, 12, 41, 19, til[4])
    c.vline(36, 12, 19, til[5])
    c.hline(36, 41, 12, til[5])
    c.vline(39, 12, 19, til[3])  # fold line
    # Blanket overhanging front edge (y=20..21)
    c.rect(36, 20, 41, 21, til[2])
    c.px(36, 20, til[3])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w02-med-gord — 32x48px (2x3, Class A)
# 단약 담는 주렁주렁 매달린 호리병 걸이 — Wooden frame hung with polished
# golden-brown lacquered medicine gourds.
# ---------------------------------------------------------------------------
def make_med_gord() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    org = R["orange"]
    aka = R["aka"]
    red = R["red"]
    crm = R["cream"]
    tel = R["teal"]
    kur = R["kuro"]

    # Ground contact shadow
    c.ellipse(15.5, 44.0, 13.0, 2.5, kur[0])
    c.hline(4, 27, 45, kur[0])

    # --- 3/4 Base Timber Sleeper Feet (x=3..7 and x=24..28, y=38..45) ---
    for sx in (3, 24):
        c.rect(sx, 38, sx + 4, 45, dwd[0])
        c.px(sx, 38, None)
        c.px(sx + 4, 38, None)
        # 3/4 top face of sleeper foot (y=39..41)
        c.rect(sx + 1, 39, sx + 3, 41, flw[4])
        c.px(sx + 1, 39, flw[5])
        # Front vertical cut end (y=42..44)
        c.rect(sx + 1, 42, sx + 3, 44, wod[2])
        c.px(sx + 1, 42, flw[3])

    # Lower 3/4 wooden base tray between posts (x=6..25, y=38..42)
    c.rect(6, 38, 25, 42, dwd[0])
    c.rect(7, 39, 24, 40, flw[3])
    c.hline(7, 24, 39, flw[4])
    c.hline(7, 24, 41, wod[2])

    # --- Left & Right Upright Carved Timber Posts (x=4..6 and x=25..27, y=5..40) ---
    for px0, is_l in ((4, True), (25, False)):
        c.rect(px0, 5, px0 + 2, 40, dwd[0])
        c.vline(px0 + 1, 6, 39, flw[4] if is_l else flw[3])

    # Top overhanging wuxia crossbar beam with upturned ends (x=1..30, y=4..7)
    c.rect(2, 5, 29, 7, dwd[0])
    c.rect(1, 4, 3, 6, dwd[0])
    c.rect(28, 4, 30, 6, dwd[0])
    c.px(2, 4, cha[6])
    c.px(29, 4, cha[5])
    c.hline(3, 28, 5, cha[6])  # 3/4 top edge of beam
    c.hline(3, 28, 6, wod[3])  # front face of beam
    # Brass beam tenon studs
    c.px(5, 6, org[5])
    c.px(26, 6, org[4])

    # Middle hanging crossbar rail (x=5..26, y=22..24)
    c.rect(5, 22, 26, 24, dwd[0])
    c.hline(6, 25, 22, cha[5])
    c.hline(6, 25, 23, wod[3])

    # --- Helper for Polished Lacquered Calabash Medicine Gourds (단약 호리병) ---
    def draw_gourd(cx: int, y_cord: int, y_top: int, size: str, tone: str, has_label: bool = False) -> None:
        # Crimson hanging cord & knot around beam
        c.vline(cx, y_cord, y_top, red[3])
        c.px(cx, y_cord, red[4])

        if tone == "gold":
            hi, bright, mid_c, shd = cha[7], org[5], org[3], org[1]
        elif tone == "amber":
            hi, bright, mid_c, shd = aka[7], aka[5], cha[4], cha[2]
        else:  # celadon jade gourd
            hi, bright, mid_c, shd = tel[5], tel[4], tel[3], tel[1]

        if size == "large":
            # Cork/red lacquer stopper (y_top..y_top+1)
            c.rect(cx - 1, y_top, cx + 1, y_top + 1, red[2])
            c.px(cx, y_top, red[4])
            # Upper bulb (y_top+2..y_top+5, width 5)
            c.rect(cx - 2, y_top + 2, cx + 2, y_top + 5, dwd[0])
            c.rect(cx - 1, y_top + 2, cx + 1, y_top + 4, mid_c)
            c.px(cx - 1, y_top + 2, hi)
            c.px(cx, y_top + 2, bright)
            c.px(cx - 1, y_top + 3, bright)
            # Narrow waist tied with crimson braided silk cord + tassel (y_top+5)
            c.hline(cx - 1, cx + 1, y_top + 5, red[3])
            c.px(cx - 2, y_top + 6, red[4])  # fluttering cord end
            # Lower plump bulb (y_top+6..y_top+12, width 7)
            c.ellipse(cx, y_top + 9.0, 3.6, 3.5, dwd[0])
            c.ellipse(cx, y_top + 9.0, 2.7, 2.6, mid_c)
            c.px(cx - 1, y_top + 7, hi)
            c.px(cx - 2, y_top + 8, bright)
            c.px(cx - 1, y_top + 8, bright)
            c.px(cx + 1, y_top + 10, shd)
            c.px(cx + 2, y_top + 9, shd)
            if has_label:
                # White diamond paper pill-talisman pasted on lower belly ("丹")
                c.rect(cx - 1, y_top + 9, cx, y_top + 10, crm[6])
                c.px(cx, y_top + 9, red[3])
            # Hanging crimson bottom tassel
            c.px(cx, y_top + 13, red[3])
        else:
            # Medium compact double-bulb gourd (total height ~9px)
            c.px(cx, y_top, red[4])  # red stopper
            # Upper bulb
            c.rect(cx - 1, y_top + 1, cx + 1, y_top + 3, dwd[0])
            c.px(cx, y_top + 1, hi)
            c.px(cx, y_top + 2, bright)
            # Waist cord
            c.hline(cx - 1, cx + 1, y_top + 3, red[3])
            # Lower bulb (width 5, y_top+4..y_top+8)
            c.rect(cx - 2, y_top + 4, cx + 2, y_top + 8, dwd[0])
            c.px(cx - 2, y_top + 4, None)
            c.px(cx + 2, y_top + 4, None)
            c.px(cx - 2, y_top + 8, None)
            c.px(cx + 2, y_top + 8, None)
            c.rect(cx - 1, y_top + 4, cx + 1, y_top + 7, mid_c)
            c.px(cx - 1, y_top + 5, hi)
            c.px(cx, y_top + 5, bright)
            c.px(cx + 1, y_top + 6, shd)
            if has_label:
                c.px(cx, y_top + 6, crm[6])

    # --- Upper Tier Hanging Gourds (3 gourds staggered at varied cord lengths) ---
    draw_gourd(10, 6, 9, "medium", "amber", has_label=True)
    draw_gourd(16, 6, 8, "large", "gold", has_label=True)
    draw_gourd(22, 6, 10, "medium", "gold", has_label=False)

    # --- Lower Tier Hanging Gourds (3 gourds hung from mid crossbar y=23) ---
    draw_gourd(10, 23, 25, "large", "gold", has_label=True)
    draw_gourd(16, 23, 26, "medium", "celadon", has_label=False)
    draw_gourd(21, 23, 25, "large", "amber", has_label=True)

    # Small resting pill jar on base tray (x=14..17, y=36..40)
    c.rect(14, 36, 17, 40, dwd[0])
    c.rect(15, 37, 16, 39, crm[5])
    c.hline(15, 16, 36, red[3])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w02-med-pest — 32x32px (2x2, Class A)
# 대형 돌절구·약초 다지는 나무 공이 — Carved granite mortar brimming with
# crushed green herbs and wooden pestle.
# ---------------------------------------------------------------------------
def make_med_pest() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    flg = R["flagstone"]
    kaw = R["kawara"]
    cha = R["cha"]
    ear = R["earth"]
    dwd = R["darkwood"]
    grn = R["green"]
    fol = R["foliage"]
    red = R["red"]
    crm = R["cream"]
    kur = R["kuro"]

    # Ground contact shadow
    c.ellipse(15.5, 27.5, 11.5, 3.0, kur[0])

    # Braided straw cushion ring under stone mortar base (짚방석 받침, y=24..29)
    c.ellipse(15.5, 26.2, 10.2, 2.8, dwd[0])
    for y in range(24, 29):
        for x in range(5, 27):
            dx = (x - 15.5) / 9.4
            dy = (y - 26.2) / 2.1
            if dx * dx + dy * dy <= 1.0:
                c.px(x, y, cha[6] if (x + y) % 2 == 0 else ear[3])

    # --- Heavy Carved Granite Mortar Body (돌절구, cx=15.5, y=9..27) ---
    # Footed stone pedestal base (y=21..26)
    c.ellipse(15.5, 24.5, 7.8, 2.3, kaw[0])
    c.ellipse(15.5, 24.2, 6.8, 1.8, stn[3])
    c.hline(10, 15, 24, stn[4])

    # Bulbous sculpted granite bowl silhouette (y=11..24)
    for y in range(12, 25):
        t = (y - 12) / 12.0  # 0 at rim waist, 1 at pedestal neck
        rx_row = 10.0 - 2.8 * (t * t)
        x_lo = int(round(15.5 - rx_row))
        x_hi = int(round(15.5 + rx_row))
        for x in range(x_lo, x_hi + 1):
            if x == x_lo or x == x_hi or y == 24:
                c.px(x, y, kaw[0])  # dark blue-gray stone outline
            else:
                nx = (x - 15.5) / max(rx_row, 1.0)  # -1 left .. +1 right
                # Chiseled relief band around mid-belly (y=18..19)
                if y == 18:
                    col = kaw[2] if nx > 0.2 else stn[2]
                elif y == 19:
                    if (x % 3 == 0):
                        col = stn[5] if nx < 0.2 else stn[3]
                    else:
                        col = stn[4] if nx < -0.1 else kaw[3]
                else:
                    # Smooth rough-dressed granite cylinder shading (top-left light)
                    if nx < -0.55:
                        col = stn[4]
                    elif nx < -0.15:
                        col = stn[5] if y < 18 else stn[4]
                    elif nx < 0.30:
                        col = stn[3]
                    elif nx < 0.70:
                        col = kaw[3]
                    else:
                        col = kaw[2]
                    # Granite speckle texture
                    if (x * 5 + y * 3) % 11 == 0 and nx < 0.4:
                        col = stn[6] if nx < -0.1 else kaw[2]
                c.px(x, y, col)

    # --- 3/4 Thick Circular Granite Top Rim (cx=15.5, cy=12.5, rx=10.2, ry=4.6) ---
    c.ellipse(15.5, 12.5, 10.3, 4.7, kaw[0])
    for y in range(8, 18):
        for x in range(5, 27):
            dx = (x - 15.5) / 9.4
            dy = (y - 12.5) / 3.9
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if dy < 0 and dx < 0.3:
                    col = stn[6] if r2 > 0.62 else stn[5]
                elif dy >= 0 and dx < 0:
                    col = stn[5]
                else:
                    col = stn[4] if dy < 0.3 else stn[3]
                c.px(x, y, col)

    # --- Deep Mortar Basin Brimming with Crushed Green Medicinal Herbs (cx=15.5, cy=12.5) ---
    c.ellipse(15.5, 12.4, 7.0, 2.7, kaw[1])  # inner stone bowl shadow wall
    for y in range(10, 16):
        for x in range(9, 23):
            dx = (x - 15.5) / 6.3
            dy = (y - 12.6) / 2.2
            if dx * dx + dy * dy <= 1.0:
                # Lush crushed emerald herbs + crimson medicinal berries
                h_pick = (x * 3 + y * 5) % 7
                if h_pick == 0:
                    col = grn[5]
                elif h_pick in (1, 2):
                    col = grn[3]
                elif h_pick in (3, 4):
                    col = fol[4]
                elif h_pick == 5:
                    col = grn[2]
                else:
                    col = red[4]  # crushed medicinal berry fleck
                c.px(x, y, col)

    # Tiny crushed green herb flecks spilled onto front-left granite lip
    c.px(9, 13, grn[4])
    c.px(10, 14, fol[3])
    c.px(12, 15, grn[3])

    # --- Heavy Hardwood Pestle Leaning Diagonally Out of Mortar (나무 공이, x=15..26, y=2..14) ---
    # Axis from (15.5, 13.5) submerged in herbs up-right to knob (24.5, 3.5)
    for py in range(2, 15):
        for px in range(13, 28):
            # Project onto pestle segment A(15.5, 13.5) -> B(24.5, 3.5)
            vx, vy = 9.0, -10.0
            wx, wy = px - 15.5, py - 13.5
            seg_len2 = vx * vx + vy * vy  # 181
            t = (wx * vx + wy * vy) / seg_len2
            if -0.05 <= t <= 1.08:
                proj_x = 15.5 + t * vx
                proj_y = 13.5 + t * vy
                dist = math.hypot(px - proj_x, py - proj_y)
                # Classic waisted wooden pestle profile: thick pounding end, narrow grip, rounded top pommel
                if t < 0.35:
                    rad = 2.5
                elif t < 0.72:
                    rad = 1.9
                else:
                    rad = 2.4
                if dist <= rad:
                    # Signed perpendicular offset for top-left cylindrical wood lighting
                    perp = ((px - proj_x) * (-vy) + (py - proj_y) * vx) / math.sqrt(seg_len2)
                    # Note: (-vy, vx) = (10, 9) points down-right! So negative perp = top-left highlight!
                    if dist >= rad - 0.85 or t > 1.0 or (t < 0.02 and py < 13):
                        if t < 0.12 and py >= 13:
                            # Submerged in green herbs at bottom without harsh black cut
                            c.px(px, py, grn[2])
                        else:
                            c.px(px, py, dwd[0])
                    else:
                        if perp < -0.55:
                            c.px(px, py, cha[7])  # top-left polished wood highlight
                        elif perp < 0.15:
                            c.px(px, py, cha[5])
                        else:
                            c.px(px, py, cha[3])

    # Fresh green herb sap stain on lower tip of wooden pestle where it meets the mash
    c.px(15, 13, grn[4])
    c.px(16, 13, fol[4])
    c.px(17, 13, grn[2])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w02-med-herb — 48x32px (3x2, Class B)
# 약방 앞 작은 약초 재배 화단(바닥) — Low timber-bordered apothecary herb
# patch lush with medicinal leaves and blooms.
# ---------------------------------------------------------------------------
def make_med_herb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    ced = R["cedar"]
    soi = R["soil"]
    ear = R["earth"]
    grn = R["green"]
    fol = R["foliage"]
    mid = R["midori"]
    lwn = R["lawn"]
    red = R["red"]
    pnk = R["pink"]
    blu = R["blue"]
    org = R["orange"]
    crm = R["cream"]
    kur = R["kuro"]

    # Ground contact shadow around low timber planter frame
    c.hline(3, 44, 29, kur[0])
    c.hline(5, 42, 30, kur[0])
    c.vline(2, 8, 28, kur[0])
    c.vline(45, 8, 28, kur[0])

    # --- Low 3/4 Notched-Timber Planter Border (x=2..45, y=5..28) ---
    c.rect(2, 5, 45, 28, dwd[0])
    c.px(2, 5, None)
    c.px(45, 5, None)

    # Rear horizontal timber beam (y=6..8, visible top face)
    c.rect(3, 6, 44, 7, flw[4])
    c.hline(3, 44, 6, flw[5])
    c.hline(5, 42, 8, dwd[1])  # inner shadow cast onto soil

    # Left & Right side timber beams (x=3..5 and x=42..44, y=6..25)
    c.rect(3, 6, 4, 25, flw[4])
    c.vline(3, 6, 25, flw[5])
    c.vline(5, 8, 23, dwd[1])
    c.rect(43, 6, 44, 25, flw[3])
    c.vline(42, 8, 23, wod[2])

    # Front horizontal timber beam: 3/4 top edge (y=23..24) + low front vertical face (y=25..27)
    c.rect(3, 23, 44, 24, flw[4])
    c.hline(3, 35, 23, flw[5])
    c.rect(3, 25, 44, 27, cha[3])
    c.hline(3, 44, 25, cha[4])
    c.hline(3, 44, 27, wod[1])
    # Wood grain knots & iron corner straps on front timber face
    for kx in (12, 27, 38):
        c.px(kx, 26, wod[2])
        c.px(kx + 1, 26, cha[2])
    for cx0 in (3, 43):
        c.rect(cx0, 6, cx0 + 1, 7, kur[2])
        c.px(cx0, 6, kur[4])
        c.rect(cx0, 23, cx0 + 1, 27, kur[1])
        c.px(cx0, 24, kur[4])
        c.px(cx0, 26, org[4])  # brass/iron nail head

    # --- Rich Dark Tilled Medicinal Soil Bed (x=6..41, y=9..22) ---
    for y in range(9, 23):
        is_furrow = (y % 3 == 0)
        for x in range(6, 42):
            if is_furrow:
                col = soi[0] if (x + y) % 4 != 0 else soi[1]
            else:
                pick = (x * 7 + y * 3) % 6
                col = soi[2] if pick < 3 else (soi[3] if pick < 5 else soi[1])
            c.px(x, y, col)

    # Two thin bamboo plot dividers separating the 3 medicinal herb varieties (x=18, x=30)
    for dx in (18, 30):
        c.vline(dx, 9, 22, ced[4])
        c.vline(dx + 1, 9, 22, dwd[1])

    # Three tiny wooden apothecary herb name stakes (약초 팻말) at front of each plot
    for sx in (8, 20, 32):
        c.rect(sx, 19, sx + 2, 22, dwd[0])
        c.rect(sx, 19, sx + 1, 21, crm[5])
        c.px(sx, 19, crm[6])
        c.px(sx + 1, 20, dwd[2])  # tiny brush character stroke

    # --- Plot 1 (Left, x=6..17): Mountain Ginseng Rosettes with Crimson Berry Clusters (산삼·인삼) ---
    ginseng_plants = [(9, 12), (14, 11), (13, 17)]
    for px, py in ginseng_plants:
        # 5-leaflet palmate green ginseng leaves overhanging soil & back timber
        c.ellipse(px, py + 1, 3.6, 2.5, dwd[0])
        leaf_offsets = [
            (-2, 0, grn[3]), (-3, 0, grn[4]), (-2, -1, grn[4]),
            (2, 0, grn[2]), (3, 0, grn[3]), (2, 1, grn[2]),
            (0, -2, grn[5]), (-1, -2, grn[4]), (1, -2, grn[3]),
            (-1, 2, fol[4]), (0, 2, grn[3]), (1, 2, fol[3]),
            (-1, 0, grn[4]), (1, 0, fol[4]), (0, 1, grn[3]),
        ]
        for ox, oy, lcol in leaf_offsets:
            c.px(px + ox, py + oy, lcol)
        # Signature bright crimson ginseng berry umbel in center!
        c.px(px, py, red[4])
        c.px(px - 1, py - 1, red[5])
        c.px(px, py - 1, red[3])

    # --- Plot 2 (Center, x=19..29): Medicinal Peony & Bellflower Blossoms (작약·도라지꽃) ---
    # Deep emerald foliage bed first
    flower_bushes = [(22, 11, "pink"), (26, 13, "blue"), (24, 18, "pink")]
    for fx, fy, fkind in flower_bushes:
        c.ellipse(fx, fy + 0.5, 3.8, 2.6, fol[1])
        c.ellipse(fx - 0.3, fy, 3.0, 2.0, fol[3])
        c.px(fx - 2, fy - 1, fol[5])
        c.px(fx + 2, fy + 1, fol[2])
        c.px(fx - 1, fy + 1, grn[4])
        if fkind == "pink":
            # Lush medicinal herbaceous peony bloom
            c.rect(fx - 1, fy - 1, fx + 1, fy + 1, pnk[3])
            c.px(fx - 1, fy - 1, pnk[5])
            c.px(fx, fy - 1, pnk[4])
            c.px(fx, fy, org[5])      # golden stamen center
            c.px(fx + 1, fy + 1, red[3])
        else:
            # Violet-blue platycodon bellflower (도라지꽃) star bloom
            c.px(fx, fy - 1, blu[5])
            c.px(fx - 1, fy, blu[4])
            c.px(fx + 1, fy, blu[3])
            c.px(fx, fy + 1, blu[3])
            c.px(fx, fy, crm[6])

    # --- Plot 3 (Right, x=31..41): Aromatic Mugwort & Golden Medicinal Chrysanthemum (약쑥·감국) ---
    chrys_clusters = [(34, 11), (39, 12), (36, 17), (40, 18)]
    for cx_p, cy_p in chrys_clusters:
        c.ellipse(cx_p, cy_p + 0.5, 3.3, 2.3, mid[1])
        c.ellipse(cx_p - 0.3, cy_p, 2.5, 1.8, mid[4])
        c.px(cx_p - 2, cy_p, mid[6])
        c.px(cx_p + 1, cy_p + 1, lwn[2])
        c.px(cx_p - 1, cy_p + 1, lwn[4])
        # Bright golden-amber medicinal chrysanthemum blossoms
        c.px(cx_p, cy_p - 1, cha[7])
        c.px(cx_p - 1, cy_p, org[5])
        c.px(cx_p, cy_p, org[4])
        c.px(cx_p + 1, cy_p - 1, org[5])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w02-med-cab", 4, 3, "Class A", make_med_cab),
    ("mu-w02-med-cnt", 3, 2, "Class A", make_med_cnt),
    ("mu-w02-med-pot", 3, 2, "Class A", make_med_pot),
    ("mu-w02-med-dry", 3, 2, "Class A", make_med_dry),
    ("mu-w02-med-mill", 2, 2, "Class A", make_med_mill),
    ("mu-w02-med-jar", 3, 3, "Class A", make_med_jar),
    ("mu-w02-med-bed", 3, 2, "Class A", make_med_bed),
    ("mu-w02-med-gord", 2, 3, "Class A", make_med_gord),
    ("mu-w02-med-pest", 2, 2, "Class A", make_med_pest),
    ("mu-w02-med-herb", 3, 2, "Class B", make_med_herb),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu02_inn_teahouse_market - Batch mu02_b05 Apothecary, Clinic & Elixir Room (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
