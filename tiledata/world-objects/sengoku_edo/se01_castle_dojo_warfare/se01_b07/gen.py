#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Sengoku/Edo batch se01_b07.

World: sengoku_edo / Category: se01_castle_dojo_warfare / Batch: se01_b07
Title: 온천 료칸·노천탕·대나무 수통·유카타 쉼터 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic Japanese RPG top-down (distinct top plane + front face, top-left directional light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sengoku-edo.json"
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


def draw_steam_puff(c: Canvas, cx: int, cy: int, rad: int) -> None:
    """Draw a crisp 16-bit opaque steam cloud puff with coolwhite shadow & white highlight."""
    wht = R["white"]
    cwh = R["coolwhite"]
    if rad <= 1:
        c.rect(cx - 1, cy, cx + 1, cy + 1, cwh[3])
        c.px(cx, cy - 1, wht[5])
        c.px(cx - 1, cy, wht[6])
        c.px(cx, cy, wht[5])
        return
    c.ellipse(cx, cy, rad + 0.5, rad * 0.72 + 0.3, cwh[2])
    c.ellipse(cx, cy - 0.3, rad - 0.2, rad * 0.65, wht[4])
    c.ellipse(cx - 0.5, cy - 0.6, max(1.0, rad - 0.9), max(0.8, rad * 0.48), wht[6])


def draw_boulder(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    moss_density: float = 0.0,
    seed: int = 0,
) -> None:
    """Render a faceted 3/4 natural river/granite boulder with distinct top plane, wet dark front skirt & optional moss."""
    kur = R["kuro"]
    stn = R["stone"]
    ibu = R["ibushi"]
    mos = R["moss"]
    mid = R["midori"]

    # Dark silhouette base including 2px vertical rock skirt
    c.ellipse(cx, cy + 1.0, rx + 0.8, ry + 1.0, kur[0])
    x_min = max(0, int(cx - rx - 1))
    x_max = min(c.w - 1, int(cx + rx + 1))
    y_min = max(0, int(cy - ry - 1))
    y_max = min(c.h - 1, int(cy + ry + 2))

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(rx, 0.5)
            dy = (y - cy) / max(ry, 0.5)
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # Faceted rock plane math (top-left light, distinct upper plateau vs front vertical cliff)
                n = ((x * 7 + y * 13 + seed * 5) % 9) / 9.0
                if dy > 0.38:
                    # Front/south vertical wet rock face
                    col = stn[1] if dx > 0.2 else (ibu[2] if n < 0.5 else stn[2])
                    if dy > 0.72:
                        col = kur[1]
                elif dx + dy < -0.32:
                    # Bright top-left granite plane
                    col = stn[5] if n > 0.35 else ibu[5]
                    if dx + dy < -0.68 and r2 < 0.72:
                        col = stn[6]
                elif dx < 0.22 and dy < 0.18:
                    # Mid top plateau
                    col = stn[4] if n > 0.3 else ibu[4]
                else:
                    # Right-sloping rock facet
                    col = stn[3] if n > 0.4 else ibu[3]

                # Optional lush damp moss cap clinging to top/left rock surface
                if moss_density > 0.0 and dy < 0.22 and (dx * 0.4 + dy) < (-0.15 + moss_density * 0.55):
                    m_hash = (x * 11 + y * 17 + seed * 3) % 7
                    if m_hash <= int(moss_density * 6):
                        if dx + dy < -0.45:
                            col = mos[4] if m_hash % 2 == 0 else mid[5]
                        elif dy < 0.0:
                            col = mos[3] if m_hash % 2 == 0 else mid[4]
                        else:
                            col = mos[2]
                c.px(x, y, col)


# ---------------------------------------------------------------------------
# 1. se-w01-ons-pool — 64x48px (4x3, Class A)
# 김이 모락모락 나는 바위 노천 온천탕 — Natural mossy boulder hot-spring bath
# brimming with steaming pale-teal mineral water.
# ---------------------------------------------------------------------------
def make_ons_pool() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stn = R["stone"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    dwd = R["darkwood"]
    red = R["red"]
    mos = R["moss"]
    mid = R["midori"]

    # Ground contact shadow around natural boulder perimeter
    c.ellipse(31.5, 27.5, 29.5, 17.5, kur[0])
    c.ellipse(15.0, 34.0, 12.5, 9.5, kur[0])
    c.ellipse(48.0, 33.5, 13.0, 9.5, kur[0])

    # --- Rear & Upper-Left Natural Boulder Ridge (drawn before water so water laps against inner cliff) ---
    rear_boulders = [
        (13.0, 13.5, 8.5, 6.5, 0.75, 1),
        (24.0, 10.0, 9.0, 6.2, 0.85, 2),
        (36.5, 9.5, 8.5, 5.8, 0.65, 3),
        (48.0, 12.0, 8.8, 6.2, 0.70, 4),
        (7.5, 20.5, 6.2, 5.5, 0.60, 5),
        (55.5, 20.0, 6.5, 5.5, 0.45, 6),
    ]
    for bx, by, brx, bry, md, sd in rear_boulders:
        draw_boulder(c, bx, by, brx, bry, moss_density=md, seed=sd)

    # Tall scenic anchor rock at back-left with cascading bamboo/fern tuft (x=15..27, y=3..13)
    draw_boulder(c, 20.5, 8.0, 6.8, 5.2, moss_density=0.9, seed=11)
    # Lush fern/moss sprigs on top-left anchor rock
    for fx, fy, fc in ((16, 4, mid[6]), (17, 3, mid[5]), (18, 4, mos[4]), (22, 4, mid[5]), (23, 5, mos[3])):
        c.px(fx, fy, fc)

    # Wet dark mineral-stained inner rock cliff just above waterline (y=12..16)
    for x in range(8, 56):
        y_edge = int(13.5 + 1.8 * math.sin(x * 0.18))
        c.px(x, y_edge - 1, stn[1])
        c.px(x, y_edge, kur[1])

    # --- Steaming Pale-Teal Mineral Hot-Spring Water Basin (x=7..56, y=13..37) ---
    for y in range(13, 38):
        for x in range(7, 57):
            # Organic kidney/lagoon shape for rotenburo pool
            dx = (x - 31.5) / 23.8
            wobble = 0.08 * math.sin(x * 0.22) + 0.06 * math.cos(y * 0.31)
            dy = (y - 25.0) / 11.2
            r2 = dx * dx + dy * dy + wobble
            if r2 <= 1.0:
                # Submerged stone step bench on left-front (x=11..22, y=24..32)
                in_step = (11 <= x <= 21 and 25 <= y <= 31 and ((x - 16) / 5.5) ** 2 + ((y - 28) / 3.5) ** 2 <= 1.0)
                if r2 > 0.84:
                    # Shallow warm mineral rim glow where hot water meets rock
                    col = tel[4] if dy < 0 else tel[2]
                elif in_step:
                    col = tel[2] if (x + y) % 3 == 0 else gls[3]
                else:
                    # Milky pale-teal mineral water gradient (brighter center/top-left, deeper edges)
                    if dx + dy < -0.35:
                        col = tel[4]
                    elif r2 < 0.36:
                        col = tel[4] if (x + y * 2) % 5 != 0 else gls[5]
                    elif dy > 0.35 or dx > 0.45:
                        col = tel[2]
                    else:
                        col = tel[3]
                c.px(x, y, col)

    # Crisp shimmering mineral water ripples & highlights
    ripples = [
        (16, 22, 18), (22, 27, 19), (30, 37, 17),
        (19, 25, 23), (33, 40, 22), (43, 48, 24),
        (24, 31, 28), (37, 43, 29), (15, 19, 27),
    ]
    for rx0, rx1, ry0 in ripples:
        c.hline(rx0, rx1, ry0, tel[5])
        c.px(rx0 + 1, ry0, gls[6])
    c.hline(25, 28, 20, wht[5])
    c.px(26, 20, wht[6])
    c.hline(35, 37, 25, gls[6])

    # Floating cedar wooden sake tray (ukibune) with white ceramic tokkuri bottle & cup (x=39..46, y=24..28)
    c.hline(39, 46, 28, tel[2])  # water ripple under tray
    c.rect(39, 25, 46, 27, dwd[1])
    c.rect(40, 25, 45, 26, cha[6])
    c.px(40, 25, cha[7])
    # White porcelain sake flask (tokkuri) + tiny red-rimmed ochoko cup
    c.vline(42, 22, 25, cwh[4])
    c.vline(41, 23, 25, wht[6])
    c.px(42, 22, wht[6])
    c.px(41, 23, red[3])  # red neck cord
    c.rect(44, 24, 45, 25, wht[6])
    c.px(44, 24, red[4])

    # --- Side & Foreground Rim Boulders with Thick 3/4 Front Skirt (occluding front water edge) ---
    front_boulders = [
        (7.5, 29.0, 5.8, 5.2, 0.55, 7),
        (56.0, 28.5, 6.0, 5.2, 0.40, 8),
        (13.5, 36.0, 7.5, 5.5, 0.50, 9),
        (25.0, 38.5, 7.8, 5.2, 0.35, 10),
        (37.5, 38.5, 8.0, 5.2, 0.30, 12),
        (49.5, 35.8, 7.5, 5.5, 0.45, 13),
        (31.0, 40.0, 5.5, 4.2, 0.25, 14),
    ]
    for bx, by, brx, bry, md, sd in front_boulders:
        draw_boulder(c, bx, by, brx, bry, moss_density=md, seed=sd)

    # Folded white tenugui bath towel resting on flat front-left rock (x=11..16, y=33..36)
    c.rect(11, 33, 16, 35, cwh[2])
    c.hline(11, 15, 33, wht[6])
    c.hline(11, 16, 34, wht[5])
    c.px(13, 34, R["blue"][3])

    # --- Rising Opaque Hot-Spring Steam Puffs drifting upward ---
    draw_steam_puff(c, 22, 18, 3)
    draw_steam_puff(c, 20, 13, 2)
    draw_steam_puff(c, 22, 9, 1)

    draw_steam_puff(c, 35, 21, 3)
    draw_steam_puff(c, 37, 15, 2)
    draw_steam_puff(c, 35, 10, 1)

    draw_steam_puff(c, 47, 18, 2)
    draw_steam_puff(c, 48, 13, 1)

    return c


# ---------------------------------------------------------------------------
# 2. se-w01-ons-tub — 48x48px (3x3, Class A)
# 히노키 편백나무 사각 실내 온천 욕조 — Warm golden cypress wood ryokan soaking
# tub steaming with clear hot spring water.
# ---------------------------------------------------------------------------
def make_ons_tub() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    org = R["orange"]
    stl = R["steel"]

    # Ground contact shadow under tub & front step stool
    c.rect(5, 41, 43, 44, kur[0])
    c.rect(10, 44, 26, 46, kur[0])

    # --- Main Square Hinoki Cypress Tub Body ---
    # 1) Front Vertical Exterior Wall (x=5..42, y=27..42)
    c.rect(5, 27, 42, 42, dwd[0])
    for y in range(28, 42):
        for x in range(6, 42):
            # Corner locking timber joints at x=6..8 and x=39..41
            if x <= 8:
                col = cha[6] if x == 6 else cha[5]
            elif x >= 39:
                col = cha[4] if x == 39 else cha[3]
            else:
                # Vertical golden hinoki cypress plank staves every 5px
                plank = (x - 9) % 5
                if plank == 0:
                    col = flw[2]
                else:
                    col = cha[5] if x < 26 else cha[4]
                    if plank == 1 and x < 32:
                        col = cha[6]
                    if (x * 3 + y) % 9 == 0:
                        col = yel[3] if x < 28 else cha[3]
            if y == 28:
                col = dwd[2]  # crisp overhang shadow right under thick rim!
            elif y == 41:
                col = flw[1]
            c.px(x, y, col)

    # Two horizontal dark copper/iron binding straps across front face (y=31..32 and y=37..38)
    for by in (31, 37):
        c.hline(5, 42, by, kur[1])
        c.hline(6, 41, by + 1, stl[2])
        c.hline(6, 24, by + 1, stl[3])
        for rx in (7, 16, 24, 32, 40):
            c.px(rx, by + 1, stl[5])  # rivet gleams

    # 2) Thick 3/4 Top Hinoki Rim Plane (x=4..43, y=6..27)
    c.rect(4, 6, 43, 27, dwd[0])
    for y in range(7, 27):
        for x in range(5, 43):
            # Mortised broad cypress top ledges (4px wide rails around basin x=9..38, y=10..23)
            if y <= 9:
                # North rail
                col = cha[7] if (y == 7 and x < 34) else (yel[4] if x < 28 else cha[6])
            elif y >= 24:
                # South/front top rail
                if y == 24:
                    col = yel[5] if x < 30 else cha[7]
                elif y == 25:
                    col = cha[6] if x < 32 else cha[5]
                else:
                    col = cha[5] if x < 28 else cha[4]
            elif x <= 8:
                # West/left rail
                col = yel[5] if x == 5 else (cha[7] if x == 6 else cha[6])
            elif x >= 39:
                # East/right rail
                col = cha[6] if x == 39 else (cha[5] if x < 42 else cha[4])
            else:
                col = cha[4]
            c.px(x, y, col)

    # Crisp corner half-lap joinery lines on the 4 corners of the hinoki rim
    for cx0, cy0 in ((5, 7), (39, 7), (5, 24), (39, 24)):
        c.hline(cx0, cx0 + 3, cy0 + 2 if cy0 == 7 else cy0, flw[3])
        c.vline(cx0 + 3 if cx0 == 5 else cx0, cy0, cy0 + 2, flw[3])
    # Front bevel lip of top rim at y=27
    c.hline(4, 43, 27, dwd[1])
    c.hline(5, 42, 26, cha[4])

    # 3) Inner Hinoki Basin & Clear Steaming Hot Spring Water (x=9..38, y=10..23)
    c.frame(9, 10, 38, 23, dwd[1])
    # Inner north & west wooden plank wall visible 3px above waterline (y=11..13)
    for y in range(11, 14):
        for x in range(10, 38):
            if (x - 9) % 5 == 0:
                col = flw[2]
            else:
                col = cha[5] if x < 25 else cha[4]
                if y == 13:
                    col = flw[3]  # wet wood line right above water
            c.px(x, y, col)
    # Inner west plank wall strip (x=10..11, y=12..22)
    c.vline(10, 12, 22, cha[4])
    c.vline(11, 13, 22, flw[3])

    # Clear mineral hot-spring water filling x=11..37, y=14..22
    for y in range(14, 23):
        for x in range(11, 38):
            # Submerged hinoki sitting bench along inner right side (x=31..37, y=15..22)
            if x >= 31:
                col = tel[3] if (x + y) % 3 != 0 else tel[4]
                if x == 31:
                    col = gls[5]  # submerged step edge refraction
            else:
                dx = (x - 21.0) / 12.0
                dy = (y - 18.0) / 5.0
                if dx + dy < -0.3:
                    col = tel[4]
                elif dx > 0.5 or dy > 0.5:
                    col = gls[3]
                else:
                    col = gls[4] if (x + y * 2) % 4 == 0 else tel[3]
            c.px(x, y, col)

    # Shimmering water surface ripples & two floating golden yuzu citrus fruits!
    c.hline(14, 20, 16, tel[5])
    c.px(16, 16, wht[6])
    c.hline(23, 29, 19, gls[6])
    c.px(25, 19, wht[5])
    c.hline(15, 19, 21, tel[5])
    # Floating yuzu fruits (aromatic winter yuzu-yu detail!)
    for yx, yy in ((27, 16), (29, 18)):
        c.rect(yx, yy, yx + 1, yy + 1, org[4])
        c.px(yx, yy, yel[5])
        c.px(yx + 1, yy, org[5])

    # Small upside-down hinoki wash bucket resting neatly on top-right wide wooden rim (x=36..42, y=18..24)
    c.ellipse(39.0, 22.0, 3.2, 2.0, dwd[1])
    c.rect(36, 19, 42, 22, dwd[1])
    c.rect(37, 19, 41, 22, cha[6])
    c.vline(37, 19, 22, yel[5])
    c.vline(41, 19, 22, cha[4])
    c.hline(37, 41, 21, org[4])  # tiny brass hoop
    c.hline(37, 41, 19, yel[5])

    # 4) Hinoki Entry Step Stool in Front-Left of Tub (x=10..25, y=37..45)
    c.rect(10, 37, 25, 45, dwd[0])
    # Top slatted step plane (y=38..40)
    c.hline(11, 24, 38, yel[5])
    c.hline(11, 24, 39, cha[6])
    c.hline(12, 23, 39, flw[2])  # drainage gap between two slats
    c.hline(11, 24, 40, cha[6])
    # Front step apron & feet (y=41..44)
    c.hline(11, 24, 41, cha[4])
    c.hline(11, 24, 42, flw[2])
    c.rect(14, 43, 21, 45, kur[0])  # open arch under stool
    c.rect(11, 42, 13, 44, cha[4])
    c.rect(22, 42, 24, 44, cha[3])

    # Rising opaque steam clouds above water
    draw_steam_puff(c, 19, 14, 3)
    draw_steam_puff(c, 17, 9, 2)
    draw_steam_puff(c, 19, 5, 1)

    draw_steam_puff(c, 28, 13, 2)
    draw_steam_puff(c, 30, 8, 1)

    return c


# ---------------------------------------------------------------------------
# 3. se-w01-ons-spout — 32x32px (2x2, Class A)
# 대나무 홈통 온천수 급수구·이끼 바위 — Bound green bamboo spout pouring
# steaming hot spring water over mossy dark stones.
# ---------------------------------------------------------------------------
def make_ons_spout() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stn = R["stone"]
    mid = R["midori"]
    grn = R["green"]
    mos = R["moss"]
    yel = R["yellow"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow & stone catch-basin perimeter
    c.ellipse(16.0, 24.5, 13.5, 6.2, kur[0])
    c.ellipse(10.0, 19.0, 8.5, 7.5, kur[0])

    # --- Mossy Dark Stones & Catch-Pool Basin ---
    # Rear dark mossy rock mound on left/top (x=2..21, y=7..24)
    draw_boulder(c, 10.5, 14.0, 7.8, 6.2, moss_density=0.85, seed=21)
    draw_boulder(c, 18.0, 15.5, 5.5, 4.5, moss_density=0.65, seed=22)
    draw_boulder(c, 6.5, 20.5, 5.0, 4.2, moss_density=0.75, seed=23)

    # Small carved stone water catch-pool on bottom-right (x=11..29, y=19..29)
    c.ellipse(20.5, 24.0, 9.0, 5.0, kur[1])
    c.ellipse(20.5, 23.5, 8.0, 4.2, stn[3])
    c.ellipse(20.5, 23.8, 6.6, 3.2, tel[2])
    c.ellipse(20.5, 23.8, 5.4, 2.5, tel[4])
    # Front pebble rim stones around catch-pool
    draw_boulder(c, 13.5, 26.8, 3.6, 2.4, moss_density=0.5, seed=24)
    draw_boulder(c, 20.5, 27.5, 4.0, 2.2, moss_density=0.3, seed=25)
    draw_boulder(c, 26.8, 25.8, 3.2, 2.4, moss_density=0.4, seed=26)

    # --- Upright Bamboo Support Post & Angled Green Bamboo Water Spout (筧 / 카케히) ---
    # Twin upright bamboo stake legs planted behind left rock (x=8..13, y=3..16)
    c.rect(8, 3, 12, 16, kur[0])
    c.vline(9, 4, 15, mid[6])
    c.vline(10, 4, 15, mid[4])
    c.vline(11, 4, 15, grn[2])
    c.hline(9, 11, 3, yel[4])  # cut bamboo node top
    c.hline(9, 11, 9, mid[6])  # bamboo joint ring

    # Angled green bamboo water pipe sloping from (4, 6) down-right to open spout at (21, 14)
    for step in range(18):
        px = 4 + step
        py = 6 + (step * 8) // 17
        c.vline(px, py - 1, py + 3, kur[0])
        c.px(px, py, mid[6] if step % 6 != 0 else yel[4])      # top-left bright bamboo highlight + nodes
        c.px(px, py + 1, mid[5] if step % 6 != 0 else mid[6])  # main green bamboo body
        c.px(px, py + 2, grn[2])                               # shaded underside

    # Diagonal sliced open bamboo trough mouth at (20..23, 13..16) showing hollow pale interior
    c.rect(20, 14, 23, 16, kur[0])
    c.px(20, 14, yel[5])
    c.px(21, 14, yel[4])
    c.px(22, 15, yel[4])
    c.px(21, 15, tel[4])  # water emerging inside spout channel

    # Authentic black palm-twine cross-lashing (shuro-nawa) binding pipe to upright post at (8..12, 7..11)
    c.rect(8, 7, 12, 11, kur[0])
    c.px(9, 8, kur[2])
    c.px(11, 8, kur[1])
    c.px(10, 9, kur[2])
    c.px(9, 10, kur[1])
    c.px(11, 10, kur[2])
    # Trailing twine knot tails
    c.px(10, 12, kur[0])
    c.px(11, 13, kur[0])

    # --- Pouring Stream of Steaming Hot-Spring Water & White Splash Ripples ---
    # Arcing stream from (22, 15) down into catch-pool at (22, 23)
    for sy in range(15, 24):
        sx = 22 + (1 if sy >= 18 else 0)
        c.px(sx - 1, sy, tel[4])
        c.px(sx, sy, wht[6] if sy % 2 == 0 else gls[6])
        if sy >= 19:
            c.px(sx + 1, sy, gls[5])

    # Foaming splash crown & concentric ripples on pool surface (around 22, 23)
    c.hline(20, 24, 23, wht[6])
    c.hline(19, 25, 24, tel[5])
    c.px(21, 22, wht[5])
    c.px(24, 22, gls[6])
    c.hline(16, 19, 23, tel[5])

    # Soft rising hot-spring steam wisp above catch-pool & spout
    draw_steam_puff(c, 25, 19, 2)
    draw_steam_puff(c, 26, 14, 1)
    draw_steam_puff(c, 18, 8, 1)

    return c


# ---------------------------------------------------------------------------
# 4. se-w01-ons-wash — 32x32px (2x2, Class A)
# 목욕 나무 의자·히노키 대야·수건 세트 — Low wooden bathhouse stool beside a
# brass-hooped cypress wash bucket and folded towel.
# ---------------------------------------------------------------------------
def make_ons_wash() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    crm = R["cream"]
    nav = R["navy"]
    blu = R["blue"]
    mid = R["midori"]

    # Ground contact shadows under stool (left-front) & cypress wash bucket (right-mid)
    c.rect(3, 26, 18, 29, kur[0])
    c.ellipse(22.5, 22.0, 7.2, 3.2, kur[0])

    # --- 1) Brass-Hooped Hinoki Cypress Wash Bucket (湯桶 / 유오케, x=15..29, y=6..22) ---
    # Cylindrical wooden stave body (x=16..29, y=9..21)
    for y in range(9, 22):
        for x in range(16, 30):
            dx = (x - 22.5) / 6.8
            # Tapered bottom curve
            if y >= 19:
                dy = (y - 19.0) / 2.8
                if dx * dx + dy * dy > 1.0:
                    continue
            if x == 16 or x == 29 or y == 21:
                col = dwd[0]
            else:
                # Vertical cypress staves + cylindrical top-left shading
                if dx < -0.35:
                    col = yel[5] if x % 3 != 0 else cha[7]
                elif dx < 0.15:
                    col = cha[6] if x % 3 != 0 else cha[5]
                elif dx < 0.55:
                    col = cha[5]
                else:
                    col = cha[3]
            c.px(x, y, col)

    # Two gleaming polished brass hoops around bucket (at y=13 and y=18)
    for hy in (13, 18):
        for x in range(16, 30):
            if c.get_alpha(x, hy) == 0:
                continue
            if x in (16, 29):
                c.px(x, hy, dwd[0])
            elif x <= 20:
                c.px(x, hy, yel[5] if x == 18 else org[5])
            elif x <= 25:
                c.px(x, hy, org[4])
            else:
                c.px(x, hy, org[2])

    # 3/4 Elliptical Bucket Rim & Clear Shimmering Bathwater Inside (cx=22.5, cy=9.0, rx=6.8, ry=3.2)
    c.ellipse(22.5, 9.0, 6.8, 3.3, dwd[0])
    for y in range(6, 13):
        for x in range(16, 30):
            dx = (x - 22.5) / 6.0
            dy = (y - 9.0) / 2.6
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.62:
                    # Wooden stave rim thickness
                    col = yel[5] if (dx + dy < -0.2) else cha[6]
                else:
                    # Brimming clear hot bathwater
                    if dy < -0.3:
                        col = cha[4]  # inner back stave lip
                    else:
                        col = tel[4] if dx < 0.1 else gls[4]
                c.px(x, y, col)
    c.hline(20, 23, 9, gls[6])
    c.px(21, 9, wht[6])

    # Small green hinoki-scented herbal soap bar on wooden dish at front-right (x=22..27, y=24..27)
    c.rect(22, 25, 27, 27, kur[0])
    c.hline(23, 26, 26, cha[5])
    c.rect(23, 24, 26, 25, mid[5])
    c.hline(23, 25, 24, mid[6])

    # --- 2) Low Hinoki Bathhouse Washing Stool (スケ風呂椅子, x=2..18, y=14..28) ---
    # Splayed slab side legs (left x=3..6, right x=14..17, y=19..28)
    c.rect(3, 19, 6, 28, dwd[0])
    c.vline(4, 20, 27, cha[6])
    c.vline(5, 20, 27, cha[4])

    c.rect(14, 19, 17, 28, dwd[0])
    c.vline(15, 20, 27, cha[5])
    c.vline(16, 20, 27, cha[3])

    # Recessed front cross-brace stretcher under seat (x=6..14, y=21..23)
    c.rect(6, 21, 14, 23, dwd[0])
    c.hline(7, 13, 22, flw[2])

    # Thick 3/4 Hinoki Seat Plank (x=2..18, y=14..20)
    c.rect(2, 14, 18, 20, dwd[0])
    for y in range(15, 19):
        for x in range(3, 18):
            col = yel[5] if (y == 15 and x < 14) else (cha[6] if x < 13 else cha[5])
            c.px(x, y, col)
    # Iconic central oval finger/drainage slot in stool seat (x=9..12, y=16..17)
    c.hline(9, 12, 16, dwd[1])
    c.hline(9, 12, 17, flw[2])
    # Front vertical edge of seat plank (y=19)
    c.hline(3, 17, 19, cha[4])
    c.hline(3, 10, 19, cha[5])

    # --- 3) Neatly Folded White Tenugui Bath Towel draped over Left Edge of Stool (x=4..9, y=13..22) ---
    c.rect(4, 13, 9, 21, nav[1])
    # Top folded plane on stool (y=14..18)
    c.rect(5, 14, 8, 18, wht[6])
    c.vline(8, 14, 18, wht[5])
    # Hanging front flap over stool edge (y=19..21)
    c.rect(5, 19, 8, 21, crm[4])
    c.hline(5, 8, 19, blu[3])  # classic ryokan indigo tenugui stripe!
    c.px(5, 19, blu[4])
    c.hline(5, 8, 20, wht[5])

    return c


# ---------------------------------------------------------------------------
# 5. se-w01-ons-fenc — 64x32px (4x2, Class A)
# 온천 가림막 촘촘한 대나무 울타리(다케가키) — Hand-tied golden-green split
# bamboo privacy fence knotted with black palm twine.
# ---------------------------------------------------------------------------
def make_ons_fenc() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    ink = R["ink"]
    dwd = R["darkwood"]
    cha = R["cha"]
    yel = R["yellow"]
    mid = R["midori"]
    grn = R["green"]
    stn = R["stone"]
    mos = R["moss"]

    # Ground contact shadow & garden gravel/stone curb along base (x=2..61, y=26..30)
    c.rect(2, 28, 61, 30, kur[0])
    c.rect(3, 25, 60, 28, kur[1])
    for x in range(4, 60):
        stone_seg = (x // 7) % 2
        c.px(x, 26, stn[4] if (x % 7 != 0) else kur[2])
        c.px(x, 27, stn[3] if stone_seg == 0 else stn[2])
        if (x * 5) % 11 == 0:
            c.px(x, 26, mos[3])  # damp moss speck along stone curb

    # --- Vertical Dense Split-Bamboo Slats (Kenninji-gaki, x=5..58, y=7..25) ---
    c.rect(5, 7, 58, 25, kur[0])
    for x in range(5, 59):
        # Each split bamboo culm is 3px wide: bright left ridge, main mid body, dark right seam
        slat_idx = (x - 5) // 3
        sub = (x - 5) % 3
        # Natural variation between fresh sage-green bamboo & sun-cured golden bamboo
        is_golden = (slat_idx * 5 + 2) % 3 != 0
        for y in range(8, 26):
            # Subtle horizontal bamboo node ring staggered per slat
            node_y = 10 + ((slat_idx * 7) % 13)
            if sub == 2:
                col = dwd[1] if is_golden else grn[0]
            elif sub == 0:
                if is_golden:
                    col = yel[5] if y < 18 else yel[4]
                else:
                    col = mid[6] if y < 18 else mid[5]
            else:
                if is_golden:
                    col = yel[4] if y < 20 else cha[6]
                else:
                    col = mid[5] if y < 20 else mid[4]
            if y == node_y and sub != 2:
                col = yel[5] if is_golden else mid[7]
            if y == 8:
                col = dwd[2]  # crisp overhang shadow under top bamboo coping!
            c.px(x, y, col)

    # --- Three Horizontal Split-Bamboo Cross-Rails (押縁 / 오사에다케) + Black Palm-Twine Knots ---
    for ry in (11, 17, 23):
        c.hline(5, 58, ry - 1, dwd[1])
        for x in range(5, 59):
            node = (x % 14 == 0)
            c.px(x, ry, yel[5] if not node else cha[7])
            c.px(x, ry + 1, mid[5] if (x // 14) % 2 == 0 else yel[3])
        c.hline(5, 58, ry + 2, kur[1])

        # Hand-tied X-shaped black palm twine knots (shuro-nawa) every 9px
        for kx in range(9, 56, 9):
            c.rect(kx - 1, ry, kx + 1, ry + 1, ink[0])
            c.px(kx - 1, ry, kur[2])
            c.px(kx + 1, ry, kur[1])
            c.px(kx, ry + 2, ink[0])  # hanging twine tail

    # --- Thick Rounded Half-Bamboo Top Coping Rail (玉縁 / 타마부치, x=4..59, y=3..7) ---
    c.rect(4, 3, 59, 7, kur[0])
    for x in range(5, 59):
        is_joint = (x in (17, 31, 45))
        if is_joint:
            c.vline(x, 4, 6, ink[0])
            c.px(x - 1, 4, yel[5])
            c.px(x + 1, 4, yel[5])
        else:
            c.px(x, 4, mid[7] if x < 42 else mid[6])  # bright top-left rounded crown
            c.px(x, 5, mid[5] if (x // 14) % 2 == 0 else yel[4])
            c.px(x, 6, grn[2] if (x // 14) % 2 == 0 else cha[4])

    # --- Sturdy Charred Cedar End & Center Posts (x=2..5, x=30..33, x=58..61) ---
    for px0, is_end in ((2, True), (30, False), (58, True)):
        y_top = 2 if is_end else 3
        c.rect(px0, y_top, px0 + 3, 28, dwd[0])
        # Copper/dark-wood weather cap on post top
        c.hline(px0 + 1, px0 + 2, y_top, cha[6])
        c.hline(px0 + 1, px0 + 2, y_top + 1, cha[5])
        # Vertical cedar grain shaft
        c.vline(px0 + 1, y_top + 2, 27, cha[4])
        c.vline(px0 + 2, y_top + 2, 27, dwd[3])

    # Decorative mossy garden stones nestled against left & right post bases
    draw_boulder(c, 6.5, 27.5, 3.2, 2.2, moss_density=0.8, seed=31)
    draw_boulder(c, 57.0, 27.5, 3.2, 2.2, moss_density=0.7, seed=32)

    return c


# ---------------------------------------------------------------------------
# 6. se-w01-ons-bask — 48x48px (3x3, Class A)
# 탈의실 등나무 옷 바구니 4칸 나무 선반 — Clean cedar changing-room cubby rack
# holding woven bamboo baskets and folded yukata.
# ---------------------------------------------------------------------------
def make_ons_bask() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    mpl = R["maple"]
    wht = R["white"]
    crm = R["cream"]
    mid = R["midori"]

    # Ground contact shadow
    c.rect(5, 43, 42, 46, kur[0])

    # --- Main Cedar 2x2 Changing-Room Cubby Cabinet (x=4..43, y=4..45) ---
    c.rect(4, 4, 43, 42, dwd[0])

    # Short square corner & center feet (y=42..45)
    for lx in (5, 22, 39):
        c.rect(lx, 42, lx + 3, 45, dwd[0])
        c.vline(lx + 1, 42, 44, cha[5])
        c.vline(lx + 2, 42, 44, cha[3])

    # 3/4 Top Cedar Plane of Cabinet (x=4..43, y=4..10)
    for y in range(5, 10):
        for x in range(5, 43):
            if y == 5:
                col = ced[6] if x < 34 else ced[5]
            elif y == 9:
                col = cha[6]  # front lip of cabinet top
            else:
                col = ced[5] if x < 30 else ced[4]
                if (x + y * 3) % 8 == 0:
                    col = cha[6]
            c.px(x, y, col)
    c.hline(4, 43, 10, dwd[0])

    # Neat stack of fresh folded white cotton bath towels on top-left of cabinet (x=8..18, y=2..8)
    c.rect(8, 2, 18, 8, nav[1])
    c.hline(9, 17, 3, wht[6])
    c.hline(9, 17, 4, crm[4])
    c.hline(9, 17, 5, nav[2])  # fold separation shadow
    c.hline(9, 17, 6, wht[6])
    c.hline(9, 17, 7, crm[4])

    # Small woven green-bamboo vanity comb tray on top-right (x=29..38, y=4..8)
    c.rect(29, 4, 38, 8, dwd[1])
    c.rect(30, 5, 37, 7, mid[5])
    c.hline(31, 35, 6, yel[5])  # wooden boxwood comb inside tray

    # Cabinet Front Frame: outer stiles (x=5..6, x=41..42), center divider (x=23..24),
    # upper rail (y=11..12), middle shelf (y=25..27), bottom plinth (y=40..41)
    for sx, c1, c2 in ((5, cha[6], cha[5]), (23, cha[6], cha[4]), (41, cha[5], cha[4])):
        c.vline(sx, 11, 41, c1)
        c.vline(sx + 1, 11, 41, c2)
    c.hline(5, 42, 11, cha[5])
    c.hline(7, 40, 25, dwd[0])
    c.hline(5, 42, 26, cha[6])
    c.hline(5, 42, 27, cha[4])
    c.hline(5, 42, 40, cha[6])
    c.hline(5, 42, 41, cha[4])

    # Tiny white wooden cubby number tags on frame above each cubby
    for tx in (14, 32):
        c.rect(tx, 11, tx + 1, 11, wht[5])
        c.rect(tx, 26, tx + 1, 26, wht[5])

    # --- 4 Recessed Cubbies with Woven Rattan Baskets & Folded Yukata ---
    cubbies = [
        (7, 12, 22, 24, "indigo", True),
        (25, 12, 40, 24, "crimson", False),
        (7, 28, 22, 39, "sage", False),
        (25, 28, 40, 39, "indigo2", True),
    ]
    for x0, y0, x1, y1, style, has_towel in cubbies:
        # Deep recessed dark cedar cubby shadow
        c.rect(x0, y0, x1, y1, dwd[1])
        c.hline(x0, x1, y0, dwd[0])
        c.vline(x0, y0, y1, dwd[0])

        # Folded Yukata robe + Obi sash peeking above basket rim (y=y0+2 .. y0+5)
        bx0, bx1 = x0 + 2, x1 - 2
        if style in ("indigo", "indigo2"):
            robe_hi, robe_mid, obi_c = blu[4], nav[3], red[3]
        elif style == "crimson":
            robe_hi, robe_mid, obi_c = red[4], mpl[3], yel[4]
        else:
            robe_hi, robe_mid, obi_c = mid[6], mid[4], nav[3]

        c.rect(bx0 + 1, y0 + 2, bx1 - 1, y0 + 5, dwd[0])
        for rx in range(bx0 + 2, bx1 - 1):
            pat = ((rx + y0) % 3 == 0)
            c.px(rx, y0 + 3, wht[6] if pat else robe_hi)
            c.px(rx, y0 + 4, robe_hi if pat else robe_mid)
        # Folded obi belt sash across center of yukata
        mid_x = (bx0 + bx1) // 2
        c.rect(mid_x - 1, y0 + 3, mid_x + 1, y0 + 4, obi_c)
        if has_towel:
            c.hline(bx1 - 4, bx1 - 2, y0 + 2, wht[6])

        # Woven Rattan/Wicker Clothes Basket (脱衣籠 / 다쓰이카고, y=y0+5 .. y1)
        by0 = y0 + 5
        c.rect(bx0, by0, bx1, y1, dwd[0])
        # Braided thick rattan top rim
        c.hline(bx0 + 1, bx1 - 1, by0, yel[5])
        c.hline(bx0 + 1, bx1 - 1, by0 + 1, cha[6])
        # Basketweave body with subtle side handle cutout
        for wy in range(by0 + 2, y1):
            for wx in range(bx0 + 1, bx1):
                chk = (wx + wy) % 2
                if wx <= bx0 + 2:
                    col = yel[4] if chk == 0 else cha[6]
                elif wx >= bx1 - 2:
                    col = cha[4] if chk == 0 else flw[2]
                else:
                    col = cha[6] if chk == 0 else cha[4]
                c.px(wx, wy, col)
        # Dark recessed carry-handle slot under basket rim
        c.hline(mid_x - 2, mid_x + 1, by0 + 2, dwd[1])

    return c


# ---------------------------------------------------------------------------
# 7. se-w01-ons-norn — 48x48px (3x3, Class A)
# '유(湯)' 글자 남색 온천 노렌 커튼 프레임 — Timber bathhouse doorway hung with
# a split indigo cotton noren curtain bearing a steam mark.
# ---------------------------------------------------------------------------
def make_ons_norn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    kaw = R["kawara"]
    stn = R["stone"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    nav = R["navy"]
    blu = R["blue"]
    wht = R["white"]
    cwh = R["coolwhite"]
    org = R["orange"]
    aka = R["aka"]

    # Ground contact shadow & granite threshold stones (x=4..43, y=41..46)
    c.rect(4, 43, 43, 45, kur[0])
    # Stone doorway threshold sill between posts (x=9..38, y=41..44)
    c.rect(9, 41, 38, 44, kur[1])
    c.hline(10, 37, 42, stn[4])
    c.hline(10, 37, 43, stn[3])
    # Warm golden bathhouse light spilling onto stone threshold!
    c.hline(15, 32, 42, aka[6])
    c.hline(17, 30, 41, org[4])

    # --- Warm Glowing Bathhouse Interior Visible Below & Behind Noren (x=10..37, y=13..41) ---
    c.rect(10, 13, 37, 41, dwd[1])
    # Wooden slatted sliding door lattice / warm lantern glow in background (y=33..40)
    for y in range(33, 41):
        for x in range(11, 37):
            dist = abs(x - 23.5)
            if dist < 6:
                col = org[4] if y < 37 else aka[5]
            elif dist < 11:
                col = aka[4] if y < 38 else cha[4]
            else:
                col = dwd[3]
            if x in (15, 23, 32):
                col = dwd[2]  # distant interior shoji lattice bars
            c.px(x, y, col)

    # --- Sturdy Hinoki Timber Doorway Posts & Plinth Stones (left x=5..9, right x=38..42) ---
    for px0, is_l in ((5, True), (38, False)):
        # Upright hinoki post (y=10..40)
        c.rect(px0, 10, px0 + 4, 41, dwd[0])
        c.vline(px0 + 1, 11, 40, yel[4] if is_l else cha[6])
        c.vline(px0 + 2, 11, 40, cha[6] if is_l else cha[5])
        c.vline(px0 + 3, 11, 40, cha[4])
        # Carved granite foundation plinth block (tsuka-ishi, y=40..44)
        c.rect(px0 - 1, 40, px0 + 5, 44, kur[1])
        c.hline(px0, px0 + 4, 41, stn[5] if is_l else stn[4])
        c.hline(px0, px0 + 4, 42, stn[3])
        c.hline(px0, px0 + 4, 43, stn[2])

    # --- Top Interior Eaves Header (Kawara Tile Lip + Heavy Hinoki Lintel Beam, x=2..45, y=2..12) ---
    # 3/4 Sloped Ibushi-Kawara Dark Tile Mini-Eave (x=2..45, y=2..7)
    c.rect(3, 2, 44, 4, kur[0])
    c.rect(2, 4, 45, 7, kur[0])
    for x in range(4, 44):
        ridge = (x % 4)
        c.px(x, 3, kaw[5] if ridge < 2 else kaw[3])
    for y in range(4, 7):
        for x in range(3, 45):
            rib = (x % 4)
            if y == 6:
                # Round tile eaves end-caps (nokimaru-gawara)
                col = kaw[6] if rib in (1, 2) else kaw[1]
            else:
                col = kaw[4] if rib in (1, 2) else kaw[2]
                if x < 24 and rib == 1:
                    col = kaw[5]
            c.px(x, y, col)

    # Heavy Hinoki Cross-Lintel Beam (kabuki, x=3..44, y=7..11)
    c.rect(3, 7, 44, 11, dwd[0])
    c.hline(4, 43, 8, cha[7])
    c.hline(4, 28, 8, yel[4])
    c.hline(4, 43, 9, cha[5])
    c.hline(4, 43, 10, cha[4])

    # Bamboo Noren Rod & Cord Loops (x=9..38, y=12..13)
    c.hline(9, 38, 12, yel[5])
    for lx in range(11, 37, 3):
        c.px(lx, 12, nav[2])  # indigo fabric rod loops

    # --- 3-Panel Split Deep-Indigo Cotton Noren Curtain (x=10..37, y=13..34) ---
    panels = [(10, 18), (19, 28), (29, 37)]
    for p_idx, (x0, x1) in enumerate(panels):
        c.rect(x0, 13, x1, 34, nav[0])
        for y in range(13, 34):
            for x in range(x0, x1 + 1):
                if x == x0 and p_idx > 0:
                    col = nav[0]  # crisp slit shadow between noren flaps
                elif x == x1 and p_idx < 2:
                    col = org[4] if y > 24 else nav[0]  # warm interior light peeking through slit!
                elif y == 13:
                    col = nav[1]  # lintel cast shadow
                elif y == 33:
                    col = nav[1]  # bottom hem seam
                else:
                    # Subtle vertical cotton drape fold shading
                    rel_x = x - x0
                    if rel_x == 1:
                        col = blu[3] if y < 26 else nav[3]
                    elif rel_x >= (x1 - x0 - 1):
                        col = nav[1]
                    else:
                        col = nav[2] if (x + y // 3) % 5 != 0 else nav[3]
                c.px(x, y, col)

        # Subtle white seigaiha / wave crest accent along bottom hem of left & right panels (y=30..31)
        if p_idx != 1:
            for wx in range(x0 + 2, x1 - 1, 3):
                c.px(wx, 30, cwh[4])
                c.px(wx + 1, 31, blu[4])

    # --- Iconic White Circular Onsen Emblem & Hot-Spring Steam Mark (♨ / ゆ) on Center Panel ---
    # Center panel is x=19..28 (center cx=23.5, cy=23.0)
    # Crisp white circular ring border (r ~ 3.8)
    for deg in range(0, 360, 12):
        rad = math.radians(deg)
        rx = round(23.5 + 3.6 * math.cos(rad))
        ry = round(23.5 + 3.6 * math.sin(rad))
        c.px(rx, ry, wht[5] if rx <= 24 else cwh[4])

    # Classic Japanese Onsen ♨ symbol inside white ring:
    # Bottom curved tub dish bowl (x=21..26, y=24..26)
    c.hline(22, 25, 26, wht[6])
    c.px(21, 25, wht[6])
    c.px(26, 25, cwh[4])
    # Three rising wavy steam plumes (left x=22, taller center x=24, right x=25, y=19..24)
    c.px(22, 21, wht[6])
    c.px(21, 22, wht[5])
    c.px(22, 23, wht[6])

    c.px(24, 19, wht[6])
    c.px(23, 20, wht[6])
    c.px(24, 21, wht[5])
    c.px(23, 22, wht[6])
    c.px(24, 23, wht[6])

    c.px(26, 21, cwh[4])
    c.px(25, 22, wht[5])
    c.px(26, 23, cwh[4])

    return c


# ---------------------------------------------------------------------------
# 8. se-w01-ons-tbl — 48x32px (3x2, Class A)
# 목욕 후 우유병·차 즐기는 대나무 평상 — Relaxing woven veranda bench holding
# porcelain teacups, fan, and chilled glass bottles.
# ---------------------------------------------------------------------------
def make_ons_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    cha = R["cha"]
    yel = R["yellow"]
    mid = R["midori"]
    grn = R["green"]
    red = R["red"]
    mpl = R["maple"]
    nav = R["navy"]
    blu = R["blue"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    crm = R["cream"]

    # Ground contact shadow under bamboo veranda bench legs
    c.rect(4, 26, 43, 29, kur[0])

    # --- Bamboo Veranda Bench (縁台 / 엔다이, x=3..44, y=8..28) ---
    # 6 Bamboo Legs (front & back pairs at left x=5..7, center x=22..25, right x=40..42)
    for lx in (5, 22, 40):
        c.rect(lx, 20, lx + 3, 28, dwd[0])
        c.vline(lx + 1, 21, 27, cha[6] if lx < 35 else cha[5])
        c.vline(lx + 2, 21, 27, cha[4])
        c.hline(lx + 1, lx + 2, 24, yel[4])  # bamboo leg node
    # Lower horizontal bamboo stretcher rail linking legs (x=8..40, y=23..25)
    c.rect(8, 23, 40, 25, dwd[0])
    c.hline(8, 39, 24, mid[5])

    # 3/4 Top Slatted Bamboo Bench Deck (x=3..44, y=8..20)
    c.rect(3, 8, 44, 20, dwd[0])
    # Timber end-cap rails at x=4..5 and x=42..43
    c.vline(4, 9, 18, cha[7])
    c.vline(5, 9, 18, cha[5])
    c.vline(42, 9, 18, cha[5])
    c.vline(43, 9, 18, cha[4])

    # 4 Horizontal green-gold split bamboo slats across bench top (y=9..17)
    for y in range(9, 18):
        for x in range(6, 42):
            if y in (11, 14):
                col = dwd[2]  # crisp 1px ventilation gap between bamboo slats
            else:
                is_node = ((x + (y * 5)) % 11 == 0)
                if y <= 10:
                    col = yel[5] if is_node else (mid[6] if x < 30 else mid[5])
                elif y <= 13:
                    col = yel[4] if is_node else mid[5]
                else:
                    col = cha[6] if is_node else (mid[5] if x < 26 else mid[4])
                # Black twine binding lines at x=14 and x=33
                if x in (14, 33):
                    col = kur[1]
            c.px(x, y, col)

    # Front rounded bamboo apron edge (y=18..19)
    c.hline(4, 43, 18, yel[4])
    c.hline(4, 26, 18, yel[5])
    c.hline(4, 43, 19, grn[2])

    # --- 1) Left: Crimson Zabuton Cushion + Round White Uchiwa Fan (x=6..17, y=7..16) ---
    c.rect(6, 8, 16, 16, mpl[0])
    for y in range(9, 16):
        for x in range(7, 16):
            col = red[4] if (x + y < 20) else (red[3] if y < 15 else mpl[2])
            c.px(x, y, col)
    c.px(11, 12, yel[5])  # central gold tassel stitch

    # Round Japanese paper uchiwa fan resting angled on cushion (cx=12.5, cy=11.5)
    c.ellipse(12.5, 11.2, 3.2, 2.3, dwd[1])
    c.ellipse(12.5, 11.0, 2.5, 1.7, wht[6])
    c.rect(12, 10, 13, 11, red[4])  # iconic crimson sun motif on white fan!
    c.line(14, 12, 16, 14, cha[7])  # bamboo fan handle

    # --- 2) Center: Black-and-Vermilion Lacquer Tea Tray with Kyusu Pot & 2 Porcelain Cups (x=19..31, y=8..16) ---
    c.rect(19, 8, 31, 16, kur[0])
    c.frame(20, 9, 30, 15, red[2])
    c.rect(21, 10, 29, 14, dwd[1])
    # Dark clay kyusu side-handle teapot (x=21..25, y=8..13)
    c.ellipse(23.5, 11.0, 2.3, 1.9, kur[0])
    c.ellipse(23.5, 10.8, 1.6, 1.3, cha[4])
    c.px(23, 10, cha[6])  # lid gleam
    c.px(21, 10, cha[5])  # side handle
    # Two white-and-celadon porcelain teacups filled with green sencha (x=27..29, y=9..14)
    for cy_cup in (10, 13):
        c.rect(27, cy_cup, 29, cy_cup + 1, wht[6])
        c.px(28, cy_cup, mid[5])  # green tea inside cup
        c.px(29, cy_cup + 1, crm[3])

    # --- 3) Right: Chilled Post-Bath Glass Milk Bottles in Cedar Ice Tray (x=33..41, y=5..15) ---
    # Small cedar cooling box filled with crushed ice
    c.rect(33, 9, 41, 15, dwd[0])
    c.rect(34, 10, 40, 13, gls[6])  # sparkling ice bed
    c.hline(34, 40, 14, cha[6])     # cedar tray front wall

    # Bottle 1 (x=35..36, y=5..12): Classic white glass milk bottle with blue paper cap!
    c.rect(34, 6, 37, 12, gls[2])
    c.hline(35, 36, 5, blu[4])      # blue foil/paper milk cap
    c.px(35, 6, gls[5])             # glass neck
    c.px(36, 6, gls[4])
    c.rect(35, 7, 36, 12, wht[6])   # creamy white milk fill
    c.vline(36, 8, 12, crm[4])

    # Bottle 2 (x=38..39, y=6..13): Chilled coffee-milk / fruit-milk glass bottle with red cap!
    c.rect(37, 7, 40, 13, gls[2])
    c.hline(38, 39, 6, red[4])      # red paper cap
    c.px(38, 7, gls[5])
    c.px(39, 7, gls[4])
    c.rect(38, 8, 39, 12, cha[7])   # chilled golden coffee/fruit milk fill
    c.vline(39, 9, 12, cha[5])

    return c


# ---------------------------------------------------------------------------
# 9. se-w01-ons-lnt — 32x32px (2x2, Class A)
# 노천탕 옆 낮은 이끼 낀 유키미(설견) 석등 — Wide-brimmed three-legged granite
# yukimi-doro snow-viewing stone lantern glowing softly.
# ---------------------------------------------------------------------------
def make_ons_lnt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stn = R["stone"]
    ibu = R["ibushi"]
    mos = R["moss"]
    mid = R["midori"]
    org = R["orange"]
    yel = R["yellow"]
    aka = R["aka"]

    # Ground contact shadow & mossy garden stepping base + warm lantern glow spill
    c.ellipse(15.5, 27.0, 11.5, 3.8, kur[0])
    c.ellipse(15.5, 26.5, 9.5, 2.6, mos[1])
    # Soft warm amber light reflection on mossy ground directly beneath firebox
    c.ellipse(15.5, 26.2, 4.8, 1.5, aka[3])
    c.hline(13, 18, 26, org[3])

    # --- Three Arched Splayed Granite Legs (雪見灯籠 3족 다리, y=21..28) ---
    # Rear-center leg (x=14..17, y=22..26)
    c.rect(14, 22, 17, 26, kur[1])
    c.vline(15, 22, 25, stn[3])
    c.vline(16, 22, 25, stn[2])

    # Curved Front-Left leg: arches from (10, 21) out-left to foot at (6..9, 27..28)
    for step in range(8):
        ly = 21 + step
        lx = 10 - (step * 4) // 7
        c.rect(lx, ly, lx + 3, ly, kur[1])
        c.px(lx + 1, ly, stn[5] if step < 5 else mos[3])
        c.px(lx + 2, ly, stn[3])

    # Curved Front-Right leg: arches from (18, 21) out-right to foot at (22..25, 27..28)
    for step in range(8):
        ly = 21 + step
        lx = 18 + (step * 4) // 7
        c.rect(lx, ly, lx + 3, ly, kur[1])
        c.px(lx + 1, ly, stn[4])
        c.px(lx + 2, ly, stn[2] if step < 5 else mos[2])

    # --- Carved Hexagonal Middle Platform (中台 / 추다이, x=8..23, y=19..22) ---
    c.rect(8, 19, 23, 22, kur[1])
    c.hline(9, 22, 19, stn[5])
    c.hline(9, 17, 19, aka[6])  # warm firelight rim on upper platform ledge!
    c.hline(9, 22, 20, stn[4])
    c.hline(10, 21, 21, stn[2])

    # --- Glowing Hexagonal Stone Firebox (火袋 / 히부쿠로, x=10..21, y=13..19) ---
    c.rect(10, 13, 21, 19, kur[1])
    # Stone corner pillars (x=11, x=15..16 center mullion, x=20)
    for px_p, pcol in ((11, stn[4]), (20, stn[2])):
        c.vline(px_p, 13, 18, pcol)
    # Warm glowing paper/lattice flame windows (x=12..14 and x=17..19, y=14..18)
    for wx0, wx1 in ((12, 14), (17, 19)):
        for wy in range(14, 19):
            for wx in range(wx0, wx1 + 1):
                if wy == 14:
                    col = org[3]  # eave shadow across top of window
                elif wx == 13 or (wx == 18 and wy == 16):
                    col = yel[5]  # bright candle core
                elif wy <= 16:
                    col = org[5]
                else:
                    col = org[4]
                c.px(wx, wy, col)
    # Central stone lattice mullion with carved crescent moon / window bar
    c.vline(15, 13, 18, stn[3])
    c.vline(16, 13, 18, stn[2])
    c.hline(12, 19, 16, stn[3])  # horizontal stone cross-bar across glowing windows

    # --- Iconic Wide-Brimmed Hexagonal Umbrella Roof (笠 / 카사, x=3..28, y=5..14) ---
    # Gently upturned broad snow-viewing granite brim
    for y in range(5, 15):
        # Tapered broad dome profile from y=5 (narrow crown) down to y=12..13 (wide 26px brim)
        t = (y - 5) / 8.0
        half_w = int(3.0 + 10.2 * math.sin(min(1.0, t) * math.pi * 0.56))
        x0 = 16 - half_w
        x1 = 15 + half_w
        if y == 14:
            x0, x1 = 6, 25  # subtle lower central lip
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 5 or (y == 13 and (x <= x0 + 2 or x >= x1 - 2)) or y == 14:
                col = kur[1]
            else:
                dx = (x - 15.5) / max(half_w, 1)
                # 3 hexagonal roof ribs radiating from finial at x=15.5
                is_rib = (abs(x - 15.5) < 1.0) or (abs((x - 15.5) + (y - 5) * 0.9) < 0.8) or (abs((x - 15.5) - (y - 5) * 0.9) < 0.8)
                if dx < -0.25:
                    col = stn[6] if (is_rib or y < 9) else stn[5]
                elif dx < 0.25:
                    col = stn[5] if is_rib else ibu[4]
                else:
                    col = stn[4] if is_rib else stn[3]
                if y == 12:
                    col = stn[5] if dx < 0.1 else stn[3]  # crisp upturned brim bevel

                # Lush green moss patches clinging naturally to top-left & right eaves
                m_val = (x * 7 + y * 11) % 9
                if (dx < -0.15 and 7 <= y <= 11 and m_val < 5) or (dx > 0.35 and 9 <= y <= 12 and m_val < 4):
                    col = mid[5] if dx < 0 and m_val < 2 else (mos[4] if dx < 0 else mos[3])
            c.px(x, y, col)

    # Carved Lotus-Bud Jewel Finial (宝珠 / 호주) crowning the roof peak (x=14..17, y=2..6)
    c.rect(14, 3, 17, 6, kur[1])
    c.hline(15, 16, 2, kur[1])
    c.px(15, 3, stn[6])
    c.px(16, 3, stn[4])
    c.px(15, 4, stn[5])
    c.px(16, 4, stn[3])
    c.hline(14, 17, 5, stn[5])  # lotus petal base ring
    c.px(17, 5, stn[3])

    return c


# ---------------------------------------------------------------------------
# 10. se-w01-ons-deck — 48x32px (3x2, Class C, decal: true)
# 온천가 물기 젖은 편백나무 깔판(바닥) — Walkable slatted wet cedar bathhouse
# duckboard walkway.
# ---------------------------------------------------------------------------
def make_ons_deck() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    flw = R["floorwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    dwd = R["darkwood"]

    # Walkable Class C decal: calm, cohesive contrast for crisp figure-ground readability
    # 1) Underlying dark cedar cross-batten runners (4 vertical skids visible in slat gaps & ends)
    batten_xs = [(5, 7), (18, 20), (27, 29), (40, 42)]
    for bx0, bx1 in batten_xs:
        c.rect(bx0, 1, bx1, 30, dwd[2])
        c.vline(bx0 + 1, 2, 29, flw[1])

    # 2) Two side-by-side modular Hinoki Sunoko duckboard panels (left x=1..23, right x=24..46)
    # 6 horizontal planed cedar slats across y=2..29 with 1px dark batten/drainage gaps
    slat_rows = [
        (2, 5),
        (7, 10),
        (12, 15),
        (17, 20),
        (22, 25),
        (27, 29),
    ]

    for panel_x0, panel_x1, p_seed in ((1, 23, 0), (24, 46, 7)):
        for s_idx, (sy0, sy1) in enumerate(slat_rows):
            for y in range(sy0, sy1 + 1):
                for x in range(panel_x0, panel_x1 + 1):
                    # Subtle damp wet bathwater splash zones (two organic oval damp patches across walkway)
                    d1 = ((x - 15.0) / 8.5) ** 2 + ((y - 12.5) / 6.5) ** 2
                    d2 = ((x - 33.0) / 7.5) ** 2 + ((y - 20.0) / 5.5) ** 2
                    is_wet = (d1 < 1.0) or (d2 < 1.0)
                    is_wet_core = (d1 < 0.45) or (d2 < 0.45)

                    # Clean perimeter bevel & front 1px thickness on each slat
                    if x == panel_x0 or x == panel_x1:
                        col = flw[1] if is_wet else flw[2]
                    elif y == sy1:
                        # Subtle bottom/south plank thickness edge
                        col = flw[1] if is_wet else flw[2]
                    elif y == sy0:
                        # Top-lit bevel of slat
                        col = flw[3] if is_wet else ced[5]
                    else:
                        # Calm wood grain variation along horizontal slat
                        grain = (x + s_idx * 5 + p_seed + y * 3) % 9
                        if is_wet_core:
                            col = flw[2] if grain != 0 else wod[3]
                        elif is_wet:
                            col = flw[3] if grain < 6 else ced[3]
                        else:
                            col = ced[4] if grain < 6 else (cha[6] if grain == 7 else flw[3])

                    c.px(x, y, col)

            # Subtle recessed wooden dowel pegs over the batten intersections
            peg_xs = (6, 19) if panel_x0 == 1 else (28, 41)
            peg_y = sy0 + 1
            for px_d in peg_xs:
                c.px(px_d, peg_y, flw[2])

    # Subtle glistening damp sheen pixels at the edge of the wet splash patches (calm pale cedar/cream)
    for gx, gy in ((11, 9), (18, 14), (30, 18), (36, 23)):
        c.px(gx, gy, ced[5])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w01-ons-pool", 4, 3, "Class A", make_ons_pool),
    ("se-w01-ons-tub", 3, 3, "Class A", make_ons_tub),
    ("se-w01-ons-spout", 2, 2, "Class A", make_ons_spout),
    ("se-w01-ons-wash", 2, 2, "Class A", make_ons_wash),
    ("se-w01-ons-fenc", 4, 2, "Class A", make_ons_fenc),
    ("se-w01-ons-bask", 3, 3, "Class A", make_ons_bask),
    ("se-w01-ons-norn", 3, 3, "Class A", make_ons_norn),
    ("se-w01-ons-tbl", 3, 2, "Class A", make_ons_tbl),
    ("se-w01-ons-lnt", 2, 2, "Class A", make_ons_lnt),
    ("se-w01-ons-deck", 3, 2, "Class C (decal)", make_ons_deck),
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
        "Sengoku Edo se01_castle_dojo_warfare - Batch se01_b07 Onsen Ryokan, Rotenburo & Yukata Rest (4x QA + 1x | sengoku-edo.json)",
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

        short_id = item_id.replace("se-w01-", "")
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
