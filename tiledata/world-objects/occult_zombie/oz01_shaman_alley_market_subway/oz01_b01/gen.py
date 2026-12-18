#!/usr/bin/env python3
"""1-Pass pixel-art generator for Occult Zombie batch oz01_b01.

World: occult_zombie / Wave: oz01_shaman_alley_market_subway / Batch: oz01_b01
Title: 한국 무당 신당·굿판·부적·퇴마 제단 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit Korean K-occult RPG 3/4 top-down (distinct top plane + front vertical face, moody top-left directional moonlight & warm candlelight)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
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

    def outline_opaque(self, col: RGBA) -> None:
        """Add a 4-connected 1px non-black colored outline around existing opaque pixels."""
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    if (
                        (x > 0 and snap[y, x - 1] == 255)
                        or (x + 1 < self.w and snap[y, x + 1] == 255)
                        or (y > 0 and snap[y - 1, x] == 255)
                        or (y + 1 < self.h and snap[y + 1, x] == 255)
                    ):
                        self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w01-shm-alt — 64x48px (4x3, Class A)
# 오색 깃발·촛대·신령 탱화 무당 신당 — Korean shaman shrine altar draped with
# red cloth, brass candlesticks, rice bowls, and deity painting.
# ---------------------------------------------------------------------------
def make_shm_alt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    brk = R["brick"]
    yel = R["yellow"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    org = R["orange"]

    # Ground contact shadow under altar base & side flag stands
    c.ellipse(31.5, 44.5, 29.5, 2.6, ink[0])
    c.rect(5, 44, 58, 46, ink[0])
    c.hline(7, 56, 46, kur[1])

    # --- Back Carved Wooden Shrine Retable / Taenghwa Screen (x=11..52, y=1..24) ---
    c.rect(11, 2, 52, 24, dwd[0])
    # Top cornice beam of shrine backdrop (3/4 top edge + front molding)
    c.rect(10, 1, 53, 3, dwd[0])
    c.hline(11, 52, 1, flw[3])
    c.hline(11, 52, 2, wod[3])
    c.hline(11, 52, 3, dwd[2])
    # Side wooden pillars framing the taenghwa
    for px0 in (11, 50):
        c.rect(px0, 3, px0 + 2, 24, dwd[1])
        c.vline(px0 + 1, 3, 23, wod[3])

    # Sacred Silk Brocade Mount around Deity Painting (x=14..49, y=4..22)
    c.rect(14, 4, 49, 22, nav[0])
    c.frame(14, 4, 49, 22, cha[4])
    c.frame(15, 5, 48, 21, mpl[2])

    # --- 신령 탱화 (Deity Taenghwa Painting Canvas: x=16..47, y=6..20) ---
    c.rect(16, 6, 47, 20, nav[1])
    # Cloud & crag motifs in deep indigo/teal background
    for cx_cl, cy_cl in ((19, 16), (22, 18), (42, 17), (44, 15)):
        c.hline(cx_cl - 2, cx_cl + 2, cy_cl, tel[1])
        c.hline(cx_cl - 1, cx_cl + 1, cy_cl - 1, tel[2])
    # Sun (left, red/gold) & Moon (right, pale silver) celestial symbols
    c.rect(18, 7, 20, 9, mpl[4])
    c.px(19, 8, aka[6])
    c.rect(43, 7, 45, 9, cwh[4])
    c.px(44, 8, wht[6])

    # Golden Flame/Nimbus Halo behind Mountain/General Deity (cx=31.5, cy=12)
    c.ellipse(31.5, 12.5, 7.2, 6.2, mpl[3])
    c.ellipse(31.5, 12.5, 6.0, 5.2, cha[5])
    c.ellipse(31.5, 12.0, 4.8, 4.2, cha[2])
    c.ellipse(31.5, 10.5, 3.2, 2.8, cha[6])

    # Seated Shamanic General / Sanshin Deity Figure (x=25..38, y=8..20)
    # Ornate winged golden crown (익선관/투구)
    c.hline(29, 34, 8, cha[7])
    c.hline(28, 35, 9, cha[5])
    c.px(31, 8, red[3])
    c.px(32, 8, red[3])
    # Face & long white/dark beard
    c.rect(30, 10, 33, 12, org[4])
    c.px(30, 11, dwd[0])  # fierce eyes
    c.px(33, 11, dwd[0])
    c.hline(30, 33, 13, crm[5])  # silver-white beard
    c.hline(31, 32, 14, crm[4])
    # Crimson & royal blue ceremonial general robes with gold armor plates
    c.rect(26, 13, 37, 20, mpl[3])
    c.rect(27, 14, 36, 19, red[2])
    c.vline(28, 14, 19, blu[3])
    c.vline(35, 14, 19, blu[3])
    c.rect(30, 15, 33, 19, cha[5])  # gold breastplate / belt
    c.hline(29, 34, 17, cha[7])
    # Ritual tiger/guardian flank accent on lower right of painting & sword in deity hand
    c.line(25, 18, 28, 11, cwh[4])  # raised ritual blade
    c.px(28, 12, cha[6])
    c.rect(38, 16, 41, 19, cha[4])  # crouching tiger motif
    c.px(39, 17, dwd[0])
    c.px(41, 17, cha[6])

    # Draped Five-Color Silk Swags (오색 천) hung across top of shrine frame (y=3..6)
    swag_cols = [blu[3], red[3], cha[6], cwh[5], tel[3]]
    for i, scol in enumerate(swag_cols):
        sx0 = 13 + i * 8
        c.hline(sx0, sx0 + 6, 3, scol)
        c.hline(sx0 + 1, sx0 + 5, 4, scol)
        c.hline(sx0 + 2, sx0 + 4, 5, dwd[0])

    # --- Flanking Left & Right Obang Shrine Banners / Mini Flagpoles (x=4..10 & x=53..59) ---
    # Left stand: Blue (청) & Red (적) layered ritual streamers + brass bell finial
    c.vline(7, 4, 43, dwd[0])
    c.vline(8, 5, 43, wod[3])
    c.rect(6, 3, 9, 4, cha[6])  # brass trident/bell finial
    c.px(7, 2, cha[7])
    # Hanging colorful silk banners on left pole
    c.rect(4, 6, 7, 19, blu[2])
    c.vline(5, 7, 18, blu[4])
    c.vline(4, 6, 20, ink[0])
    c.rect(7, 9, 10, 22, red[2])
    c.vline(8, 10, 21, red[3])
    c.px(5, 20, blu[3])
    c.px(8, 23, red[3])

    # Right stand: Yellow (황), White (백) & Black/Teal (흑/록) streamers
    c.vline(56, 4, 43, dwd[0])
    c.vline(55, 5, 43, wod[3])
    c.rect(54, 3, 57, 4, cha[6])
    c.px(56, 2, cha[7])
    c.rect(56, 6, 59, 19, cha[5])
    c.vline(57, 7, 18, cha[7])
    c.vline(59, 6, 20, ink[0])
    c.rect(53, 9, 56, 22, cwh[4])
    c.vline(54, 10, 21, wht[6])
    c.rect(57, 14, 60, 24, kur[2])
    c.vline(58, 15, 23, kur[4])

    # --- Main 3/4 Shrine Altar Table (신당 제단: x=6..57, y=22..45) ---
    # Outer dark outline of altar box
    c.rect(6, 22, 57, 44, dwd[0])

    # 1) 3/4 Top Plane of Altar Table (y=22..31, x=7..56)
    # Dark lacquered wood rim at outer left/right edges + crimson Hongpo altar cloth
    c.rect(7, 23, 56, 31, mpl[2])
    c.hline(7, 56, 22, dwd[1])
    c.hline(7, 56, 23, red[3])  # back top edge catchlight
    # Exposed darkwood side wings on altar top (x=7..9 and x=54..56)
    c.rect(7, 23, 9, 31, wod[2])
    c.vline(7, 23, 31, wod[4])
    c.rect(54, 23, 56, 31, wod[1])
    # Rich crimson cloth top surface (x=10..53, y=23..31) with gold brocade border
    c.rect(10, 23, 53, 31, mpl[3])
    c.rect(11, 24, 52, 30, red[2])
    c.hline(10, 53, 24, cha[5])  # back gold brocade runner trim
    c.hline(10, 53, 31, cha[6])  # front table-lip gold brocade edge
    c.hline(10, 53, 32, dwd[0])  # crisp 3/4 top-to-front crease

    # 2) Front Vertical Face of Altar Table (y=33..44)
    # Carved darkwood corner legs visible at bottom-left and bottom-right (x=7..11, x=52..56)
    for lx in (7, 52):
        c.rect(lx, 33, lx + 4, 44, dwd[1])
        c.vline(lx + 1, 33, 44, wod[3])
        c.vline(lx + 2, 33, 44, wod[2])
        c.hline(lx, lx + 4, 44, dwd[0])
    # Recessed under-altar shadow between legs (y=42..44, x=12..51)
    c.rect(12, 42, 51, 44, ink[0])
    c.hline(12, 51, 42, dwd[0])

    # Hanging Crimson Altar Cloth Front Apron (홍포 전면: x=10..53, y=33..41)
    c.rect(10, 33, 53, 41, mpl[2])
    # Vertical pleated cloth folds in crimson & deep maple shadow
    for fx in range(11, 53):
        if fx % 5 == 0:
            c.vline(fx, 33, 41, mpl[1])
        elif fx % 5 == 2:
            c.vline(fx, 33, 40, red[3])
        else:
            c.vline(fx, 33, 40, mpl[3])
    # Gold embroidered bottom fringe & tassels along y=40..41
    c.hline(10, 53, 40, cha[5])
    for tx in range(11, 53, 2):
        c.px(tx, 41, cha[6])
    # Central Gold Embroidered Lotus / Sinjang Medallion on Front Cloth (x=27..36, y=34..39)
    c.rect(27, 34, 36, 39, mpl[1])
    c.frame(27, 34, 36, 39, cha[5])
    c.rect(29, 35, 34, 38, red[2])
    c.hline(30, 33, 36, cha[7])
    c.hline(30, 33, 37, cha[6])
    c.px(29, 36, cha[5])
    c.px(34, 36, cha[5])

    # --- Sacred Offerings on the 3/4 Altar Top Plane ---
    # A) Left & Right Tall Brass Candlesticks (놋촛대: cx=13 & cx=50)
    for cx_c in (13, 50):
        # Shadow on cloth
        c.hline(cx_c - 2, cx_c + 2, 29, mpl[0])
        # Wide brass saucer foot (y=27..28)
        c.rect(cx_c - 2, 27, cx_c + 2, 28, cha[4])
        c.hline(cx_c - 1, cx_c + 1, 27, cha[6])
        # Turned brass stem + mid reflector dish (화반) + upper drip pan
        c.vline(cx_c, 20, 27, cha[5])
        c.vline(cx_c - 1, 21, 26, dwd[0])
        c.vline(cx_c + 1, 21, 26, cha[3])
        c.hline(cx_c - 2, cx_c + 2, 23, cha[6])  # brass reflector disc
        c.hline(cx_c - 2, cx_c + 2, 20, cha[6])  # top candle cup
        # Lit white/red ritual taper candle (y=15..19)
        c.rect(cx_c - 1, 15, cx_c + 1, 19, crm[5])
        c.vline(cx_c + 1, 15, 19, crm[3])
        c.px(cx_c, 16, red[3])  # melted red wax drip accent
        # Glowing teardrop candle flame (y=11..14)
        c.px(cx_c, 14, dwd[0])  # wick
        c.rect(cx_c - 1, 12, cx_c + 1, 13, aka[5])
        c.px(cx_c, 11, aka[6])
        c.px(cx_c, 12, aka[7])
        c.px(cx_c, 13, yel[5])

    # B) Left-Center & Right-Center Brass/Porcelain Rice Bowls (신당 백미 쌀그릇: cx=21 & cx=42)
    for bx in (21, 42):
        # Bowl contact shadow
        c.hline(bx - 3, bx + 3, 30, mpl[0])
        # Brass offering bowl body (y=26..29)
        c.rect(bx - 3, 26, bx + 3, 29, dwd[0])
        c.rect(bx - 2, 27, bx + 2, 29, cha[4])
        c.hline(bx - 2, bx + 1, 27, cha[6])
        c.px(bx + 2, 28, cha[2])
        # Conical heaped mound of pure white uncooked rice (y=23..26)
        c.rect(bx - 2, 25, bx + 2, 26, wht[5])
        c.hline(bx - 1, bx + 1, 24, wht[6])
        c.px(bx, 23, wht[6])
        c.px(bx + 2, 26, cwh[3])
        c.px(bx - 1, 25, cwh[4])
        # Rolled yellow talisman / brass ring spoon planted upright in rice mound!
        if bx < 32:
            c.vline(bx, 20, 23, yel[5])
            c.px(bx + 1, 21, red[3])
        else:
            c.vline(bx, 20, 23, cha[6])
            c.px(bx, 19, cha[7])

    # C) Central Brass Three-Legged Incense Censer (향로: x=28..35, y=23..30) & Offering Plate
    c.hline(28, 35, 30, mpl[0])
    c.rect(28, 25, 35, 29, dwd[0])
    c.rect(29, 26, 34, 28, cha[4])
    c.hline(29, 33, 26, cha[6])
    c.px(28, 26, cha[5])  # left ear handle
    c.px(35, 26, cha[3])  # right ear handle
    c.px(29, 29, cha[5])  # tripod legs
    c.px(34, 29, cha[3])
    # Ash bed & 3 glowing red incense sticks in center
    c.hline(29, 34, 25, crm[3])
    for ix in (30, 32, 33):
        c.vline(ix, 22, 24, brk[3])
        c.px(ix, 21, aka[6])
    # Thin curling pale incense smoke wisps rising in front of lower taenghwa
    c.px(31, 19, cwh[3])
    c.px(32, 18, cwh[4])
    c.px(31, 16, cwh[3])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w01-shm-flag — 32x48px (2x3, Class A)
# 오방기(청·적·황·백·흑) 꽂힌 굿판 기둥 — Bundle of five traditional colored
# Korean shaman ritual flags planted in a rice-filled jar.
# ---------------------------------------------------------------------------
def make_shm_flag() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    blu = R["blue"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # Ground contact shadow + woven straw ring pad (짚 또아리) beneath jar
    c.ellipse(15.5, 44.2, 10.5, 2.5, ink[0])
    c.ellipse(15.5, 43.2, 8.2, 2.0, dwd[0])
    c.ellipse(15.5, 43.0, 7.2, 1.4, yel[2])
    c.hline(10, 20, 43, yel[3])

    # --- Five Fanning Bamboo Flagpoles (오방신장기 대나무 깃대, drawn before front jar rim) ---
    # 1) Far-left pole + Blue Obanggi Flag (청기 - East/Blue)
    c.line(12, 28, 6, 8, dwd[0])
    c.line(13, 28, 7, 8, yel[3])
    # Blue flag banner hanging from upper-left pole (x=2..10, y=9..23)
    for fy in range(9, 24):
        x_right = 7 + (fy - 9) // 3
        x_left = 2 + (1 if fy > 19 else 0)
        if fy in (22, 23) and (fy % 2 == 1):
            x_left += 1
        c.hline(x_left, x_right, fy, ink[0])
        if x_right - x_left >= 2:
            c.hline(x_left + 1, x_right - 1, fy, blu[3] if fy < 16 else blu[2])
            c.px(x_left + 1, fy, blu[4])
    c.hline(2, 7, 9, ink[0])
    c.px(5, 7, cha[6])  # brass pole tip

    # 5) Far-right pole + Black Obanggi Flag (흑기 - North/Charcoal-Black with silver-ash sheen)
    c.line(19, 28, 25, 8, dwd[0])
    c.line(18, 28, 24, 8, yel[3])
    for fy in range(9, 24):
        x_left = 23 - (fy - 9) // 4
        x_right = 29 - (1 if fy > 20 else 0)
        c.hline(x_left, x_right, fy, ink[0])
        if x_right - x_left >= 2:
            c.hline(x_left + 1, x_right - 1, fy, kur[2] if fy < 17 else kur[1])
            c.px(x_left + 1, fy, kur[4])  # crisp moonlit cloth ridge so black flag pops!
            c.px(x_right - 1, fy, kur[3])
    c.hline(24, 29, 9, ink[0])
    c.px(25, 7, cha[6])

    # 2) Mid-left pole + Red Obanggi Flag (적기 - South/Crimson)
    c.line(14, 28, 10, 4, dwd[0])
    c.line(15, 28, 11, 4, ced[5])
    for fy in range(5, 21):
        x_left = 6 + (1 if fy > 17 else 0)
        x_right = 11 + (fy - 5) // 4
        c.hline(x_left, x_right, fy, dwd[0])
        if x_right - x_left >= 2:
            c.hline(x_left + 1, x_right - 1, fy, red[3] if fy < 13 else mpl[3])
            c.px(x_left + 1, fy, red[4])
            if fy in (9, 11, 13) and x_left + 2 < x_right:
                c.px(x_left + 2, fy, cha[6])  # gold talisman dot motif
    c.hline(6, 11, 5, dwd[0])
    c.px(10, 3, cha[7])

    # 4) Mid-right pole + White Obanggi Flag (백기 - West/Pure White)
    c.line(17, 28, 21, 4, dwd[0])
    c.line(16, 28, 20, 4, ced[4])
    for fy in range(5, 21):
        x_left = 19 - (fy - 5) // 5
        x_right = 25 - (1 if fy > 17 else 0)
        c.hline(x_left, x_right, fy, ink[0])
        if x_right - x_left >= 2:
            c.hline(x_left + 1, x_right - 1, fy, wht[5] if fy < 13 else cwh[3])
            c.px(x_left + 1, fy, wht[6])
            c.px(x_right - 1, fy, cwh[2])
    c.hline(20, 25, 5, ink[0])
    c.px(21, 3, cha[6])

    # 3) Center Foreground Tallest Pole + Yellow Obanggi Flag (황기 - Center/Golden Yellow)
    c.vline(15, 2, 28, dwd[0])
    c.vline(16, 2, 28, yel[4])
    # Brass trident & bell finial at apex (y=1..3)
    c.px(15, 1, cha[7])
    c.hline(14, 17, 2, cha[6])
    c.px(14, 3, aka[6])
    c.px(17, 3, cha[5])
    # Prominent Yellow central flag banner draping down (x=12..19, y=5..22)
    for fy in range(5, 23):
        xl = 12 + (1 if fy > 19 else 0)
        xr = 19 - (1 if fy > 20 else 0)
        c.hline(xl, xr, fy, dwd[0])
        c.hline(xl + 1, xr - 1, fy, cha[6] if fy < 14 else cha[5])
        c.px(xl + 1, fy, cha[7])
        c.px(xl + 2, fy, yel[5] if fy < 12 else cha[6])
    c.hline(12, 19, 5, dwd[0])
    # Cinnabar red ritual character stroke on the yellow center flag
    for cy_s in (8, 10, 12, 14):
        c.hline(15, 16, cy_s, mpl[3])
    c.px(15, 9, red[3])
    c.px(16, 11, red[3])
    c.px(15, 13, red[3])

    # --- Lower 3/4 Rice-Filled Ritual Onggi Jar (신장 쌀단지: x=8..23, y=26..43) ---
    # Rounded Onggi Earthenware Belly (y=29..43)
    for y in range(29, 44):
        t = (y - 29) / 14.0
        half_w = int(round(5.5 + 2.3 * math.sin(t * math.pi * 0.88)))
        if y >= 42:
            half_w = 5
        xl = 15 - half_w
        xr = 16 + half_w
        c.px(xl, y, dwd[0])
        c.px(xr, y, dwd[0])
        for x in range(xl + 1, xr):
            rel = (x - xl) / max(1, xr - xl)
            if rel < 0.22:
                col = cha[3]
            elif rel < 0.42:
                col = cha[4] if y < 38 else cha[3]  # warm glazed shoulder highlight
            elif rel < 0.68:
                col = cha[2]
            elif rel < 0.86:
                col = cha[1]
            else:
                col = cha[0]
            c.px(x, y, col)
    c.hline(10, 21, 43, dwd[0])
    # Specular glaze glint on upper-left belly
    c.vline(11, 32, 35, cha[5])
    c.px(12, 31, cha[6])

    # Sacred Red Cloth Band & Twisted Straw Geumjul tied around jar neck/shoulder (y=32..34)
    c.hline(9, 22, 32, mpl[3])
    c.hline(10, 21, 32, red[3])
    c.hline(9, 22, 33, dwd[0])
    for gx in range(10, 22):
        c.px(gx, 33, yel[4] if gx % 2 == 0 else cha[5])
    # Hanging knotted red ribbon tails on front of jar
    c.vline(14, 34, 39, red[3])
    c.vline(17, 34, 38, mpl[3])
    # Small diamond yellow talisman pasted below knot
    c.rect(15, 36, 16, 38, cha[7])
    c.px(15, 37, red[3])

    # 3/4 Elliptical Jar Mouth Rim & Overflowing White Rice Mound (y=25..30, x=9..22)
    c.ellipse(15.5, 28.5, 6.6, 2.4, dwd[0])
    c.ellipse(15.5, 28.5, 5.6, 1.6, cha[3])
    # Brimming white rice grains tightly packing the 5 bamboo poles
    c.ellipse(15.5, 27.6, 5.0, 1.7, cwh[3])
    c.ellipse(15.2, 27.2, 4.2, 1.3, wht[5])
    c.hline(12, 18, 26, wht[6])
    c.px(14, 25, wht[6])
    c.px(16, 25, wht[5])
    # Re-stamp pole bases piercing cleanly into the white rice mound
    for px_b, pcol in ((12, yel[3]), (14, ced[5]), (16, yel[4]), (18, ced[4]), (20, yel[3])):
        c.px(px_b, 26, pcol)
        c.px(px_b, 27, dwd[1])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w01-shm-drum — 48x32px (3x2, Class A)
# 굿판 장구·징·방울 놓인 퇴마 연주대 — Low wooden table holding a Korean janggu
# hourglass drum, brass gong, and shaman bells.
# ---------------------------------------------------------------------------
def make_shm_drum() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    blu = R["blue"]
    tel = R["teal"]
    wht = R["white"]
    crm = R["cream"]

    # Ground contact shadow under the 4 table legs & full table span
    c.ellipse(23.5, 28.2, 21.5, 2.3, ink[0])
    c.hline(4, 43, 29, kur[0])

    # --- Low 3/4 Wooden Exorcism Performance Table (굿판 연주대: x=3..44, y=12..29) ---
    # 3/4 Top Plane (x=3..44, y=12..21)
    c.rect(3, 12, 44, 22, dwd[0])
    c.rect(4, 13, 43, 21, flw[2])
    c.hline(4, 43, 13, flw[4])  # top-back bevel catchlight
    c.vline(4, 13, 21, flw[4])  # left bevel catchlight
    # Subtle wood plank seam + crimson woven ritual mat runner across center
    c.hline(5, 42, 17, flw[1])
    c.rect(6, 14, 41, 20, mpl[2])
    c.frame(6, 14, 41, 20, cha[4])
    c.hline(4, 43, 21, flw[3])  # front wooden lip

    # Front Vertical Apron & 4 Carved Block Legs (y=22..29)
    c.rect(4, 22, 43, 24, dwd[0])
    c.hline(5, 42, 23, wod[2])
    # Brass corner studs on front apron
    for sx in (6, 23, 24, 41):
        c.px(sx, 23, cha[5])
    # Front-left & Front-right carved legs (x=4..8, x=39..43, y=24..29)
    for lx in (4, 39):
        c.rect(lx, 24, lx + 4, 29, dwd[0])
        c.rect(lx + 1, 24, lx + 3, 28, wod[2])
        c.vline(lx + 1, 24, 28, flw[3])
    # Back-left & Back-right recessed inner legs peeking slightly behind (x=9..11, x=36..38)
    for blx in (9, 36):
        c.rect(blx, 25, blx + 2, 27, dwd[0])
        c.px(blx + 1, 25, dwd[2])

    # --- 1) Korean Janggu Hourglass Drum (장구: x=5..24, y=4..19) on Left-Center ---
    # Shadow of drum on table runner
    c.rect(7, 17, 23, 19, mpl[0])

    # Red-lacquered Hourglass Wooden Body (장구통: x=9..20, y=6..17)
    # Left bowl (궁편 울림통: x=9..13), narrow waist (x=14..15, y=9..14), right bowl (채편: x=16..20)
    for x in range(9, 21):
        dist = abs(x - 14.5)  # 0.5 at waist, 5.5 at outer rims
        half_h = int(round(2.4 + (dist / 5.5) * 3.1))
        y_top = 11 - half_h
        y_bot = 12 + half_h
        c.px(x, y_top, dwd[0])
        c.px(x, y_bot, dwd[0])
        for y in range(y_top + 1, y_bot):
            ry = (y - y_top) / max(1, y_bot - y_top)
            if ry < 0.28:
                col = red[3]
            elif ry < 0.55:
                col = mpl[4]
            elif ry < 0.80:
                col = mpl[2]
            else:
                col = mpl[1]
            c.px(x, y, col)
    # Brass waist ring (장구 조임테) at x=14..15
    c.vline(14, 9, 14, cha[5])
    c.vline(15, 9, 14, cha[3])

    # Right Leather Drumhead (채편 가죽: cx=21.2, cy=11.5, rx=2.6, ry=6.2)
    c.ellipse(21.2, 11.5, 2.8, 6.4, dwd[0])
    c.ellipse(21.2, 11.5, 2.0, 5.4, crm[4])
    c.vline(21, 7, 15, crm[6])
    c.vline(22, 8, 14, crm[5])

    # Left Leather Drumhead (궁편 가죽 — angled 3/4 face visible! cx=7.8, cy=11.5, rx=3.0, ry=6.4)
    c.ellipse(7.8, 11.5, 3.1, 6.5, dwd[0])
    c.ellipse(7.8, 11.5, 2.2, 5.5, crm[5])
    c.ellipse(7.6, 11.5, 1.3, 3.8, wht[6])
    c.px(7, 11, crm[3])  # center strike mark

    # V-Shaped Tension Cords (장구 줄) & Red Leather Sliders (축수/부전) across body
    for vx in range(10, 20, 3):
        c.line(vx, 7, vx + 2, 15, crm[5])
        c.line(vx + 2, 7, vx, 15, yel[4])
        c.rect(vx + 1, 10, vx + 1, 12, red[4])  # sliding leather tensioner

    # Janggu Drumsticks resting in front (궁글채 round mallet + 열채 thin bamboo whip: y=19..20)
    c.hline(8, 19, 19, ced[5])
    c.rect(7, 18, 8, 20, crm[6])  # round white padded mallet head
    c.hline(12, 23, 20, yel[4])  # thin bamboo yeolchae stick

    # --- 2) Suspended Brass Gong in Carved Stand (징과 징걸이: x=26..37, y=2..19) ---
    # Carved darkwood miniature gong stand posts & top dragon-arch crossbar
    c.rect(25, 17, 28, 19, dwd[0])  # left stand foot
    c.px(26, 18, wod[3])
    c.rect(35, 17, 38, 19, dwd[0])  # right stand foot
    c.px(36, 18, wod[3])
    c.vline(26, 3, 18, dwd[0])
    c.vline(27, 4, 17, wod[3])
    c.vline(36, 3, 18, dwd[0])
    c.vline(37, 4, 17, dwd[1])
    # Top crossbar (y=2..4, x=25..38)
    c.rect(25, 2, 38, 4, dwd[0])
    c.hline(26, 37, 2, flw[4])
    c.hline(26, 37, 3, wod[3])
    # Red suspension cords holding gong
    c.px(29, 5, red[3])
    c.px(34, 5, red[3])

    # Circular Hammered Brass Gong Disc (징: cx=31.5, cy=11.2, rx=4.3, ry=5.2)
    c.ellipse(31.5, 11.2, 4.5, 5.4, dwd[0])
    c.ellipse(31.5, 11.2, 3.6, 4.5, cha[5])
    c.ellipse(31.0, 10.6, 2.8, 3.5, cha[6])
    # Specular metallic crescent on upper-left rim + dark bronze shadow on bottom-right
    c.px(29, 8, aka[7])
    c.px(30, 7, cha[7])
    c.px(29, 9, cha[7])
    c.px(33, 14, cha[3])
    c.px(34, 13, cha[3])
    # Hammered bullseye boss in center
    c.rect(31, 10, 32, 12, cha[4])
    c.px(31, 10, aka[6])
    # Cloth-wrapped Gong Mallet (징채) resting beneath gong (x=28..35, y=18..19)
    c.hline(30, 35, 19, wod[4])
    c.rect(28, 17, 30, 19, red[3])
    c.px(29, 18, red[4])

    # --- 3) Shaman Seven-Bell Rattle & Obang Ribbons (무당 칠성방울: x=38..43, y=12..20) ---
    # Five-color ribbon tails trailing over front-right corner of table
    c.vline(39, 17, 22, red[3])
    c.vline(40, 18, 23, blu[3])
    c.vline(41, 17, 22, cha[6])
    c.px(42, 19, tel[4])
    # Brass handle
    c.line(39, 17, 40, 15, cha[4])
    # Cluster of gleaming round brass bells (방울 송이: x=38..43, y=12..16)
    for bx_b, by_b in ((39, 13), (41, 12), (42, 14), (40, 15)):
        c.rect(bx_b - 1, by_b - 1, bx_b + 1, by_b + 1, dwd[0])
        c.px(bx_b, by_b, cha[6])
        c.px(bx_b - 1, by_b - 1, cha[7])
        c.px(bx_b + 1, by_b + 1, dwd[0])  # bell rattle slit

    return c


# ---------------------------------------------------------------------------
# 4. oz-w01-shm-tali — 48x32px (3x2, Class A)
# 노란 부적·붉은 경면주사 퇴마 작성 책상 — Cluttered wooden desk covered with
# hand-painted red-on-yellow Korean talismans and brushes.
# ---------------------------------------------------------------------------
def make_shm_tali() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    til = R["tile"]
    cwh = R["coolwhite"]
    wht = R["white"]

    # Ground contact shadow + stray fallen yellow talisman on floor in front
    c.ellipse(23.5, 28.0, 21.5, 2.4, ink[0])
    c.hline(4, 43, 29, kur[0])

    # --- Traditional Korean Scholar/Exorcist Writing Desk (서안 / 부적 책상: x=2..45, y=8..29) ---
    # Upturned scroll wing ends (말코) at x=2..3 and x=44..45, y=7..19
    c.rect(2, 7, 4, 19, dwd[0])
    c.vline(3, 8, 18, flw[4])
    c.rect(43, 7, 45, 19, dwd[0])
    c.vline(44, 8, 18, flw[2])

    # Main 3/4 Rectangular Hardwood Tabletop (x=4..43, y=8..20)
    c.rect(4, 8, 43, 20, dwd[0])
    c.rect(5, 9, 42, 19, wod[2])
    c.hline(5, 42, 9, flw[3])  # top-back lit wood rim
    # Subtle dark hardwood grain lines across desk
    for gy in (11, 14, 17):
        c.hline(6, 41, gy, wod[1] if gy != 14 else dwd[2])
    c.hline(4, 43, 20, flw[3])  # crisp 3/4 front lip highlight
    c.hline(4, 43, 21, dwd[0])

    # Front Vertical Drawer Box & Side Trestle Legs (y=22..29)
    # Left & right side trestle legs (x=4..7, x=40..43)
    for lx in (4, 40):
        c.rect(lx, 21, lx + 3, 29, dwd[0])
        c.vline(lx + 1, 22, 28, wod[3])
        c.vline(lx + 2, 22, 28, wod[1])
    # Two front drawers under tabletop (x=8..23 and x=24..39, y=22..26)
    c.rect(8, 22, 39, 26, dwd[0])
    c.rect(9, 22, 22, 25, wod[2])
    c.rect(25, 22, 38, 25, wod[2])
    c.hline(9, 22, 25, dwd[2])
    c.hline(25, 38, 25, dwd[2])
    # Brass drawer ring pulls
    c.rect(15, 23, 16, 24, cha[6])
    c.rect(31, 23, 32, 24, cha[6])
    # Under-desk recessed gap shadow (y=27..28, x=8..39)
    c.rect(8, 27, 39, 28, ink[0])

    # --- Cluttered Exorcism Talisman Props on Desk Top Plane ---
    # 1) Left: Neat Stack of Blank Yellow Mulberry Talisman Papers (괴황지 묶음: x=6..13, y=9..15)
    c.rect(6, 9, 13, 15, dwd[0])
    c.rect(7, 9, 12, 13, cha[7])  # bright yellow top sheet
    c.hline(7, 12, 10, yel[5])
    c.hline(7, 12, 14, cha[5])  # paper stack front thickness edge
    # Brass bar paperweight holding the stack down
    c.hline(8, 11, 11, cha[4])
    c.px(9, 11, aka[7])

    # 2) Skewed Finished Talisman Slip on Lower-Left + Overhanging Talisman Draping Over Front Edge!
    c.rect(9, 15, 14, 19, dwd[0])
    c.rect(10, 16, 13, 18, cha[6])
    c.px(11, 17, mpl[3])
    c.px(12, 16, red[3])
    # Finished talisman strip hanging vertically off the front desk lip (x=13..16, y=19..24)
    c.rect(13, 19, 16, 24, dwd[0])
    c.rect(14, 19, 15, 23, cha[6])
    c.px(14, 20, red[3])
    c.px(15, 22, mpl[3])

    # 3) Center: Large Active Exorcism Talisman Sheet Being Painted (대형 퇴마 부적: x=16..29, y=9..19)
    c.rect(16, 9, 29, 19, dwd[0])
    c.rect(17, 10, 28, 18, cha[7])
    # Golden-yellow hanji paper shading
    c.rect(18, 10, 27, 17, yel[5])
    c.vline(17, 10, 18, cha[6])
    c.hline(17, 28, 18, cha[6])
    # Intricate Crimson Cinnabar (경면주사) Seal Circle + Lightning Talisman Characters!
    # Upper vermilion seal header (뇌신/벽사 인장)
    c.rect(21, 10, 24, 11, red[3])
    # Circular cinnabar Bagua/wheel sigil + vertical esoteric strokes
    c.frame(19, 12, 26, 16, mpl[3])
    c.px(19, 12, yel[5])
    c.px(26, 12, yel[5])
    c.px(19, 16, yel[5])
    c.px(26, 16, yel[5])
    c.hline(21, 24, 14, red[3])
    c.vline(22, 12, 17, mpl[4])
    c.px(20, 17, red[3])
    c.px(25, 17, red[3])
    c.px(18, 11, mpl[3])
    c.px(27, 11, mpl[3])

    # Second small talisman slip overhanging front-right edge (x=28..31, y=19..23)
    c.rect(28, 19, 31, 23, dwd[0])
    c.rect(29, 19, 30, 22, cha[7])
    c.px(29, 20, mpl[4])
    c.px(30, 21, red[3])

    # 4) Upper-Center/Right: Small Dish of Raw Vermilion Cinnabar Powder (경면주사 접시: x=26..30, y=6..9)
    c.ellipse(28.0, 8.0, 2.5, 1.6, dwd[0])
    c.ellipse(28.0, 7.8, 1.7, 1.0, cwh[4])
    c.hline(27, 29, 8, red[3])
    c.px(28, 7, red[4])

    # 5) Right-Center: Dark Stone Inkstone Filled with Red Cinnabar Ink (붉은 벼루: x=31..36, y=9..15)
    c.rect(31, 9, 36, 15, kur[0])
    c.rect(32, 10, 35, 14, stn[1])
    c.hline(32, 35, 10, stn[3])
    # Glowing pool of ground red cinnabar ink inside inkwell!
    c.rect(32, 11, 35, 13, mpl[3])
    c.px(33, 11, red[4])
    c.px(34, 12, red[3])

    # Tiny white porcelain water dropper (연적) at (33..35, 6..8)
    c.rect(32, 6, 35, 8, ink[0])
    c.rect(33, 7, 34, 7, wht[6])
    c.px(33, 6, til[4])

    # Active Calligraphy Brush resting horizontally across brush rest (x=30..39, y=17..18)
    c.rect(34, 16, 35, 18, stn[2])  # ceramic brush rest
    c.hline(31, 39, 17, ced[4])  # bamboo shaft
    c.hline(30, 31, 17, red[3])  # cinnabar-soaked brush bristle tip!
    c.px(29, 17, red[4])

    # 6) Far-Right: Glazed Blue-Celadon Brush Pot (필통) with Upright Brushes & Rolled Talisman (x=37..42, y=3..15)
    c.rect(37, 8, 42, 15, ink[0])
    c.rect(38, 9, 41, 14, til[2])
    c.vline(38, 9, 14, til[4])
    c.hline(38, 41, 9, til[5])
    # Upright brushes & yellow rolled scroll sticking out top of brush pot (y=3..8)
    c.vline(38, 4, 8, ced[5])
    c.px(38, 3, wht[5])  # white goat-hair brush tip
    c.vline(40, 3, 8, wod[4])
    c.px(40, 2, red[3])  # red-stained cinnabar brush tip
    c.rect(41, 5, 42, 8, cha[7])  # rolled yellow talisman scroll

    return c


# ---------------------------------------------------------------------------
# 5. oz-w01-shm-jar — 32x32px (2x2, Class A)
# 소금·팥·쑥 담은 액막이 옹기 항아리 — Dark glazed Korean onggi earthenware
# crocks brimming with coarse salt and red beans.
# ---------------------------------------------------------------------------
def make_shm_jar() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    sol = R["soil"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    brk = R["brick"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    mos = R["moss"]
    mid = R["midori"]
    fol = R["foliage"]

    # Ground contact shadow + spilled grains of white salt & red beans around base
    c.ellipse(15.5, 27.5, 13.8, 2.8, ink[0])
    c.ellipse(19.0, 28.5, 10.0, 2.0, kur[0])
    # Scattered coarse salt specks & red beans on ground
    for sx, sy in ((3, 28), (5, 30), (14, 30), (16, 29)):
        c.px(sx, sy, wht[5])
    for bx, by in ((25, 30), (28, 29), (22, 30)):
        c.px(bx, by, mpl[4])

    # --- 1) Back-Left Tall Onggi Jar Brimming with Coarse White Salt (소금 옹기 항아리: x=3..19, y=3..26) ---
    # Rounded glazed Korean Onggi belly (y=8..25)
    for y in range(8, 26):
        t = (y - 8) / 17.0
        hw = int(round(5.8 + 2.4 * math.sin(t * math.pi * 0.85)))
        if y >= 24:
            hw = 5
        xl = 11 - hw
        xr = 11 + hw
        c.px(xl, y, dwd[0])
        c.px(xr, y, dwd[0])
        for x in range(xl + 1, xr):
            rel = (x - xl) / max(1, xr - xl)
            if rel < 0.20:
                col = cha[3]
            elif rel < 0.42:
                col = cha[4] if y < 18 else cha[3]
            elif rel < 0.70:
                col = cha[2]
            elif rel < 0.86:
                col = cha[1]
            else:
                col = dwd[1]
            c.px(x, y, col)
    c.hline(6, 16, 25, dwd[0])
    # Hand-wiped Onggi ash-glaze specular curve & wavy motif (집선문) on upper belly
    c.vline(6, 12, 16, cha[5])
    c.px(7, 11, cha[6])
    for wx in range(6, 16):
        wy = 13 + (wx % 2)
        c.px(wx, wy, cha[4] if wx < 11 else cha[1])

    # Diamond Yellow Talisman (액막이 부적 ◇) pasted onto front of salt jar (x=8..13, y=15..20)
    for dy in range(-2, 3):
        span = 2 - abs(dy)
        c.hline(10 - span - 1, 10 + span + 1, 17 + dy, dwd[0])
    for dy in range(-2, 3):
        span = 2 - abs(dy)
        c.hline(10 - span, 10 + span, 17 + dy, cha[7] if dy <= 0 else cha[6])
    c.px(10, 17, mpl[4])
    c.px(10, 16, red[3])
    c.px(10, 18, red[3])

    # Rolled Onggi Neck Rim (전: cx=11, cy=8, rx=6.5, ry=2.2) + Conical Heap of Coarse White Salt!
    c.ellipse(11.0, 8.2, 6.6, 2.3, dwd[0])
    c.ellipse(11.0, 8.2, 5.6, 1.5, cha[3])
    # Overflowing crystalline white salt mound (y=3..8, x=6..16)
    for sy in range(3, 9):
        span = int(round(1.2 + (sy - 3) * 0.9))
        xl, xr = 11 - span, 11 + span
        for sx in range(xl, xr + 1):
            if sx == xl or sy == 3:
                col = wht[6]
            elif sx < 11:
                col = wht[6] if (sx + sy) % 2 == 0 else wht[5]
            elif sx == 11:
                col = wht[5]
            else:
                col = cwh[4] if (sx + sy) % 2 == 0 else cwh[3]
            c.px(sx, sy, col)
    # Crisp dark outline only along top/sides of salt cone so it silhouettes cleanly
    for sx in range(6, 17):
        for sy in range(2, 8):
            if c.get_alpha(sx, sy) == 0 and c.get_alpha(sx, sy + 1) == 255 and sy < 7:
                c.px(sx, sy, cwh[1])

    # --- 2) Front-Right Medium Onggi Crock Brimming with Red Adzuki Beans (붉은 팥 단지: x=14..29, y=10..28) ---
    for y in range(13, 28):
        t = (y - 13) / 14.0
        hw = int(round(5.4 + 2.3 * math.sin(t * math.pi * 0.88)))
        if y >= 27:
            hw = 5
        xl = 22 - hw
        xr = 22 + hw
        c.px(xl, y, dwd[0])
        c.px(xr, y, dwd[0])
        for x in range(xl + 1, xr):
            rel = (x - xl) / max(1, xr - xl)
            if rel < 0.22:
                col = cha[3]
            elif rel < 0.44:
                col = cha[4]
            elif rel < 0.72:
                col = cha[2]
            else:
                col = cha[0]
            c.px(x, y, col)
    c.hline(17, 27, 28, dwd[0])
    c.vline(17, 17, 21, cha[5])
    # Twisted straw taboo cord (금줄) tied around neck of red-bean jar (y=16)
    for gx in range(16, 29):
        if c.get_alpha(gx, 16) == 255 and gx not in (16, 28):
            c.px(gx, 16, yel[4] if gx % 2 == 0 else cha[6])

    # Rolled rim + Mound of Dark Crimson Red Adzuki Beans (팥/적두: y=10..15, x=16..28)
    c.ellipse(22.0, 13.5, 6.4, 2.3, dwd[0])
    c.ellipse(22.0, 13.5, 5.4, 1.5, cha[2])
    # Granular red bean heap with tiny pale hilum (팥 눈) dots!
    for by in range(10, 15):
        span = int(round(1.6 + (by - 10) * 0.85))
        if by == 14:
            span = 4
        for bx in range(22 - span, 22 + span + 1):
            h_val = (bx * 31 + by * 17) % 7
            if h_val == 0 and by >= 11:
                col = brk[6]  # tiny pale adzuki bean eye speck!
            elif bx < 22:
                col = red[3] if h_val % 2 == 0 else mpl[4]
            else:
                col = mpl[3] if h_val % 2 == 0 else mpl[2]
            c.px(bx, by, col)
    # Dark outer rim outline above bean heap
    for bx in range(17, 28):
        for by in range(9, 13):
            if c.get_alpha(bx, by) == 0 and c.get_alpha(bx, by + 1) == 255:
                c.px(bx, by, dwd[0])

    # --- 3) Front-Left Small Rough Clay Bowl Brimming with Dried Mugwort Bundles (쑥 단지: x=2..14, y=18..29) ---
    # Mugwort leafy stalks (애기똥풀/사자발쑥 묶음) jutting upward-left out of the bowl (y=15..23)
    mugwort_sprigs = [
        (4, 17, 8, 22, mid[5]),
        (3, 19, 7, 23, mos[4]),
        (6, 16, 9, 22, fol[4]),
        (8, 16, 9, 22, mid[4]),
        (10, 17, 9, 22, mos[3]),
        (12, 18, 10, 22, fol[3]),
    ]
    for x0, y0, x1, y1, mcol in mugwort_sprigs:
        c.line(x0, y0, x1, y1, ink[0])
        c.line(x0, y0 + 1, x1, y1, mcol)
        c.px(x0, y0, mid[6] if x0 < 8 else mos[4])
    # Red thread binding the mugwort bundle at neck (x=6..10, y=21)
    c.hline(6, 10, 21, red[3])
    c.px(7, 21, red[4])

    # Squat terracotta/un-glazed clay bowl body (x=3..13, y=22..29)
    c.ellipse(8.0, 22.8, 5.2, 1.8, dwd[0])
    for y in range(23, 29):
        hw = 5 if y < 27 else (4 if y == 27 else 3)
        xl, xr = 8 - hw, 8 + hw
        c.px(xl, y, dwd[0])
        c.px(xr, y, dwd[0])
        for x in range(xl + 1, xr):
            if x < 7:
                c.px(x, y, sol[4])
            elif x < 10:
                c.px(x, y, wod[3])
            else:
                c.px(x, y, sol[1])
    c.hline(5, 11, 29, dwd[0])
    # Rim & mugwort shadow tuck inside bowl mouth
    c.hline(5, 11, 22, mos[2])
    c.hline(5, 11, 23, sol[3])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w01-shm-tree — 64x64px (4x4, Class B)
# 오색 천 감긴 당산나무·서낭당 돌무더기 — Ancient village guardian tree with
# layered dark foliage wrapped in colored prayer ribbons atop stacked stones.
# CRITICAL: Organic multi-lobed dark foliage clusters + gnarled trunk & prayer cloths,
# NEVER a smooth oval!
# ---------------------------------------------------------------------------
def make_shm_tree() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    blu = R["blue"]
    tel = R["teal"]
    wht = R["white"]
    cwh = R["coolwhite"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]

    # Ground contact shadow spanning full stacked stone cairn & tree base
    c.ellipse(32.5, 58.5, 27.5, 4.2, ink[0])
    c.ellipse(44.0, 59.0, 14.5, 3.2, kur[0])

    def draw_cobble(cx_s: int, cy_s: int, rw: int, rh: int, mossy: bool = False) -> None:
        c.ellipse(cx_s, cy_s, rw + 0.8, rh + 0.8, ink[0])
        for yy in range(cy_s - rh, cy_s + rh + 1):
            for xx in range(cx_s - rw, cx_s + rw + 1):
                dx = (xx - cx_s) / max(rw, 0.8)
                dy = (yy - cy_s) / max(rh, 0.8)
                if dx * dx + dy * dy <= 1.0:
                    if mossy and dy < -0.15 and dx < 0.35:
                        col = mos[3] if dx < -0.2 else mos[2]
                    elif dx + dy < -0.45:
                        col = stn[4]
                    elif dx + dy < 0.15:
                        col = stn[3] if (xx + yy) % 3 != 0 else flg[2]
                    elif dx + dy < 0.65:
                        col = stn[2]
                    else:
                        col = stn[1]
                    c.px(xx, yy, col)

    # --- 1) 서낭당 돌무더기 (Stacked Stone Cairn Base: back layer stones first) ---
    back_stones = [
        (13, 51, 4, 2, True), (19, 49, 4, 2, False), (25, 48, 5, 2, True),
        (37, 47, 5, 2, True), (43, 46, 4, 2, False), (49, 48, 4, 2, True),
        (45, 43, 3, 2, True), (41, 44, 3, 2, False), (53, 51, 4, 2, False),
        (10, 54, 4, 2, True), (16, 53, 5, 2, False), (40, 50, 5, 3, False),
        (47, 51, 5, 3, True), (52, 54, 5, 2, False),
    ]
    for sx, sy, srw, srh, smos in back_stones:
        draw_cobble(sx, sy, srw, srh, smos)

    # --- 2) Gnarled Ancient Tree Trunk, Roots & Spreading Primary Boughs ---
    # Deep shadow core of trunk & limbs
    # Main trunk (x=22..38, y=24..53)
    for y in range(25, 53):
        lean = int(round(math.sin((y - 25) * 0.22) * 1.2))
        spread = max(0, (y - 43) // 2)
        xl = 23 + lean - spread
        xr = 37 + lean + spread
        c.hline(xl - 1, xr + 1, y, dwd[0])
        for x in range(xl, xr + 1):
            rel = (x - xl) / max(1, xr - xl)
            furrow = ((x * 3 + y // 2) % 5 == 0)
            if rel < 0.18:
                col = wod[4]
            elif rel < 0.38:
                col = ced[4] if not furrow else wod[2]
            elif rel < 0.62:
                col = wod[3] if not furrow else dwd[2]
            elif rel < 0.82:
                col = wod[1] if not furrow else dwd[1]
            else:
                col = dwd[1]
            c.px(x, y, col)

    # Dark hollow tree knot (고목 옹이 구멍) on lower-center trunk (x=29..32, y=39..43)
    c.ellipse(30.5, 41.0, 2.2, 2.6, dwd[0])
    c.rect(30, 40, 31, 42, ink[0])
    c.px(29, 39, wod[4])

    # Spreading gnarled surface roots gripping over and between the cairn stones!
    root_paths = [
        [(23, 47), (18, 51), (13, 55), (10, 57)],
        [(26, 49), (22, 54), (19, 58)],
        [(30, 50), (29, 55), (27, 59)],
        [(34, 49), (36, 54), (39, 58)],
        [(37, 47), (42, 51), (46, 55)],
    ]
    for path in root_paths:
        for i in range(len(path) - 1):
            x0, y0 = path[i]
            x1, y1 = path[i + 1]
            c.line(x0 - 1, y0, x1 - 1, y1, dwd[0])
            c.line(x0 + 2, y0, x1 + 1, y1, dwd[0])
            c.line(x0, y0, x1, y1, wod[4])
            c.line(x0 + 1, y0, x1, y1 + 1, wod[2])

    # Front row of stacked Seonangdang stones nestled between/around roots!
    front_stones = [
        (9, 57, 4, 2, False), (15, 57, 4, 2, True), (23, 58, 4, 2, False),
        (33, 58, 4, 2, True), (43, 56, 5, 3, False), (50, 57, 5, 2, True),
        (55, 56, 3, 2, False), (38, 53, 4, 2, True), (46, 53, 4, 2, False),
        (44, 48, 4, 2, True),
    ]
    for sx, sy, srw, srh, smos in front_stones:
        draw_cobble(sx, sy, srw, srh, smos)

    # Small tucked white Soji prayer paper & burning red stub candle atop right stone cairn (x=45..50, y=41..47)
    c.rect(43, 46, 46, 48, cwh[4])  # white folded prayer paper wedged under stone
    c.px(44, 47, wht[6])
    c.rect(48, 43, 49, 46, red[3])  # small votive candle stub on cairn
    c.px(48, 41, aka[7])
    c.px(48, 42, yel[5])
    c.px(49, 42, aka[5])

    # Upper Diverging Gnarled Boughs (visible through canopy notches!)
    bough_limbs = [
        # Left sweeping heavy limb
        (25, 28, 17, 23, 3),
        (17, 23, 10, 22, 2),
        # Upper-left ascending limb
        (27, 26, 20, 15, 3),
        # Center-back gnarled fork
        (31, 25, 30, 13, 3),
        # Upper-right ascending limb
        (34, 26, 42, 15, 3),
        # Right sweeping heavy limb
        (36, 28, 46, 23, 3),
        (46, 23, 53, 23, 2),
    ]
    for x0, y0, x1, y1, th in bough_limbs:
        for off in range(-th, th + 1):
            col = dwd[0] if abs(off) == th else (wod[4] if off < 0 else (wod[2] if off == 0 else dwd[2]))
            c.line(x0 + off, y0, x1 + off, y1, col)

    # --- 3) Five-Color Prayer Cloths Wrapped Around Trunk (오색 천 & 금줄 감기: y=30..38) ---
    wrap_bands = [
        (30, yel[4], cha[6]),   # top twisted straw geumjul rope
        (31, red[3], mpl[3]),   # crimson silk band
        (32, red[4], red[2]),
        (33, blu[4], blu[2]),   # cobalt blue silk band
        (34, cha[7], cha[5]),   # golden yellow silk band
        (35, wht[6], cwh[3]),   # pure white silk band
        (36, tel[4], tel[2]),   # jade-green silk band
        (37, yel[4], cha[5]),   # bottom straw rope tie
    ]
    for wy, c_lit, c_shd in wrap_bands:
        c.px(22, wy, ink[0])
        c.px(39, wy, ink[0])
        for wx in range(23, 39):
            if wy in (30, 37):
                col = c_lit if wx % 2 == 0 else c_shd
            else:
                col = c_lit if wx < 31 else c_shd
            c.px(wx, wy, col)
    # Fluttering knotted ribbon tails hanging down front of trunk (y=37..47)
    ribbon_tails = [
        (25, 37, 45, red[3], mpl[2]),
        (27, 37, 43, cwh[5], cwh[3]),
        (33, 37, 46, cha[7], cha[5]),
        (35, 37, 44, blu[4], blu[2]),
        (37, 37, 42, tel[4], tel[2]),
    ]
    for rx_t, ry0, ry1, r_hi, r_lo in ribbon_tails:
        for ry in range(ry0, ry1 + 1):
            sway = 1 if (ry - ry0) > 5 else 0
            c.px(rx_t + sway - 1, ry, dwd[0])
            c.px(rx_t + sway, ry, r_hi if ry < ry0 + 5 else r_lo)
            if ry == ry0 + 3:
                c.px(rx_t + sway + 1, ry, r_lo)

    # --- 4) Hanging Prayer Ribbons Dangling from Left & Right Outer Boughs! ---
    bough_ribbons = [
        # Under left boughs
        (9, 25, 36, red[3], mpl[2]),
        (13, 24, 38, cha[7], cha[5]),
        (17, 25, 35, blu[4], blu[2]),
        (20, 24, 33, cwh[5], cwh[3]),
        # Under right boughs
        (43, 24, 34, tel[4], tel[2]),
        (46, 25, 39, red[3], mpl[2]),
        (50, 25, 37, cwh[5], cwh[3]),
        (54, 26, 35, cha[6], cha[4]),
    ]
    for bx_r, by0, by1, bhi, blo in bough_ribbons:
        for ry in range(by0, by1 + 1):
            sway = -1 if (ry - by0) >= 7 and bx_r < 32 else (1 if (ry - by0) >= 7 else 0)
            c.px(bx_r + sway, ry, bhi if ry < by0 + 5 else blo)
            c.px(bx_r + sway + (1 if bx_r < 32 else -1), ry, ink[0])

    # --- 5) CRITICAL: Multi-Lobed Layered Dark Foliage Clusters (NEVER a smooth oval!) ---
    # Helper that paints an irregular, jagged cluster of leaf-tuft sub-blobs so every lobe has
    # ragged pixel-art leaf silhouettes, deep underside shadow overhang, and top-left moonlight stippling.
    def paint_foliage_lobe(
        cx_l: int,
        cy_l: int,
        tufts: list[tuple[int, int, float, float]],
        bright_tier: int = 1,
    ) -> None:
        # Collect mask for this distinct bough lobe
        mask: set[tuple[int, int]] = set()
        min_y, max_y = 64, 0
        min_x, max_x = 64, 0
        for ox, oy, trx, try_ in tufts:
            tcx = cx_l + ox
            tcy = cy_l + oy
            for yy in range(max(1, int(tcy - try_ - 1)), min(62, int(tcy + try_ + 2))):
                for xx in range(max(1, int(tcx - trx - 1)), min(62, int(tcx + trx + 2))):
                    dx = (xx - tcx) / trx
                    dy = (yy - tcy) / try_
                    # Ragged leaf-tip perturbation along perimeter (creates crisp jagged leaf sprays!)
                    jag = 0.14 * math.sin(xx * 1.9 + yy * 1.3) + 0.09 * math.cos(xx * 2.7 - yy * 2.1)
                    if dx * dx + dy * dy <= 1.0 + jag:
                        mask.add((xx, yy))
                        if yy < min_y:
                            min_y = yy
                        if yy > max_y:
                            max_y = yy
                        if xx < min_x:
                            min_x = xx
                        if xx > max_x:
                            max_x = xx

        if not mask:
            return

        # 1px dark foliage/ink outline around THIS lobe (giving layered internal bough separation!)
        for xx, yy in list(mask):
            for nx, ny in ((xx - 1, yy), (xx + 1, yy), (xx, yy - 1), (xx, yy + 1)):
                if (nx, ny) not in mask and 0 <= nx < 64 and 0 <= ny < 64:
                    # Underside overhang uses darkest ink[0], upper rim uses deep nocturnal foliage[0]
                    c.px(nx, ny, ink[0] if ny >= cy_l else fol[0])

        span_x = max(1, max_x - min_x)
        span_y = max(1, max_y - min_y)
        for xx, yy in mask:
            nx_f = (xx - min_x) / span_x  # 0 left .. 1 right
            ny_f = (yy - min_y) / span_y  # 0 top  .. 1 bottom
            # Top-left directional moonlight score (0.0 brightest upper-left .. 1.0 deepest lower-right)
            shade = 0.62 * ny_f + 0.38 * nx_f
            # Pixel-art 2-3px leaf-clump texture modulation
            leaf_tex = ((xx // 2) * 7 + (yy // 2) * 13 + (xx + yy)) % 5
            if leaf_tex == 0:
                shade -= 0.13
            elif leaf_tex == 4:
                shade += 0.12

            if bright_tier == 0:
                # Deep background rear boughs
                if shade < 0.30:
                    col = fol[2]
                elif shade < 0.60:
                    col = fol[1]
                else:
                    col = fol[0]
            elif bright_tier == 1:
                # Mid-canopy boughs
                if shade < 0.22:
                    col = fol[4]
                elif shade < 0.42:
                    col = fol[3]
                elif shade < 0.65:
                    col = fol[2]
                elif shade < 0.82:
                    col = fol[1]
                else:
                    col = fol[0]
            else:
                # Upper/front moon-kissed crown boughs
                if shade < 0.14:
                    col = fol[6] if (xx + yy) % 3 == 0 else fol[5]
                elif shade < 0.30:
                    col = fol[5] if leaf_tex < 2 else mid[4]
                elif shade < 0.50:
                    col = fol[3]
                elif shade < 0.72:
                    col = fol[2]
                elif shade < 0.88:
                    col = fol[1]
                else:
                    col = fol[0]
            c.px(xx, yy, col)

    # Back-layer recessed shadow boughs (creating asymmetric scalloped depth, leaving sky notches!)
    paint_foliage_lobe(16, 17, [(-4, 0, 5.0, 3.8), (3, -2, 5.5, 4.0), (0, 3, 4.5, 3.2)], bright_tier=0)
    paint_foliage_lobe(47, 17, [(-3, -2, 5.2, 4.0), (4, 1, 5.0, 3.6), (-1, 3, 4.5, 3.0)], bright_tier=0)
    paint_foliage_lobe(31, 16, [(-5, 0, 5.5, 4.2), (5, 0, 5.5, 4.2)], bright_tier=0)

    # Outer Lower-Left Drooping Bough Lobe (flaring out left to x=3..20, y=16..27; deep notch above at y=13..15!)
    paint_foliage_lobe(
        11, 21,
        [(-5, 1, 4.2, 3.4), (-1, -2, 5.2, 3.8), (4, 0, 4.8, 3.5), (-3, 3, 4.0, 2.6)],
        bright_tier=1,
    )

    # Outer Lower-Right Drooping Bough Lobe (flaring out right to x=44..60, y=17..28; deep notch above!)
    paint_foliage_lobe(
        52, 22,
        [(-4, -1, 4.8, 3.6), (1, -2, 5.0, 3.8), (5, 1, 4.2, 3.4), (2, 3, 4.2, 2.8)],
        bright_tier=1,
    )

    # Upper-Left Gnarled Sub-Crown (x=8..26, y=5..17 — separated by top-left sky notch from apex!)
    paint_foliage_lobe(
        18, 11,
        [(-6, 1, 4.5, 3.5), (-1, -2, 5.2, 4.0), (4, 0, 4.8, 3.6), (-2, 2, 4.5, 3.2)],
        bright_tier=2,
    )

    # Upper-Right Gnarled Sub-Crown (x=39..56, y=6..18 — separated by top-right sky notch at x=39..42!)
    paint_foliage_lobe(
        47, 12,
        [(-4, 0, 4.6, 3.6), (1, -2, 5.2, 4.0), (5, 1, 4.4, 3.5), (0, 2, 4.6, 3.2)],
        bright_tier=1,
    )

    # High Central-Left Peak Crown Lobe (rising to y=2..14, x=21..39 — asymmetric ancient tree crest!)
    paint_foliage_lobe(
        29, 8,
        [(-5, 1, 4.8, 3.8), (-1, -3, 5.4, 3.8), (4, -1, 5.0, 3.8), (7, 2, 4.2, 3.2), (0, 2, 5.0, 3.4)],
        bright_tier=2,
    )

    # Foreground Mid-Left Overlapping Leaf Cluster (x=15..29, y=15..24 — leaves trunk fork visible below!)
    paint_foliage_lobe(
        22, 19,
        [(-4, 0, 4.4, 3.2), (1, -2, 4.8, 3.4), (4, 1, 4.2, 3.0)],
        bright_tier=2,
    )

    # Foreground Mid-Right Overlapping Leaf Cluster (x=33..47, y=15..25)
    paint_foliage_lobe(
        40, 20,
        [(-4, 0, 4.4, 3.2), (0, -2, 4.8, 3.5), (4, 1, 4.2, 3.0)],
        bright_tier=1,
    )

    # Small red & yellow knotted ribbon ties peeking directly off lower leaf twigs!
    c.rect(12, 24, 13, 25, cha[7])
    c.rect(46, 24, 47, 25, red[4])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w01-shm-cand — 48x32px (3x2, Class A)
# 붉은 양초 수십 개 켜진 촛불 제단 — Wax-dripped wooden ledge blazing with
# dozens of flickering red and white prayer candles.
# ---------------------------------------------------------------------------
def make_shm_cand() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    crm = R["cream"]
    wht = R["white"]

    # Ground contact shadow + spilled cooled wax puddles at foot of altar ledge
    c.ellipse(23.5, 28.5, 22.0, 2.4, ink[0])
    c.rect(4, 28, 43, 30, kur[0])

    # --- Two-Tiered 3/4 Shrine Candle Altar Ledge (촛불 제단: x=3..44, y=11..29) ---
    # 1) Upper Back Step Tier (x=4..43, y=11..17)
    c.rect(4, 11, 43, 17, dwd[0])
    c.rect(5, 12, 42, 15, stn[1])  # fireproof slate/brass drip tray top
    c.hline(5, 42, 11, cha[4])     # brass back guard rim
    c.hline(5, 42, 16, wod[2])     # front step riser

    # 2) Lower Front Ledge Top Plane (x=3..44, y=17..22)
    c.rect(3, 17, 44, 22, dwd[0])
    c.rect(4, 18, 43, 21, stn[1])
    c.hline(4, 43, 17, cha[5])     # brass mid separator lip
    c.hline(4, 43, 21, cha[5])     # brass front drip lip
    c.hline(3, 44, 22, dwd[0])

    # 3) Front Vertical Darkwood Apron & Plinth Base (x=3..44, y=23..29)
    c.rect(3, 23, 44, 29, dwd[0])
    c.rect(4, 23, 43, 28, wod[1])
    for px_p in (15, 32):
        c.vline(px_p, 23, 28, dwd[1])  # vertical timber stiles
        c.vline(px_p + 1, 23, 28, wod[3])
    c.hline(4, 43, 28, dwd[2])

    # Pooled red & white wax carpets across both tray tiers
    for wx in range(5, 43):
        if wx % 3 != 0:
            c.px(wx, 14, mpl[2] if wx % 2 == 0 else crm[3])
        if (wx + 1) % 2 == 0:
            c.px(wx, 20, mpl[3] if wx % 4 == 1 else crm[4])

    # Cascading Melted Red & White Wax Stalactites dripping down the front wooden face (y=21..28)!
    wax_drips = [
        (6, 21, 26, red[3], mpl[2]),
        (8, 21, 24, crm[5], crm[3]),
        (11, 21, 27, red[3], mpl[3]),
        (13, 21, 25, red[4], red[2]),
        (17, 21, 26, crm[5], crm[3]),
        (19, 21, 28, red[3], mpl[2]),
        (22, 21, 25, red[4], mpl[3]),
        (24, 21, 27, crm[6], crm[4]),
        (27, 21, 26, red[3], mpl[2]),
        (30, 21, 28, red[4], mpl[3]),
        (34, 21, 25, crm[5], crm[3]),
        (36, 21, 27, red[3], mpl[2]),
        (39, 21, 26, red[4], red[2]),
        (41, 21, 25, crm[5], crm[3]),
    ]
    for dx, dy0, dy1, w_hi, w_lo in wax_drips:
        for wy in range(dy0, dy1 + 1):
            c.px(dx, wy, w_hi if wy < dy0 + 3 else w_lo)
        c.px(dx, dy1, w_hi)  # rounded wax droplet bead at tip!
    # Spilled hardened wax puddles at ground level (y=29)
    for px_g, pcol in ((11, mpl[3]), (19, red[2]), (24, crm[4]), (30, mpl[3]), (36, red[2])):
        c.hline(px_g - 1, px_g + 1, 29, pcol)

    # Helper to draw an individual blazing prayer candle (red or white) with dark outline, body & teardrop flame
    def draw_candle(cx_c: int, base_y: int, height: int, is_red: bool) -> None:
        top_y = base_y - height + 1
        # Melted wax base flare
        c.hline(cx_c - 1, cx_c + 1, base_y, red[3] if is_red else crm[5])
        # Candle shaft (2px wide with 1px dark separator edge on left/right where open)
        for yy in range(top_y, base_y + 1):
            if is_red:
                c.px(cx_c, yy, red[4] if yy == top_y else red[3])
                c.px(cx_c + 1, yy, mpl[3] if yy > top_y else red[3])
            else:
                c.px(cx_c, yy, wht[6] if yy == top_y else crm[5])
                c.px(cx_c + 1, yy, crm[3] if yy > top_y else crm[4])
        # Warm flame glow + crisp wick + bright core (3px tall flame above top_y)
        fy_base = top_y - 1
        c.px(cx_c, fy_base, yel[5])          # incandescent flame core
        c.px(cx_c + 1, fy_base, aka[5])      # warm amber flame edge
        c.px(cx_c, fy_base - 1, aka[7])      # upper bright flame body
        c.px(cx_c - 1, fy_base, aka[4])      # subtle warm halo pixel
        if height >= 5:
            c.px(cx_c, fy_base - 2, aka[5])  # flickering tip on taller candles

    # --- Dozens (21!) of Flickering Red & White Prayer Candles across 3 Depth Rows ---
    # Row 1 (Back upper tier: base_y = 14, 8 candles)
    back_row = [
        (6, 14, 6, True),
        (11, 14, 7, False),
        (16, 14, 6, True),
        (20, 14, 8, True),
        (25, 14, 7, False),
        (30, 14, 8, True),
        (35, 14, 6, False),
        (40, 14, 7, True),
    ]
    for cx_c, by_c, hh, is_r in back_row:
        draw_candle(cx_c, by_c, hh, is_r)

    # Row 2 (Mid step: base_y = 17, 6 candles staggered between back row)
    mid_row = [
        (8, 17, 5, False),
        (14, 17, 6, True),
        (22, 17, 5, False),
        (28, 17, 6, True),
        (33, 17, 5, True),
        (38, 17, 6, False),
    ]
    for cx_c, by_c, hh, is_r in mid_row:
        draw_candle(cx_c, by_c, hh, is_r)

    # Row 3 (Front lower tray: base_y = 20, 7 shorter votive/prayer candles)
    front_row = [
        (5, 20, 4, True),
        (11, 20, 5, True),
        (18, 20, 4, True),
        (24, 20, 5, False),
        (30, 20, 4, True),
        (36, 20, 5, True),
        (41, 20, 4, False),
    ]
    for cx_c, by_c, hh, is_r in front_row:
        draw_candle(cx_c, by_c, hh, is_r)

    # Ensure crisp dark non-black silhouette outline around all outer candle edges & flames
    snap = c.buf[:, :, 3].copy()
    for y in range(1, 23):
        for x in range(1, 47):
            if snap[y, x] == 0:
                if (
                    snap[y, x - 1] == 255
                    or snap[y, x + 1] == 255
                    or snap[y + 1, x] == 255
                    or snap[y - 1, x] == 255
                ):
                    c.px(x, y, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w01-shm-swd — 32x32px (2x2, Class A)
# 칠성검·오방방울·부채 퇴마 도구함 — Open lacquered exorcism trunk displaying
# brass bells, painted fan, and ceremonial knife.
# ---------------------------------------------------------------------------
def make_shm_swd() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    crm = R["cream"]

    # Ground contact shadow under open lacquered exorcism chest
    c.ellipse(15.5, 28.2, 13.8, 2.5, ink[0])
    c.hline(4, 27, 29, kur[0])

    # --- 1) Open Hinged Upper Trunk Lid (tilted upright at back: x=4..27, y=3..13) ---
    c.rect(4, 3, 27, 13, dwd[0])
    # Outer dark oxblood-lacquered wooden frame of open lid
    c.frame(5, 4, 26, 12, wod[2])
    c.hline(4, 27, 3, dwd[0])
    c.hline(5, 26, 4, wod[4])  # top edge catchlight on open lid
    # Brass corner brackets on open lid (동장식 경첩)
    for bx in (5, 25):
        for by in (4, 11):
            c.rect(bx, by, bx + 1, by + 1, cha[5])
    c.px(5, 4, cha[7])
    # Deep crimson silk padded inner lid lining (x=7..24, y=5..11)
    c.rect(7, 5, 24, 11, mpl[1])
    c.frame(7, 5, 24, 11, mpl[2])
    # Sacred Yellow Talisman pasted inside center of trunk lid (x=14..17, y=5..10)
    c.rect(14, 5, 17, 10, cha[7])
    c.px(15, 6, red[3])
    c.px(16, 8, mpl[4])
    c.px(15, 9, red[3])

    # --- 2) Lower 3/4 Lacquered Trunk Box (퇴마 무구함 본체: x=3..28, y=13..28) ---
    c.rect(3, 13, 28, 28, dwd[0])
    # 3/4 Open Box Interior Cavity (x=5..26, y=14..19) lined in dark indigo/crimson velvet
    c.rect(5, 14, 26, 19, nav[0])
    c.hline(5, 26, 14, mpl[1])
    # Wood rim thickness around open box mouth
    c.vline(4, 13, 20, wod[3])
    c.vline(27, 13, 20, wod[1])
    c.hline(4, 27, 20, wod[3])

    # Front Vertical Lacquered Chest Wall (y=21..28, x=4..27)
    c.rect(4, 21, 27, 27, dwd[2])
    c.hline(4, 27, 21, wod[2])
    c.hline(4, 27, 27, dwd[1])
    # Ornate Korean Brass Corner Clasps & Central Butterfly Lockplate (나비 앞바탕 자물쇠)
    for cx_b in (4, 25):
        c.rect(cx_b, 21, cx_b + 2, 23, cha[4])
        c.rect(cx_b, 26, cx_b + 2, 27, cha[3])
        c.px(cx_b, 21, cha[6])
    # Central brass butterfly lockplate (x=13..18, y=21..26)
    c.rect(13, 22, 18, 25, cha[5])
    c.px(13, 21, cha[6])
    c.px(18, 21, cha[5])
    c.px(13, 26, cha[4])
    c.px(18, 26, cha[4])
    c.rect(15, 23, 16, 26, cha[7])  # brass padlock bar

    # --- 3) Exorcism Implements Displayed Inside & Across Open Trunk ---
    # A) Left: Spread Painted Shaman Folding Fan (무당 부채 — 삼불/일월 부채: x=4..16, y=8..18)
    cx_f, cy_f = 10, 18
    for yy in range(8, 19):
        for xx in range(3, 18):
            dx = xx - cx_f
            dy = yy - cy_f
            dist = math.hypot(dx, dy * 1.15)
            ang = math.atan2(dy, dx)  # fan opens upward (-2.65 .. -0.55 rad)
            if 2.2 <= dist <= 9.8 and -2.68 <= ang <= -0.50:
                if dist >= 8.8 or ang <= -2.54 or ang >= -0.64:
                    c.px(xx, yy, dwd[0])
                elif dist <= 3.6:
                    c.px(xx, yy, cha[5])  # bamboo fan ribs pivot base
                else:
                    # Cream/gold paper fan painted with blue sky peaks & crimson sun/peony motifs!
                    col = yel[5] if dx < 0 else crm[5]
                    if 5.4 <= dist <= 6.8 and -2.1 <= ang <= -1.1:
                        col = red[3] if dx <= 0 else blu[3]
                    elif int(round(ang * 7)) % 2 == 0 and dist > 7.2:
                        col = cha[6]
                    c.px(xx, yy, col)
    c.rect(9, 17, 11, 18, cha[6])  # brass fan pivot pin

    # B) Right: Shaman Five-Color Brass Bell Cluster (오방방울: x=18..26, y=11..23)
    # 5-color silk ribbons draping out over the front-right lip of the trunk!
    c.vline(22, 18, 24, red[3])
    c.vline(23, 18, 25, cha[6])
    c.vline(24, 18, 24, blu[4])
    c.vline(25, 19, 23, tel[4])
    # Cluster of round golden-brass bells inside right side of trunk (x=18..25, y=11..17)
    for bx_b, by_b in ((19, 13), (22, 12), (24, 14), (20, 15), (23, 16)):
        c.rect(bx_b - 1, by_b - 1, bx_b + 1, by_b + 1, dwd[0])
        c.px(bx_b, by_b, cha[6])
        c.px(bx_b - 1, by_b - 1, cha[7])
        c.px(bx_b, by_b - 1, aka[7])
        c.px(bx_b + 1, by_b + 1, dwd[0])  # dark rattle slit

    # C) Foreground Diagonal Across Rim: Seven-Star Ceremonial Sword (칠성검: x=3..29, y=15..20)
    # Red silk pommel tassel dangling on far-left (x=2..4, y=18..23)
    c.vline(3, 18, 22, red[3])
    c.px(2, 21, red[4])
    c.px(3, 23, mpl[3])
    # Carved brass & red-cord hilt + circular brass handguard (코등이: x=4..10, y=16..19)
    c.rect(4, 16, 9, 19, dwd[0])
    for hx in range(5, 9):
        c.px(hx, 17, red[3] if hx % 2 == 1 else cha[6])
        c.px(hx, 18, mpl[2] if hx % 2 == 1 else cha[4])
    c.rect(9, 15, 10, 20, dwd[0])
    c.vline(9, 16, 19, cha[6])
    c.px(9, 16, cha[7])

    # Gleaming Cold Steel Seven-Star Blade resting slightly angled (x=11..28, y=16..19)
    for sx in range(11, 29):
        sy = 17 if sx < 21 else 16
        if sx == 28:
            # Crisp sword point
            c.px(28, sy, ink[0])
            c.px(28, sy + 1, cwh[5])
            c.px(29, sy + 1, ink[0])
            c.px(28, sy + 2, ink[0])
        else:
            c.px(sx, sy - 1, ink[0])
            c.px(sx, sy, cwh[5] if sx < 25 else wht_or_stl(stl))  # razor top bevel
            c.px(sx, sy + 1, stl[4])                               # blade flat
            c.px(sx, sy + 2, ink[0])
    # Inlaid Golden Big Dipper Seven Stars (북두칠성 7성 각인!) gleaming along blade flat!
    for idx_s, star_x in enumerate((12, 14, 16, 18, 21, 23, 25)):
        star_y = 18 if star_x < 21 else 17
        if idx_s in (1, 4, 6):
            star_y -= 1
        c.px(star_x, star_y, cha[7])

    return c


def wht_or_stl(stl: list[RGBA]) -> RGBA:
    return stl[6]


# ---------------------------------------------------------------------------
# 9. oz-w01-shm-rope — 48x32px (3x2, Class A)
# 부적·고추·숯 끼운 금줄 바리케이드 — Twisted straw taboo rope hung with
# charcoal, dried red peppers, and yellow talismans.
# ---------------------------------------------------------------------------
def make_shm_rope() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    fol = R["foliage"]
    mos = R["moss"]

    # Ground contact shadows under left/right barricade stakes + faint mid-rope ground shadow
    c.ellipse(7.0, 27.8, 6.0, 2.3, ink[0])
    c.ellipse(40.0, 27.8, 6.0, 2.3, ink[0])
    c.hline(12, 35, 28, ink[0])

    # --- Left & Right 3/4 Wooden Barricade Stakes Anchored in Weighted Stone/Salt Bases ---
    for px0, is_left in ((5, True), (38, False)):
        # Weighted stone & timber cross-foot base (y=23..28)
        c.rect(px0 - 2, 24, px0 + 5, 28, ink[0])
        c.rect(px0 - 1, 25, px0 + 4, 27, stn[2])
        c.hline(px0 - 1, px0 + 3, 25, stn[4])
        # Small protective pile of coarse white salt poured around base of each stake!
        salt_x = px0 + 3 if is_left else px0 - 1
        c.hline(salt_x - 1, salt_x + 1, 27, wht[5])
        c.px(salt_x, 26, wht[6])

        # Sturdy rough-hewn vertical wooden stake (x=px0..px0+3, y=4..26)
        c.rect(px0, 4, px0 + 3, 26, dwd[0])
        # 3/4 bevel-cut post top cap (y=4..5)
        c.hline(px0 + 1, px0 + 2, 4, ced[5])
        c.hline(px0 + 1, px0 + 2, 5, ced[4])
        # Vertical wood shaft
        c.vline(px0 + 1, 6, 25, wod[4])
        c.vline(px0 + 2, 6, 25, wod[2])

        # Coiled straw rope knot & red warning cloth tied near top of post (y=8..12)
        c.rect(px0 - 1, 8, px0 + 4, 12, dwd[0])
        for ky in (9, 10, 11):
            for kx in range(px0, px0 + 4):
                if ky == 10:
                    c.px(kx, ky, red[3] if kx < px0 + 2 else mpl[3])
                else:
                    c.px(kx, ky, cha[6] if (kx + ky) % 2 == 0 else yel[3])

    # --- Main Catenary Left-Twisted Straw Taboo Rope (왼새끼 금줄: x=9..38, y=9..15) ---
    def rope_y(x: int) -> int:
        norm = (x - 23.5) / 14.5  # -1 at x=9 .. +1 at x=38
        return int(round(14.6 - 4.6 * (norm * norm)))

    # Draw dark outline of twisted rope first
    for rx in range(9, 39):
        ry = rope_y(rx)
        c.px(rx, ry - 1, dwd[0])
        c.px(rx, ry + 2, dwd[0])
    # Draw braided diagonal straw twists (alternating golden cha[6..7] and shaded yel[2..4])
    for rx in range(9, 39):
        ry = rope_y(rx)
        twist = rx % 3
        if twist == 0:
            c.px(rx, ry, cha[7])
            c.px(rx, ry + 1, yel[3])
        elif twist == 1:
            c.px(rx, ry, yel[4])
            c.px(rx, ry + 1, cha[5])
        else:
            c.px(rx, ry, cha[5])
            c.px(rx, ry + 1, yel[2])

    # --- Traditional Taboo Amulets Wedged into the Straw Twist (고추 · 부적 · 숯 · 한지 · 솔가지) ---
    # 1) x=11..13: Dried Red Chili Pepper #1 (마른 붉은 고추)
    ry1 = rope_y(12)
    c.px(12, ry1 + 1, mos[3])  # green calyx stem
    for py, px_off in enumerate((0, 0, 0, -1, -1, -2)):
        yy = ry1 + 2 + py
        xx = 12 + px_off
        c.hline(xx - 1, xx + 1, yy, dwd[0])
        c.px(xx, yy, red[4] if py < 3 else mpl[4])
        if py < 4:
            c.px(xx + 1, yy, mpl[3])
    c.px(10, ry1 + 8, dwd[0])

    # 2) x=15..18: Yellow Exorcism Talisman Paper #1 (괴황지 부적)
    ry2 = rope_y(16)
    c.rect(14, ry2 + 1, 18, ry2 + 10, dwd[0])
    c.rect(15, ry2 + 2, 17, ry2 + 9, cha[7])
    c.vline(17, ry2 + 2, ry2 + 9, yel[4])
    # Red cinnabar runes down talisman
    for sy_off in (3, 5, 7, 8):
        c.px(16, ry2 + sy_off, red[3] if sy_off % 2 == 1 else mpl[4])
    c.px(15, ry2 + 4, mpl[3])

    # 3) x=20..22: Jagged Black Oak Charcoal Block #1 (검은 참숯) + Pine Sprig
    ry3 = rope_y(21)
    # Green pine needles tucked at rope twist
    c.px(20, ry3 - 1, fol[3])
    c.px(19, ry3 - 2, fol[4])
    c.px(22, ry3 - 1, fol[2])
    # Charcoal lump hanging below
    c.rect(19, ry3 + 1, 22, ry3 + 8, ink[0])
    c.vline(20, ry3 + 2, ry3 + 7, kur[2])
    c.vline(21, ry3 + 2, ry3 + 7, kur[1])
    c.px(20, ry3 + 2, kur[4])  # crisp split-charcoal specular facet
    c.px(20, ry3 + 5, kur[3])

    # 4) x=24..26: Folded White Hanji Paper Strip (흰 한지 사슬/버선본)
    ry4 = rope_y(25)
    for hy in range(ry4 + 1, ry4 + 10):
        hx = 25 + (1 if hy > ry4 + 6 else 0)
        c.hline(hx - 1, hx + 2, hy, ink[0])
        c.px(hx, hy, wht[6])
        c.px(hx + 1, hy, cwh[3])
    c.hline(25, 26, ry4 + 10, ink[0])

    # 5) x=28..30: Dried Red Chili Pepper #2 (마른 붉은 고추)
    ry5 = rope_y(29)
    c.px(29, ry5 + 1, mos[3])
    for py, px_off in enumerate((0, 0, 0, 1, 1, 1)):
        yy = ry5 + 2 + py
        xx = 29 + px_off
        c.hline(xx - 1, xx + 1, yy, dwd[0])
        c.px(xx, yy, red[3] if py < 4 else mpl[3])
        if py < 3:
            c.px(xx - 1, yy, red[4])
    c.px(30, ry5 + 8, dwd[0])

    # 6) x=31..35: Yellow Exorcism Talisman Paper #2 (괴황지 부적)
    ry6 = rope_y(33)
    c.rect(31, ry6 + 1, 35, ry6 + 10, dwd[0])
    c.rect(32, ry6 + 2, 34, ry6 + 9, cha[7])
    c.vline(34, ry6 + 2, ry6 + 9, cha[5])
    c.px(33, ry6 + 3, red[3])
    c.hline(32, 34, ry6 + 5, mpl[4])
    c.px(33, ry6 + 7, red[3])
    c.px(32, ry6 + 8, mpl[3])

    # 7) x=36..37: Small Charcoal Piece & Pine Sprig near Right Stake
    ry7 = rope_y(36)
    c.px(36, ry7 - 1, fol[4])
    c.px(37, ry7 - 2, fol[5])
    c.rect(35, ry7 + 1, 37, ry7 + 6, ink[0])
    c.vline(36, ry7 + 2, ry7 + 5, kur[3])
    c.px(36, ry7 + 2, kur[5])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w01-shm-salt — 48x48px (3x3, Class C, decal)
# 바닥에 뿌린 굵은 소금 결계 원진(바닥) — Walkable protective circle of coarse
# white salt and yellow talisman papers on dark floor.
# ---------------------------------------------------------------------------
def make_shm_salt() -> Canvas:
    c = Canvas(3, 3)  # 48x48, flat walkable Class C decal (no extruded wall, no drop shadow)
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    pav = R["pavement"]
    dwd = R["darkwood"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]

    cx, cy = 23.5, 23.5
    rx, ry = 21.0, 19.8  # subtle 3/4 ground plane foreshortening inside 48x48

    # --- 1) Dark Scorched Ritual Floor Base + Granular Coarse Salt & Cinnabar Rings ---
    for y in range(48):
        for x in range(48):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r = math.hypot(nx, ny)
            ang = math.atan2(ny, nx)
            h_hash = (x * 73 + y * 139 + (x ^ y) * 19) % 29

            # Stray scattered salt crystals spilled outside the main circle (0.97 < r <= 1.09)
            if r > 0.97:
                if r <= 1.09 and h_hash in (0, 7):
                    c.px(x, y, wht[5] if h_hash == 0 else cwh[3])
                elif r <= 1.01 and h_hash < 10:
                    c.px(x, y, asp[0])
                continue

            # Outer boundary thin dark soot edge (0.93 < r <= 0.97)
            if r > 0.93:
                if h_hash < 7:
                    c.px(x, y, cwh[2])
                else:
                    c.px(x, y, asp[0])
                continue

            # Thick Hand-Poured Outer Coarse White Salt Barrier Ring (0.76 <= r <= 0.93)
            # With organic lumpy edge modulation so it reads like poured coarse sea salt!
            wobble = 0.022 * math.sin(ang * 11.0) + 0.015 * math.cos(ang * 7.0)
            if 0.76 + wobble <= r <= 0.93 + wobble:
                ridge_pos = (r - (0.76 + wobble)) / 0.17  # 0 inner .. 0.5 crest .. 1.0 outer
                # Top-left directional lighting across circular ridge
                lit = (-nx * 0.65 - ny * 0.65)
                if 0.25 <= ridge_pos <= 0.72:
                    if h_hash % 4 == 0 or lit > 0.2:
                        col = wht[6]
                    elif h_hash % 4 in (1, 2):
                        col = wht[5]
                    else:
                        col = cwh[4]
                elif ridge_pos < 0.25:
                    col = wht[4] if lit < 0 else cwh[2]
                else:
                    col = wht[5] if lit > 0.15 else cwh[2]
                c.px(x, y, col)
                continue

            # Inner Ring of Coarse Salt + Cinnabar Blood-Chalk Line (0.48 <= r <= 0.56)
            if 0.48 <= r <= 0.56:
                if r > 0.525:
                    col = mpl[3] if h_hash % 3 != 0 else red[3]  # outer cinnabar seal ring
                else:
                    col = wht[6] if h_hash % 3 == 0 else (wht[5] if h_hash % 2 == 0 else cwh[3])
                c.px(x, y, col)
                continue

            # Dark Scorched Asphalt / Slate Ritual Floor inside Circle
            base_col = asp[1] if ((x // 4 + y // 4) % 2 == 0) else asp[0]
            if h_hash == 1:
                base_col = pav[0]
            elif h_hash == 2 and (0.70 < r < 0.76 or 0.43 < r < 0.48):
                # Spilled salt grains immediately adjacent to rings!
                base_col = wht[5]
            elif h_hash == 5 and (0.56 < r < 0.61):
                base_col = cwh[3]

            # 8 Radial Cinnabar & Salt Spokes between inner and outer rings (0.56 < r < 0.76)
            if 0.56 < r < 0.76:
                spoke = ((ang + math.pi) / (2.0 * math.pi)) * 8.0
                if abs(spoke - round(spoke)) < 0.036:
                    base_col = red[3] if (x + y) % 2 == 0 else wht[5]

            c.px(x, y, base_col)

    # --- 2) Inscribed Central Cinnabar Hexagram / Exorcism Seal & Central Salt-Bean Mound ---
    # Draw crisp 6-pointed ritual star (육망성 부적진) inside r < 0.47 (radius ~ 9.5px)
    tri1 = [
        (int(round(cx + 9.0 * math.cos(-math.pi / 2 + k * 2 * math.pi / 3))),
         int(round(cy + 8.5 * math.sin(-math.pi / 2 + k * 2 * math.pi / 3))))
        for k in range(3)
    ]
    tri2 = [
        (int(round(cx + 9.0 * math.cos(math.pi / 2 + k * 2 * math.pi / 3))),
         int(round(cy + 8.5 * math.sin(math.pi / 2 + k * 2 * math.pi / 3))))
        for k in range(3)
    ]
    for tri, tcol in ((tri1, mpl[4]), (tri2, red[3])):
        for i in range(3):
            x0, y0 = tri[i]
            x1, y1 = tri[(i + 1) % 3]
            c.line(x0, y0, x1, y1, tcol)

    # Central conical pinch of pure white salt & red adzuki beans (액막이 중심 소금·팥 봉우리)
    c.ellipse(cx, cy, 3.6, 3.3, cwh[2])
    c.ellipse(cx, cy, 2.6, 2.4, wht[5])
    c.px(23, 23, wht[6])
    c.px(24, 23, wht[6])
    c.px(23, 24, mpl[4])  # red bean accent
    c.px(25, 24, red[3])  # red bean accent
    c.px(22, 24, wht[6])

    # --- 3) 8 Yellow Korean Talisman Papers (괴황지 부적 8장) Pinned Around the Salt Circle ---
    def stamp_floor_talisman(tx: int, ty: int, horizontal: bool) -> None:
        if horizontal:
            # 7x5 horizontal talisman lying flat on floor
            c.rect(tx - 3, ty - 2, tx + 3, ty + 2, dwd[0])
            c.rect(tx - 2, ty - 1, tx + 2, ty + 1, cha[7])
            c.hline(tx - 2, tx + 2, ty + 1, yel[4])
            # Red cinnabar talisman script
            c.px(tx - 1, ty, red[3])
            c.px(tx, ty - 1, mpl[4])
            c.px(tx + 1, ty, red[3])
            # Pinch of coarse white salt weighing down one corner!
            c.px(tx - 2, ty - 1, wht[6])
            c.px(tx + 2, ty + 1, wht[5])
        else:
            # 5x7 vertical talisman lying flat on floor
            c.rect(tx - 2, ty - 3, tx + 2, ty + 3, dwd[0])
            c.rect(tx - 1, ty - 2, tx + 1, ty + 2, cha[7])
            c.vline(tx + 1, ty - 2, ty + 2, yel[4])
            c.px(tx, ty - 1, red[3])
            c.px(tx - 1, ty, mpl[4])
            c.px(tx, ty + 1, red[3])
            # Pinch of coarse white salt weighing down corner!
            c.px(tx - 1, ty - 2, wht[6])
            c.px(tx + 1, ty + 2, wht[5])

    # Cardinal talismans anchoring the outer salt barrier ring (N, S, W, E)
    stamp_floor_talisman(24, 6, horizontal=False)   # North
    stamp_floor_talisman(24, 41, horizontal=False)  # South
    stamp_floor_talisman(6, 24, horizontal=True)    # West
    stamp_floor_talisman(41, 24, horizontal=True)   # East

    # Intercardinal talismans anchoring NW, NE, SW, SE
    stamp_floor_talisman(11, 11, horizontal=True)   # NW
    stamp_floor_talisman(36, 11, horizontal=True)   # NE
    stamp_floor_talisman(11, 36, horizontal=True)   # SW
    stamp_floor_talisman(36, 36, horizontal=True)   # SE

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w01-shm-alt", 4, 3, "Class A", make_shm_alt),
    ("oz-w01-shm-flag", 2, 3, "Class A", make_shm_flag),
    ("oz-w01-shm-drum", 3, 2, "Class A", make_shm_drum),
    ("oz-w01-shm-tali", 3, 2, "Class A", make_shm_tali),
    ("oz-w01-shm-jar", 2, 2, "Class A", make_shm_jar),
    ("oz-w01-shm-tree", 4, 4, "Class B", make_shm_tree),
    ("oz-w01-shm-cand", 3, 2, "Class A", make_shm_cand),
    ("oz-w01-shm-swd", 2, 2, "Class A", make_shm_swd),
    ("oz-w01-shm-rope", 3, 2, "Class A", make_shm_rope),
    ("oz-w01-shm-salt", 3, 3, "Class C (decal)", make_shm_salt),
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
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz01_shaman_alley_market_subway - Batch oz01_b01 Korean Shaman Shrine & Exorcism Props (4x QA + 1x | occult-zombie.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(62, 72, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(36, 43, 54, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(161, 174, 186, 255))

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
