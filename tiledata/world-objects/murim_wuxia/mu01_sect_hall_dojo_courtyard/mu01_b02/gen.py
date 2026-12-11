#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu01_b02.

World: murim_wuxia / Wave: mu01_sect_hall_dojo_courtyard / Batch: mu01_b02
Title: 연무장 수련기구·목인장·병기 거치대 (10)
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
# 1. mu-w01-doj-wood — 32x48px (2x3, Class A)
# 영춘·권법 수련용 단단한 목인장 — Classic hardwood martial arts wooden dummy
# with three protruding arms and kick leg mounted in a sturdy timber frame.
# ---------------------------------------------------------------------------
def make_doj_wood() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    org = R["orange"]
    red = R["red"]

    # Ground contact shadow beneath H-frame sleepers and central trunk
    c.ellipse(15.5, 43.5, 13.5, 3.0, kur[0])
    c.hline(5, 26, 45, kur[1])

    # --- 3/4 Base Sleepers (left & right timber feet extending back-to-front) ---
    for sx in (3, 24):
        # Outer darkwood outline
        c.rect(sx, 37, sx + 4, 45, dwd[0])
        c.px(sx, 37, None)
        c.px(sx + 4, 37, None)
        # 3/4 top face of sleeper foot (y=38..41)
        c.rect(sx + 1, 38, sx + 3, 41, flw[3])
        c.hline(sx + 1, sx + 3, 38, flw[4])
        c.px(sx + 1, 39, flw[5])
        # Front cut end of sleeper foot (y=42..44)
        c.rect(sx + 1, 42, sx + 3, 44, flw[1])
        c.px(sx + 1, 42, flw[2])

    # Lower horizontal stabilizing rail connecting feet behind kick leg
    c.rect(7, 39, 24, 42, dwd[1])
    c.hline(7, 24, 39, flw[3])
    c.hline(7, 24, 40, flw[2])

    # --- Left & Right Vertical Frame Posts (x=4..7 and x=24..27, y=9..40) ---
    for px0, is_left in ((4, True), (24, False)):
        c.rect(px0, 9, px0 + 3, 40, dwd[0])
        # 3/4 post top cap (y=9..11)
        c.rect(px0 + 1, 9, px0 + 2, 10, flw[4] if is_left else flw[3])
        c.px(px0 + 1, 9, ced[5])
        # Vertical post shaft (y=11..39)
        c.vline(px0 + 1, 11, 39, flw[3] if is_left else flw[2])
        c.vline(px0 + 2, 11, 39, flw[1])
        # Brass/iron tenon pins where cross-slats pass through
        for py in (15, 30):
            c.rect(px0, py, px0 + 3, py + 2, kur[1])
            c.px(px0 + 1, py + 1, org[4])

    # --- Spring Cross-Slats passing horizontally through dummy trunk ---
    for sy in (15, 30):
        c.rect(7, sy, 24, sy + 3, dwd[0])
        c.hline(8, 23, sy + 1, cha[5])  # 3/4 top edge of spring slat
        c.hline(8, 23, sy + 2, cha[3])  # front face of spring slat

    # --- Central Polished Hardwood Trunk (x=11..20, y=3..41) ---
    c.rect(11, 5, 20, 40, dwd[0])
    # Cylindrical vertical shading with warm polished heartwood sheen
    for y in range(6, 40):
        c.px(11, y, dwd[0])
        c.px(12, y, cha[4])
        c.px(13, y, cha[6])  # top-left specular wood highlight strip
        c.px(14, y, cha[5])
        c.px(15, y, cha[4])
        c.px(16, y, cha[4])
        c.px(17, y, cha[3])
        c.px(18, y, cha[2])  # core cylinder shadow
        c.px(19, y, cha[3])  # subtle bounce light
        c.px(20, y, dwd[0])
        # Subtle vertical wood grain variation
        if y % 5 == 0:
            c.px(15, y, cha[3])
        elif y % 5 == 2:
            c.px(14, y, cha[6])

    # Rounded bottom of suspended trunk (hovering 2px above ground)
    c.hline(12, 19, 40, dwd[1])
    c.hline(13, 18, 41, dwd[0])

    # 3/4 Elliptical Top Cap of Trunk (cx=15.5, cy=5.5, rx=4.8, ry=2.6)
    c.ellipse(15.5, 5.5, 4.8, 2.6, dwd[0])
    c.ellipse(15.5, 5.5, 3.8, 1.8, cha[5])
    c.hline(13, 16, 4, cha[7])
    c.hline(13, 17, 5, cha[6])
    c.px(15, 5, cha[4])  # heartwood pith ring
    c.px(16, 5, cha[4])

    # Forged iron reinforcing bands with brass rivets ( prevent trunk splitting )
    for by in (10, 27, 37):
        c.rect(11, by, 20, by + 1, kur[1])
        c.hline(12, 19, by, stl[3])
        c.px(13, by, stl[5])
        c.px(14, by, stl[4])
        c.px(18, by, kur[2])
        c.px(13, by + 1, org[4])
        c.px(17, by + 1, org[3])

    # Braided dark hemp / crimson-edged striking wrap on mid-torso (y=21..25)
    c.hline(12, 19, 21, red[1])
    c.px(13, 21, red[3])
    c.px(14, 21, red[3])
    for wy in range(22, 26):
        c.px(12, wy, wod[2])
        c.px(13, wy, ced[4] if wy % 2 == 0 else ced[3])
        c.px(14, wy, ced[3] if wy % 2 == 0 else ced[4])
        c.px(15, wy, wod[3])
        c.px(16, wy, wod[2])
        c.px(17, wy, wod[1])
        c.px(18, wy, dwd[2])
        c.px(19, wy, dwd[1])
    c.hline(12, 19, 26, red[1])
    c.px(13, 26, red[2])

    # --- Three Protruding Martial Arts Arms (3/4 forward projection) ---
    # 1) Upper-left arm (slightly higher mortise, angling forward-left: x=13..7, y=13..19)
    c.line(13, 13, 8, 17, dwd[0])
    c.line(14, 15, 9, 19, dwd[0])
    c.line(13, 14, 8, 18, cha[6])
    c.line(14, 14, 9, 18, cha[4])
    # Foreshortened arm tip cap at (8, 18)
    c.rect(7, 17, 9, 19, dwd[0])
    c.px(8, 18, cha[7])
    c.px(9, 18, cha[5])
    # Cast shadow on trunk under left arm root
    c.px(12, 16, dwd[1])
    c.px(13, 16, dwd[1])

    # 2) Upper-right arm (staggered 1px lower per classic Wing Chun dummy: x=18..24, y=14..20)
    c.line(18, 14, 23, 18, dwd[0])
    c.line(17, 16, 22, 20, dwd[0])
    c.line(18, 15, 23, 19, cha[5])
    c.line(17, 15, 22, 19, cha[3])
    # Foreshortened arm tip cap at (23, 19)
    c.rect(22, 18, 24, 20, dwd[0])
    c.px(23, 19, cha[6])
    c.px(22, 19, cha[4])
    c.px(18, 17, dwd[1])

    # 3) Middle-center Bong/Tan arm jutting straight forward (x=14..17, y=20..26)
    c.rect(14, 20, 17, 26, dwd[0])
    c.rect(15, 20, 16, 23, cha[6])
    c.px(15, 20, cha[7])
    # Front-facing circular peg tip (y=23..25)
    c.rect(15, 24, 16, 25, cha[4])
    c.px(15, 24, cha[6])
    c.hline(14, 17, 27, dwd[0])  # cast shadow directly below center arm

    # --- Protruding Bent Kick Leg (하단 각: emerging at y=31, knee at y=35..36, shin to y=43) ---
    # Upper thigh jutting forward from trunk center (x=13..18, y=31..36)
    c.rect(13, 31, 18, 36, dwd[0])
    c.rect(14, 31, 17, 35, cha[5])
    c.hline(14, 16, 32, cha[7])  # bright top plane of jutting knee
    c.hline(14, 17, 33, cha[6])
    # Lower angled shin descending to y=43
    c.rect(13, 36, 18, 43, dwd[0])
    for sy in range(36, 43):
        c.px(14, sy, cha[5] if sy < 39 else cha[4])
        c.px(15, sy, cha[4] if sy < 39 else cha[3])
        c.px(16, sy, cha[3] if sy < 39 else cha[2])
        c.px(17, sy, dwd[2])
    # Protective dark leather/cloth ankle wrap on kick leg
    c.hline(14, 17, 39, red[2])
    c.hline(14, 17, 40, red[1])
    c.px(14, 39, red[3])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w01-doj-rack — 64x48px (4x3, Class A)
# 십팔반 병기(검·창·도·곤) 대형 거치대 — Heavy timber weapon rack neatly holding
# jian swords, guan dao, spears, and staffs.
# ---------------------------------------------------------------------------
def make_doj_rack() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    brk = R["brick"]
    aka = R["aka"]
    cha = R["cha"]
    flw = R["floorwood"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    org = R["orange"]
    red = R["red"]
    mid = R["midori"]

    # Ground contact shadow across 4-tile heavy rack footprint
    c.rect(4, 43, 59, 45, kur[0])
    c.hline(6, 57, 46, kur[1])

    # --- Heavy Carved Lacquered Base Pedestals (left x=3..12, right x=51..60, y=37..45) ---
    for px0 in (3, 51):
        c.rect(px0, 37, px0 + 9, 45, dwd[0])
        c.px(px0, 37, None)
        c.px(px0 + 9, 37, None)
        # 3/4 top deck of pedestal foot (y=38..40)
        c.rect(px0 + 1, 38, px0 + 8, 40, brk[3])
        c.hline(px0 + 1, px0 + 8, 38, aka[5])
        c.px(px0 + 1, 39, aka[4])
        # Front carved plinth with brass corner bracket (y=41..44)
        c.rect(px0 + 1, 41, px0 + 8, 44, brk[1])
        c.hline(px0 + 2, px0 + 7, 42, brk[2])
        c.px(px0 + 1, 41, org[4])
        c.px(px0 + 8, 41, org[3])

    # --- Lower Notched Bottom Weapon Trough Rail (x=10..53, y=37..43) ---
    c.rect(10, 37, 53, 43, dwd[0])
    # 3/4 top horizontal plank (y=38..39) where weapon butts socket in
    c.hline(11, 52, 38, aka[4])
    c.hline(11, 52, 39, brk[3])
    # Carved front apron (y=40..42) with gold-brass rosette studs
    c.rect(11, 40, 52, 42, brk[1])
    c.hline(11, 52, 40, brk[2])
    for bx in (15, 23, 31, 39, 47):
        c.px(bx, 41, org[4])
        c.px(bx + 1, 41, org[3])

    # --- Left & Right Heavy Upright Posts (x=6..10 and x=53..57, y=14..41) ---
    for ux, is_l in ((6, True), (53, False)):
        c.rect(ux, 14, ux + 4, 41, dwd[0])
        # Finial cloud-scroll cap (y=13..16)
        c.rect(ux - 1, 13, ux + 5, 16, dwd[0])
        c.hline(ux, ux + 4, 14, org[5] if is_l else org[4])
        c.hline(ux, ux + 4, 15, org[3])
        # Vertical lacquered post body
        c.vline(ux + 1, 17, 40, aka[4] if is_l else brk[3])
        c.vline(ux + 2, 17, 40, brk[3])
        c.vline(ux + 3, 17, 40, brk[1])

    # --- Upper Notched Crossbar (x=5..58, y=20..24) ---
    c.rect(5, 20, 58, 24, dwd[0])
    # 3/4 top face of upper crossbar (y=21)
    c.hline(6, 57, 21, aka[5])
    # Front face of upper crossbar (y=22..23)
    c.hline(6, 57, 22, brk[3])
    c.hline(6, 57, 23, brk[1])
    # Brass end-caps on crossbar overhangs
    c.rect(5, 21, 6, 23, org[4])
    c.rect(57, 21, 58, 23, org[3])

    # Helper to draw socket notch shadow on upper & lower rails for each pole/weapon
    def socket_shadow(wx: int) -> None:
        c.px(wx, 21, dwd[1])
        c.px(wx + 1, 22, dwd[0])
        c.px(wx, 38, dwd[1])
        c.px(wx + 1, 39, dwd[0])

    # --- Eighteen Arms of Wuxia (십팔반 병기 7 distinct weapons neatly racked) ---

    # 1) x=13..15: Waxwood Quarterstaff (백랍곤) — tall golden hardwood staff with brass ferrules
    socket_shadow(14)
    c.rect(13, 4, 15, 39, dwd[0])
    c.vline(14, 5, 38, cha[6])
    c.vline(15, 5, 38, cha[4])
    # Brass top & bottom ferrules + middle grip wrap
    for fy in (5, 6, 37, 38):
        c.px(14, fy, org[5])
        c.px(15, fy, org[3])
    for gy in range(25, 30):
        c.px(14, gy, red[3] if gy % 2 == 0 else red[2])

    # 2) x=18..21: Red-Tasseled Long Spear (홍영창)
    socket_shadow(19)
    # Dark ashwood shaft (y=13..39)
    c.rect(19, 13, 21, 39, dwd[0])
    c.vline(20, 13, 38, flw[4])
    # Leaf-shaped forged steel spearhead (y=3..12)
    c.vline(20, 2, 12, stl[0])
    c.rect(19, 5, 21, 11, stl[1])
    c.vline(20, 3, 11, cwh[5])  # razor central ridge gleam
    c.vline(19, 6, 10, stl[5])
    c.vline(21, 6, 10, stl[3])
    # Blooming crimson horsehair spear tassel (y=11..15)
    c.rect(18, 12, 22, 15, red[0])
    c.rect(19, 12, 21, 14, red[3])
    c.px(19, 12, red[4])
    c.px(18, 14, red[2])
    c.px(22, 14, red[2])
    c.px(19, 11, org[4])  # brass collar

    # 3) x=24..28: Heavy Wuxia Dadao Broadsword (대도 — single-edged curved cleaver blade + ring pommel)
    socket_shadow(26)
    # Cord-wrapped two-handed grip & ring pommel resting in bottom rail (y=26..39)
    c.rect(25, 26, 27, 38, dwd[0])
    for hy in range(27, 37):
        c.px(26, hy, wod[4] if hy % 2 == 0 else dwd[2])
    # Brass ring pommel + trailing crimson sash at bottom (y=36..40)
    c.rect(25, 37, 27, 39, org[4])
    c.px(26, 38, dwd[1])
    c.px(24, 38, red[3])
    c.px(24, 39, red[2])
    # Brass S-guard at y=25..26
    c.hline(24, 28, 25, org[5])
    c.hline(24, 28, 26, org[3])
    # Wide flared single-edged Dadao blade (y=6..24, sharp edge facing left!)
    for by in range(7, 25):
        w_left = 24 if by < 15 else 25
        c.hline(w_left - 1, 28, by, stl[0])
        c.px(w_left, by, cwh[5] if by < 18 else stl[6])  # keen cutting edge
        c.px(w_left + 1, by, stl[5])
        if w_left + 2 <= 27:
            c.px(w_left + 2, by, stl[3])
        c.px(27, by, stl[2])  # thick blunt spine on right
    # Swept clipped dadao tip (y=5..7)
    c.hline(25, 27, 5, stl[0])
    c.hline(25, 27, 6, cwh[5])
    c.px(27, 6, stl[3])

    # 4) x=31..37: Centerpiece Green-Dragon Crescent Guan Dao (청룡언월도)
    socket_shadow(34)
    # Thick crimson-lacquered halberd pole (y=16..39)
    c.rect(33, 16, 35, 39, dwd[0])
    c.vline(34, 16, 38, aka[4])
    c.px(34, 38, org[4])  # butt spike ferrule
    # Ornate Golden Dragon-Mouth Blade Collar (y=14..17) + crimson tassel
    c.rect(32, 14, 36, 17, dwd[0])
    c.rect(33, 14, 35, 16, org[4])
    c.px(33, 14, org[5])
    c.px(34, 15, org[5])
    c.px(31, 16, red[3])
    c.px(31, 17, red[4])
    c.px(30, 18, red[2])
    c.px(31, 18, red[2])
    # Massive curved Guan Dao crescent blade (y=1..14, x=30..36)
    for by in range(2, 14):
        lx = 31 if by > 5 else (32 if by > 3 else 33)
        rx = 36 if by > 4 else 35
        c.hline(lx - 1, rx + 1, by, stl[0])
        c.px(lx, by, cwh[5])  # gleaming curved belly edge
        for mx in range(lx + 1, rx):
            c.px(mx, by, stl[5] if (mx + by) % 3 != 0 else stl[4])
        c.px(rx, by, stl[2])  # heavy notched back spine
    # Swept Guan Dao apex point & back hook
    c.px(34, 1, stl[0])
    c.px(34, 2, cwh[5])
    c.px(37, 7, stl[1])  # serrated dorsal hook
    c.px(37, 11, stl[1])

    # 5) x=40..43: Bare Noble Jian Straight Sword (보검 — double-edged straight blade)
    socket_shadow(41)
    # Hilt & lotus pommel at top or bottom? Swords in racks stand point-up or hilt-up; let's stand blade-up (classic display) with hilt resting on lower rail or crossbar!
    # Wait: a sword is shorter than polearms (~28px), so its hilt rests in the lower trough (y=31..39) while its blade passes through the upper crossbar notch up to y=9!
    c.rect(40, 31, 42, 39, dwd[0])
    c.vline(41, 32, 37, wod[3])
    c.px(41, 38, org[5])  # brass pommel + red tassel
    c.px(40, 39, red[3])
    c.px(40, 40, red[2])
    # Brass lotus crossguard (y=30..31)
    c.hline(39, 43, 30, org[5])
    c.hline(39, 43, 31, org[3])
    # Straight double-edged Jian blade (y=9..29)
    c.rect(40, 10, 42, 29, stl[1])
    c.vline(41, 9, 29, cwh[5])  # diamond central spine gleam
    c.vline(40, 11, 29, stl[5])
    c.vline(42, 11, 29, stl[3])
    c.px(41, 8, stl[0])

    # 6) x=45..47: Scabbarded Sect Jian (검집 보검 — jade-teal scabbard with brass fittings, hilt up!)
    socket_shadow(46)
    # Scabbard body resting from bottom rail y=39 up to throat y=17
    c.rect(45, 17, 47, 39, dwd[0])
    c.vline(46, 18, 38, mid[3])
    # Brass chape, middle suspension ring, and throat collar
    for fy in (17, 18, 27, 37, 38):
        c.px(46, fy, org[5])
        c.px(47, fy, org[3])
    # Brass guard & wrapped hilt at top (y=10..16) + draped red silk sword-knot
    c.hline(44, 48, 16, org[5])
    c.rect(45, 11, 47, 15, dwd[0])
    c.vline(46, 12, 15, cha[5])
    c.px(46, 11, org[5])
    c.px(44, 12, red[4])
    c.px(44, 13, red[3])
    c.px(44, 14, red[2])

    # 7) x=49..52: Crescent Halberd / Fangtian Huaji (방천화극)
    socket_shadow(50)
    # Dark hardwood shaft (y=14..39)
    c.rect(49, 14, 51, 39, dwd[0])
    c.vline(50, 14, 38, cha[4])
    # Central spear tip (y=3..13)
    c.vline(50, 2, 13, stl[0])
    c.vline(50, 3, 12, cwh[5])
    c.vline(49, 6, 11, stl[4])
    # Side crescent moon ear-blade on right (x=51..53, y=5..12)
    c.px(52, 5, stl[5])
    c.px(53, 6, cwh[4])
    c.px(53, 7, stl[5])
    c.px(52, 8, stl[4])
    c.px(51, 8, org[4])  # brass tie bar
    c.px(52, 9, stl[4])
    c.px(53, 10, stl[5])
    c.px(53, 11, cwh[4])
    c.px(52, 12, stl[3])
    # Red tassel under halberd collar
    c.px(49, 13, red[3])
    c.px(48, 14, red[4])
    c.px(49, 14, red[2])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w01-doj-plm — 48x48px (3x3, Class A)
# 경공·보법 수련 매화장 기둥 군락 — Cluster of seven staggered timber plum-blossom
# balance posts driven into packed earth.
# ---------------------------------------------------------------------------
def make_doj_plm() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    soi = R["soil"]
    ear = R["earth"]
    stn = R["stone"]
    kur = R["kuro"]
    stl = R["steel"]

    # --- Tamp-Packed Earth Base Pad (3/4 organic courtyard pit/mound around posts) ---
    c.ellipse(23.5, 34.5, 21.5, 11.5, soi[0])
    c.ellipse(23.5, 34.0, 20.5, 10.5, soi[2])
    c.ellipse(22.5, 33.0, 18.5, 9.0, soi[3])
    c.ellipse(21.0, 31.5, 14.5, 6.8, ear[2])

    # Subtle packed-earth grit, pebbles, and tamped ring texture
    pebbles = [
        (7, 33, soi[4]), (10, 38, soi[1]), (15, 41, ear[3]), (28, 42, soi[1]),
        (35, 39, soi[1]), (40, 34, soi[1]), (14, 28, ear[4]), (31, 28, ear[3]),
        (19, 43, stn[3]), (33, 36, stn[2]), (8, 36, stn[3]), (26, 26, ear[4]),
    ]
    for px_x, px_y, pcol in pebbles:
        c.px(px_x, px_y, pcol)

    def draw_plum_post(cx: int, y_top: int, y_base: int, rx: int = 4, banded: bool = True) -> None:
        """Draw one cylindrical 3/4 timber balance post driven into packed earth."""
        # Tamped soil collar + cast ground shadow down-right at base
        c.ellipse(cx + 1.5, y_base + 0.5, rx + 2.2, 2.6, soi[0])
        c.ellipse(cx, y_base, rx + 1.4, 2.0, soi[1])
        c.hline(cx - rx, cx + rx - 1, y_base + 1, soi[2])

        # Cylindrical vertical log shaft (x = cx - rx .. cx + rx)
        for y in range(y_top + 2, y_base + 1):
            c.px(cx - rx, y, dwd[0])
            c.px(cx + rx, y, dwd[0])
            for dx in range(-rx + 1, rx):
                # Cylindrical top-left lighting across timber bark/grain
                if dx <= -2:
                    col = flw[3]
                elif dx == -1:
                    col = flw[4]  # warm lit vertical wood strip
                elif dx == 0:
                    col = flw[3]
                elif dx == 1:
                    col = wod[3]
                else:
                    col = wod[2] if dx == rx - 1 else wod[1]
                # Bark / vertical wood grain striations
                if (y + cx * 3 + dx) % 6 == 0 and dx in (-1, 0, 1):
                    col = wod[2] if dx >= 0 else flw[2]
                c.px(cx + dx, y, col)

        # Rounded bottom burial contour into dirt
        c.hline(cx - rx + 1, cx + rx - 1, y_base, dwd[1])
        c.px(cx - rx + 1, y_base - 1, soi[2])
        c.px(cx + rx - 1, y_base - 1, soi[1])

        # Forged iron anti-split hoop band 4px below top face
        if banded and (y_base - y_top) >= 15:
            by = y_top + 5
            c.hline(cx - rx, cx + rx, by, kur[0])
            c.hline(cx - rx + 1, cx + rx - 1, by, stl[2])
            c.px(cx - 2, by, stl[5])
            c.px(cx - 1, by, stl[4])
            c.px(cx + 2, by, kur[2])

        # 3/4 Cut-Log Top Oval Face (visible flat stepping surface!)
        c.ellipse(cx, y_top + 2, rx + 0.3, 2.7, dwd[0])
        c.ellipse(cx, y_top + 2, rx - 0.7, 1.9, ced[4])
        # Top-left bright bevel highlight on cut end-grain
        c.hline(cx - 2, cx + 1, y_top + 1, ced[6])
        c.px(cx - 3, y_top + 2, ced[5])
        # Concentric heartwood ring + light footwork scuff in center
        c.px(cx, y_top + 2, cha[5])
        c.px(cx + 1, y_top + 2, flw[3])
        c.hline(cx - 2, cx + 2, y_top + 3, ced[3])

    # Strictly ordered back-to-front (increasing y_base) for crisp overlapping 3/4 depth:
    # 1. Back-center high post
    draw_plum_post(cx=24, y_top=4, y_base=27, rx=4, banded=True)
    # 2. Back-left mid-high post
    draw_plum_post(cx=13, y_top=9, y_base=30, rx=4, banded=True)
    # 3. Back-right high post
    draw_plum_post(cx=35, y_top=7, y_base=31, rx=4, banded=True)
    # 4. Center plum-heart apex post (tallest central focal post)
    draw_plum_post(cx=24, y_top=12, y_base=36, rx=4, banded=True)
    # 5. Front-left mid post
    draw_plum_post(cx=8, y_top=18, y_base=39, rx=4, banded=False)
    # 6. Front-right mid-tall post
    draw_plum_post(cx=39, y_top=16, y_base=39, rx=4, banded=True)
    # 7. Front-center entry stepping post (lowest starter post)
    draw_plum_post(cx=21, y_top=24, y_base=43, rx=4, banded=False)

    return c


# ---------------------------------------------------------------------------
# 4. mu-w01-doj-stone — 48x32px (3x2, Class A)
# 완력 단련 돌 자물쇠·석쇄 3종 — Row of carved stone weight-lifting locks
# and heavy iron training rings on a timber mat.
# ---------------------------------------------------------------------------
def make_doj_stone() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    stn = R["stone"]
    kaw = R["kawara"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    red = R["red"]

    # Ground contact shadow beneath heavy timber platform mat
    c.rect(3, 28, 45, 29, kur[0])
    c.hline(5, 43, 30, kur[1])

    # --- Heavy Joined Timber Platform Mat (x=2..45, y=16..28) ---
    c.rect(2, 16, 45, 28, dwd[0])
    c.px(2, 16, None)
    c.px(45, 16, None)
    # 3/4 Top plank deck (y=17..24) — 3 horizontal joined timber slats
    c.rect(3, 17, 44, 24, flw[3])
    c.hline(4, 43, 17, ced[5])  # top-left bright rim
    c.vline(3, 18, 24, ced[4])
    # Plank seams at y=19 and y=22
    c.hline(3, 44, 19, wod[2])
    c.hline(3, 44, 20, flw[4])
    c.hline(3, 44, 22, wod[2])
    c.hline(3, 44, 23, flw[3])
    # Front vertical thickness of timber mat (y=25..27)
    c.rect(3, 25, 44, 27, flw[1])
    c.hline(3, 44, 25, flw[2])
    # Iron corner bindings on mat corners
    for ix in (3, 4, 43, 44):
        c.px(ix, 17, kur[3])
        c.px(ix, 25, kur[2])
        c.px(ix, 26, kur[1])

    # --- 1) Left: Heavy Master Granite Stone Lock (대형 화강석 석쇄, x=5..18, y=4..24) ---
    # Cast shadow on mat
    c.hline(6, 19, 24, dwd[1])
    c.px(19, 23, dwd[1])
    # Padlock block body (x=5..18, y=11..23)
    c.rect(5, 11, 18, 23, stn[0])
    # 3/4 top beveled shoulders of stone block (y=12..13)
    c.rect(6, 12, 17, 13, stn[5])
    c.hline(6, 15, 12, stn[6])
    # Front chiseled granite face (y=14..22)
    c.rect(6, 14, 17, 22, stn[3])
    c.vline(6, 14, 22, stn[5])  # left lit bevel
    c.vline(17, 14, 22, stn[1])  # right shadow bevel
    c.hline(6, 17, 22, stn[1])
    # Recessed chiseled front panel + dark carved strength mark ('力'-like motif)
    c.rect(8, 15, 15, 20, stn[2])
    c.hline(9, 14, 16, stn[0])
    c.vline(11, 15, 20, stn[0])
    c.px(10, 19, stn[0])
    c.px(13, 17, stn[0])
    c.px(13, 18, stn[0])
    c.px(13, 19, stn[0])
    # Top arched stone grip handle (x=6..17, y=4..11) with open grip hole at y=8..10
    c.rect(6, 5, 17, 11, stn[0])
    c.px(6, 5, None)
    c.px(17, 5, None)
    # Lit upper round grip bar (y=5..7)
    c.hline(8, 15, 4, stn[0])
    c.hline(7, 16, 5, stn[6])
    c.hline(7, 16, 6, stn[4])
    c.hline(7, 16, 7, stn[2])
    # Left & right stone handle pillars (x=7..8, x=15..16, y=7..11)
    c.vline(7, 7, 11, stn[5])
    c.vline(8, 7, 11, stn[3])
    c.vline(15, 7, 11, stn[3])
    c.vline(16, 7, 11, stn[2])
    # Open cutout under handle bar (x=9..14, y=8..10) -> transparent above mat!
    c.rect(9, 8, 14, 10, None)
    c.hline(9, 14, 8, stn[0])  # underside outline of grip bar

    # --- 2) Center: Medium Bluestone Lock (중형 청석쇄, x=21..31, y=8..23) ---
    c.hline(22, 32, 23, dwd[1])
    # Block body (x=21..31, y=13..22)
    c.rect(21, 13, 31, 22, kaw[0])
    # 3/4 top face (y=14..15)
    c.hline(22, 30, 14, kaw[6])
    c.hline(22, 30, 15, kaw[5])
    # Front bluestone face (y=16..21)
    c.rect(22, 16, 30, 21, kaw[3])
    c.vline(22, 16, 21, kaw[5])
    c.vline(30, 16, 21, kaw[1])
    c.rect(24, 17, 28, 20, kaw[2])
    c.px(26, 18, kaw[0])
    c.px(26, 19, kaw[0])
    # Bluestone grip arch (x=22..30, y=8..13)
    c.rect(22, 8, 30, 13, kaw[0])
    c.px(22, 8, None)
    c.px(30, 8, None)
    c.hline(23, 29, 9, kaw[6])
    c.hline(23, 29, 10, kaw[4])
    c.vline(23, 10, 13, kaw[5])
    c.vline(29, 10, 13, kaw[2])
    # Cutout opening under handle (x=25..27, y=11..12)
    c.rect(25, 11, 27, 12, None)

    # --- 3) Right: Pair of Heavy Cast-Iron Training Rings (철환, x=33..43, y=11..24) ---
    # Bottom flat iron ring resting on timber mat (cx=38.5, cy=20.5, rx=4.8, ry=3.0)
    c.ellipse(38.5, 21.0, 4.8, 3.0, kur[0])
    c.ellipse(38.5, 20.5, 3.9, 2.2, kur[4])
    c.ellipse(38.5, 20.5, 2.0, 1.0, flw[2])  # mat visible through ring hole
    c.px(36, 19, stl[5])
    c.px(37, 19, stl[6])

    # Second heavy iron ring leaning tilted against the first (cx=37.5, cy=16.5, rx=4.2, ry=4.2)
    for y in range(11, 23):
        for x in range(32, 44):
            dx = (x - 37.5) / 4.2
            dy = (y - 16.5) / 4.2
            r2 = dx * dx + dy * dy
            if 0.22 <= r2 <= 1.05:
                if r2 >= 0.80 or r2 <= 0.34:
                    c.px(x, y, kur[0])
                else:
                    # Metallic iron shading with top-left specular gleam
                    if dx + dy < -0.35:
                        c.px(x, y, cwh[4])
                    elif dx + dy < 0.15:
                        c.px(x, y, stl[4])
                    else:
                        c.px(x, y, kur[2])
    # Red cloth grip wrap on upper-right arc of iron ring
    c.rect(40, 14, 41, 16, red[2])
    c.px(40, 14, red[4])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w01-doj-targ — 32x48px (2x3, Class A)
# 활·암기 수련 짚단 원형 과녁대 — Tripod-mounted woven straw archery target
# pierced by feathered bamboo arrows.
# ---------------------------------------------------------------------------
def make_doj_targ() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    soi = R["soil"]
    org = R["orange"]
    crm = R["cream"]
    kaw = R["kawara"]
    red = R["red"]
    whi = R["white"]
    kur = R["kuro"]

    # Ground contact shadow under 3 tripod feet + center drip shadow
    c.ellipse(15.5, 43.5, 12.5, 2.8, kur[0])
    c.ellipse(7.0, 44.5, 3.0, 1.5, kur[0])
    c.ellipse(24.5, 44.5, 3.0, 1.5, kur[0])

    # --- Rear Center Tripod Support Leg (x=14..17, y=28..42, recessed in shadow) ---
    c.rect(14, 29, 17, 42, dwd[0])
    c.vline(15, 29, 41, wod[3])
    c.vline(16, 29, 41, wod[1])

    # --- Front Left & Right Angled Timber Easel Legs + Top Apex Lashing ---
    # Left leg from apex (13, 3) down to foot (5, 45)
    for y in range(3, 46):
        t = (y - 3) / 42.0
        lx = int(round(13.0 - t * 8.0))
        c.px(lx - 1, y, dwd[0])
        c.px(lx, y, flw[4])
        c.px(lx + 1, y, flw[2])
        c.px(lx + 2, y, dwd[0])
    # Right leg from apex (18, 3) down to foot (26, 45)
    for y in range(3, 46):
        t = (y - 3) / 42.0
        rx = int(round(18.0 + t * 8.0))
        c.px(rx - 2, y, dwd[0])
        c.px(rx - 1, y, flw[3])
        c.px(rx, y, flw[1])
        c.px(rx + 1, y, dwd[0])

    # Hemp rope apex lashing at top of tripod (x=12..19, y=4..7)
    c.rect(12, 4, 19, 7, dwd[0])
    c.hline(13, 18, 5, cha[7])
    c.hline(13, 18, 6, cha[5])

    # Lower horizontal wooden rest bar supporting the straw disc (x=5..26, y=30..33)
    c.rect(5, 30, 26, 33, dwd[0])
    c.hline(6, 25, 31, flw[4])
    c.hline(6, 25, 32, flw[2])

    # --- Thick Braided Straw Target Disc (3/4 rim thickness on left + front circular face) ---
    # 3/4 Cylindrical Straw Rim Edge shifted 2px top-left (cx=14.5, cy=19.0, r=11.8)
    for y in range(6, 33):
        for x in range(2, 28):
            dx = (x - 14.5) / 11.6
            dy = (y - 19.0) / 11.6
            d = math.hypot(dx, dy)
            if d <= 1.03:
                if d >= 0.92:
                    c.px(x, y, dwd[0])
                else:
                    # Braided straw side-edge thickness
                    c.px(x, y, cha[6] if (x + y) % 2 == 0 else cha[4])

    # Front Target Face (cx=16.0, cy=19.5, r=11.0) with concentric painted straw rings
    cx_t, cy_t, r_t = 16.0, 19.5, 11.0
    for y in range(7, 33):
        for x in range(4, 29):
            dx = x - cx_t
            dy = y - cy_t
            dist = math.hypot(dx, dy)
            if dist <= r_t:
                light_bias = (-dx - dy) / (r_t * 1.4)  # + top-left, - bottom-right
                grain = ((x * 3 + y * 5) % 4) == 0
                if dist >= 10.1:
                    col = dwd[0]
                elif dist >= 8.2:
                    # Outer golden woven straw rope rim
                    if light_bias > 0.2:
                        col = org[5] if not grain else cha[6]
                    elif light_bias > -0.25:
                        col = cha[6] if not grain else cha[5]
                    else:
                        col = cha[4] if not grain else soi[3]
                elif dist >= 5.9:
                    # Indigo-ink painted ring over straw coils
                    if light_bias > 0.15:
                        col = kaw[3] if not grain else kaw[4]
                    else:
                        col = kaw[1] if not grain else kaw[2]
                elif dist >= 3.4:
                    # White lime painted ring over straw coils
                    if light_bias > 0.1:
                        col = crm[6] if not grain else crm[5]
                    else:
                        col = crm[4] if not grain else crm[3]
                else:
                    # Crimson lacquer bullseye center
                    if light_bias > 0.2:
                        col = red[4]
                    elif light_bias > -0.2:
                        col = red[3]
                    else:
                        col = red[1]
                c.px(x, y, col)

    # Hemp binding stitches at 4 cardinal points of outer straw rim
    for bx, by in ((16, 9), (16, 29), (6, 19), (26, 19)):
        c.px(bx, by, soi[2])

    # --- Three Feathered Bamboo Arrows Piercing the Target ---
    def draw_arrow(hit_x: int, hit_y: int, tail_x: int, tail_y: int) -> None:
        # Dark puncture hole + cast shadow line down-right across straw face
        c.px(hit_x, hit_y, dwd[0])
        c.line(hit_x, hit_y + 1, hit_x + 3, hit_y + 3, dwd[1])
        # Bamboo arrow shaft angling forward-left toward viewer
        c.line(hit_x, hit_y, tail_x, tail_y, cha[7])
        c.line(hit_x, hit_y - 1, tail_x, tail_y - 1, dwd[0])
        # White & crimson feather fletching at tail
        c.px(tail_x, tail_y - 1, whi[6])
        c.px(tail_x + 1, tail_y - 2, whi[5])
        c.px(tail_x - 1, tail_y, whi[6])
        c.px(tail_x, tail_y + 1, red[4])
        c.px(tail_x + 1, tail_y + 1, whi[4])

    # Bullseye dead-center arrow!
    draw_arrow(hit_x=16, hit_y=19, tail_x=9, tail_y=14)
    # Tight grouping second arrow in upper-right bullseye edge
    draw_arrow(hit_x=18, hit_y=17, tail_x=12, tail_y=11)
    # Outer white/ink ring hit on lower-right
    draw_arrow(hit_x=20, hit_y=23, tail_x=14, tail_y=20)

    return c


# ---------------------------------------------------------------------------
# 6. mu-w01-doj-sand — 32x32px (2x2, Class A)
# 철사장 단련 모래 가마·타격대 — Sturdy timber training frame holding a heavy
# canvas iron-palm sandbag.
# ---------------------------------------------------------------------------
def make_doj_sand() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    crm = R["cream"]
    brk = R["brick"]
    kur = R["kuro"]
    stl = R["steel"]
    org = R["orange"]

    # Ground contact shadow + spilled golden sand grains at base
    c.rect(3, 27, 28, 29, kur[0])
    c.hline(5, 26, 30, kur[1])
    c.px(13, 29, cha[6])
    c.px(18, 28, cha[5])

    # --- 3/4 Base Skid Feet (left x=3..7, right x=24..28, y=22..29) ---
    for sx in (3, 24):
        c.rect(sx, 22, sx + 4, 29, dwd[0])
        c.px(sx, 22, None)
        c.px(sx + 4, 22, None)
        # 3/4 top plane of skid (y=23..25)
        c.rect(sx + 1, 23, sx + 3, 25, flw[4])
        c.hline(sx + 1, sx + 3, 23, ced[5])
        # Front end-grain of skid (y=26..28)
        c.rect(sx + 1, 26, sx + 3, 28, flw[1])
        c.px(sx + 1, 26, flw[2])

    # Lower rear stabilizing cross-brace + striking platform shelf (x=7..24, y=21..26)
    c.rect(7, 21, 24, 26, dwd[0])
    # 3/4 wide wooden striking/cradle table top (y=21..23)
    c.rect(8, 21, 23, 23, flw[3])
    c.hline(8, 23, 21, flw[4])
    # Front beam face (y=24..25)
    c.rect(8, 24, 23, 25, flw[1])

    # --- Heavy Left & Right Upright Timber Posts (x=4..7 and x=24..27, y=4..25) ---
    for px0, lit in ((4, True), (24, False)):
        c.rect(px0, 4, px0 + 3, 25, dwd[0])
        c.vline(px0 + 1, 5, 24, flw[4] if lit else flw[3])
        c.vline(px0 + 2, 5, 24, flw[2] if lit else flw[1])
        # Diagonal corner gusset braces under top beam
        if lit:
            c.line(8, 8, 10, 6, flw[2])
            c.line(8, 9, 11, 6, dwd[0])
        else:
            c.line(23, 8, 21, 6, flw[1])
            c.line(23, 9, 20, 6, dwd[0])

    # --- Overhead 3/4 Heavy Timber Crossbeam (x=2..29, y=1..6) ---
    c.rect(2, 1, 29, 6, dwd[0])
    c.px(2, 1, None)
    c.px(29, 1, None)
    # 3/4 Top plane of crossbeam (y=2..3)
    c.hline(3, 28, 2, ced[5])
    c.hline(3, 28, 3, flw[4])
    # Front elevation of crossbeam (y=4..5) with iron corner straps
    c.hline(3, 28, 4, flw[2])
    c.hline(3, 28, 5, flw[1])
    for ix in (5, 6, 15, 16, 25, 26):
        c.px(ix, 3, kur[2])
        c.px(ix, 4, stl[4])
        c.px(ix, 5, kur[1])

    # Iron suspension ring & twisted hemp rope holding sandbag (x=14..17, y=6..9)
    c.rect(14, 6, 17, 9, dwd[0])
    c.px(15, 6, stl[5])
    c.px(16, 6, stl[3])
    # Flared tied canvas top tuft & hemp cinch knot (y=7..10)
    c.rect(12, 7, 19, 9, dwd[0])
    c.hline(13, 18, 7, crm[5])
    c.hline(13, 18, 8, ced[4])
    c.hline(13, 18, 9, cha[6])  # golden hemp cinch cord
    c.px(17, 9, cha[4])

    # --- Plump Heavy Canvas Iron-Palm Sandbag (x=9..22, y=10..23) ---
    # Bulging heavy sack resting firmly down onto the lower striking cradle!
    c.ellipse(15.5, 22.8, 6.5, 1.8, dwd[1])  # contact shadow on cradle plank
    for y in range(10, 24):
        bulge = 1 if 13 <= y <= 20 else 0
        x0 = 10 - bulge
        x1 = 21 + bulge
        c.px(x0, y, dwd[0])
        c.px(x1, y, dwd[0])
        for x in range(x0 + 1, x1):
            # Is this inside the dark-leather / red-lacquered palm-strike target band (y=14..18)?
            in_band = 14 <= y <= 18
            if in_band:
                if x <= x0 + 2:
                    col = brk[4]
                elif x <= 15:
                    col = brk[3]
                elif x <= 18:
                    col = brk[2]
                else:
                    col = brk[1]
                # Chalked palm-print dust mark in center of strike band!
                if (x, y) in ((14, 15), (15, 16), (14, 16), (15, 17), (16, 16)):
                    col = ced[4]
            else:
                # Coarse heavy off-white/hemp canvas shading
                if x <= x0 + 2:
                    col = crm[5]
                elif x <= 15:
                    col = crm[4] if (x + y) % 3 != 0 else ced[5]
                elif x <= 18:
                    col = ced[4]
                else:
                    col = ced[2]
            c.px(x, y, col)

    # Bottom seam & stitched vertical hemp seam down right-center of sack
    c.hline(10, 21, 23, dwd[0])
    c.hline(11, 20, 22, ced[2])
    for sy in (11, 13, 19, 21):
        c.px(17, sy, wod[2])
    # Hemp border cords binding top & bottom of leather strike zone
    c.hline(10, 21, 14, cha[5])
    c.px(20, 14, cha[3])
    c.hline(10, 21, 18, cha[5])
    c.px(20, 18, cha[3])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w01-doj-jar — 32x32px (2x2, Class A)
# 내공·장력 수련 대형 청동 물항아리 — Wide-mouthed heavy bronze water cauldron
# used for palm-slap strength training.
# ---------------------------------------------------------------------------
def make_doj_jar() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    soi = R["soil"]
    cha = R["cha"]
    org = R["orange"]
    mid = R["midori"]
    mos = R["moss"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    kur = R["kuro"]
    pav = R["pavement"]

    # Wet splashed ground shadow + water droplets around cauldron feet
    c.ellipse(15.5, 27.2, 12.2, 3.4, kur[0])
    c.ellipse(15.5, 27.5, 10.5, 2.5, gls[0])
    for wx, wy in ((3, 27), (5, 29), (27, 28), (25, 30)):
        c.px(wx, wy, pav[1])

    # --- Three Cast-Bronze Claw Feet grounding the heavy vessel (y=24..29) ---
    for fx in (6, 14, 22):
        c.rect(fx, 25, fx + 3, 28, mid[0])
        c.px(fx + 1, 26, cha[4] if fx < 20 else mid[2])
        c.px(fx + 1, 27, soi[2])
        c.px(fx + 2, 27, mid[1])
        c.hline(fx, fx + 3, 29, kur[0])

    # --- Heavy Swelling Cast-Bronze Cauldron Body (x=3..28, y=9..26) ---
    for y in range(10, 27):
        # Rounded squat cauldron profile widest at y=16..19
        t = (y - 17.5) / 8.8
        half_w = int(round(12.4 * math.sqrt(max(0.15, 1.0 - 0.52 * t * t))))
        x0 = 15 - half_w
        x1 = 16 + half_w
        c.px(x0, y, mid[0])
        c.px(x1, y, mid[0])
        for x in range(x0 + 1, x1):
            nx = (x - 15.5) / max(half_w, 1)
            ny = (y - 16.0) / 10.0
            # Embossed taotie / cloud-scroll bronze belly band at y=16..20
            is_band = 16 <= y <= 20
            if is_band and (y in (16, 20)):
                # Raised bronze ridge borders
                col = cha[5] if nx < -0.1 else (soi[3] if nx < 0.4 else mid[1])
            elif is_band:
                # Verdigris patinated bronze relief pattern
                motif = ((x - 5) % 4 in (0, 1) and y == 18) or ((x - 5) % 4 == 2 and y in (17, 19))
                if motif:
                    col = cha[5] if nx < 0.0 else soi[3]
                else:
                    col = mid[4] if nx < -0.2 else (mid[3] if nx < 0.35 else mid[1])
            else:
                # Aged cast bronze + verdigris patina shading
                shade = -nx * 0.7 - ny * 0.45
                if shade > 0.38:
                    col = cha[5]  # warm burnished bronze sheen top-left
                elif shade > 0.12:
                    col = mos[3] if (x + y) % 3 == 0 else soi[3]
                elif shade > -0.22:
                    col = mid[2] if (x + y) % 2 == 0 else soi[2]
                else:
                    col = mid[1] if nx < 0.72 else mid[0]
            c.px(x, y, col)

    # Bottom contour outline of cauldron belly
    c.hline(8, 23, 26, mid[0])

    # --- Left & Right Heavy Cast-Bronze Beast-Ring Handles (y=15..21) ---
    # Left ring handle (x=1..4)
    c.rect(1, 15, 3, 20, mid[0])
    c.vline(2, 16, 19, cha[5])
    c.px(2, 15, cha[6])
    # Right ring handle (x=28..30)
    c.rect(28, 15, 30, 20, mid[0])
    c.vline(29, 16, 19, soi[3])
    c.px(29, 16, cha[4])

    # --- Wide Rolled 3/4 Elliptical Bronze Mouth Rim (cx=15.5, cy=8.8, rx=12.2, ry=4.8) ---
    c.ellipse(15.5, 8.8, 12.3, 4.9, mid[0])
    c.ellipse(15.5, 8.8, 11.4, 4.1, soi[3])
    # Top-left burnished golden-bronze lip highlight (polished by thousands of palm strikes!)
    for x in range(5, 25):
        for y in range(4, 13):
            dx = (x - 15.5) / 11.2
            dy = (y - 8.8) / 4.0
            r2 = dx * dx + dy * dy
            if 0.62 <= r2 <= 1.02:
                if dx + dy < -0.35:
                    c.px(x, y, cha[7] if dx < -0.2 else cha[6])
                elif dx + dy < 0.25:
                    c.px(x, y, cha[5])
                else:
                    c.px(x, y, soi[2])

    # --- Shimmering Water Filled Inside Wide Mouth + Palm-Slap Concentric Ripples ---
    c.ellipse(15.5, 9.2, 9.2, 3.0, mid[0])
    for y in range(6, 13):
        for x in range(6, 26):
            dx = (x - 15.5) / 8.8
            dy = (y - 9.3) / 2.6
            dist = math.hypot(dx, dy)
            if dist <= 1.0:
                # Inner shadow cast by rear-left bronze lip + concentric ripple rings
                if dy < -0.55:
                    col = gls[1]  # inner bronze wall shadow on water
                elif 0.66 <= dist <= 0.80:
                    col = gls[5] if dx < 0.3 else tea[3]  # outer ripple crest
                elif 0.28 <= dist <= 0.42:
                    col = gls[6] if dx < 0.2 else gls[4]  # inner ripple crest
                elif dist < 0.16:
                    col = whi[6]  # central water droplet glint
                else:
                    col = gls[3] if dx < 0 else gls[2]
                c.px(x, y, col)

    return c


# ---------------------------------------------------------------------------
# 8. mu-w01-doj-gong — 32x48px (2x3, Class A)
# 대련 개시 황동 징·나무 틀 — Burnished brass sparring gong hung in a lacquered
# stand with padded mallet.
# ---------------------------------------------------------------------------
def make_doj_gong() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    brk = R["brick"]
    aka = R["aka"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    crm = R["cream"]
    whi = R["white"]
    kur = R["kuro"]

    # Ground contact shadow
    c.rect(3, 43, 28, 45, kur[0])
    c.hline(5, 26, 46, kur[1])

    # --- 3/4 Red-Lacquered Footed Base Sleepers (left x=3..8, right x=23..28, y=38..45) ---
    for sx in (3, 23):
        c.rect(sx, 38, sx + 5, 45, dwd[0])
        c.px(sx, 38, None)
        c.px(sx + 5, 38, None)
        # 3/4 top face of sleeper (y=39..41)
        c.rect(sx + 1, 39, sx + 4, 41, aka[4])
        c.hline(sx + 1, sx + 4, 39, aka[5])
        # Front face (y=42..44) with brass stud
        c.rect(sx + 1, 42, sx + 4, 44, brk[1])
        c.px(sx + 2, 43, org[4])

    # Lower carved red-lacquered stretcher bar (x=8..23, y=39..42)
    c.rect(8, 39, 23, 42, dwd[0])
    c.hline(9, 22, 40, aka[4])
    c.hline(9, 22, 41, brk[2])

    # --- Left & Right Vermilion-Lacquered Upright Posts (x=5..8 and x=23..26, y=8..41) ---
    for px0, is_l in ((5, True), (23, False)):
        c.rect(px0, 8, px0 + 3, 41, dwd[0])
        c.vline(px0 + 1, 9, 40, aka[4] if is_l else brk[3])
        c.vline(px0 + 2, 9, 40, brk[2] if is_l else brk[1])
        # Carved lattice bracket under top crossbeam (y=10..13)
        bx = px0 + 4 if is_l else px0 - 2
        c.rect(bx, 10, bx + 1, 12, dwd[0])
        c.px(bx, 11, org[4])

    # --- Upturned Wuxia Gateway Top Crossbeam (x=1..30, y=3..10) ---
    # Swept upturned cloud-wing tips at (1..4, y=2..6) and (27..30, y=2..6)
    c.rect(2, 4, 29, 9, dwd[0])
    for wx, side in ((1, -1), (30, 1)):
        c.rect(wx if side < 0 else 28, 2, (wx + 2) if side < 0 else 30, 6, dwd[0])
    c.px(2, 3, aka[5])
    c.px(3, 4, aka[5])
    c.px(29, 3, aka[4])
    c.px(28, 4, aka[4])
    # 3/4 Top plane of crossbeam (y=5..6)
    c.hline(3, 28, 5, aka[5])
    c.hline(3, 28, 6, aka[4])
    # Front face of crossbeam (y=7..8) with central golden crest & brass hanging rings
    c.hline(3, 28, 7, brk[3])
    c.hline(3, 28, 8, brk[1])
    c.rect(14, 5, 17, 8, org[4])
    c.hline(15, 16, 5, org[5])
    c.px(11, 9, org[4])
    c.px(20, 9, org[4])

    # Crimson braided silk suspension cords holding gong (y=10..15)
    c.line(11, 10, 12, 15, red[3])
    c.line(12, 10, 13, 15, dwd[0])
    c.line(20, 10, 19, 15, red[3])
    c.line(21, 10, 20, 15, dwd[0])

    # --- Large Burnished Brass Gong (황동 징, cx=15.5, cy=24.0, r=8.6) ---
    # 3/4 1px hammered rim depth on left side
    c.ellipse(14.7, 24.0, 8.6, 8.8, dwd[0])
    for y in range(15, 34):
        for x in range(6, 25):
            dx = x - 15.5
            dy = y - 24.0
            dist = math.hypot(dx, dy)
            if dist <= 8.6:
                if dist >= 7.6:
                    c.px(x, y, dwd[0])
                elif 6.6 <= dist < 7.6:
                    # Turned outer brass flange rim
                    c.px(x, y, org[5] if (dx + dy) < 0 else org[2])
                elif 2.8 <= dist < 3.6:
                    # Dark hammered concentric groove around central boss
                    c.px(x, y, org[1] if (dx + dy) > 0 else org[2])
                elif dist < 2.8:
                    # Raised central striking boss dome!
                    if dx <= -0.4 and dy <= -0.4:
                        c.px(x, y, whi[6] if (dx > -1.4 and dy > -1.4) else org[5])
                    elif dx + dy < 0.8:
                        c.px(x, y, org[4])
                    else:
                        c.px(x, y, org[3])
                else:
                    # Diagonal metallic anisotropic gleam across hammered brass disc
                    band = dx * 0.75 + dy * 0.65
                    if -2.4 <= band <= -0.8:
                        col = aka[7]  # bright pale gold sheen band
                    elif -4.2 <= band < -2.4 or (-0.8 < band <= 1.0):
                        col = org[5] if dx < 0 else cha[7]
                    elif band < -4.2 or (1.0 < band <= 3.2):
                        col = org[4]
                    elif 3.2 < band <= 5.2:
                        col = org[3]
                    else:
                        col = org[2]
                    c.px(x, y, col)

    # Decorative crimson silk tassel hanging beneath gong bottom rim (x=15..16, y=33..38)
    c.rect(14, 33, 17, 38, dwd[0])
    c.px(15, 33, org[4])
    c.px(16, 33, org[3])
    c.vline(15, 34, 37, red[4])
    c.vline(16, 34, 37, red[2])

    # --- Padded Striking Mallet (징채) hung on peg on right upright (x=25..30, y=18..31) ---
    c.px(26, 18, org[4])  # brass hanging peg
    # Hardwood handle (x=27..28, y=18..26)
    c.rect(26, 18, 29, 26, dwd[0])
    c.vline(27, 19, 26, cha[6])
    c.vline(28, 19, 26, cha[4])
    # Plump padded cloth mallet head at bottom (x=25..30, y=26..31)
    c.rect(25, 26, 30, 31, dwd[0])
    c.rect(26, 27, 29, 30, red[3])
    c.px(26, 27, red[4])
    c.px(27, 27, crm[5])  # white cord cinch band
    c.px(28, 27, crm[4])
    c.px(29, 30, red[1])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w01-doj-bnch — 48x16px (3x1, Class A)
# 연무장 수건·물통 놓인 나무 벤치 — Weathered pine training-yard bench holding
# folded white towels and gourd flasks (plus small wooden water bucket).
# ---------------------------------------------------------------------------
def make_doj_bnch() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    org = R["orange"]
    whi = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    red = R["red"]
    gls = R["glass"]
    kur = R["kuro"]

    # Ground contact shadow along 3-tile low bench footprint
    c.hline(4, 43, 14, kur[0])
    c.hline(6, 41, 15, kur[1])

    # --- Three Pair of Splayed Pine Trestle Legs + Lower Stretcher (y=9..14) ---
    # Lower horizontal stretcher rail under seat
    c.hline(7, 40, 12, dwd[1])
    c.hline(7, 40, 11, wod[2])
    for lx in (6, 22, 38):
        # Back leg peeking 1px higher/inner in dark shade
        c.rect(lx + 2, 9, lx + 4, 13, dwd[0])
        c.vline(lx + 3, 10, 12, wod[1])
        # Front trestle leg
        c.rect(lx, 9, lx + 3, 14, dwd[0])
        c.vline(lx + 1, 10, 13, ced[3])
        c.vline(lx + 2, 10, 13, flw[2])

    # --- Weathered Pine Bench Top Plank (x=2..45, y=4..10) ---
    c.rect(2, 4, 45, 10, dwd[0])
    c.px(2, 4, None)
    c.px(45, 4, None)
    # 3/4 Top seat surface: two joined weathered pine boards (y=5..8)
    c.hline(3, 44, 5, ced[5])  # sunlit rear-top pine bevel
    c.hline(3, 44, 6, ced[4])
    c.hline(3, 44, 7, wod[3])  # longitudinal gap between the two seat boards
    c.hline(3, 44, 8, ced[3])
    # Weathered knots, tenon pegs, & wood grain streaks
    for kx in (5, 23, 41):
        c.px(kx, 6, wod[3])
        c.px(kx + 1, 8, wod[3])
    for gx in (12, 19, 28, 34):
        c.px(gx, 5, ced[6])
        c.px(gx + 1, 6, ced[3])
    # Front vertical edge of thick pine seat plank (y=9)
    c.hline(3, 44, 9, flw[1])
    c.px(3, 8, ced[5])

    # --- Props Resting on the Bench ---
    # 1) Left (x=8..18, y=2..8): Stack of two neatly folded white cotton training towels
    c.hline(9, 19, 8, wod[2])  # contact shadow on bench
    c.rect(8, 2, 18, 7, cwh[0])
    # Bottom folded towel (y=5..6)
    c.hline(9, 17, 5, whi[5])
    c.hline(9, 17, 6, cwh[3])
    c.px(15, 6, blu[3])  # indigo sect stripe on towel hem
    c.px(16, 6, blu[3])
    # Upper folded towel slightly offset (x=9..17, y=2..4)
    c.hline(9, 17, 2, cwh[0])
    c.hline(9, 17, 3, whi[6])  # crisp sunlit white cotton top
    c.hline(9, 17, 4, whi[4])
    c.px(14, 3, blu[4])  # indigo sect stripe
    c.px(15, 3, blu[3])
    # Draped towel corner hanging 2px over front bench edge (x=10..13, y=7..9)
    c.rect(10, 7, 13, 9, cwh[0])
    c.hline(11, 12, 7, whi[5])
    c.hline(11, 12, 8, cwh[3])

    # 2) Center (x=22..32, y=0..8): Pair of Calabash Gourd Water Flasks (호리병 2종)
    # Tall upright double-bulb gourd flask (x=22..27, y=1..8)
    c.hline(23, 28, 8, wod[2])
    # Lower plump gourd belly (x=22..27, y=4..7)
    c.rect(22, 4, 27, 7, dwd[0])
    c.rect(23, 5, 26, 6, org[4])
    c.px(23, 4, cha[7])
    c.px(24, 5, org[5])
    c.px(26, 6, cha[4])
    # Narrow waist + upper gourd bulb (x=23..26, y=2..4) + red cork stopper (y=1)
    c.rect(23, 2, 26, 3, dwd[0])
    c.px(24, 2, cha[7])
    c.px(25, 2, org[4])
    c.px(24, 3, red[3])  # crimson braided cord tied around gourd waist!
    c.px(25, 3, red[2])
    c.px(24, 1, red[4])  # crimson stopper plug
    c.px(25, 1, dwd[0])
    c.px(21, 6, red[3])  # trailing cord loop on bench

    # Second smaller tilted gourd flask beside it (x=28..32, y=3..8)
    c.rect(28, 4, 32, 7, dwd[0])
    c.rect(29, 5, 31, 6, cha[6])
    c.px(29, 5, cha[7])
    c.px(31, 6, cha[4])
    c.px(30, 3, red[3])

    # 3) Right (x=34..42, y=1..8): Hooped Wooden Water Pail (연무장 물통) filled with fresh water
    c.hline(35, 42, 8, wod[2])
    c.rect(34, 2, 41, 7, dwd[0])
    # Bucket staves (y=4..6) + dark iron hoop at y=5
    for bx in range(35, 41):
        c.px(bx, 4, cha[6] if bx < 38 else cha[4])
        c.px(bx, 5, kur[2] if bx >= 38 else kur[4])
        c.px(bx, 6, cha[5] if bx < 38 else cha[3])
    # 3/4 Open water surface at top of bucket (x=35..40, y=2..3) + raised side ear-handles
    c.hline(35, 40, 2, ced[6])
    c.hline(35, 40, 3, gls[4])
    c.px(36, 3, gls[6])  # water glint
    c.px(39, 3, gls[2])
    c.px(35, 1, dwd[0])
    c.px(40, 1, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w01-doj-mat — 64x48px (4x3, Class C, decal)
# 태극 문양 석재 비무대 바닥 원형(바닥) — Walkable circular carved pale-and-dark
# stone Taiji sparring arena floor medallion.
# ---------------------------------------------------------------------------
def make_doj_mat() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stn = R["stone"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    pav = R["pavement"]
    crm = R["cream"]
    kin = R["kinari"]
    con = R["concrete"]

    # Walkable Class C ground medallion: foreshortened 3/4 ellipse (60x44px inside 64x48)
    # Zero drop-shadow extrusion so actors walk flush across carved stone masonry.
    cx, cy = 31.5, 23.5
    rx, ry = 29.5, 21.5

    # Rotate Taiji S-curve slightly (~22 deg) for dynamic martial-arts courtyard composition
    theta_rot = math.radians(22.0)
    cos_t = math.cos(theta_rot)
    sin_t = math.sin(theta_rot)

    for y in range(self_h := c.h):
        for x in range(self_w := c.w):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r = math.hypot(nx, ny)
            if r > 1.0:
                continue

            ang = math.atan2(ny, nx)  # -pi .. pi
            light = (-nx * 0.7 - ny * 0.7)  # top-left directional stone bevel light
            speck = ((x * 7 + y * 13) % 11) == 0

            # 1) Outer Flush Chiseled Stone Curb Border (0.965 < r <= 1.0)
            if r > 0.962:
                c.px(x, y, stn[0])
                continue

            # 2) Segmented Radial Granite Border Ring (0.835 < r <= 0.962)
            if r > 0.835:
                # 16 radial mortar joints around perimeter
                seg_pos = ((ang + math.pi) / (2.0 * math.pi)) * 16.0
                frac = abs(seg_pos - round(seg_pos))
                if frac < 0.028 or r < 0.855:
                    col = stn[1]  # inlaid mortar groove
                elif r > 0.935:
                    col = stn[5] if light > -0.1 else stn[2]  # flush chiseled outer bevel
                else:
                    if light > 0.25:
                        col = stn[5] if not speck else stn[4]
                    elif light > -0.25:
                        col = stn[4] if not speck else stn[3]
                    else:
                        col = stn[3] if not speck else stn[2]
                c.px(x, y, col)
                continue

            # 3) Recessed Bagua Trigram Bluestone Band (0.645 < r <= 0.835)
            if r > 0.645:
                if r < 0.672:
                    # Pale carved jade-stone inner fillet ring
                    col = con[6] if light > 0 else con[4]
                elif r < 0.692:
                    col = stn[0]  # crisp chiseled groove framing the Taiji core
                else:
                    # 8 sectors for Bagua radial masonry slabs
                    sec8 = ((ang + math.pi + math.pi / 8.0) / (2.0 * math.pi)) * 8.0
                    f8 = abs(sec8 - round(sec8))
                    if f8 < 0.020:
                        col = kaw[1]
                    else:
                        col = kaw[3] if light > 0.1 else (kaw[2] if not speck else ibu[2])
                c.px(x, y, col)
                continue

            # 4) Central Carved Pale-Marble & Dark-Bluestone Taiji (r <= 0.645)
            # Normalize inside Taiji radius R_taiji = 0.645
            tx_raw = nx / 0.645
            ty_raw = ny / 0.645
            tx = tx_raw * cos_t - ty_raw * sin_t
            ty = tx_raw * sin_t + ty_raw * cos_t

            d_top = math.hypot(tx, ty + 0.5)   # upper lobe center (0, -0.5)
            d_bot = math.hypot(tx, ty - 0.5)   # lower lobe center (0, +0.5)

            # Classic Yin-Yang membership + carved stone mortar seam detection
            in_eye = (d_top <= 0.165) or (d_bot <= 0.165)
            on_eye_seam = (0.135 <= d_top <= 0.175) or (0.135 <= d_bot <= 0.175)

            if d_top < 0.5:
                is_yang = True
                s_dist = abs(0.5 - d_top) if tx < 0 else min(abs(0.5 - d_top), abs(tx) + 1.0)
            elif d_bot < 0.5:
                is_yang = False
                s_dist = abs(0.5 - d_bot) if tx >= 0 else min(abs(0.5 - d_bot), abs(tx) + 1.0)
            else:
                is_yang = tx >= 0.0
                s_dist = min(abs(tx), abs(d_top - 0.5), abs(d_bot - 0.5))

            # Flip polarity inside the two Yin/Yang eyes
            if d_top < 0.155:
                is_yang = False
            elif d_bot < 0.155:
                is_yang = True

            # Check if pixel sits on the carved S-curve mortar seam or eye seam
            on_s_seam = (not in_eye) and (
                (tx < 0.04 and abs(d_top - 0.5) < 0.048)
                or (tx > -0.04 and abs(d_bot - 0.5) < 0.048)
            )

            if on_eye_seam or on_s_seam:
                col = stn[0] if not is_yang else stn[1]
            elif is_yang:
                # Pale carved white-limestone / marble masonry (with subtle ashlar grid joints!)
                joint = (x % 12 == 0 and (y // 8) % 2 == 0) or (y % 8 == 0)
                if joint:
                    col = kin[2]
                elif light > 0.22:
                    col = crm[6] if not speck else kin[5]
                elif light > -0.22:
                    col = crm[5] if not speck else crm[4]
                else:
                    col = kin[3] if not speck else crm[3]
            else:
                # Deep carved青石 bluestone / dark slate masonry (with subtle ashlar grid joints!)
                joint = ((x + 6) % 12 == 0 and (y // 8) % 2 == 1) or (y % 8 == 4)
                if joint:
                    col = kaw[0]
                elif light > 0.22:
                    col = kaw[3] if not speck else ibu[3]
                elif light > -0.22:
                    col = kaw[2] if not speck else pav[1]
                else:
                    col = kaw[1]

            c.px(x, y, col)

    # --- Chisel Crisp 8 Bagua Trigrams (팔괘: 3 stacked stone bars each) on the Bagua Ring ---
    # Placed at N, S, E, W, NW, NE, SW, SE around r_mid = 0.76
    bagua_specs = [
        (0, -1, (1, 1, 1)),    # North: Qian (☰ unbroken x3)
        (0, 1, (0, 0, 0)),     # South: Kun (☷ broken x3)
        (-1, 0, (1, 0, 1)),    # West: Li (☲)
        (1, 0, (0, 1, 0)),     # East: Kan (☵)
        (-0.71, -0.71, (0, 1, 1)),  # NW: Dui
        (0.71, -0.71, (1, 0, 0)),   # NE: Gen
        (-0.71, 0.71, (1, 1, 0)),   # SW: Xun
        (0.71, 0.71, (0, 0, 1)),    # SE: Zhen
    ]
    for dx_u, dy_u, bars in bagua_specs:
        bx_c = int(round(cx + dx_u * rx * 0.76))
        by_c = int(round(cy + dy_u * ry * 0.75))
        horizontal_bars = abs(dy_u) >= abs(dx_u)
        for idx_b, solid in enumerate(bars):
            off = (idx_b - 1) * 2
            if horizontal_bars:
                yy = by_c + off
                for xx in range(bx_c - 2, bx_c + 3):
                    if not solid and xx == bx_c:
                        c.px(xx, yy, kaw[1])  # broken trigram center gap
                    else:
                        c.px(xx, yy, crm[5])
            else:
                xx = bx_c + off
                for yy in range(by_c - 2, by_c + 3):
                    if not solid and yy == by_c:
                        c.px(xx, yy, kaw[1])
                    else:
                        c.px(xx, yy, crm[5])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w01-doj-wood", 2, 3, "Class A", make_doj_wood),
    ("mu-w01-doj-rack", 4, 3, "Class A", make_doj_rack),
    ("mu-w01-doj-plm", 3, 3, "Class A", make_doj_plm),
    ("mu-w01-doj-stone", 3, 2, "Class A", make_doj_stone),
    ("mu-w01-doj-targ", 2, 3, "Class A", make_doj_targ),
    ("mu-w01-doj-sand", 2, 2, "Class A", make_doj_sand),
    ("mu-w01-doj-jar", 2, 2, "Class A", make_doj_jar),
    ("mu-w01-doj-gong", 2, 3, "Class A", make_doj_gong),
    ("mu-w01-doj-bnch", 3, 1, "Class A", make_doj_bnch),
    ("mu-w01-doj-mat", 4, 3, "Class C (decal)", make_doj_mat),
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
        "Murim Wuxia mu01_sect_hall_dojo_courtyard - Batch mu01_b02 Dojo Training Gear & Weapon Rack (4x QA + 1x | murim-wuxia.json)",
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

        short_id = item_id.replace("mu-w01-", "")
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
