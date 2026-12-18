#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000 — Batch c07_b06
(백화점 명품·보석·화장품·드럭스토어 10종)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 #000000)
Perspective: Strict Form-Class A/B/C 3/4 top-down orthographic projection.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        """Inclusive rectangle [x0..x1] x [y0..y1]."""
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        c: tuple[int, int, int, int],
    ) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, stem: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{stem}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c07-jewelry-glass-cnt (3x2 = 48x32, Class A)
# Luxury champagne-gold and velvet glass jewelry counter illuminated with
# sparkling diamond rings, necklaces, and watches
# ---------------------------------------------------------------------------
def gen_jewelry_glass_cnt() -> tuple[str, str, Canvas]:
    c = Canvas(48, 32)
    yel = R["yellow"]
    crm = R["cream"]
    gls = R["glass"]
    wht = R["white"]
    nav = R["navy"]
    mpl = R["maple"]
    kur = R["kuro"]
    pav = R["pavement"]
    stl = R["steel"]
    grn = R["green"]
    red = R["red"]
    wod = R["wood"]

    # Ground shadow (bottom + right-bottom)
    c.rect(3, 29, 46, 30, pav[0])
    c.vline(46, 8, 29, pav[1])
    c.set(2, 29, pav[1])
    c.set(45, 30, pav[0])

    # Outer vertical silhouette x=2..45, y=4..28 (strictly rectangular Class A)
    c.rect(2, 4, 45, 28, yel[0])

    # --- Top 3/4 Glass Deck (y=4..11, 8px deep!) ---
    c.hline(2, 45, 4, yel[1])
    c.hline(3, 44, 5, yel[4])
    c.set(3, 5, yel[5])
    c.vline(2, 5, 11, yel[1])
    c.vline(3, 5, 11, yel[4])
    c.vline(44, 5, 11, yel[2])
    c.vline(45, 5, 11, yel[0])

    # Illuminated top glass interior (x=4..43, y=6..10)
    c.rect(4, 6, 43, 10, gls[4])
    c.hline(4, 43, 6, gls[5])

    # Left top pad: Deep navy velvet pad (x=5..15, y=6..10) with diamond rings
    c.rect(5, 6, 15, 10, nav[1])
    c.rect(6, 7, 14, 9, nav[2])
    c.set(8, 8, yel[4])
    c.set(9, 8, yel[3])
    c.set(8, 7, wht[6])
    c.set(9, 7, gls[6])
    c.set(12, 8, yel[4])
    c.set(12, 7, grn[4])
    c.set(13, 7, wht[6])

    # Center top pad: Burgundy velvet necklace bust pad (x=18..29, y=6..10)
    c.rect(18, 6, 29, 10, mpl[1])
    c.rect(19, 7, 28, 9, mpl[2])
    for dx, dy in [(20, 7), (21, 8), (22, 8), (23, 9), (24, 9), (25, 8), (26, 8), (27, 7)]:
        c.set(dx, dy, wht[5])
    c.set(23, 8, wht[6])
    c.set(24, 9, gls[6])
    c.set(21, 7, yel[5])

    # Right top pad: Charcoal watch cushion pad (x=32..42, y=6..10)
    c.rect(32, 6, 42, 10, kur[1])
    c.rect(33, 7, 41, 9, kur[2])
    c.vline(35, 7, 9, yel[3])
    c.set(35, 8, wht[6])
    c.set(36, 8, yel[4])
    c.vline(39, 7, 9, stl[5])
    c.set(39, 8, nav[2])
    c.set(40, 8, wht[6])

    # Crisp diagonal top glass gleam lines
    for gx, gy in [(16, 6), (15, 7), (14, 8), (30, 6), (29, 7), (28, 8)]:
        c.set(gx, gy, gls[6])
    c.set(16, 7, wht[6])

    # --- Front Glass Edge & Brass Cornice (y=11..13) ---
    c.hline(3, 44, 11, gls[6])
    c.set(3, 11, wht[6])
    c.hline(2, 45, 12, yel[4])
    c.hline(3, 25, 12, yel[5])
    c.set(2, 12, yel[1])
    c.set(45, 12, yel[1])
    c.hline(3, 44, 13, yel[5])  # warm LED under-frame strip

    # --- Front Vitrine Glass Display (y=14..21, 8px tall showcase!) ---
    c.rect(3, 14, 44, 20, gls[2])
    c.hline(3, 44, 14, gls[4])
    c.hline(3, 44, 21, crm[4])  # lit interior shelf floor

    # Vertical brass mullions (x=2..3, x=16, x=31, x=44..45)
    c.vline(2, 13, 22, yel[0])
    c.vline(3, 13, 21, yel[3])
    c.vline(16, 13, 21, yel[3])
    c.vline(31, 13, 21, yel[3])
    c.vline(44, 13, 21, yel[2])
    c.vline(45, 13, 22, yel[0])

    # Left bay (x=4..15): Tiered velvet ring risers & ruby/sapphire gems
    c.rect(5, 19, 14, 20, nav[1])
    c.rect(6, 17, 10, 18, nav[2])
    c.set(7, 16, wht[6])
    c.set(7, 17, yel[4])
    c.set(9, 16, red[4])
    c.set(9, 17, yel[4])
    c.rect(11, 18, 14, 19, mpl[2])
    c.set(12, 17, gls[6])
    c.set(13, 17, wht[6])
    c.set(5, 15, wht[6])
    c.set(6, 16, gls[6])

    # Center bay (x=17..30): Sculpted dark-velvet necklace bust with sparkling diamond collier!
    c.rect(22, 15, 25, 16, mpl[2])  # bust neck
    c.rect(21, 17, 26, 20, mpl[1])  # bust shoulders
    c.vline(21, 17, 19, mpl[3])
    # Sparkling gold & diamond collier on bust
    c.set(22, 16, yel[4])
    c.set(25, 16, yel[4])
    c.set(22, 17, wht[6])
    c.set(25, 17, wht[6])
    c.set(23, 18, wht[6])
    c.set(24, 18, yel[5])
    c.set(23, 19, gls[6])  # sapphire/diamond drop pendant
    # Flanking open cream/gold ring boxes
    c.rect(18, 18, 19, 20, crm[5])
    c.set(18, 18, wht[6])
    c.set(19, 19, yel[4])
    c.rect(28, 18, 29, 20, crm[5])
    c.set(28, 18, yel[5])
    c.set(29, 19, red[3])
    c.set(18, 15, wht[6])
    c.set(19, 16, gls[6])

    # Right bay (x=32..43): 3 Luxury watch C-stands
    for wx, band_c, dial_c in [(34, yel[4], wht[6]), (38, stl[5], nav[2]), (41, yel[4], kur[0])]:
        c.rect(wx, 17, wx + 1, 20, kur[2])
        c.rect(wx, 16, wx + 1, 18, band_c)
        c.set(wx, 17, dial_c)
        c.set(wx + 1, 16, wht[6])
    c.set(33, 15, wht[6])
    c.set(34, 16, gls[6])

    # --- Lower Champagne-Marble & Brass Plinth (y=22..28) ---
    c.hline(2, 45, 22, yel[3])
    c.hline(3, 30, 22, yel[4])
    c.hline(3, 44, 23, yel[1])

    c.rect(3, 24, 44, 27, crm[4])
    c.hline(3, 44, 24, crm[5])
    for fx in range(5, 43, 3):
        c.vline(fx, 24, 27, crm[3])
    c.rect(37, 24, 44, 27, crm[3])
    for fx in range(38, 44, 3):
        c.vline(fx, 24, 27, crm[2])

    c.box(20, 24, 27, 26, yel[2], yel[4])
    c.hline(21, 26, 25, yel[5])
    c.set(22, 25, yel[1])
    c.set(25, 25, yel[1])

    c.hline(2, 45, 28, wod[0])
    c.rect(3, 28, 6, 28, yel[3])
    c.rect(41, 28, 44, 28, yel[2])

    return ("mo2k-c07-jewelry-glass-cnt", "A", c)


# ---------------------------------------------------------------------------
# 2. mo2k-c07-cosmetic-tester-b (3x2 = 48x32, Class B)
# Bright glowing beauty-store cosmetics display lined with lipsticks,
# eyeshadow palettes, skincare pumps, and tiny mirrors
# ---------------------------------------------------------------------------
def gen_cosmetic_tester_b() -> tuple[str, str, Canvas]:
    c = Canvas(48, 32)
    wht = R["white"]
    cwh = R["coolwhite"]
    pnk = R["pink"]
    red = R["red"]
    mpl = R["maple"]
    brk = R["brick"]
    org = R["orange"]
    yel = R["yellow"]
    tel = R["teal"]
    grn = R["green"]
    gls = R["glass"]
    kur = R["kuro"]
    stl = R["steel"]
    crm = R["cream"]
    cha = R["cha"]
    pav = R["pavement"]

    # Ground drop shadow
    c.rect(3, 29, 46, 30, pav[0])
    c.vline(46, 5, 29, pav[1])

    # Flush outer vertical unit (x=2..45): Class B slim 2px upper mirror backboard + deep 7px tester deck!
    # --- Class B Slim Upper Lighted Mirror & Beauty Backboard (x=2..45, y=2..9) ---
    c.rect(2, 2, 45, 9, kur[0])
    c.hline(3, 44, 2, kur[4])
    c.hline(3, 44, 3, kur[2])
    c.vline(3, 3, 9, kur[2])
    c.vline(44, 3, 9, kur[1])

    # Left lighted vanity mirror (x=5..16, y=4..9)
    c.box(5, 4, 16, 9, wht[6], gls[5])
    c.rect(6, 5, 15, 8, gls[6])
    for mx, my in [(7, 5), (8, 5), (6, 6), (7, 6), (12, 6), (11, 7), (10, 8)]:
        c.set(mx, my, wht[6])
    c.rect(13, 5, 15, 7, gls[4])

    # Center glowing K-beauty brand poster (x=18..29, y=4..9)
    c.rect(18, 4, 29, 9, pnk[3])
    c.rect(19, 4, 28, 7, pnk[4])
    c.hline(19, 28, 4, pnk[5])
    c.rect(20, 5, 21, 8, wht[6])
    c.set(20, 5, yel[4])
    c.hline(23, 27, 5, wht[6])
    c.hline(23, 26, 7, pnk[5])

    # Right lighted vanity mirror (x=31..42, y=4..9)
    c.box(31, 4, 42, 9, wht[6], gls[5])
    c.rect(32, 5, 41, 8, gls[6])
    for mx, my in [(33, 5), (34, 5), (32, 6), (38, 5), (37, 6), (36, 7)]:
        c.set(mx, my, wht[6])
    c.rect(39, 6, 41, 8, gls[4])

    # --- Class B Deep Lower Counter Body (x=2..45, y=10..28) ---
    # Generous 7px 3/4 backlit acrylic tester deck (y=10..16)!
    c.rect(2, 10, 45, 28, cwh[0])
    c.rect(3, 10, 44, 16, wht[5])
    c.hline(3, 44, 10, wht[6])
    c.vline(17, 10, 16, cwh[3])
    c.vline(31, 10, 16, cwh[3])

    # Zone 1 (x=4..16, y=10..15): Acrylic lipstick & lip-tint tester grid (2 rows of 5!)
    lip_shades_back = [red[3], pnk[3], mpl[4], org[3], brk[4]]
    lip_shades_front = [pnk[4], red[4], mpl[3], red[2], org[4]]
    c.rect(4, 11, 14, 15, cwh[4])
    for i, col in enumerate(lip_shades_back):
        lx = 5 + i * 2
        c.set(lx, 10, col)
        c.set(lx, 11, kur[1])
    for i, col in enumerate(lip_shades_front):
        lx = 5 + i * 2
        c.set(lx, 13, col)
        c.set(lx, 14, yel[3] if i % 2 == 0 else kur[2])
    # Tiny tilted chrome hand-mirror on tester corner (x=15..16, y=11..15)
    c.rect(15, 11, 16, 13, stl[4])
    c.set(15, 12, wht[6])
    c.set(15, 14, stl[2])

    # Zone 2 (x=18..30, y=10..15): Open multi-pan eyeshadow & blush palettes
    c.rect(19, 11, 23, 15, kur[1])
    c.set(20, 12, pnk[4])
    c.set(22, 12, crm[5])
    c.set(20, 14, org[4])
    c.set(22, 14, cha[4])

    c.rect(25, 11, 29, 15, pnk[1])
    c.set(26, 12, pnk[5])
    c.set(28, 12, mpl[4])
    c.set(26, 14, crm[4])
    c.set(28, 14, pnk[3])

    # Zone 3 (x=32..43, y=10..15): Crisp Pastel Skincare Pump Bottles on dark acrylic tray
    c.rect(32, 13, 43, 15, cwh[3])
    bottles = [
        (33, tel[3], tel[1], wht[6]),
        (36, pnk[3], pnk[1], yel[4]),
        (39, grn[3], grn[1], wht[6]),
        (42, yel[3], yel[1], kur[1]),
    ]
    for bx, body_c, shd_c, pump_c in bottles:
        c.set(bx, 9, pump_c)
        c.rect(bx, 10, bx + 1, 14, body_c)
        c.vline(bx + 1, 10, 14, shd_c)
        c.set(bx, 12, wht[6])

    # --- Front Counter Lip & Glowing Pink-White LED Accent Strip (y=17..19) ---
    c.hline(3, 44, 17, wht[6])
    c.hline(3, 44, 18, pnk[4])
    c.hline(9, 38, 18, pnk[5])
    c.hline(3, 44, 19, cwh[2])

    # --- Lower Satin-White & Rose Storage Cabinet (y=20..28) ---
    c.rect(3, 20, 44, 26, wht[4])
    c.hline(3, 44, 20, wht[5])
    c.vline(17, 20, 26, cwh[2])
    c.vline(31, 20, 26, cwh[2])
    c.rect(32, 20, 44, 26, wht[3])
    c.hline(4, 16, 21, pnk[4])
    c.hline(18, 30, 21, pnk[4])
    c.hline(32, 43, 21, pnk[3])
    c.hline(8, 12, 23, stl[3])
    c.hline(22, 26, 23, stl[3])
    # Built-in cotton/tissue pull slot on right bay
    c.rect(36, 23, 39, 24, kur[1])
    c.set(37, 22, wht[6])
    c.set(38, 23, wht[6])

    # Recessed dark charcoal toe-kick (y=27..28)
    c.rect(2, 27, 45, 28, kur[1])
    c.hline(3, 44, 27, kur[0])

    return ("mo2k-c07-cosmetic-tester-b", "B", c)


# ---------------------------------------------------------------------------
# 3. mo2k-c07-perfume-pedestal (2x2 = 32x32, Class A)
# Stepped white-marble luxury fragrance display podium holding faceted glass
# perfume bottles and scent blotters
# ---------------------------------------------------------------------------
def gen_perfume_pedestal() -> tuple[str, str, Canvas]:
    c = Canvas(32, 32)
    wht = R["white"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    pnk = R["pink"]
    org = R["orange"]
    tel = R["teal"]
    gls = R["glass"]
    kur = R["kuro"]
    pav = R["pavement"]

    # Ground shadow
    c.rect(4, 29, 29, 30, pav[0])
    c.vline(29, 11, 29, pav[1])

    # --- Main White-Marble Podium Block (x=3..28, y=9..28, strictly vertical Class A!) ---
    c.rect(3, 9, 28, 28, cwh[0])

    # 8px deep 3/4 Marble Top Deck (y=9..16)
    c.rect(4, 10, 27, 16, wht[5])
    c.hline(4, 27, 9, cwh[1])
    c.hline(4, 26, 10, wht[6])
    c.vline(4, 10, 16, wht[6])
    for vx, vy in [(6, 12), (14, 14), (15, 15), (16, 15), (24, 11)]:
        c.set(vx, vy, cwh[3])

    # --- Stepped Upper Marble Riser Tier (x=7..24, y=6..11) ---
    c.box(7, 6, 24, 11, cwh[1], wht[5])
    c.rect(8, 7, 23, 9, wht[6])
    c.hline(8, 23, 10, yel[3])  # inlaid brass riser lip
    c.hline(8, 23, 11, cwh[2])  # crisp riser shadow on main deck

    # --- 3 Faceted Luxury Perfume Flacons on Upper Tier (y=2..9) ---
    # 1) Left Amber Eau de Parfum crystal flacon (x=8..11, y=3..8)
    c.rect(9, 2, 10, 3, kur[1])
    c.set(9, 3, yel[4])
    c.box(8, 4, 11, 8, org[1], org[4])
    c.vline(8, 4, 7, yel[5])
    c.set(9, 6, wht[6])  # crisp white fragrance label
    c.set(10, 6, wht[5])

    # 2) Center Hero Rose-Crystal Flacon (x=13..18, y=1..8)
    c.rect(15, 1, 16, 2, yel[4])
    c.set(15, 1, yel[5])
    c.hline(15, 16, 3, yel[2])
    c.box(13, 4, 18, 8, pnk[1], pnk[4])
    c.rect(14, 4, 15, 7, pnk[5])
    c.rect(15, 6, 16, 7, wht[6])  # luxury crest label
    c.vline(17, 5, 7, pnk[3])

    # 3) Right Emerald/Aqua Cologne Flacon (x=20..23, y=3..8)
    c.rect(21, 2, 22, 3, yel[4])
    c.box(20, 4, 23, 8, tel[1], tel[4])
    c.vline(20, 4, 7, gls[6])
    c.set(21, 6, wht[6])
    c.vline(23, 5, 8, tel[2])

    # --- Front Deck Accessories (y=12..15, cleanly separated below riser y=11!) ---
    # Left: Brushed-brass tray with fan of white paper scent blotter strips (x=5..12, y=12..15)
    c.box(5, 13, 12, 15, yel[2], yel[4])
    c.vline(6, 12, 14, wht[6])
    c.vline(8, 12, 14, wht[6])
    c.vline(10, 12, 14, cwh[4])

    # Right: Matte-black luxury scented candle & crystal sample vial (x=19..26, y=12..15)
    c.rect(20, 12, 23, 15, kur[1])
    c.hline(20, 23, 12, kur[3])
    c.rect(21, 13, 22, 14, yel[4])
    c.set(25, 12, yel[4])
    c.rect(25, 13, 26, 15, gls[4])
    c.set(25, 13, wht[6])

    # --- Front Marble Bevel & Inlaid Brass Waist Strip (y=17..18) ---
    c.hline(4, 27, 17, wht[6])
    c.set(27, 17, wht[4])
    c.hline(3, 28, 18, yel[2])
    c.hline(4, 22, 18, yel[4])
    c.hline(4, 14, 18, yel[5])

    # --- Vertical Marble Pedestal Front Face (y=19..28) ---
    c.rect(4, 19, 27, 26, wht[4])
    c.hline(4, 27, 19, cwh[3])
    c.rect(4, 20, 10, 26, wht[5])
    c.rect(22, 20, 27, 26, wht[3])

    vein_pts = [
        (5, 21), (6, 22), (7, 22), (8, 23), (9, 24),
        (21, 20), (22, 21), (23, 22), (24, 22), (25, 23), (26, 24),
        (13, 25), (14, 26),
    ]
    for vx, vy in vein_pts:
        c.set(vx, vy, cwh[2])

    c.box(11, 21, 20, 24, yel[2], kur[1])
    c.hline(13, 18, 22, yel[4])
    c.set(14, 23, yel[3])
    c.set(17, 23, yel[3])

    c.hline(3, 28, 27, kur[2])
    c.hline(3, 28, 28, kur[0])
    c.hline(5, 26, 27, yel[2])

    return ("mo2k-c07-perfume-pedestal", "A", c)


# ---------------------------------------------------------------------------
# 4. mo2k-c07-handbag-vitrine (2x3 = 32x48, Class A)
# Tall museum-grade boutique glass pedestal spotlighting a structured crimson
# designer handbag on brass riser
# ---------------------------------------------------------------------------
def gen_handbag_vitrine() -> tuple[str, str, Canvas]:
    c = Canvas(32, 48)
    yel = R["yellow"]
    crm = R["cream"]
    gls = R["glass"]
    wht = R["white"]
    red = R["red"]
    mpl = R["maple"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    pav = R["pavement"]

    # Ground shadow
    c.rect(5, 45, 28, 46, pav[0])
    c.vline(28, 8, 45, pav[1])

    # Outer vertical silhouette x=4..27, y=2..45 (strictly vertical Class A!)
    c.rect(4, 2, 27, 45, kur[0])

    # --- Top 3/4 Brass & Dark-Bronze Canopy (y=2..8, 6px deep top + 1px lip) ---
    c.rect(5, 3, 26, 7, kur[2])
    c.box(4, 2, 27, 7, kur[0])
    c.hline(5, 26, 3, yel[3])
    c.vline(5, 3, 7, yel[4])
    c.vline(26, 3, 7, yel[2])
    c.rect(12, 4, 19, 6, yel[3])
    c.rect(13, 5, 18, 6, yel[5])
    c.hline(14, 17, 5, wht[6])

    c.hline(4, 27, 8, yel[3])
    c.hline(5, 20, 8, yel[5])
    c.set(4, 8, yel[1])
    c.set(27, 8, yel[1])
    c.hline(5, 26, 9, yel[5])
    c.hline(10, 21, 9, wht[6])

    # --- Tall Crystal Glass Display Cube (y=10..28, x=4..27) ---
    c.rect(5, 10, 26, 25, gls[4])
    c.rect(7, 10, 24, 25, gls[5])
    c.rect(9, 10, 22, 24, crm[5])
    c.rect(11, 10, 20, 22, crm[6])

    c.rect(5, 24, 26, 28, crm[4])
    c.hline(5, 26, 24, crm[3])
    c.rect(6, 25, 25, 27, crm[5])

    c.vline(4, 9, 28, kur[0])
    c.vline(5, 9, 28, yel[3])
    c.vline(26, 9, 28, yel[2])
    c.vline(27, 9, 28, kur[0])

    # Stepped brushed-brass riser inside vitrine (x=10..21, y=24..26)
    c.rect(10, 24, 21, 26, yel[2])
    c.hline(10, 21, 24, yel[4])
    c.hline(11, 19, 25, yel[3])

    # --- Hero Structured Crimson Designer Handbag (x=10..21, y=12..23) ---
    c.hline(14, 17, 12, mpl[2])
    c.set(14, 12, red[3])
    c.set(13, 13, mpl[2])
    c.set(18, 13, mpl[0])
    c.set(13, 14, red[3])
    c.set(18, 14, mpl[1])
    c.set(13, 15, yel[5])
    c.set(18, 15, yel[4])

    c.box(10, 15, 21, 23, mpl[0], red[2])
    c.rect(11, 15, 20, 16, red[4])
    c.hline(11, 18, 15, red[5])
    c.rect(11, 17, 19, 18, red[3])
    c.hline(11, 20, 19, mpl[1])
    c.rect(11, 20, 18, 22, red[3])
    c.vline(11, 16, 22, red[4])
    c.vline(20, 16, 22, mpl[1])
    # Gold turn-lock clasp, padlock charm & bottom brass studs
    c.rect(15, 18, 16, 19, yel[5])
    c.set(16, 19, yel[3])
    c.set(18, 17, mpl[1])
    c.set(18, 18, yel[4])
    c.set(11, 23, yel[4])
    c.set(20, 23, yel[3])

    # Museum heritage placard
    c.rect(22, 26, 24, 27, wht[6])
    c.set(23, 26, yel[3])

    # Sleek 45-degree diagonal crystal glass reflections
    for gx, gy in [(8, 11), (7, 12), (6, 13), (9, 12), (8, 13), (7, 14), (24, 13), (23, 14)]:
        c.set(gx, gy, wht[6])
    c.set(6, 14, gls[6])
    c.set(23, 15, gls[6])

    # --- Mid Brass Frame & Eave Shadow (y=28..30) ---
    c.hline(5, 26, 28, gls[6])
    c.hline(4, 27, 29, yel[4])
    c.hline(5, 19, 29, yel[5])
    c.hline(5, 26, 30, dwd[0])

    # --- Lower Walnut & Cream-Travertine Pedestal Column (y=31..45) ---
    c.rect(4, 31, 27, 43, dwd[1])
    c.rect(5, 31, 26, 42, dwd[3])
    c.vline(5, 31, 42, dwd[4])
    c.vline(26, 31, 42, dwd[1])

    c.box(7, 32, 24, 41, yel[2], crm[4])
    c.rect(8, 33, 21, 40, crm[5])
    c.vline(8, 33, 40, crm[6])
    c.rect(13, 35, 18, 37, yel[3])
    c.hline(14, 17, 36, yel[5])

    c.hline(4, 27, 43, yel[3])
    c.hline(5, 18, 43, yel[4])
    c.rect(4, 44, 27, 45, kur[0])
    c.hline(5, 26, 44, kur[1])

    return ("mo2k-c07-handbag-vitrine", "A", c)


# ---------------------------------------------------------------------------
# 5. mo2k-c07-eyewear-display (2x3 = 32x48, Class A)
# Illuminated optical-shop wall/stand display neatly holding rows of
# tortoiseshell eyeglasses and sunglasses + mirror
# ---------------------------------------------------------------------------
def gen_eyewear_display() -> tuple[str, str, Canvas]:
    c = Canvas(32, 48)
    ced = R["cedar"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    kur = R["kuro"]
    cha = R["cha"]
    yel = R["yellow"]
    pnk = R["pink"]
    nav = R["navy"]
    tel = R["teal"]
    flw = R["floorwood"]
    pav = R["pavement"]

    # Ground shadow
    c.rect(4, 45, 29, 46, pav[0])
    c.vline(29, 7, 45, pav[1])

    # Outer vertical silhouette x=3..28, y=2..45 (Class A strictly rectangular!)
    c.rect(3, 2, 28, 45, ced[0])

    # --- Top 3/4 Warm Birch/Oak Deck (y=2..7, 6px deep flat top!) ---
    c.rect(4, 3, 27, 7, ced[5])
    c.hline(4, 27, 3, ced[6])
    c.vline(4, 3, 7, ced[6])
    c.vline(27, 3, 7, ced[3])
    c.hline(4, 27, 7, ced[6])

    # --- Illuminated Optical Header Sign (y=8..11) ---
    c.rect(4, 8, 27, 10, wht[6])
    c.hline(4, 27, 8, cwh[4])
    # Crisp eyeglasses icon on header (x=11..20, y=8..10)
    c.box(11, 8, 14, 10, kur[1], gls[5])
    c.hline(15, 16, 9, kur[1])
    c.box(17, 8, 20, 10, kur[1], gls[5])
    c.hline(4, 27, 11, ced[2])

    # --- Backlit Optical Display Bay (y=12..33, x=3..28) ---
    c.vline(4, 12, 33, ced[4])
    c.vline(27, 12, 33, ced[3])
    c.rect(5, 12, 26, 33, wht[5])
    c.rect(6, 12, 24, 32, wht[6])
    c.vline(15, 12, 33, cwh[3])

    def draw_glasses(gx: int, gy: int, frame_c: tuple, lens_c: tuple, glint_c: tuple) -> None:
        """Draws a sculpted 7x3 pair of eyeglasses/sunglasses with tapered lower rims."""
        c.hline(gx, gx + 6, gy, frame_c)
        c.rect(gx, gy + 1, gx + 2, gy + 2, frame_c)
        c.rect(gx + 4, gy + 1, gx + 6, gy + 2, frame_c)
        # Taper outer bottom corners so lenses read like authentic eyewear!
        c.set(gx, gy + 2, wht[6])
        c.set(gx + 6, gy + 2, wht[5])
        c.set(gx + 3, gy + 1, frame_c)
        # Lenses & glints
        c.set(gx + 1, gy + 1, lens_c)
        c.set(gx + 5, gy + 1, lens_c)
        c.set(gx + 2, gy + 1, glint_c)
        c.set(gx + 4, gy + 1, lens_c)
        # Acrylic nose-peg support underneath
        c.set(gx + 3, gy + 2, cwh[3])

    # Left Column: 4 rows of eyewear
    draw_glasses(7, 13, cha[3], gls[5], wht[6])   # Tortoiseshell optical
    draw_glasses(7, 18, kur[1], gls[1], gls[5])   # Matte-black sunglasses
    draw_glasses(7, 23, yel[3], gls[5], wht[6])   # Brushed-gold wire glasses
    draw_glasses(7, 28, pnk[2], pnk[4], wht[6])   # Rose-tint fashion sunglasses

    # Right Column: Brass-framed try-on mirror + 2 rows of eyewear
    c.box(17, 13, 25, 21, yel[3], gls[5])
    c.rect(18, 14, 24, 20, gls[6])
    for mx, my in [(19, 14), (20, 14), (18, 15), (19, 15), (22, 17), (21, 18), (20, 19)]:
        c.set(mx, my, wht[6])
    c.rect(22, 14, 24, 16, gls[4])

    draw_glasses(18, 23, flw[2], cha[1], yel[5])  # Amber horn-rim sunglasses
    draw_glasses(18, 28, nav[2], gls[5], wht[6])  # Navy titanium glasses

    # --- Mid Counter Ledge (y=34..35) with Open Mint Eyeglass Case ---
    c.hline(4, 27, 34, ced[6])
    c.hline(4, 27, 35, ced[3])
    c.rect(7, 33, 11, 34, tel[3])
    c.hline(8, 10, 33, tel[5])

    # --- Lower Storage Drawers (y=36..45) ---
    c.rect(4, 36, 27, 43, ced[4])
    c.box(5, 36, 26, 39, ced[2], wht[5])
    c.hline(13, 18, 37, ced[4])
    c.box(5, 40, 26, 43, ced[2], wht[4])
    c.hline(13, 18, 41, ced[4])

    c.rect(3, 44, 28, 45, kur[1])
    c.hline(3, 28, 45, kur[0])

    return ("mo2k-c07-eyewear-display", "A", c)


# ---------------------------------------------------------------------------
# 6. mo2k-c07-drugstore-shelf (3x3 = 48x48, Class A)
# Colorful Korean beauty-drugstore gondola stocked with sheet-mask boxes,
# pastel sunscreens, and yellow 'BEST' tags
# ---------------------------------------------------------------------------
def gen_drugstore_shelf() -> tuple[str, str, Canvas]:
    c = Canvas(48, 48)
    kur = R["kuro"]
    grn = R["green"]
    tel = R["teal"]
    yel = R["yellow"]
    pnk = R["pink"]
    blu = R["blue"]
    org = R["orange"]
    red = R["red"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    crm = R["cream"]
    stl = R["steel"]
    pav = R["pavement"]

    # Ground shadow
    c.rect(3, 45, 46, 46, pav[0])
    c.vline(46, 7, 45, pav[1])

    # Outer vertical silhouette x=2..45, y=2..45 (strictly rectangular Class A!)
    c.rect(2, 2, 45, 45, kur[0])

    # --- Top 3/4 Canopy Deck (y=2..7, 6px deep rectangular top!) ---
    c.rect(3, 3, 44, 6, kur[3])
    c.hline(3, 44, 3, kur[4])
    c.vline(3, 3, 6, kur[4])
    # Top metal panel seam details & LED driver bar
    c.vline(16, 3, 6, kur[2])
    c.vline(31, 3, 6, kur[2])
    c.hline(6, 41, 5, kur[2])
    c.hline(3, 44, 7, grn[4])  # vibrant K-beauty green front canopy lip

    # --- Illuminated K-Beauty Category Fascia (y=8..11) ---
    c.rect(3, 8, 44, 11, grn[2])
    c.hline(3, 44, 8, grn[3])
    # Bright Yellow 'BEST' pill badge on header (x=5..15, y=9..10)
    c.rect(5, 9, 15, 10, yel[4])
    c.hline(5, 15, 9, yel[5])
    for bx in [6, 8, 10, 12, 14]:
        c.set(bx, 10, red[2])
    c.hline(18, 28, 9, wht[6])
    c.hline(18, 25, 10, grn[5])
    c.hline(31, 41, 9, wht[6])
    c.hline(33, 41, 10, yel[4])

    # --- Gondola Interior Backboard & Steel Uprights (x=3..44, y=12..42) ---
    c.vline(3, 12, 42, stl[3])
    c.vline(44, 12, 42, stl[2])
    c.rect(4, 12, 43, 42, kur[1])
    c.hline(4, 43, 12, kur[0])

    # --- Shelf 1 (y=13..19): Pastel Sunscreens, Tone-Up Tubes & Toner Pad Jars ---
    sun_items = [
        (5, 4, blu[5], blu[4], wht[6]),
        (10, 4, blu[4], blu[3], yel[4]),
        (15, 4, org[5], org[4], wht[6]),
        (20, 4, pnk[5], pnk[4], wht[6]),
        (25, 5, grn[5], grn[3], wht[6]),
        (31, 5, tel[5], tel[3], wht[6]),
        (37, 5, yel[5], yel[4], org[3]),
    ]
    for sx, sw, hi, mid, cap in sun_items:
        c.rect(sx, 14, sx + sw - 1, 19, mid)
        c.vline(sx, 14, 18, hi)
        c.hline(sx, sx + sw - 1, 13 if sw == 5 else 19, cap)
        c.set(sx + 1, 16, wht[6])

    c.hline(4, 43, 20, wht[5])
    c.rect(13, 20, 18, 21, yel[4])
    c.set(14, 20, red[3])
    c.rect(35, 20, 39, 21, yel[4])
    c.set(36, 20, red[3])

    # --- Shelf 2 (y=22..28): Iconic Korean Sheet-Mask Boxes ---
    masks = [
        (5, gls[5], gls[3], wht[6]),
        (11, tel[5], tel[3], grn[5]),
        (17, pnk[5], pnk[3], wht[6]),
        (23, yel[5], yel[3], org[3]),
        (29, wht[6], cwh[3], pnk[4]),
        (35, blu[5], blu[3], wht[6]),
    ]
    for mx, hi, mid, motif in masks:
        c.rect(mx, 22, mx + 4, 28, mid)
        c.vline(mx, 22, 28, hi)
        c.hline(mx, mx + 4, 22, hi)
        c.rect(mx + 1, 24, mx + 3, 26, motif)
        c.set(mx + 2, 25, mid)
    c.rect(41, 23, 43, 28, org[4])
    c.vline(41, 23, 28, yel[5])

    c.hline(4, 43, 29, wht[5])
    c.rect(6, 29, 11, 30, yel[4])
    c.set(7, 29, red[3])
    c.set(9, 29, kur[1])
    c.rect(25, 29, 30, 30, yel[5])
    c.set(26, 29, red[3])
    c.set(28, 29, red[3])

    # --- Shelf 3 (y=31..36): Mist Sprays, Foam Cleansers & Serum Bottles ---
    row3 = [
        (5, 3, tel[4], wht[6]),
        (9, 3, tel[5], wht[6]),
        (13, 4, pnk[4], wht[6]),
        (18, 4, wht[6], blu[4]),
        (23, 4, grn[4], wht[6]),
        (28, 4, crm[5], yel[3]),
        (33, 4, blu[4], wht[6]),
        (38, 5, pnk[5], pnk[3]),
    ]
    for rx, rw, body, top_c in row3:
        c.rect(rx, 32, rx + rw - 1, 36, body)
        c.hline(rx, rx + rw - 2, 31, top_c)
        c.set(rx + 1, 34, wht[6])

    c.hline(4, 43, 37, wht[5])
    c.rect(18, 37, 23, 38, yel[4])
    c.set(19, 37, red[3])

    # --- Bottom Shelf (y=39..42): Bulk Cotton-Puff Boxes & Value Multipacks ---
    bulk = [
        (5, 11, wht[5], pnk[4]),
        (13, 19, grn[4], wht[6]),
        (21, 27, blu[4], wht[6]),
        (29, 35, crm[5], org[4]),
        (37, 42, pnk[4], wht[6]),
    ]
    for x0, x1, bcol, stripe in bulk:
        c.rect(x0, 39, x1, 42, bcol)
        c.hline(x0, x1, 40, stripe)

    # --- Heavy Gondola Kickplate Base (y=43..45) ---
    c.hline(3, 44, 43, stl[3])
    c.rect(2, 44, 45, 45, kur[1])
    c.hline(2, 45, 45, kur[0])

    return ("mo2k-c07-drugstore-shelf", "A", c)


# ---------------------------------------------------------------------------
# 7. mo2k-c07-luxury-sofa-vip (3x2 = 48x32, Class A)
# Plush cream velvet department-store lounge loveseat with small brass
# champagne side table
# ---------------------------------------------------------------------------
def gen_luxury_sofa_vip() -> tuple[str, str, Canvas]:
    c = Canvas(48, 32)
    crm = R["cream"]
    yel = R["yellow"]
    pnk = R["pink"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    pav = R["pavement"]

    # Ground shadows under tuxedo loveseat & round champagne side table
    c.rect(3, 28, 34, 30, pav[0])
    c.hline(4, 33, 30, pav[1])
    c.ellipse_fill(40.5, 28.5, 5.2, 2.0, pav[0])

    # ==================== PART A: Plush Boutique Tuxedo Velvet Loveseat (x=2..33, y=6..29) ====================
    # Clean unified outer rectangular wrap-around silhouette (x=2..33, y=6..26) — zero side-notch artifacts!
    c.box(2, 6, 33, 26, crm[0], crm[4])

    # Backrest 3/4 Top Plane (x=3..32, y=7..10 — 5px deep including front crease!)
    c.rect(3, 7, 32, 10, crm[5])
    c.hline(3, 31, 7, crm[6])
    c.hline(3, 31, 8, crm[6])
    c.vline(17, 7, 10, crm[3])
    c.vline(18, 7, 10, crm[5])

    # Backrest Front Tufted Cushion Face (x=6..29, y=11..15)
    c.rect(6, 11, 29, 15, crm[4])
    c.hline(6, 29, 11, crm[3])
    c.vline(17, 11, 15, crm[2])
    c.vline(18, 11, 15, crm[5])
    for tx, ty in [(9, 13), (14, 13), (21, 13), (25, 13)]:
        c.set(tx, ty, crm[2])
        c.set(tx + 1, ty, crm[5])

    # Left & Right Wrap-Around Tuxedo Armrests (x=2..6 and x=29..33, y=6..25)
    # 10px deep 3/4 top armrest roll (y=7..15) + vertical front face (y=16..25)!
    for ax0, ax1, is_left in [(2, 6, True), (29, 33, False)]:
        c.box(ax0, 6, ax1, 25, crm[0], crm[4])
        c.rect(ax0 + 1, 7, ax1 - 1, 15, crm[6] if is_left else crm[5])
        c.hline(ax0 + 1, ax1 - 1, 16, crm[5] if is_left else crm[4])
        c.rect(ax0 + 1, 17, ax1 - 1, 24, crm[3] if is_left else crm[2])
        c.vline(ax0 + 1, 17, 24, crm[4] if is_left else crm[3])
        c.set(ax0 + 2, 20, yel[4])  # brass piping stud

    # Decorative VIP Throw Pillows nestled in corners!
    c.box(7, 11, 12, 16, pnk[1], pnk[4])
    c.rect(8, 12, 11, 14, pnk[5])
    c.box(23, 11, 28, 16, yel[1], yel[4])
    c.rect(24, 12, 27, 14, yel[5])

    # Deep 3/4 Horizontal Seat Cushions (x=7..28, y=16..21 — 6px deep flat seat!)
    c.rect(7, 16, 28, 21, crm[5])
    c.hline(7, 28, 16, crm[3])
    c.rect(8, 17, 16, 20, crm[6])
    c.rect(19, 17, 27, 20, crm[5])
    c.vline(17, 16, 25, crm[2])
    c.vline(18, 17, 21, crm[6])

    # Crisp Seat Front Piping (y=22) + Front Upholstered Apron (y=23..25)
    c.hline(7, 28, 22, crm[6])
    c.rect(7, 23, 28, 25, crm[3])
    c.hline(7, 28, 25, crm[2])

    # Gleaming Brushed-Brass Base Rail (y=26) & Tapered Brass Legs (y=27..29)
    c.hline(2, 33, 26, yel[3])
    c.hline(3, 25, 26, yel[4])
    for lx in [4, 29]:
        c.rect(lx, 27, lx + 1, 29, yel[3])
        c.vline(lx, 27, 29, yel[4])
    c.set(7, 27, yel[1])
    c.set(27, 27, yel[1])

    # ==================== PART B: Brass & Marble Champagne Side Table (x=35..46, y=8..29) ====================
    # Elliptical 3/4 Marble Tabletop (x=35..46, y=13..18 — 6px tall ellipse cap!)
    c.ellipse_fill(40.5, 16.0, 5.6, 2.8, yel[1])
    c.ellipse_fill(40.5, 15.6, 5.2, 2.4, yel[4])
    c.ellipse_fill(40.5, 15.4, 4.2, 1.8, wht[5])
    c.set(39, 15, cwh[3])
    c.set(42, 16, cwh[3])

    # Two Sculpted 2px-wide Crystal Champagne Flutes with Golden Bubbly!
    # Flute 1 (x=37..38, y=8..14)
    c.rect(37, 8, 38, 11, yel[4])
    c.hline(37, 38, 8, wht[6])     # crystal rim
    c.set(37, 9, yel[5])           # sparkling bubbly highlight
    c.set(38, 9, gls[6])
    c.vline(38, 12, 13, gls[5])    # slender crystal stem
    c.hline(37, 38, 14, wht[6])    # crystal foot

    # Flute 2 (x=41..42, y=9..15)
    c.rect(41, 9, 42, 12, yel[4])
    c.hline(41, 42, 9, wht[6])
    c.set(41, 10, yel[5])
    c.set(42, 10, gls[6])
    c.vline(41, 13, 14, gls[5])
    c.hline(41, 42, 15, wht[6])

    # Petite rose macaron on gold dish (x=43..44, y=15)
    c.set(44, 14, pnk[4])
    c.set(44, 15, yel[3])

    # Slender Brass Pedestal Column & Weighted Elliptical Brass Foot (y=19..28)
    c.ellipse_fill(40.5, 27.2, 3.8, 1.6, yel[1])
    c.ellipse_fill(40.5, 26.9, 3.3, 1.2, yel[4])
    c.rect(40, 19, 41, 26, yel[3])
    c.vline(40, 19, 26, yel[5])
    c.vline(41, 19, 26, yel[2])

    return ("mo2k-c07-luxury-sofa-vip", "A", c)


# ---------------------------------------------------------------------------
# 8. mo2k-c07-gift-wrap-station (2x2 = 32x32, Class A)
# Boutique gift-wrapping counter stocked with rolls of pastel wrapping paper,
# satin ribbons, and gift boxes
# ---------------------------------------------------------------------------
def gen_gift_wrap_station() -> tuple[str, str, Canvas]:
    c = Canvas(32, 32)
    wod = R["wood"]
    ced = R["cedar"]
    kin = R["kinari"]
    crm = R["cream"]
    pnk = R["pink"]
    tel = R["teal"]
    red = R["red"]
    yel = R["yellow"]
    nav = R["navy"]
    wht = R["white"]
    stl = R["steel"]
    pav = R["pavement"]

    # Ground shadow
    c.rect(3, 29, 30, 30, pav[0])
    c.vline(30, 10, 29, pav[1])

    # --- Elevated Back Wrapping-Paper & Satin-Ribbon Dispenser Rack (x=4..27, y=3..9) ---
    c.vline(4, 3, 9, yel[2])
    c.vline(5, 3, 9, yel[4])
    c.vline(26, 3, 9, yel[3])
    c.vline(27, 3, 9, yel[1])
    c.hline(4, 27, 3, yel[3])

    # Left rack (x=6..15): 2 stacked horizontal pastel wrapping paper rolls
    c.hline(6, 15, 4, pnk[5])
    c.hline(6, 15, 5, pnk[3])
    c.set(6, 4, crm[4])
    c.hline(6, 15, 7, tel[5])
    c.hline(6, 15, 8, tel[3])
    c.set(6, 7, crm[4])

    # Right rack (x=17..25): 4 upright colorful satin ribbon spools
    c.hline(16, 25, 6, yel[2])
    spools = [
        (17, red[4], red[2]),
        (19, yel[5], yel[3]),
        (21, nav[4], nav[2]),
        (23, wht[6], kin[2]),
    ]
    for sx, hi, sh in spools:
        c.rect(sx, 4, sx + 1, 8, hi)
        c.vline(sx + 1, 4, 8, sh)
        c.hline(sx, sx + 1, 4, crm[5])
        c.hline(sx, sx + 1, 8, crm[3])

    # --- Main Boutique Wrapping Desk Body (x=2..29, y=9..28, strictly vertical Class A!) ---
    c.rect(2, 9, 29, 28, wod[0])

    # 8px deep 3/4 Cream-Linen & Walnut Worktop (y=9..16)
    c.rect(3, 9, 28, 16, kin[5])
    c.hline(3, 28, 9, wod[3])
    c.vline(3, 9, 16, wod[4])
    c.vline(28, 9, 16, wod[2])

    # 1) Hero Tiffany-mint gift box tied with plush crimson satin bow (x=5..12, y=9..15)
    c.box(5, 11, 12, 15, tel[1], tel[4])
    c.hline(6, 11, 11, tel[5])
    c.vline(8, 10, 15, red[3])
    c.vline(9, 10, 15, red[4])
    c.hline(5, 12, 13, red[3])
    # Looping crimson bow ears + knot sparkle
    c.rect(6, 9, 7, 10, red[4])
    c.rect(10, 9, 11, 10, red[3])
    c.set(8, 10, wht[6])
    c.set(9, 10, red[5])

    # 2) Unrolled blush paper sheet + distinct twin-loop gold shears (x=14..22, y=11..15)
    c.rect(14, 11, 18, 15, pnk[5])
    c.vline(18, 11, 15, pnk[3])
    # Gold scissors (handles at y=11..12, crossed steel blades at y=13..15)
    c.set(20, 11, yel[4])
    c.set(22, 11, yel[4])
    c.set(21, 12, yel[3])
    c.set(21, 13, stl[5])
    c.set(20, 14, stl[4])
    c.set(22, 14, stl[3])

    # 3) Petite cream & gold jewelry gift box at right (x=24..27, y=11..14)
    c.box(24, 11, 27, 14, yel[2], crm[6])
    c.set(25, 12, yel[4])
    c.set(26, 12, yel[5])

    # --- Front Walnut & Brass Edge + Overhang Shadow (y=17..18) ---
    c.hline(3, 28, 17, ced[5])
    c.hline(4, 18, 17, yel[4])
    c.hline(3, 28, 18, wod[1])

    # --- Lower Front Cubby & Fluted Walnut Cabinet (y=19..28) ---
    c.rect(3, 19, 28, 27, wod[3])
    c.vline(16, 19, 27, wod[1])

    c.rect(4, 19, 15, 26, wod[1])
    c.vline(5, 20, 26, pnk[4])
    c.vline(6, 20, 26, yel[4])
    c.vline(7, 20, 26, tel[4])
    c.rect(9, 21, 11, 26, crm[5])
    c.set(10, 20, yel[3])
    c.rect(12, 22, 14, 26, nav[3])
    c.set(13, 21, wht[5])

    c.rect(17, 19, 27, 26, ced[3])
    for fx in [18, 20, 22, 24, 26]:
        c.vline(fx, 19, 26, ced[4])
    c.set(18, 23, yel[5])
    c.rect(20, 21, 25, 23, yel[3])
    c.hline(21, 24, 22, yel[5])

    c.hline(3, 28, 27, wod[1])
    c.hline(2, 29, 28, wod[0])

    return ("mo2k-c07-gift-wrap-station", "A", c)


# ---------------------------------------------------------------------------
# 9. mo2k-c07-mall-directory-k (2x3 = 32x48, Class B)
# Sleek vertical matte-black mall touch-screen directory kiosk displaying
# colorful floor map and store list
# ---------------------------------------------------------------------------
def gen_mall_directory_k() -> tuple[str, str, Canvas]:
    c = Canvas(32, 48)
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    pnk = R["pink"]
    tel = R["teal"]
    blu = R["blue"]
    red = R["red"]
    nav = R["navy"]
    pav = R["pavement"]

    # Ground shadow
    c.rect(5, 45, 28, 46, pav[0])
    c.vline(28, 40, 45, pav[1])
    c.vline(26, 6, 39, pav[1])

    # --- Class B Slim Matte-Black Vertical Touch Monolith (x=6..25, y=3..38) ---
    c.rect(6, 3, 25, 38, kur[0])
    c.hline(7, 24, 3, kur[4])
    c.hline(7, 24, 4, kur[3])
    c.vline(7, 5, 37, yel[3])
    c.vline(24, 5, 37, yel[2])
    c.rect(8, 5, 23, 37, kur[1])

    # Glowing 'INFO / DIRECTORY' Header Strip (x=8..23, y=5..7)
    c.rect(8, 5, 23, 7, nav[1])
    c.rect(9, 5, 11, 7, yel[4])
    c.set(10, 6, kur[0])  # crisp 'i' info badge glyph
    c.hline(13, 21, 6, wht[6])

    # --- High-Contrast Interactive Touch Screen (x=8..23, y=9..33) ---
    c.rect(8, 9, 23, 33, wht[5])
    c.hline(8, 23, 9, cwh[4])

    # Upper Screen (y=10..20): Colorful 2D Department-Store Floor Map
    c.rect(9, 10, 22, 20, cwh[4])
    c.rect(9, 15, 22, 16, wht[6])
    c.rect(15, 10, 16, 20, wht[6])
    c.rect(10, 11, 14, 14, pnk[4])
    c.rect(17, 11, 21, 14, tel[4])
    c.rect(10, 17, 14, 19, yel[4])
    c.rect(17, 17, 21, 19, blu[4])
    c.rect(15, 15, 16, 16, red[3])
    c.set(15, 14, red[4])
    c.set(15, 15, wht[6])

    c.hline(9, 22, 21, cwh[2])

    # Lower Screen (y=22..29): Interactive Floor Selector Tabs & Store List
    for fy, fcol in [(22, yel[4]), (24, cwh[3]), (26, cwh[3]), (28, cwh[3])]:
        c.rect(9, fy, 11, fy + 1, fcol)
    for ry, dcol in [(22, pnk[3]), (24, tel[3]), (26, yel[3]), (28, blu[3])]:
        c.set(13, ry, dcol)
        c.hline(15, 21, ry, kur[2])

    # Bottom Touch Search Bar & QR Code (y=30..32)
    c.rect(9, 30, 18, 32, blu[3])
    c.hline(10, 16, 31, wht[6])
    c.rect(20, 30, 22, 32, kur[1])
    c.set(21, 31, wht[6])
    c.set(20, 32, wht[6])

    for sx, sy in [(20, 10), (19, 11), (18, 12), (21, 10)]:
        c.set(sx, sy, wht[6])

    c.rect(8, 34, 23, 37, kur[1])
    c.hline(13, 18, 35, yel[4])
    c.hline(11, 20, 36, kur[2])

    # --- Class B Weighted 3/4 Stepped Pedestal Base (x=4..27, y=38..45) ---
    c.rect(4, 38, 27, 45, kur[0])
    c.rect(5, 38, 26, 40, kur[3])
    c.hline(5, 25, 38, stl[4])
    c.hline(5, 26, 41, kur[4])
    c.rect(5, 42, 26, 44, kur[1])
    c.hline(7, 24, 43, gls[5])
    c.hline(11, 20, 43, gls[6])

    return ("mo2k-c07-mall-directory-k", "B", c)


# ---------------------------------------------------------------------------
# 10. mo2k-c07-velvet-stanchion (2x2 = 32x32, Class C)
# Pair of gleaming brass floor stanchion posts linked by a draped crimson
# velvet queue rope
# ---------------------------------------------------------------------------
def gen_velvet_stanchion() -> tuple[str, str, Canvas]:
    c = Canvas(32, 32)
    yel = R["yellow"]
    red = R["red"]
    mpl = R["maple"]
    wht = R["white"]
    pav = R["pavement"]

    # --- Class C Ground Contact & Projected Rope Catenary Shadow ---
    c.ellipse_fill(7.0, 27.2, 5.2, 2.4, pav[0])
    c.ellipse_fill(25.5, 27.2, 5.2, 2.4, pav[0])
    for x in range(10, 22):
        t = (x - 15.5) / 6.0
        sy = int(round(28.5 - 1.2 * (t * t)))
        c.set(x, sy, pav[1])
        c.set(x, sy + 1, pav[0])

    def draw_stanchion_post(cx: int) -> None:
        # 1) Weighted Domed 3/4 Elliptical Brass Base Disc (9px wide x 5px tall ellipse)
        c.ellipse_fill(cx, 26.0, 4.6, 2.3, yel[0])
        c.ellipse_fill(cx, 25.6, 4.2, 1.9, yel[2])
        c.ellipse_fill(cx - 0.6, 25.2, 3.0, 1.3, yel[4])
        c.set(cx - 1, 25, yel[5])
        c.set(cx, 25, yel[5])

        c.rect(cx - 1, 23, cx + 1, 24, yel[2])
        c.set(cx - 1, 23, yel[4])

        # 2) Sleek 3px Cylindrical Brass Post Shaft (y=8..23)
        c.vline(cx - 1, 8, 23, yel[4])
        c.vline(cx, 8, 23, yel[3])
        c.vline(cx + 1, 8, 23, yel[1])
        c.vline(cx - 1, 9, 16, yel[5])

        # Rope attachment collar ring (y=9)
        c.hline(cx - 2, cx + 2, 9, yel[2])
        c.set(cx - 2, 9, yel[4])
        c.set(cx - 1, 9, yel[5])

        # 3) Gleaming Spherical Ball Finial Crown (y=4..7)
        c.rect(cx - 1, 4, cx + 1, 7, yel[3])
        c.rect(cx - 2, 5, cx + 2, 6, yel[2])
        c.rect(cx - 1, 4, cx, 6, yel[4])
        c.set(cx - 1, 5, yel[5])
        c.set(cx - 1, 4, wht[6])
        c.set(cx + 2, 6, yel[0])
        c.hline(cx - 1, cx + 1, 7, yel[1])

    draw_stanchion_post(6)
    draw_stanchion_post(25)

    # --- Draped Crimson Velvet Queue Rope Catenary (x=8..23) ---
    # Smooth parabolic catenary from x=9..22 + gold lobster clasps at x=8 and x=23
    c.set(8, 10, yel[5])
    c.set(8, 11, yel[3])
    c.set(23, 10, yel[4])
    c.set(23, 11, yel[2])

    for x in range(9, 23):
        t = (x - 15.5) / 6.5
        y_top = int(round(17.2 - 6.2 * (t * t)))
        twist = (x % 2 == 0)
        c.set(x, y_top, red[4] if twist else red[3])
        c.set(x, y_top + 1, red[2] if twist else mpl[3])
        c.set(x, y_top + 2, mpl[0] if not twist else mpl[1])

    c.set(12, 16, red[5])
    c.set(14, 17, red[4])
    c.set(16, 17, red[4])

    return ("mo2k-c07-velvet-stanchion", "C", c)


# ---------------------------------------------------------------------------
# Build All 10 Pieces + 4x Labeled QA Contact Sheet (preview_4x.png)
# ---------------------------------------------------------------------------
GENERATORS = [
    gen_jewelry_glass_cnt,
    gen_cosmetic_tester_b,
    gen_perfume_pedestal,
    gen_handbag_vitrine,
    gen_eyewear_display,
    gen_drugstore_shelf,
    gen_luxury_sofa_vip,
    gen_gift_wrap_station,
    gen_mall_directory_k,
    gen_velvet_stanchion,
]


def build_preview_4x(items: list[tuple[str, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = math.ceil(len(items) / cols)
    cell_w = 236
    cell_h = 256
    pad = 16
    header_h = 44

    board_w = pad * 2 + cols * cell_w
    board_h = header_h + pad + rows * cell_h + pad
    board = Image.new("RGBA", (board_w, board_h), (28, 26, 40, 255))
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c07_b06 (Luxury / Cosmetics / Drugstore 10) | 4x QA Sheet | fable-city.json",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (stem, fclass, im) in enumerate(items):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 6, y0 + cell_h - 6], fill=(42, 38, 58, 255), outline=(84, 76, 104, 255))

        up = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 16 + (196 - up.height) // 2

        for ty in range(0, up.height, 16):
            for tx in range(0, up.width, 16):
                chk = (56, 52, 74, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (48, 44, 64, 255)
                draw.rectangle([sx + tx, sy + ty, sx + tx + 15, sy + ty + 15], fill=chk)

        board.alpha_composite(up, (sx, sy))

        short = stem.replace("mo2k-c07-", "")
        label = f"{short} [{im.width // 16}x{im.height // 16} Cls {fclass}]"
        draw.text((x0 + 10, y0 + cell_h - 26), label, fill=(236, 208, 96, 255), font=font)

    board.save(PREVIEW_PATH)


def main() -> None:
    rendered: list[tuple[str, str, Image.Image]] = []
    for fn in GENERATORS:
        stem, fclass, canvas = fn()
        out = canvas.save(stem)
        rendered.append((stem, fclass, canvas.im))
        print(f"Wrote {out.relative_to(ROOT)} ({canvas.w}x{canvas.h}, Class {fclass})")
    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
