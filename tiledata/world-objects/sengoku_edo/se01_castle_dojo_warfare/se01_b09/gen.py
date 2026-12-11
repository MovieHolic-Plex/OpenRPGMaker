#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se01_b09.

World: sengoku_edo / Category: se01_castle_dojo_warfare / Batch: se01_b09
Title: 마구간·다이묘 가마(카고)·가도 이정표 (10)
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
# 1. se-w01-trn-kago (4x3 = 64x48, Class A)
# 금박 가문 문장 다이묘 고급 가마(노리모노)
# Black-and-gold lacquered daimyo palanquin sedan resting on a long polished cedar beam.
# ---------------------------------------------------------------------------
def make_trn_kago() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    wod = R["wood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    nav = R["navy"]
    asp = R["asphalt"]

    # Ground contact shadows under cabin skids & front/rear beam trestles
    c.rect(14, 43, 49, 45, asp[0])
    c.hline(17, 46, 46, asp[1])
    c.rect(5, 42, 11, 44, asp[0])
    c.rect(52, 42, 58, 44, asp[0])

    # --- 1) Front & Rear Lacquered Pole-Rest Trestles (Kago-uma, x=6..10 & x=53..57) ---
    for tx0 in (6, 53):
        # Twin angled legs & horizontal cross-brace supporting the long carrying beam
        c.vline(tx0, 11, 42, kur[0])
        c.vline(tx0 + 1, 11, 42, kur[3] if tx0 == 6 else kur[2])
        c.vline(tx0 + 3, 11, 42, kur[2])
        c.vline(tx0 + 4, 11, 42, kur[0])
        # Base foot bar & golden shoes
        c.rect(tx0 - 1, 41, tx0 + 5, 43, kur[1])
        c.px(tx0 - 1, 42, cha[6])
        c.px(tx0 + 5, 42, cha[5])
        # Mid stretcher bar
        c.rect(tx0 + 1, 26, tx0 + 3, 27, kur[2])
        c.px(tx0 + 2, 26, cha[6])
        # Top U-cradle under beam
        c.rect(tx0, 10, tx0 + 4, 12, kur[2])
        c.hline(tx0, tx0 + 4, 11, cha[6])

    # --- 2) Lower Lacquered Cabin Skids (x=14..49, y=41..43) ---
    c.rect(14, 41, 49, 43, kur[0])
    c.hline(15, 48, 41, kur[3])
    c.hline(15, 48, 42, kur[1])
    # Upturned gilded bronze skid tips
    for sx0, sx1 in ((13, 15), (48, 50)):
        c.rect(sx0, 40, sx1, 42, org[4])
        c.px(sx0 + 1, 40, cha[7])

    # --- 3) 3/4 Enclosed Daimyo Norimono Cabin Body (x=16..47, y=17..41) ---
    c.rect(16, 17, 47, 41, kur[0])

    # Left angled 3/4 side wall (x=17..23, y=18..40) - sunlit from top-left
    c.rect(17, 18, 23, 40, kur[2])
    c.vline(17, 18, 40, kur[4])
    c.vline(23, 18, 40, kur[0])
    c.hline(18, 22, 29, cha[6])     # horizontal golden waist molding
    # Gilded diamond lattice ventilation window on left side panel (x=18..22, y=20..27)
    c.rect(18, 20, 22, 27, dwd[0])
    c.frame(18, 20, 22, 27, cha[5])
    for wy in range(21, 27):
        for wx in range(19, 22):
            if (wx + wy) % 2 == 0:
                c.px(wx, wy, cha[6])
    # Side gold mon emblem on lower left panel (x=19..21, y=33..36)
    c.rect(19, 33, 21, 36, org[4])
    c.px(20, 34, yel[5])
    c.px(20, 35, cha[7])

    # Broad Front Elevation (x=24..46, y=18..40) with central sliding Hikido door
    c.rect(24, 18, 46, 40, kur[1])
    c.vline(24, 18, 40, kur[3])     # crisp 3/4 corner arris between left & front planes
    c.hline(25, 45, 29, cha[5])     # continuous golden waist band across front

    # Flanking fixed front stiles (x=25..28 and x=42..45) with maki-e gold scrollwork
    for fx0 in (25, 42):
        c.frame(fx0, 19, fx0 + 3, 28, kur[2])
        c.px(fx0 + 1, 22, cha[6])
        c.px(fx0 + 2, 25, cha[5])
        c.frame(fx0, 30, fx0 + 3, 39, kur[2])
        c.px(fx0 + 1, 34, org[4])
        c.px(fx0 + 2, 35, cha[6])

    # Central Sliding Palace Door (x=29..41, y=19..40)
    c.frame(29, 19, 41, 40, cha[5])
    # Upper Sliding Window with Half-Rolled Bamboo Sudare Blind & Crimson Tassels (x=30..40, y=20..28)
    c.rect(30, 20, 40, 28, nav[0])  # deep shaded cabin interior
    # Glimpse of Daimyo's crimson silk armrest/cushion inside cabin bottom
    c.hline(31, 37, 27, red[2])
    c.hline(32, 36, 28, red[3])
    # Half-lowered fine bamboo sudare blind (y=20..24)
    for sy in range(20, 25):
        col_s = cha[7] if sy % 2 == 0 else cha[5]
        c.hline(30, 40, sy, col_s)
        c.px(33, sy, red[3])        # vertical brocade ribbon stitch left
        c.px(37, sy, red[3])        # vertical brocade ribbon stitch right
    c.hline(30, 40, 25, yel[4])     # rolled bottom bamboo rod of sudare
    # Hanging crimson silk tassels & tiny gold hooks at x=33, 37
    c.px(33, 26, red[4])
    c.px(33, 27, cha[7])
    c.px(37, 26, red[4])
    c.px(37, 27, cha[7])

    # Lower Glossy Black-Lacquer Door Panel with Prominent Golden Daimyo Mon Crest (x=30..40, y=30..39)
    c.rect(30, 30, 40, 39, kur[1])
    c.px(39, 30, cha[7])            # gilded recessed sliding door pull (hikite)
    # Crisp 5x5 Circular Gold-Leaf Clan Mon (cx=35, cy=35)
    c.ellipse(35.0, 34.5, 2.8, 2.6, org[4])
    c.ellipse(35.0, 34.5, 1.8, 1.6, kur[1])
    for mx, my, mc in (
        (35, 33, yel[5]), (34, 34, cha[7]), (36, 34, cha[7]),
        (35, 35, yel[5]), (34, 36, org[5]), (36, 36, org[5]),
    ):
        c.px(mx, my, mc)

    # Engraved golden kanagu corner plates on cabin body
    for kx, ky in ((17, 18), (24, 18), (46, 18), (17, 40), (24, 40), (46, 40)):
        c.px(kx, ky, cha[7])
        c.px(min(46, kx + 1), ky, org[4])

    # --- 4) Cambered 3/4 Black-Urushi Roof Plane (x=14..49, y=11..17) ---
    for ry, rx0, rx1 in (
        (11, 19, 44),
        (12, 17, 46),
        (13, 16, 47),
        (14, 15, 48),
        (15, 14, 49),
        (16, 14, 49),
        (17, 15, 48),
    ):
        for rx in range(rx0, rx1 + 1):
            if rx == rx0 or rx == rx1 or ry == 11:
                c.px(rx, ry, kur[0])
            elif ry == 12:
                c.px(rx, ry, kur[5] if rx < 36 else kur[3])  # top-left lacquer gleam
            elif ry in (13, 14):
                c.px(rx, ry, kur[4] if rx < 25 else kur[2])
            elif ry == 16:
                c.px(rx, ry, cha[6] if rx % 2 == 0 else org[4])  # gilded eave trim band
            else:
                c.px(rx, ry, kur[1])

    # Transverse gilded bronze roof straps (x=22, 31, 40)
    for rbx in (22, 31, 40):
        c.vline(rbx, 12, 16, cha[6])
        c.px(rbx, 12, yel[5])
    # Upturned golden eave corners
    c.px(14, 15, yel[5])
    c.px(14, 16, org[5])
    c.px(49, 15, cha[7])
    c.px(49, 16, org[4])

    # --- 5) Long Polished Cedar & Gold-Collared Carrying Beam (Nagae, x=1..62, y=6..10) ---
    c.rect(1, 6, 62, 10, dwd[1])
    c.hline(2, 61, 7, ced[6])       # sunlit polished hinoki/cedar top edge
    c.hline(2, 61, 8, cha[6])       # warm honeyed cedar core
    c.hline(2, 61, 9, ced[3])       # shaded underside of beam

    # Decorative golden bronze end-sleeves & mid bands along the carrying beam
    for bx0, bx1 in ((2, 5), (12, 13), (50, 51), (58, 61)):
        c.rect(bx0, 6, bx1, 10, kur[0])
        c.hline(bx0, bx1, 7, yel[5])
        c.hline(bx0, bx1, 8, org[5])
        c.hline(bx0, bx1, 9, cha[5])

    # Twin Heavy Gilded Hanger Brackets & Braided Crimson Silk Lashings clasping Roof to Beam (x=21..24, 39..42)
    for hx0 in (21, 39):
        c.rect(hx0, 6, hx0 + 3, 12, kur[0])
        c.rect(hx0 + 1, 7, hx0 + 2, 11, org[4])
        c.px(hx0 + 1, 7, yel[5])
        # Crimson silk lashing cords & hanging corner tassel
        c.vline(hx0, 7, 11, red[4])
        c.vline(hx0 + 3, 7, 11, red[3])
        c.px(hx0 - 1, 11, red[4])
        c.px(hx0 - 1, 12, cha[7])

    return c


# ---------------------------------------------------------------------------
# 2. se-w01-trn-kag2 (3x2 = 48x32, Class A)
# 대나무 엮은 서민 여행용 츠지카고 가마
# Open woven-bamboo Edo roadside hired palanquin with straw sunshade and carrying pole.
# ---------------------------------------------------------------------------
def make_trn_kag2() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    mid = R["midori"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath woven bamboo basket tray
    c.rect(10, 28, 37, 29, asp[0])
    c.hline(13, 34, 30, asp[1])

    # --- 1) Open Interior Backrest, Indigo Traveler Cushion & Bundle (drawn behind front struts) ---
    # Rear suspension struts (darker for 3/4 depth)
    c.line(15, 11, 13, 22, wod[2])
    c.line(32, 11, 34, 22, wod[1])
    # Slanted woven bamboo end-backrests inside basket (left x=13..16, right x=31..34, y=15..23)
    for bx in range(13, 17):
        for by in range(16, 23):
            c.px(bx, by, cha[5] if (bx + by) % 2 == 0 else wod[3])
    for bx in range(31, 35):
        for by in range(16, 23):
            c.px(bx, by, cha[4] if (bx + by) % 2 == 0 else wod[2])

    # Plump indigo-dyed cotton seat zabuton inside open kago floor (x=16..31, y=20..24)
    c.rect(16, 20, 31, 24, nav[1])
    c.hline(17, 29, 20, blu[3])
    c.hline(17, 30, 21, nav[3])
    for zx in (19, 23, 27):
        c.px(zx, 21, whi[5])        # traditional white kasuri stitch dots on indigo cushion
    # Small crimson-wrapped traveler furoshiki parcel resting on cushion right (x=26..30, y=18..21)
    c.rect(26, 18, 30, 21, red[2])
    c.hline(27, 29, 18, red[4])
    c.px(28, 17, whi[5])            # tied top knot

    # --- 2) Lower Hexagonal Kagome-Weave Split-Bamboo Basket Seat (x=11..36, y=22..28) ---
    c.rect(11, 22, 36, 27, wod[1])
    c.px(11, 27, None)
    c.px(36, 27, None)
    # Sturdy bound bamboo top rim (gunwale) of basket tray (y=22..23)
    c.hline(11, 36, 22, yel[4])
    c.hline(11, 36, 23, cha[6])
    for knot_x in (13, 18, 24, 29, 34):
        c.vline(knot_x, 22, 23, dwd[1])  # black palm-twine knots along basket rim

    # Open diamond split-bamboo kagome weave across front basket wall (x=12..35, y=24..26)
    for by in range(24, 27):
        for bx in range(12, 36):
            m = (bx + by) % 3
            if m == 0:
                c.px(bx, by, yel[4] if bx < 24 else cha[6])
            elif m == 1:
                c.px(bx, by, cha[5])
            else:
                c.px(bx, by, dwd[1])     # crisp dark basket weave aperture
    # Twin bamboo bottom runners resting on ground (y=27..28)
    c.hline(12, 35, 27, wod[2])
    c.rect(14, 27, 17, 28, cha[5])
    c.rect(30, 27, 33, 28, cha[4])

    # --- 3) Foreground Bamboo Triangle Hanger Struts & Armrest Bar (y=12..24) ---
    # Left triangle struts from roof corner down to basket corners
    c.line(13, 12, 11, 22, yel[4])
    c.line(14, 12, 12, 22, cha[5])
    c.line(15, 12, 18, 22, cha[6])
    # Right triangle struts
    c.line(34, 12, 36, 22, cha[6])
    c.line(33, 12, 35, 22, wod[3])
    c.line(32, 12, 29, 22, cha[5])
    # Horizontal bamboo side armrest rail (y=18)
    c.hline(12, 17, 18, yel[4])
    c.hline(30, 35, 18, cha[6])

    # --- 4) 3/4 Woven Straw & Split-Bamboo Sunshade Awning Roof (x=9..38, y=7..14) ---
    for ry, rx0, rx1 in (
        (7, 13, 34),
        (8, 12, 35),
        (9, 11, 36),
        (10, 10, 37),
        (11, 9, 38),
        (12, 9, 38),
    ):
        for rx in range(rx0, rx1 + 1):
            if rx in (rx0, rx1) or ry == 7:
                c.px(rx, ry, wod[1])
            elif ry == 8:
                c.px(rx, ry, yel[5] if rx < 28 else yel[4])
            else:
                # Textured rush-straw weave with subtle longitudinal thatch lines
                if (rx + ry * 2) % 4 == 0:
                    c.px(rx, ry, yel[4] if rx < 26 else cha[6])
                elif rx % 6 == 0:
                    c.px(rx, ry, wod[3])  # bamboo rib stitch
                else:
                    c.px(rx, ry, cha[7] if rx < 25 else cha[5])

    # Rolled-up woven straw rain flap (goza) tied neatly under the front eave (x=11..36, y=13..14)
    c.hline(10, 37, 13, cha[6])
    c.hline(11, 36, 14, wod[2])
    for tie_x in (17, 30):
        c.vline(tie_x, 12, 14, red[3])
        c.px(tie_x, 13, red[4])

    # --- 5) Long Seasoned Green-Gold Bamboo Carrying Pole (Katsugi-dake, x=1..46, y=3..6) ---
    c.rect(1, 3, 46, 6, dwd[1])
    for px in range(2, 46):
        if px % 8 == 0:
            # Raised natural bamboo node ring (fushi)
            c.px(px, 3, wod[2])
            c.px(px, 4, yel[5])
            c.px(px, 5, cha[6])
        else:
            # Sunlit green-gold bamboo culm
            c.px(px, 4, yel[4] if px % 3 != 0 else mid[6])
            c.px(px, 5, mid[4] if px % 2 == 0 else cha[5])
    # Hollow bamboo cut end-ring on left (x=1..2)
    c.px(1, 4, cha[6])
    c.px(1, 5, wod[2])

    # Braided hemp rope lashings binding roof ridge to bamboo carrying pole (x=13..15 & x=32..34, y=3..8)
    for lx0 in (13, 32):
        c.rect(lx0, 3, lx0 + 2, 7, wod[1])
        c.vline(lx0, 4, 7, cha[7])
        c.vline(lx0 + 1, 3, 7, org[4])
        c.vline(lx0 + 2, 4, 7, cha[5])

    return c


# ---------------------------------------------------------------------------
# 3. se-w01-trn-cart (4x2 = 64x32, Class A)
# 나무 바퀴 짐수레(다이바치구루마)·쌀자루
# Traditional large two-wheeled Japanese handcart loaded with strapped merchant bales.
# ---------------------------------------------------------------------------
def make_trn_cart() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    whi = R["white"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow beneath resting front pull-bar & twin wooden wheels
    c.rect(4, 27, 13, 29, asp[0])
    c.rect(28, 28, 49, 30, asp[0])
    c.hline(14, 28, 28, asp[1])

    # --- 1) Far (Rear) Spoked Wooden Wheel Upper Rim Peeking Behind Cargo Bed (cx=35, cy=11, r=8) ---
    for deg in range(190, 355, 4):
        rad = math.radians(deg)
        wx_o = int(round(35 + 8.0 * math.cos(rad)))
        wy_o = int(round(11 + 7.5 * math.sin(rad)))
        wx_i = int(round(35 + 6.5 * math.cos(rad)))
        wy_i = int(round(11 + 6.0 * math.sin(rad)))
        c.px(wx_o, wy_o, kur[1])
        c.px(wx_i, wy_i, wod[3])
    for sdeg in (210, 245, 275, 310, 335):
        rad = math.radians(sdeg)
        c.line(
            35, 11,
            int(round(35 + 6.2 * math.cos(rad))),
            int(round(11 + 5.8 * math.sin(rad))),
            wod[2],
        )

    # --- 2) Front Pulling Shafts (Nagae) & Crossbar Handle (Kaji-bo, x=2..19, y=14..28) ---
    # Far pulling shaft (higher & slightly darker in 3/4 view)
    c.line(5, 16, 18, 12, wod[1])
    c.line(5, 17, 18, 13, ced[3])
    # Short wooden prop strut resting front of cart off the dirt (x=7..8, y=21..28)
    c.rect(7, 21, 8, 28, wod[2])
    c.vline(7, 21, 27, ced[4])
    # Near pulling shaft sloping from front deck (x=18, y=18) down-left to (x=4, y=22)
    c.line(4, 21, 18, 17, dwd[1])
    c.line(4, 22, 18, 18, ced[5])
    c.line(4, 23, 18, 19, cha[5])
    c.line(4, 24, 18, 20, dwd[1])
    # 3/4 Front T-Crossbar Handle (x=2..6, y=15..24) with hemp cord handgrips
    c.line(5, 15, 2, 23, dwd[1])
    c.line(6, 15, 3, 23, yel[4])
    c.line(6, 16, 4, 24, cha[6])
    c.px(5, 15, cha[7])
    c.px(3, 24, cha[5])

    # --- 3) 3/4 Slatted Cedar Cart Deck & Rear Rail (x=16..60, y=9..23) ---
    # Rear railing bar peeking behind bales
    c.hline(18, 59, 9, wod[1])
    c.hline(18, 59, 10, ced[4])
    # Angled 3/4 slatted timber platform bed (x=16..60, y=14..22)
    c.rect(16, 15, 60, 22, wod[1])
    c.rect(17, 16, 59, 20, ced[3])
    c.hline(17, 59, 16, ced[5])

    # --- 4) Stacked Straw Rice Bales (Komedawara) & Indigo Merchant Crate on Cart (x=19..57, y=3..18) ---
    def draw_rice_bale(x0: int, y0: int, w_b: int, h_b: int) -> None:
        x1 = x0 + w_b - 1
        y1 = y0 + h_b - 1
        # Cylindrical golden straw body
        c.rect(x0, y0, x1, y1, wod[1])
        c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, cha[6])
        c.hline(x0 + 2, x1 - 2, y0 + 1, yel[5])   # sunlit top cylinder ridge
        c.hline(x0 + 1, x1 - 1, y0 + 2, yel[4])
        c.hline(x0 + 1, x1 - 1, y1 - 1, cha[4])   # shaded cylinder belly
        # Horizontal straw stalk texture
        for by in range(y0 + 2, y1 - 1):
            for bx in range(x0 + 4, x1 - 1):
                if (bx + by * 2) % 4 == 0:
                    c.px(bx, by, yel[4] if by < y0 + h_b // 2 else cha[5])
        # Circular woven straw end-cap (tawara-boko) on 3/4 left face (x0+1..x0+3)
        c.rect(x0 + 1, y0 + 1, x0 + 3, y1 - 1, yel[3])
        cy_m = (y0 + y1) // 2
        c.px(x0 + 2, cy_m, dwd[1])                # radial center knot
        c.px(x0 + 1, y0 + 2, cha[5])
        c.px(x0 + 3, y1 - 2, cha[4])
        # Three dark braided straw cinch rings binding the bale
        for rx in (x0 + 5, (x0 + x1) // 2 + 1, x1 - 3):
            if x0 + 4 <= rx <= x1 - 2:
                c.vline(rx, y0 + 1, y1 - 1, wod[2])
                c.px(rx, y0 + 1, cha[4])

    # Lower-left & lower-center rice bales
    draw_rice_bale(19, 9, 16, 9)
    draw_rice_bale(34, 9, 15, 9)
    # Indigo-wrapped merchant furoshiki cloth box at rear-right (x=47..57, y=7..16)
    c.rect(47, 7, 57, 16, nav[0])
    c.rect(48, 8, 56, 15, nav[2])
    c.hline(48, 55, 8, blu[4])
    c.vline(48, 8, 14, blu[3])
    # White wooden mokkan shipping tag hanging off cloth bundle (x=53..55, y=10..14)
    c.rect(53, 10, 55, 14, whi[6])
    c.vline(54, 11, 13, ink[1])

    # Upper crowning rice bale nestled atop the two lower bales (x=25..41, y=3..11)
    draw_rice_bale(25, 3, 16, 8)

    # Criss-crossing crimson-brown cargo tie-down ropes lashing load to cart rails
    c.line(22, 17, 29, 3, red[3])
    c.line(29, 3, 38, 17, red[2])
    c.line(37, 4, 46, 17, red[3])
    c.line(48, 16, 54, 7, cha[7])

    # --- 5) Front Slatted Cart Side-Rail & Stake Posts (in front of cargo, x=16..60, y=16..22) ---
    c.hline(16, 60, 17, ced[6])     # crisp sunlit top rail beam
    c.hline(16, 60, 18, ced[3])
    c.hline(16, 60, 21, ced[4])     # main chassis side sill
    c.hline(16, 60, 22, dwd[1])
    for sx in (17, 24, 31, 45, 52, 59):
        c.vline(sx, 15, 22, ced[5])
        c.vline(sx + 1, 15, 22, wod[2])

    # --- 6) Large Foreground Spoked Wooden Daibachi Wheel (cx=38, cy=21, r=8) ---
    cx_w, cy_w = 38, 21
    # 8 crisp wooden radial spokes drawn first inside wheel opening
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        x_end = int(round(cx_w + 6.8 * math.cos(rad)))
        y_end = int(round(cy_w + 6.8 * math.sin(rad)))
        spoke_col = yel[4] if deg in (135, 180, 225, 270) else cha[5]
        c.line(cx_w, cy_w, x_end, y_end, spoke_col)

    # Thick segmented wooden felloe rim + forged dark iron outer tire band (r=6.3..8.3)
    for wy in range(cy_w - 9, cy_w + 10):
        for wx in range(cx_w - 9, cx_w + 10):
            dist = math.hypot(wx - cx_w, wy - cy_w)
            if 7.3 <= dist <= 8.4:
                # Outer forged iron tire band with top-left metallic glint
                is_tl = (wx <= cx_w and wy <= cy_w)
                c.px(wx, wy, stl[4] if (is_tl and dist < 7.9) else kur[1])
            elif 5.8 <= dist < 7.3:
                # Seasoned oak/keyaki wooden wheel rim
                is_tl = (wx <= cx_w + 1 and wy <= cy_w + 1)
                c.px(wx, wy, cha[7] if is_tl else cha[5])
            elif 5.2 <= dist < 5.8:
                c.px(wx, wy, wod[2])  # inner rim bevel shadow

    # Protruding 3/4 Wooden Wheel Hub (Nave) & Iron Linchpin Collar
    c.ellipse(cx_w, cy_w, 2.6, 2.6, kur[1])
    c.ellipse(cx_w, cy_w, 1.8, 1.8, cha[6])
    c.px(cx_w - 1, cy_w - 1, yel[5])
    c.px(cx_w, cy_w, stl[5])        # iron axle end & linchpin glint

    return c


# ---------------------------------------------------------------------------
# 4. se-w01-trn-hors (3x2 = 48x32, Class A)
# 붉은 안장·갑주 얹은 전국시대 군마(대기)
# Dark-bay samurai warhorse outfitted with crimson lacquered saddle and braided reins.
# ---------------------------------------------------------------------------
def make_trn_hors() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    soi = R["soil"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    mapl = R["maple"]
    nav = R["navy"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath all four hooves
    c.rect(9, 28, 41, 29, asp[0])
    c.hline(12, 38, 30, asp[1])

    # --- 1) Far-Side Foreleg & Hindleg (darker values for crisp 3/4 depth) ---
    # Far foreleg (x=15..16, y=19..28)
    c.rect(15, 19, 16, 26, dwd[2])
    c.rect(15, 27, 16, 28, kur[0])  # far front hoof
    # Far hindleg (x=33..34, y=19..28)
    c.rect(33, 19, 34, 23, dwd[2])
    c.rect(32, 23, 33, 26, dwd[1])
    c.rect(32, 27, 33, 28, kur[0])  # far hind hoof

    # --- 2) Full Sweeping Black-Bay Warhorse Tail on Right (x=39..45, y=12..26) ---
    tail_pixels = [
        (39, 12, red[4]), (40, 12, cha[7]),  # crimson & gold braided tail-dock tie
        (40, 13, kur[1]), (41, 13, kur[2]),
        (40, 14, kur[0]), (41, 14, kur[2]), (42, 14, kur[1]),
        (41, 15, kur[0]), (42, 15, kur[2]), (43, 15, kur[1]),
        (41, 16, kur[0]), (42, 16, kur[1]), (43, 16, kur[2]), (44, 16, kur[0]),
        (41, 17, kur[0]), (42, 17, kur[1]), (43, 17, kur[2]), (44, 17, kur[1]),
        (41, 18, dwd[0]), (42, 18, kur[1]), (43, 18, kur[2]), (44, 18, kur[1]), (45, 18, kur[0]),
        (42, 19, kur[0]), (43, 19, kur[1]), (44, 19, kur[2]), (45, 19, kur[0]),
        (42, 20, kur[0]), (43, 20, kur[1]), (44, 20, kur[1]), (45, 20, kur[0]),
        (42, 21, kur[0]), (43, 21, kur[1]), (44, 21, kur[0]),
        (43, 22, kur[0]), (44, 22, kur[1]),
        (43, 23, kur[0]), (44, 23, kur[0]),
        (43, 24, kur[1]),
    ]
    for tx, ty, tc in tail_pixels:
        c.px(tx, ty, tc)

    # --- 3) Muscular Dark-Bay Warhorse Barrel, Croup, Shoulder & Arched Neck ---
    # Main barrel & rounded croup (x=11..39, y=11..20)
    c.ellipse(25.0, 16.0, 13.0, 4.8, dwd[1])
    c.ellipse(34.0, 15.0, 5.8, 4.5, dwd[1])   # muscular hindquarters
    c.ellipse(15.5, 15.5, 5.2, 4.6, dwd[1])   # deep warhorse chest
    # Rich dark-bay coat shading (top-left sunlit chestnut sheen -> warm bay flank -> dark belly)
    c.ellipse(25.0, 15.5, 11.8, 3.8, wod[3])
    c.ellipse(33.8, 14.3, 4.6, 3.3, soi[2])
    c.hline(31, 36, 12, cha[5])               # sunlit croup highlight
    c.hline(32, 37, 13, soi[3])
    c.ellipse(15.0, 15.0, 4.0, 3.4, soi[2])
    c.hline(12, 16, 13, cha[4])               # sunlit shoulder gleam
    c.hline(15, 34, 19, dwd[2])               # shaded belly contour

    # Powerful arched samurai warhorse neck rising on left (x=9..18, y=5..15)
    for ny in range(5, 16):
        t = (ny - 5) / 10.0
        nx0 = int(round(9 + 1.5 * t))
        nx1 = int(round(14 + 4.5 * t))
        for nx in range(nx0, nx1 + 1):
            if nx == nx0:
                c.px(nx, ny, dwd[1])
            elif nx <= nx0 + 2:
                c.px(nx, ny, cha[4] if ny < 11 else soi[3])
            elif nx >= nx1 - 1:
                c.px(nx, ny, kur[1])          # thick bristling dark mane along crest!
            else:
                c.px(nx, ny, wod[3])

    # Bristling trimmed Sengoku warhorse mane locks along neck crest (x=12..19, y=4..12)
    for mx, my in ((12, 4), (13, 5), (14, 6), (15, 7), (16, 8), (17, 9), (18, 10)):
        c.px(mx, my, kur[2])
        c.px(mx + 1, my + 1, kur[0])

    # --- 4) Near-Side Foreleg & Hindleg with Crisp Joints & Iron-Shod Hooves ---
    # Near foreleg (x=11..13, y=19..29)
    c.rect(11, 19, 13, 22, wod[3])
    c.vline(11, 19, 25, soi[3])     # sunlit front of leg
    c.rect(11, 23, 12, 27, wod[2])
    c.px(12, 23, cha[4])            # knee highlight
    c.rect(10, 27, 12, 29, kur[1])  # dark front hoof
    c.px(10, 29, stl[4])            # iron horseshoe glint

    # Near hindleg (x=35..38, y=18..29) with realistic angled hock
    c.rect(35, 18, 38, 21, wod[3])
    c.vline(35, 18, 22, soi[3])
    c.rect(36, 22, 38, 24, wod[2])  # hock joint
    c.px(38, 22, cha[4])
    c.rect(35, 24, 37, 27, wod[2])
    c.rect(34, 27, 36, 29, kur[1])  # dark hind hoof
    c.px(34, 29, stl[4])

    # --- 5) Warhorse Head, Gilded Bamen Chanfron Armor & Braided Crimson Reins (x=3..13, y=2..17) ---
    # Pointed alert ears at top of poll (x=9..12, y=2..4)
    c.px(9, 3, dwd[1])
    c.px(10, 2, soi[3])
    c.px(10, 3, wod[4])
    c.px(12, 3, dwd[2])
    c.px(12, 4, red[4])             # crimson ear-base plume

    # Sculpted equine head & tapered muzzle facing left (x=3..11, y=5..13)
    head_rows = [
        (5, 7, 11),
        (6, 6, 11),
        (7, 6, 11),
        (8, 5, 10),
        (9, 4, 10),
        (10, 3, 9),
        (11, 3, 8),
        (12, 3, 6),
    ]
    for hy, hx0, hx1 in head_rows:
        for hx in range(hx0, hx1 + 1):
            if hx == hx0 or hy == 12:
                c.px(hx, hy, dwd[1])
            elif hx <= hx0 + 2:
                c.px(hx, hy, soi[3])
            else:
                c.px(hx, hy, wod[3])
    # Expressive dark eye & nostril
    c.px(8, 7, kur[0])
    c.px(8, 6, cha[5])
    c.px(4, 11, kur[0])

    # Gilded-iron & crimson-lacquered samurai Bamen (chanfron forehead armor plate, x=5..8, y=5..10)
    c.line(7, 5, 4, 10, cha[7])
    c.line(8, 5, 5, 10, red[3])
    c.px(7, 4, yel[5])              # small golden crescent crest on horse's brow!
    c.px(6, 5, org[5])
    # Crimson leather headstall & golden snaffle bit ring (x=5, y=12)
    c.hline(6, 10, 8, red[4])
    c.vline(6, 8, 11, red[3])
    c.px(5, 12, yel[5])             # golden bit ring

    # Braided crimson-and-white silk reins looping from bit back to saddle pommel (x=6..18, y=12..16)
    rein_pts = [
        (6, 13), (7, 14), (8, 15), (9, 15), (10, 16), (11, 16),
        (12, 15), (13, 15), (14, 14), (15, 13), (16, 12), (17, 11),
    ]
    for idx, (rx, ry) in enumerate(rein_pts):
        c.px(rx, ry, whi[5] if idx % 3 == 1 else red[4])

    # --- 6) Crimson-Lacquered Samurai Kura Saddle, Breastcollar, Crupper & Stirrup (x=11..39, y=9..23) ---
    # Crimson silk Munagai breastcollar & Shirigai crupper straps with golden hanging tassels
    c.line(11, 15, 18, 14, red[4])
    c.px(13, 16, cha[7])            # golden chest tassel
    c.px(13, 17, red[3])
    c.line(30, 13, 38, 13, red[4])
    c.px(34, 14, cha[7])            # golden flank tassel
    c.px(34, 15, red[3])

    # Dark-indigo & gold-bordered Aori leather saddle flaps (x=18..30, y=12..19)
    c.rect(18, 13, 30, 19, nav[0])
    c.rect(19, 13, 29, 18, nav[2])
    c.frame(19, 13, 29, 18, cha[6])
    # Golden clan mon on leather saddle flap (x=26..27, y=15..16)
    c.px(26, 15, yel[5])
    c.px(27, 16, org[4])

    # High-arched Crimson-Lacquered Kura Saddle Seat, Pommel (Maewari) & Cantle (Shizuwa)
    # Padded brocade seat (x=20..27, y=11..13)
    c.rect(20, 11, 27, 13, red[2])
    c.hline(21, 26, 11, cha[6])
    # High crimson & gold pommel (x=18..20, y=9..13)
    c.rect(18, 9, 20, 13, mapl[1])
    c.vline(19, 9, 13, red[4])
    c.px(19, 9, yel[5])
    c.px(18, 10, cha[7])
    # High crimson & gold cantle (x=27..29, y=9..13)
    c.rect(27, 9, 29, 13, mapl[1])
    c.vline(28, 9, 13, red[3])
    c.px(28, 9, cha[7])

    # Heavy Swan-Neck Samurai Abumi Stirrup hanging below saddle flap (x=21..24, y=18..22)
    c.vline(23, 16, 20, stl[3])     # stirrup leather/iron strap
    c.rect(21, 20, 24, 22, kur[1])
    c.hline(21, 23, 21, red[4])     # crimson-lacquered abumi inner sole!
    c.px(21, 20, stl[5])

    return c


# ---------------------------------------------------------------------------
# 5. se-w01-trn-trou (3x2 = 48x32, Class A)
# 마구간 나무 건초 구유·물통·마구 걸이
# Sturdy timber stable feeding trough packed with golden hay beside hanging leather tack.
# ---------------------------------------------------------------------------
def make_trn_trou() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow under trough legs, tack post & water bucket
    c.rect(2, 28, 32, 29, asp[0])
    c.hline(5, 29, 30, asp[1])
    c.rect(33, 28, 45, 30, asp[0])

    # --- 1) Sturdy Cedar Stable Feeding Trough (Makusa-oke, x=2..32, y=9..29) ---
    # Four stout square timber legs (rear legs peeking + front corner legs x=3..5, x=29..31)
    c.rect(3, 13, 5, 29, wod[1])
    c.vline(4, 14, 28, ced[4])
    c.rect(29, 13, 31, 29, wod[1])
    c.vline(30, 14, 28, ced[3])
    # Lower horizontal leg brace stretcher (y=25..26)
    c.hline(6, 28, 25, ced[3])
    c.hline(6, 28, 26, wod[1])

    # 3/4 Open Rectangular Cedar Trough Box (x=2..32, y=10..24)
    c.rect(2, 10, 32, 24, wod[1])
    # Rear wooden lip (y=10..11) & sunlit left end-board (x=3..5)
    c.hline(3, 31, 10, ced[5])
    c.rect(3, 11, 5, 23, ced[4])
    c.vline(3, 11, 23, ced[6])

    # --- 2) Overflowing Mound of Crisp Golden Hay & Fodder inside 3/4 Trough Top (x=5..30, y=8..18) ---
    for hy in range(8, 18):
        hx0 = 7 if hy == 8 else (5 if hy > 9 else 6)
        hx1 = 27 if hy == 8 else (30 if hy > 9 else 29)
        for hx in range(hx0, hx1 + 1):
            if hy == 8 and (hx % 4 == 0):
                continue  # organic ragged hay crest!
            m = (hx * 3 + hy * 2) % 7
            if hy <= 10 and m in (0, 1, 2):
                hcol = yel[5]
            elif m in (0, 3):
                hcol = yel[4]
            elif m in (1, 4):
                hcol = cha[7]
            elif m == 5:
                hcol = org[4]
            else:
                hcol = cha[5]
            c.px(hx, hy, hcol)
    # diagonal hay stalk highlights across the mound
    c.line(8, 12, 13, 9, yel[5])
    c.line(15, 14, 21, 10, yel[5])
    c.line(21, 15, 27, 11, yel[4])

    # Front Cedar Trough Wall & Riveted Iron Corner Straps (x=3..31, y=17..24)
    c.hline(3, 31, 17, ced[6])      # sunlit front rim lip
    c.rect(4, 18, 30, 23, ced[3])
    c.hline(4, 30, 20, wod[2])      # horizontal plank joint seam
    c.hline(4, 24, 21, ced[4])
    # Black-iron corner reinforcement straps & rivets
    for ix0 in (3, 29):
        c.rect(ix0, 17, ix0 + 2, 23, kur[1])
        c.px(ix0 + 1, 18, stl[4])
        c.px(ix0 + 1, 22, stl[3])

    # Stray golden hay wisps spilling over the front rim & onto stable floor
    for wx, wy, wc in (
        (10, 17, yel[5]), (10, 18, yel[4]), (9, 19, cha[7]),
        (18, 17, yel[5]), (19, 18, cha[7]), (19, 19, yel[4]), (20, 20, cha[6]),
        (24, 17, yel[4]), (25, 18, cha[6]),
        (13, 28, yel[4]), (14, 28, cha[6]), (15, 29, yel[3]),
    ):
        c.px(wx, wy, wc)

    # --- 3) Upright Timber Stable Tack Post & Hanging Leather Bridle/Reins (x=34..45, y=2..27) ---
    # Chamfered cedar upright post (x=37..40, y=2..24)
    c.rect(37, 3, 40, 22, wod[1])
    c.vline(38, 3, 21, ced[5])
    c.vline(39, 3, 21, ced[3])
    c.hline(38, 39, 2, ced[6])      # pyramidal post cap

    # Upper & middle horizontal wooden tack pegs (y=6..7 and y=12..13)
    c.rect(34, 6, 43, 7, wod[2])
    c.hline(34, 42, 6, ced[5])
    c.rect(35, 12, 43, 13, wod[2])
    c.hline(35, 42, 12, ced[4])

    # Hanging dark-leather samurai bridle, brass rings & crimson lead cord looped on pegs
    # Left peg loop: oiled leather headstall & gleaming brass bit ring (x=34..37, y=7..16)
    c.vline(34, 7, 14, dwd[2])
    c.vline(36, 7, 14, wod[3])
    c.px(35, 15, cha[7])            # brass bit ring
    c.px(35, 11, yel[5])            # brass buckle
    # Right peg loop: braided crimson silk horse-reins (x=41..44, y=7..17)
    c.vline(42, 7, 15, red[3])
    c.vline(43, 8, 16, red[4])
    c.px(42, 16, cha[7])            # golden tassel tip

    # --- 4) Round Bamboo-Hooped Wooden Stable Water Bucket in Foreground Right (x=33..45, y=18..29) ---
    # Bucket cylindrical stave body (x=34..44, y=20..28)
    c.rect(34, 20, 44, 28, wod[1])
    c.px(34, 28, None)
    c.px(44, 28, None)
    for bx in range(35, 44):
        stave_c = ced[5] if bx < 38 else (flw[3] if bx < 41 else ced[2])
        c.vline(bx, 21, 27, stave_c)
        if bx in (37, 40):
            c.vline(bx, 21, 27, wod[2])  # vertical stave seam
    # Twin dark braided bamboo/iron barrel hoops (y=23 and y=26)
    c.hline(34, 44, 23, kur[2])
    c.hline(35, 41, 23, kur[4])
    c.hline(34, 44, 26, kur[1])
    c.hline(35, 40, 26, kur[3])

    # Raised wooden bucket handle ears on sides (x=34, 44 at y=17..20)
    c.rect(34, 17, 35, 20, ced[5])
    c.rect(43, 17, 44, 20, ced[3])

    # 3/4 Elliptical Open Rim Brimming with Fresh Cool Water (x=34..44, y=18..21)
    c.ellipse(39.0, 19.5, 5.0, 1.8, ced[5])
    c.ellipse(39.0, 19.6, 4.0, 1.2, gls[3])
    c.hline(36, 40, 19, gls[5])
    c.px(37, 19, gls[6])            # crisp water ripple highlight

    return c


# ---------------------------------------------------------------------------
# 6. se-w01-trn-mile (3x3 = 48x48, Class A)
# 가도 1리 표지 이치리즈카 소나무·이정석
# Carved stone Edo highway milestone beside a small mound and weathered direction post.
# NOTE: Pine foliage strictly uses organic irregular clustered multi-lobed puffs (zero lollipop ovals).
# ---------------------------------------------------------------------------
def make_trn_mile() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stn = R["stone"]
    flg = R["flagstone"]
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    soi = R["soil"]
    ear = R["earth"]
    lwn = R["lawn"]
    mid = R["midori"]
    fol = R["foliage"]
    mos = R["moss"]
    kin = R["kinari"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow across mound base, granite milestone & wooden signpost
    c.rect(3, 44, 45, 46, asp[0])
    c.hline(6, 43, 47, asp[1])

    # --- 1) Raised Stone-Curbed Grassy Ichirizuka Mound (x=2..33, y=28..44) ---
    # Dry-laid mossy fieldstone retaining wall around mound base (y=36..44)
    boulders = [
        (3, 38, 8, 43), (9, 39, 15, 44), (16, 39, 22, 44),
        (23, 38, 28, 44), (28, 37, 33, 43),
    ]
    c.rect(3, 37, 33, 44, stn[0])
    c.px(3, 37, None)
    c.px(33, 37, None)
    for bx0, by0, bx1, by1 in boulders:
        c.rect(bx0 + 1, by0 + 1, bx1 - 1, by1 - 1, stn[3])
        c.hline(bx0 + 1, bx1 - 2, by0 + 1, stn[5])  # top-left boulder highlight
        c.vline(bx0 + 1, by0 + 1, by1 - 2, stn[4])
        c.hline(bx0 + 1, bx1 - 1, by1 - 1, stn[1])
        # Mossy crevices on upper stone joints
        c.px(bx0 + 1, by0, mos[3])
        c.px(bx0 + 2, by0 + 1, mos[4])

    # Domed grassy earthen mound top (x=4..32, y=28..38)
    mound_rows = [
        (28, 12, 24),
        (29, 9, 27),
        (30, 7, 29),
        (31, 6, 30),
        (32, 5, 31),
        (33, 4, 32),
        (34, 4, 32),
        (35, 3, 32),
        (36, 3, 32),
        (37, 4, 31),
        (38, 6, 29),
    ]
    for my, mx0, mx1 in mound_rows:
        for mx in range(mx0, mx1 + 1):
            if mx == mx0 or mx == mx1:
                c.px(mx, my, mos[1])
            elif my <= 31 and mx < 22:
                c.px(mx, my, lwn[4] if (mx + my) % 3 != 0 else mid[5])
            elif (mx * 3 + my) % 5 == 0:
                c.px(mx, my, lwn[2])
            elif (mx + my * 2) % 6 == 0:
                c.px(mx, my, ear[2] if my >= 34 else mos[3])
            else:
                c.px(mx, my, lwn[3] if mx < 22 else mid[3])

    # --- 2) Gnarled Windswept Tokaido Black Pine Trunk & Roots (x=8..29, y=13..34) ---
    # Gnarled surface roots gripping the grassy mound (y=30..34)
    c.line(15, 30, 11, 33, dwd[2])
    c.line(16, 30, 12, 33, wod[4])
    c.line(19, 30, 23, 34, dwd[1])
    c.line(18, 30, 21, 33, wod[3])
    c.px(16, 33, soi[2])
    c.px(17, 34, dwd[1])

    # Twisted craggy pine trunk rising & leaning dynamically (y=15..31)
    trunk_spans = [
        (31, 14, 20), (30, 14, 20), (29, 15, 20), (28, 15, 19),
        (27, 14, 19), (26, 14, 18), (25, 13, 18), (24, 13, 18),
        (23, 14, 18), (22, 14, 19), (21, 15, 19), (20, 15, 19),
        (19, 15, 19), (18, 16, 19), (17, 16, 19), (16, 16, 18),
    ]
    for ty, tx0, tx1 in trunk_spans:
        for tx in range(tx0, tx1 + 1):
            if tx == tx0:
                c.px(tx, ty, ced[4] if ty % 3 != 0 else wod[3])  # sunlit rugged bark plates
            elif tx == tx0 + 1:
                c.px(tx, ty, wod[4] if (tx + ty) % 2 == 0 else wod[3])
            elif tx == tx1:
                c.px(tx, ty, dwd[1])
            else:
                c.px(tx, ty, dwd[2] if ty % 2 == 0 else wod[2])

    # Asymmetrical spreading woody boughs peeking between needle cloud pads
    # Left reaching bough
    c.line(14, 23, 8, 19, wod[3])
    c.line(14, 24, 8, 20, dwd[1])
    # Upper crown boughs
    c.line(16, 16, 13, 11, wod[3])
    c.line(18, 16, 22, 11, dwd[2])
    # Long picturesque highway-reaching right bough
    c.line(19, 21, 29, 18, wod[3])
    c.line(19, 22, 29, 19, dwd[1])

    # --- 3) STRICT Organic Irregular Multi-Lobed Pine Needle Cloud Pads (Kuromatsu) ---
    # Each pad is assembled from staggered jagged needle-fan sub-tufts (NO smooth ellipses!)
    def paint_pine_tuft(cx_t: int, cy_t: int, w_half: int, shade_bias: int = 0) -> None:
        # Irregular jagged Japanese pine needle fan: flat-bottomed dark shadow, spiky sunlit crown
        rows = [
            (-3, -max(1, w_half - 2), max(1, w_half - 2)),
            (-2, -w_half + 1, w_half - 1),
            (-1, -w_half, w_half),
            (0, -w_half, w_half),
            (1, -w_half + 1, w_half - 1),
        ]
        for dy, dx0, dx1 in rows:
            for dx in range(dx0, dx1 + 1):
                # Organic jagged pine-needle cutouts along outer tips so silhouette is spiky & irregular
                if dy == -3 and (dx + cx_t) % 2 != 0:
                    continue
                if abs(dx) == w_half and (dy + cx_t + dx) % 3 == 0:
                    continue
                px_x, px_y = cx_t + dx, cy_t + dy
                if dy <= -2 and dx <= 1:
                    col = mid[6] if (shade_bias == 0 and (px_x + px_y) % 2 == 0) else fol[5]
                elif dy == -1 and dx <= 0:
                    col = fol[4] if shade_bias == 0 else mid[4]
                elif dy == 1 or dx >= w_half - 1:
                    col = fol[0] if dy == 1 else fol[1]
                else:
                    col = fol[2] if (px_x * 2 + px_y) % 3 != 0 else mid[3]
                c.px(px_x, px_y, col)
        # Protruding irregular 1px pine-needle sprigs on top-left & sides
        c.px(cx_t - w_half, cy_t - 1, fol[4] if shade_bias == 0 else fol[2])
        c.px(cx_t + w_half, cy_t, fol[1])
        c.px(cx_t - 1, cy_t - 3, mid[6] if shade_bias == 0 else fol[4])

    # Back-mid dark foliage volume cluster (behind main crown boughs, y=10..17)
    for tx, ty, tw in ((13, 14, 4), (18, 13, 4), (22, 14, 3)):
        paint_pine_tuft(tx, ty, tw, shade_bias=1)

    # Pad A: Lower-left windswept bough cluster (x=2..14, y=15..21) - 3 irregular overlapping sub-lobes
    for tx, ty, tw in ((6, 19, 3), (10, 18, 4), (7, 17, 3)):
        paint_pine_tuft(tx, ty, tw, shade_bias=0)

    # Pad B: Sweeping lower-right highway bough cluster (x=22..35, y=14..20) - 4 staggered sub-lobes
    for tx, ty, tw in ((25, 18, 3), (30, 18, 4), (28, 16, 4), (32, 17, 3)):
        paint_pine_tuft(tx, ty, tw, shade_bias=0)

    # Pad C: Mid-left & center-front needle pad partially overlapping upper trunk (x=9..22, y=11..17)
    for tx, ty, tw in ((12, 13, 4), (16, 15, 3), (20, 13, 3)):
        paint_pine_tuft(tx, ty, tw, shade_bias=0)

    # Pad D: Asymmetric crowning apex canopy (x=8..27, y=4..11) - multi-lobed bonsai cloud silhouette
    for tx, ty, tw in ((12, 9, 4), (22, 9, 4), (15, 7, 4), (19, 7, 4), (16, 5, 3)):
        paint_pine_tuft(tx, ty, tw, shade_bias=0)

    # --- 4) Carved Granite Highway Milestone Obelisk (Michishirube, x=31..39, y=24..45) ---
    # 3/4 Square Granite Pillar with Pyramidal Apex
    c.rect(31, 26, 39, 45, stn[0])
    # Pyramidal 3/4 pointed cap (y=24..26)
    c.hline(34, 36, 24, stn[6])
    c.hline(33, 37, 25, stn[5])
    c.px(37, 25, stn[3])
    c.hline(32, 38, 26, stn[5])
    c.hline(35, 38, 26, stn[4])
    # Sunlit 3/4 left facet (x=32..34, y=27..44)
    c.rect(32, 27, 34, 44, stn[5])
    c.vline(32, 27, 43, stn[6])
    # Broader front chiseled facet (x=35..38, y=27..44)
    c.rect(35, 27, 38, 44, stn[3])
    c.vline(35, 27, 44, stn[4])
    # Engraved vertical Edo kanji inscription ("一里..." pixel strokes at x=36..37, y=29..40)
    for ky in (29, 31, 32, 34, 36, 37, 39, 40):
        c.px(36, ky, stn[1])
        if ky in (29, 32, 36, 39):
            c.px(37, ky, ink[1])
    # Weathered green moss creeping up milestone base (y=42..44)
    c.hline(32, 38, 44, mos[2])
    c.px(33, 43, mos[3])
    c.px(37, 43, mos[2])

    # --- 5) Weathered Wooden Highway Direction Post on Right (x=39..46, y=17..43) ---
    # Tall square cedar post (x=41..43, y=19..43)
    c.rect(41, 19, 43, 43, wod[1])
    c.vline(41, 19, 42, ced[4])
    c.vline(42, 19, 42, ced[3])
    # Small pitched wooden weather-cap hood (x=39..45, y=17..19)
    c.hline(41, 43, 17, ced[6])
    c.hline(40, 44, 18, ced[4])
    c.hline(39, 45, 19, wod[1])
    # Horizontal pointing wooden highway plaque nailed across post (x=39..46, y=21..24)
    c.rect(39, 21, 46, 24, wod[2])
    c.rect(40, 22, 45, 23, kin[4])
    c.px(41, 22, ink[1])            # brush-inked direction characters
    c.px(43, 23, ink[1])
    c.px(44, 22, ink[1])

    return c


# ---------------------------------------------------------------------------
# 7. se-w01-trn-post (3x2 = 48x32, Class A)
# 역참 말 매는 가로대(우마츠나기)·등롱
# Post-town timber hitching bar with coiled rope and small wooden drinking bucket.
# ---------------------------------------------------------------------------
def make_trn_post() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    kaw = R["kawara"]
    stl = R["steel"]
    stn = R["stone"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow beneath hitching posts, water bucket & lantern base
    c.rect(4, 28, 45, 29, asp[0])
    c.hline(7, 43, 30, asp[1])

    # --- 1) Post-Town Cedar Horse-Hitching Rail (Umatsunagi, x=2..35, y=8..28) ---
    # Carved square granite plinth blocks (tsuka-ishi) anchoring left & right hitching posts
    for sx0 in (5, 28):
        c.rect(sx0, 25, sx0 + 5, 28, stn[1])
        c.hline(sx0 + 1, sx0 + 4, 25, stn[5])
        c.rect(sx0 + 1, 26, sx0 + 4, 27, stn[3])

    # Twin stout chamfered cedar hitching posts (x=6..9 and x=29..32, y=8..25)
    for px0 in (6, 29):
        c.rect(px0, 8, px0 + 3, 25, wod[1])
        c.vline(px0 + 1, 9, 24, ced[5])
        c.vline(px0 + 2, 9, 24, ced[3])
        c.hline(px0 + 1, px0 + 2, 8, ced[6])    # 3/4 post top bevel
        c.hline(px0, px0 + 3, 16, kur[2])       # forged iron reinforcing band

    # Lower horizontal timber brace rail (x=10..28, y=19..21)
    c.hline(10, 28, 19, ced[4])
    c.hline(10, 28, 20, ced[2])
    c.hline(10, 28, 21, wod[1])

    # Heavy Overhanging 3/4 Top Hitching Tie-Beam with Mortised Tenon Ends (x=2..35, y=11..14)
    c.rect(2, 11, 35, 14, wod[1])
    c.hline(3, 34, 11, ced[6])      # bright sunlit top plane of tie-beam
    c.hline(3, 34, 12, ced[4])      # front elevation of tie-beam
    c.hline(3, 34, 13, wod[2])
    # Iron hitching rings suspended under beam (x=13, 24 at y=14..15)
    c.px(13, 15, stl[5])
    c.px(14, 15, stl[3])
    c.px(24, 15, stl[5])
    c.px(25, 15, stl[3])

    # Two neat coils of golden hemp lead-rope wrapped over the hitching beam (x=11..15, x=22..26)
    for rx0 in (11, 22):
        for dx in range(4):
            col_r = yel[5] if dx % 2 == 0 else cha[6]
            c.vline(rx0 + dx, 11, 14, col_r)
        # Hanging rope tail & knot swaying below beam
        c.vline(rx0 + 1, 15, 19, cha[6])
        c.vline(rx0 + 2, 15, 20, yel[4])
        c.px(rx0 + 2, 21, cha[7])

    # --- 2) Small Wooden Horse-Drinking Bucket & Bamboo Dipper on Ground (x=14..23, y=20..29) ---
    c.rect(14, 21, 23, 28, wod[1])
    c.px(14, 28, None)
    c.px(23, 28, None)
    for bx in range(15, 23):
        c.vline(bx, 22, 27, ced[5] if bx < 18 else (flw[3] if bx < 21 else ced[2]))
    c.hline(14, 23, 24, kur[2])     # upper hoop
    c.hline(14, 23, 27, kur[1])     # lower hoop
    # 3/4 elliptical water top (x=15..22, y=20..22)
    c.ellipse(18.5, 21.0, 4.0, 1.3, ced[5])
    c.ellipse(18.5, 21.1, 3.0, 0.9, gls[4])
    c.hline(16, 19, 21, gls[6])
    # Long bamboo water ladle (hishaku) resting diagonally across bucket rim
    c.line(12, 20, 21, 22, yel[4])
    c.rect(19, 20, 21, 21, cha[7])

    # --- 3) Tall Roofed Post-Station Lantern (Takahari / Gate Lantern, x=34..46, y=2..29) ---
    # Granite lantern base block (x=37..43, y=25..28)
    c.rect(37, 25, 43, 28, stn[1])
    c.hline(38, 42, 25, stn[5])
    c.rect(38, 26, 42, 27, stn[3])

    # Dark lacquered wooden post & curved bracket struts (x=39..41, y=16..25)
    c.rect(39, 16, 41, 25, dwd[1])
    c.vline(39, 16, 24, wod[4])
    c.px(38, 16, wod[3])
    c.px(42, 16, wod[2])

    # Warm Glowing Washi Paper Lantern Box (x=36..44, y=7..16)
    c.rect(36, 7, 44, 16, dwd[1])
    # 3/4 sunlit left paper pane (x=37..38) & front paper pane (x=40..43)
    c.rect(37, 8, 38, 14, yel[5])
    c.rect(40, 8, 43, 14, org[4])
    c.rect(40, 9, 42, 13, yel[5])
    c.px(41, 11, org[5])            # warm inner candle core glow
    # Crisp wooden kumiko muntin bars across glowing paper
    c.hline(37, 43, 11, dwd[2])
    c.hline(36, 44, 15, wod[3])     # lantern gallery tray

    # 3/4 Pitched Dark Kawara Tile Mini-Roof over Lantern (x=34..46, y=2..7)
    roof_rows = [
        (2, 38, 42),
        (3, 37, 43),
        (4, 36, 44),
        (5, 35, 45),
        (6, 34, 46),
    ]
    for ry, rx0, rx1 in roof_rows:
        for rx in range(rx0, rx1 + 1):
            if ry == 2:
                c.px(rx, ry, kaw[6] if rx < 41 else kaw[4])  # ceramic ridge crest
            elif rx in (rx0, rx1):
                c.px(rx, ry, kaw[1])
            elif rx <= 40:
                c.px(rx, ry, kaw[5] if (rx + ry) % 2 == 0 else kaw[4])
            else:
                c.px(rx, ry, kaw[3] if (rx + ry) % 2 == 0 else kaw[2])
    c.hline(34, 46, 7, kaw[1])
    c.px(34, 6, kaw[6])             # upturned left eave tile glint
    c.px(46, 6, kaw[4])

    return c


# ---------------------------------------------------------------------------
# 8. se-w01-trn-shoe (2x3 = 32x48, Class A)
# 짚신(와라지)·삿갓 걸린 역참 휴게 가판
# Weathered wayside stand strung with woven straw sandals, rain capes, and bamboo hats.
# ---------------------------------------------------------------------------
def make_trn_shoe() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    nav = R["navy"]
    mid = R["midori"]
    kin = R["kinari"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow beneath wayside stall posts & display counter
    c.rect(3, 44, 28, 46, asp[0])
    c.hline(5, 26, 47, asp[1])

    # --- 1) Weathered Cedar Stall Uprights & Rear Bamboo Cross-Rods (x=4..27, y=11..44) ---
    # Left & right main timber posts
    c.rect(4, 11, 6, 44, wod[1])
    c.vline(4, 12, 43, ced[4])
    c.vline(5, 12, 43, ced[3])
    c.rect(25, 11, 27, 44, wod[1])
    c.vline(25, 12, 43, ced[3])
    c.vline(26, 12, 43, wod[2])

    # Horizontal seasoned bamboo display rods at y=13 and y=24
    c.hline(6, 25, 13, yel[4])
    c.hline(6, 25, 14, cha[5])
    c.hline(6, 25, 24, cha[5])

    # --- 2) Upper Display: Pairs of Woven Straw Waraji Sandals & Conical Sugegasa Hats (y=13..24) ---
    # Three pairs of golden straw waraji sandals hanging on left half (x=7..9, 11..13, 15..17)
    for idx, sx in enumerate((7, 11, 15)):
        thong_col = red[4] if idx != 1 else nav[3]
        c.px(sx + 1, 13, dwd[1])                    # hanging twine knot
        c.rect(sx, 15, sx + 2, 21, wod[2])          # sandal outline
        c.rect(sx, 15, sx + 1, 20, yel[4] if idx % 2 == 0 else cha[7])
        c.vline(sx + 2, 16, 20, cha[5])
        # Iconic V-shaped colored cloth toe-strap (hanao) on each sandal!
        c.px(sx + 1, 16, thong_col)
        c.px(sx, 17, thong_col)
        c.px(sx + 2, 17, thong_col)

    # Two conical woven-bamboo traveler hats (Sugegasa) hung tilted at 3/4 on right (x=18..28, y=14..25)
    # Lower overlapping hat (cx=22, cy=22)
    c.ellipse(22.0, 22.0, 4.2, 2.8, wod[2])
    c.ellipse(22.0, 21.8, 3.3, 2.0, cha[5])
    c.hline(20, 23, 21, yel[3])
    # Prominent upper conical sugegasa hat (cx=23, cy=17)
    c.ellipse(23.0, 17.5, 4.8, 3.3, wod[1])
    c.ellipse(23.0, 17.3, 4.0, 2.5, cha[6])
    c.ellipse(22.5, 16.8, 2.6, 1.6, yel[4])         # sunlit top-left cone slope
    c.px(23, 16, dwd[1])                            # conical apex ring
    c.px(22, 16, yel[5])
    # Red cotton chin-cord loop dangling below hat
    c.px(22, 20, red[4])
    c.px(23, 21, red[3])

    # --- 3) Mid-Left Shaggy Woven Straw Mino Traveler's Rain Cape (x=2..11, y=24..39) ---
    # Woven collar tied to left post peg (x=5..9, y=24..26)
    c.rect(5, 24, 9, 26, wod[2])
    c.hline(5, 8, 25, cha[7])
    c.px(7, 25, red[3])             # red collar tie knot
    # Flared 3-tier shaggy golden straw rain-shedding fringes (y=27..38)
    mino_rows = [
        (27, 4, 10), (28, 4, 10), (29, 3, 11), (30, 3, 11),
        (31, 3, 11), (32, 2, 11), (33, 2, 11), (34, 2, 11),
        (35, 3, 11), (36, 3, 10), (37, 3, 10),
    ]
    for my, mx0, mx1 in mino_rows:
        for mx in range(mx0, mx1 + 1):
            if my in (30, 34):
                c.px(mx, my, wod[2] if mx % 2 == 0 else cha[5])  # tier overlap shadow
            elif (mx + my) % 2 == 0:
                c.px(mx, my, yel[4] if mx < 7 else cha[6])
            else:
                c.px(mx, my, cha[5] if mx < 8 else wod[3])
    # Ragged straw fringe tips along bottom of mino (y=38)
    for fx in (3, 5, 7, 9):
        c.px(fx, 38, cha[6])

    # --- 4) Lower-Right 3/4 Wooden Wayside Counter, Bundled Sandals & Price Fuda (x=11..28, y=28..44) ---
    # Counter legs & lower shelf bar
    c.rect(12, 35, 14, 44, wod[1])
    c.vline(13, 35, 43, ced[3])
    c.hline(14, 25, 40, wod[2])
    c.hline(14, 25, 39, ced[3])

    # 3/4 Slatted Cedar Counter Top Plane (x=11..27, y=29..35)
    c.rect(11, 29, 27, 35, wod[1])
    c.rect(12, 30, 26, 33, ced[4])
    c.hline(12, 25, 30, ced[5])
    c.hline(12, 26, 32, flw[3])
    c.hline(12, 26, 34, ced[3])     # front counter edge thickness

    # Stacked spare straw waraji bundle on left of counter (x=13..18, y=27..31)
    c.rect(13, 27, 18, 31, wod[2])
    c.rect(14, 27, 17, 30, yel[4])
    c.hline(14, 17, 29, cha[6])
    c.vline(15, 27, 30, red[3])     # crimson paper belly-band wrapping bundle

    # Green bamboo traveler water canteen (take-zutsu) on right of counter (x=20..24, y=26..31)
    c.rect(20, 27, 24, 31, mid[1])
    c.rect(21, 27, 23, 30, mid[4])
    c.vline(21, 27, 30, mid[6])
    c.px(22, 26, cha[7])            # wooden stopper plug
    c.line(20, 29, 24, 28, org[4])  # braided carrying cord

    # Hanging white wooden Edo price plaque (fuda) on front of counter (x=21..24, y=34..41)
    c.rect(21, 34, 24, 41, wod[1])
    c.rect(22, 35, 23, 40, kin[5])
    c.px(22, 36, ink[1])
    c.px(23, 38, ink[1])
    c.px(22, 39, ink[1])

    # --- 5) 3/4 Sloped Weathered Straw-Thatched Wayside Eave Roof (x=2..29, y=2..12) ---
    roof_tiers = [
        (2, 5, 26),
        (3, 4, 27),
        (4, 4, 27),
        (5, 3, 28),
        (6, 3, 28),
        (7, 2, 29),
        (8, 2, 29),
        (9, 2, 29),
        (10, 2, 29),
    ]
    for ry, rx0, rx1 in roof_tiers:
        for rx in range(rx0, rx1 + 1):
            if ry == 2:
                # Bamboo ridge pole lashed across crest
                c.px(rx, ry, dwd[1] if rx % 5 == 0 else yel[4])
            elif ry == 3:
                c.px(rx, ry, cha[7] if rx < 20 else cha[5])
            elif rx in (rx0, rx1):
                c.px(rx, ry, wod[1])
            else:
                # Layered vertical thatch reeds with top-left sunlight
                m = (rx * 2 + ry) % 5
                if ry <= 6 and rx < 20 and m in (0, 1):
                    c.px(rx, ry, yel[4])
                elif m == 2:
                    c.px(rx, ry, wod[3])
                elif ry == 7:
                    c.px(rx, ry, wod[2] if rx % 2 == 0 else cha[5])  # mid thatch course step
                else:
                    c.px(rx, ry, cha[6] if rx < 20 else cha[4])

    # Thick ragged overhanging straw thatch front eave (y=11..12)
    c.hline(2, 29, 11, wod[2])
    for ex in range(2, 30):
        if ex % 2 == 0:
            c.px(ex, 11, cha[6])
            c.px(ex, 12, wod[1])
        else:
            c.px(ex, 12, cha[5] if ex % 3 == 0 else None)

    return c


# ---------------------------------------------------------------------------
# 9. se-w01-trn-box (2x2 = 32x32, Class A)
# 파발꾼(히캬쿠) 밀서 보관 흑칠 서찰통
# Small lacquered courier dispatch chest tied with red cords resting on a wayside bench.
# ---------------------------------------------------------------------------
def make_trn_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    mapl = R["maple"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath wayside bench legs
    c.rect(2, 28, 29, 29, asp[0])
    c.hline(5, 26, 30, asp[1])

    # --- 1) Edo Wayside Wooden Rest Bench (Shogi, x=2..29, y=15..29) ---
    # Four sturdy splayed timber legs & lower stretchers (y=22..29)
    for lx0 in (4, 25):
        c.rect(lx0, 22, lx0 + 2, 29, wod[1])
        c.vline(lx0 + 1, 22, 28, ced[3])
    # Inner rear legs peeking for 3/4 depth
    c.vline(9, 22, 27, dwd[2])
    c.vline(22, 22, 27, dwd[2])
    # End leg cross-stretchers (y=25)
    c.hline(5, 9, 25, wod[2])
    c.hline(22, 26, 25, wod[2])

    # 3/4 Slatted Cedar Bench Top Plane & Front Apron (x=2..29, y=15..22)
    c.rect(2, 15, 29, 22, wod[1])
    c.rect(3, 16, 28, 20, ced[4])
    c.hline(3, 27, 16, ced[6])      # sunlit rear-left plank highlight
    c.hline(3, 28, 18, flw[2])      # longitudinal bench slat gap!
    c.hline(3, 27, 19, ced[5])
    c.hline(3, 28, 21, ced[2])      # front bench plank thickness

    # Scarlet Teahouse Wool Cloth Runner (Mosen) draped over left end of bench (x=3..10, y=15..25)
    c.rect(3, 15, 10, 24, mapl[0])
    c.rect(4, 15, 9, 20, red[3])
    c.hline(4, 8, 16, red[4])       # sunlit top cloth fold
    c.rect(4, 21, 9, 23, red[2])    # front hanging cloth skirt
    c.hline(4, 9, 24, cha[6])       # golden brocade hem border

    # --- 2) Hikyaku Courier Bamboo Shoulder Pole, Dispatch Slip & Brass Bell on Bench ---
    # Seasoned golden bamboo courier carrying stick laid across bench front (x=2..29, y=19..20)
    c.hline(2, 29, 19, yel[4])
    c.hline(2, 29, 20, dwd[1])
    for node_x in (7, 15, 23):
        c.px(node_x, 19, cha[7])
    # Folded white official express pass slip clipped into left split end of bamboo pole (x=4..6, y=17..19)
    c.rect(4, 17, 6, 19, whi[6])
    c.px(5, 18, red[4])             # vermilion courier seal stamp on paper!
    # Gleaming golden courier warning bell (suzu) tied at right end of pole (x=26..27, y=18..20)
    c.rect(26, 18, 27, 20, org[4])
    c.px(26, 18, yel[5])
    c.px(27, 19, cha[7])

    # --- 3) Glossy Black-Lacquered Hikyaku Dispatch Chest (Hasamibako, x=9..24, y=5..18) ---
    # Contact shadow cast onto bench slats
    c.hline(10, 25, 18, wod[1])

    # Main 3/4 Black-Urushi Chest Body (x=9..24, y=5..17)
    c.rect(9, 5, 24, 17, kur[0])

    # Overhanging 3/4 Lid Top Plane & Bevel (x=9..24, y=5..10)
    c.rect(10, 6, 23, 8, kur[3])
    c.hline(10, 21, 6, kur[5])      # mirror-like urushi top-left gleam
    c.vline(10, 6, 8, kur[4])
    c.hline(9, 24, 9, kur[4])       # crisp front lid arris
    c.hline(9, 24, 10, kur[1])      # overhanging lid lip

    # Lower Chest Left 3/4 Side (x=10..12) & Front Face (x=13..23, y=11..16)
    c.rect(10, 11, 12, 16, kur[2])
    c.vline(10, 11, 16, kur[3])
    c.rect(13, 11, 23, 16, kur[1])
    # Golden brass corner fittings
    for kx, ky in ((10, 6), (23, 6), (10, 16), (23, 16)):
        c.px(kx, ky, cha[6])

    # Gilded Shogunate Express Crest ("御用" gold medallion) on front panel (x=17..20, y=12..15)
    c.rect(17, 12, 20, 15, org[4])
    c.px(18, 12, yel[5])
    c.px(19, 13, cha[7])
    c.px(18, 14, cha[7])

    # Bright Crimson Braided Silk Sealing Cords & Raised Front Knot (red[3..5])
    # Transverse & longitudinal cords crossing over the 3/4 lid
    c.hline(10, 23, 7, red[4])
    c.vline(15, 6, 16, red[4])
    c.vline(21, 6, 16, red[3])
    # Ornate raised crimson bow knot & gold-tipped tassels on front lid seam (x=14..16, y=9..14)
    c.rect(14, 9, 16, 11, red[4])
    c.px(15, 9, red[5])
    c.px(14, 12, red[3])
    c.px(16, 12, red[3])
    c.px(14, 13, cha[7])            # gold cord aglet tip
    c.px(16, 13, cha[7])

    return c


# ---------------------------------------------------------------------------
# 10. se-w01-trn-road (4x2 = 64x32, Class C, decal=True)
# 도카이도 흙길 수레바퀴 자국·자갈(바닥)
# Walkable sun-baked Edo highway dirt track pressed with paired wooden cart ruts.
# ---------------------------------------------------------------------------
def make_trn_road() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ear = R["earth"]    # #604034 .. #b89a78 (calm warm earthen ramp, narrow L span!)
    soi = R["soil"]     # #2a1a24 .. #b89a78 (use indices 3..5 only so floor stays calm & walkable!)
    ced = R["cedar"]    # #362934 .. #d6cac1 (use indices 2..4 for warm grey-brown pebbles)
    stn = R["stone"]    # use indices 2..3 for smooth river gravel stones
    mos = R["moss"]     # use indices 2..3 for subtle roadside grass wisps

    # Class C flat walkable floor decal: NO external drop shadow, NO dark pits, calm figure-ground contrast!
    # Organic feathered top/bottom highway shoulder edges spanning full x=0..63 for horizontal tiling
    for x in range(64):
        # Smooth periodic wave so left (x=0) and right (x=63) tile seamlessly!
        w_top = int(round(2.5 + 1.1 * math.sin(2.0 * math.pi * x / 32.0) + 0.6 * math.cos(2.0 * math.pi * x / 16.0)))
        w_bot = int(round(29.0 + 1.0 * math.cos(2.0 * math.pi * x / 32.0) - 0.6 * math.sin(2.0 * math.pi * x / 16.0)))

        for y in range(w_top, w_bot + 1):
            # Base sun-baked Tokaido highway packed earth profile
            if y in (w_top, w_bot):
                # Soft weathered road verge
                col = ear[2] if (x + y) % 2 == 0 else ear[3]
            elif y in (8, 9, 10, 11) or y in (20, 21, 22, 23):
                # Paired parallel wooden handcart wheel ruts (compacted earth + subtle spoke impressions)
                is_inner_rut = y in (9, 10, 21, 22)
                if is_inner_rut:
                    # Periodic subtle wooden rim/felloe impression every 4px
                    col = ear[0] if (x % 4 in (0, 1)) else ear[1]
                else:
                    # Sunlit top bevel vs shaded upper wall inside shallow cart rut (top-left light)
                    if y in (8, 20):
                        col = ear[0] if (x + y) % 3 != 0 else ear[1]
                    else:
                        col = ear[3] if (x % 3 == 0) else ear[2]
            elif y in (7, 12, 19, 24):
                # Slightly raised sun-baked earth ridges pushed up beside wheel ruts
                col = ear[4] if (x + y) % 2 == 0 else (ear[5] if (x * 3 + y) % 5 == 0 else ear[3])
            else:
                # Packed central foot-path crown (y=13..18) & outer shoulders
                h = (x * 7 + y * 13) % 11
                if h in (0, 1):
                    col = ear[4]
                elif h == 2:
                    col = ear[2]
                elif h == 3:
                    col = soi[4]
                else:
                    col = ear[3]
            c.px(x, y, col)

    # Scattered small river gravel pebbles along road verges & center crown (calm midtone stone/cedar)
    pebbles = [
        (4, 5, True), (11, 15, False), (17, 26, True), (23, 6, False),
        (28, 16, True), (35, 5, False), (41, 14, True), (47, 25, True),
        (53, 6, False), (58, 16, False), (9, 25, False), (32, 26, False),
        (61, 25, True), (19, 14, False), (44, 6, True),
    ]
    for px_x, px_y, two_px in pebbles:
        c.px(px_x, px_y, stn[3])
        if two_px:
            c.px((px_x + 1) % 64, px_y, ced[2])
            c.px(px_x, px_y + 1, ced[3])

    # Subtle dry roadside grass flecks along outer highway shoulders
    grass_flecks = [
        (6, 4), (7, 5), (21, 27), (22, 26), (38, 4), (39, 5), (51, 27), (52, 28),
    ]
    for gx, gy in grass_flecks:
        c.px(gx, gy, mos[3] if (gx + gy) % 2 == 0 else mos[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w01-trn-kago", 4, 3, "Class A", make_trn_kago),
    ("se-w01-trn-kag2", 3, 2, "Class A", make_trn_kag2),
    ("se-w01-trn-cart", 4, 2, "Class A", make_trn_cart),
    ("se-w01-trn-hors", 3, 2, "Class A", make_trn_hors),
    ("se-w01-trn-trou", 3, 2, "Class A", make_trn_trou),
    ("se-w01-trn-mile", 3, 3, "Class A", make_trn_mile),
    ("se-w01-trn-post", 3, 2, "Class A", make_trn_post),
    ("se-w01-trn-shoe", 2, 3, "Class A", make_trn_shoe),
    ("se-w01-trn-box", 2, 2, "Class A", make_trn_box),
    ("se-w01-trn-road", 4, 2, "Class C (decal)", make_trn_road),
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
        "Sengoku/Edo se01_castle_dojo_warfare - Batch se01_b09 Stables, Daimyo Palanquin & Highway Milestones (4x QA + 1x)",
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

        short_id = item_id.replace("se-w01-", "")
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
