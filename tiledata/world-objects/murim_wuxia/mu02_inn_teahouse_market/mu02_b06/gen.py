#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu02_b06.

World: murim_wuxia / Wave: mu02_inn_teahouse_market / Batch: mu02_b06
Title: 강호 저잣거리·비단포목·골동품·서화점 (10)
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


def draw_silk_bolt_3q(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    ramp: list[RGBA],
    brocade_col: RGBA | None = None,
) -> None:
    """Draw an angled 3/4 cylindrical bolt of silk extending from back-right to front-left/front."""
    dwd = R["darkwood"]
    crm = R["cream"]
    kin = R["kinari"]
    n = len(ramp)
    c_out = ramp[0]
    c_shd = ramp[min(1, n - 1)]
    c_mid = ramp[min(2, n - 1)]
    c_lit = ramp[min(3, n - 1)]
    c_hi = ramp[min(4, n - 1)]
    c_spec = ramp[min(5, n - 1)]

    # Back-to-front slanted cylinder body (back shifted +2px up-right)
    for step in range(4, -1, -1):
        bx = x0 + (step // 2)
        by = y0 - step
        c.rect(bx, by, bx + w - 1, by + h - 1, c_out)
        if w >= 5 and h >= 4:
            c.rect(bx + 1, by + 1, bx + w - 2, by + h - 2, c_mid)
            c.hline(bx + 1, bx + w - 2, by + 1, c_hi)
            c.px(bx + 1, by + 1, c_spec)
            c.hline(bx + 1, bx + w - 2, by + h - 2, c_shd)
            if brocade_col is not None and step % 2 == 1:
                c.px(bx + 2, by + 1, brocade_col)
                if w >= 7:
                    c.px(bx + w - 3, by + 2, brocade_col)

    # Front spiral cut-end face at (x0, y0 .. x0+w-1, y0+h-1)
    c.rect(x0, y0, x0 + w - 1, y0 + h - 1, c_out)
    c.px(x0, y0, None)
    c.px(x0 + w - 1, y0, None)
    c.px(x0, y0 + h - 1, None)
    c.px(x0 + w - 1, y0 + h - 1, None)
    # Restore outline pixels around rounded corners
    c.hline(x0 + 1, x0 + w - 2, y0, c_out)
    c.hline(x0 + 1, x0 + w - 2, y0 + h - 1, c_out)
    c.vline(x0, y0 + 1, y0 + h - 2, c_out)
    c.vline(x0 + w - 1, y0 + 1, y0 + h - 2, c_out)

    # Inner rolled cloth layers + central paper/wood spindle core
    c.rect(x0 + 1, y0 + 1, x0 + w - 2, y0 + h - 2, c_lit)
    c.hline(x0 + 1, x0 + w - 3, y0 + 1, c_hi)
    c.vline(x0 + 1, y0 + 1, y0 + h - 3, c_hi)
    c.hline(x0 + 2, x0 + w - 2, y0 + h - 2, c_shd)
    cx = x0 + w // 2
    cy = y0 + h // 2
    c.px(cx, cy, dwd[2])
    c.px(cx - 1, cy, crm[5])
    if w >= 6:
        c.px(cx + 1, cy, kin[3])


# ---------------------------------------------------------------------------
# 1. mu-w02-mkt-silk — 48x48px (3x3, Class A)
# 오색 비단 두루마리 포목점 진열대 — Timber drapery shelf displaying bolts of
# crimson, jade, gold, and indigo silk.
# ---------------------------------------------------------------------------
def make_mkt_silk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    kur = R["kuro"]
    red = R["red"]
    org = R["orange"]
    fol = R["foliage"]
    tel = R["teal"]
    nav = R["navy"]
    blu = R["blue"]
    pnk = R["pink"]
    aka = R["aka"]
    crm = R["cream"]

    # Ground contact shadow
    c.ellipse(23.5, 44.0, 21.0, 2.6, kur[0])
    c.hline(5, 42, 45, kur[1])

    # --- Timber Drapery Cabinet Frame & Backboard (x=4..43, y=3..44) ---
    c.rect(4, 5, 43, 43, dwd[0])
    # Recessed dark timber interior backing
    c.rect(6, 9, 41, 37, dwd[1])
    for gx in range(10, 40, 6):
        c.vline(gx, 9, 37, dwd[0])

    # --- 3/4 Top Canopy Cornice Shelf (x=3..44, y=2..8) ---
    c.rect(3, 2, 44, 8, dwd[0])
    c.px(3, 2, None)
    c.px(44, 2, None)
    # Lit 3/4 horizontal plank top plane (y=3..5)
    c.rect(4, 3, 43, 5, flw[3])
    c.hline(4, 42, 3, flw[5])
    c.hline(4, 43, 4, flw[4])
    for sx in (13, 24, 34):
        c.line(sx, 3, sx - 1, 5, flw[2])
    # Front carved cornice fascia (y=6..7) with brass corner plates
    c.hline(4, 43, 6, cha[4])
    c.hline(4, 43, 7, cha[2])
    for bx in (4, 5, 23, 24, 42, 43):
        c.px(bx, 6, org[4])
        c.px(bx, 7, org[3])

    # Left & Right Vertical Rosewood Pillars (x=4..6 and x=41..43, y=8..44)
    for px0, is_left in ((4, True), (41, False)):
        c.rect(px0, 8, px0 + 2, 44, dwd[0])
        c.vline(px0 + 1, 8, 43, cha[4] if is_left else cha[3])
        if is_left:
            c.vline(px0 + 2, 8, 43, cha[2])
        else:
            c.vline(px0, 8, 43, dwd[1])
        # Foot block at y=42..44
        c.rect(px0, 42, px0 + 2, 44, dwd[0])
        c.px(px0 + 1, 43, cha[3])

    # --- Upper Display Shelf Plane (y=19..23, x=6..41) ---
    c.rect(6, 19, 41, 23, dwd[0])
    c.rect(7, 19, 40, 21, flw[3])
    c.hline(7, 40, 19, flw[4])
    c.hline(7, 40, 22, cha[2])

    # --- Four Vibrant Silk Bolts on Upper Tier (y=12..20) ---
    # 1) Crimson brocade bolt
    draw_silk_bolt_3q(c, 8, 15, 7, 5, red, org[5])
    # 2) Imperial gold-amber satin bolt
    draw_silk_bolt_3q(c, 16, 15, 7, 5, org, crm[6])
    # 3) Jade-emerald silk bolt
    draw_silk_bolt_3q(c, 25, 15, 7, 5, fol, tel[5])
    # 4) Deep indigo-azure silk bolt
    draw_silk_bolt_3q(c, 33, 15, 7, 5, blu, nav[5])

    # --- Lower Wide 3/4 Counter Shelf Plane (y=31..36, x=4..43) ---
    c.rect(4, 31, 43, 36, dwd[0])
    c.rect(5, 31, 42, 34, flw[3])
    c.hline(5, 42, 31, flw[5])
    c.hline(5, 42, 32, flw[4])
    c.hline(5, 42, 35, cha[3])

    # --- Stacked & Angled Silk Bolts on Lower Shelf (y=25..33) ---
    # Back row tucked bolts
    draw_silk_bolt_3q(c, 11, 25, 6, 4, aka, org[4])
    draw_silk_bolt_3q(c, 29, 25, 6, 4, nav, blu[4])
    # Front row plump bolts
    draw_silk_bolt_3q(c, 7, 28, 7, 5, pnk, crm[6])     # Peach-blossom pink silk
    draw_silk_bolt_3q(c, 15, 28, 7, 5, red, org[5])    # Royal crimson brocade
    draw_silk_bolt_3q(c, 24, 28, 7, 5, tel, crm[5])    # Jiangnan turquoise-jade silk
    draw_silk_bolt_3q(c, 33, 28, 7, 5, crm, org[4])    # Raw moon-white mulberry silk

    # Brass merchant's chi-ruler resting diagonally on right counter corner
    c.line(37, 33, 41, 34, org[5])
    c.px(38, 34, org[3])

    # --- Lower Cabinet Base Apron & Storage Cubbies (y=36..44) ---
    c.rect(6, 36, 41, 43, dwd[0])
    # Left & right lower lattice cubbies showing extra rolled fabric ends
    for cx0, cols_a, cols_b in ((8, nav, org), (31, fol, red)):
        c.rect(cx0, 37, cx0 + 8, 41, dwd[1])
        c.ellipse(cx0 + 2.5, 39.0, 1.8, 1.5, cols_a[3])
        c.px(cx0 + 2, 38, cols_a[4])
        c.ellipse(cx0 + 6.0, 39.0, 1.8, 1.5, cols_b[3])
        c.px(cx0 + 6, 38, cols_b[4])
    # Carved wooden apron skirt & center foot
    c.hline(7, 40, 42, cha[2])
    c.rect(22, 42, 25, 44, dwd[0])
    c.px(23, 43, cha[3])

    # --- Cascading Crimson & Gold Brocade Swatch Draped Over Front Counter (x=17..28, y=31..42) ---
    c.rect(17, 31, 28, 41, red[0])
    # 3/4 top fold over counter lip (y=31..34)
    c.rect(18, 31, 27, 34, red[3])
    c.hline(18, 26, 31, red[4])
    c.px(19, 32, red[5])
    # Vertical hanging brocade drape (y=35..40) with soft cloth pleats & gold cloud motif
    for dy in range(35, 41):
        for dx in range(18, 28):
            pleat = (dx - 18) % 3
            col = red[3] if pleat == 0 else (red[2] if pleat == 1 else red[1])
            c.px(dx, dy, col)
    # Gold brocade border & auspicious diamond pattern
    c.hline(18, 27, 39, org[4])
    c.px(20, 36, org[5])
    c.px(21, 37, org[4])
    c.px(24, 36, org[5])
    c.px(25, 37, org[4])
    # Gold silk fringe tassels at bottom hem (y=41..42)
    for fx in range(18, 28, 2):
        c.px(fx, 41, org[5])
        c.px(fx, 42, cha[6])
        c.px(fx + 1, 41, red[0])

    # --- Hanging Side Silk Swatch Streamers on Left & Right Upper Posts (y=8..22) ---
    # Left emerald-jade silk streamer (x=2..5, y=8..21)
    c.rect(2, 9, 5, 20, fol[0])
    c.vline(3, 9, 19, fol[4])
    c.vline(4, 9, 19, fol[3])
    c.px(3, 10, fol[5])
    c.px(3, 15, org[5])
    c.px(3, 20, org[5])
    c.px(4, 21, cha[6])
    # Right royal indigo-crimson streamer (x=42..45, y=8..21)
    c.rect(42, 9, 45, 20, nav[0])
    c.vline(43, 9, 19, blu[4])
    c.vline(44, 9, 19, nav[3])
    c.px(43, 10, blu[5])
    c.px(43, 15, org[5])
    c.px(44, 20, org[4])
    c.px(43, 21, cha[6])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w02-mkt-antq — 48x48px (3x3, Class A)
# 옥기·청동기·도자기 골동품 격자 장식장 — Asymmetric traditional bogu display
# shelf holding jade discs, vases, and bronze relics.
# ---------------------------------------------------------------------------
def make_mkt_antq() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    kur = R["kuro"]
    wht = R["white"]
    crm = R["cream"]
    blu = R["blue"]
    nav = R["navy"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]
    mos = R["moss"]
    red = R["red"]
    aka = R["aka"]
    org = R["orange"]

    # Ground contact shadow
    c.ellipse(23.5, 44.0, 20.5, 2.5, kur[0])
    c.hline(5, 42, 45, kur[1])

    # --- Asymmetric Bogujia (博古架) Stepped Rosewood Frame ---
    # Left-center high section (x=4..32, y=3..37)
    c.rect(4, 3, 32, 37, dwd[0])
    # 3/4 Top plane of high cabinet (x=4..32, y=3..7)
    c.rect(5, 4, 31, 6, wod[4])
    c.hline(5, 30, 4, cha[5])
    c.hline(5, 31, 5, wod[3])
    c.hline(5, 31, 7, cha[3])  # front upper rail highlight

    # Right stepped lower wing (x=31..43, y=11..37)
    c.rect(31, 11, 43, 37, dwd[0])
    # 3/4 Top plane of stepped right wing (x=32..42, y=11..14)
    c.rect(32, 12, 42, 14, wod[4])
    c.hline(32, 42, 12, cha[5])
    c.hline(32, 42, 15, cha[3])

    # --- Top Crown Relic on Stepped Right Wing: Blue-and-White Gourd Vase (x=35..40, y=3..12) ---
    # Wooden stand on right wing top
    c.rect(35, 11, 40, 12, dwd[0])
    c.hline(36, 39, 11, cha[3])
    # Lower bulb of porcelain gourd
    c.ellipse(37.5, 9.0, 3.0, 2.5, blu[1])
    c.ellipse(37.5, 9.0, 2.1, 1.7, wht[5])
    c.px(36, 8, wht[6])
    c.px(37, 9, blu[3])
    c.px(38, 10, blu[3])
    # Upper bulb & mouth of gourd
    c.ellipse(37.5, 5.5, 2.0, 1.8, blu[1])
    c.rect(37, 5, 38, 6, wht[5])
    c.px(37, 5, wht[6])
    c.px(38, 6, blu[3])
    c.rect(37, 3, 38, 4, blu[1])
    c.px(37, 3, wht[6])

    # --- Recessed Asymmetric Cubbies (each with dark back + 3/4 lit floor plane + fretwork corners) ---
    def draw_cubby(x0: int, y0: int, x1: int, y1: int) -> None:
        # Dark rosewood back wall
        c.rect(x0, y0, x1, y1, dwd[1])
        c.hline(x0, x1, y0, dwd[0])
        c.vline(x0, y0, y1, dwd[0])
        # 3/4 horizontal interior shelf floor (bottom 3px of cubby)
        c.rect(x0 + 1, y1 - 2, x1, y1, wod[2])
        c.hline(x0 + 1, x1, y1 - 1, flw[3])
        c.hline(x0 + 1, x1, y1, cha[4])
        # Delicate Ming fretwork corner brackets at top-left & top-right
        c.px(x0 + 1, y0 + 1, cha[3])
        c.px(x0 + 2, y0 + 1, cha[3])
        c.px(x0 + 1, y0 + 2, cha[3])
        c.px(x1 - 1, y0 + 1, cha[2])
        c.px(x1, y0 + 1, cha[2])
        c.px(x1, y0 + 2, cha[2])

    # Cubby A (Upper-Left, tall): x=6..18, y=9..23 -> Imperial Pierced Green Jade Bi Disc (玉璧)
    draw_cubby(6, 9, 18, 23)
    # Carved wooden cradle stand
    c.rect(9, 20, 15, 22, dwd[0])
    c.hline(10, 14, 21, cha[4])
    # Circular glowing green jade Bi disc (cx=12, cy=15.5, r=4.3)
    c.ellipse(12.0, 15.5, 4.4, 4.4, fol[1])
    c.ellipse(12.0, 15.5, 3.4, 3.4, fol[4])
    c.ellipse(11.5, 14.8, 2.3, 2.3, fol[5])
    c.px(10, 13, fol[6])
    c.px(11, 13, fol[6])
    c.px(14, 17, grn[2])
    # Pierced central hole showing dark back wall
    c.rect(11, 15, 13, 16, dwd[1])
    c.px(12, 15, dwd[0])

    # Cubby B (Upper-Mid, wide): x=20..30, y=9..19 -> Archaic Patinated Bronze Tripod Ding (青銅鼎)
    draw_cubby(20, 9, 30, 19)
    # Two upright loop ears
    c.rect(22, 11, 23, 12, tel[1])
    c.px(22, 11, org[4])
    c.rect(27, 11, 28, 12, tel[1])
    c.px(27, 11, tel[4])
    # Bronze cauldron belly
    c.rect(22, 13, 28, 16, tel[0])
    c.rect(23, 13, 27, 15, tel[3])
    c.hline(23, 26, 13, tel[4])
    c.px(24, 14, org[4])  # antique bronze glint through verdigris patina
    c.px(26, 15, mos[3])
    # Three bronze tripod legs
    for lx in (22, 25, 28):
        c.vline(lx, 16, 18, tel[1])
        c.px(lx, 17, tel[3])

    # Cubby C (Lower-Left): x=6..16, y=25..35 -> Cinnabar Red-Lacquer Box & Rolled Scroll
    draw_cubby(6, 25, 16, 35)
    # Carved cinnabar lacquer box (x=7..12, y=30..34)
    c.rect(7, 30, 12, 34, red[0])
    c.rect(8, 30, 11, 31, red[4])  # 3/4 lid top
    c.rect(8, 32, 11, 33, red[2])  # front face
    c.px(9, 32, org[5])            # gold clasp
    # Rolled antique scroll leaning beside box
    c.line(13, 28, 15, 33, cha[6])
    c.line(14, 28, 15, 32, crm[5])
    c.px(13, 28, red[3])

    # Cubby D (Center-Right, tall): x=18..30, y=21..35 -> Tall Celadon & Cobalt Meiping Vase (梅瓶)
    draw_cubby(18, 21, 30, 35)
    # Darkwood vase base
    c.hline(22, 26, 34, dwd[0])
    # Tall baluster vase silhouette (x=21..27, y=23..33)
    c.rect(23, 23, 25, 24, blu[1])
    c.px(24, 23, wht[6])
    c.ellipse(24.0, 27.5, 3.2, 3.0, blu[1])
    c.rect(22, 28, 26, 33, blu[1])
    c.ellipse(24.0, 27.5, 2.3, 2.2, crm[5])
    c.rect(23, 28, 25, 32, crm[4])
    c.vline(23, 26, 31, wht[6])  # specular glaze highlight
    # Blue cobalt dragon/cloud band across shoulder
    c.px(23, 27, blu[3])
    c.px(24, 28, blu[4])
    c.px(25, 27, blu[2])
    c.px(24, 31, blu[3])

    # Cubby E (Right Wing Upper): x=32..41, y=17..26 -> Golden Gilt Incense Burner / Figurine
    draw_cubby(32, 17, 41, 26)
    c.ellipse(36.5, 23.0, 2.6, 2.2, org[1])
    c.ellipse(36.5, 23.0, 1.8, 1.5, org[4])
    c.px(36, 22, org[5])
    c.px(36, 20, org[5])  # finial knob
    c.px(37, 21, cha[7])

    # Cubby F (Right Wing Lower): x=32..41, y=28..35 -> Stacked Thread-Bound Ancient Manuals (線裝書)
    draw_cubby(32, 28, 41, 35)
    for by, bcol in ((33, nav[2]), (31, blu[3]), (29, aka[3])):
        c.rect(34, by, 39, by + 1, dwd[0])
        c.hline(34, 38, by, bcol)
        c.hline(35, 39, by + 1, crm[5])  # white paper page edges!

    # Outer frame stiles & warm rosewood bevel highlights
    c.vline(5, 7, 36, cha[3])
    c.vline(19, 8, 36, cha[3])
    c.vline(31, 7, 36, cha[3])
    c.vline(42, 15, 36, wod[3])

    # --- Bottom Rosewood Drawer Base & Cloud Feet (x=4..43, y=36..45) ---
    c.rect(4, 36, 43, 43, dwd[0])
    c.hline(5, 42, 36, cha[4])  # 3/4 top lip of drawer base
    for dx0 in (6, 19, 31):
        c.rect(dx0, 38, dx0 + 10, 41, dwd[2])
        c.hline(dx0, dx0 + 10, 38, wod[3])
        # Brass ring pull
        c.px(dx0 + 5, 39, org[5])
        c.px(dx0 + 5, 40, org[3])
    # Corner cloud-scroll feet
    for fx in (4, 17, 29, 41):
        c.rect(fx, 43, fx + 2, 44, dwd[0])
        c.px(fx + 1, 43, cha[3])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w02-mkt-art — 48x48px (3x3, Class A)
# 산수화·서예 족자 걸린 서화점 가판대 — Covered street art stall hanging
# ink-wash scrolls and displaying fans and brushes.
# ---------------------------------------------------------------------------
def make_mkt_art() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    kur = R["kuro"]
    ink = R["ink"]
    kaw = R["kawara"]
    nav = R["navy"]
    blu = R["blue"]
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    red = R["red"]
    aka = R["aka"]
    pnk = R["pink"]
    tel = R["teal"]
    fol = R["foliage"]
    mid = R["midori"]
    org = R["orange"]

    # Ground contact shadow
    c.ellipse(23.5, 44.0, 21.5, 2.6, kur[0])
    c.hline(4, 43, 45, kur[1])

    # Shaded interior backdrop beneath stall awning (x=5..42, y=11..29)
    c.rect(5, 11, 42, 29, kur[1])
    c.rect(6, 12, 41, 28, dwd[1])

    # Four Bamboo/Timber Stall Posts (x=4..5 and x=42..43, y=10..44)
    for px0, is_left in ((4, True), (42, False)):
        c.rect(px0, 10, px0 + 2, 44, dwd[0])
        c.vline(px0 + 1, 10, 43, cha[5] if is_left else cha[4])
        for ny in (15, 22, 29, 37):
            c.hline(px0, px0 + 2, ny, dwd[1])  # bamboo joint nodes

    # --- 3/4 Sloped Indigo-Cloth & Bamboo-Rafter Awning Roof (x=2..45, y=2..12) ---
    # Ridge pole at top (x=4..43, y=2..3)
    c.rect(4, 2, 43, 4, dwd[0])
    c.hline(5, 42, 3, cha[6])
    # Sloped 3/4 awning cloth plane (y=4..10, widening slightly toward front eaves x=2..45)
    for ry in range(4, 11):
        pad = 1 if ry < 6 else 0
        x_l, x_r = 2 + pad, 45 - pad
        c.hline(x_l, x_r, ry, nav[0])
        shade = nav[3] if ry < 7 else (nav[2] if ry < 9 else nav[1])
        c.hline(x_l + 1, x_r - 1, ry, shade)
        if ry == 5:
            c.hline(x_l + 2, x_r - 6, ry, blu[3])  # top-left sunlight sheen on awning
    # Bamboo rafters crossing down the 3/4 awning slope
    for rx in range(7, 42, 8):
        c.line(rx + 1, 4, rx - 1, 10, cha[5])
        c.line(rx + 2, 4, rx, 10, dwd[1])
    # Scalloped front cloth valance with cream trim (y=10..12)
    c.hline(2, 45, 10, crm[5])
    for vx in range(3, 45):
        dip = 12 if (vx // 3) % 2 == 0 else 11
        c.vline(vx, 11, dip, nav[2])
        c.px(vx, dip, nav[0])

    # --- Three Hanging Scrolls (山水畫 & 書法 & 梅竹圖) suspended from horizontal bamboo rod ---
    c.hline(6, 41, 12, cha[4])

    def draw_hanging_scroll(sx: int, sy: int, sw: int, sh: int, mount_col: RGBA, paper_col: RGBA) -> None:
        # Hanging cord
        mid_x = sx + sw // 2
        c.px(mid_x - 1, sy - 1, cha[6])
        c.px(mid_x + 1, sy - 1, cha[6])
        # Scroll silk border & outline
        c.rect(sx, sy, sx + sw - 1, sy + sh - 1, dwd[0])
        c.rect(sx + 1, sy + 1, sx + sw - 2, sy + sh - 2, mount_col)
        # Inner Xuan paper window
        c.rect(sx + 2, sy + 3, sx + sw - 3, sy + sh - 3, paper_col)
        # Protruding bottom wooden roller dowel knobs
        c.hline(sx - 1, sx + sw, sy + sh - 1, dwd[0])
        c.px(sx - 1, sy + sh - 1, crm[5])
        c.px(sx + sw, sy + sh - 1, crm[4])

    # Scroll 1 (Left: Misty Shan-Shui Mountain Landscape, x=8..16, y=13..27)
    draw_hanging_scroll(8, 13, 9, 15, tel[2], crm[5])
    # Distant misty peak + foreground ink mountain + tiny red seal
    c.px(13, 17, kaw[4])
    c.hline(12, 14, 18, kaw[3])
    c.px(11, 19, ink[2])
    c.hline(10, 12, 20, ink[1])
    c.hline(10, 14, 21, kaw[4])
    c.hline(11, 14, 23, kaw[5])  # river mist
    c.px(10, 17, red[3])         # vermilion artist seal

    # Scroll 2 (Center: Bold Martial Calligraphy, x=20..27, y=13..26)
    draw_hanging_scroll(20, 13, 8, 14, aka[2], wht[5])
    # Crisp vertical cursive ink characters + red seal
    for cy_s in (16, 18, 20, 22):
        c.px(23, cy_s, ink[0])
        c.px(24, cy_s, ink[1])
    c.px(22, 17, ink[1])
    c.px(24, 19, ink[0])
    c.px(22, 23, red[3])

    # Scroll 3 (Right: Ink Plum Blossom Scroll, x=31..39, y=13..27)
    draw_hanging_scroll(31, 13, 9, 15, nav[2], kin[5])
    # Gnarled diagonal ink branch + crimson/pink blossoms
    c.line(37, 23, 33, 18, ink[1])
    c.line(34, 20, 36, 17, ink[2])
    c.px(33, 17, red[3])
    c.px(34, 18, pnk[4])
    c.px(36, 16, red[4])
    c.px(37, 18, pnk[3])
    c.px(33, 23, red[3])

    # --- Front 3/4 Scholar's Street Counter Table (x=3..44, y=28..44) ---
    c.rect(3, 28, 44, 37, dwd[0])
    # Timber perimeter frame of tabletop (y=28..36)
    c.rect(4, 29, 43, 35, cha[4])
    c.hline(4, 43, 29, cha[6])
    # Dark scholar's green felt blotter cloth across 3/4 tabletop (x=6..41, y=30..34)
    c.rect(6, 30, 41, 34, mid[1])
    c.hline(6, 40, 30, mid[2])

    # 1) Open horizontal handscroll on left of table (x=7..20, y=30..34)
    c.rect(7, 30, 8, 34, aka[3])      # left rolled brocade end
    c.rect(9, 31, 18, 33, crm[6])     # unrolled white Xuan paper
    c.hline(9, 18, 33, crm[4])
    c.line(11, 32, 14, 31, kaw[3])    # miniature ink landscape stroke
    c.px(16, 32, red[3])              # red seal
    c.rect(14, 30, 15, 31, fol[5])    # jade paperweight bar
    c.rect(19, 30, 20, 34, cha[5])    # right wooden roller

    # 2) Carved dark Duan inkstone & inkstick in center (x=22..27, y=30..34)
    c.rect(22, 30, 27, 34, kur[0])
    c.rect(23, 31, 26, 33, kur[2])
    c.rect(23, 31, 25, 32, ink[0])    # glistening wet ink pool
    c.px(23, 31, kaw[5])              # wet specular highlight
    c.line(26, 30, 27, 32, kur[4])    # resting pine-soot inkstick

    # 3) Blue-and-white porcelain brush pot (筆筒) bristling with bamboo brushes (x=29..34, y=23..34)
    # Upright brush stems & hair tips
    for bx, bh, tip_col in ((30, 24, wht[6]), (31, 23, ink[0]), (32, 24, wht[5]), (33, 25, red[3])):
        c.vline(bx, bh + 1, 28, cha[6])
        c.px(bx, bh, tip_col)
    # Porcelain cylinder body (x=29..34, y=28..34)
    c.rect(29, 28, 34, 34, blu[1])
    c.rect(30, 29, 33, 33, wht[5])
    c.vline(30, 29, 33, wht[6])
    c.px(31, 31, blu[3])
    c.px(32, 30, blu[4])
    c.px(32, 32, blu[3])

    # 4) Painted golden folding fan displayed at right corner (x=36..42, y=30..34)
    c.line(36, 33, 41, 30, org[4])
    c.line(36, 33, 42, 32, org[5])
    c.line(36, 33, 41, 34, cha[6])
    c.px(39, 31, red[3])
    c.px(40, 32, crm[6])

    # Front wooden table apron & lower scroll-tube storage shelf (y=36..44)
    c.hline(4, 43, 36, cha[3])
    c.rect(6, 37, 41, 43, dwd[0])
    # Indigo merchant skirt banner in center + woven scroll baskets on sides
    c.rect(18, 37, 29, 43, nav[1])
    c.frame(19, 38, 28, 42, nav[3])
    c.rect(22, 39, 25, 41, crm[5])    # scholar shop emblem patch
    c.px(23, 40, ink[0])
    c.px(24, 40, red[3])
    # Left & right lower compartments holding rolled blank paper tubes
    for sx0 in (7, 31):
        c.rect(sx0, 38, sx0 + 9, 42, dwd[1])
        for tx in range(sx0 + 1, sx0 + 8, 3):
            c.rect(tx, 39, tx + 1, 41, crm[5])
            c.px(tx, 39, wht[6])
            c.px(tx + 1, 41, kin[2])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w02-mkt-fruit — 48x32px (3x2, Class A)
# 복숭아·배·석류 담은 대나무 과일 좌판 — Slanted wooden market stand heaped with
# bright peaches, pears, and red pomegranates.
# ---------------------------------------------------------------------------
def make_mkt_fruit() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    ced = R["cedar"]
    kur = R["kuro"]
    pnk = R["pink"]
    red = R["red"]
    aka = R["aka"]
    org = R["orange"]
    crm = R["cream"]
    fol = R["foliage"]
    grn = R["green"]
    ink = R["ink"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 21.5, 2.3, kur[0])
    c.hline(4, 43, 29, kur[1])

    # --- 3/4 Slanted Bamboo & Timber Produce Stand Frame (x=3..44, y=3..29) ---
    c.rect(3, 4, 44, 22, dwd[0])
    # Rear elevated bamboo rail (y=3..5)
    c.rect(4, 3, 43, 5, dwd[0])
    c.hline(5, 42, 4, cha[6])
    for nx in range(10, 42, 7):
        c.px(nx, 4, wod[2])

    # Interior dark woven rattan bed + fresh green leaf lining inside 3 bins
    c.rect(5, 6, 42, 19, wod[1])
    for lx in range(6, 42, 3):
        c.px(lx, 7, fol[2])
        c.px(lx + 1, 18, fol[3])

    # --- Bin 1: Plump Longevity Peaches (복숭아, x=6..15, y=6..18) ---
    peaches = [
        (8, 8), (12, 8), (14, 9),
        (7, 12), (11, 11), (14, 13),
        (8, 16), (12, 15), (14, 17),
    ]
    for px_c, py_c in peaches:
        c.ellipse(px_c, py_c, 2.4, 2.2, red[1])
        c.ellipse(px_c, py_c, 1.7, 1.5, pnk[4])
        c.px(px_c - 1, py_c - 1, pnk[5])  # soft cream-pink highlight
        c.px(px_c, py_c - 1, red[3])      # rosy crimson peach crown blush
        c.px(px_c + 1, py_c, pnk[3])
    # Fresh green peach leaves tucked among peaches
    for lx, ly in ((6, 10), (10, 14), (15, 11), (6, 17)):
        c.px(lx, ly, grn[4])
        c.px(lx + 1, ly, fol[3])

    # --- Bin 2: Crisp Golden Asian Pears (배, x=18..29, y=6..18) ---
    pears = [
        (20, 8), (24, 8), (28, 8),
        (19, 12), (23, 11), (27, 12),
        (20, 16), (24, 15), (28, 16),
    ]
    for px_c, py_c in pears:
        c.ellipse(px_c, py_c, 2.4, 2.2, cha[2])
        c.ellipse(px_c, py_c, 1.7, 1.5, org[4])
        c.px(px_c - 1, py_c, org[5])
        c.px(px_c - 1, py_c - 1, cha[7])  # golden pear highlight
        c.px(px_c + 1, py_c + 1, cha[5])
        c.px(px_c, py_c - 2, dwd[1])      # tiny pear stem
    for lx, ly in ((22, 9), (26, 14), (18, 17)):
        c.px(lx, ly, grn[3])

    # --- Bin 3: Ruby Pomegranates (석류, x=32..41, y=6..18) ---
    poms = [
        (34, 8), (38, 8), (40, 10),
        (33, 12), (37, 12), (40, 14),
        (34, 16), (39, 16),
    ]
    for idx_p, (px_c, py_c) in enumerate(poms):
        c.ellipse(px_c, py_c, 2.4, 2.2, red[0])
        c.ellipse(px_c, py_c, 1.7, 1.5, red[2])
        c.px(px_c - 1, py_c - 1, red[4])
        c.px(px_c, py_c - 2, aka[4])      # pomegranate calyx crown
        # Make front-center pomegranates split open revealing glistening ruby aril seeds!
        if idx_p in (4, 6):
            c.rect(px_c - 1, py_c - 1, px_c + 1, py_c + 1, pnk[5])  # pale pith rind
            c.px(px_c - 1, py_c, red[4])
            c.px(px_c, py_c, red[3])
            c.px(px_c + 1, py_c - 1, red[5])
            c.px(px_c, py_c + 1, red[2])

    # --- Bamboo Partition Dividers & Front Bamboo Lip (3/4 perspective) ---
    for dx in (4, 16, 30, 42):
        c.line(dx + 1, 5, dx, 20, dwd[0])
        c.line(dx + 1, 5, dx + 1, 20, cha[6])
        c.px(dx + 1, 10, cha[3])
        c.px(dx + 1, 15, cha[3])
    # Front horizontal bamboo retaining rail (y=19..21)
    c.rect(3, 19, 44, 21, dwd[0])
    c.hline(4, 43, 20, cha[6])
    for nx in range(9, 42, 8):
        c.px(nx, 20, cha[3])

    # --- Woven Split-Bamboo Front Skirt & Timber Stand Legs (y=22..29) ---
    c.rect(5, 22, 42, 27, dwd[0])
    for sy in range(22, 27):
        for sx in range(6, 42):
            weave = cha[5] if ((sx + sy) % 2 == 0) else ced[3]
            if sy == 22:
                weave = cha[3]  # cast shadow under front tray lip
            c.px(sx, sy, weave)
    # Sturdy timber legs at corners & center
    for lx in (5, 23, 40):
        c.rect(lx, 22, lx + 2, 29, dwd[0])
        c.vline(lx + 1, 22, 28, flw[3])

    # Hanging wooden merchant price tag on front-right rail (x=35..38, y=21..26)
    c.rect(35, 21, 38, 26, dwd[0])
    c.rect(36, 22, 37, 25, crm[5])
    c.px(36, 23, ink[0])
    c.px(37, 24, red[3])

    # Small overflowing round rattan basket of peaches at front-left foot (x=2..10, y=22..29)
    c.ellipse(6.0, 26.0, 4.2, 3.0, dwd[0])
    c.ellipse(6.0, 26.5, 3.3, 2.1, cha[4])
    c.hline(4, 8, 27, cha[5])
    # Three small peaches heaped in the front floor basket
    for bx, by in ((5, 24), (7, 24), (6, 25)):
        c.px(bx, by, pnk[4])
        c.px(bx, by - 1, red[3])
    c.px(4, 25, grn[4])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w02-mkt-fish — 48x32px (3x2, Class A)
# 활어·잉어 담긴 나무 수조 어물전 — Wide shallow wooden fishmonger tubs filled
# with glistening carp and woven baskets.
# ---------------------------------------------------------------------------
def make_mkt_fish() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]
    wht = R["white"]
    org = R["orange"]
    red = R["red"]
    fol = R["foliage"]

    # Wet street contact shadow & dark damp puddle beneath duckboard
    c.ellipse(23.5, 27.0, 21.5, 3.5, kur[0])
    c.ellipse(16.0, 28.5, 12.0, 2.0, gls[0])
    c.px(8, 29, gls[3])
    c.px(27, 29, gls[3])

    # Slatted wet timber duckboard pallet under tubs (x=3..44, y=22..28)
    c.rect(3, 23, 44, 27, dwd[0])
    for px_s in range(4, 43, 4):
        c.rect(px_s, 24, px_s + 2, 26, wod[3])
        c.hline(px_s, px_s + 2, 24, flw[3])

    # --- Rear-Right Woven Bamboo Fish Creel Basket heaped with Silver Carp (x=30..44, y=2..14) ---
    c.ellipse(37.0, 9.5, 7.0, 4.5, dwd[0])
    # Basket front woven wall (y=8..14)
    for by in range(8, 14):
        for bx in range(31, 44):
            if c.get_alpha(bx, by) == 255:
                c.px(bx, by, cha[5] if (bx + by) % 2 == 0 else cha[3])
    # Basket interior lined with crushed green lotus leaves (y=4..10)
    c.ellipse(37.0, 7.0, 6.2, 3.5, dwd[0])
    c.ellipse(37.0, 7.0, 5.4, 2.8, fol[2])
    c.px(33, 7, fol[4])
    c.px(41, 6, fol[3])
    # Fresh gleaming silver fish piled atop lotus leaves
    c.line(33, 6, 38, 5, stl[5])
    c.line(33, 7, 38, 6, til[4])
    c.px(35, 5, wht[6])
    c.line(35, 8, 41, 7, stl[5])
    c.line(35, 9, 41, 8, til[3])
    c.px(38, 7, wht[6])
    c.px(41, 7, red[3])  # gill accent

    # Helper to draw a coopered 3/4 wooden water tub
    def draw_wood_tub(cx: float, cy: float, rx: float, ry: float, wall_h: int) -> None:
        # Lower front stave wall (cy .. cy + wall_h)
        for dy in range(wall_h, 0, -1):
            c.ellipse(cx, cy + dy, rx, ry, dwd[0])
        for y in range(int(cy), int(cy + ry + wall_h) + 1):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if c.get_alpha(x, y) == 255:
                    dx_n = (x - cx) / rx
                    if abs(dx_n) > 0.92:
                        col = dwd[0]
                    elif (x - int(cx)) % 4 == 0:
                        col = wod[2]  # vertical cedar stave seam
                    elif dx_n < -0.25:
                        col = cha[5]
                    elif dx_n < 0.35:
                        col = cha[4]
                    else:
                        col = cha[2]
                    c.px(x, y, col)
        # Braided dark bamboo / iron cooperage hoop around mid-wall
        hoop_y = cy + wall_h * 0.55
        for x in range(int(cx - rx), int(cx + rx) + 1):
            dx_n = (x - cx) / rx
            if abs(dx_n) <= 0.96:
                hy = int(round(hoop_y + math.sqrt(max(0.0, 1.0 - dx_n * dx_n)) * (ry * 0.82)))
                if 0 <= hy < c.h and c.get_alpha(x, hy) == 255:
                    c.px(x, hy, kur[1])
                    if dx_n < 0:
                        c.px(x, max(0, hy - 1), stl[3])

        # 3/4 Top wooden rim of tub
        c.ellipse(cx, cy, rx, ry, dwd[0])
        c.ellipse(cx, cy, rx - 0.9, ry - 0.8, cha[6])
        # Interior water basin
        c.ellipse(cx, cy + 0.3, rx - 2.1, ry - 1.7, gls[1])
        c.ellipse(cx - 0.3, cy + 0.5, rx - 2.9, ry - 2.2, gls[2])
        c.ellipse(cx - 0.5, cy + 0.6, rx - 4.2, ry - 3.0, tel[2])

    # --- Left Large Coopered Cedar Tub (cx=15.5, cy=13.5, rx=12.5, ry=7.2, wall_h=6) ---
    draw_wood_tub(15.5, 13.5, 12.5, 7.2, 6)
    # Swimming Golden-Red Carp 1 (curving upper-left to center)
    for fx, fy, fcol in (
        (9, 12, org[5]), (10, 12, org[5]), (11, 12, red[3]), (12, 13, org[4]),
        (13, 13, wht[5]), (14, 14, org[4]), (15, 14, red[3]), (16, 15, org[3]),
        (17, 15, org[5]), (18, 14, org[4]), (18, 16, org[4]),  # forked tail
    ):
        c.px(fx, fy, fcol)
    # Swimming Silver-Blue Carp 2 (lower-left heading right)
    for fx, fy, fcol in (
        (11, 16, til[4]), (12, 16, til[5]), (13, 16, wht[6]), (14, 17, til[4]),
        (15, 17, stl[4]), (10, 15, til[3]), (10, 17, til[3]),
    ):
        c.px(fx, fy, fcol)
    # Swimming Vermilion Koi 3 (upper-right)
    for fx, fy, fcol in (
        (18, 11, red[4]), (19, 11, org[5]), (20, 12, red[3]), (21, 12, org[4]), (22, 11, org[5]),
    ):
        c.px(fx, fy, fcol)
    # Crisp glistening water ripple highlights in large tub
    c.hline(11, 14, 10, gls[5])
    c.px(12, 10, gls[6])
    c.hline(19, 22, 15, gls[5])
    c.px(20, 15, wht[6])
    c.px(8, 14, gls[4])

    # Small wooden bailer scoop (바가지) resting on front-left rim of large tub
    c.ellipse(6.5, 18.0, 2.5, 1.8, dwd[0])
    c.ellipse(6.5, 18.0, 1.6, 1.1, cha[6])
    c.px(6, 18, gls[4])
    c.line(4, 19, 3, 20, cha[5])  # scoop handle

    # --- Right Medium Coopered Cedar Tub (cx=35.5, cy=18.0, rx=9.5, ry=5.4, wall_h=5) ---
    draw_wood_tub(35.5, 18.0, 9.5, 5.4, 5)
    # Live river carp & crucian carp in right tub
    for fx, fy, fcol in (
        (31, 17, til[5]), (32, 17, wht[6]), (33, 18, til[4]), (34, 18, stl[4]), (30, 18, til[3]),
        (36, 19, org[5]), (37, 19, red[3]), (38, 18, org[4]), (39, 18, org[5]),
    ):
        c.px(fx, fy, fcol)
    c.hline(33, 36, 16, gls[5])
    c.px(34, 16, gls[6])
    c.px(39, 20, gls[5])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w02-mkt-jade — 48x32px (3x2, Class A)
# 비취·옥패·노리개 붉은 비단 보석함 진열대 — Market jeweler counter displaying
# glowing green jade pendants on crimson velvet trays.
# ---------------------------------------------------------------------------
def make_mkt_jade() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    kur = R["kuro"]
    red = R["red"]
    aka = R["aka"]
    mpl = R["maple"]
    pnk = R["pink"]
    org = R["orange"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]
    wht = R["white"]
    crm = R["cream"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 21.0, 2.3, kur[0])
    c.hline(5, 42, 29, kur[1])

    # --- Rosewood & Vermilion-Lacquer Jeweler Counter (x=3..44, y=7..29) ---
    c.rect(3, 7, 44, 27, dwd[0])
    # 3/4 Polished Rosewood Tabletop (x=4..43, y=8..17)
    c.rect(4, 8, 43, 17, wod[3])
    c.hline(4, 42, 8, cha[5])
    c.hline(4, 43, 9, wod[4])
    c.hline(4, 43, 17, cha[4])  # front bevel molding

    # Front Carved Rosewood & Crimson-Lacquer Frieze (y=18..26)
    c.rect(5, 18, 42, 26, dwd[1])
    for px0 in (7, 25):
        c.rect(px0, 19, px0 + 15, 24, aka[1])
        c.frame(px0, 19, px0 + 15, 24, cha[3])
        c.px(px0 + 7, 21, org[5])  # gilt cloud medallion
        c.px(px0 + 8, 21, org[4])
    # Brass corner brackets & carved feet (y=26..29)
    for lx in (4, 22, 41):
        c.rect(lx, 26, lx + 2, 29, dwd[0])
        c.px(lx + 1, 27, cha[3])
        c.px(lx + 1, 28, org[4])  # brass foot cap

    # --- Left Gilded Display Tray with Crimson Velvet & Jade Pendants (x=6..23, y=8..16) ---
    c.rect(6, 8, 23, 16, dwd[0])
    c.frame(6, 8, 23, 16, cha[6])
    c.rect(7, 9, 22, 15, mpl[1])
    c.hline(7, 22, 9, red[1])  # inner tray rim shadow

    # 1) Carved emerald jade Bi-ring pendant (옥환, x=8..12, y=10..14) + dangling silk norigae tassel
    c.ellipse(10.0, 12.0, 2.2, 2.0, fol[3])
    c.px(9, 11, fol[6])
    c.px(10, 11, fol[5])
    c.px(10, 12, red[2])  # velvet showing through jade ring center!
    # Crimson & gold tassel draping over front edge of counter (x=10, y=15..21)
    c.px(10, 15, org[5])
    c.vline(10, 16, 20, red[4])
    c.px(9, 20, red[3])
    c.px(10, 21, org[5])

    # 2) Imperial jadeite rectangular waist plaque (옥패, x=14..17, y=10..14)
    c.rect(14, 10, 17, 14, fol[2])
    c.rect(14, 10, 16, 13, fol[5])
    c.px(14, 10, wht[6])  # translucent jadeite gleam
    c.px(15, 12, grn[4])
    c.px(15, 15, red[4])  # red silk cord knot

    # 3) Three colorful norigae ornaments (jade, amber, coral-pink, x=19..21, y=10..15)
    c.px(19, 10, tel[5])
    c.px(19, 11, fol[4])
    c.vline(19, 12, 14, red[4])
    c.px(20, 10, org[5])
    c.px(20, 11, org[4])
    c.vline(20, 12, 14, pnk[4])
    c.px(21, 10, pnk[5])
    c.px(21, 11, red[3])
    c.vline(21, 12, 14, org[5])

    # --- Right Open Hinged Rosewood & Crimson-Silk Jewelry Casket (보석함, x=26..41, y=2..16) ---
    # Raised open lid at rear (x=26..41, y=2..8)
    c.rect(26, 2, 41, 8, dwd[0])
    c.hline(27, 40, 2, cha[5])        # top edge of raised lid
    c.rect(27, 3, 40, 7, red[2])      # padded crimson silk inside lid
    c.rect(28, 4, 39, 6, red[3])
    c.px(29, 4, pnk[4])               # silk sheen inside lid
    c.px(33, 5, org[5])               # gold embroidered motif inside lid
    c.px(34, 5, org[4])
    # Brass hinges joining lid to casket
    c.px(28, 8, org[5])
    c.px(39, 8, org[5])

    # Casket lower velvet compartment box (x=26..41, y=8..16)
    c.rect(26, 8, 41, 16, dwd[0])
    c.rect(27, 9, 40, 14, mpl[1])
    c.vline(33, 9, 14, cha[5])        # golden wood compartment divider
    c.hline(27, 40, 15, aka[2])       # front face of jewel box
    c.px(33, 15, org[5])              # front gold lock clasp
    c.px(34, 15, org[4])

    # Left compartment of casket (x=28..32, y=10..13): glowing green jade bangle & cabochon
    c.ellipse(30.0, 11.5, 2.0, 1.6, fol[5])
    c.px(29, 10, wht[6])
    c.px(30, 11, mpl[1])
    c.px(32, 13, fol[4])
    # Right compartment of casket (x=35..39, y=10..13): white-jade / pearl drops & gold filigree
    c.px(35, 10, wht[6])
    c.px(36, 11, crm[5])
    c.px(38, 10, fol[6])
    c.px(39, 11, fol[4])
    c.px(36, 13, org[5])
    c.px(38, 13, org[4])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w02-mkt-fan — 48x32px (3x2, Class A)
# 종이접선·부채·비녀 잡화 좌판 — Colorful street merchant booth fanned out with
# painted folding fans and hairpins.
# ---------------------------------------------------------------------------
def make_mkt_fan() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    cha = R["cha"]
    kur = R["kuro"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    org = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    tel = R["teal"]
    gls = R["glass"]
    fol = R["foliage"]
    ink = R["ink"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 21.5, 2.3, kur[0])
    c.hline(4, 43, 29, kur[1])

    # --- 3/4 Table Counter Draped in Indigo Merchant Cloth (x=3..44, y=11..29) ---
    # Corner wooden legs peeking below cloth hem (y=26..29)
    for lx in (5, 40):
        c.rect(lx, 25, lx + 2, 29, dwd[0])
        c.vline(lx + 1, 26, 28, cha[4])

    c.rect(3, 11, 44, 26, nav[0])
    # 3/4 Horizontal cloth tabletop plane (y=12..18)
    c.rect(4, 12, 43, 18, nav[3])
    c.hline(4, 42, 12, blu[3])
    c.hline(4, 43, 18, blu[4])  # crisp front table fold highlight
    # Front hanging indigo cloth drape (y=19..25) with white-and-blue stencil border
    c.rect(4, 19, 43, 25, nav[1])
    for fx in range(6, 42, 4):
        c.vline(fx, 19, 25, nav[2])
    c.hline(4, 43, 24, blu[4])
    for bx in range(5, 43, 2):
        c.px(bx, 23, crm[5])

    # Rear Bamboo Display Riser Shelf (x=6..41, y=10..13)
    c.rect(6, 10, 41, 13, dwd[0])
    c.hline(7, 40, 11, cha[5])

    # Helper to draw an open semicircular painted folding fan (종이접선)
    def draw_open_fan(cx: int, cy: int, rx: int, ry: int, paper_cols: list[RGBA], rim_col: RGBA) -> None:
        for y in range(cy - ry - 1, cy + 1):
            for x in range(cx - rx - 1, cx + rx + 2):
                dx = (x - cx) / max(rx, 1)
                dy = (y - cy) / max(ry, 1)
                r2 = dx * dx + dy * dy
                if dy <= 0.05 and 0.10 <= r2 <= 1.05:
                    if r2 >= 0.86 or dy > -0.08:
                        c.px(x, y, dwd[0])
                    elif r2 >= 0.72:
                        c.px(x, y, rim_col)
                    else:
                        # Subtle pleated fan shading left-to-right
                        ang_idx = int((dx + 1.0) * 3.5)
                        col = paper_cols[0] if ang_idx % 2 == 0 else paper_cols[1]
                        c.px(x, y, col)
        # Converging bamboo fan ribs & bottom pivot
        for off in (-4, -2, 0, 2, 4):
            c.line(cx, cy, cx + off, cy - int(ry * 0.45), cha[5])
        c.rect(cx - 1, cy, cx + 1, cy + 1, dwd[0])
        c.px(cx, cy, org[5])

    # 1) Left Open Folding Fan: Crimson & Gold Peony Fan (cx=12, cy=12, rx=7, ry=7)
    draw_open_fan(12, 12, 7, 7, [red[3], red[2]], org[5])
    c.px(10, 8, org[5])
    c.px(12, 7, pnk[5])
    c.px(14, 8, org[4])

    # 2) Right Open Folding Fan: Jade-Teal & Azure Wave Fan (cx=36, cy=12, rx=7, ry=7)
    draw_open_fan(36, 12, 7, 7, [tel[4], gls[4]], blu[4])
    c.px(34, 8, gls[6])
    c.px(36, 7, wht[6])
    c.px(38, 8, tel[5])

    # 3) Center Grand Scholar Fan (drawn after side fans so it overlaps slightly in front: cx=24, cy=12, rx=8, ry=9)
    draw_open_fan(24, 12, 8, 9, [wht[6], crm[4]], cha[6])
    # Miniature ink plum branch & red blossoms painted across white paper fan
    c.line(21, 8, 26, 6, ink[1])
    c.px(22, 6, red[3])
    c.px(24, 5, pnk[4])
    c.px(26, 7, red[4])
    c.px(20, 7, red[3])  # artist seal

    # --- Front 3/4 Tabletop Items: Round Silk Court Fans & Velvet Hairpin Tray (y=13..18) ---
    # Left front: Two round silk court fans (단선, x=6..17, y=13..17)
    c.ellipse(9.0, 15.0, 2.8, 2.0, dwd[0])
    c.ellipse(9.0, 15.0, 2.0, 1.3, pnk[4])
    c.px(8, 15, red[3])
    c.line(6, 16, 5, 17, cha[6])  # handle

    c.ellipse(15.0, 15.5, 2.6, 1.8, dwd[0])
    c.ellipse(15.0, 15.5, 1.8, 1.1, fol[5])
    c.px(15, 15, wht[6])
    c.line(17, 16, 18, 17, cha[6])

    # Right front: Dark plum-velvet hairpin cushion tray (비녀 진열판, x=21..41, y=13..18)
    c.rect(21, 13, 41, 18, dwd[0])
    c.rect(22, 14, 40, 17, mpl[0])
    # 6 Ornate Hairpins (비녀 — gold/silver shafts + jade, coral, pearl, kingfisher heads)
    hairpins = [
        (24, org[4], fol[5]),
        (27, org[5], red[4]),
        (30, wht[5], gls[5]),
        (33, org[5], pnk[4]),
        (36, wht[5], fol[6]),
        (39, org[4], org[5]),
    ]
    for hx, shaft_col, gem_col in hairpins:
        c.px(hx, 14, gem_col)
        c.px(hx - 1, 14, wht[6] if gem_col != wht[5] else pnk[5])
        c.line(hx, 15, hx, 17, shaft_col)

    return c


# ---------------------------------------------------------------------------
# 8. mu-w02-mkt-mask — 48x48px (3x3, Class A)
# 경극 탈·종이 등롱 파는 축제 노점 — Festive wooden stall hung with painted
# opera masks and bright paper lanterns.
# ---------------------------------------------------------------------------
def make_mkt_mask() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    flw = R["floorwood"]
    cha = R["cha"]
    kur = R["kuro"]
    kaw = R["kawara"]
    red = R["red"]
    aka = R["aka"]
    org = R["orange"]
    pnk = R["pink"]
    blu = R["blue"]
    nav = R["navy"]
    fol = R["foliage"]
    wht = R["white"]
    crm = R["cream"]
    ink = R["ink"]

    # Ground contact shadow
    c.ellipse(23.5, 44.0, 21.5, 2.6, kur[0])
    c.hline(4, 43, 45, kur[1])

    # --- Stall Timber Frame & Dark Slatted Backing Board ---
    # Two stout red-lacquered main pillars (x=11..13 and x=34..36, y=10..30) + outer eaves posts
    for px0 in (4, 42):
        c.rect(px0, 10, px0 + 1, 30, dwd[0])
        c.vline(px0 + 1, 10, 29, cha[3])
    c.rect(12, 10, 35, 30, dwd[0])
    c.rect(14, 11, 33, 29, dwd[1])
    for sy in range(13, 29, 4):
        c.hline(14, 33, sy, dwd[0])
    # Red-lacquered inner stall pillars
    for px0 in (11, 34):
        c.rect(px0, 10, px0 + 2, 30, dwd[0])
        c.vline(px0 + 1, 10, 29, aka[3])

    # --- 3/4 Pitched Shingle Eaves Roof & Festive Red Bunting (x=2..45, y=2..11) ---
    c.rect(4, 2, 43, 4, dwd[0])
    c.hline(5, 42, 3, cha[5])  # timber ridge beam
    for ry in range(4, 10):
        pad = 1 if ry < 6 else 0
        xl, xr = 2 + pad, 45 - pad
        c.hline(xl, xr, ry, kaw[0])
        base = kaw[3] if ry < 7 else kaw[2]
        for tx in range(xl + 1, xr):
            col = kaw[4] if (ry == 5 and tx % 4 != 0) else (kaw[1] if tx % 4 == 0 else base)
            c.px(tx, ry, col)
    # Festive crimson silk swag bunting & gold tassels along eaves (y=9..11)
    for bx in range(3, 45):
        sag = 10 if (bx % 8) in (0, 7) else 11
        c.vline(bx, 9, sag, red[3])
        if (bx % 8) == 0:
            c.px(bx, 10, org[5])
            c.px(bx, 11, org[4])

    # --- Pair of Glowing Hanging Paper Lanterns under Left & Right Eaves ---
    def draw_paper_lantern(cx: float, cy: float, is_crimson: bool) -> None:
        icx = int(round(cx))
        # Hanging cord
        c.vline(icx, 11, int(cy - 5), cha[5])
        # Lantern paper body
        c.ellipse(cx, cy, 3.8, 4.4, red[0] if is_crimson else org[0])
        c.ellipse(cx, cy, 3.0, 3.6, red[3] if is_crimson else org[3])
        c.ellipse(cx, cy, 2.1, 2.5, org[4] if is_crimson else org[5])
        c.rect(icx - 1, int(cy - 1), icx + 1, int(cy + 1), org[5] if is_crimson else cha[7])
        c.px(icx, int(cy), crm[6])  # bright glowing candle core!
        # Horizontal bamboo rib lines across paper lantern
        c.hline(icx - 2, icx + 2, int(cy - 2), red[2] if is_crimson else org[3])
        c.hline(icx - 2, icx + 2, int(cy + 2), red[2] if is_crimson else org[3])
        # Darkwood & gold top/bottom caps + hanging silk tassel
        c.hline(icx - 1, icx + 1, int(cy - 4), dwd[0])
        c.hline(icx - 1, icx + 1, int(cy + 4), dwd[0])
        c.px(icx, int(cy + 5), org[5])
        c.vline(icx, int(cy + 6), int(cy + 8), red[3] if not is_crimson else org[4])

    draw_paper_lantern(7.5, 17.0, True)
    draw_paper_lantern(40.5, 17.0, False)

    # --- Four Expressive Painted Opera Masks (경극 탈 / 臉譜) on Backing Board ---
    def draw_opera_mask(mx: int, my: int, face_hi: RGBA, face_mid: RGBA, brow_col: RGBA, mark_col: RGBA) -> None:
        # Mask oval silhouette (6x7px)
        c.rect(mx + 1, my, mx + 4, my + 6, dwd[0])
        c.rect(mx, my + 1, mx + 5, my + 5, dwd[0])
        # Painted face fill
        c.rect(mx + 1, my + 1, mx + 4, my + 5, face_mid)
        c.hline(mx + 1, mx + 3, my + 1, face_hi)
        # Bold sweeping opera brows
        c.px(mx + 1, my + 2, brow_col)
        c.px(mx + 4, my + 2, brow_col)
        # Pierced dark eye slits
        c.px(mx + 1, my + 3, ink[0])
        c.px(mx + 4, my + 3, ink[0])
        # Forehead & mouth paint markings
        c.px(mx + 2, my + 1, mark_col)
        c.px(mx + 3, my + 1, mark_col)
        c.hline(mx + 2, mx + 3, my + 5, mark_col)

    # Top-Left: Crimson Guan Hero Mask
    draw_opera_mask(15, 12, red[4], red[2], wht[6], org[5])
    # Top-Right: Black-and-White Fierce Zhang Mask
    draw_opera_mask(27, 12, wht[6], wht[4], kur[1], red[3])
    # Bottom-Left: Indigo-Blue Judge/Hero Mask
    draw_opera_mask(15, 21, blu[4], blu[2], wht[6], red[3])
    # Bottom-Right: Golden Monkey-King / Spirit Mask
    draw_opera_mask(27, 21, org[5], org[4], red[3], fol[4])

    # Central braided auspicious red knot charm hanging between the 4 masks (x=23..24, y=13..26)
    c.vline(23, 12, 26, red[3])
    c.vline(24, 12, 26, red[2])
    c.rect(22, 17, 25, 20, red[3])
    c.px(23, 18, org[5])
    c.px(24, 19, org[5])
    c.px(23, 27, org[5])

    # --- Front 3/4 Festival Counter (x=4..43, y=29..44) ---
    c.rect(4, 29, 43, 37, dwd[0])
    # Lit 3/4 timber tabletop (y=30..35)
    c.rect(5, 30, 42, 35, flw[3])
    c.hline(5, 41, 30, flw[5])
    c.hline(5, 42, 36, cha[3])

    # Festive crimson brocade table runner down center (x=17..30, y=30..43)
    c.rect(17, 30, 30, 36, red[2])
    c.vline(17, 30, 36, org[4])
    c.vline(30, 30, 36, org[4])

    # Items displayed on 3/4 counter:
    # Left: White Fox/Spirit mask lying in 3/4 tilt (x=7..13, y=31..35)
    c.ellipse(10.0, 33.0, 3.0, 2.0, dwd[0])
    c.ellipse(10.0, 33.0, 2.2, 1.3, wht[6])
    c.px(8, 31, red[3])   # left fox ear tip
    c.px(12, 31, red[3])  # right fox ear tip
    c.px(9, 33, ink[0])
    c.px(11, 33, ink[0])

    # Center: Two glowing miniature lotus tabletop lanterns (x=20..27, y=31..35)
    for lx_c, lcol in ((21, pnk[4]), (26, org[5])):
        c.ellipse(lx_c, 33.0, 2.0, 1.6, red[1])
        c.rect(lx_c - 1, 32, lx_c + 1, 33, lcol)
        c.px(lx_c, 32, crm[6])

    # Right: Jade-Green Nuo Demon mask with gold horns (x=34..40, y=31..35)
    c.ellipse(37.0, 33.0, 3.0, 2.0, dwd[0])
    c.ellipse(37.0, 33.0, 2.2, 1.3, fol[4])
    c.px(35, 31, org[5])  # left gold horn
    c.px(39, 31, org[5])  # right gold horn
    c.px(36, 33, ink[0])
    c.px(38, 33, ink[0])

    # Front wooden stall skirt & festive red diamond '福' plaque (y=37..44)
    c.rect(6, 37, 41, 43, dwd[0])
    c.rect(7, 38, 40, 42, cha[2])
    for sx in range(9, 39, 4):
        c.vline(sx, 38, 42, dwd[1])
    # Red festive diamond banner on front center
    for dy in range(-3, 4):
        span = 3 - abs(dy)
        c.hline(24 - span, 24 + span, 40 + dy, red[3])
    c.px(24, 40, org[5])
    c.px(23, 39, org[4])
    c.px(25, 41, org[4])

    # Corner legs
    for fx in (5, 40):
        c.rect(fx, 42, fx + 2, 44, dwd[0])
        c.px(fx + 1, 43, cha[3])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w02-mkt-cart — 48x32px (3x2, Class A)
# 비단 꾸러미 실은 외바퀴 손수레(독륜거) — Traditional Chinese single-wheel
# wooden pushcart stacked with tied cloth bundles.
# ---------------------------------------------------------------------------
def make_mkt_cart() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    aka = R["aka"]
    org = R["orange"]
    tel = R["teal"]
    fol = R["foliage"]
    pnk = R["pink"]
    crm = R["cream"]
    kin = R["kinari"]

    # Ground contact shadow beneath wheel and rear resting legs
    c.ellipse(21.0, 28.5, 9.5, 2.0, kur[0])
    c.ellipse(34.5, 28.0, 5.5, 1.8, kur[0])
    c.hline(13, 38, 29, kur[1])

    # --- Far-Side Push Handle & Rear Leg (drawn first for 3/4 depth) ---
    c.line(35, 16, 44, 14, dwd[0])
    c.line(35, 17, 44, 15, cha[4])
    # Far resting leg
    c.line(32, 19, 34, 26, dwd[0])
    c.line(33, 19, 35, 26, wod[3])

    # --- Central Heavy Spoked Wooden Wheel (獨輪車, cx=21.0, cy=22.5, rx=6.5, ry=6.0) ---
    c.ellipse(21.0, 22.5, 6.6, 6.1, kur[0])
    c.ellipse(21.0, 22.5, 5.7, 5.2, stl[3])   # iron tire rim
    c.ellipse(21.0, 22.5, 4.9, 4.4, cha[4])   # hardwood felloe
    c.ellipse(21.0, 22.5, 3.6, 3.2, kur[0])   # hollow spoke space
    # Clear interior of wheel above ground shadow for crisp spoke silhouette
    for wy in range(18, 27):
        for wx in range(17, 26):
            dx = (wx - 21.0) / 3.4
            dy = (wy - 22.5) / 3.0
            if dx * dx + dy * dy < 0.92:
                c.px(wx, wy, kur[1] if wy >= 26 else None)
    # 8 Wooden wheel spokes + iron hub
    for sx, sy in ((21, 18), (21, 27), (17, 22), (25, 22), (18, 20), (24, 25), (24, 20), (18, 25)):
        c.line(21, 22, sx, sy, cha[5])
    c.rect(20, 21, 22, 23, kur[1])
    c.px(21, 22, stl[5])

    # --- Stacked Tied Silk & Cloth Merchant Bundles atop Cart Bed (x=7..35, y=4..19) ---
    def draw_cloth_bundle(bx0: int, by0: int, bw: int, bh: int, ramp: list[RGBA], rope_col: RGBA) -> None:
        n = len(ramp)
        c.rect(bx0, by0, bx0 + bw - 1, by0 + bh - 1, ramp[0])
        c.px(bx0, by0, None)
        c.px(bx0 + bw - 1, by0, None)
        c.hline(bx0 + 1, bx0 + bw - 2, by0, ramp[0])
        c.vline(bx0, by0 + 1, by0 + bh - 2, ramp[0])
        c.vline(bx0 + bw - 1, by0 + 1, by0 + bh - 2, ramp[0])
        # Plump 3/4 fabric shading
        c.rect(bx0 + 1, by0 + 1, bx0 + bw - 2, by0 + bh - 2, ramp[min(2, n - 1)])
        c.rect(bx0 + 1, by0 + 1, bx0 + bw - 3, by0 + (bh // 2), ramp[min(3, n - 1)])
        c.hline(bx0 + 2, bx0 + bw - 4, by0 + 1, ramp[min(4, n - 1)])
        c.hline(bx0 + 1, bx0 + bw - 2, by0 + bh - 2, ramp[min(1, n - 1)])
        # Criss-cross hemp binding ropes & knot
        mx = bx0 + bw // 2
        my = by0 + bh // 2
        c.vline(mx, by0 + 1, by0 + bh - 2, rope_col)
        if bw >= 10:
            c.vline(bx0 + 3, by0 + 1, by0 + bh - 2, rope_col)
            c.vline(bx0 + bw - 4, by0 + 1, by0 + bh - 2, rope_col)
        c.hline(bx0 + 1, bx0 + bw - 2, my, rope_col)
        c.px(mx, my, crm[6])  # bright hemp knot

    # Lower-left large indigo cloth bale (x=7..18, y=11..18)
    draw_cloth_bundle(7, 11, 12, 8, nav, cha[7])
    # Lower-right rich crimson silk bale (x=21..34, y=11..18)
    draw_cloth_bundle(21, 11, 14, 8, red, cha[7])
    # Upper-left saffron-gold brocade bundle (x=9..20, y=5..11)
    draw_cloth_bundle(9, 5, 12, 7, org, kin[5])
    # Upper-right emerald-teal silk bundle (x=20..32, y=5..12)
    draw_cloth_bundle(20, 5, 13, 8, tel, cha[7])
    # Tucked rolled pink & cream silk bolt ends protruding at front-left (x=5..9, y=13..16)
    c.ellipse(7.0, 14.5, 2.2, 1.8, pnk[1])
    c.px(6, 14, pnk[4])
    c.px(7, 14, crm[6])

    # Main hemp lashing rope strapping entire cargo stack down to cart frame
    c.line(15, 5, 16, 19, cha[6])
    c.line(26, 5, 27, 19, cha[6])

    # --- Near-Side 3/4 Timber Wheelbarrow Frame, Wheel Arch, Handle & Support Leg ---
    # Front nose bumper (x=4..8, y=17..20)
    c.rect(4, 17, 7, 20, dwd[0])
    c.hline(5, 7, 18, cha[5])
    c.px(5, 19, cha[3])

    # Longitudinal near-side timber beam & slatted bed skirt (x=6..37, y=18..21)
    c.rect(6, 18, 37, 21, dwd[0])
    c.hline(7, 36, 19, cha[5])
    c.hline(7, 36, 20, cha[3])
    # Elevated timber wheel-housing arch straddling center wheel (x=16..26, y=14..18)
    c.frame(16, 14, 26, 18, dwd[0])
    c.hline(17, 25, 15, cha[5])
    c.vline(17, 15, 18, cha[4])
    c.vline(25, 15, 18, cha[3])
    # Iron axle bracket bolting wheel to frame at (21, 21..22)
    c.rect(20, 20, 22, 22, kur[1])
    c.px(21, 21, stl[5])

    # Near-side wooden push handle extending right (x=36..45, y=18..21)
    c.line(36, 18, 45, 17, dwd[0])
    c.line(36, 19, 45, 18, cha[6])
    c.line(36, 20, 45, 19, cha[4])
    c.line(36, 21, 45, 20, dwd[0])
    c.vline(45, 17, 20, dwd[0])

    # Near-side V-braced wooden resting leg (x=31..37, y=21..28)
    c.line(32, 21, 34, 28, dwd[0])
    c.line(33, 21, 35, 28, cha[5])
    c.line(34, 21, 36, 28, dwd[0])
    c.line(37, 21, 35, 27, cha[3])  # diagonal brace strut
    c.line(38, 21, 36, 27, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w02-mkt-pave — 48x32px (3x2, Class C, decal)
# 저잣거리 닳은 청석 시장 보도(바닥) — Walkable worn market street cobblestones
# scattered with a few fallen petals.
# ---------------------------------------------------------------------------
def make_mkt_pave() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    flg = R["flagstone"]
    stn = R["stone"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    mos = R["moss"]
    pnk = R["pink"]
    mpl = R["maple"]

    # Helper to draw a flat weathered bluestone slab / cobble (no 3D vertical wall, no drop shadow!)
    def draw_flat_stone(x0: int, y0: int, x1: int, y1: int, tone: int = 0) -> None:
        # Recessed slate mortar joint border
        c.rect(x0, y0, x1, y1, flg[1])
        # Rounded cobble corners
        c.px(x0, y0, None if (y0 <= 3 or y0 >= 27) else flg[1])
        if x1 - x0 >= 4 and y1 - y0 >= 3:
            base = flg[3] if tone == 0 else (kaw[4] if tone == 1 else ibu[4])
            hi = flg[4] if tone == 0 else (kaw[5] if tone == 1 else stn[4])
            shd = flg[2] if tone == 0 else (kaw[3] if tone == 1 else ibu[3])
            c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, base)
            # Soft top-left worn stone bevel
            c.hline(x0 + 1, x1 - 2, y0 + 1, hi)
            c.vline(x0 + 1, y0 + 1, y1 - 2, hi)
            # Subtle right/bottom worn edge
            c.hline(x0 + 2, x1 - 1, y1 - 1, shd)
            c.vline(x1 - 1, y0 + 2, y1 - 1, shd)
            # Gentle surface grain / wheel-wear polish speckle
            mx = (x0 + x1) // 2
            my = (y0 + y1) // 2
            c.px(mx, my, hi if (x0 + y0) % 2 == 0 else shd)

    # 1) Upper Curb Row of Irregular Rounded River Cobbles (y=2..8, organic staggered top border)
    top_cobbles = [
        (4, 3, 10, 8, 2),
        (10, 2, 17, 8, 0),
        (17, 3, 24, 8, 1),
        (24, 2, 31, 8, 2),
        (31, 3, 38, 8, 0),
        (38, 2, 44, 8, 1),
    ]
    for x0, y0, x1, y1, tn in top_cobbles:
        draw_flat_stone(x0, y0, x1, y1, tn)

    # 2) Upper-Middle Row of Broad Dressed Jiangnan Bluestone Flagstones (y=8..16)
    mid_top_slabs = [
        (2, 8, 13, 16, 1),
        (13, 8, 26, 16, 0),
        (26, 8, 37, 16, 1),
        (37, 8, 45, 16, 2),
    ]
    for x0, y0, x1, y1, tn in mid_top_slabs:
        draw_flat_stone(x0, y0, x1, y1, tn)

    # 3) Lower-Middle Row of Staggered Worn Flagstones (y=16..24)
    mid_bot_slabs = [
        (3, 16, 11, 24, 0),
        (11, 16, 22, 24, 1),
        (22, 16, 34, 24, 0),
        (34, 16, 46, 24, 1),
    ]
    for x0, y0, x1, y1, tn in mid_bot_slabs:
        draw_flat_stone(x0, y0, x1, y1, tn)

    # 4) Lower Curb Row of Irregular River Cobbles (y=24..29, organic staggered bottom border)
    bot_cobbles = [
        (5, 24, 12, 29, 2),
        (12, 24, 19, 30, 0),
        (19, 24, 27, 29, 1),
        (27, 24, 35, 30, 2),
        (35, 24, 43, 29, 0),
    ]
    for x0, y0, x1, y1, tn in bot_cobbles:
        draw_flat_stone(x0, y0, x1, y1, tn)

    # Trim outer corner pixels along perimeter for organic weathered stone silhouette
    for tx, ty in (
        (4, 3), (10, 2), (17, 2), (24, 2), (31, 2), (38, 2), (44, 2),
        (2, 8), (2, 16), (45, 8), (46, 16), (46, 24),
        (5, 29), (12, 30), (19, 30), (27, 30), (35, 30), (43, 29),
    ):
        c.px(tx, ty, None)

    # Subtle weathered hairline cracks across two old flagstones
    c.line(16, 11, 19, 13, flg[2])
    c.px(18, 12, flg[1])
    c.line(27, 19, 30, 21, flg[2])
    c.px(28, 20, flg[1])

    # Tiny damp moss tufts nestled in 3 stone-joint intersections
    for mx, my in ((13, 8), (34, 16), (19, 24)):
        c.px(mx, my, mos[2])
        c.px(mx + 1, my, mos[3])
        c.px(mx, my + 1, mos[3])

    # Scattered fallen peach/plum blossom petals resting flat on the bluestones
    petals = [
        (8, 12, pnk[4], pnk[5]),
        (15, 20, pnk[3], pnk[4]),
        (23, 11, pnk[4], pnk[5]),
        (31, 13, mpl[4], pnk[4]),
        (39, 20, pnk[4], pnk[5]),
        (25, 26, pnk[3], pnk[4]),
    ]
    for px_p, py_p, col_a, col_b in petals:
        c.px(px_p, py_p, col_a)
        c.px(px_p + 1, py_p, col_b)

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w02-mkt-silk", 3, 3, "Class A", make_mkt_silk),
    ("mu-w02-mkt-antq", 3, 3, "Class A", make_mkt_antq),
    ("mu-w02-mkt-art", 3, 3, "Class A", make_mkt_art),
    ("mu-w02-mkt-fruit", 3, 2, "Class A", make_mkt_fruit),
    ("mu-w02-mkt-fish", 3, 2, "Class A", make_mkt_fish),
    ("mu-w02-mkt-jade", 3, 2, "Class A", make_mkt_jade),
    ("mu-w02-mkt-fan", 3, 2, "Class A", make_mkt_fan),
    ("mu-w02-mkt-mask", 3, 3, "Class A", make_mkt_mask),
    ("mu-w02-mkt-cart", 3, 2, "Class A", make_mkt_cart),
    ("mu-w02-mkt-pave", 3, 2, "Class C (decal)", make_mkt_pave),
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
        "Murim Wuxia mu02_inn_teahouse_market - Batch mu02_b06 Market Silk, Antiques & Art Stalls (4x QA + 1x | murim-wuxia.json)",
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
