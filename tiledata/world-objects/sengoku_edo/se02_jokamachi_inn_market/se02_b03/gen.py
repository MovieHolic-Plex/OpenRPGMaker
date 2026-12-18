#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se02_b03.

World: sengoku_edo / Category: se02_jokamachi_inn_market / Batch: se02_b03
Title: 조카마치 포목점·우키요에 서점·부채·도자기점 (10)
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
OBJGEN_SRC = OBJGEN_ROOT / "src"
for p in (OBJGEN_SRC, OBJGEN_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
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

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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
# 1. se-w02-shp-silk (3x3 = 48x48, Class A)
# 화려한 기모노 원단(단모노) 진열 목재 장
# Merchant cedar rack neatly displaying vibrant bolts of crimson, indigo, and gold silk.
# ---------------------------------------------------------------------------
def make_shp_silk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    red = R["red"]
    pnk = R["pink"]
    mapl = R["maple"]
    nav = R["navy"]
    blu = R["blue"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    tea = R["teal"]
    mid = R["midori"]
    whi = R["white"]
    crm = R["cream"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow under stepped gofukuya (kimono silk merchant) cabinet
    c.rect(3, 44, 44, 46, asp[0])
    c.hline(5, 42, 47, asp[1])

    # --- 1) Rear Tall Cedar Cabinet Carcass & 3/4 Top Plank Deck (x=4..43, y=3..31) ---
    c.rect(4, 3, 43, 31, dwd[0])
    # 3/4 Top crown surface of cedar rack (y=3..8)
    c.rect(5, 4, 42, 7, ced[4])
    c.hline(5, 40, 4, ced[6])          # sunlit top-left crown edge
    c.vline(5, 4, 7, ced[5])
    # Cedar plank grain seams across top plane
    c.hline(5, 42, 6, ced[3])
    for gx in (14, 24, 34):
        c.vline(gx, 4, 7, wod[3])
    # Decorative folded silk box & sample swatch resting on top left of cabinet (x=8..18, y=2..6)
    c.rect(8, 2, 17, 6, kur[0])
    c.rect(9, 3, 16, 4, red[3])
    c.hline(9, 15, 3, red[4])
    c.px(12, 3, cha[7])
    c.hline(9, 16, 5, cha[6])
    # Front fascia lip of top crown (y=8..9)
    c.hline(4, 43, 8, ced[5])
    c.hline(5, 42, 9, wod[2])

    # Cabinet side stiles & center vertical divider (x=4..5, x=23..24, x=42..43)
    c.rect(6, 10, 41, 28, dwd[1])      # deep shaded cubby interior
    c.rect(5, 9, 6, 30, ced[3])
    c.vline(5, 9, 30, ced[4])
    c.rect(41, 9, 42, 30, wod[3])
    c.rect(23, 10, 24, 28, wod[3])
    c.vline(23, 10, 28, ced[3])
    # Middle horizontal cedar shelf (y=19..20)
    c.hline(6, 41, 19, ced[5])
    c.hline(6, 41, 20, wod[2])

    # Helper to draw a 3/4 angled cylindrical Tanmono silk bolt inside cubbies
    # Shows rolled white/spiral end-cap facing front-left + vibrant patterned silk body receding top-right
    def draw_bolt(x0: int, y0: int, ramp: list[tuple[int, int, int, int]], pat_col: tuple[int, int, int, int], obi_tag: bool = True) -> None:
        # Bolt occupies 5px wide x 7px tall (x0..x0+4, y0..y0+6)
        c.rect(x0, y0, x0 + 4, y0 + 6, dwd[0])
        # Receding silk body (top-right shifted 3/4 cylinder)
        c.rect(x0 + 1, y0, x0 + 4, y0 + 4, ramp[3])
        c.hline(x0 + 1, x0 + 3, y0, ramp[4])   # top lit cylinder ridge
        c.vline(x0 + 4, y0 + 1, y0 + 4, ramp[1])
        # Pattern flecks (sakura/kasuri/gold motifs)
        c.px(x0 + 2, y0 + 1, pat_col)
        c.px(x0 + 3, y0 + 2, pat_col)
        # White washi paper belly-band (obi label) wrapped around middle of bolt
        if obi_tag:
            c.vline(x0 + 2, y0, y0 + 3, whi[6])
            c.px(x0 + 2, y0 + 2, kur[1])       # tiny ink brand character
        # Rolled spiral front face at bottom-left (x0..x0+3, y0+3..y0+6)
        c.rect(x0, y0 + 3, x0 + 3, y0 + 6, ramp[2])
        c.rect(x0 + 1, y0 + 4, x0 + 2, y0 + 5, whi[5])
        c.px(x0 + 1, y0 + 4, crm[6])
        c.px(x0 + 2, y0 + 5, ramp[1])          # spiral core dot

    # Upper Left Cubby (x=7..22, y=11..18): Crimson sakura, Gold brocade, Indigo kasuri
    draw_bolt(7, 11, red, pnk[5], True)
    draw_bolt(12, 11, org, yel[5], True)
    draw_bolt(17, 11, nav, whi[6], False)

    # Upper Right Cubby (x=25..40, y=11..18): Teal yuzen, Pink plum, Royal Blue wave
    draw_bolt(25, 11, tea, whi[6], True)
    draw_bolt(30, 11, pnk, red[4], False)
    draw_bolt(35, 11, blu, cha[7], True)

    # Middle Left Cubby (x=7..22, y=21..28): Deep Indigo, Vermilion-gold, Emerald midori
    draw_bolt(7, 21, nav, cha[7], True)
    draw_bolt(12, 21, mapl, org[5], True)
    draw_bolt(17, 21, mid, yel[5], False)

    # Middle Right Cubby (x=25..40, y=21..28): Golden cha brocade, Crimson yuzen, Cobalt blue
    draw_bolt(25, 21, cha, red[4], True)
    draw_bolt(30, 21, red, cha[7], True)
    draw_bolt(35, 21, nav, blu[5], True)

    # --- 2) Projecting 3/4 Lower Display Counter & Draping Unrolled Silk Cascades (x=2..45, y=28..45) ---
    c.rect(2, 28, 45, 44, dwd[0])
    # 3/4 Counter top plane (y=29..34)
    c.rect(3, 29, 44, 34, fwd[4])
    c.hline(3, 42, 29, ced[5])
    c.hline(3, 44, 34, ced[6])         # crisp sunlit front counter arris
    c.hline(3, 44, 35, wod[3])         # front counter lip thickness

    # Front lower cabinet drawers (y=36..43) with dark iron hikite pulls
    c.rect(4, 36, 43, 43, wod[2])
    for dx0, dx1 in ((5, 16), (18, 29), (31, 42)):
        c.rect(dx0, 37, dx1, 42, ced[2])
        c.frame(dx0, 37, dx1, 42, dwd[1])
        mx = (dx0 + dx1) // 2
        c.hline(mx - 1, mx + 1, 39, kur[1])
        c.px(mx, 40, cha[6])
    # Sturdy corner & center bracket feet (carving floor gap at y=43..44)
    for gx0, gx1 in ((9, 20), (27, 38)):
        c.rect(gx0, 43, gx1, 44, asp[0])

    # Showcase 1: Unrolled Crimson & Gold Sakura Kimono Silk Bolt draping over left-center counter (x=8..18, y=29..42)
    # Cylindrical bolt resting horizontally at rear of counter (x=8..18, y=29..31)
    c.rect(8, 28, 18, 31, dwd[0])
    c.hline(9, 17, 29, red[4])
    c.hline(9, 17, 30, red[2])
    c.vline(8, 29, 30, whi[6])         # white spiral roll core on left
    # Silk fabric sheet flowing across 3/4 counter top (y=31..34) and draping down front face (y=35..41)
    c.rect(9, 31, 17, 41, red[0])
    c.rect(10, 31, 16, 34, red[3])     # brighter top plane silk
    c.hline(10, 16, 34, red[4])        # highlight where silk bends over counter edge
    c.rect(10, 35, 16, 40, red[2])     # front hanging vertical silk drape
    # Sakura blossom & gold brocade motifs on the draped crimson silk
    for sx, sy, sc in (
        (11, 32, pnk[5]), (14, 33, cha[7]), (12, 34, whi[6]),
        (11, 36, cha[7]), (12, 36, org[5]), (14, 37, pnk[5]), (15, 37, whi[6]),
        (12, 39, cha[7]), (14, 39, org[4]),
    ):
        c.px(sx, sy, sc)
    c.hline(10, 16, 40, cha[6])        # gold-hemmed bottom edge

    # Showcase 2: Unrolled Royal Indigo & Gold Wave Silk Bolt draping on right-center (x=22..31, y=29..40)
    c.rect(22, 28, 31, 31, dwd[0])
    c.hline(23, 30, 29, blu[4])
    c.hline(23, 30, 30, nav[2])
    c.vline(22, 29, 30, whi[6])
    c.rect(23, 31, 30, 39, nav[0])
    c.rect(24, 31, 29, 34, blu[3])     # top plane indigo silk
    c.hline(24, 29, 34, blu[4])        # bend highlight
    c.rect(24, 35, 29, 38, nav[2])     # vertical drape
    for sx, sy, sc in (
        (25, 32, whi[6]), (27, 33, cha[7]), (25, 36, whi[6]), (26, 36, blu[5]),
        (28, 37, cha[7]), (26, 38, whi[5]),
    ):
        c.px(sx, sy, sc)

    # Bamboo cloth-measuring ruler (Kujirajaku) & brass shears on right counter top (x=33..42, y=31..33)
    c.hline(33, 42, 31, yel[4])
    c.hline(33, 42, 32, cha[5])
    for tx in (34, 36, 38, 40, 42):
        c.px(tx, 31, dwd[2])           # sun-tick graduations
    # Small dark-iron tailoring握り鋏 (nigiribasami thread shears) at (35..38, 33)
    c.hline(35, 38, 33, kur[3])
    c.px(35, 33, cha[6])

    return c


# ---------------------------------------------------------------------------
# 2. se-w02-shp-ukiy (3x3 = 48x48, Class A)
# 우키요에 목판화 걸린 에도 판화 가판대
# Covered Edo print-shop stall hung with colorful ukiyo-e wave and actor woodblock prints.
# ---------------------------------------------------------------------------
def make_shp_ukiy() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    aka = R["aka"]
    pnk = R["pink"]
    tea = R["teal"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow under Edo ezoshi-ya (ukiyo-e print shop) street stall
    c.rect(2, 44, 45, 46, asp[0])
    c.hline(4, 43, 47, asp[1])

    # --- 1) Sturdy Cedar Corner Posts (x=4..5, x=42..43, y=10..45) ---
    c.rect(4, 10, 6, 45, dwd[0])
    c.vline(5, 11, 44, ced[4])
    c.rect(41, 10, 43, 45, dwd[0])
    c.vline(42, 11, 44, wod[3])

    # --- 2) 3/4 Sloped Ibushi-Kawara Tiled Stall Eave Roof (x=1..46, y=2..12) ---
    c.rect(2, 2, 45, 3, kaw[0])
    c.hline(3, 44, 3, ibu[5])          # sunlit top ridge beam (mune)
    c.rect(1, 4, 46, 11, kaw[0])
    for ry in range(4, 10):
        for rx in range(2, 45):
            rib = (rx % 4 == 0)
            if rib:
                col = ibu[5] if ry < 7 else ibu[4]
            else:
                col = kaw[3] if ry < 7 else kaw[2]
            if rx < 16 and not rib and ry == 4:
                col = kaw[4]
            c.px(rx, ry, col)
    # Round eave-end tiles (nokimaru-gawara) & cedar fascia beam along y=10..11
    for rx in range(2, 46):
        c.px(rx, 10, ibu[6] if rx % 4 == 0 else kaw[1])
    c.hline(2, 45, 11, ced[4])

    # Short indigo shop valence curtain (mizuhiki-noren) under eaves (x=6..41, y=12..14)
    c.rect(6, 12, 41, 14, nav[1])
    for slot_x in (14, 23, 32):
        c.px(slot_x, 14, dwd[0])       # noren slit gaps
    for mx in (10, 18, 27, 36):
        c.px(mx, 13, whi[6])           # crisp white publisher crests (hanmoto-jirushi)
        c.px(mx + 1, 13, crm[5])

    # --- 3) Hanging Ukiyo-e Woodblock Print Gallery Backboard (x=6..41, y=15..29) ---
    c.rect(6, 15, 41, 29, dwd[1])
    # Horizontal bamboo hanging rod at y=15
    c.hline(6, 41, 15, yel[3])

    # Four distinct iconic Nishiki-e full-color woodblock prints hanging side-by-side (each 7x11 px)
    # Print 1 (x=7..14, y=16..26): Hokusai-style "Great Wave off Kanagawa & Mt. Fuji"
    c.rect(7, 16, 14, 26, crm[6])
    c.frame(7, 16, 14, 26, kin[2])
    c.rect(8, 17, 13, 20, yel[5])      # warm cream Edo sky
    # Distant snow-capped Mt. Fuji at (11..13, 21..22)
    c.px(12, 21, whi[6])
    c.hline(11, 13, 22, blu[2])
    c.px(12, 22, whi[5])
    # Curling Prussian-blue Great Wave claw on left & rolling sea below
    for wx, wy, wc in (
        (8, 18, whi[6]), (9, 18, whi[6]), (10, 18, blu[4]),
        (8, 19, blu[3]), (9, 19, nav[2]), (10, 19, whi[6]),
        (8, 20, nav[2]), (9, 20, blu[3]),
        (8, 21, nav[1]), (9, 21, blu[2]), (10, 21, whi[6]),
        (8, 23, nav[2]), (9, 23, blu[3]), (10, 23, blu[4]), (11, 23, whi[6]), (12, 23, blu[3]), (13, 23, nav[2]),
        (8, 24, nav[1]), (9, 24, nav[2]), (10, 24, blu[2]), (11, 24, blu[3]), (12, 24, nav[2]), (13, 24, nav[1]),
        (8, 25, blu[3]), (9, 25, whi[5]), (10, 25, nav[1]), (11, 25, nav[2]), (12, 25, blu[2]), (13, 25, nav[1]),
    ):
        c.px(wx, wy, wc)
    c.px(13, 18, red[3])               # red vertical cartouche title stamp

    # Print 2 (x=16..23, y=16..26): Sharaku-style Kabuki Actor Portrait (Yakusha-e)
    c.rect(16, 16, 23, 26, kin[4])     # mica-grey background
    c.frame(16, 16, 23, 26, kin[2])
    # Black chonmage topknot hair & bold white actor face with crimson kumadori lines
    c.hline(18, 21, 18, kur[0])
    c.px(17, 19, kur[0])
    c.px(22, 19, kur[0])
    c.rect(18, 19, 21, 22, whi[6])
    c.px(18, 20, red[3])               # fierce red kumadori eye/cheek streak
    c.px(21, 20, red[3])
    c.px(19, 20, kur[0])               # crossed kabuki glare (mie)
    c.px(20, 21, red[4])
    # Dramatic teal & gold patterned kimono shoulders (y=23..25)
    c.rect(17, 23, 22, 25, tea[2])
    c.px(19, 23, whi[6])
    c.px(20, 24, cha[7])
    c.px(18, 24, org[5])
    c.px(17, 17, red[3])               # red cartouche

    # Print 3 (x=25..32, y=16..26): Utamaro-style Edo Beauty (Bijin-ga)
    c.rect(25, 16, 32, 26, yel[5])
    c.frame(25, 16, 32, 26, kin[2])
    # Elaborate black Shimada updo hair studded with golden kanzashi hairpins
    c.rect(27, 18, 30, 19, kur[0])
    c.px(26, 18, cha[7])               # left kanzashi pin
    c.px(31, 18, org[5])               # right kanzashi pin
    c.rect(28, 20, 29, 22, whi[6])     # slender porcelain neck & face
    c.px(28, 21, red[3])               # tiny crimson lip
    # Vibrant sakura-pink & crimson kimono with dark obi
    c.rect(26, 23, 31, 25, pnk[3])
    c.vline(28, 23, 25, red[3])
    c.hline(27, 30, 25, kur[1])
    c.px(31, 17, red[3])

    # Print 4 (x=34..40, y=16..26): Hokusai "Red Fuji" (Gaifu Kaisei / Aka-Fuji)
    c.rect(34, 16, 40, 26, crm[6])
    c.frame(34, 16, 40, 26, kin[2])
    c.rect(35, 17, 39, 20, blu[4])     # clear cobalt sky with white cirrus stripes
    c.hline(35, 38, 18, whi[6])
    # Majestic terracotta-red Mt. Fuji cone (y=20..25)
    c.px(37, 20, whi[6])               # snowy summit
    c.hline(36, 38, 21, aka[5])
    c.px(37, 21, whi[5])
    c.hline(35, 39, 22, aka[4])
    c.hline(35, 39, 23, red[2])
    c.hline(35, 39, 24, mapl := R["maple"][2])
    c.hline(35, 39, 25, R["foliage"][2])  # dark pine forest at base

    # Hanging clips connecting prints to bamboo rod
    for cx_clip in (10, 19, 28, 37):
        c.px(cx_clip, 15, cha[6])
        c.px(cx_clip, 16, wod[3])

    # --- 4) Projecting 3/4 Cedar Print-Browsing Counter & Stacked Portfolios (x=3..44, y=28..45) ---
    c.rect(3, 28, 44, 36, dwd[0])
    # 3/4 Top wooden counter deck (y=29..34)
    c.rect(4, 29, 43, 34, fwd[4])
    c.hline(4, 41, 29, ced[5])
    c.hline(4, 43, 34, ced[6])         # sunlit front edge
    c.hline(4, 43, 35, wod[3])

    # Open print browsing trays & colorful ukiyo-e stacks on 3/4 counter top:
    # Left tray stack (x=7..16, y=29..33)
    c.rect(7, 29, 16, 33, dwd[1])
    c.rect(8, 29, 15, 32, crm[6])
    c.hline(9, 14, 30, blu[3])
    c.hline(9, 13, 31, red[3])
    c.hline(8, 15, 33, crm[4])         # paper stack thickness
    # Center stack (x=19..28, y=29..33)
    c.rect(19, 29, 28, 33, nav[1])     # indigo cloth print portfolio cover
    c.rect(20, 29, 27, 32, crm[6])
    c.rect(21, 30, 25, 31, org[4])
    c.px(23, 30, tea[3])
    # Right rolled scroll prints in bamboo holder / tied tubes (x=31..40, y=28..33)
    c.rect(31, 30, 40, 33, ced[2])
    for rx, rcol in ((32, crm[6]), (35, yel[5]), (38, whi[6])):
        c.rect(rx, 28, rx + 1, 32, rcol)
        c.px(rx, 30, red[3])           # red tying ribbon

    # Lower stall front slatted skirt & pasted colorful advertisement broadsheet (hikifuda, y=36..43)
    c.rect(6, 36, 41, 43, wod[2])
    for vx in range(7, 41, 3):
        c.vline(vx, 36, 43, dwd[1])
    # Broadsheet poster pasted on center-left front apron (x=14..25, y=37..42)
    c.rect(14, 37, 25, 42, crm[5])
    c.hline(15, 24, 38, red[3])        # bold red banner header "新板錦絵"
    c.vline(16, 39, 41, kur[1])
    c.vline(18, 39, 41, kur[1])
    c.rect(20, 39, 23, 41, blu[3])     # mini promo wave thumbnail
    c.px(21, 39, whi[6])

    return c


# ---------------------------------------------------------------------------
# 3. se-w02-shp-pot (3x3 = 48x48, Class A)
# 아리타·이마리 청화 도자기 진열 상점 선반
# Tiered wooden merchant shelf displaying crisp blue-and-white porcelain bowls and vases.
# ---------------------------------------------------------------------------
def make_shp_pot() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    whi = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    nav = R["navy"]
    tea = R["teal"]
    gls = R["glass"]
    red = R["red"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    strw = R["straw"]
    asp = R["asphalt"]

    # Ground contact shadow beneath stepped 3-tier Edo porcelain display stand
    c.rect(2, 44, 45, 46, asp[0])
    c.hline(4, 43, 47, asp[1])

    # --- 1) Stepped 3-Tier Cedar & Keyaki Wood Display Stand (Hina-dan style 3/4 geometry) ---
    # Tier 3 (highest/rearmost, x=5..42, top plane y=11..14, front riser y=15..20)
    c.rect(5, 10, 42, 21, dwd[0])
    c.rect(6, 11, 41, 14, ced[4])
    c.hline(6, 40, 11, ced[6])
    c.hline(6, 41, 14, ced[5])
    c.rect(6, 15, 41, 20, wod[2])

    # Tier 2 (middle step projecting forward, x=3..44, top plane y=21..25, front riser y=26..30)
    c.rect(3, 20, 44, 31, dwd[0])
    c.rect(4, 21, 43, 25, fwd[4])
    c.hline(4, 42, 21, ced[5])
    c.hline(4, 43, 25, ced[6])
    c.rect(4, 26, 43, 30, wod[2])

    # Tier 1 (lowest/deepest front counter step, x=2..45, top plane y=31..37, front apron & legs y=38..44)
    c.rect(2, 30, 45, 44, dwd[0])
    c.rect(3, 31, 44, 37, fwd[4])
    c.hline(3, 43, 31, ced[5])
    c.hline(3, 44, 37, ced[6])
    c.hline(3, 44, 38, wod[3])
    c.rect(4, 39, 43, 43, wod[2])
    # Open floor cutouts between 3 sturdy timber legs at y=43..44
    for gx0, gx1 in ((8, 20), (27, 39)):
        c.rect(gx0, 43, gx1, 44, asp[0])

    # --- 2) Upper Tier Porcelain: Tall Arita Vases, Imari Charger Plate & Gourd Flask (y=2..13) ---
    # (A) Tall Bulbous Blue-and-White Arita Sometsuke Vase on Left (x=7..14, y=3..13)
    c.rect(9, 3, 12, 4, blu[1])        # flared mouth rim outline
    c.hline(10, 11, 3, whi[6])
    c.rect(9, 5, 12, 6, whi[5])        # slender neck
    c.px(10, 5, blu[3])
    c.ellipse(10.5, 9.5, 3.6, 3.6, nav[1])
    c.ellipse(10.5, 9.5, 2.7, 2.7, whi[6])
    c.px(9, 8, whi[6])                 # glossy porcelain specular
    # Cobalt blue sometsuke peony/scroll painting
    for px_x, px_y, pc in (
        (10, 8, blu[3]), (11, 9, blu[2]), (9, 10, blu[3]),
        (12, 10, nav[2]), (10, 11, blu[4]), (11, 11, blu[2]),
    ):
        c.px(px_x, px_y, pc)
    c.hline(9, 12, 13, cwh[3])         # foot ring resting on top shelf

    # (B) Round Imari Kinrande Gold-Red-Cobalt Charger Plate on Wood Easel in Center (x=17..28, y=2..13)
    c.px(19, 13, dwd[1])               # left easel foot
    c.px(26, 13, dwd[1])               # right easel foot
    c.ellipse(22.5, 7.5, 5.3, 5.3, nav[1])
    c.ellipse(22.5, 7.5, 4.3, 4.3, whi[6])
    # Imari brocade pattern: alternating cobalt blue, vermilion red & gold leaf panels
    for px_x, px_y, pc in (
        (21, 4, blu[2]), (22, 4, cha[7]), (23, 4, red[3]),
        (19, 6, red[3]), (20, 6, org[5]), (25, 6, blu[2]), (26, 6, red[3]),
        (19, 8, blu[3]), (22, 7, red[3]), (23, 7, cha[7]), (22, 8, org[5]), (26, 8, blu[2]),
        (20, 10, cha[7]), (21, 10, red[3]), (24, 10, blu[3]), (25, 10, org[4]),
    ):
        c.px(px_x, px_y, pc)

    # (C) Double-Gourd (Hyotan) Blue & White Sake Bottle + Tall Cylinder Vase on Right (x=31..40, y=3..13)
    # Gourd bottle (x=31..35, y=4..13)
    c.rect(32, 4, 34, 5, nav[1])
    c.px(33, 4, whi[6])
    c.ellipse(33.0, 6.5, 1.8, 1.5, whi[6])
    c.px(33, 6, blu[3])
    c.ellipse(33.0, 10.5, 2.6, 2.5, nav[1])
    c.ellipse(33.0, 10.5, 1.8, 1.8, whi[6])
    c.px(33, 10, blu[2])
    c.px(34, 11, blu[3])
    # Slender cobalt-glazed tokuri vase (x=37..40, y=5..13)
    c.rect(37, 5, 40, 13, nav[0])
    c.rect(38, 6, 39, 12, blu[2])
    c.vline(38, 6, 11, blu[4])
    c.px(38, 5, whi[6])
    c.px(39, 5, whi[5])

    # --- 3) Middle Tier Porcelain: Nested Chawan Rice Bowls, Lidded Tureen & Celadon Teapot (y=16..24) ---
    # Helper for stacked blue-and-white porcelain bowls showing 3/4 oval concave mouth
    def draw_bowl_stack(cx: int, y_base: int, count: int) -> None:
        for i in range(count):
            by = y_base - i * 2
            c.hline(cx - 2, cx + 2, by, nav[1])
            c.hline(cx - 3, cx + 3, by - 1, cwh[3])
            c.px(cx - 2, by - 1, whi[6])
            c.px(cx, by - 1, blu[3])
            c.px(cx + 2, by - 1, blu[2])
        # Top bowl 3/4 concave interior oval
        ty = y_base - (count - 1) * 2 - 2
        c.hline(cx - 2, cx + 2, ty - 1, blu[3])
        c.hline(cx - 3, cx + 3, ty, whi[6])
        c.hline(cx - 2, cx + 2, ty, cwh[4])    # recessed inner bowl shadow
        c.px(cx - 3, ty, blu[3])
        c.px(cx + 3, ty, blu[2])

    draw_bowl_stack(9, 24, 3)
    draw_bowl_stack(18, 24, 2)

    # Covered Imari Lidded Chawanmushi / Tureen Bowl in center-right (x=23..30, y=17..24)
    c.ellipse(26.5, 21.5, 3.6, 2.5, nav[1])
    c.ellipse(26.5, 21.5, 2.8, 1.8, whi[6])
    c.px(25, 22, red[3])
    c.px(27, 22, blu[3])
    c.hline(24, 29, 19, blu[2])        # lid rim
    c.hline(25, 28, 18, whi[6])        # domed lid top
    c.hline(26, 27, 17, cha[7])        # golden lid finial knob

    # Pale Celadon (Seiji) Kyusu Teapot & Pair of Yunomi Teacups on right (x=33..42, y=18..24)
    c.ellipse(36.5, 21.5, 3.0, 2.3, tea[1])
    c.ellipse(36.5, 21.5, 2.2, 1.6, gls[5])
    c.px(36, 19, gls[6])               # teapot lid knob
    c.px(33, 20, gls[5])               # spout left
    c.hline(39, 40, 20, wod[3])        # side wooden kyusu handle
    # Tiny white-and-blue yunomi cup at x=41..42
    c.rect(41, 21, 42, 24, whi[6])
    c.px(41, 22, blu[3])
    c.px(42, 23, cwh[3])

    # --- 4) Lower Front Shelf: Wide Painted Carp Platter, Mamezara Dishes & Straw Packing Basket (y=28..36) ---
    # Wide oval Blue-and-White Sometsuke Serving Platter on Left (x=5..17, y=31..36)
    c.ellipse(11.0, 33.5, 5.8, 2.6, nav[1])
    c.ellipse(11.0, 33.5, 4.8, 1.8, whi[6])
    # Cobalt blue wave/carp motif painted inside platter
    for px_x, px_y, pc in (
        (8, 33, blu[3]), (9, 33, blu[2]), (10, 34, blu[3]),
        (12, 33, blu[4]), (13, 33, nav[2]), (14, 34, blu[3]),
    ):
        c.px(px_x, px_y, pc)

    # Neat pairs of small square/round Mamezara soy dishes in center (x=20..31, y=31..36)
    for mx0, pcol in ((20, blu[3]), (26, red[3])):
        c.rect(mx0, 32, mx0 + 4, 35, nav[1])
        c.rect(mx0 + 1, 32, mx0 + 3, 34, whi[6])
        c.px(mx0 + 2, 33, pcol)

    # Woven Straw Shipping Basket cushioned with straw holding wrapped porcelain jars on Right (x=33..43, y=28..36)
    c.rect(33, 30, 43, 36, dwd[1])
    c.rect(34, 31, 42, 35, yel[3])
    for sy in range(31, 36):
        for sx in range(34, 43):
            if (sx + sy) % 2 == 0:
                c.px(sx, sy, cha[5] if sy > 32 else yel[4])
    # Golden straw cushioning & two porcelain jars nestled inside basket top (y=28..31)
    c.hline(34, 42, 30, yel[5])
    c.rect(35, 28, 37, 30, whi[6])
    c.px(36, 29, blu[3])
    c.rect(39, 28, 41, 30, whi[6])
    c.px(40, 29, red[3])

    return c


# ---------------------------------------------------------------------------
# 4. se-w02-shp-fan (3x2 = 48x32, Class A)
# 종이 접부채(센스)·기름우산(와가사) 진열대
# Bright street stall fanned out with painted folding fans and open crimson oiled-paper umbrellas.
# ---------------------------------------------------------------------------
def make_shp_fan() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    pnk = R["pink"]
    nav = R["navy"]
    blu = R["blue"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    kur = R["kuro"]
    mid = R["midori"]
    asp = R["asphalt"]

    # Ground contact shadow under fan display stand & umbrella barrel
    c.rect(2, 28, 32, 30, asp[0])
    c.rect(33, 28, 45, 30, asp[0])

    # --- 1) Left & Center Two-Tier Folding-Fan (Sensu) Display Counter (x=2..31, y=7..29) ---
    c.rect(2, 13, 31, 28, dwd[0])
    # 3/4 Lower table top covered in deep indigo merchant cloth (x=3..30, y=15..22)
    c.rect(3, 15, 30, 22, nav[1])
    c.hline(3, 29, 15, nav[3])
    c.hline(3, 30, 22, nav[2])
    # Raised rear cedar riser shelf along y=10..15 (x=4..29)
    c.rect(4, 10, 29, 15, dwd[0])
    c.rect(5, 11, 28, 13, ced[4])
    c.hline(5, 27, 11, ced[6])
    c.hline(5, 28, 14, wod[2])

    # Front cedar apron & sturdy corner legs (y=23..28)
    c.hline(3, 30, 23, ced[5])
    c.rect(3, 24, 30, 27, wod[2])
    c.rect(7, 27, 26, 28, asp[0])      # open leg arch

    # Helper to draw a crisp semi-circular spread Sensu folding fan on a bamboo easel
    def draw_sensu(cx: int, cy: int, rim_c: tuple[int, int, int, int], body_c: tuple[int, int, int, int], motif_c: tuple[int, int, int, int]) -> None:
        # Fan arc radius ~5px extending upward from pivot (cx, cy)
        for dy in range(-5, 1):
            for dx in range(-5, 6):
                dist = math.hypot(dx, dy * 1.15)
                if abs(dx) <= -dy * 1.35 + 1.2 and 1.8 <= dist <= 5.2:
                    col = rim_c if dist >= 4.2 else body_c
                    c.px(cx + dx, cy + dy, col)
                elif dist < 1.8 and dy <= 0 and abs(dx) <= 1:
                    # Bamboo fan ribs converging to pivot (kaname)
                    c.px(cx + dx, cy + dy, yel[4] if dx <= 0 else cha[5])
        c.px(cx, cy - 3, motif_c)
        c.px(cx - 1, cy - 3, motif_c)
        c.px(cx, cy + 1, dwd[1])       # wooden easel stand foot

    # Three vibrant painted Sensu folding fans displayed along upper riser (y=5..12):
    # 1. Imperial Gold & Rising Red Sun Sensu (cx=9, cy=11)
    draw_sensu(9, 11, org[5], cha[7], red[3])
    # 2. White Washi & Pink Sakura Blossom Sensu (cx=17, cy=11)
    draw_sensu(17, 11, pnk[4], whi[6], red[4])
    # 3. Edo Indigo & White Wave Sensu (cx=25, cy=11)
    draw_sensu(25, 11, nav[2], blu[4], whi[6])

    # Lower 3/4 counter foreground items (y=16..21):
    # Two round Uchiwa paddle fans laying flat in 3/4 perspective on left-center (x=5..18)
    # Uchiwa 1: Vermilion red morning-glory fan
    c.ellipse(8.0, 18.5, 2.8, 1.8, red[3])
    c.px(8, 18, whi[6])
    c.px(7, 18, red[4])
    c.vline(8, 20, 21, yel[4])         # flat bamboo uchiwa handle
    # Uchiwa 2: Emerald green pine fan
    c.ellipse(15.0, 18.5, 2.8, 1.8, mid[5])
    c.px(15, 18, yel[5])
    c.px(14, 18, mid[6])
    c.vline(15, 20, 21, yel[4])
    # Paulownia-wood boxed gift folding fans on right of table (x=20..28, y=16..21)
    c.rect(20, 16, 28, 18, ced[6])
    c.hline(20, 28, 18, ced[3])
    c.vline(24, 16, 18, red[3])        # red noshi gift ribbon
    c.rect(21, 19, 29, 21, whi[6])     # open sample box showing folded fan stick
    c.hline(22, 28, 20, cha[7])

    # --- 2) Right Side: Open Crimson Janome-gasa Oiled-Paper Umbrella & Bamboo Stand Barrel (x=29..46, y=1..29) ---
    # Hooped cedar umbrella barrel stand at bottom-right (x=34..43, y=18..28)
    c.rect(34, 18, 43, 28, dwd[0])
    c.rect(35, 19, 42, 27, ced[3])
    c.vline(35, 19, 27, ced[4])
    c.vline(41, 19, 27, wod[2])
    c.hline(35, 42, 21, cha[6])        # braided bamboo hoop upper
    c.hline(35, 42, 25, cha[5])        # braided bamboo hoop lower
    # Closed rolled indigo & golden oiled-paper umbrellas sticking out of barrel on right (x=40..45, y=12..20)
    c.line(40, 19, 44, 13, nav[2])
    c.line(41, 19, 45, 13, blu[3])
    c.px(45, 12, yel[5])               # bamboo tip
    c.line(39, 19, 42, 11, org[4])
    c.px(42, 10, yel[5])

    # Bamboo shaft rising from barrel into the open crimson wagasa canopy
    c.vline(37, 13, 20, yel[4])
    c.vline(38, 14, 20, dwd[2])

    # Grand Open Crimson & White Bullseye Wagasa (Janome-gasa) Canopy tilted in 3/4 top-down view!
    # Center of tilted umbrella dome at (37.0, 9.0), rx=8.2, ry=6.8
    ucx, ucy, urx, ury = 37.0, 9.0, 8.2, 6.8
    for y in range(1, 17):
        for x in range(28, 47):
            dx = (x - ucx) / urx
            dy = (y - ucy) / ury
            r = math.hypot(dx, dy)
            if r <= 1.03:
                # Top-left lighting factor across dome
                lit = (dx + dy) < -0.15
                shade = (dx + dy) > 0.35
                # Radial bamboo spoke test (12 ribs)
                ang = math.atan2(dy, dx)
                spoke = any(abs(((ang - k * math.pi / 6 + math.pi) % (2 * math.pi)) - math.pi) < 0.09 for k in range(12))
                if r >= 0.92:
                    col = dwd[0] if shade else mapl[0]
                elif r < 0.16:
                    col = kur[1]       # oiled black crown cap (rokuro)
                elif 0.38 <= r <= 0.58:
                    # Iconic white Janome ("snake-eye") bullseye ring!
                    if spoke:
                        col = crm[4]
                    else:
                        col = whi[6] if lit else (crm[6] if not shade else crm[4])
                else:
                    # Rich crimson oiled washi paper
                    if spoke:
                        col = mapl[1] if shade else red[1]
                    elif lit:
                        col = red[4] if r < 0.38 else aka[5]
                    elif shade:
                        col = red[1]
                    else:
                        col = red[3]
                c.px(x, y, col)
    c.px(37, 8, cha[7])                # bamboo top finial pin

    return c


# ---------------------------------------------------------------------------
# 5. se-w02-shp-book (3x2 = 48x32, Class A)
# 화본·목판 서적 쌓인 에도 서점 카운터
# Bookshop timber desk stacked with thread-bound blue Edo storybooks and woodblock plates.
# ---------------------------------------------------------------------------
def make_shp_book() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    nav = R["navy"]
    blu = R["blue"]
    tea = R["teal"]
    red = R["red"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    brk = R["brick"]
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow beneath Edo bookshop (shorin / kashihon-ya) counter
    c.rect(2, 28, 45, 30, asp[0])
    c.hline(4, 43, 31, asp[1])

    # --- 1) Solid 3/4 Zelkova & Cedar Bookshop Timber Desk (x=3..44, y=7..28) ---
    c.rect(3, 7, 44, 28, dwd[0])
    # Wide 3/4 Top Desk Plane (y=8..19)
    c.rect(4, 8, 43, 19, fwd[4])
    c.hline(4, 41, 8, ced[6])          # sunlit rear top edge
    c.vline(4, 8, 19, ced[5])
    # Subtle woodplank grain lines on top surface
    c.hline(4, 43, 12, fwd[3])
    c.hline(4, 43, 16, fwd[3])
    c.hline(4, 43, 19, ced[6])         # crisp sunlit front desk edge
    c.hline(3, 44, 20, wod[3])         # front overhang lip

    # Front Cabinet Facade with Twin Sliding Shoji/Wood Storage Doors (Hikido, y=21..27)
    c.rect(4, 21, 43, 27, wod[2])
    for dx0, dx1 in ((6, 23), (24, 41)):
        c.rect(dx0, 22, dx1, 26, ced[2])
        c.frame(dx0, 22, dx1, 26, dwd[1])
        for slat_x in range(dx0 + 3, dx1, 3):
            c.vline(slat_x, 23, 25, wod[2])
    # Recessed dark metal finger pulls
    c.px(21, 24, kur[0])
    c.px(26, 24, kur[0])
    # Pasted vertical new-release book notice slip on left stiles (x=5..6, y=21..26)
    c.rect(5, 21, 6, 26, crm[6])
    c.px(5, 22, red[3])
    c.vline(6, 23, 25, kur[1])

    # --- 2) Stacks of Thread-Bound Indigo Edo Storybooks (Wahon / Yotsume-toji) on Left (x=5..19, y=4..18) ---
    def draw_wahon_stack(x0: int, y_top: int, h_books: int, cover_hi: tuple[int, int, int, int], cover_lo: tuple[int, int, int, int]) -> None:
        # 3/4 book stack: 7px wide x 5px deep top cover + h_books*2px front white page fore-edge thickness
        y_cov_bot = y_top + 4
        y_stack_bot = y_cov_bot + h_books * 2
        c.rect(x0 - 1, y_top - 1, x0 + 7, y_stack_bot + 1, dwd[0])
        # Layered white washi page block front & left edges
        for py in range(y_cov_bot + 1, y_stack_bot + 1):
            is_seam = ((py - y_cov_bot) % 2 == 0)
            c.hline(x0, x0 + 6, py, cover_lo if is_seam else whi[6])
            c.px(x0 + 6, py, crm[4])
        # Top Indigo/Teal Book Cover (x0..x0+6, y_top..y_cov_bot)
        c.rect(x0, y_top, x0 + 6, y_cov_bot, cover_hi)
        # Yotsume-toji 4-hole white silk stab-binding stitches along right spine (x0+6)
        c.vline(x0 + 6, y_top, y_cov_bot, cover_lo)
        for sy in (y_top, y_top + 2, y_top + 4):
            c.px(x0 + 6, sy, whi[6])
        # Vertical white paper title slip (Daisen) pasted on top-left of cover
        c.vline(x0 + 1, y_top + 1, y_top + 3, whi[6])
        c.px(x0 + 1, y_top + 2, kur[1])

    # Tall rear-left stack of 3 deep-indigo Edo yomihon books (x=6..12, y=4..14)
    draw_wahon_stack(6, 4, 3, nav[3], nav[1])
    # Front-left stack of 2 cobalt-blue kusazoshi picture books (x=12..18, y=10..18)
    draw_wahon_stack(12, 10, 2, blu[3], nav[2])
    # Small teal poetry anthology stack behind center (x=15..21, y=5..11)
    draw_wahon_stack(15, 5, 1, tea[3], tea[1])

    # --- 3) Open Illustrated Woodblock Storybook (Ehon) Spread in Center (x=21..31, y=10..18) ---
    c.rect(21, 10, 31, 18, nav[0])
    # Left & Right open cream washi pages (x=22..25, x=27..30, y=11..16)
    c.rect(22, 11, 25, 16, whi[6])
    c.vline(26, 11, 17, kin[2])        # center bound gutter seam
    c.rect(27, 11, 30, 16, crm[6])
    c.hline(22, 30, 17, crm[4])        # page thickness along front edge
    # Left page: miniature color woodblock illustration (tiny Fuji & red torii/sun)
    c.px(23, 12, red[3])
    c.hline(23, 24, 14, blu[3])
    c.px(24, 13, whi[5])
    c.hline(22, 25, 15, tea[3])
    # Right page: vertical columns of crisp brush-printed Edo kana text
    c.vline(28, 12, 15, kur[2])
    c.vline(30, 12, 15, kur[2])

    # --- 4) Carved Cherry-Wood Printing Block Plate (Hangi) & Bamboo Baren on Right (x=33..42, y=8..18) ---
    # Carved cherry-wood woodblock plate (x=33..41, y=9..15)
    c.rect(33, 9, 41, 16, dwd[0])
    c.rect(34, 10, 40, 14, brk[4])     # warm sakura cherry-wood margin
    c.hline(34, 40, 15, brk[2])        # thick wooden block front bevel
    # Raised relief printing area freshly inked with sumi-black ink in center of block!
    c.rect(35, 11, 39, 13, kur[1])
    c.px(36, 12, brk[4])               # carved negative-space relief lines
    c.px(38, 11, brk[4])
    c.px(37, 13, kur[3])               # wet sumi sheen

    # Circular woven-bamboo Baren rubbing pad beside the plate (x=34..37, y=16..18)
    c.rect(34, 16, 37, 18, yel[4])
    c.hline(35, 36, 16, cha[7])        # braided bamboo handle twist across top
    c.px(35, 17, cha[5])
    # Tiny vermilion ink seal pad (shuniku) & brush at top-right corner (x=39..42, y=7..9)
    c.rect(39, 7, 41, 9, kur[1])
    c.px(40, 8, red[4])

    return c


# ---------------------------------------------------------------------------
# 6. se-w02-shp-mask (3x3 = 48x48, Class A)
# 여우·오카메·텐구 탈 걸린 축제 가면 좌판
# Wooden craft stall hung with painted white kitsune fox masks, tengu, and festival masks.
# ---------------------------------------------------------------------------
def make_shp_mask() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    pnk = R["pink"]
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    kur = R["kuro"]
    mid = R["midori"]
    asp = R["asphalt"]

    # Ground contact shadow beneath festival mask stall
    c.rect(2, 44, 45, 46, asp[0])
    c.hline(4, 43, 47, asp[1])

    # --- 1) Timber Stall Posts & Festive Red-and-White Striped 3/4 Sloped Awning (y=2..12) ---
    c.rect(4, 9, 6, 45, dwd[0])
    c.vline(5, 10, 44, ced[4])
    c.rect(41, 9, 43, 45, dwd[0])
    c.vline(42, 10, 44, wod[3])

    # 3/4 Sloped Festive Kohaku (Red & White) Striped Canvas Canopy Roof (x=2..45, y=2..11)
    c.rect(2, 2, 45, 11, dwd[0])
    c.hline(3, 44, 2, ced[5])          # top cedar ridge pole
    for ry in range(3, 10):
        for rx in range(3, 45):
            stripe = ((rx - 3) // 5) % 2
            lit = (ry <= 5)
            if stripe == 0:
                col = red[4] if lit else red[3]
            else:
                col = whi[6] if lit else crm[5]
            c.px(rx, ry, col)
    # Scalloped front awning valance & golden festival tassels along y=10..11
    for rx in range(3, 45):
        stripe = ((rx - 3) // 5) % 2
        c.px(rx, 10, red[2] if stripe == 0 else crm[4])
        c.px(rx, 11, cha[7] if rx % 5 == 2 else dwd[1])

    # Glowing Red Festival Paper Chochin Lantern hanging off left post (x=1..5, y=12..21)
    c.hline(2, 4, 12, kur[1])
    c.rect(1, 13, 5, 19, red[1])
    c.rect(2, 13, 4, 19, red[3])
    c.vline(2, 14, 18, org[5])         # warm inner candle glow
    c.px(3, 15, yel[5])
    c.px(3, 17, kur[0])                # brush character mark on lantern
    c.hline(2, 4, 20, kur[1])
    c.px(3, 21, cha[6])

    # --- 2) Dark Lattice Mask Display Backboard & Hanging Festival Masks (x=6..41, y=12..29) ---
    c.rect(6, 12, 41, 29, nav[0])
    for gx in range(8, 41, 4):
        c.vline(gx, 12, 29, dwd[1])
    for gy in (15, 22, 27):
        c.hline(6, 41, gy, dwd[1])

    # Mask Helper Functions (each mask 5x6 or 6x6 px, crisp iconic silhouette!)
    def draw_kitsune(x0: int, y0: int) -> None:
        # Pointed white fox ears tipped in vermilion + tapered fox snout
        c.px(x0, y0, red[3])
        c.px(x0 + 4, y0, red[3])
        c.px(x0, y0 + 1, whi[6])
        c.px(x0 + 4, y0 + 1, crm[5])
        c.rect(x0, y0 + 2, x0 + 4, y0 + 4, whi[6])
        c.px(x0 + 4, y0 + 3, crm[5])
        # Slanted narrow fox eyes & red forehead/whisker markings
        c.px(x0 + 1, y0 + 3, kur[0])
        c.px(x0 + 3, y0 + 3, kur[0])
        c.px(x0 + 2, y0 + 2, red[3])
        c.px(x0, y0 + 4, red[4])
        c.px(x0 + 4, y0 + 4, red[3])
        # Tapered white snout & black nose tip at y0+5
        c.hline(x0 + 1, x0 + 3, y0 + 5, whi[6])
        c.px(x0 + 2, y0 + 5, kur[0])

    def draw_tengu(x0: int, y0: int) -> None:
        # Fierce crimson Tengu face with black tokin cap, glaring gold/dark eyes & protruding long red nose!
        c.hline(x0 + 1, x0 + 3, y0, kur[1])     # tiny black yamabushi tokin cap
        c.rect(x0, y0 + 1, x0 + 4, y0 + 5, red[3])
        c.vline(x0, y0 + 1, y0 + 4, red[4])
        c.vline(x0 + 4, y0 + 2, y0 + 5, red[1])
        # Furrowed dark brows & glaring eyes
        c.px(x0 + 1, y0 + 2, kur[0])
        c.px(x0 + 3, y0 + 2, kur[0])
        # Protruding 3D long red nose projecting down-left with bright highlight & side shadow
        c.px(x0 + 2, y0 + 2, aka[6])
        c.px(x0 + 2, y0 + 3, red[4])
        c.px(x0 + 1, y0 + 4, aka[5])
        c.px(x0 + 3, y0 + 4, kur[0])            # nose cast shadow / fierce mustache

    def draw_okame(x0: int, y0: int) -> None:
        # Plump smiling white Okame face with black center-parted hair & rosy pink cheeks
        c.hline(x0 + 1, x0 + 3, y0, kur[0])
        c.px(x0, y0 + 1, kur[0])
        c.px(x0 + 4, y0 + 1, kur[0])
        c.rect(x0 + 1, y0 + 1, x0 + 3, y0 + 2, whi[6])
        c.rect(x0, y0 + 2, x0 + 4, y0 + 4, whi[6])
        c.hline(x0 + 1, x0 + 3, y0 + 5, crm[5])
        # Arched smiling eyes, rosy cheeks & tiny red mouth
        c.px(x0 + 1, y0 + 2, kur[1])
        c.px(x0 + 3, y0 + 2, kur[1])
        c.px(x0, y0 + 3, pnk[4])
        c.px(x0 + 4, y0 + 3, pnk[4])
        c.px(x0 + 2, y0 + 4, red[3])

    def draw_oni(x0: int, y0: int, body_hi: tuple[int, int, int, int], body_lo: tuple[int, int, int, int]) -> None:
        # Horned Oni festival mask (blue or red) with twin golden horns & white fangs
        c.px(x0, y0, yel[5])
        c.px(x0 + 4, y0, org[5])
        c.rect(x0, y0 + 1, x0 + 4, y0 + 5, body_hi)
        c.vline(x0 + 4, y0 + 1, y0 + 5, body_lo)
        c.px(x0 + 1, y0 + 2, yel[5])            # golden demon eyes
        c.px(x0 + 3, y0 + 2, yel[5])
        c.hline(x0 + 1, x0 + 3, y0 + 4, kur[0])
        c.px(x0 + 1, y0 + 4, whi[6])            # white fang left
        c.px(x0 + 3, y0 + 4, whi[6])            # white fang right

    # Top row of 4 iconic masks (y=13..18): Kitsune, Red Tengu, Smiling Okame, Blue Oni
    draw_kitsune(8, 13)
    draw_tengu(16, 13)
    draw_okame(24, 13)
    draw_oni(33, 13, blu[3], nav[2])

    # Second staggered row of 4 masks (y=21..26): Golden/White Kitsune, Hyottoko/Okame, Red Oni, Kitsune
    draw_oni(9, 21, red[3], mapl[1])
    draw_kitsune(17, 21)
    draw_tengu(25, 21)
    draw_kitsune(33, 21)

    # --- 3) Crimson-Cloth Covered 3/4 Display Counter Table (x=3..44, y=28..45) ---
    c.rect(3, 28, 44, 37, dwd[0])
    # Crimson hi-mosen felt cloth draping over the 3/4 counter top (y=29..34) and hanging down front skirt (y=35..38)
    c.rect(4, 29, 43, 34, red[2])
    c.hline(4, 41, 29, red[3])
    c.hline(4, 43, 34, red[4])         # bright front cloth fold edge
    c.rect(4, 35, 43, 38, mapl[2])
    c.hline(4, 43, 38, cha[6])         # gold-trimmed hem of crimson stall cloth
    # Exposed lower cedar trestle stretcher & legs (y=39..44)
    c.rect(6, 39, 41, 43, wod[2])
    for gx0, gx1 in ((9, 21), (26, 38)):
        c.rect(gx0, 41, gx1, 44, asp[0])

    # Merchandise arranged on the 3/4 counter surface (y=29..33):
    # Flat-laid White Kitsune Mask with dangling red silk tassel cords (x=7..13, y=29..33)
    c.rect(8, 30, 12, 32, whi[6])
    c.px(7, 29, red[4])
    c.px(12, 29, red[4])
    c.px(9, 31, kur[0])
    c.px(11, 31, kur[0])
    c.px(10, 33, whi[6])
    # Flat-laid Emerald Shishimai Lion-Dance / Kappa Mask in center (x=18..23, y=30..33)
    c.rect(18, 30, 23, 33, mid[4])
    c.hline(19, 22, 30, cha[7])
    c.px(19, 31, yel[5])
    c.px(22, 31, yel[5])
    c.hline(19, 22, 32, whi[6])
    # Colorful festival pinwheels (kazaguruma) & braided cords on right (x=28..40, y=29..33)
    for px_c, c1, c2 in ((30, yel[5], blu[4]), (37, whi[6], pnk[4])):
        c.px(px_c, 31, cha[7])
        c.px(px_c - 1, 30, c1)
        c.px(px_c + 1, 32, c1)
        c.px(px_c + 1, 30, c2)
        c.px(px_c - 1, 32, c2)
        c.px(px_c, 33, yel[4])

    return c


# ---------------------------------------------------------------------------
# 7. se-w02-shp-lacq (3x2 = 48x32, Class A)
# 붉은 칠기 밥그릇·도시락통(주바코) 진열대
# Polished merchant counter showcasing glossy red-and-black gold-trimmed lacquerware boxes.
# ---------------------------------------------------------------------------
def make_shp_lacq() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    kur = R["kuro"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath shikki-ya (lacquerware merchant) counter
    c.rect(2, 28, 45, 30, asp[0])
    c.hline(4, 43, 31, asp[1])

    # --- 1) Polished Dark Keyaki Merchant Display Counter (x=3..44, y=8..28) ---
    c.rect(3, 8, 44, 28, dwd[0])
    # Broad 3/4 Top Counter Deck (y=9..20)
    c.rect(4, 9, 43, 20, wod[4])
    c.hline(4, 41, 9, ced[5])
    c.vline(4, 9, 20, ced[4])
    c.hline(4, 43, 20, ced[5])         # crisp sunlit front counter arris
    c.hline(3, 44, 21, dwd[2])

    # Subtle rear display riser board along back of counter (x=5..24, y=7..12)
    c.rect(5, 7, 24, 12, kur[0])
    c.rect(6, 8, 23, 10, kur[2])
    c.hline(6, 22, 8, kur[4])
    c.hline(6, 23, 11, cha[5])         # gold-trimmed display stand

    # Front vertical slatted lattice & cabinet base (y=22..27)
    c.rect(4, 22, 43, 27, dwd[2])
    for sx in range(6, 42, 2):
        c.vline(sx, 23, 26, dwd[1])
    for gx0, gx1 in ((9, 20), (27, 38)):
        c.rect(gx0, 27, gx1, 28, asp[0])

    # --- 2) Three-Tier Stacked Glossy Maki-e Jubako Bento Box on Rear-Left Riser (x=7..15, y=3..14) ---
    c.rect(7, 3, 15, 14, kur[0])
    # 3/4 Top lid of Jubako: jet-black roiro-urushi with gold pine/plum maki-e & glossy white highlight!
    c.rect(8, 4, 14, 7, kur[1])
    c.px(8, 4, whi[6])                 # crisp urushi mirror specular dot
    c.hline(9, 12, 4, kur[4])
    # Gold maki-e floral spray across lid
    for gx, gy, gc in ((10, 5, cha[7]), (11, 5, yel[5]), (12, 6, org[5]), (11, 6, red[4])):
        c.px(gx, gy, gc)
    # Three stacked tiers separated by vermilion-red & gold lacquer rims (y=8..13)
    for tier_y in (8, 10, 12):
        c.hline(8, 14, tier_y, red[3])
        c.px(8, tier_y, red[4])
        c.hline(8, 14, tier_y + 1, kur[1])
        c.px(11, tier_y + 1, cha[6])   # gold maki-e front crest

    # --- 3) Open Single Jubako Tier Revealing Vivid Vermilion Interior Compartments (x=15..23, y=12..19) ---
    c.rect(15, 12, 23, 19, kur[0])
    # Glossy black outer wall front (y=17..18)
    c.hline(16, 22, 17, cha[6])        # gold rim line
    c.hline(16, 22, 18, kur[2])
    # Vivid shu-nuri vermilion 4-compartment interior (x=16..22, y=13..16)
    c.rect(16, 13, 22, 16, red[3])
    c.hline(16, 22, 13, red[2])        # inner back wall shadow
    c.vline(19, 13, 16, red[4])        # cross-shaped divider top highlight
    c.hline(16, 22, 15, red[4])

    # --- 4) Square Black-and-Red Oshiki Serving Tray with Glossy Soup Bowls (Wan, x=25..35, y=8..19) ---
    # Rear pair of lidded vermilion lacquer bowls on riser/back (x=17..23, y=5..10)
    for bx in (17, 21):
        c.rect(bx, 6, bx + 2, 9, mapl[0])
        c.hline(bx, bx + 2, 7, red[4])
        c.hline(bx, bx + 2, 8, cha[6])
        c.px(bx + 1, 5, red[3])        # domed lid finial

    # Rectangular vermilion-rimmed black lacquer tray on center-right counter (x=25..35, y=11..19)
    c.rect(25, 11, 35, 19, mapl[0])
    c.frame(25, 11, 35, 18, red[3])
    c.hline(25, 35, 19, red[1])
    c.rect(26, 12, 34, 17, kur[1])     # glossy black tray bed

    # Bowl 1 inside tray (x=26..29, y=12..16): Black outer bowl with vivid red interior!
    c.rect(26, 13, 29, 16, kur[0])
    c.hline(26, 29, 12, cha[6])
    c.hline(27, 28, 13, red[4])        # vermilion bowl interior
    c.hline(27, 28, 15, kur[3])
    # Bowl 2 inside tray (x=31..34, y=12..16): Vermilion outer bowl with glossy black interior & gold rim!
    c.rect(31, 13, 34, 16, red[2])
    c.hline(31, 34, 12, cha[7])
    c.hline(32, 33, 13, kur[1])        # black interior
    c.px(31, 14, aka[6])               # glossy red specular

    # --- 5) Ceremonial Vermilion Sake Pourer (Choshi) & 3-Tier Sakazuki Cups on Right (x=36..42, y=8..18) ---
    # Vermilion & gold lacquer sake kettle (x=37..42, y=8..14)
    c.hline(38, 41, 8, kur[1])         # arched black-lacquer handle
    c.vline(38, 8, 10, kur[1])
    c.vline(41, 8, 10, kur[1])
    c.ellipse(39.5, 12.0, 2.5, 2.0, mapl[0])
    c.ellipse(39.5, 12.0, 1.8, 1.4, red[3])
    c.px(39, 11, cha[7])               # gold lid knob
    c.px(38, 11, red[4])               # glossy highlight
    c.px(36, 11, red[3])               # pouring spout left

    # Stacked shallow vermilion Sakazuki ceremonial sake saucers on tiny black stand (x=37..41, y=15..18)
    c.rect(37, 17, 41, 18, kur[0])
    c.hline(37, 41, 16, red[3])
    c.hline(38, 40, 15, red[4])
    c.px(39, 15, cha[7])               # gold maki-e center inside top saucer

    return c


# ---------------------------------------------------------------------------
# 8. se-w02-shp-abac (3x2 = 48x32, Class A)
# 상점 주인장 격자(코시) 계산대·주판·장부
# Edo merchant's low lattice counting desk with wooden soroban abacus and bound ledger.
# ---------------------------------------------------------------------------
def make_shp_abac() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    red = R["red"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow beneath Edo merchant Choba counting desk
    c.rect(3, 28, 44, 30, asp[0])
    c.hline(5, 42, 31, asp[1])

    # --- 1) Low 3-Sided Choba-Goshi Cedar Lattice Enclosure at Rear & Sides (x=4..43, y=3..18) ---
    # Rear upright lattice fence (x=5..42, y=3..10): top rail at y=3..4, vertical bars every 3px
    c.rect(5, 3, 42, 4, dwd[0])
    c.hline(6, 41, 3, ced[5])          # sunlit top rail of choba-goshi
    c.hline(6, 41, 7, wod[3])          # middle horizontal transom bar
    for kx in range(6, 42, 3):
        c.vline(kx, 4, 10, ced[3] if kx < 30 else wod[3])
        c.vline(kx + 1, 4, 10, dwd[1])
    # Corner posts (x=4..5 and x=42..43) stepping forward in 3/4 perspective along sides (y=3..16)
    c.rect(4, 3, 5, 20, dwd[0])
    c.vline(5, 4, 19, ced[4])
    c.rect(42, 3, 43, 20, dwd[0])
    c.vline(42, 4, 19, wod[3])
    # Left & Right side wing lattice rails sloping down-forward from y=4 to y=13
    for step, sy in enumerate(range(5, 13)):
        c.px(4, sy, ced[5])
        c.px(43, sy, ced[3])

    # --- 2) Polished Low Merchant Counting Desk Top & Iron-Bound Drawers (x=4..43, y=10..28) ---
    c.rect(4, 10, 43, 28, dwd[0])
    # Broad 3/4 Writing Desk Surface (x=6..41, y=10..20)
    c.rect(6, 10, 41, 20, fwd[3])
    c.hline(6, 40, 10, fwd[4])
    c.hline(6, 41, 15, fwd[2])
    c.hline(5, 42, 20, ced[5])         # crisp sunlit front desk edge
    c.hline(4, 43, 21, wod[2])

    # Front Choba-dansu (merchant chest of coin/seal drawers with iron corner plates, y=22..27)
    c.rect(5, 22, 42, 27, wod[2])
    for dx0, dx1 in ((6, 16), (18, 29), (31, 41)):
        c.rect(dx0, 23, dx1, 26, ced[2])
        c.frame(dx0, 23, dx1, 26, dwd[1])
        mx = (dx0 + dx1) // 2
        c.hline(mx - 1, mx + 1, 24, kur[0])  # iron warabite pull
        c.px(mx, 25, stl[3])
    # Iron corner reinforcement brackets
    for ix, iy in ((5, 22), (42, 22), (5, 27), (42, 27)):
        c.px(ix, iy, kur[1])

    # --- 3) Thick Bound Edo Merchant Account Ledger (Daifukucho) on Left (x=7..15, y=11..19) ---
    c.rect(7, 11, 15, 19, dwd[1])
    # Thick cream washi paper block (2px front page depth at y=18..19)
    c.rect(8, 12, 14, 17, crm[6])
    c.hline(8, 14, 18, whi[5])
    c.hline(8, 14, 19, kin[3])
    # Top hanging cord loop at rear-top of Daifukucho (x=11, y=10..11)
    c.px(11, 10, red[3])
    c.hline(8, 14, 12, kin[4])         # stitched spine top binding
    # Bold vertical ink calligraphy "大福帳" down center of ledger cover + red shop seal!
    c.vline(11, 13, 16, kur[0])
    c.px(10, 14, kur[1])
    c.px(12, 14, kur[1])
    c.px(9, 16, red[3])                # vermilion merchant hanko stamp

    # --- 4) Classic Wooden Soroban (Japanese Abacus) in Center (x=17..29, y=12..18) ---
    c.rect(17, 12, 29, 18, dwd[0])     # dark ebony/rosewood outer soroban frame
    c.frame(17, 12, 29, 18, dwd[1])
    c.hline(18, 28, 14, whi[5])        # ivory/bone reckoning divider beam (hari)
    # 9 vertical bamboo rods with golden boxwood upper heaven beads (y=13) & lower earth beads (y=15..17)
    for rx in range(18, 29):
        if rx % 2 == 0:
            c.px(rx, 13, cha[7])       # heaven bead (go-dama)
            c.px(rx, 15, cha[7] if (rx // 2) % 2 == 0 else dwd[2])
            c.px(rx, 16, yel[4])
            c.px(rx, 17, cha[6] if (rx // 2) % 3 != 0 else dwd[2])
        else:
            c.px(rx, 13, dwd[2])
            c.vline(rx, 15, 17, cha[5] if rx in (19, 23, 27) else dwd[2])

    # --- 5) Black Suzuribako Inkstone Box, Brush & Stacked Gold Koban Coins on Right (x=31..41, y=11..19) ---
    # Open inkstone box (suzuribako, x=31..35, y=11..16)
    c.rect(31, 11, 35, 16, kur[0])
    c.rect(32, 12, 34, 15, kur[2])
    c.px(33, 12, cha[7])               # tiny brass water-dropper (suiteki)
    c.rect(32, 14, 34, 15, kur[0])     # wet sumi ink pool
    # Upright bamboo calligraphy brush resting in porcelain brush-stand at (36, 9..14)
    c.vline(36, 9, 12, yel[4])
    c.px(36, 8, whi[6])                # white goat-hair brush tip dipped in ink
    c.rect(35, 13, 37, 14, whi[5])

    # Gleaming stack of oval Edo Gold Koban coins & small iron Zeni-bako coin safe at front-right (x=35..41, y=15..19)
    # Two neat oval stacks of stamped gold Koban coins (x=35..38, y=16..19)
    c.rect(35, 16, 37, 19, org[3])
    c.rect(35, 16, 37, 18, cha[7])
    c.px(36, 16, yel[5])
    c.rect(38, 17, 40, 19, org[4])
    c.px(39, 17, yel[5])
    # Iron-bound mini coin lockbox behind coins (x=38..41, y=11..15)
    c.rect(38, 11, 41, 15, kur[1])
    c.hline(38, 41, 11, stl[4])
    c.px(39, 13, cha[6])               # brass keyhole plate

    return c


# ---------------------------------------------------------------------------
# 9. se-w02-shp-doll (3x2 = 48x32, Class A)
# 히나 인형·다루마·마네키네코 잡화 선반
# Cheerful shop shelf stocked with red daruma tumbling dolls and beckoning lucky cats.
# ---------------------------------------------------------------------------
def make_shp_doll() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    pnk = R["pink"]
    nav = R["navy"]
    blu = R["blue"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    kur = R["kuro"]
    mid = R["midori"]
    asp = R["asphalt"]

    # Ground contact shadow under cheerful Edo folk-toy & doll shop shelf
    c.rect(2, 28, 45, 30, asp[0])
    c.hline(4, 43, 31, asp[1])

    # --- 1) Stepped 2-Tier 3/4 Display Stand Draped with Crimson Hi-Mosen Felt (x=3..44, y=9..28) ---
    # Upper Tier Platform draped in crimson felt cloth (x=4..43, top plane y=10..14, front drape y=15..17)
    c.rect(4, 9, 43, 18, dwd[0])
    c.rect(5, 10, 42, 14, red[2])
    c.hline(5, 41, 10, red[3])
    c.hline(5, 42, 14, red[4])         # bright front edge of upper crimson step
    c.rect(5, 15, 42, 17, mapl[2])
    c.hline(5, 42, 17, cha[6])         # gold-trimmed felt hem

    # Lower Projecting 3/4 Cedar Display Shelf (x=3..44, top plane y=18..23, front apron & feet y=24..28)
    c.rect(3, 18, 44, 28, dwd[0])
    c.rect(4, 18, 43, 23, fwd[4])
    c.hline(4, 43, 23, ced[6])         # sunlit front wooden shelf edge
    c.hline(3, 44, 24, wod[3])
    c.rect(4, 25, 43, 27, wod[2])
    for gx0, gx1 in ((9, 20), (27, 38)):
        c.rect(gx0, 27, gx1, 28, asp[0])

    # --- 2) Upper Left: Pair of Imperial Hina Dolls Before Mini Gold Folding Screen (x=6..18, y=2..13) ---
    # Miniature 4-fold gold-leaf byobu screen behind the Hina pair (x=6..18, y=2..10)
    c.rect(6, 2, 18, 10, kur[0])
    for px_s in range(7, 18):
        lit = ((px_s - 7) // 3) % 2 == 0
        c.vline(px_s, 3, 9, yel[4] if lit else cha[7])
    c.px(9, 4, pnk[4])                 # tiny sakura motif on gold screen
    c.px(15, 4, mid[4])

    # Emperor Doll (Obina, x=7..11, y=5..13): black eboshi crown, white face, indigo-gold robes
    c.px(9, 4, kur[0])                 # tall black eboshi court cap
    c.px(9, 5, kur[0])
    c.rect(8, 6, 10, 7, whi[6])        # porcelain doll face
    c.px(8, 6, kur[1])
    c.px(10, 6, kur[1])
    # Wide flared seated court robes (sokutai)
    c.rect(7, 8, 11, 12, nav[2])
    c.hline(8, 10, 8, cha[7])          # golden collar & shaku ritual baton
    c.hline(6, 11, 12, nav[1])
    c.hline(7, 11, 13, red[3])

    # Empress Doll (Mebina, x=13..17, y=5..13): golden crown, white face, layered pink/crimson junihitoe
    c.px(15, 5, cha[7])                # golden tiara crown
    c.hline(14, 16, 6, kur[0])         # glossy black court hair
    c.rect(14, 7, 16, 8, whi[6])
    c.px(15, 8, red[3])
    c.rect(13, 9, 17, 12, red[3])
    c.hline(14, 16, 9, pnk[4])         # 12-layer junihitoe collar + tiny檜扇 fan
    c.px(15, 10, cha[7])
    c.hline(13, 18, 12, pnk[3])
    c.hline(13, 17, 13, mid[4])

    # --- 3) Upper Center: Plump Scarlet Daruma Tumbling Dolls (Large + Medium, x=20..31, y=3..13) ---
    # Large Grand Red Daruma (x=20..27, y=3..13)
    c.ellipse(23.5, 8.2, 3.8, 4.8, mapl[0])
    c.ellipse(23.5, 8.2, 3.0, 4.0, red[3])
    c.px(21, 5, red[4])                # sunlit scarlet crown sheen
    c.px(22, 4, aka[6])
    # Cream face window with bold crane-eyebrows & wide dark auspicious eyes (x=22..25, y=5..8)
    c.rect(22, 5, 25, 7, crm[6])
    c.px(22, 5, kur[0])                # left fierce eye/brow
    c.px(25, 5, kur[0])                # right eye
    c.hline(23, 24, 7, red[3])         # stern downturned mouth
    # Golden "福" (fortune) belly stripes (y=9..11)
    c.hline(22, 25, 9, cha[7])
    c.px(23, 10, yel[5])
    c.px(24, 10, org[5])
    c.hline(22, 25, 11, cha[6])

    # Medium Red Daruma companion beside it (x=28..31, y=7..13)
    c.rect(28, 7, 31, 13, mapl[0])
    c.rect(28, 8, 31, 12, red[3])
    c.rect(29, 8, 30, 9, crm[6])
    c.px(29, 8, kur[0])
    c.hline(29, 30, 11, cha[7])

    # --- 4) Upper Right: Beckoning White Maneki-Neko Lucky Cats (x=33..42, y=3..13) ---
    # Tall Calico Maneki-neko raising right paw & holding golden Koban coin (x=33..39, y=3..13)
    c.rect(33, 4, 39, 13, kur[1])
    # Pointed cat ears with red inner ear
    c.px(34, 3, whi[6])
    c.px(34, 4, red[3])
    c.px(38, 3, whi[5])
    c.px(38, 4, red[3])
    # Plump white porcelain cat head & body
    c.rect(34, 5, 38, 12, whi[6])
    c.vline(38, 6, 12, crm[5])
    # Raised beckoning left-side paw (viewer's left, x=33, y=6..8)
    c.vline(33, 6, 8, whi[6])
    c.px(33, 6, pnk[4])
    # Happy dark cat eyes, pink nose, calico orange/black spot
    c.px(35, 6, kur[0])
    c.px(37, 6, kur[0])
    c.px(36, 7, red[4])
    c.px(38, 9, org[4])                # calico orange patch
    c.px(38, 10, kur[1])               # calico dark patch
    # Red collar with golden bell (y=8) + oval gold Koban coin held on belly (y=10..12)
    c.hline(34, 38, 8, red[3])
    c.px(36, 8, yel[5])                # golden bell
    c.rect(35, 10, 37, 12, org[5])
    c.px(36, 11, yel[5])               # gleaming gold koban coin

    # Mini white Maneki-neko kitten at x=40..42, y=8..13
    c.rect(40, 9, 42, 12, whi[6])
    c.px(40, 8, red[3])
    c.px(42, 8, red[3])
    c.px(41, 10, kur[0])
    c.hline(40, 42, 11, red[3])
    c.px(41, 11, yel[5])

    # --- 5) Lower 3/4 Cedar Shelf: Mini Daruma Trio, Kokeshi Dolls & Folk Toys (y=17..22) ---
    # Trio of tiny red/gold/white Daruma dolls on left (x=6..15, y=19..22)
    for dx, dc in ((6, red[3]), (10, cha[7]), (14, whi[6])):
        c.rect(dx, 19, dx + 2, 22, dc)
        c.px(dx + 1, 20, kur[0] if dc != red[3] else crm[6])

    # Pair of Wooden Kokeshi Dolls in center (x=19..26, y=17..22)
    for kx, body_c in ((19, red[3]), (23, mid[4])):
        c.rect(kx, 17, kx + 1, 18, crm[6])   # round wooden kokeshi head
        c.px(kx, 17, kur[0])                 # bobbed bangs
        c.rect(kx, 19, kx + 1, 22, body_c)   # floral painted cylinder body
        c.px(kx, 20, yel[5])

    # Crimson Akabeko Bobble-Cow & Hariko-Inu folk puppy toy on right (x=29..41, y=18..22)
    # Red Akabeko cow (x=29..34, y=19..22)
    c.rect(29, 19, 33, 21, red[3])
    c.px(28, 19, red[4])               # bobbing head
    c.px(28, 18, whi[6])               # tiny horn
    c.px(30, 20, whi[6])               # white lucky spots
    c.px(32, 20, whi[6])
    c.px(29, 22, dwd[1])
    c.px(33, 22, dwd[1])
    # White & red papier-mâché Hariko-inu puppy (x=37..41, y=18..22)
    c.rect(37, 19, 41, 21, whi[6])
    c.px(37, 18, kur[1])               # floppy ear
    c.px(39, 20, red[3])               # red harness/bib
    c.px(41, 19, red[4])               # curled tail
    c.px(38, 22, crm[4])
    c.px(40, 22, crm[4])

    return c


# ---------------------------------------------------------------------------
# 10. se-w02-shp-norn (3x2 = 48x32, Class C decal)
# 상가 입구 남색 가문 문장 바닥 러그(바닥)
# Walkable faded indigo merchant-shop woven entrance runner with white geometric trim.
# ---------------------------------------------------------------------------
def make_shp_norn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    nav = R["navy"]
    blu = R["blue"]
    til = R["tile"]
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    strw = R["straw"]

    # Flat walkable Class C woven entrance runner (x=1..46, y=2..29; zero vertical extrusion, zero drop shadow)
    # --- 1) Outer Dark-Indigo Selvedge Binding & Left/Right Natural Cotton Warp Fringes ---
    c.rect(3, 2, 44, 29, nav[0])
    # Short woven off-white/straw cotton fringe tassels on left (x=1..2) & right (x=45..46) ends
    for fy in range(3, 29):
        if fy % 2 == 1:
            c.px(1, fy, crm[4] if (fy % 4 == 1) else kin[3])
            c.px(2, fy, whi[5])
            c.px(45, fy, crm[5])
            c.px(46, fy, kin[3] if (fy % 4 == 1) else strw[3])
        else:
            c.px(2, fy, nav[1])
            c.px(45, fy, nav[1])

    # --- 2) Faded Ai-zome (Natural Indigo) Woven Hemp/Cotton Runner Field (x=4..43, y=3..28) ---
    for y in range(3, 29):
        for x in range(4, 44):
            # Subtle sun-faded & walked-on footpath lightness toward center of runner
            dist_center = abs(y - 15.5) / 13.0 + abs(x - 23.5) / 28.0
            weave = (x + y * 2) % 4
            if dist_center < 0.55:
                base = til[2] if weave == 0 else (nav[3] if weave == 2 else nav[2])
            elif dist_center < 0.95:
                base = nav[3] if weave == 0 else (nav[2] if weave in (1, 2) else blu[1])
            else:
                base = nav[2] if weave == 0 else nav[1]
            # Horizontal woven weft ridges every other row
            if y % 2 == 0 and (x % 5 == 0):
                base = til[3] if dist_center < 0.7 else nav[2]
            c.px(x, y, base)

    # Top-left & bottom edge subtle cloth selvedge highlight/trim (1px flat fabric thickness)
    c.hline(3, 44, 2, nav[2])
    c.hline(3, 44, 29, nav[0])

    # --- 3) Crisp Off-White Geometric Key-Fret / Stepped Border Frame (x=5..42, y=4..27) ---
    # Outer white pin-line & inner pin-line enclosing a classic Edo interlocking key/diamond trim
    for x in range(5, 43):
        m = (x - 5) % 4
        w_hi = whi[5] if x < 34 else crm[5]
        w_lo = crm[4]
        # Top geometric band (y=4..6)
        c.px(x, 4, w_hi)
        c.px(x, 6, w_lo)
        if m in (0, 2):
            c.px(x, 5, w_hi if m == 0 else nav[1])
        else:
            c.px(x, 5, w_lo if m == 1 else nav[2])
        # Bottom geometric band (y=25..27)
        c.px(x, 25, w_lo)
        c.px(x, 27, w_hi if x < 28 else w_lo)
        if m in (1, 3):
            c.px(x, 26, w_hi if m == 1 else nav[1])
        else:
            c.px(x, 26, w_lo if m == 2 else nav[2])

    for y in range(5, 27):
        m = (y - 5) % 4
        c.px(5, y, whi[5])
        c.px(7, y, crm[4])
        c.px(6, y, whi[5] if m in (0, 1) else nav[1])
        c.px(40, y, crm[4])
        c.px(42, y, crm[5])
        c.px(41, y, crm[5] if m in (2, 3) else nav[1])

    # Four crisp woven white corner fretwork squares
    for cx0, cy0 in ((5, 4), (40, 4), (5, 25), (40, 25)):
        c.frame(cx0, cy0, cx0 + 2, cy0 + 2, whi[5])
        c.px(cx0 + 1, cy0 + 1, nav[2])

    # --- 4) Central Edo Merchant Guild House Crest (Maru-ni-Kumiai Kamon, cx=23.5, cy=15.5) ---
    mcx, mcy = 23.5, 15.5
    # Crisp circular white ring (outer r=6.6, inner r=5.1)
    for y in range(8, 24):
        for x in range(16, 32):
            r = math.hypot(x - mcx, y - mcy)
            if 5.0 <= r <= 6.5:
                c.px(x, y, whi[6] if (x + y) < 39 else crm[5])
    # Bold merchant diamond-and-cross kamon inside the ring (Maru-ni-igeta / merchant well-frame crest!)
    for d in (-2, 2):
        c.hline(20, 27, int(15.5 + d), whi[6] if d < 0 else crm[5])
        c.vline(int(23.5 + d), 12, 19, whi[6] if d < 0 else crm[5])
    # Center tiny diamond pip
    c.rect(23, 15, 24, 16, whi[5])

    # Flanking Left & Right Woven White Asanoha Star-Diamond Emblems (cx=12, cx=35, cy=15..16)
    for fcx in (12, 35):
        for dx, dy, col in (
            (0, -3, whi[5]), (-1, -2, crm[4]), (1, -2, crm[4]),
            (-2, -1, whi[5]), (0, -1, whi[6]), (2, -1, crm[4]),
            (-3, 0, whi[5]), (-1, 0, crm[5]), (1, 0, crm[5]), (3, 0, crm[4]),
            (-2, 1, crm[4]), (0, 1, whi[5]), (2, 1, crm[4]),
            (-1, 2, crm[4]), (1, 2, crm[4]), (0, 3, crm[5]),
        ):
            c.px(fcx + dx, 15 + dy, col)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w02-shp-silk", 3, 3, "Class A", make_shp_silk),
    ("se-w02-shp-ukiy", 3, 3, "Class A", make_shp_ukiy),
    ("se-w02-shp-pot", 3, 3, "Class A", make_shp_pot),
    ("se-w02-shp-fan", 3, 2, "Class A", make_shp_fan),
    ("se-w02-shp-book", 3, 2, "Class A", make_shp_book),
    ("se-w02-shp-mask", 3, 3, "Class A", make_shp_mask),
    ("se-w02-shp-lacq", 3, 2, "Class A", make_shp_lacq),
    ("se-w02-shp-abac", 3, 2, "Class A", make_shp_abac),
    ("se-w02-shp-doll", 3, 2, "Class A", make_shp_doll),
    ("se-w02-shp-norn", 3, 2, "Class C (decal)", make_shp_norn),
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
        "Sengoku/Edo se02_jokamachi_inn_market - Batch se02_b03 Silk, Ukiyo-e, Fans & Porcelain (4x QA + 1x | sengoku-edo.json)",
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
