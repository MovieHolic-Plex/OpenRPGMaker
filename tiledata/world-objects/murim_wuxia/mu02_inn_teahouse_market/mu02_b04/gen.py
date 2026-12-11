#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu02_b04.

World: murim_wuxia / Wave: mu02_inn_teahouse_market / Batch: mu02_b04
Title: 명검 대장간·병기포·갑주 장인 공방 (10)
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
# 1. mu-w02-fge-furn — 64x48px (4x3, Class A)
# 붉은 불꽃 뿜는 돌 화덕·대형 풀무 — Stone-and-brick wuxia blacksmith forge
# glowing hot orange beside a wooden box bellows.
# ---------------------------------------------------------------------------
def make_fge_furn() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stn = R["stone"]
    kaw = R["kawara"]
    brk = R["brick"]
    aka = R["aka"]
    kur = R["kuro"]
    stl = R["steel"]
    org = R["orange"]
    red = R["red"]
    crm = R["cream"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    ced = R["cedar"]
    asp = R["asphalt"]

    # Ground contact shadow beneath stone forge plinth and wooden box bellows
    c.rect(3, 44, 41, 45, kur[0])
    c.hline(5, 40, 46, kur[1])
    c.rect(43, 43, 59, 44, kur[0])
    c.hline(45, 58, 45, kur[1])

    # --- Stepped Granite Foundation Plinth of Forge (x=2..41, y=40..44) ---
    c.rect(2, 40, 41, 44, stn[0])
    c.px(2, 40, None)
    c.px(41, 40, None)
    c.hline(3, 40, 41, stn[5])  # 3/4 top curb highlight
    c.hline(3, 14, 41, stn[6])
    c.rect(3, 42, 40, 43, stn[2])
    for jx in (9, 16, 28, 35):
        c.vline(jx, 41, 43, stn[0])
        c.px(jx + 1, 42, stn[4])

    # --- Main Stone-and-Brick Forge Hearth Body (x=3..40, y=18..40) ---
    c.rect(3, 18, 40, 40, stn[0])
    c.px(3, 18, None)
    c.px(40, 18, None)

    # 3/4 Top Hearth Deck (x=4..39, y=19..29) — chiseled granite slab rim framing sunken fire-pit
    c.rect(4, 19, 39, 29, stn[3])
    c.hline(5, 38, 19, stn[5])
    c.hline(5, 16, 19, stn[6])
    c.vline(4, 20, 29, stn[5])
    c.vline(5, 20, 28, stn[4])
    c.vline(39, 20, 29, stn[2])
    c.hline(4, 39, 29, stn[4])  # front top bevel of hearth table
    # Slab joints on 3/4 hearth deck
    c.hline(4, 9, 24, stn[1])
    c.hline(34, 39, 24, stn[1])
    c.vline(11, 27, 29, stn[1])
    c.vline(31, 27, 29, stn[1])

    # Front Vertical Kiln-Brick & Bluestone Quoin Wall (x=4..39, y=30..40)
    c.rect(4, 30, 39, 39, brk[2])
    c.hline(4, 39, 30, stn[1])  # under-lip shadow below granite deck
    # Running-bond kiln brick courses with warm heat tint near center
    for by in range(31, 40):
        is_seam = (by - 31) % 3 == 2
        if is_seam:
            c.hline(8, 35, by, dwd[1])
        else:
            row_idx = (by - 31) // 3
            offset = 3 if row_idx % 2 == 1 else 0
            for bx in range(8, 36):
                if (bx + offset) % 6 == 0:
                    c.px(bx, by, dwd[1])
                else:
                    dist_mid = abs(bx - 22)
                    if dist_mid < 8:
                        c.px(bx, by, aka[4] if (by - 31) % 3 == 0 else brk[3])
                    else:
                        c.px(bx, by, brk[3] if bx < 22 else brk[1])

    # Heavy Chiseled Bluestone Corner Quoins (left x=4..8, right x=35..39)
    for qx, is_left in ((4, True), (35, False)):
        for qy in (31, 34, 37):
            w_extra = 1 if qy == 34 else 0
            x_a = qx if is_left else qx - w_extra
            x_b = qx + 3 + w_extra if is_left else qx + 4
            c.rect(x_a, qy, x_b, qy + 2, kaw[0])
            c.rect(x_a + 1, qy, x_b - 1, qy + 1, kaw[4] if is_left else kaw[3])
            if is_left:
                c.px(x_a + 1, qy, kaw[5])
            else:
                c.px(x_b - 1, qy + 1, kaw[1])

    # Iron Reinforcement Tie-Bar across front brickwork (y=32)
    c.hline(9, 34, 32, kur[1])
    c.px(10, 32, stl[4])
    c.px(33, 32, kur[2])

    # Lower Arched Draft & Glowing Ash-Pit Alcove (x=15..28, y=34..43)
    c.rect(15, 35, 28, 43, stn[0])
    c.hline(16, 27, 34, stn[0])
    # Stone arch voussoirs
    c.hline(16, 27, 35, stn[4])
    c.vline(15, 36, 43, stn[3])
    c.vline(28, 36, 43, stn[1])
    # Dark soot interior + warm fallen ember glow on ash floor
    c.rect(16, 36, 27, 43, kur[0])
    c.hline(17, 26, 36, red[0])
    c.rect(17, 40, 26, 42, red[1])
    c.hline(19, 24, 41, org[2])
    c.px(21, 41, org[4])
    c.px(22, 41, org[3])
    c.hline(16, 27, 43, stn[2])  # ash-pit threshold sill

    # --- 3/4 Corbeled Brick Hood & Stone Flue Chimney (x=9..34, y=2..20) ---
    # Upper square stone chimney stack (x=14..29, y=2..10)
    c.rect(14, 2, 29, 10, stn[0])
    c.px(14, 2, None)
    c.px(29, 2, None)
    # 3/4 Top Flue Rim (y=3..5) showing open dark soot chimney mouth
    c.rect(15, 3, 28, 5, stn[5])
    c.hline(15, 23, 3, stn[6])
    c.rect(17, 3, 26, 4, kur[0])  # open flue throat
    c.px(20, 4, org[2])  # rising ember spark in flue
    c.px(23, 3, org[3])
    # Chimney vertical masonry neck (y=6..10) + forged iron collar band
    c.rect(15, 6, 28, 9, brk[3])
    c.vline(15, 6, 9, brk[4])
    c.vline(16, 6, 9, aka[4])
    c.vline(27, 6, 9, brk[1])
    c.vline(28, 6, 9, brk[0])
    c.hline(14, 29, 8, kur[1])
    c.hline(15, 22, 8, stl[3])
    c.px(16, 8, stl[5])

    # Sloped Corbeled Brick Forge Hood Canopy (x=9..34, y=10..19)
    for hy in range(10, 17):
        step = (hy - 10) // 2 + 1
        lx = max(9, 14 - step * 2)
        rx = min(34, 29 + step * 2)
        c.hline(lx, rx, hy, brk[0])
        c.hline(lx + 1, rx - 1, hy, brk[3])
        c.px(lx + 1, hy, aka[5])  # top-left lit corbel shoulder
        c.px(lx + 2, hy, aka[4])
        c.px(rx - 1, hy, brk[1])
        if hy % 2 == 1:
            c.hline(lx + 2, rx - 2, hy, brk[2])

    # Bluestone Hood Mantel Lintels & Open Fire-Mouth Arch (x=10..33, y=14..20)
    c.rect(10, 14, 33, 16, kaw[0])
    c.hline(11, 32, 14, kaw[5])
    c.hline(11, 20, 14, kaw[6])
    # Firelight orange bounce on underside of hood arch lip (y=15..16)
    c.hline(11, 32, 15, kaw[3])
    c.hline(14, 29, 16, org[2])
    c.hline(18, 25, 16, org[4])
    # Left & right rear hood cheek pillars resting on hearth deck (y=16..20)
    c.rect(10, 16, 13, 20, stn[0])
    c.rect(11, 16, 12, 19, stn[4])
    c.rect(30, 16, 33, 20, stn[0])
    c.rect(31, 16, 32, 19, stn[2])
    # Dark soot-blackened inner hood backwall (x=14..29, y=17..20)
    c.rect(14, 17, 29, 20, kur[0])
    c.hline(15, 28, 17, red[0])

    # --- Sunken Charcoal Bed, Roaring Amber-Orange Fire & Heating Sword Billet (x=9..34, y=13..28) ---
    # Sunken charcoal basin rim (x=9..34, y=20..27)
    c.ellipse(21.5, 23.8, 12.8, 4.2, kur[0])
    c.ellipse(21.5, 24.0, 11.6, 3.5, kur[1])
    # Outer ring of chunky black charcoal lumps
    coal_pts = [
        (11, 23, kur[3]), (12, 22, kur[2]), (13, 25, asp[2]), (14, 26, kur[2]),
        (31, 23, kur[2]), (32, 24, kur[3]), (30, 26, asp[1]), (28, 27, kur[2]),
        (16, 27, kur[2]), (25, 27, kur[1]),
    ]
    for cx_p, cy_p, ccol in coal_pts:
        c.px(cx_p, cy_p, ccol)
        c.px(cx_p + 1, cy_p, kur[1])

    # Concentric glowing ember & molten coal zones
    c.ellipse(21.5, 23.8, 9.2, 2.9, red[1])
    c.ellipse(21.5, 23.8, 7.8, 2.5, brk[4])
    c.ellipse(21.5, 23.6, 6.4, 2.1, org[2])
    c.ellipse(21.5, 23.5, 5.0, 1.7, org[4])
    c.ellipse(21.5, 23.4, 3.2, 1.2, org[5])
    c.hline(20, 23, 23, crm[6])  # white-hot blast core!

    # Roaring Jagged Flame Tongues licking up into the hood mouth (y=13..23)
    # Center main flame tongue (x=20..24, y=13..22)
    c.vline(22, 13, 22, org[3])
    c.vline(21, 15, 22, org[4])
    c.vline(23, 16, 22, org[4])
    c.vline(22, 16, 22, org[5])
    c.vline(22, 19, 22, crm[6])
    c.px(21, 14, red[3])
    c.px(23, 15, org[2])
    # Left dancing flame tongue (x=16..19, y=16..23)
    c.vline(18, 16, 22, org[3])
    c.vline(17, 18, 23, red[2])
    c.vline(19, 18, 22, org[4])
    c.vline(18, 19, 22, org[5])
    # Right dancing flame tongue (x=25..28, y=15..23)
    c.vline(26, 15, 22, org[3])
    c.vline(25, 17, 22, org[4])
    c.vline(27, 18, 23, red[2])
    c.vline(26, 18, 22, org[5])
    # Floating bright forge sparks inside dark hood
    c.px(16, 18, org[5])
    c.px(24, 14, org[5])
    c.px(28, 17, org[4])

    # Half-buried Glowing Sword Billet & Iron Tang Handle jutting out front-left (x=6..21, y=23..28)
    # Cool iron tongs/tang handle resting across left granite rim (x=6..12, y=26..28)
    c.line(6, 28, 13, 25, kur[0])
    c.line(6, 27, 13, 24, stl[3])
    c.px(6, 27, stl[5])
    c.px(7, 27, stl[4])
    # Heating blade billet buried diagonally into white-hot coals (x=13..21, y=23..25)
    c.px(13, 25, red[2])
    c.px(14, 25, org[3])
    c.px(15, 24, org[4])
    c.px(16, 24, org[5])
    c.px(17, 24, org[5])
    c.px(18, 23, crm[6])
    c.px(19, 23, crm[6])
    c.px(20, 23, org[5])

    # --- Forged Iron Tuyere Blast Pipe connecting Bellows to Forge (x=39..44, y=27..31) ---
    c.rect(39, 27, 44, 31, kur[0])
    c.hline(39, 44, 28, stl[4])  # top-left metallic pipe sheen
    c.hline(39, 44, 29, kur[3])
    c.hline(39, 44, 30, kur[1])
    # Brass/iron bolted flange collar where tuyere enters forge masonry
    c.vline(40, 26, 31, kur[0])
    c.vline(41, 27, 30, org[4])
    c.px(41, 27, org[5])

    # --- Right: Traditional Chinese Wooden Piston Box Bellows (목제 풍상, x=43..62, y=19..44) ---
    # Sturdy darkwood trestle skids (x=44..47 and x=53..56, y=39..44)
    for sx in (44, 53):
        c.rect(sx, 39, sx + 3, 43, dwd[0])
        c.rect(sx + 1, 40, sx + 2, 42, flw[2])
        c.px(sx + 1, 40, flw[3])

    # Main rectangular seasoned hardwood air-chamber box (x=43..57, y=19..40)
    c.rect(43, 19, 57, 40, dwd[0])
    c.px(43, 19, None)
    c.px(57, 19, None)

    # 3/4 Top Plank Lid of Box Bellows (x=44..56, y=20..26)
    c.rect(44, 20, 56, 26, cha[5])
    c.hline(44, 55, 20, cha[7])  # crisp top-left hardwood highlight
    c.vline(44, 20, 26, cha[6])
    c.hline(44, 56, 23, wod[3])  # horizontal lid plank joint
    c.hline(44, 56, 24, cha[6])
    c.hline(44, 56, 26, cha[4])

    # Front Vertical Paneled Side of Box Bellows (x=44..56, y=27..39)
    c.rect(44, 27, 56, 39, cha[3])
    c.hline(44, 56, 27, flw[2])  # overhang lip shadow under lid
    # Two recessed air-chamber frames + clapper valve slots
    for px0 in (45, 51):
        c.rect(px0, 29, px0 + 4, 37, wod[2])
        c.vline(px0 + 4, 29, 37, cha[4])
        c.hline(px0, px0 + 4, 37, cha[4])
        # Intake flapper valve dark slot
        c.hline(px0 + 1, px0 + 3, 33, dwd[0])
        c.px(px0 + 2, 32, org[4])  # brass valve pin

    # Forged-iron corner bindings & center vertical strap on bellows box
    for ix in (44, 50, 56):
        c.vline(ix, 20, 21, kur[2])
        c.px(ix, 20, stl[4])
        c.vline(ix, 27, 28, kur[1])
        c.vline(ix, 38, 39, kur[1])
    c.vline(50, 20, 39, kur[1])
    c.vline(50, 20, 26, kur[3])
    c.px(50, 21, stl[5])
    c.px(50, 30, stl[4])
    c.px(50, 36, stl[4])

    # Piston Push-Pull Rod & Vertical Hardwood T-Handle protruding right (x=57..62, y=25..34)
    # Iron stuffing-box collar on right end of bellows
    c.rect(57, 28, 58, 32, kur[0])
    c.vline(57, 29, 31, stl[4])
    # Polished horizontal wooden piston shaft (x=58..60, y=29..31)
    c.rect(58, 29, 60, 31, dwd[0])
    c.hline(58, 60, 30, cha[7])
    # Vertical T-handle grip bar (x=60..62, y=25..35)
    c.rect(60, 25, 62, 35, dwd[0])
    c.vline(61, 26, 34, cha[6])
    c.px(61, 26, cha[7])
    c.px(61, 27, cha[7])
    c.px(61, 34, cha[4])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w02-fge-anvl — 32x32px (2x2, Class A)
# 통나무 위 육중한 무쇠 모루·망치 — Heavy forged iron anvil mounted on an oak
# stump with tongs and glowing blank.
# ---------------------------------------------------------------------------
def make_fge_anvl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    org = R["orange"]
    red = R["red"]
    crm = R["cream"]

    # Ground contact shadow beneath oak stump roots and hammerhead
    c.ellipse(15.5, 28.0, 12.8, 2.8, kur[0])
    c.hline(5, 26, 30, kur[1])

    # --- Seasoned Oak Stump Base (x=4..27, y=14..29) ---
    # Flared root spurs gripping forge floor at base (y=25..29)
    c.rect(4, 26, 7, 28, dwd[0])
    c.px(5, 27, flw[3])
    c.px(6, 26, flw[4])
    c.rect(24, 26, 27, 28, dwd[0])
    c.px(25, 27, wod[2])

    # Cylindrical rugged oak stump trunk (x=6..25, y=16..28)
    for y in range(16, 29):
        c.px(6, y, dwd[0])
        c.px(25, y, dwd[0])
        for x in range(7, 25):
            if x <= 9:
                col = flw[3]
            elif x <= 12:
                col = flw[4]  # warm top-left lit bark
            elif x <= 16:
                col = cha[4]
            elif x <= 19:
                col = wod[3]
            elif x <= 22:
                col = wod[2]
            else:
                col = dwd[2]
            # Craggy vertical oak bark fissures
            if x in (10, 15, 20) and (y + x) % 4 != 0:
                col = wod[2] if x == 10 else dwd[1]
            c.px(x, y, col)

    # Rounded front bottom contour of oak stump (y=28..29)
    c.hline(7, 24, 28, dwd[1])
    c.hline(9, 22, 29, dwd[0])

    # Heavy riveted wrought-iron binding hoop around oak stump (y=22..23)
    c.rect(6, 22, 25, 23, kur[0])
    c.hline(7, 24, 22, kur[3])
    c.hline(8, 13, 22, stl[4])
    c.px(10, 22, stl[5])
    c.hline(7, 24, 23, kur[2])
    for rx in (9, 15, 21):
        c.px(rx, 22, stl[6] if rx < 16 else stl[4])
        c.px(rx, 23, kur[1])

    # 3/4 Cut Oak End-Grain Top Face (cx=15.5, cy=16.0, rx=9.6, ry=3.2)
    c.ellipse(15.5, 16.0, 9.8, 3.3, dwd[0])
    c.ellipse(15.5, 16.0, 8.8, 2.5, ced[4])
    c.hline(8, 18, 14, ced[6])  # bright top-left cut-wood rim
    c.hline(7, 21, 15, cha[6])
    c.hline(9, 22, 17, cha[5])
    # Concentric heartwood rings & radial check crack on oak face
    c.px(8, 16, cha[7])
    c.px(22, 16, cha[4])
    c.px(14, 18, wod[3])

    # --- Heavy Forged-Iron Blacksmith Anvil (x=2..28, y=5..17) ---
    # Cast shadow of anvil base onto cut oak top
    c.hline(8, 23, 17, dwd[1])

    # Flared forged-iron anvil base feet + U-staple hold-downs (x=8..23, y=13..16)
    c.rect(8, 13, 23, 16, kur[0])
    c.hline(9, 14, 14, stl[3])
    c.hline(15, 22, 14, kur[3])
    c.hline(9, 22, 15, kur[2])
    # Arched recessed bridge gap between front anvil toes
    c.rect(14, 15, 17, 16, dwd[1])
    # Iron hold-down staples driven into stump
    for sx in (9, 22):
        c.vline(sx, 14, 17, kur[0])
        c.px(sx, 15, stl[4])

    # Narrowed forged iron anvil waist (x=10..21, y=10..13)
    c.rect(10, 10, 21, 13, kur[0])
    c.rect(11, 10, 20, 12, kur[2])
    c.rect(11, 11, 14, 12, stl[3])  # top-left metallic bounce on waist
    c.hline(11, 20, 10, kur[1])     # deep shadow under overhanging face

    # Pointed Conical Left Anvil Horn (x=1..9, y=6..11)
    c.hline(5, 9, 6, kur[0])
    c.hline(3, 9, 7, kur[0])
    c.hline(1, 9, 8, kur[0])
    c.hline(2, 9, 9, kur[0])
    c.hline(4, 9, 10, kur[0])
    c.hline(7, 9, 11, kur[0])
    # Rounded metallic shading along conical horn
    c.hline(5, 8, 7, cwh[4])  # gleaming upper spine of horn
    c.px(3, 8, cwh[4])
    c.px(2, 8, stl[5])
    c.hline(4, 8, 8, stl[5])
    c.hline(4, 8, 9, stl[3])
    c.hline(7, 8, 10, kur[2])

    # Squared Overhanging Right Heel (x=21..29, y=5..10)
    c.rect(21, 5, 29, 10, kur[0])
    c.px(29, 10, None)

    # 3/4 Flat Hardened-Steel Working Face (x=8..28, y=5..9)
    c.rect(8, 5, 28, 9, kur[0])
    # Planar top steel surface (x=9..27, y=6..8)
    c.rect(9, 6, 27, 8, stl[5])
    c.hline(9, 25, 6, cwh[5])  # razor-crisp top-left steel bevel gleam
    c.hline(9, 15, 7, stl[6])
    c.hline(9, 27, 8, stl[4])
    # Front vertical chamfered cheek of anvil face (y=9)
    c.hline(9, 27, 9, kur[3])
    c.hline(9, 14, 9, stl[3])
    # Square Hardy hole & round Pritchel hole on right heel
    c.px(24, 7, kur[0])
    c.px(25, 7, kur[0])
    c.px(27, 7, kur[1])

    # --- Glowing Forged Sword Blank + Blacksmith Tongs atop Anvil Face ---
    # Glowing amber-to-white-hot sword blank lying diagonally (x=12..22, y=6..8)
    c.px(12, 8, red[2])
    c.px(13, 8, org[3])
    c.px(14, 7, org[4])
    c.px(15, 7, org[5])
    c.px(16, 7, crm[6])  # white-hot hammered core
    c.px(17, 7, crm[6])
    c.px(18, 7, org[5])
    c.px(19, 7, org[5])
    c.px(20, 6, org[4])
    c.px(21, 6, org[3])
    # Warm orange glow reflected onto adjacent steel face
    c.px(16, 8, org[3])
    c.px(17, 8, org[3])

    # Long Forged-Iron Tongs gripping the hot blank from front-left (x=3..12, y=7..14)
    c.rect(10, 7, 12, 9, kur[0])   # tong jaws clamping tang
    c.px(11, 8, stl[4])
    c.line(10, 9, 4, 13, kur[0])   # upper tong rein
    c.line(10, 8, 4, 12, stl[4])
    c.line(11, 10, 5, 14, kur[0])  # lower tong rein
    c.line(11, 9, 6, 13, kur[3])
    c.px(9, 9, stl[6])             # bright rivet at tong hinge

    # --- Heavy Cross-Peen Blacksmith Hammer leaning at front-right (x=19..29, y=14..29) ---
    # Polished hickory handle leaning diagonally up-right (from head at (22,26) to grip at (28,15))
    c.line(22, 26, 28, 15, dwd[0])
    c.line(24, 26, 29, 16, dwd[0])
    c.line(23, 26, 28, 16, cha[6])
    c.px(28, 15, cha[7])  # lit top end of hammer handle
    c.px(27, 17, cha[7])
    # Heavy forged steel cross-peen hammerhead resting on floor at bottom-right (x=19..26, y=24..28)
    c.rect(19, 24, 26, 28, kur[0])
    c.rect(20, 25, 25, 27, stl[3])
    c.hline(20, 24, 25, stl[5])    # lit top plane of steel hammerhead
    c.px(20, 25, cwh[4])           # specular corner of striking face
    c.vline(20, 25, 27, stl[4])    # flat square striking face on left
    c.vline(25, 25, 27, kur[2])    # tapered wedge peen on right
    c.px(23, 25, cha[5])           # wedged wooden eye tenon in top of hammerhead

    return c


# ---------------------------------------------------------------------------
# 3. mu-w02-fge-qun — 32x32px (2x2, Class A)
# 달군 검 식히는 나무 담금질 수조 — Hoop-bound oak quenching trough rising with
# wisps of white steam.
# ---------------------------------------------------------------------------
def make_fge_qun() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    tea = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    org = R["orange"]
    red = R["red"]
    kaw = R["kawara"]

    # Ground contact shadow + dark spilled water droplets around base
    c.ellipse(15.5, 27.8, 13.0, 3.0, kur[0])
    c.hline(6, 25, 30, kur[1])
    c.px(3, 28, kaw[1])
    c.px(4, 29, gls[1])
    c.px(27, 29, kaw[1])

    # --- Hoop-Bound Oval Oak Quenching Tub Body (x=3..28, y=10..28) ---
    for y in range(13, 28):
        # Slight barrel taper toward bottom
        inset = 1 if y >= 25 else 0
        lx = 3 + inset
        rx = 28 - inset
        # Curved front bottom drop (+0..+2px) across width
        c.px(lx, y, dwd[0])
        c.px(rx, y, dwd[0])
        for x in range(lx + 1, rx):
            # Individual vertical oak staves separated every 3px
            if x in (7, 10, 13, 16, 19, 22, 25):
                col = wod[1] if x > 16 else wod[2]
            elif x <= 7:
                col = cha[5]
            elif x <= 11:
                col = cha[6]  # top-left lit wet oak staves
            elif x <= 15:
                col = flw[4]
            elif x <= 19:
                col = flw[3]
            elif x <= 23:
                col = wod[3]
            else:
                col = wod[2] if x < 26 else dwd[2]
            c.px(x, y, col)

    # Curved oval bottom outline of oak tub (y=27..29)
    c.hline(5, 26, 27, dwd[1])
    c.hline(6, 25, 28, dwd[0])
    c.hline(10, 21, 29, dwd[0])
    c.hline(10, 16, 28, flw[2])
    c.hline(17, 21, 28, wod[1])

    # Two Heavy Riveted Forged-Iron Hoops curving slightly with 3/4 barrel contour
    for hy_base in (18, 23):
        for x in range(3, 29):
            if hy_base == 23 and x in (3, 28):
                continue
            curve = 1 if 9 <= x <= 22 else 0
            yy = hy_base + curve
            c.px(x, yy - 1, kur[0])
            c.px(x, yy + 1, kur[0])
            if x in (3, 4, 27, 28):
                hcol = kur[1]
            elif x <= 11:
                hcol = stl[4]
            elif x <= 18:
                hcol = kur[3]
            else:
                hcol = kur[2]
            c.px(x, yy, hcol)
        # Bright forged-iron rivets on hoops
        for rx_p in (8, 14, 20, 24):
            ry_p = hy_base + (1 if 9 <= rx_p <= 22 else 0)
            c.px(rx_p, ry_p, stl[6] if rx_p <= 14 else stl[4])

    # --- 3/4 Oval Thick Oak Stave Rim & Quenching Water Basin (cx=15.5, cy=13.2) ---
    c.ellipse(15.5, 13.2, 12.6, 4.6, dwd[0])
    # Thick wooden stave top rim bevel
    c.ellipse(15.5, 13.2, 11.6, 3.8, cha[5])
    for x in range(5, 22):
        for y in range(9, 13):
            dx = (x - 15.5) / 11.6
            dy = (y - 13.2) / 3.8
            if 0.58 <= dx * dx + dy * dy <= 1.0:
                c.px(x, y, ced[6] if x < 16 else cha[6])

    # Recessed dark inner oak wall visible along rear lip (1..2px above water level)
    c.ellipse(15.5, 13.5, 10.4, 3.0, dwd[1])
    c.hline(8, 22, 11, wod[1])

    # Deep Dark Blue-Teal Quenching Water Surface (cx=15.5, cy=14.0, rx=10.0, ry=2.6)
    c.ellipse(15.5, 14.0, 10.0, 2.6, gls[1])
    c.ellipse(15.5, 14.1, 8.6, 2.1, gls[2])
    c.ellipse(14.5, 14.0, 6.2, 1.5, tea[2])

    # Boiling Concentric Water Ripples + Submerged Glowing Blade Heat-Hiss at (17, 14)
    c.ellipse(17.0, 14.0, 4.2, 1.4, gls[4])
    c.ellipse(17.0, 14.0, 2.6, 0.9, gls[6])
    c.px(16, 14, org[4])  # cherry-orange thermal glow right under water surface!
    c.px(17, 14, org[5])
    c.px(15, 14, red[3])
    c.px(18, 13, cwh[5])  # bubbling hiss foam
    c.px(15, 15, gls[5])
    c.px(11, 14, gls[4])  # secondary ripple arc on left

    # Front wooden rim overlap cleanly framing the water basin
    for x in range(6, 26):
        dy_front = int(round(13.2 + 3.6 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 11.4) ** 2))))
        c.px(x, dy_front, cha[5] if x < 17 else flw[3])
        c.px(x, dy_front + 1, dwd[0])

    # --- Freshly Plunged Wuxia Jian Hilt & Guard Jutting Diagonally Above Water (x=17..27, y=3..14) ---
    # Short exposed steel blade throat entering water at (17..19, 11..13)
    c.line(17, 13, 20, 10, stl[0])
    c.px(18, 13, cwh[5])
    c.px(18, 12, cwh[5])
    c.px(19, 12, stl[4])
    c.px(19, 11, cwh[5])
    # Ornate golden-brass crossguard angled at (19..23, 8..12)
    c.line(18, 9, 23, 12, dwd[0])
    c.line(19, 9, 22, 11, org[5])
    c.px(19, 8, org[5])
    c.px(23, 11, org[3])
    # Crimson cord-wrapped sword grip rising to upper-right (21..26, 4..9)
    c.line(20, 9, 25, 4, dwd[0])
    c.line(22, 10, 27, 5, dwd[0])
    c.line(21, 9, 26, 4, red[3])
    c.px(22, 8, cha[5])
    c.px(24, 6, cha[5])
    # Brass pommel & dangling crimson tassel at (26..28, 3..7)
    c.rect(25, 3, 27, 5, dwd[0])
    c.px(26, 4, org[5])
    c.px(27, 4, org[4])
    c.px(28, 5, red[4])
    c.px(28, 6, red[3])
    c.px(28, 7, red[2])

    # --- Crisp Wisps of White Steam Curling Upward (x=7..18, y=1..13, 100% binary opaque) ---
    # Primary tall S-curling steam plume rising from sword entry point (x=13..18, y=1..12)
    steam_main = [
        # Base puff above boiling water (y=10..12)
        (15, 12, cwh[3]), (16, 12, whi[5]), (17, 12, cwh[4]),
        (14, 11, cwh[4]), (15, 11, whi[6]), (16, 11, whi[5]),
        (13, 10, cwh[3]), (14, 10, whi[6]), (15, 10, whi[5]),
        # Mid curl swinging left then right (y=5..9)
        (13, 9, whi[5]), (14, 9, whi[6]), (15, 9, cwh[3]),
        (14, 8, whi[6]), (15, 8, whi[5]), (16, 8, cwh[3]),
        (15, 7, whi[6]), (16, 7, whi[5]), (17, 7, cwh[3]),
        (15, 6, cwh[4]), (16, 6, whi[6]), (17, 6, whi[4]),
        (14, 5, whi[6]), (15, 5, whi[5]), (16, 5, cwh[3]),
        # Upper delicate wisp tip (y=1..4)
        (13, 4, whi[6]), (14, 4, whi[5]),
        (13, 3, whi[5]), (14, 3, cwh[3]),
        (14, 2, whi[6]), (15, 2, cwh[4]),
        (15, 1, cwh[3]),
    ]
    # Secondary smaller steam wisp curling on the left (x=7..11, y=4..12)
    steam_left = [
        (10, 12, cwh[3]), (11, 12, whi[5]),
        (9, 11, whi[5]), (10, 11, whi[6]),
        (8, 10, cwh[3]), (9, 10, whi[6]), (10, 10, cwh[4]),
        (8, 9, whi[6]), (9, 9, whi[4]),
        (9, 8, whi[6]), (10, 8, cwh[3]),
        (9, 7, whi[5]), (10, 7, whi[4]),
        (8, 6, whi[6]), (9, 6, cwh[3]),
        (8, 5, cwh[4]),
        (9, 4, cwh[3]),
    ]
    for sx_p, sy_p, scol in steam_main + steam_left:
        c.px(sx_p, sy_p, scol)

    return c


# ---------------------------------------------------------------------------
# 4. mu-w02-fge-rack — 48x32px (3x2, Class A)
# 명검·보도 전시용 붉은 비단 칼거치대 — Ornate lacquered display stand showcasing
# three masterwork jian and dao blades.
# ---------------------------------------------------------------------------
def make_fge_rack() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    brk = R["brick"]
    aka = R["aka"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    crm = R["cream"]
    kur = R["kuro"]
    stl = R["steel"]
    kaw = R["kawara"]
    cwh = R["coolwhite"]
    whi = R["white"]
    tea = R["teal"]
    mid = R["midori"]

    # Ground contact shadow beneath ornate carved display stand
    c.rect(5, 28, 42, 29, kur[0])
    c.hline(7, 40, 30, kur[1])

    # --- Ornate Rosewood & Vermilion-Lacquer Base Pedestal (x=5..42, y=21..28) ---
    c.rect(5, 21, 42, 28, dwd[0])
    c.px(5, 21, None)
    c.px(42, 21, None)
    # Cutout arched center gap under front apron (x=11..36, y=27..28) leaving carved cabriole feet
    c.rect(11, 27, 36, 28, kur[0])
    # 3/4 Top Lacquered Plinth Deck (x=6..41, y=22..24)
    c.rect(6, 22, 41, 24, brk[2])
    c.hline(6, 41, 22, aka[4])  # top-left lacquer gleam
    c.hline(6, 18, 22, aka[5])
    # Front Carved Apron & Corner Cloud Feet (y=25..27)
    c.rect(6, 25, 41, 26, dwd[1])
    c.hline(7, 40, 25, brk[1])
    # Gold-brass corner scroll mounts on left & right feet
    for fx in (6, 40):
        c.px(fx, 25, org[5])
        c.px(fx + 1, 25, org[4])
        c.px(fx, 26, org[4])
        c.px(fx, 27, org[3])

    # --- Plush Crimson Silk Brocade Runner Draped Over Center of Stand (x=17..30, y=13..28) ---
    c.rect(17, 13, 30, 27, red[0])
    # 3/4 Sloped & top draped silk runner surface (y=14..24)
    c.rect(18, 14, 29, 24, red[2])
    c.vline(18, 14, 27, org[4])  # left golden brocade trim border
    c.vline(29, 14, 27, org[3])  # right golden brocade trim border
    c.vline(19, 14, 24, red[3])  # silk sheen
    # Front hanging silk flap cascading over the plinth edge (y=24..27)
    c.rect(19, 25, 28, 27, red[1])
    c.hline(19, 28, 24, red[4])  # crisp highlight at front fold edge!
    c.hline(18, 29, 27, org[4])  # golden fringe hem at bottom
    # Embroidered golden lotus/diamond emblem in center of silk runner
    c.px(23, 22, org[5])
    c.px(24, 22, org[4])
    c.px(23, 23, org[4])
    c.px(24, 23, org[5])

    # --- Stepped Left & Right Carved Dragon-Scroll Cradle Uprights (x=9..13, x=34..38, y=5..23) ---
    for ux, is_left in ((9, True), (34, False)):
        # Stepped 3/4 profile: back tier (y=6..23), mid tier (y=11..23), front tier (y=17..23)
        c.rect(ux + 1, 6, ux + 3, 23, dwd[0])
        c.rect(ux, 12, ux + 4, 23, dwd[0])
        c.vline(ux + 2, 7, 22, brk[3] if is_left else brk[2])
        c.vline(ux + 1, 13, 22, aka[4] if is_left else brk[3])
        c.vline(ux + 3, 13, 22, dwd[2])
        # Plush crimson velvet cradle pads at the 3 stepped blade notches (y=7, y=13, y=19)
        for ny in (7, 13, 19):
            c.hline(ux + 1, ux + 3, ny, red[3])
            c.px(ux + 2, ny + 1, red[2])

    # =========================================================================
    # TIER 1 (Top / Back, y=3..8): Masterwork Celestial Meteoric Jian (천외운철 명검)
    # =========================================================================
    # Hilt on left (x=3..11, y=4..7) + trailing crimson silk sword-tassel
    c.rect(3, 4, 10, 6, dwd[0])
    c.px(3, 5, org[5])  # golden lotus pommel
    c.px(4, 5, org[4])
    for gx in range(5, 10):
        c.px(gx, 5, red[3] if gx % 2 == 1 else dwd[2])  # diamond crimson silk grip
    # Trailing crimson tassel hanging from pommel (x=2..4, y=7..11)
    c.px(3, 7, org[4])
    c.px(3, 8, red[4])
    c.px(2, 9, red[3])
    c.px(3, 9, red[3])
    c.px(2, 10, red[2])
    c.px(3, 11, red[2])
    # Ornate golden dragon-wing Jian crossguard (x=10..12, y=3..7)
    c.rect(10, 3, 12, 7, dwd[0])
    c.vline(11, 3, 7, org[5])
    c.px(10, 4, org[4])
    c.px(12, 5, cha[7])
    c.px(10, 6, org[3])
    # Straight double-edged celestial blue-white steel Jian blade (x=13..44, y=4..6)
    c.rect(13, 4, 42, 6, kaw[0])
    c.hline(13, 42, 4, cwh[5])  # razor upper bevel gleam
    c.hline(13, 43, 5, whi[6])  # diamond central ridge
    c.hline(13, 42, 6, kaw[5])  # cold meteoric blue-steel lower bevel
    c.px(43, 4, kaw[0])
    c.px(43, 6, kaw[0])
    c.px(44, 5, cwh[5])         # needle-sharp jian point
    c.px(45, 5, kaw[0])

    # =========================================================================
    # TIER 2 (Middle, y=10..15): Masterwork Curved Wuxia Saber (백련 보도 / 雁翎刀)
    # =========================================================================
    # Hilt on right (x=36..45, y=10..14) for dynamic alternating presentation
    # Circular brass disc guard (x=36..37, y=9..14)
    c.rect(36, 9, 37, 14, dwd[0])
    c.vline(36, 10, 13, org[5])
    c.vline(37, 10, 13, org[3])
    # Braided cord saber grip curving slightly (x=38..42, y=11..13)
    c.rect(38, 10, 43, 13, dwd[0])
    for gx in range(38, 43):
        c.px(gx, 11, cha[6] if gx % 2 == 0 else dwd[2])
        c.px(gx, 12, cha[4] if gx % 2 == 0 else red[2])
    # Brass ring pommel + jade-green silk knot at right end (x=43..45, y=10..15)
    c.rect(43, 10, 45, 13, org[4])
    c.px(43, 10, org[5])
    c.px(44, 11, kur[0])  # open ring center
    c.px(44, 14, tea[4])
    c.px(45, 14, mid[5])
    c.px(45, 15, tea[3])
    # Single-edged curved saber blade sweeping left with upswept clipped point (x=3..35, y=10..14)
    for bx in range(5, 36):
        y_shift = -1 if bx <= 9 else 0
        c.px(bx, 10 + y_shift, stl[0])
        c.px(bx, 11 + y_shift, kaw[3])  # dark blued blood-fuller spine along top
        c.px(bx, 12 + y_shift, stl[5])  # polished steel flat
        c.px(bx, 13 + y_shift, cwh[5])  # razor-keen gleaming lower cutting edge!
        c.px(bx, 14 + y_shift, stl[1])
    # Upswept saber tip at left (x=3..5, y=9..12)
    c.px(4, 9, stl[0])
    c.px(3, 10, cwh[5])
    c.px(4, 10, whi[6])
    c.px(4, 11, cwh[5])
    c.px(3, 11, stl[0])

    # =========================================================================
    # TIER 3 (Front / Lower, y=16..21): Half-Drawn Gold & Crimson-Lacquer Scabbarded Blade
    # =========================================================================
    # Ivory/rayskin & crimson-bound hilt on left (x=4..10, y=17..20)
    c.rect(4, 17, 10, 20, dwd[0])
    c.px(4, 18, org[5])  # golden cloud pommel
    c.px(4, 19, org[4])
    for gx in range(5, 10):
        c.px(gx, 18, crm[5] if gx % 2 == 1 else red[3])
        c.px(gx, 19, crm[3] if gx % 2 == 1 else red[2])
    # Sculpted golden beast-head crossguard (x=10..11, y=16..21)
    c.rect(10, 16, 11, 21, dwd[0])
    c.vline(10, 17, 20, org[5])
    c.vline(11, 17, 20, org[4])
    c.px(10, 17, cha[7])
    # Half-drawn 5px flash of mirror-polished naked steel! (x=12..16, y=17..20)
    c.rect(12, 17, 16, 20, stl[0])
    c.hline(12, 16, 18, whi[6])
    c.hline(12, 16, 19, stl[5])
    # Ornate dark-crimson & gold-mounted masterwork scabbard (x=17..43, y=17..21)
    c.rect(17, 17, 43, 20, dwd[0])
    c.hline(18, 42, 18, mapl[3])  # top-lit crimson lacquer scabbard body
    c.hline(18, 42, 19, red[1])   # lower scabbard curve
    # Engraved gold-brass throat locket, twin suspension bands + jade slide, and chape
    for fx0, fx1 in ((17, 19), (25, 26), (32, 33), (40, 42)):
        c.hline(fx0, fx1, 18, org[5])
        c.hline(fx0, fx1, 19, org[3])
    c.hline(28, 30, 18, tea[4])   # carved jade scabbard belt-slide!
    c.px(29, 18, tea[5])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w02-fge-arm — 32x48px (2x3, Class A)
# 황동 찰갑·호심경 마네킹 갑주 거치대 — Timber armor stand displaying polished
# lamellar bronze-and-leather warrior armor.
# ---------------------------------------------------------------------------
def make_fge_arm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    brk = R["brick"]
    crm = R["cream"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]

    # Ground contact shadow beneath timber armor stand pedestal
    c.ellipse(15.5, 44.0, 11.8, 2.8, kur[0])
    c.hline(6, 25, 46, kur[1])

    # --- Cross-Footed Hardwood Pedestal & Central Timber Post (x=5..26, y=10..45) ---
    c.rect(5, 39, 26, 45, dwd[0])
    c.px(5, 39, None)
    c.px(26, 39, None)
    # 3/4 Top Plank Deck of Stand Base (x=6..25, y=40..42)
    c.rect(6, 40, 25, 42, flw[3])
    c.hline(6, 24, 40, cha[6])
    c.hline(6, 15, 40, cha[7])
    c.hline(11, 20, 42, dwd[1])  # shadow cast by armor skirt onto stand deck
    # Front Vertical Plinth Apron (x=6..25, y=43..44) + brass corner brackets
    c.rect(6, 43, 25, 44, flw[1])
    c.hline(7, 24, 43, wod[3])
    for bx in (6, 7, 24, 25):
        c.px(bx, 43, org[4] if bx < 16 else org[3])

    # Central Vertical Hardwood Post & Flared Collar Socket (x=13..18, y=34..41)
    c.rect(12, 38, 19, 41, dwd[0])
    c.rect(13, 39, 18, 40, cha[5])
    c.px(13, 39, cha[6])
    c.rect(14, 33, 17, 39, dwd[0])
    c.vline(15, 34, 38, cha[5])
    c.vline(16, 34, 38, wod[3])

    # --- Crested Wuxia War Helmet (투구 / 兜鍪, x=10..21, y=1..11) ---
    # Flowing crimson horsehair plume cascading from top finial (x=13..19, y=1..4)
    c.rect(13, 1, 18, 3, red[0])
    c.hline(14, 17, 1, red[4])
    c.hline(13, 18, 2, red[3])
    c.px(14, 2, red[4])
    c.px(19, 3, red[2])
    c.px(19, 4, red[1])
    # Golden lotus plume socket at crown (x=14..17, y=3..4)
    c.hline(14, 17, 4, org[5])
    c.px(15, 3, org[5])
    c.px(16, 3, org[4])

    # Domed forged-steel & bronze helmet bowl (x=10..21, y=4..9)
    c.rect(11, 4, 20, 9, kur[0])
    c.px(11, 4, None)
    c.px(20, 4, None)
    for hy in range(5, 8):
        c.px(12, hy, stl[5])
        c.px(13, hy, cwh[4] if hy == 5 else stl[6])  # crisp top-left steel dome glint
        c.px(14, hy, stl[4])
        c.px(15, hy, org[5])  # central raised brass crest rib
        c.px(16, hy, org[3])
        c.px(17, hy, stl[3])
        c.px(18, hy, kur[3])
        c.px(19, hy, kur[2])
    # Golden-brass riveted brow band & upturned peak visor (x=10..21, y=8..9)
    c.rect(10, 8, 21, 9, dwd[0])
    c.hline(11, 20, 8, org[4])
    c.hline(12, 16, 8, org[5])
    c.px(15, 8, crm[5])

    # Hollow shadow under helmet + visible timber neck peg + bronze-studded cheek flaps (y=9..12)
    c.rect(12, 9, 19, 11, dwd[0])
    c.vline(15, 10, 11, cha[5])  # wooden stand neck post
    c.vline(16, 10, 11, wod[3])
    # Left & right lamellar cheek/neck guards
    for cx0, is_l in ((10, True), (20, False)):
        c.rect(cx0, 9, cx0 + 1, 11, dwd[0])
        c.px(cx0 + (1 if is_l else 0), 9, org[4])
        c.px(cx0 + (1 if is_l else 0), 10, brk[3])

    # --- Broad Curved Lamellar Pauldrons / Shoulder Guards (견갑, x=3..10, x=21..28, y=12..23) ---
    for side in ("left", "right"):
        x0 = 3 if side == "left" else 21
        x1 = 10 if side == "left" else 28
        c.rect(x0, 12, x1, 22, dwd[0])
        c.px(x0 if side == "left" else x1, 12, None)
        # Crimson leather shoulder trim cap (y=13)
        c.hline(x0 + 1, x1 - 1, 13, red[3] if side == "left" else red[2])
        # 3 overlapping tiers of curved golden-bronze lamellar shoulder scales (y=14..21)
        for tier_y in (14, 17, 20):
            for sx in range(x0 + 1, x1):
                is_seam = (sx - x0) % 2 == 0
                if is_seam:
                    c.px(sx, tier_y, org[3] if side == "left" else org[2])
                    c.px(sx, tier_y + 1, red[2])  # crimson silk lacing cord!
                else:
                    c.px(sx, tier_y, cha[7] if (side == "left" and sx <= x0 + 3) else org[5])
                    c.px(sx, tier_y + 1, org[4] if side == "left" else org[3])
            if tier_y + 2 <= 21:
                c.hline(x0 + 1, x1 - 1, tier_y + 2, dwd[1])
        # Dark leather lower border of pauldron (y=22)
        c.hline(x0 + 1, x1 - 1, 22, brk[1])

    # --- Torso Lamellar Cuirass & Polished Mirror Heart-Guard (호심경 흉갑, x=8..23, y=12..26) ---
    c.rect(8, 12, 23, 26, dwd[0])
    # Padded crimson silk & dark leather collar (y=12..13)
    c.hline(10, 21, 12, red[3])
    c.hline(9, 22, 13, dwd[2])
    c.px(11, 13, red[2])
    c.px(20, 13, red[2])

    # Overlapping golden-bronze lamellar torso plates (x=9..22, y=14..23)
    for ty in range(14, 24):
        row_phase = (ty - 14) % 3
        for tx in range(9, 23):
            if row_phase == 2:
                # Dark overlap shadow + crimson lacing knots
                c.px(tx, ty, red[2] if tx % 3 == 1 else dwd[1])
            else:
                if tx % 3 == 0:
                    c.px(tx, ty, org[2])  # vertical scale seam
                elif tx < 15:
                    c.px(tx, ty, org[5] if row_phase == 0 else cha[6])
                else:
                    c.px(tx, ty, org[4] if row_phase == 0 else org[3])

    # Iconic Round Polished Bronze Mirror Heart-Guard (호심경 / 護心鏡, cx=15.5, cy=18.5)
    c.ellipse(15.5, 18.5, 4.0, 3.8, dwd[0])
    c.ellipse(15.5, 18.5, 3.1, 2.9, org[4])
    # Convex golden mirror sheen + diagonal white-gold specular streak
    c.hline(14, 16, 16, org[5])
    c.hline(13, 17, 17, org[5])
    c.px(14, 17, crm[6])
    c.px(15, 17, crm[6])
    c.px(14, 18, cha[7])
    c.px(15, 18, crm[5])
    c.px(16, 19, org[5])
    c.px(17, 20, org[2])

    # Heavy Studded Leather War-Belt & Golden Beast-Head Clasp (x=8..23, y=24..26)
    c.rect(8, 24, 23, 26, dwd[0])
    c.hline(9, 22, 24, dwd[3])
    c.hline(9, 22, 25, dwd[1])
    for sx in (10, 12, 19, 21):
        c.px(sx, 24, org[4])
    c.hline(9, 22, 26, red[3])  # crimson silk under-girdle trim
    # Central embossed golden beast-head buckle (x=14..17, y=23..26)
    c.rect(14, 23, 17, 26, dwd[0])
    c.rect(14, 24, 17, 25, org[5])
    c.px(14, 24, crm[5])
    c.px(16, 25, org[3])

    # --- Divided Lamellar Tassets / Armored Skirt (찰갑 갑상, x=6..25, y=27..37) ---
    # Central hanging crimson brocade war-apron (x=13..18, y=27..35)
    c.rect(13, 27, 18, 35, red[0])
    c.rect(14, 27, 17, 34, red[2])
    c.vline(14, 27, 34, red[3])
    c.hline(14, 17, 34, org[4])  # golden hem on war-apron
    c.px(15, 31, org[5])

    # Left (x=6..13) & Right (x=18..25) Laced Bronze-Lamellar Thigh Tassets (y=27..37)
    for tx0, tx1, is_l in ((6, 13, True), (18, 25, False)):
        c.rect(tx0, 27, tx1, 37, dwd[0])
        for row_idx, ry in enumerate((27, 30, 33)):
            for sx in range(tx0 + 1, tx1):
                if (sx - tx0) % 2 == 0:
                    c.px(sx, ry, org[2])
                    c.px(sx, ry + 1, red[2])
                else:
                    top_c = cha[7] if (is_l and sx <= tx0 + 3 and row_idx == 0) else (org[5] if is_l else org[4])
                    mid_c = org[4] if is_l else org[3]
                    c.px(sx, ry, top_c)
                    c.px(sx, ry + 1, mid_c)
            c.hline(tx0 + 1, tx1 - 1, ry + 2, dwd[1])
        # Crimson-and-leather bottom trim of armored skirt (y=36)
        c.hline(tx0 + 1, tx1 - 1, 36, red[3] if is_l else red[2])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w02-fge-grind — 32x32px (2x2, Class A)
# 발판식 원형 회전 숫돌 연마기 — Wooden treadle-driven circular sandstone wheel
# for honing sword edges.
# ---------------------------------------------------------------------------
def make_fge_grind() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    ear = R["earth"]
    soi = R["soil"]
    kur = R["kuro"]
    stl = R["steel"]
    kaw = R["kawara"]
    gls = R["glass"]

    # Ground contact shadow under four splayed trestle legs and foot treadle
    c.rect(3, 27, 28, 29, kur[0])
    c.hline(5, 26, 30, kur[1])

    # --- Rear Timber Trestle Legs & Lower Cross-Stretcher (drawn behind wheel) ---
    for rx0 in (6, 23):
        c.rect(rx0, 16, rx0 + 2, 27, dwd[0])
        c.vline(rx0 + 1, 17, 26, wod[2])
    # Lower horizontal stretcher rail connecting legs (x=5..26, y=23..24)
    c.rect(5, 23, 26, 25, dwd[0])
    c.hline(6, 25, 24, wod[3])

    # Rear Rim of Wooden Water-Pan Trough (x=4..27, y=13..16)
    c.rect(4, 13, 27, 16, dwd[0])
    c.hline(5, 26, 14, ced[5])
    c.rect(6, 15, 25, 16, gls[0])  # dark cooling-water slot around wheel

    # --- 3/4 Circular Sandstone Grindstone Wheel (원형 사암 숫돌, x=6..24, y=2..17) ---
    # 1) 3/4 Cylindrical Stone Tread / Rim Thickness offset top-left (cx=14.6, cy=10.4, rx=8.0, ry=7.8)
    for y in range(2, 18):
        for x in range(6, 24):
            dx = (x - 14.6) / 8.0
            dy = (y - 10.4) / 7.8
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.78:
                    c.px(x, y, soi[0])
                else:
                    # Bright top-left sandstone tread shading + damp darker band near water trough
                    if y >= 14:
                        c.px(x, y, ear[1])
                    elif dx + dy < -0.35:
                        c.px(x, y, cha[7])
                    elif dx + dy < 0.25:
                        c.px(x, y, ced[5])
                    else:
                        c.px(x, y, ear[3])

    # 2) Front Circular Dressed-Sandstone Disc Face (cx=16.8, cy=11.0, rx=7.5, ry=7.3)
    for y in range(3, 19):
        for x in range(8, 26):
            dx = (x - 16.8) / 7.5
            dy = (y - 11.0) / 7.3
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.80:
                    # Crisp boundary separating front stone face from 3/4 tread & background
                    c.px(x, y, ear[1] if (dx < -0.15 and dy < 0.25) else soi[0])
                else:
                    # Wet darkened stone zone emerging from cooling trough at bottom
                    if y >= 14:
                        col = ear[1] if (x + y) % 3 == 0 else ear[2]
                    elif 0.30 <= r2 <= 0.40:
                        # Subtle concentric dressed-stone turning groove
                        col = ear[2] if dx + dy > 0 else ced[5]
                    elif dx + dy < -0.25:
                        col = ced[5] if (x * 3 + y) % 5 != 0 else cha[6]
                    elif dx + dy < 0.35:
                        col = ear[4] if (x + y * 2) % 6 != 0 else ear[3]
                    else:
                        col = ear[2]
                    c.px(x, y, col)

    # Central Forged-Iron Square Axle Flange & Hub Bolt on Stone Face (x=15..18, y=9..12)
    c.rect(15, 9, 18, 12, kur[0])
    c.rect(16, 10, 17, 11, stl[4])
    c.px(16, 10, stl[6])

    # --- Small Glazed Honing-Water Drip Jar perched on Left Frame Shelf (x=4..8, y=10..15) ---
    c.rect(4, 10, 8, 15, kaw[0])
    c.px(4, 10, None)
    c.px(8, 10, None)
    c.hline(5, 7, 11, kaw[6])
    c.rect(5, 12, 7, 14, kaw[4])
    c.px(7, 13, kaw[2])

    # --- Front Wooden Water-Pan Trough Box (x=3..28, y=15..20) ---
    c.rect(3, 15, 28, 20, dwd[0])
    # 3/4 Front Trough Top Lip (y=16)
    c.hline(4, 27, 16, flw[4])
    c.hline(4, 15, 16, ced[5])
    # Front Vertical Plank Side of Trough (y=17..19)
    c.rect(4, 17, 27, 19, flw[2])
    c.hline(4, 27, 17, flw[3])
    c.hline(4, 27, 18, wod[3])
    # Forged-iron corner straps on trough box
    for ix in (4, 5, 26, 27):
        c.px(ix, 16, kur[3])
        c.px(ix, 17, stl[4] if ix < 10 else kur[2])
        c.px(ix, 19, kur[1])

    # --- Front Splayed Hardwood Trestle Legs (left x=3..6, right x=25..28, y=19..29) ---
    for lx0, is_l in ((3, True), (25, False)):
        c.rect(lx0, 19, lx0 + 3, 29, dwd[0])
        c.vline(lx0 + 1, 20, 28, flw[4] if is_l else flw[3])
        c.vline(lx0 + 2, 20, 28, flw[2] if is_l else wod[2])

    # --- Front Iron Axle Bearing, Crank Arm, Pitman Rod & Hardwood Foot Treadle ---
    # Front iron pillow-block bearing mounted on trough rim (x=15..18, y=14..16)
    c.rect(15, 14, 18, 16, kur[0])
    c.px(16, 15, stl[5])
    c.px(17, 15, kur[3])
    # Bent forged-iron crank arm extending right from axle (x=16..20, y=11..15)
    c.line(17, 11, 20, 14, kur[0])
    c.line(16, 11, 19, 14, stl[5])
    c.px(20, 14, stl[4])  # crank pin

    # Vertical iron pitman connecting rod descending to foot pedal (x=19..20, y=15..26)
    c.vline(20, 15, 26, kur[0])
    c.vline(19, 15, 26, stl[4])

    # 3/4 Angled Hardwood Foot Treadle Board (발판 페달, x=6..22, y=24..29)
    # Hinged at front-left leg bar (x=6..9, y=24..26) angling down-right to pedal pad (x=14..22, y=26..29)
    c.rect(6, 24, 14, 27, dwd[0])
    c.hline(7, 13, 25, cha[5])
    c.hline(7, 13, 26, wod[3])
    c.rect(13, 25, 22, 29, dwd[0])
    c.rect(14, 26, 21, 27, cha[6])  # 3/4 lit top surface of foot pedal pad
    c.hline(15, 19, 26, cha[7])     # boot-polished wear highlight
    c.hline(14, 21, 28, flw[2])     # front thickness of pedal board
    c.px(19, 26, stl[5])            # iron eye-bolt where pitman rod attaches

    return c


# ---------------------------------------------------------------------------
# 7. mu-w02-fge-ore — 48x32px (3x2, Class A)
# 현철·구리·광석 담긴 광물 수레 — Sturdy wooden handcart overflowing with dark
# iron ore and gleaming meteoric nuggets.
# ---------------------------------------------------------------------------
def make_fge_ore() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    asp = R["asphalt"]
    kaw = R["kawara"]
    cwh = R["coolwhite"]
    whi = R["white"]
    brk = R["brick"]
    org = R["orange"]
    mid = R["midori"]
    tea = R["teal"]

    # Ground contact shadow beneath wheel, prop legs, and cart chassis
    c.rect(5, 27, 41, 29, kur[0])
    c.hline(7, 39, 30, kur[1])

    # --- Rear Support Prop Leg & Far-Side Wheel Rim Hint (for grounded 3/4 depth) ---
    c.rect(30, 21, 32, 27, dwd[0])
    c.vline(31, 22, 26, wod[2])
    c.ellipse(16.0, 24.5, 4.5, 4.0, kur[0])
    c.ellipse(16.0, 24.5, 3.5, 3.0, dwd[1])

    # --- Rear Push-Handle & Rear Rim of Hardwood Cart Box ---
    # Rear protruding hardwood handle shaft (x=34..43, y=11..14)
    c.rect(34, 11, 43, 14, dwd[0])
    c.hline(35, 42, 12, cha[5])
    c.hline(35, 42, 13, wod[3])
    c.hline(40, 42, 12, dwd[3])  # cord grip wrap

    # Back wall & sloped left headboard of cart tray (x=5..35, y=9..16)
    c.rect(6, 9, 35, 16, dwd[0])
    c.hline(7, 34, 10, flw[4])

    # --- Overflowing Mound of Xuan-Tie Iron Ore, Copper/Malachite & Meteoric Nuggets (x=7..34, y=3..16) ---
    def draw_boulder(bx: int, by: int, bw: int, bh: int, kind: str) -> None:
        """Sculpt one crisp faceted 3/4 mineral ore chunk (dark iron, copper-malachite, or meteoric)."""
        if kind == "iron":
            out_c, hi_c, mid_c, sh_c, acc_c = kur[0], ibu[4], kur[3], kur[1], kur[5]
        elif kind == "copper":
            out_c, hi_c, mid_c, sh_c, acc_c = brk[0], org[5], brk[4], brk[2], mid[5]
        else:  # "meteor" (star-iron / 운철)
            out_c, hi_c, mid_c, sh_c, acc_c = kaw[0], cwh[5], kaw[5], kaw[2], whi[6]

        c.rect(bx, by, bx + bw - 1, by + bh - 1, out_c)
        c.px(bx, by, None)
        c.px(bx + bw - 1, by, None)
        for yy in range(by + 1, by + bh - 1):
            for xx in range(bx + 1, bx + bw - 1):
                rel_x = xx - (bx + 1)
                rel_y = yy - (by + 1)
                if rel_x + rel_y <= (bw + bh) // 4:
                    c.px(xx, yy, hi_c)
                elif rel_x + rel_y <= (bw + bh) // 2:
                    c.px(xx, yy, mid_c)
                else:
                    c.px(xx, yy, sh_c)
        # Mineral crystal glint or malachite vein accent
        c.px(bx + 1, by + 1, acc_c)
        if kind == "copper" and bw >= 5:
            c.px(bx + 2, by + 2, tea[4])  # green malachite vein!

    # Back-to-front layered faceted ore boulders heaping generously above cart rim
    draw_boulder(13, 4, 7, 6, "iron")
    draw_boulder(19, 3, 7, 6, "meteor")    # tall gleaming blue-silver meteoric crest nugget!
    draw_boulder(25, 5, 6, 6, "copper")
    draw_boulder(8, 6, 6, 6, "copper")
    draw_boulder(16, 7, 7, 6, "iron")
    draw_boulder(22, 7, 6, 6, "iron")
    draw_boulder(28, 7, 6, 6, "meteor")    # second gleaming star-iron chunk on right
    draw_boulder(7, 10, 6, 6, "iron")
    draw_boulder(12, 10, 6, 6, "meteor")
    draw_boulder(18, 10, 7, 6, "copper")   # rich copper-malachite nugget front-center
    draw_boulder(24, 10, 6, 6, "iron")
    draw_boulder(29, 10, 6, 6, "iron")

    # Fill any tiny dark interstitial crevices in the ore bed (y=11..15, x=8..33) with dark crushed slag
    for oy in range(11, 16):
        for ox in range(8, 34):
            if c.get_alpha(ox, oy) == 0:
                c.px(ox, oy, asp[1] if (ox + oy) % 2 == 0 else kur[1])

    # --- Iron-Strapped Hardwood Cart Side Wall & Chassis (x=5..36, y=14..24) ---
    # Angled left headboard overhang (x=5..8, y=11..23)
    c.rect(5, 11, 7, 23, dwd[0])
    c.vline(6, 12, 22, flw[4])
    # Main front vertical plank wall of cart box (x=6..35, y=15..23)
    c.rect(6, 15, 35, 23, dwd[0])
    # 3/4 Top Front Rim Lip of Cart Tray (y=15)
    c.hline(7, 34, 15, cha[6])
    c.hline(7, 18, 15, ced[6])
    # Thick weathered horizontal planks (y=16..22) with seam at y=19
    c.rect(7, 16, 34, 18, flw[3])
    c.hline(7, 34, 19, dwd[1])
    c.rect(7, 20, 34, 22, flw[2])
    c.hline(7, 20, 16, cha[5])

    # Four Heavy Vertical Forged-Iron Rib Straps bolting the cart planks (x=8, 16, 25, 33)
    for sx in (8, 16, 25, 33):
        c.rect(sx, 15, sx + 1, 23, kur[0])
        c.vline(sx, 15, 22, kur[3])
        c.px(sx, 15, stl[5])
        c.px(sx, 17, stl[5])
        c.px(sx, 21, stl[4])

    # --- Front Hardwood Push-Handle & Sturdy Prop Leg on Right (x=33..45, y=16..29) ---
    # Front timber support leg + diagonal brace (x=32..36, y=22..29)
    c.line(28, 23, 33, 27, dwd[0])
    c.line(29, 23, 33, 26, wod[3])
    c.rect(33, 22, 36, 29, dwd[0])
    c.vline(34, 23, 27, flw[3])
    c.vline(35, 23, 27, wod[2])
    c.hline(34, 35, 28, kur[2])  # iron leg shoe

    # Front protruding hardwood push-handle shaft (x=35..45, y=17..20)
    c.rect(35, 17, 45, 20, dwd[0])
    c.hline(35, 44, 18, cha[6])  # crisp 3/4 top edge of handle
    c.hline(35, 44, 19, flw[2])
    # Dark leather grip wrap near handle tip (x=42..44)
    c.hline(42, 44, 18, dwd[3])
    c.hline(42, 44, 19, dwd[1])

    # --- Heavy Iron-Tired Spoked Wooden Cart Wheel (cx=18.5, cy=24.0, rx=5.6, ry=5.3) ---
    for y in range(18, 30):
        for x in range(12, 25):
            dx = (x - 18.5) / 5.6
            dy = (y - 24.0) / 5.3
            r2 = dx * dx + dy * dy
            if r2 <= 1.05:
                if r2 >= 0.76:
                    # Outer forged-iron tire rim
                    if r2 >= 0.92:
                        c.px(x, y, kur[0])
                    else:
                        c.px(x, y, stl[5] if dx + dy < -0.2 else kur[2])
                elif r2 >= 0.52:
                    # Hardwood felloe ring
                    c.px(x, y, cha[6] if dx + dy < 0 else cha[3])
                else:
                    # Dark recessed wheel interior behind spokes
                    c.px(x, y, kur[0])

    # 8 radial hardwood spokes + central iron-banded axle hub
    c.hline(14, 23, 24, cha[5])
    c.vline(18, 20, 28, cha[5])
    c.vline(19, 20, 28, cha[4])
    c.line(15, 21, 22, 27, cha[4])
    c.line(15, 27, 22, 21, cha[5])
    # Central iron hub & brass lynchpin (x=17..20, y=22..25)
    c.rect(17, 22, 20, 25, kur[0])
    c.rect(18, 23, 19, 24, stl[5])
    c.px(18, 23, org[5])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w02-fge-work — 48x32px (3x2, Class A)
# 검집·손잡이 세공 장인 작업대 — Cluttered swordsmith table with brass guards,
# silk cord wraps, and leather scabbards.
# ---------------------------------------------------------------------------
def make_fge_work() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    brk = R["brick"]
    org = R["orange"]
    red = R["red"]
    tea = R["teal"]
    kaw = R["kawara"]
    stn = R["stone"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]

    # Ground contact shadow beneath four stout table legs
    c.rect(3, 27, 44, 29, kur[0])
    c.hline(5, 42, 30, kur[1])

    # --- Rear Table Legs & Lower 3/4 Timber Storage Shelf (x=6..41, y=19..26) ---
    for rx0 in (6, 39):
        c.rect(rx0, 19, rx0 + 2, 26, dwd[0])
        c.vline(rx0 + 1, 20, 25, wod[2])

    # Lower storage shelf deck (x=6..41, y=22..26)
    c.rect(6, 22, 41, 26, dwd[0])
    c.rect(7, 23, 40, 24, flw[2])
    c.hline(7, 40, 25, wod[1])

    # Props stored on lower shelf:
    # 1) Rolled bundles of cured scabbard leather on left (x=9..19, y=20..24)
    c.rect(9, 20, 18, 24, dwd[0])
    c.rect(10, 21, 17, 22, cha[4])
    c.hline(10, 17, 23, brk[2])
    c.vline(13, 21, 23, red[3])  # crimson tying twine
    c.px(10, 22, cha[6])         # spiral leather roll end
    # 2) Glazed lacquer/oil pot & fine grey whetstone block on right (x=26..38, y=20..24)
    c.rect(26, 20, 30, 24, kaw[0])
    c.rect(27, 21, 29, 23, kaw[4])
    c.px(28, 20, cha[6])         # cork stopper
    c.rect(32, 22, 38, 24, stn[0])
    c.hline(33, 37, 23, stn[5])

    # --- Front Table Apron with Two Fitted Tool Drawers & Four Stout Front Legs ---
    c.rect(5, 15, 42, 20, dwd[0])
    c.hline(6, 41, 15, wod[2])  # shadow directly under tabletop overhang
    # Left Drawer (x=8..22, y=16..19) & Right Drawer (x=25..39, y=16..19)
    for dx0 in (8, 25):
        c.rect(dx0, 16, dx0 + 14, 19, dwd[1])
        c.rect(dx0 + 1, 16, dx0 + 13, 18, flw[2])
        c.hline(dx0 + 1, dx0 + 13, 16, flw[3])
        # Gleaming brass drawer pull knob
        c.px(dx0 + 7, 17, org[5])
        c.px(dx0 + 8, 17, org[3])
    c.vline(23, 16, 19, flw[3])
    c.vline(24, 16, 19, wod[2])

    # Front Left & Front Right Square Hardwood Legs (x=4..7, x=40..43, y=15..29)
    for lx0, is_l in ((4, True), (40, False)):
        c.rect(lx0, 15, lx0 + 3, 29, dwd[0])
        c.vline(lx0 + 1, 16, 28, flw[4] if is_l else flw[3])
        c.vline(lx0 + 2, 16, 28, flw[2] if is_l else wod[2])

    # --- Broad 3/4 Seasoned Hardwood Tabletop Plane (x=2..45, y=5..15) ---
    c.rect(2, 5, 45, 15, dwd[0])
    c.px(2, 5, None)
    c.px(45, 5, None)
    # 3/4 Planar Joiner Plank Top (x=3..44, y=6..13)
    c.rect(3, 6, 44, 13, flw[4])
    c.hline(4, 43, 6, ced[6])  # bright top-left wood bevel
    c.vline(3, 6, 13, ced[5])
    # Horizontal plank seams + subtle seasoned wood grain
    c.hline(3, 44, 9, wod[3])
    c.hline(3, 44, 10, ced[5])
    c.hline(3, 44, 12, flw[3])
    # Front vertical edge lip of tabletop (y=14)
    c.hline(3, 44, 14, flw[2])
    c.hline(3, 18, 14, flw[3])

    # --- Clamped Forged-Iron Swordsmith Bench Vise on Front-Left Corner (x=2..7, y=9..18) ---
    c.rect(2, 10, 7, 15, kur[0])
    c.rect(3, 10, 6, 12, stl[4])
    c.px(3, 10, stl[6])
    c.rect(3, 13, 6, 14, kur[3])
    # Vise screw & hanging iron T-handle bar in front (x=3..6, y=15..18)
    c.rect(4, 15, 5, 18, kur[0])
    c.px(4, 16, stl[5])
    c.hline(3, 6, 17, stl[4])
    # Brass sword habaki/collar clamped in vise jaws at (4..5, 9..10)
    c.px(4, 9, org[5])
    c.px(5, 9, org[4])

    # --- Cluttered Master Sword-Fitter's Tabletop Props (x=8..43, y=4..13) ---
    # 1) Bare Polished Jian Blade awaiting hilt assembly (x=9..24, y=6..8)
    c.hline(9, 11, 7, kur[2])    # unmounted dark iron tang
    c.hline(12, 23, 7, cwh[5])   # gleaming steel blade flat
    c.hline(12, 22, 8, stl[3])   # blade shadow edge on wood
    c.px(24, 7, stl[5])          # sharp blade tip

    # 2) Tooled Dark-Leather Scabbard Being Fitted with Golden-Brass Mounts (x=9..24, y=10..12)
    c.rect(9, 10, 24, 12, dwd[0])
    c.hline(10, 23, 11, cha[3])  # rich dark tanned leather scabbard body
    # Gleaming brass throat locket, middle suspension ring band, and chape
    for fx in (10, 11, 16, 17, 22, 23):
        c.px(fx, 10, org[4])
        c.px(fx, 11, org[5])

    # 3) Dark Indigo Work-Cloth Pad with Cast Brass Crossguards & Pommel (x=26..34, y=7..13)
    c.rect(26, 7, 34, 13, kaw[1])
    c.hline(26, 33, 7, kaw[2])
    # Ornate winged brass Jian crossguard #1 (x=27..30, y=8..10)
    c.hline(27, 30, 9, org[5])
    c.px(28, 8, cha[7])
    c.px(29, 8, org[4])
    c.px(28, 9, kur[0])  # tang slot
    c.px(29, 10, org[3])
    # Circular brass saber disc-guard #2 (x=31..33, y=9..12) + brass pommel cap at (27, 11)
    c.rect(31, 10, 33, 12, org[4])
    c.px(31, 10, org[5])
    c.px(32, 11, kur[0])
    c.px(27, 11, org[5])
    c.px(28, 12, org[3])

    # 4) Spools of Crimson & Jade Silk Hilt-Wrapping Cord + Fine Tang Files (x=35..43, y=4..13)
    # Upright spool of vibrant crimson silk cord (x=36..38, y=5..9)
    c.rect(36, 5, 38, 9, dwd[0])
    c.hline(36, 38, 5, cha[6])   # top wooden spool flange
    c.rect(36, 6, 38, 8, red[3])
    c.px(37, 6, red[4])
    c.hline(36, 38, 9, cha[5])
    # Loose crimson silk cord tail unspooling across wood (x=34..36, y=10..11)
    c.px(35, 10, red[4])
    c.px(34, 11, red[3])
    c.px(35, 11, red[2])

    # Upright spool of jade-teal silk cord (x=40..42, y=6..10)
    c.rect(40, 6, 42, 10, dwd[0])
    c.hline(40, 42, 6, cha[6])
    c.rect(40, 7, 42, 9, tea[4])
    c.px(41, 7, tea[5])
    c.hline(40, 42, 10, cha[4])

    # Two fine steel swordsmith files/chisels at front-right corner (x=36..43, y=11..13)
    c.hline(36, 39, 12, stl[5])
    c.hline(40, 42, 12, cha[6])  # wooden file handle
    c.hline(37, 40, 13, dwd[1])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w02-fge-coal — 32x32px (2x2, Class A)
# 검은 숯 자루·장작 쌓인 연료통 — Open timber bin heaped with dark charcoal
# lumps and iron shovel.
# ---------------------------------------------------------------------------
def make_fge_coal() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    ear = R["earth"]
    soi = R["soil"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    asp = R["asphalt"]

    # Ground contact shadow beneath timber coal bin, burlap sack, and iron shovel
    c.rect(2, 27, 29, 29, kur[0])
    c.hline(4, 28, 30, kur[1])

    # --- Open-Topped Hardwood Fuel Bin (연료 목제 숯통, x=2..22, y=7..28) ---
    # Rear timber wall & corner posts (x=2..22, y=7..16)
    c.rect(2, 7, 22, 16, dwd[0])
    c.hline(3, 21, 8, flw[4])
    c.rect(4, 9, 20, 15, wod[1])

    # --- Split Seasoned Oak Firewood Billets stacked in Back-Left of Bin (장작, x=4..11, y=5..13) ---
    firewood_logs = [
        (4, 5, 7, 4),
        (7, 6, 6, 4),
        (4, 8, 6, 5),
    ]
    for lx, ly, lw, lh in firewood_logs:
        c.rect(lx, ly, lx + lw - 1, ly + lh - 1, dwd[0])
        # Dark oak bark top/back + warm pale split heartwood front/cut end!
        c.hline(lx + 1, lx + lw - 2, ly + 1, wod[3])
        c.hline(lx + 1, lx + lw - 2, ly + 2, cha[6])
        c.px(lx + 1, ly + 2, cha[7])  # crisp split end-grain highlight
        if lh >= 5:
            c.hline(lx + 1, lx + lw - 2, ly + 3, cha[5])

    # --- Heaped Mound of Faceted Black Hardwood Charcoal Lumps (검은 참숯 더미, x=5..21, y=6..19) ---
    coal_lumps = [
        (11, 6, 5, 4), (15, 7, 5, 4), (9, 9, 5, 4), (13, 9, 6, 5),
        (17, 10, 4, 4), (5, 11, 5, 5), (9, 12, 6, 5), (14, 12, 6, 5),
        (6, 14, 5, 4), (11, 14, 6, 5), (16, 14, 5, 4),
    ]
    for cx0, cy0, cw, ch in coal_lumps:
        c.rect(cx0, cy0, cx0 + cw - 1, cy0 + ch - 1, kur[0])
        c.px(cx0, cy0, None)
        for yy in range(cy0 + 1, cy0 + ch - 1):
            for xx in range(cx0 + 1, cx0 + cw - 1):
                if (xx - cx0) + (yy - cy0) <= 2:
                    c.px(xx, yy, kur[4])  # glossy fractured anthracite/char sheen
                elif (xx - cx0) + (yy - cy0) <= 4:
                    c.px(xx, yy, kur[2])
                else:
                    c.px(xx, yy, kur[1])
        c.px(cx0 + 1, cy0 + 1, ibu[3])

    # Fill interstitial charcoal bed crevices so no gaps show inside bin
    for yy in range(11, 19):
        for xx in range(4, 21):
            if c.get_alpha(xx, yy) == 0:
                c.px(xx, yy, kur[1] if (xx + yy) % 2 == 0 else asp[1])

    # --- Front Corner Posts & Notched Low-Chute Front Plank Wall of Bin (x=2..22, y=13..28) ---
    # Left & right front square timber posts (x=2..4, x=20..22, y=12..28)
    for px0, is_l in ((2, True), (20, False)):
        c.rect(px0, 12, px0 + 2, 28, dwd[0])
        c.rect(px0 + 1, 12, px0 + 1, 13, ced[5] if is_l else flw[4])  # 3/4 post top cap
        c.vline(px0 + 1, 14, 27, flw[4] if is_l else flw[3])
        # Black iron corner bracket straps
        for by in (15, 25):
            c.hline(px0, px0 + 2, by, kur[1])
            c.px(px0 + 1, by, stl[4] if is_l else kur[3])

    # Low-cut front plank chute wall (x=4..20, y=17..27, dipped at x=8..16, y=18 for shoveling access!)
    for x in range(5, 20):
        y_lip = 18 if 8 <= x <= 16 else 16
        c.px(x, y_lip, dwd[0])
        c.px(x, y_lip + 1, cha[5] if x < 14 else flw[3])  # 3/4 plank top thickness
        for y in range(y_lip + 2, 28):
            if y in (21, 24):
                c.px(x, y, dwd[1])  # horizontal board seam
            elif y == 27:
                c.px(x, y, dwd[0])
            else:
                # Subtle black coal-soot dusting near bottom plank
                if y >= 25 and (x + y) % 2 == 0:
                    c.px(x, y, wod[1])
                else:
                    c.px(x, y, flw[3] if x < 13 else flw[2])

    # --- Bulging Open Burlap Charcoal Sack at Front-Right (검은 숯 자루, x=17..26, y=14..28) ---
    c.ellipse(21.5, 22.5, 4.8, 5.6, soi[0])
    for y in range(18, 28):
        for x in range(18, 26):
            dx = (x - 21.5) / 4.2
            dy = (y - 22.8) / 4.8
            if dx * dx + dy * dy <= 1.0:
                if dx + dy < -0.3:
                    col = ear[5]
                elif dx + dy < 0.25:
                    col = ear[3] if (x + y) % 2 == 0 else ear[4]  # coarse woven burlap grain
                else:
                    col = ear[1]
                c.px(x, y, col)
    # Rolled-down woven burlap sack cuff collar (x=18..25, y=16..19)
    c.rect(18, 16, 25, 19, soi[0])
    c.hline(19, 24, 17, ced[5])
    c.hline(19, 24, 18, ear[3])
    # Heap of black charcoal chunks crowning the open sack mouth (x=19..24, y=14..17)
    c.rect(19, 14, 24, 16, kur[0])
    c.px(20, 15, kur[4])
    c.px(21, 14, ibu[3])
    c.px(22, 15, kur[3])
    c.px(23, 15, kur[2])

    # --- Leaning Forged-Iron Coal Shovel on Right (무쇠 삽, x=23..30, y=4..29) ---
    # D-shaped forged iron & ashwood grip handle at top (x=25..29, y=4..9)
    c.rect(25, 4, 29, 9, kur[0])
    c.hline(26, 28, 5, cha[6])   # wooden crossbar grip
    c.vline(26, 6, 8, stl[4])
    c.vline(28, 6, 8, kur[3])
    c.px(27, 6, None)            # open D-handle finger hole!
    c.px(27, 7, None)

    # Sturdy ashwood shovel shaft descending to scoop neck (x=26..27, y=9..22)
    c.rect(26, 9, 27, 22, dwd[0])
    c.vline(26, 9, 21, cha[6])
    c.vline(27, 9, 21, wod[3])

    # Wide flanged forged-iron coal scoop blade resting on floor at bottom-right (x=23..29, y=21..29)
    c.rect(23, 22, 29, 29, kur[0])
    c.px(23, 22, None)
    c.px(29, 22, None)
    # Iron socket collar at (26..27, 21..23)
    c.rect(26, 21, 27, 23, kur[3])
    c.px(26, 21, stl[5])
    # Scooped dark-steel shovel pan with raised left & right side flanges
    c.vline(24, 23, 28, stl[5])  # bright upturned left iron flange
    c.vline(28, 23, 28, kur[2])  # shadowed right iron flange
    c.rect(25, 23, 27, 27, kur[2])
    c.px(25, 24, kur[3])
    c.px(26, 26, kur[1])         # black coal soot inside scoop
    c.hline(24, 28, 28, stl[4])  # sharp beveled front shoveling lip!

    return c


# ---------------------------------------------------------------------------
# 10. mu-w02-fge-ash — 48x32px (3x2, Class C, decal)
# 대장간 바닥 숯검댕·불티 자국(바닥) — Walkable scorched stone forge floor
# dusted with dark charcoal ash.
# ---------------------------------------------------------------------------
def make_fge_ash() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    flg = R["flagstone"]
    stn = R["stone"]
    pav = R["pavement"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    brk = R["brick"]
    red = R["red"]
    org = R["orange"]

    cx, cy = 23.5, 15.8
    rx, ry = 20.2, 12.2

    # --- Flat Walkable Scorched Flagstone & Drifted Charcoal Ash Decal (Class C: zero 3D drop wall!) ---
    for y in range(2, 30):
        for x in range(2, 46):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            ang = math.atan2(ny, nx)
            # Multi-lobed organic silhouette so perimeter is natural, non-rectangular, and crisp
            wobble = (
                1.0
                + 0.10 * math.cos(3.0 * ang + 0.6)
                + 0.07 * math.sin(5.0 * ang - 0.8)
                + 0.05 * math.cos(7.0 * ang + 1.4)
            )
            r = math.hypot(nx, ny) / wobble
            if r > 1.0:
                continue

            # Distance to twin forge-blast soot centers ((19.5, 15.0) and (29.5, 16.8))
            d1 = math.hypot((x - 19.5) / 10.5, (y - 15.0) / 7.2)
            d2 = math.hypot((x - 29.5) / 8.5, (y - 16.8) / 6.2)
            d_ash = min(d1, d2) + 0.08 * math.sin(x * 0.7 + y * 0.9)

            # Ashlar forge flagstone mortar joints (staggered stone slabs)
            row_slab = y // 10
            x_joint = ((x + (7 if row_slab % 2 == 1 else 0)) % 15 == 0)
            y_joint = (y in (10, 20))
            is_joint = x_joint or y_joint
            hash_v = (x * 17 + y * 31) % 11

            if d_ash < 0.42:
                # Deepest central scorched charcoal soot & forge blast burn mark
                col = kur[0] if hash_v < 7 else (asp[0] if hash_v < 9 else kur[1])
            elif d_ash < 0.68:
                # Thick drifted dark charcoal ash & fine coal dust burying stone joints
                if is_joint and hash_v < 5:
                    col = kur[0]
                else:
                    col = kur[1] if hash_v < 5 else (asp[1] if hash_v < 8 else kur[2])
            elif d_ash < 0.92:
                # Feathered pale-gray wood-ash & soot dusting over heat-darkened flagstones
                if is_joint:
                    col = stn[0]
                elif (y in (11, 21) or (x_joint and x > 3)) and hash_v < 4:
                    col = ibu[3]
                else:
                    col = ibu[2] if hash_v < 4 else (pav[1] if hash_v < 8 else flg[1])
            else:
                # Outer heat-weathered bluestone flagstones framing the ash drift
                if r > 0.93:
                    col = stn[1] if hash_v < 6 else pav[1]
                elif is_joint:
                    col = stn[0]
                elif y in (11, 21):
                    col = flg[3]  # subtle 1px top-left slab bevel
                else:
                    col = flg[2] if hash_v < 7 else stn[2]

            c.px(x, y, col)

    # Hairline thermal stress crack across scorched center flagstone
    crack_pts = [(12, 12), (13, 13), (14, 13), (15, 14), (33, 19), (34, 20), (35, 20), (36, 21)]
    for kx, ky in crack_pts:
        c.px(kx, ky, kur[0])

    # Discrete chunky unburned charcoal cinders & metallic iron hammer-scale flakes
    cinders = [
        # (x, y, dark_col, glint_col)
        (14, 16, kur[0], kur[3]),
        (16, 12, kur[0], ibu[3]),
        (23, 19, kur[0], kur[3]),
        (26, 13, kur[0], stl[3]),   # metallic hammer-scale flake
        (32, 15, kur[0], stl[4]),   # metallic hammer-scale flake
        (21, 22, kur[0], kur[2]),
        (9, 17, kur[1], kur[3]),
        (37, 16, kur[1], ibu[3]),
    ]
    for cx_p, cy_p, c_dark, c_hi in cinders:
        c.px(cx_p, cy_p, c_hi)
        c.px(cx_p + 1, cy_p, c_dark)

    # Scattered outer ash-dust crumbs beyond main edge for organic hand-swept feel
    outliers = [
        (4, 13, pav[1]), (5, 13, flg[1]),
        (43, 18, pav[1]), (42, 19, flg[1]),
        (17, 4, flg[1]), (18, 4, pav[1]),
        (30, 27, pav[1]), (31, 27, kur[1]),
    ]
    for ox, oy, ocol in outliers:
        c.px(ox, oy, ocol)

    # Cooling forge-spark scorch marks & 3 tiny dying ember pinpoints inside the darkest soot core
    ember_clusters = [
        (18, 15, True),
        (22, 14, False),
        (29, 17, True),
        (25, 17, False),
    ]
    for ex, ey, hot in ember_clusters:
        c.px(ex - 1, ey, brk[2])
        c.px(ex + 1, ey, red[1])
        c.px(ex, ey + 1, brk[3])
        if hot:
            c.px(ex, ey, org[4])
            c.px(ex - 1, ey - 1, org[2])
        else:
            c.px(ex, ey, org[2])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w02-fge-furn", 4, 3, "Class A", make_fge_furn),
    ("mu-w02-fge-anvl", 2, 2, "Class A", make_fge_anvl),
    ("mu-w02-fge-qun", 2, 2, "Class A", make_fge_qun),
    ("mu-w02-fge-rack", 3, 2, "Class A", make_fge_rack),
    ("mu-w02-fge-arm", 2, 3, "Class A", make_fge_arm),
    ("mu-w02-fge-grind", 2, 2, "Class A", make_fge_grind),
    ("mu-w02-fge-ore", 3, 2, "Class A", make_fge_ore),
    ("mu-w02-fge-work", 3, 2, "Class A", make_fge_work),
    ("mu-w02-fge-coal", 2, 2, "Class A", make_fge_coal),
    ("mu-w02-fge-ash", 3, 2, "Class C (decal)", make_fge_ash),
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
        "Murim Wuxia mu02_inn_teahouse_market - Batch mu02_b04 Master Swordsmith Forge & Armory (4x QA + 1x | murim-wuxia.json)",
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
