#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG03 batch hg03_b03.

World: hunter_gate
Slug: hg03_dungeon_rift_dimensions / Batch: hg03_b03
Title: 이중 던전·거대 석상 신전 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left key light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def fill_stone_block(c: Canvas, x0: int, y0: int, x1: int, y1: int, hi: int = 3, lo: int = 1) -> None:
    """Fill an ancient carved temple dark-stone block with subtle ashlar joint courses."""
    stn = R["stone"]
    kur = R["kuro"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            is_mortar = ((y - y0) > 0 and (y - y0) % 5 == 0) or (
                (x - x0 + ((y - y0) // 5) * 6) % 11 == 0
            )
            if is_mortar:
                c.px(x, y, kur[1])
            else:
                c.px(x, y, stn[hi] if (x - x0) < (x1 - x0) * 0.6 else stn[lo])


# ---------------------------------------------------------------------------
# 1. hg-w03-tmp-alt (4x3, 64x48, Class A)
# 신전 중앙 의식 제단
# ---------------------------------------------------------------------------
def make_tmp_alt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stn = R["stone"]
    kaw = R["kawara"]
    cha = R["cha"]
    org = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    wht = R["white"]

    c.shadow_under(3, 61, 43, 45, kur[0])

    # Tier 1 Lowest Wide Stepped Stone Dais (x=2..61, y=36..44)
    c.outline_rect(2, 36, 61, 44, kur[0])
    c.rect(3, 37, 60, 39, stn[3])
    c.hline(3, 60, 37, stn[4])
    fill_stone_block(c, 3, 40, 60, 43, hi=2, lo=1)

    # Tier 2 Mid Stepped Dais (x=7..56, y=29..36)
    c.outline_rect(7, 29, 56, 36, kur[0])
    c.rect(8, 30, 55, 32, stn[3])
    c.hline(8, 55, 30, stn[4])
    fill_stone_block(c, 8, 33, 55, 35, hi=2, lo=1)

    # Central Front Approach Stair Steps (x=23..40, y=30..44)
    c.outline_rect(23, 30, 40, 44, kur[0])
    for sy in (31, 35, 39, 43):
        c.hline(24, 39, sy - 1, stn[4])
        c.hline(24, 39, sy, stn[2])
        c.hline(24, 39, sy + 1, kur[1])
    # Glowing blue rune runner strip down center of altar steps
    c.vline(31, 31, 43, tel[4])
    c.vline(32, 31, 43, blu[4])

    # Main Monumental Sacrificial Altar Block:
    # 3/4 Broad Top Ritual Slab (x=12..51, y=6..18) + Carved Rune Frieze Front (x=13..50, y=19..30)
    c.outline_rect(12, 6, 51, 19, kur[0])
    for y in range(7, 19):
        for x in range(13, 51):
            c.px(x, y, kaw[3] if (x + y < 48) else kaw[2])
    c.hline(13, 50, 7, stn[5])
    c.hline(13, 50, 18, stn[4])

    # Glowing Blue Ritual Sun-Circle & Channels Inlaid into the 3/4 Altar Top!
    c.ellipse(31.5, 12.5, 8.5, 3.8, blu[3])
    c.ellipse(31.5, 12.5, 7.2, 3.0, kaw[2])
    c.ellipse(31.5, 12.5, 3.8, 1.6, tel[5])
    c.px(31, 12, wht[6])
    c.px(32, 12, wht[6])
    c.hline(16, 22, 12, tel[4])
    c.hline(41, 47, 12, tel[4])

    # Ornate Bronze-Gold Horned Corner Finials on all 4 corners of Altar Top
    for fx, fy in ((11, 5), (50, 5), (11, 16), (50, 16)):
        c.outline_rect(fx, fy, fx + 2, fy + 3, kur[0])
        c.px(fx + 1, fy + 1, cha[7])
        c.px(fx + 1, fy + 2, org[4])

    # Front Chiseled Altar Elevation with Glowing Pale-Blue Rune Script Frieze (x=13..50, y=19..30)
    c.outline_rect(13, 19, 50, 30, kur[0])
    fill_stone_block(c, 14, 20, 49, 29, hi=2, lo=1)
    c.hline(14, 49, 20, kur[0])  # overhang shadow
    # Bronze trim molding & glowing blue rune frieze box (x=17..46, y=22..27)
    c.outline_rect(17, 22, 46, 27, cha[4])
    c.rect(18, 23, 45, 26, kaw[1])
    for rx in range(20, 44, 3):
        c.px(rx, 24, tel[5])
        c.px(rx + 1, 25, gls[6])
    c.rect(30, 23, 33, 26, tel[5])
    c.rect(31, 24, 32, 25, wht[6])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w03-tmp-sta (3x4, 48x64, Class A)
# 거대 신전 수호 석상 좌대
# ---------------------------------------------------------------------------
def make_tmp_sta() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    kaw = R["kawara"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    cha = R["cha"]

    c.shadow_under(7, 42, 58, 61, kur[0])

    # Tall Carved Dark-Stone Statue Plinth Base (x=8..39, y=44..60)
    c.outline_rect(8, 55, 39, 60, kur[0])
    c.rect(9, 56, 38, 57, stn[4])
    c.rect(9, 58, 38, 59, stn[1])

    c.outline_rect(10, 43, 37, 55, kur[0])
    # 3/4 Top surface of plinth under statue's armored boots (y=43..46)
    c.rect(11, 44, 36, 46, stn[4])
    c.hline(11, 36, 44, stn[5])
    fill_stone_block(c, 11, 47, 36, 54, hi=2, lo=1)
    # Glowing cyan seal glyph carved into front of plinth
    c.outline_rect(20, 48, 27, 53, kur[0])
    c.rect(21, 49, 26, 52, kaw[1])
    c.hline(22, 25, 50, tel[5])
    c.vline(23, 49, 52, gls[6])

    # --- Imposing Colossal Carved Stone Knight-Sentinel Statue (x=9..38, y=2..45) ---
    # Armored Sabaton Boots & Greaves planted wide on plinth (y=34..45)
    for bx0, bx1 in ((14, 20), (27, 33)):
        c.outline_rect(bx0, 34, bx1, 45, kur[0])
        c.rect(bx0 + 1, 35, bx1 - 1, 44, stn[3] if bx0 < 24 else stn[2])
        c.vline(bx0 + 1, 35, 44, stn[5])

    # Draped Carved Stone Surcoat / Mantle Skirt between & behind legs (x=13..34, y=24..42)
    c.outline_rect(13, 24, 34, 42, kur[0])
    for x in range(14, 34):
        fold = (x - 14) % 4
        col = stn[4] if fold == 0 else (stn[3] if fold == 1 else (stn[2] if fold == 2 else kaw[1]))
        c.vline(x, 25, 41, col)

    # Broad Sculpted Stone Cuirass & Massive Layered Pauldrons (x=9..38, y=13..27)
    # Left & right colossal winged stone shoulder pauldrons
    c.outline_rect(8, 13, 17, 24, kur[0])
    c.rect(9, 14, 16, 17, stn[5])  # sunlit 3/4 top of left pauldron
    c.rect(9, 18, 16, 23, stn[3])
    c.hline(9, 16, 20, kur[1])

    c.outline_rect(30, 13, 39, 24, kur[0])
    c.rect(31, 14, 38, 17, stn[4])
    c.rect(31, 18, 38, 23, stn[1])
    c.hline(31, 38, 20, kur[0])

    # Chestplate cuirass (x=16..31, y=13..26)
    c.outline_rect(16, 13, 31, 26, kur[0])
    c.rect(17, 14, 30, 25, stn[3])
    c.vline(17, 14, 24, stn[5])
    c.vline(23, 14, 25, flg[4])
    # Weathered diagonal battle crack across stone breastplate
    c.line(18, 16, 27, 22, kur[1])

    # Crowned Gothic Visored Stone Helm (x=18..29, y=2..14)
    c.outline_rect(18, 3, 29, 14, kur[0])
    # 3 Crown spikes rising at y=2..4
    for sx in (19, 23, 28):
        c.vline(sx, 2, 4, stn[5] if sx <= 23 else stn[3])
    c.rect(19, 4, 28, 7, stn[5])   # 3/4 helm dome top
    c.rect(19, 8, 28, 13, stn[2])  # visored face
    c.vline(23, 6, 13, stn[4])     # central nasal ridge
    # Eerie Glowing Cyan Sentinel Eyes inside dark T-visor slit!
    c.hline(20, 27, 9, kur[0])
    c.px(21, 9, tel[5])
    c.px(22, 9, wht[6])
    c.px(25, 9, wht[6])
    c.px(26, 9, tel[5])

    # Gauntleted Hands Clasped Over Vertical Stone Greatsword Planted Center (x=20..27, y=20..45)
    # Greatsword crossguard & pommel (y=21..26)
    c.hline(18, 29, 25, kur[0])
    c.hline(18, 29, 24, cha[6])  # weathered bronze-stone crossguard
    # Clasped stone gauntlets at y=20..24
    c.outline_rect(21, 19, 26, 24, kur[0])
    c.rect(22, 20, 25, 23, stn[4])
    # Broad vertical stone greatsword blade descending between boots (x=22..25, y=26..45)
    c.outline_rect(22, 26, 25, 45, kur[0])
    c.vline(23, 26, 44, stn[5])
    c.vline(24, 26, 44, stn[2])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w03-tmp-brz (2x3, 32x48, Class A)
# 신전 청동 푸른 불꽃 화로
# ---------------------------------------------------------------------------
def make_tmp_brz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stn = R["stone"]
    cha = R["cha"]
    org = R["orange"]
    nav = R["navy"]
    blu = R["blue"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]

    c.shadow_under(6, 27, 43, 45, kur[0])

    # Stepped Carved Stone Pedestal Base & Fluted Shaft (x=7..24, y=28..44)
    c.outline_rect(7, 40, 24, 44, kur[0])
    c.hline(8, 23, 41, stn[4])
    c.rect(8, 42, 23, 43, stn[1])

    c.outline_rect(11, 27, 20, 40, kur[0])
    for x in range(12, 20):
        col = stn[4] if x in (12, 15) else (stn[2] if x < 18 else kur[2])
        c.vline(x, 28, 39, col)
    # Bronze collar ring joining stone shaft to brazier bowl (y=26..28)
    c.outline_rect(10, 26, 21, 28, kur[0])
    c.hline(11, 20, 27, cha[6])

    # Wide Ornate Hammered Bronze Fire-Bowl in 3/4 View (x=5..26, y=18..26)
    for y in range(19, 27):
        taper = max(0, (y - 20) * 3 // 2)
        lx, rx = 5 + taper, 26 - taper
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 26:
                col = cha[0]
            elif y == 19:
                col = cha[7] if x < 18 else cha[5]
            else:
                col = cha[6] if x < 13 else (cha[4] if x < 20 else cha[2])
            c.px(x, y, col)
    # 3/4 Open Brazier Rim Ellipse cradling glowing blue coals (cx=15.5, cy=19)
    c.ellipse(15.5, 18.5, 10.2, 2.6, cha[1])
    c.ellipse(15.5, 18.5, 8.8, 1.8, blu[2])
    c.hline(10, 21, 18, tel[4])

    # Roaring Multi-Tongued Spectral Blue-Cyan Temple Fire (x=8..23, y=2..19)
    # Outer deep sapphire flame aura
    flame_cols = [
        (9, 13, 18, blu[3]),
        (10, 10, 18, blu[4]),
        (11, 8, 19, tel[4]),
        (12, 11, 19, tel[5]),
        (13, 6, 19, tel[4]),
        (14, 4, 19, gls[6]),
        (15, 2, 19, wht[6]),
        (16, 3, 19, tel[5]),
        (17, 6, 19, gls[6]),
        (18, 9, 19, tel[4]),
        (19, 7, 19, blu[4]),
        (20, 10, 18, tel[4]),
        (21, 12, 18, blu[3]),
        (22, 14, 18, nav[3]),
    ]
    for fx, fy0, fy1, fcol in flame_cols:
        c.vline(fx, fy0, fy1, fcol)
    # Bright white-hot spectral core at base of flame
    c.ellipse(15.5, 16.0, 3.6, 2.8, gls[6])
    c.ellipse(15.5, 16.5, 2.2, 1.8, wht[6])
    # Floating spectral ember sparks
    c.px(11, 5, tel[5])
    c.px(20, 4, gls[6])
    c.px(17, 1, blu[4])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w03-tmp-tab (3x4, 48x64, Class A)
# 신전 계율 거대 석판
# ---------------------------------------------------------------------------
def make_tmp_tab() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kur = R["kuro"]
    stn = R["stone"]
    kaw = R["kawara"]
    tel = R["teal"]
    gls = R["glass"]
    blu = R["blue"]
    wht = R["white"]
    cha = R["cha"]

    c.shadow_under(6, 43, 58, 61, kur[0])

    # Monumental Stepped Dark-Stone Dais Base (x=5..42, y=50..60)
    c.outline_rect(5, 55, 42, 60, kur[0])
    c.rect(6, 56, 41, 57, stn[4])
    c.rect(6, 58, 41, 59, stn[1])
    c.outline_rect(8, 50, 39, 55, kur[0])
    c.rect(9, 51, 38, 52, stn[4])
    c.rect(9, 53, 38, 54, stn[2])

    # Towering 3/4 Arched Commandment Stone Tablet Monolith (x=10..38, y=3..51)
    # Has sunlit left-top 3/4 thickness bevel + broad front face (x=10..34) + shaded right side depth (x=35..38)
    for y in range(3, 51):
        if y < 13:
            dy = (13 - y) / 10.0
            hw = int(round(13.0 * (1.0 - dy * dy) ** 0.5))
            lx = 23 - hw
            rx_front = 23 + hw
            rx_side = min(38, rx_front + 3)
        else:
            lx, rx_front, rx_side = 10, 35, 38

        for x in range(lx, rx_side + 1):
            if x in (lx, rx_side) or y == 3:
                col = kur[0]
            elif x > rx_front:
                # 3/4 Right stone slab thickness plane
                col = kur[1] if y > 14 else stn[1]
            elif x == rx_front:
                col = stn[1]
            elif y <= 6 and x < 28:
                # 3/4 Top arched crest thickness catching top-left temple light
                col = stn[5]
            elif x == lx + 1:
                col = stn[4]
            else:
                col = kaw[2] if (x + y) % 9 != 0 else kaw[1]
            c.px(x, y, col)

    # Recessed Inner Tablet Frame & Gold Winged-Eye Seal at Crown (x=13..32, y=9..48)
    c.outline_rect(13, 14, 32, 48, kur[1])
    c.rect(14, 15, 31, 47, kaw[1])
    # Winged Sun/Eye Temple Crest above the three commandment laws (y=9..13)
    c.hline(17, 28, 11, cha[6])
    c.ellipse(22.5, 11, 2.5, 1.8, tel[5])
    c.px(22, 11, wht[6])

    # Three Glowing Pale-Blue Commandment Script Sections ("1. Worship the Lord", "2. Praise the Lord", "3. Prove Your Faith")
    law_ys = [18, 28, 38]
    for idx, ly in enumerate(law_ys):
        # Roman numeral / header rune bullet on left (x=16..17)
        c.rect(16, ly, 17, ly + 2, wht[6])
        # 3 lines of crisp pixel rune text in glowing cyan-blue
        for row in range(3):
            yy = ly + row * 2
            end_x = 29 if row < 2 else (25 + idx * 2)
            for rx in range(19, end_x + 1):
                if (rx + row + idx) % 4 != 0:
                    c.px(rx, yy, gls[6] if row == 0 else (tel[5] if (rx % 2 == 0) else blu[4]))
        if idx < 2:
            c.hline(16, 29, ly + 7, cha[4])  # subtle bronze divider rule

    # Ancient diagonal crack cutting across upper-right corner of tablet
    c.line(28, 16, 35, 22, kur[0])
    c.line(35, 22, 38, 24, kur[0])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w03-tmp-pil (2x4, 32x64, Class A)
# 금이 간 대리석 신전 기둥
# ---------------------------------------------------------------------------
def make_tmp_pil() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kur = R["kuro"]
    stn = R["stone"]
    cwh = R["coolwhite"]
    wht = R["white"]
    cha = R["cha"]
    org = R["orange"]

    c.shadow_under(5, 28, 58, 61, kur[0])

    # Stepped Square Attic Marble Plinth Base (x=5..26, y=50..60)
    c.outline_rect(5, 55, 26, 60, kur[0])
    c.rect(6, 56, 25, 57, stn[5])
    c.hline(6, 20, 56, cwh[5])
    c.rect(6, 58, 25, 59, stn[3])
    # Torus molded base collar (x=7..24, y=50..55)
    c.outline_rect(7, 50, 24, 55, kur[0])
    c.hline(8, 23, 51, cwh[5])
    c.rect(8, 52, 23, 54, stn[4])

    # Tall Fluted Marble Column Shaft (x=9..22, y=13..50)
    c.outline_rect(9, 13, 22, 50, kur[0])
    for y in range(14, 50):
        for x in range(10, 22):
            # Vertical classical flutes shaded across cylindrical marble curvature
            if x in (10, 11):
                col = cwh[5]
            elif x == 12:
                col = stn[3]  # flute groove
            elif x in (13, 14):
                col = wht[6] if y < 34 else cwh[5]
            elif x == 15:
                col = stn[3]  # flute groove
            elif x in (16, 17):
                col = stn[5]
            elif x == 18:
                col = stn[2]  # flute groove
            elif x in (19, 20):
                col = stn[3]
            else:
                col = stn[1]
            c.px(x, y, col)

    # Horizontal drum joints & inlaid antique-gold temple bands (y=14..16 and y=47..49)
    for gy in (14, 47):
        c.outline_rect(8, gy, 23, gy + 2, kur[0])
        c.hline(9, 22, gy + 1, cha[6])
        c.hline(9, 16, gy + 1, cha[7])
        c.px(12, gy + 1, org[5])
    c.hline(10, 21, 31, stn[2])  # mid stone drum joint

    # Weathered Battle Cracks & Chipped Gouge on Shaft (y=23..38)
    c.line(10, 24, 16, 29, kur[1])
    c.line(16, 29, 14, 34, kur[1])
    c.line(16, 29, 21, 32, kur[0])
    c.rect(20, 31, 22, 33, kur[1])

    # Carved Classical Capital & 3/4 Square Abacus Top Slab (x=5..26, y=3..13)
    # Volute scroll capital (x=6..25, y=8..13)
    c.outline_rect(6, 8, 25, 13, kur[0])
    c.rect(7, 9, 24, 12, stn[5])
    # Twin Ionic scroll eyes on left & right
    for vx in (8, 21):
        c.outline_rect(vx, 9, vx + 2, 11, stn[2])
        c.px(vx + 1, 10, cha[6])
    # 3/4 Square Abacus Top Plane (x=5..26, y=3..8)
    c.outline_rect(5, 3, 26, 8, kur[0])
    c.rect(6, 4, 25, 6, cwh[5])
    c.hline(6, 24, 4, wht[6])
    c.hline(6, 25, 7, stn[4])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w03-tmp-swd (2x3, 32x48, Class A)
# 의식용 대검 석조 받침대
# ---------------------------------------------------------------------------
def make_tmp_swd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stn = R["stone"]
    kaw = R["kawara"]
    stl = R["steel"]
    cha = R["cha"]
    org = R["orange"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]

    c.shadow_under(5, 28, 43, 45, kur[0])

    # Carved Stepped Dark-Stone Sword Pedestal Stand (x=5..26, y=30..44)
    c.outline_rect(5, 39, 26, 44, kur[0])
    c.hline(6, 25, 40, stn[4])
    c.rect(6, 41, 25, 43, stn[1])

    c.outline_rect(7, 30, 24, 39, kur[0])
    # 3/4 Sloped stone socket top plane (y=31..34) glowing cyan around blade cleft!
    c.rect(8, 31, 23, 34, stn[4])
    c.hline(8, 23, 31, stn[5])
    c.rect(12, 32, 19, 33, tel[5])  # glowing cyan sword-slot seal
    # Front stone pedestal face with engraved rune mark (y=35..38)
    c.rect(8, 35, 23, 38, kaw[2])
    c.hline(13, 18, 36, tel[4])
    c.px(15, 37, gls[6])

    # Colossal Upright Ritual Greatsword Driven into the Stone Stand (y=2..33)
    # Ornate Winged Gold Pommel (x=13..18, y=2..5)
    c.outline_rect(13, 2, 18, 5, kur[0])
    c.rect(14, 3, 17, 4, cha[7])
    c.px(15, 3, tel[5])  # sapphire pommel jewel
    # Two-handed leather-wrapped grip (x=14..17, y=5..11)
    c.outline_rect(14, 5, 17, 11, kur[0])
    for gy in range(6, 11):
        c.hline(15, 16, gy, cha[3] if gy % 2 == 0 else kur[2])

    # Wide Swept Winged Bronze-Gold Crossguard (x=8..23, y=11..14)
    c.outline_rect(8, 11, 23, 14, kur[0])
    c.hline(9, 22, 12, cha[7])
    c.hline(9, 22, 13, org[4])
    c.px(8, 10, cha[6])
    c.px(23, 10, cha[5])
    # Center cyan rune gem in ricasso block
    c.rect(14, 12, 17, 14, tel[5])
    c.px(15, 12, wht[6])

    # Broad Colossal Steel/Mithril Blade descending into stone cleft (x=12..19, y=15..33)
    c.outline_rect(12, 15, 19, 33, stl[0])
    for y in range(15, 33):
        c.px(13, y, wht[6] if y < 27 else stl[6])  # razor sunlit left edge
        c.px(14, y, stl[5])
        # Glowing cyan rune fuller running down center of colossal blade!
        c.px(15, y, tel[5] if y % 3 != 0 else gls[6])
        c.px(16, y, gls[4])
        c.px(17, y, stl[3])
        c.px(18, y, stl[2])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w03-tmp-bwl (3x2, 48x32, Class B)
# 신전 제물 석조 수반
# ---------------------------------------------------------------------------
def make_tmp_bwl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    cwh = R["coolwhite"]
    wht = R["white"]
    cha = R["cha"]
    blu = R["blue"]
    tel = R["teal"]
    gls = R["glass"]

    c.shadow_under(6, 43, 26, 29, kur[0])

    # Low stone floor plinth & 4 Sculpted Lion-Claw Bronze/Marble Feet (y=21..28)
    c.outline_rect(10, 24, 37, 28, kur[0])
    c.rect(11, 25, 36, 27, stn[2])
    for fx in (8, 17, 28, 37):
        c.outline_rect(fx, 21, fx + 3, 27, kur[0])
        c.rect(fx + 1, 22, fx + 2, 26, cha[6] if fx < 25 else cha[4])
        c.px(fx + 1, 26, cha[7])

    # Wide Shallow Carved Cool-Marble Offering Basin Belly (x=4..43, y=10..23)
    for y in range(13, 24):
        taper = max(0, (y - 15) * 3 // 2)
        lx, rx = 4 + taper, 43 - taper
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 23:
                col = kur[0]
            elif y == 18 and (x % 4 in (1, 2)):
                # Carved classical Greek-key / gold relief band around basin belly
                col = cha[6] if x < 26 else cha[4]
            else:
                rel = (x - lx) / max(1, rx - lx)
                col = cwh[5] if rel < 0.28 else (stn[5] if rel < 0.62 else stn[3])
            c.px(x, y, col)

    # Broad 3/4 Oval Carved Marble Rim & Sacred Glowing Mana-Water Pool Inside (cx=23.5, cy=12)
    c.ellipse(23.5, 12.0, 19.5, 6.2, kur[0])
    c.ellipse(23.5, 12.0, 18.4, 5.3, cwh[5])
    c.hline(12, 34, 7, wht[6])  # sunlit outer back rim highlight
    # Inner shaded rim wall + luminous sacred cyan-sapphire water surface!
    c.ellipse(23.5, 12.3, 15.6, 3.9, stn[3])
    c.ellipse(23.5, 12.6, 14.5, 3.3, blu[3])
    c.ellipse(23.5, 12.6, 10.5, 2.3, tel[4])
    c.ellipse(23.5, 12.6, 5.5, 1.2, gls[6])
    # Crisp concentric sacred water ripple glints
    c.hline(18, 22, 11, wht[6])
    c.hline(26, 30, 13, tel[5])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w03-tmp-arc (4x3, 64x48, Class A)
# 무너진 신전 석조 아치
# ---------------------------------------------------------------------------
def make_tmp_arc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stn = R["stone"]
    kaw = R["kawara"]
    cha = R["cha"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]

    # Ground shadows under left and right monumental jamb piers (center x=18..45 open!)
    c.shadow_under(3, 19, 43, 46, kur[0])
    c.shadow_under(45, 62, 43, 46, kur[0])

    # Left & Right Monumental Temple Jamb Pillars (left x=4..17, right x=46..59, y=16..45)
    for px0, px1, is_right in ((4, 17, False), (46, 59, True)):
        # Stepped pillar plinth base (y=40..45)
        c.outline_rect(px0 - 1, 40, px1 + 1, 45, kur[0])
        c.hline(px0, px1, 41, stn[4])
        c.rect(px0, 42, px1, 44, stn[2] if not is_right else stn[1])
        # Fluted jamb shaft (y=16..40)
        c.outline_rect(px0, 16, px1, 40, kur[0])
        for y in range(17, 40):
            for x in range(px0 + 1, px1):
                rel = x - px0
                if rel in (1, 2):
                    col = stn[4]
                elif rel in (4, 8):
                    col = kur[2]  # vertical flute channel
                elif rel < 10:
                    col = stn[3] if not is_right else stn[2]
                else:
                    col = stn[1]
                c.px(x, y, col)
        # Gold temple band & glowing blue rune plaque on each pillar
        c.hline(px0 + 1, px1 - 1, 18, cha[6])
        c.outline_rect(px0 + 4, 25, px0 + 9, 31, kur[0])
        c.rect(px0 + 5, 26, px0 + 8, 30, kaw[1])
        c.vline(px0 + 6, 27, 29, tel[5])

    # Monumental 3/4 Ancient Stone Lintel & Crumbling Right Cornice (x=2..60, y=3..18)
    # 3/4 Top Lintel Slab Plane (y=3..8) — upper-right x=43..54 has a crumbled missing notch!
    for y in range(3, 9):
        for x in range(3, 60):
            if 41 + (y - 3) <= x <= 53 - (y - 3):
                continue  # crumbled missing stone chunk in upper-right cornice!
            if y == 3 or x in (3, 59):
                c.px(x, y, kur[0])
            else:
                c.px(x, y, stn[5] if y <= 5 else stn[4])

    # Lintel Front Entablature Frieze (x=2..60, y=9..17)
    for y in range(9, 18):
        for x in range(2, 61):
            if y <= 11 and 44 <= x <= 50:
                continue  # jagged fracture notch extending into top of frieze
            if x in (2, 60) or y in (9, 17):
                c.px(x, y, kur[0])
            else:
                is_joint = (x in (16, 27, 36, 47))
                c.px(x, y, kur[1] if is_joint else (kaw[3] if x < 34 else kaw[2]))

    # Ornate Center Keystone Block with Glowing Blue Double-Dungeon Emblem (x=27..36, y=7..19)
    c.outline_rect(27, 7, 36, 19, kur[0])
    c.rect(28, 8, 35, 10, stn[5])
    c.rect(28, 11, 35, 18, kaw[2])
    c.outline_rect(29, 12, 34, 17, cha[5])
    c.rect(30, 13, 33, 16, tel[5])
    c.rect(31, 14, 32, 15, wht[6])
    c.px(31, 13, gls[6])

    # Diagonal fracture cracks on right lintel & fallen stone rubble blocks at right base (x=51..62, y=38..45)
    c.line(42, 9, 46, 15, kur[0])
    c.line(51, 10, 48, 16, kur[0])
    c.outline_rect(53, 39, 62, 45, kur[0])
    c.rect(54, 40, 61, 41, stn[4])
    c.rect(54, 42, 61, 44, stn[2])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w03-tmp-cnd (2x3, 32x48, Class A)
# 신전 다단 촛대 기둥
# ---------------------------------------------------------------------------
def draw_blue_candle(c: Canvas, cx: int, y_cup: int, wax_h: int) -> None:
    """Draw one wrought-iron sconce cup, ivory wax candle, and pale-blue spectral flame."""
    kur = R["kuro"]
    cha = R["cha"]
    kin = R["kinari"]
    crm = R["cream"]
    blu = R["blue"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]

    # Iron & bronze drip-pan sconce cup at y_cup..y_cup+1
    c.hline(cx - 2, cx + 2, y_cup, cha[6])
    c.hline(cx - 1, cx + 1, y_cup + 1, kur[1])
    # Wax candle stick rising above cup
    y_wax_top = y_cup - wax_h
    for y in range(y_wax_top, y_cup):
        c.px(cx - 1, y, crm[6])
        c.px(cx, y, kin[4])
        c.px(cx + 1, y, kin[2])
    # Spectral Pale-Blue Flame (4px tall above wax)
    c.px(cx, y_wax_top - 1, wht[6])
    c.px(cx, y_wax_top - 2, gls[6])
    c.px(cx - 1, y_wax_top - 2, tel[5])
    c.px(cx + 1, y_wax_top - 2, blu[4])
    c.px(cx, y_wax_top - 3, tel[5])
    c.px(cx, y_wax_top - 4, blu[4])


def make_tmp_cnd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    cha = R["cha"]

    c.shadow_under(6, 26, 43, 45, kur[0])

    # Ornate Tri-Footed Black Wrought-Iron Gothic Base (x=6..25, y=37..44)
    c.line(15, 37, 7, 44, kur[0])
    c.line(15, 36, 8, 43, ibu[4])
    c.line(16, 37, 24, 44, kur[0])
    c.line(16, 36, 23, 43, ibu[3])
    c.rect(14, 38, 17, 44, kur[1])  # front center claw foot
    c.vline(15, 38, 43, ibu[4])
    for fx in (6, 15, 23):
        c.rect(fx, 43, fx + 2, 44, cha[5])

    # Central Wrought-Iron Baluster Column with Bronze Knops (x=14..17, y=13..38)
    c.vline(15, 13, 38, ibu[5])
    c.vline(16, 13, 38, kur[1])
    for ky in (21, 29, 36):
        c.rect(13, ky, 18, ky + 1, kur[0])
        c.hline(14, 17, ky, cha[6])

    # Scrolling S-Curved Wrought-Iron Candelabra Arms (5 tiered branches!)
    # Outer wide lower arms reaching x=5 and x=26 (y_cup=19)
    c.line(15, 23, 8, 21, kur[1])
    c.line(8, 21, 5, 19, ibu[4])
    c.line(16, 23, 23, 21, kur[1])
    c.line(23, 21, 26, 19, ibu[3])
    # Scroll curls under outer arms
    c.px(9, 23, ibu[3])
    c.px(22, 23, kur[2])

    # Mid-inner arms reaching x=10 and x=21 (y_cup=15)
    c.line(15, 18, 10, 15, ibu[4])
    c.line(16, 18, 21, 15, ibu[3])

    # Draw 5 Stepped Temple Candles Flickering with Pale Blue Flames!
    draw_blue_candle(c, cx=5, y_cup=18, wax_h=4)
    draw_blue_candle(c, cx=26, y_cup=18, wax_h=4)
    draw_blue_candle(c, cx=10, y_cup=14, wax_h=4)
    draw_blue_candle(c, cx=21, y_cup=14, wax_h=4)
    draw_blue_candle(c, cx=15, y_cup=11, wax_h=5)

    return c


# ---------------------------------------------------------------------------
# 10. hg-w03-tmp-mos (4x2, 64x32, Class D, decal=true)
# 신전 바닥 룬 모자이크
# ---------------------------------------------------------------------------
def make_tmp_mos() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    tar = R["tarmac"]
    lan = R["lane"]
    til = R["tile"]
    gls = R["glass"]

    # Walkable low-contrast inlaid marble-and-slate ancient temple mosaic medallion (cx=31.5, cy=15.5)
    for y in range(2, 30):
        for x in range(3, 61):
            dx = (x - 31.5) / 27.5
            dy = (y - 15.5) / 13.0
            r2 = dx * dx + dy * dy
            if r2 > 1.0:
                continue

            # Concentric ancient Cartenon temple mosaic rings + 16px tessera joint grid
            is_tessera_seam = (x % 6 == 0) or (y % 4 == 0)
            if 0.86 <= r2 <= 1.0:
                col = tar[2] if is_tessera_seam else lan[2]
            elif 0.72 <= r2 < 0.86:
                # Outer inlaid rune ring (alternating calm pale-blue & slate tesserae)
                seg = ((x // 3) + (y // 2)) % 3
                col = til[4] if seg == 0 else (tar[2] if seg == 1 else til[3])
            elif 0.30 <= r2 < 0.72:
                # Dark slate field with 8-point geometric marble compass rays
                on_ray = (
                    abs(dx) < 0.08
                    or abs(dy) < 0.11
                    or abs(abs(dx) - abs(dy) * 0.95) < 0.09
                )
                if on_ray:
                    col = lan[4] if not is_tessera_seam else lan[3]
                else:
                    col = tar[2] if not is_tessera_seam else tar[1]
            elif 0.14 <= r2 < 0.30:
                col = gls[4] if (x + y) % 2 == 0 else til[4]
            else:
                # Central solar-eye mosaic medallion core
                col = lan[5] if r2 < 0.05 else til[3]
            c.px(x, y, col)

    # Subtle weathered hairline stone crack across mosaic (low-contrast tarmac[0])
    c.line(18, 7, 25, 14, tar[0])
    c.line(41, 19, 49, 25, tar[0])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w03-tmp-alt", 4, 3, "Class A", make_tmp_alt),
    ("hg-w03-tmp-sta", 3, 4, "Class A", make_tmp_sta),
    ("hg-w03-tmp-brz", 2, 3, "Class A", make_tmp_brz),
    ("hg-w03-tmp-tab", 3, 4, "Class A", make_tmp_tab),
    ("hg-w03-tmp-pil", 2, 4, "Class A", make_tmp_pil),
    ("hg-w03-tmp-swd", 2, 3, "Class A", make_tmp_swd),
    ("hg-w03-tmp-bwl", 3, 2, "Class B", make_tmp_bwl),
    ("hg-w03-tmp-arc", 4, 3, "Class A", make_tmp_arc),
    ("hg-w03-tmp-cnd", 2, 3, "Class A", make_tmp_cnd),
    ("hg-w03-tmp-mos", 4, 2, "Class D (decal)", make_tmp_mos),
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
    cell_w, cell_h = 300, 318
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG03 Dungeon Rift Dimensions - Batch hg03_b03 Double-Dungeon Giant Statue Temple (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(150, 166, 190, 255),
        )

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
