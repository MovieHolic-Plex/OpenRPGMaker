#!/usr/bin/env python3
"""1-Pass pixel-art generator for Occult Zombie batch oz03_b02.

World: occult_zombie / Wave: oz03_barricade_shelter_vehicles / Batch: oz03_b02
Title: 생존자 캠프·무기 제작대·물자 비축 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult survivor basecamp RPG top-down
"""
from __future__ import annotations

import json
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
# 1. oz-w03-cmp-work — 48x32px (3x2, Class A)
# 못 방망이·화염병 개조 생존자 작업대 — Cluttered survivor crafting bench
# with spiked bat, duct tape, rag bottles, and vise.
# ---------------------------------------------------------------------------
def make_cmp_work() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mapl = R["maple"]
    fol = R["foliage"]
    mid = R["midori"]
    crm = R["cream"]
    wht = R["white"]
    yel = R["yellow"]

    # Grounded contact shadow (y=26..30)
    c.ellipse(23.5, 28.0, 21.0, 2.5, ink[0])
    c.rect(4, 27, 43, 29, kur[0])
    c.hline(6, 41, 30, ink[0])

    # Recessed back legs (y=19..26)
    c.rect(7, 19, 9, 26, dwd[1])
    c.vline(7, 19, 26, ink[0])
    c.rect(38, 19, 40, 26, dwd[1])
    c.vline(40, 19, 26, ink[0])

    # Lower storage shelf (x=6..41, y=22..26)
    c.rect(6, 22, 41, 26, ink[0])
    c.rect(7, 22, 40, 24, wod[2])
    c.hline(7, 40, 22, wod[3])
    c.hline(7, 40, 25, dwd[2])

    # Under-bench red fuel jerrycan (x=10..17, y=20..26)
    c.rect(10, 20, 17, 26, ink[0])
    c.rect(11, 21, 16, 25, mapl[3])
    c.hline(11, 16, 21, mapl[4])
    c.px(12, 20, yel[4])  # spout cap
    c.line(12, 22, 15, 24, mapl[2])
    c.line(15, 22, 12, 24, mapl[2])

    # Under-bench crate of empty glass bottles (x=26..36, y=20..26)
    c.rect(26, 20, 36, 26, ink[0])
    c.rect(27, 21, 35, 25, cha[3])
    c.hline(27, 35, 21, cha[5])
    for bx in (28, 31, 34):
        c.px(bx, 20, fol[4])
        c.px(bx, 21, fol[5])

    # Front sturdy timber legs (x=4..7 and x=40..43, y=18..29)
    for lx in (4, 40):
        c.rect(lx, 18, lx + 3, 29, ink[0])
        c.vline(lx + 1, 19, 28, wod[4])
        c.vline(lx + 2, 19, 28, wod[2])
        c.px(lx + 1, 28, dwd[2])

    # Back low pegboard / tool backboard lip (x=4..43, y=2..8)
    c.rect(4, 2, 43, 8, ink[0])
    c.rect(5, 3, 42, 7, dwd[3])
    c.hline(5, 42, 3, wod[4])
    for px_x in range(7, 41, 4):
        c.px(px_x, 5, dwd[1])
    # Hanging wrench & saw on backboard
    c.hline(10, 15, 5, stl[4])
    c.px(10, 4, stl[5])
    c.px(10, 6, stl[3])
    c.hline(20, 26, 5, stl[5])
    c.rect(26, 4, 28, 6, mapl[4])  # saw/cutter handle

    # Clamp work-lamp on back-right corner (x=37..43, y=1..8)
    c.vline(40, 2, 7, stl[3])
    c.px(39, 1, stl[4])
    c.rect(36, 2, 39, 4, kur[2])
    c.px(36, 4, yel[5])
    c.px(37, 4, aka[7])
    c.px(35, 5, aka[6])

    # 3/4 Tabletop horizontal plane (x=3..44, y=7..17) + front apron (y=18..20)
    c.rect(3, 7, 44, 20, ink[0])
    for y in range(8, 18):
        base = flw[3] if y % 3 != 0 else flw[2]
        c.hline(4, 43, y, base)
    # Warm lamp glow pool on right tabletop
    c.ellipse(34.5, 11.5, 7.0, 3.5, cha[6])
    c.ellipse(35.0, 11.0, 4.5, 2.2, cha[7])
    # Top bevel & plank seams
    c.hline(4, 43, 8, ced[5])
    c.hline(4, 43, 11, wod[2])
    c.hline(4, 43, 14, wod[2])
    c.vline(4, 8, 17, ced[4])
    # Oil & scorch stain near center
    c.rect(17, 12, 21, 14, wod[2])
    c.px(19, 13, dwd[2])

    # Front vertical bench apron & steel corner brackets (y=18..20)
    c.hline(4, 43, 18, wod[3])
    c.hline(4, 43, 19, wod[1])
    c.rect(4, 18, 6, 19, stl[3])
    c.px(5, 18, stl[5])
    c.rect(41, 18, 43, 19, stl[3])
    c.px(42, 18, stl[5])

    # Bench-mounted heavy iron vise on front-left (x=5..12, y=11..20)
    c.rect(5, 12, 11, 18, ink[0])
    c.rect(6, 12, 10, 14, stl[4])
    c.hline(6, 10, 12, stl[5])
    c.rect(6, 15, 10, 17, stl[2])
    c.vline(8, 17, 21, stl[3])  # vise screw drop
    c.hline(6, 10, 20, stl[5])  # vise T-bar handle

    # Spiked survivor baseball bat clamped in vise (x=9..26, y=9..15)
    # Grip taped in silver duct tape (x=9..13)
    c.hline(9, 13, 12, stl[5])
    c.hline(9, 13, 13, ibu[4])
    # Thick wooden bat barrel angling slightly (x=14..25, y=10..14)
    c.rect(14, 11, 18, 13, cha[5])
    c.hline(14, 18, 11, cha[6])
    c.rect(19, 10, 25, 14, ink[0])
    c.rect(19, 11, 24, 13, cha[5])
    c.hline(19, 24, 11, cha[7])
    c.hline(20, 24, 13, cha[3])
    # Blood/rust stain & protruding steel nails on bat barrel
    c.px(22, 12, red[2])
    c.px(23, 12, red[1])
    for nx, ny in ((19, 9), (21, 8), (23, 9), (25, 10), (20, 15), (23, 15), (25, 14)):
        c.px(nx, ny, wht[6])
    c.px(21, 9, stl[4])
    c.px(23, 10, stl[4])

    # Silver duct-tape roll & scattered nails (x=25..30, y=13..16)
    c.ellipse(28.0, 14.5, 2.6, 1.8, ink[0])
    c.ellipse(28.0, 14.5, 1.8, 1.1, stl[5])
    c.px(28, 14, dwd[2])  # hollow core
    c.px(15, 15, stl[6])
    c.px(16, 16, stl[5])

    # Molotov cocktail crafting group on right (x=31..42, y=6..16)
    # Bottle 1: green soju bottle with flaming-ready white cloth rag wick (x=32..35, y=6..15)
    c.rect(32, 9, 35, 15, ink[0])
    c.rect(33, 10, 34, 14, fol[3])
    c.px(33, 11, fol[5])
    c.px(33, 9, fol[4])
    # Stuffed cloth rag wick cascading left
    c.px(33, 7, wht[6])
    c.px(33, 8, crm[5])
    c.px(32, 7, crm[4])
    c.px(31, 8, aka[5])  # soaked tip

    # Bottle 2: brown beer bottle with red-rag wick (x=37..40, y=7..16)
    c.rect(37, 10, 40, 16, ink[0])
    c.rect(38, 11, 39, 15, cha[3])
    c.px(38, 12, cha[6])
    c.px(38, 13, crm[5])  # bottle label
    c.px(38, 8, crm[6])
    c.px(38, 9, red[3])
    c.px(39, 8, red[4])

    # Small funnel & rag scrap on far right corner (x=41..43, y=12..16)
    c.px(41, 13, mapl[4])
    c.px(42, 13, mapl[5])
    c.px(41, 14, crm[4])
    c.px(42, 15, crm[3])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w03-cmp-fire — 32x32px (2x2, Class A)
# 드럼통 화덕·냄비 끓이는 생존자 모닥불 — Warm crackling survivor fire
# inside a cut steel drum heating a battered soup pot.
# ---------------------------------------------------------------------------
def make_cmp_fire() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    mapl = R["maple"]
    red = R["red"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    con = R["concrete"]

    # Ground shadow & warm ember bounce ring on bricks (y=25..30)
    c.ellipse(15.5, 27.5, 12.5, 3.2, ink[0])
    c.ellipse(15.5, 27.2, 10.0, 2.2, kur[0])
    # Stabilizing fire-bricks around base
    c.rect(5, 26, 8, 28, ink[0])
    c.rect(6, 26, 7, 27, con[2])
    c.px(7, 26, aka[4])
    c.rect(23, 26, 26, 28, ink[0])
    c.rect(24, 26, 25, 27, con[2])
    c.px(24, 26, aka[4])

    # Cut rusty 200L steel burn drum body (x=7..24, y=11..28)
    c.ellipse(15.5, 26.5, 8.8, 2.6, ink[0])
    c.rect(7, 12, 24, 26, ink[0])
    for y in range(13, 27):
        for x in range(8, 24):
            if x <= 9:
                col = stl[1]
            elif x <= 12:
                col = cha[3] if (x + y) % 3 == 0 else stl[3]
            elif x <= 17:
                col = stl[2] if (x * y) % 4 != 0 else cha[2]
            elif x <= 21:
                col = kur[2] if (x + y) % 3 != 0 else cha[1]
            else:
                col = kur[1]
            c.px(x, y, col)

    # Rolled drum ribs (y=17, y=22) with warm firelight catch
    for ry in (17, 22):
        c.hline(7, 24, ry, ink[0])
        c.hline(8, 23, ry, stl[3])
        c.hline(10, 15, ry, cha[5])
        c.hline(11, 13, ry, aka[5])
    # Bottom rim curve
    c.hline(9, 22, 27, stl[1])
    c.hline(11, 19, 27, cha[2])

    # Punched glowing draft holes around drum belly!
    for hx, hy in ((10, 15), (14, 15), (18, 15), (21, 15), (9, 20), (13, 20), (17, 20), (21, 20), (11, 24), (16, 24), (20, 24)):
        c.rect(hx, hy, hx + 1, hy + 1, mapl[4])
        c.px(hx, hy, aka[7])
        c.px(hx + 1, hy, cha[7])
        c.px(hx, hy + 1, aka[5])

    # 3/4 Open top rim of cut steel drum (y=10..14)
    c.ellipse(15.5, 12.0, 8.8, 2.8, ink[0])
    c.ellipse(15.5, 12.0, 7.6, 2.0, mapl[3])
    # Glowing coal bed & crackling flames inside drum top
    c.ellipse(15.5, 12.2, 6.5, 1.5, aka[5])
    for fx, fy, fcol in (
        (10, 11, aka[6]), (11, 10, aka[7]), (12, 12, yel[5]),
        (19, 11, aka[6]), (20, 10, aka[7]), (21, 11, mapl[5]),
        (14, 12, yel[5]), (17, 12, aka[7]), (9, 9, aka[5]), (22, 9, aka[5]),
    ):
        c.px(fx, fy, fcol)

    # Rebar grill rods laid across drum mouth (y=11..12)
    c.hline(7, 24, 11, stl[2])
    c.px(8, 11, stl[4])
    c.px(23, 11, stl[4])
    c.hline(8, 23, 13, stl[3])

    # Battered Korean golden-aluminum/steel soup pot (x=10..21, y=5..12)
    c.rect(10, 6, 21, 11, ink[0])
    for y in range(7, 11):
        c.px(11, y, cha[5])
        c.px(12, y, cha[7])
        c.px(13, y, yel[4])
        c.px(14, y, cha[6])
        c.px(15, y, cha[6])
        c.px(16, y, cha[5])
        c.px(17, y, cha[4])
        c.px(18, y, cha[4])
        c.px(19, y, cha[3])
        c.px(20, y, cha[2])
    # Soot-blackened bottom edge of pot over flames
    c.hline(11, 20, 10, kur[2])
    c.hline(12, 18, 10, aka[5])
    # Side loop handles (x=8..9 and x=22..23, y=7..8)
    c.rect(8, 7, 9, 8, ink[0])
    c.px(9, 7, cha[6])
    c.rect(22, 7, 23, 8, ink[0])
    c.px(22, 7, cha[5])

    # Tilted pot lid & bubbling stew rim (y=4..6)
    c.ellipse(15.5, 5.8, 5.8, 1.8, ink[0])
    c.ellipse(15.5, 5.8, 4.8, 1.1, cha[6])
    c.hline(12, 17, 5, yel[4])
    c.rect(15, 4, 16, 5, kur[2])  # lid knob
    c.px(15, 4, stl[5])
    # Bubbling broth peek & rising steam wisps (y=1..4)
    c.px(19, 6, aka[6])
    c.px(13, 2, cwh[4])
    c.px(14, 3, wht[5])
    c.px(18, 1, cwh[3])
    c.px(19, 2, cwh[5])
    c.px(18, 3, wht[5])
    # Rising ember sparks
    c.px(8, 6, aka[7])
    c.px(23, 5, yel[5])

    # Iron fire-poker leaning against right side of drum (x=24..28, y=14..28)
    c.line(23, 14, 27, 27, ink[0])
    c.line(24, 14, 28, 27, stl[3])
    c.px(24, 13, red[3])  # wrapped handle

    return c


# ---------------------------------------------------------------------------
# 3. oz-w03-cmp-tent — 48x48px (3x3, Class A)
# 방수포 덧씌운 생존자 야영 텐트 — Olive-and-blue tarp-reinforced camping
# tent surrounded by supply crates.
# ---------------------------------------------------------------------------
def make_cmp_tent() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    mid = R["midori"]
    mos = R["moss"]
    blu = R["blue"]
    nav = R["navy"]
    til = R["tile"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    crm = R["cream"]
    mapl = R["maple"]

    # Ground contact shadow (y=38..45, x=2..45)
    c.ellipse(23.5, 41.5, 21.5, 4.2, ink[0])
    c.ellipse(23.5, 41.0, 18.5, 3.2, kur[0])

    # Guy-line ropes & steel pegs at corners
    c.line(7, 28, 2, 39, cha[6])
    c.px(2, 39, stl[5])
    c.px(2, 40, ink[0])
    c.line(39, 28, 45, 39, cha[6])
    c.px(45, 39, stl[5])
    c.px(45, 40, ink[0])

    # Main 3/4 Dome-Ridge Survivor Tent Body (x=7..39, y=10..41)
    # Tent silhouette & olive canvas shading
    for y in range(10, 42):
        if y < 18:
            half = 9 + (y - 10) * 8 // 8  # 9 -> 17
        elif y < 30:
            half = 17
        else:
            half = 17
        cx = 23
        x0, x1 = cx - half, cx + half
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 10 or y == 41:
                c.px(x, y, ink[0])
            else:
                # 3/4 top-left lit olive tent fabric
                if y < 19:
                    col = mid[5] if x < cx - 2 else (mid[4] if x < cx + 5 else mid[3])
                else:
                    if x < x0 + 5:
                        col = mid[4]
                    elif x < cx + 3:
                        col = mid[3]
                    elif x < x1 - 4:
                        col = mid[2]
                    else:
                        col = mid[1]
                c.px(x, y, col)

    # Rounded top ridge corners (clean off sharp top corners)
    for dx, dy in ((0, 0), (1, 0), (0, 1)):
        c.px(14 + dx, 10 + dy, None)
        c.px(32 - dx, 10 + dy, None)
    c.hline(15, 31, 10, ink[0])
    c.px(14, 11, ink[0])
    c.px(32, 11, ink[0])

    # Tent structural pole ribs & canvas seam lines
    c.line(15, 11, 8, 39, kur[2])
    c.line(31, 11, 38, 39, kur[1])
    c.hline(14, 32, 17, mid[2])

    # Blue waterproof Korean poly-tarp draped over top & right roof (x=11..39, y=9..28)
    for y in range(9, 28):
        tx0 = max(11, 15 - (y - 9) // 2) if y < 22 else 13 + (y - 22)
        tx1 = min(39, 32 + (y - 9) * 7 // 10)
        for x in range(tx0, tx1 + 1):
            if y == 9 or x == tx0 or x == tx1 or (y == 27 and x >= tx0):
                c.px(x, y, nav[0])
            else:
                # Crinkled poly-tarp highlight ridges
                ridge = ((x + y * 2) % 6 == 0)
                if y < 16:
                    col = blu[5] if (x < 24 and ridge) else (blu[4] if x < 27 else blu[3])
                elif y < 22:
                    col = blu[4] if ridge else (blu[3] if x < 29 else blu[2])
                else:
                    col = blu[3] if ridge else blu[2]
                c.px(x, y, col)

    # Silver duct-tape repair X-patch & brass/steel tarp grommets + tie cords
    c.rect(17, 13, 21, 15, stl[5])
    c.hline(17, 21, 14, stl[6])
    for gx in (13, 19, 26, 33, 38):
        gy = 21 if gx < 22 else (25 if gx < 35 else 26)
        c.px(gx, gy, stl[6])
        c.vline(gx, gy + 1, min(40, gy + 5), cha[6])

    # Front Triangular Open Tent Doorway with Warm Lantern Glow (x=13..29, y=22..41)
    for y in range(22, 41):
        span = (y - 21) * 7 // 19  # 0 -> 7
        dx0, dx1 = 21 - span, 21 + span
        for x in range(dx0, dx1 + 1):
            if x == dx0 or x == dx1:
                c.px(x, y, ink[0])
            else:
                # Warm glowing interior gradient
                dist = abs(x - 21) + abs(y - 29) // 2
                if dist <= 2:
                    c.px(x, y, yel[5])
                elif dist <= 4:
                    c.px(x, y, aka[7])
                elif dist <= 7:
                    c.px(x, y, aka[5])
                else:
                    c.px(x, y, cha[3])

    # Rolled-back olive door flaps flanking the entrance
    c.line(20, 22, 13, 40, mos[4])
    c.line(19, 23, 12, 40, mid[4])
    c.line(22, 22, 29, 40, mos[3])
    c.line(23, 23, 30, 40, mid[2])

    # Hanging tiny camp lantern at top of doorway + interior bedroll edge
    c.vline(21, 23, 25, ink[0])
    c.rect(20, 25, 22, 27, yel[5])
    c.px(21, 26, R["white"][6])
    c.hline(15, 27, 39, cha[5])
    c.hline(15, 27, 40, wod[2])

    # Left Supply Crates Stack (x=3..13, y=29..43)
    # Bottom wooden ration crate
    c.rect(3, 33, 12, 43, ink[0])
    c.rect(4, 34, 11, 37, ced[4])  # 3/4 top plane
    c.hline(4, 11, 34, ced[5])
    c.rect(4, 38, 11, 42, wod[3])  # front face
    c.line(4, 38, 11, 42, wod[4])  # crate diagonal brace
    # Upper small olive ammo box on crate
    c.rect(5, 29, 11, 34, ink[0])
    c.rect(6, 30, 10, 31, mid[4])
    c.rect(6, 32, 10, 33, mid[2])
    c.px(8, 32, yel[4])  # stencil mark

    # Right Supply Cluster: Blue Water Jerrycan + Rolled Mat & Crate (x=34..44, y=31..43)
    c.rect(34, 32, 43, 42, ink[0])
    c.rect(35, 33, 42, 36, cha[5])  # wooden box top
    c.rect(35, 37, 42, 41, cha[3])  # wooden box front
    c.hline(35, 42, 36, dwd[2])
    # Blue water canister sitting in front-right (x=38..44, y=35..44)
    c.rect(38, 35, 44, 44, ink[0])
    c.rect(39, 36, 43, 38, blu[4])
    c.rect(39, 39, 43, 43, blu[2])
    c.px(40, 35, mapl[4])  # red cap
    c.vline(41, 39, 42, blu[4])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w03-cmp-rain — 32x48px (2x3, Class A)
# 옥상·마당 빗물 집수 필터 통 — Elevated plastic barrel fitted with
# corrugated rain funnel and cloth water filter.
# ---------------------------------------------------------------------------
def make_cmp_rain() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    ibu = R["ibushi"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    crm = R["cream"]
    kin = R["kinari"]
    wod = R["wood"]
    ced = R["cedar"]
    aka = R["aka"]
    mapl = R["maple"]
    cwh = R["coolwhite"]
    wht = R["white"]

    # Ground contact shadow & damp water puddle (y=41..46)
    c.ellipse(15.5, 43.5, 12.5, 3.0, ink[0])
    c.ellipse(15.5, 43.2, 10.0, 2.0, kur[0])
    c.ellipse(21.0, 44.5, 4.5, 1.4, gls[2])
    c.px(22, 44, gls[4])

    # Elevated Cinderblock & Timber Stand (x=6..25, y=34..43)
    # Left & right stacked concrete cinderblocks
    for bx in (6, 19):
        c.rect(bx, 36, bx + 6, 43, ink[0])
        c.rect(bx + 1, 37, bx + 5, 38, con[4])
        c.rect(bx + 1, 39, bx + 5, 42, con[2])
        c.px(bx + 2, 40, ink[0])  # cinderblock core hole
        c.px(bx + 4, 40, ink[0])
    # Heavy timber pallet beams across cinderblocks (x=5..26, y=34..37)
    c.rect(5, 34, 26, 37, ink[0])
    c.hline(6, 25, 35, ced[4])
    c.hline(6, 25, 36, wod[2])

    # Large Blue Plastic 200L Rainwater Barrel (x=7..24, y=16..35)
    c.rect(7, 17, 24, 34, ink[0])
    for y in range(17, 35):
        for x in range(8, 24):
            if x <= 9:
                col = nav[2]
            elif x <= 12:
                col = blu[4]
            elif x == 13:
                col = blu[5]  # specular highlight cylinder stripe
            elif x <= 17:
                col = blu[3]
            elif x <= 21:
                col = blu[2]
            else:
                col = nav[1]
            c.px(x, y, col)

    # Moulded barrel reinforcement ribs (y=21, y=28, y=34)
    for ry in (21, 28):
        c.hline(7, 24, ry, nav[0])
        c.hline(8, 23, ry + 1, blu[4])
        c.px(12, ry + 1, gls[5])
    c.hline(8, 23, 34, nav[1])

    # Barrel 3/4 top rim & dark open filter collar (y=15..18)
    c.ellipse(15.5, 16.8, 8.6, 2.2, ink[0])
    c.ellipse(15.5, 16.8, 7.5, 1.5, blu[4])
    c.ellipse(15.5, 16.8, 5.5, 1.0, nav[1])

    # Taped clear vinyl water-level gauge tube on right front (x=20, y=20..32)
    c.vline(20, 20, 32, gls[3])
    c.vline(20, 24, 32, gls[5])  # water level mark
    c.hline(19, 21, 22, stl[5])  # silver tape strap
    c.hline(19, 21, 30, stl[5])

    # Tied Cloth & Charcoal Water Filter Sack in Barrel Mouth (x=10..20, y=11..17)
    c.rect(10, 12, 20, 17, ink[0])
    c.rect(11, 12, 19, 16, crm[4])
    c.hline(12, 18, 13, crm[6])
    c.hline(11, 19, 15, kin[2])  # wet sediment line
    # Red paracord tie around filter sack
    c.hline(10, 20, 14, mapl[4])
    c.px(13, 14, aka[6])

    # Upper Angled Corrugated Sheet-Metal Rain Funnel Hood (x=3..28, y=3..13)
    # Rear steel bracket struts bolted to barrel
    c.vline(8, 10, 17, stl[2])
    c.vline(23, 10, 17, stl[1])
    # 3/4 tilted corrugated collector tray sloping into center funnel pipe
    for y in range(3, 12):
        inset = (y - 3) // 2
        x0, x1 = 3 + inset, 28 - inset
        for x in range(x0, x1 + 1):
            if y == 3 or y == 11 or x == x0 or x == x1:
                c.px(x, y, ink[0])
            else:
                corr = (x % 3)
                if corr == 0:
                    col = stl[6] if y < 8 else stl[5]
                elif corr == 1:
                    col = ibu[5] if y < 8 else ibu[4]
                else:
                    col = stl[3]
                c.px(x, y, col)
    # Rainwater glint & PVC drain neck into cloth filter (x=13..17, y=9..13)
    c.hline(9, 21, 8, gls[5])
    c.rect(13, 10, 18, 13, ink[0])
    c.rect(14, 10, 17, 12, ibu[5])
    c.px(15, 12, gls[5])

    # Front Spigot Tap & Translucent Collection Jug at Base (x=11..19, y=32..45)
    c.rect(14, 32, 16, 35, ink[0])
    c.px(15, 32, mapl[5])  # red valve handle
    c.px(15, 33, aka[5])
    c.px(15, 35, gls[6])   # falling water droplet!
    c.px(15, 37, gls[5])

    # Clear-white 10L water collection jug sitting on ground in front (x=11..19, y=38..45)
    c.rect(11, 38, 19, 45, ink[0])
    c.rect(12, 39, 18, 44, cwh[3])
    c.hline(12, 18, 39, wht[6])
    # Clean filtered water filling bottom half of jug
    c.rect(12, 41, 18, 44, gls[4])
    c.hline(12, 17, 41, gls[6])
    c.px(13, 42, wht[6])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w03-cmp-food — 48x48px (3x3, Class A)
# 통조림·생수·라면 비축 철제 선반 — Well-organized survivor pantry rack
# loaded with canned food, water jugs, and rice.
# ---------------------------------------------------------------------------
def make_cmp_food() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    blu = R["blue"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    mid = R["midori"]
    fol = R["foliage"]
    wod = R["wood"]

    # Ground contact shadow (y=41..46)
    c.ellipse(23.5, 43.8, 21.0, 2.8, ink[0])
    c.rect(5, 42, 42, 45, kur[0])

    # Back L-angle steel uprights (x=7..8 and x=39..40, y=3..41)
    for bx in (7, 39):
        c.rect(bx, 3, bx + 1, 41, ink[0])
        c.vline(bx, 4, 40, stl[2])

    # Helper to draw a 3/4 steel rack shelf (back y0, front y0+5, lip y0+6..7)
    def draw_shelf(y0: int) -> None:
        c.rect(5, y0, 42, y0 + 7, ink[0])
        # 3/4 horizontal shelf deck
        for sy in range(y0 + 1, y0 + 6):
            c.hline(6, 41, sy, ibu[4] if sy < y0 + 3 else ibu[3])
        c.hline(6, 41, y0 + 1, stl[5])
        # Front rolled steel beam face
        c.hline(6, 41, y0 + 6, stl[4])
        c.hline(6, 41, y0 + 7, ink[0])

    # --- BOTTOM SHELF (y=33..40): 20kg Rice Sacks & 18L Water Carboy ---
    draw_shelf(33)
    # Two stacked 20kg Korean rice sacks on left (x=8..24, y=28..38)
    # Lower sack
    c.rect(8, 33, 23, 38, ink[0])
    c.rect(9, 34, 22, 37, crm[4])
    c.hline(9, 22, 34, crm[5])
    c.hline(11, 20, 36, mid[4])  # green agricultural print stripe
    # Upper sack
    c.rect(9, 29, 22, 34, ink[0])
    c.rect(10, 30, 21, 33, crm[5])
    c.hline(10, 21, 30, wht[6])
    c.hline(12, 19, 32, red[3])  # red stamp band
    c.px(14, 31, mid[4])

    # Two big 18L polycarbonate blue water jugs on bottom-right (x=25..39, y=27..38)
    for jx in (25, 33):
        c.rect(jx, 29, jx + 6, 38, ink[0])
        c.rect(jx + 1, 30, jx + 5, 37, gls[3])
        c.vline(jx + 2, 30, 37, gls[5])
        c.vline(jx + 4, 31, 37, blu[3])
        c.hline(jx + 1, jx + 5, 33, blu[2])  # moulded jug rib
        c.rect(jx + 2, 27, jx + 4, 29, ink[0])
        c.px(jx + 3, 28, blu[5])  # cap

    # --- MIDDLE SHELF (y=19..26): Neat Rows of Canned Goods & Preserves ---
    draw_shelf(19)
    # Left cluster: stacked yellow/gold tuna & sweetcorn cans (x=8..18, y=15..24)
    for cx_can in (8, 13):
        for cy_can in (19, 15):
            c.rect(cx_can, cy_can, cx_can + 4, cy_can + 4, ink[0])
            c.rect(cx_can + 1, cy_can + 1, cx_can + 3, cy_can + 3, cha[6])
            c.hline(cx_can + 1, cx_can + 3, cy_can + 1, stl[6])  # tin lid
            c.px(cx_can + 2, cy_can + 2, yel[5])

    # Center cluster: red/blue luncheon meat & baked bean cans (x=19..30, y=15..24)
    for cx_can, body_col, lbl_col in ((19, blu[3], yel[4]), (24, red[3], wht[5])):
        for cy_can in (19, 15):
            c.rect(cx_can, cy_can, cx_can + 4, cy_can + 4, ink[0])
            c.rect(cx_can + 1, cy_can + 1, cx_can + 3, cy_can + 3, body_col)
            c.hline(cx_can + 1, cx_can + 3, cy_can + 1, stl[5])
            c.px(cx_can + 2, cy_can + 2, lbl_col)

    # Right cluster: green glass pickle/kimchi jars (x=31..39, y=15..24)
    for gx in (31, 35):
        c.rect(gx, 16, gx + 4, 24, ink[0])
        c.rect(gx + 1, 18, gx + 3, 23, fol[3])
        c.px(gx + 1, 19, fol[5])
        c.px(gx + 2, 21, mapl[4])
        c.hline(gx + 1, gx + 3, 17, red[4])  # jar lid

    # --- TOP SHELF (y=6..13): Bottled Water Packs & Korean Ramyeon Boxes ---
    draw_shelf(6)
    # Shrink-wrapped 2L bottled water 6-pack on top-left (x=8..19, y=1..11)
    for wx in (8, 12, 16):
        c.rect(wx, 2, wx + 3, 11, ink[0])
        c.rect(wx + 1, 4, wx + 2, 10, gls[4])
        c.px(wx + 1, 5, wht[6])
        c.px(wx + 1, 2, blu[4])  # blue bottle cap
        c.px(wx + 2, 2, blu[3])
    # Clear plastic shrink-wrap band across pack
    c.hline(9, 18, 7, wht[5])

    # Stacked red/orange Korean spicy ramyeon cardboard cartons on top-right (x=21..39, y=2..11)
    # Box 1 (red Shin-style carton)
    c.rect(21, 3, 30, 11, ink[0])
    c.rect(22, 4, 29, 6, mapl[5])   # 3/4 top flaps
    c.hline(22, 29, 5, cha[6])      # packing tape seam
    c.rect(22, 7, 29, 10, mapl[3])  # front face
    c.hline(23, 28, 8, wht[6])
    c.px(25, 9, yel[5])
    # Box 2 (orange/tan ration carton)
    c.rect(31, 4, 39, 11, ink[0])
    c.rect(32, 5, 38, 6, cha[6])
    c.rect(32, 7, 38, 10, cha[4])
    c.hline(33, 37, 8, aka[6])

    # Front Slotted Angle-Iron Corner Posts (drawn over shelf corners for crisp 3/4 depth!)
    for fx in (5, 40):
        c.rect(fx, 4, fx + 2, 44, ink[0])
        c.vline(fx + 1, 5, 43, stl[4])
        for sy in range(7, 43, 3):
            c.px(fx + 1, sy, stl[1])  # slotted bolt holes
        c.px(fx + 1, 4, stl[6])       # post top cap

    # Extra wooden ration crate & water bottles tucked at floor front-right (x=34..45, y=37..46)
    c.rect(34, 37, 45, 46, ink[0])
    c.rect(35, 38, 44, 40, cha[6])
    c.rect(35, 41, 44, 45, wod[3])
    c.hline(35, 44, 43, wod[2])
    c.px(37, 42, yel[4])
    c.px(42, 42, yel[4])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w03-cmp-rad — 48x32px (3x2, Class A)
# 생존자 교신 아마추어 무선기·배터리대 — Camp desk wired to a glowing ham
# radio transceiver, headphones, and car battery.
# ---------------------------------------------------------------------------
def make_cmp_rad() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dwd = R["darkwood"]
    tel = R["teal"]
    grn = R["green"]
    red = R["red"]
    blu = R["blue"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    crm = R["cream"]
    wht = R["white"]

    # Ground shadow (y=26..30)
    c.ellipse(23.5, 28.0, 21.0, 2.5, ink[0])
    c.rect(4, 27, 43, 29, kur[0])

    # Recessed back tubular steel legs (y=19..26)
    for lx in (8, 34):
        c.rect(lx, 19, lx + 1, 26, ink[0])
        c.vline(lx, 19, 25, stl[2])

    # Front folding camp desk legs (x=5..7 and x=36..38, y=18..29)
    for lx in (5, 36):
        c.rect(lx, 18, lx + 2, 29, ink[0])
        c.vline(lx + 1, 19, 28, stl[4])
    # Crossbar brace under desk
    c.hline(7, 36, 23, stl[1])

    # 3/4 Camp Desk Top (x=4..39, y=9..19)
    c.rect(4, 9, 39, 19, ink[0])
    for y in range(10, 17):
        c.hline(5, 38, y, flw[3] if y % 2 == 0 else ced[3])
    c.hline(5, 38, 10, ced[5])
    # Metal front trim edge of folding field desk (y=17..18)
    c.hline(5, 38, 17, stl[4])
    c.hline(5, 38, 18, stl[2])

    # Tall Vertical Whip Antenna & Coax Mast on Back-Left (x=6..9, y=1..10)
    c.rect(6, 6, 8, 10, ink[0])
    c.vline(7, 7, 9, stl[4])
    c.vline(7, 1, 6, stl[5])
    c.px(7, 1, aka[6])  # antenna tip cap
    c.vline(6, 2, 6, ink[0])

    # Heavy Amateur Ham Radio Transceiver Unit (x=8..23, y=5..16)
    c.rect(8, 5, 23, 16, ink[0])
    # 3/4 Top metal housing with cooling vents (y=6..9)
    c.rect(9, 6, 22, 9, kur[3])
    c.hline(9, 22, 6, stl[4])
    for vx in range(11, 21, 2):
        c.hline(vx, vx, 7, kur[1])
        c.hline(vx, vx, 8, kur[1])
    # Front transceiver control face (y=10..15)
    c.rect(9, 10, 22, 15, kur[2])
    # Glowing teal/green frequency display & backlit S-meter!
    c.rect(10, 11, 16, 13, tel[2])
    c.hline(11, 15, 11, tel[5])
    c.hline(11, 14, 12, grn[4])
    c.px(16, 12, yel[5])
    # Glowing green RX & red TX status LEDs
    c.px(10, 14, grn[5])
    c.px(12, 14, red[4])
    # Main silver VFO tuning dial & toggle switches on right of face
    c.rect(18, 11, 20, 13, stl[5])
    c.px(19, 12, stl[3])
    c.px(21, 11, stl[6])
    c.px(21, 14, stl[5])
    c.hline(14, 16, 14, stl[4])

    # Cast teal glow on desktop in front of radio
    c.hline(10, 17, 16, tel[2])
    c.hline(11, 15, 16, tel[3])

    # Coiled PTT Hand Mic & Padded Headphones on Desk Center (x=24..30, y=10..16)
    # Headphones arch & earcups
    c.hline(25, 29, 10, ink[0])
    c.hline(26, 28, 11, stl[5])
    c.rect(24, 11, 26, 14, kur[1])
    c.px(25, 12, kur[4])
    c.rect(28, 11, 30, 14, kur[1])
    c.px(29, 12, kur[4])
    # Coiled cord + handheld mic
    c.px(22, 15, ink[0])
    c.px(23, 16, ink[0])
    c.rect(24, 14, 26, 16, kur[3])
    c.px(25, 15, stl[5])

    # Survivor Frequency Logbook & Clip Lamp on Right of Desk (x=31..38, y=5..16)
    # Warm tactical gooseneck desk lamp
    c.vline(37, 6, 10, stl[3])
    c.rect(34, 5, 37, 7, kur[2])
    c.px(35, 7, yel[5])
    c.px(36, 7, aka[7])
    # Open paper frequency notebook bathed in warm light
    c.rect(30, 11, 37, 16, ink[0])
    c.rect(31, 12, 36, 15, crm[6])
    c.vline(33, 12, 15, crm[3])  # spine
    c.hline(31, 32, 13, red[3])  # red emergency channel note
    c.hline(34, 35, 13, kur[3])
    c.px(35, 14, aka[6])

    # Heavy 12V Lead-Acid Car Battery on Floor Right & Jumper Cables (x=30..44, y=19..29)
    c.rect(31, 20, 44, 29, ink[0])
    # 3/4 Blue plastic battery top cover
    c.rect(32, 21, 43, 23, blu[3])
    c.hline(32, 43, 21, blu[4])
    # Dark charcoal battery casing front
    c.rect(32, 24, 43, 28, kur[2])
    c.rect(34, 25, 41, 27, wht[5])  # hazard sticker label
    c.px(35, 26, red[4])
    c.px(39, 26, yel[4])
    # Positive RED (+) and Negative BLUE/DARK (-) terminal clamps
    c.rect(33, 20, 34, 22, red[4])
    c.rect(41, 20, 42, 22, stl[5])
    # Thick red & dark power cables snaking from battery up to radio rear
    c.line(33, 20, 27, 18, red[3])
    c.line(27, 18, 22, 15, red[4])
    c.line(41, 20, 31, 19, kur[1])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w03-cmp-sol — 48x32px (3x2, Class A)
# 접이식 휴대용 태양광 충전 패널 — Angled portable folding solar panel array
# charging power banks and lanterns.
# ---------------------------------------------------------------------------
def make_cmp_sol() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    nav = R["navy"]
    blu = R["blue"]
    til = R["tile"]
    gls = R["glass"]
    cha = R["cha"]
    aka = R["aka"]
    mapl = R["maple"]
    yel = R["yellow"]
    grn = R["green"]
    tel = R["teal"]
    wht = R["white"]

    # Ground contact shadow (y=24..30)
    c.ellipse(20.0, 27.0, 17.5, 2.8, ink[0])
    c.ellipse(39.5, 26.8, 6.5, 2.4, ink[0])
    c.rect(4, 26, 44, 28, kur[0])

    # Rear folding kickstand legs visible behind top/right of tilted panels
    for kx in (11, 21, 31):
        c.line(kx, 7, kx + 3, 23, ink[0])
        c.line(kx + 1, 8, kx + 3, 22, stl[3])

    # 3-Wing Angled Portable Folding Solar Array (3/4 parallelogram slant)
    # Top row y=5 (x=7..34), bottom edge y=25 (x=3..30) -> shifts -4px over 20px height
    for wing_idx in range(3):
        wx_top0 = 7 + wing_idx * 9
        wx_top1 = wx_top0 + 8
        for y in range(5, 26):
            dy = y - 5
            shift = -(dy // 5)  # 0 -> -4 crisp 3/4 tilt
            x0 = wx_top0 + shift
            x1 = wx_top1 + shift
            for x in range(x0, x1 + 1):
                # Outer dark nylon/aluminum frame border
                if y in (5, 25) or x in (x0, x1):
                    c.px(x, y, ink[0])
                elif y in (6, 24) or x in (x0 + 1, x1 - 1):
                    c.px(x, y, kur[3] if y == 6 else kur[2])
                else:
                    # Monocrystalline deep navy/blue solar cells with grid busbars & sky glint
                    in_y = dy - 2
                    in_x = x - (x0 + 2)
                    if in_y in (5, 11):
                        # Horizontal silver/blue cell divider busbar
                        c.px(x, y, til[5])
                    elif in_x == 2:
                        # Vertical silver busbar trace
                        c.px(x, y, blu[4] if (in_y % 2 == 0) else til[4])
                    else:
                        # Diagonal specular sky reflection across PV glass
                        diag = x + y
                        if diag in (23, 24, 34):
                            col = gls[5]
                        elif diag in (22, 25, 33, 35):
                            col = blu[4]
                        elif y < 14:
                            col = blu[2] if (in_x < 2) else nav[3]
                        else:
                            col = nav[2] if (in_x < 2) else nav[1]
                        c.px(x, y, col)

        # Orange tactical corner tabs & top grommet eyelets on each wing
        c.px(wx_top0 + 1, 6, aka[6])
        c.px(wx_top1 - 1, 6, aka[5])
        c.px(wx_top0 - 3, 24, aka[5])
        c.px(wx_top0 + 4, 6, stl[5])

    # Bottom 2px resting bezel thickness along front of array (y=26)
    c.hline(3, 30, 26, kur[1])
    c.hline(3, 30, 27, ink[0])

    # Orange/Charcoal Portable Power Station on Right (x=34..43, y=13..25)
    c.rect(34, 13, 43, 25, ink[0])
    # Carrying handle at top
    c.rect(36, 11, 41, 13, ink[0])
    c.hline(37, 40, 12, aka[6])
    # 3/4 Top orange rugged lid (y=14..16)
    c.rect(35, 14, 42, 16, aka[6])
    c.hline(35, 42, 14, cha[7])
    # Front dark control panel with glowing green battery LCD & USB/AC ports (y=17..24)
    c.rect(35, 17, 42, 24, kur[2])
    c.vline(35, 17, 24, aka[5])
    c.vline(42, 17, 24, aka[4])
    # Glowing green charge indicator screen
    c.rect(37, 18, 40, 20, tel[1])
    c.hline(37, 39, 19, grn[5])
    c.px(40, 19, grn[3])
    # Output sockets
    c.px(37, 22, aka[6])
    c.px(39, 22, stl[5])
    c.px(40, 22, blu[4])

    # Rechargeable Camp LED Lantern Charging in Front-Right (x=39..45, y=20..29)
    c.rect(39, 20, 45, 29, ink[0])
    c.hline(40, 44, 20, stl[4])  # wire bail handle
    c.rect(40, 21, 44, 22, tel[3])  # lantern cap
    # Glowing warm/white frosted lantern globe
    c.rect(40, 23, 44, 26, yel[5])
    c.rect(41, 24, 43, 25, wht[6])
    c.rect(40, 27, 44, 28, kur[3])  # base
    c.px(41, 27, grn[5])            # charging LED

    # Orange & black DC solar charging cables snaking from panel junction to power bank
    c.line(29, 23, 33, 25, ink[0])
    c.line(29, 22, 34, 23, mapl[5])
    c.line(37, 23, 39, 26, aka[6])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w03-cmp-med — 32x32px (2x2, Class A)
# 붕대·항생제·지혈대 응급 치료 테이블 — Clean cloth-covered camp table
# organized with red-cross medical supplies.
# ---------------------------------------------------------------------------
def make_cmp_med() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    red = R["red"]
    mapl = R["maple"]
    cha = R["cha"]
    aka = R["aka"]
    fol = R["foliage"]
    gls = R["glass"]

    # Ground contact shadow (y=26..30)
    c.ellipse(15.5, 28.0, 13.0, 2.4, ink[0])
    c.rect(4, 27, 27, 29, kur[0])

    # Recessed back steel legs
    c.vline(6, 21, 26, stl[1])
    c.vline(25, 21, 26, stl[1])

    # Red medical supply / biohazard bin tucked under table (x=10..21, y=21..28)
    c.rect(10, 21, 21, 28, ink[0])
    c.rect(11, 22, 20, 27, red[2])
    c.hline(11, 20, 22, red[3])
    c.rect(14, 24, 17, 26, wht[5])
    c.px(15, 25, red[4])
    c.px(16, 25, red[4])

    # Front folding steel legs (x=4..6 and x=25..27, y=21..29)
    for lx in (4, 25):
        c.rect(lx, 21, lx + 2, 29, ink[0])
        c.vline(lx + 1, 22, 28, stl[4])

    # Clean Sterile White Cloth-Covered 3/4 Camp Table (x=3..28, y=8..22)
    c.rect(3, 8, 28, 22, ink[0])
    # 3/4 Horizontal cloth tabletop (y=9..16)
    for y in range(9, 17):
        c.hline(4, 27, y, wht[5] if y < 14 else cwh[4])
    c.hline(4, 27, 9, wht[6])
    c.vline(4, 9, 16, wht[6])

    # Draped front sterile cloth skirt with crisp pleats & Red Cross emblem (y=17..21)
    for y in range(17, 22):
        c.hline(4, 27, y, cwh[3] if y < 20 else cwh[2])
    c.hline(4, 27, 17, wht[4])
    for px_fold in (8, 13, 21, 25):
        c.vline(px_fold, 18, 21, cwh[1])
    # Bold Red Cross printed on front table drape (x=14..18, y=17..21)
    c.rect(14, 17, 18, 21, wht[5])
    c.hline(15, 17, 19, red[3])
    c.vline(16, 18, 20, red[3])

    # Open Hard-Shell White/Red First-Aid Kit Box on Back-Left (x=5..13, y=4..12)
    # Open upright lid (y=4..8)
    c.rect(5, 4, 13, 8, ink[0])
    c.rect(6, 5, 12, 7, wht[6])
    c.hline(8, 10, 6, red[4])
    c.vline(9, 5, 7, red[4])
    # Lower compartments tray (y=8..12)
    c.rect(5, 8, 13, 12, ink[0])
    c.rect(6, 9, 12, 10, red[3])
    c.px(7, 9, wht[6])
    c.px(9, 9, fol[4])
    c.px(11, 9, aka[6])
    c.hline(6, 12, 11, wht[4])

    # Rolled Sterile Gauze Bandages on Front-Left (x=6..12, y=13..16)
    c.rect(6, 13, 9, 16, ink[0])
    c.rect(7, 14, 8, 15, crm[6])
    c.px(7, 13, crm[4])
    c.rect(9, 14, 12, 16, ink[0])
    c.rect(10, 14, 11, 15, wht[6])

    # Stainless Steel Surgical Kidney Tray & Scissors in Center (x=13..20, y=11..16)
    c.rect(13, 11, 20, 15, ink[0])
    c.rect(14, 12, 19, 14, stl[5])
    c.hline(14, 19, 12, stl[6])
    c.px(15, 13, red[3])  # bloodied swab in tray
    c.px(16, 13, red[2])
    c.line(17, 11, 19, 13, stl[6])  # surgical forceps/scissors glint

    # Antibiotic Pill Bottles & Betadine Antiseptic on Back-Right (x=19..26, y=5..12)
    # Brown betadine bottle
    c.rect(19, 5, 22, 11, ink[0])
    c.rect(20, 7, 21, 10, cha[3])
    c.px(20, 8, aka[5])  # orange label
    c.hline(20, 21, 6, wht[6])
    # Green/amber antibiotic vial + saline bottle
    c.rect(23, 6, 26, 12, ink[0])
    c.rect(24, 8, 25, 11, gls[5])
    c.px(24, 9, wht[6])
    c.hline(24, 25, 7, fol[5])

    # Black & Red CAT Combat Tourniquet on Front-Right (x=21..26, y=13..16)
    c.rect(21, 13, 26, 16, ink[0])
    c.rect(22, 14, 25, 15, kur[2])
    c.px(25, 14, red[4])  # red pull-tab tip
    c.px(23, 14, stl[5])  # windlass rod

    return c


# ---------------------------------------------------------------------------
# 9. oz-w03-cmp-gear — 48x32px (3x2, Class A)
# 배낭·도끼·손전등 걸린 출격 장비 랙 — Timber gear stand holding tactical
# backpacks, fire axes, helmets, and flashlights.
# ---------------------------------------------------------------------------
def make_cmp_gear() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dwd = R["darkwood"]
    mid = R["midori"]
    mos = R["moss"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    nav = R["navy"]
    gls = R["glass"]
    yel = R["yellow"]
    wht = R["white"]
    strw = R["straw"]

    # Ground contact shadow (y=26..30)
    c.ellipse(23.5, 28.0, 21.5, 2.5, ink[0])
    c.rect(4, 27, 43, 29, kur[0])

    # Slatted Timber Base Deck of Sortie Rack (x=4..43, y=21..28)
    c.rect(4, 21, 43, 28, ink[0])
    for y in range(22, 26):
        c.hline(5, 42, y, flw[3] if y % 2 == 0 else wod[3])
    c.hline(5, 42, 22, ced[4])
    c.hline(5, 42, 26, wod[2])
    c.hline(5, 42, 27, dwd[2])
    # Block feet
    c.rect(5, 27, 8, 29, ink[0])
    c.rect(6, 27, 7, 28, wod[2])
    c.rect(39, 27, 42, 29, ink[0])
    c.rect(40, 27, 41, 28, wod[2])

    # Sturdy Timber Upright Frame Posts & Crossbeams (x=5..42, y=3..24)
    # Left & right heavy timber posts + center divider post
    for px_post in (5, 23, 40):
        c.rect(px_post, 3, px_post + 2, 24, ink[0])
        c.vline(px_post + 1, 4, 23, wod[4])
    # Top shelf plank / header rail (x=4..43, y=4..8)
    c.rect(4, 4, 43, 8, ink[0])
    c.hline(5, 42, 5, ced[5])
    c.hline(5, 42, 6, flw[3])
    c.hline(5, 42, 7, wod[2])
    # Middle tool peg rail (x=6..41, y=12..14)
    c.rect(6, 12, 41, 14, ink[0])
    c.hline(7, 40, 13, wod[3])

    # --- LEFT BAY: Olive Tactical Survival Rucksack + Rolled Bedroll (x=8..18, y=9..26) ---
    # Bedroll strapped to top of pack
    c.rect(9, 9, 17, 12, ink[0])
    c.rect(10, 10, 16, 11, cha[5])
    c.vline(11, 10, 11, dwd[2])
    c.vline(15, 10, 11, dwd[2])
    # Main MOLLE olive backpack body
    c.rect(8, 12, 18, 26, ink[0])
    c.rect(9, 13, 17, 25, mid[3])
    c.hline(9, 17, 13, mid[5])
    c.vline(9, 13, 24, mid[4])
    # Front pouch & tan/leather buckle straps
    c.rect(10, 18, 16, 24, mid[2])
    c.hline(10, 16, 18, mos[4])
    c.vline(11, 14, 23, cha[6])
    c.vline(15, 14, 23, cha[6])
    c.px(11, 17, stl[5])
    c.px(15, 17, stl[5])

    # --- CENTER BAY: Red Fireman's Breaching Axe & Coiled Rope (x=18..29, y=5..25) ---
    # Coiled survival rope hanging on peg (x=18..22, y=10..17)
    c.ellipse(20.0, 13.5, 2.5, 3.2, ink[0])
    c.ellipse(20.0, 13.5, 1.6, 2.3, strw[4])
    c.px(20, 13, wod[2])

    # Diagonal/vertical Fire Axe mounted prominently (x=22..29, y=6..25)
    # Long hickory handle
    c.line(26, 8, 23, 25, ink[0])
    c.line(27, 8, 24, 25, cha[6])
    c.line(28, 8, 25, 25, cha[4])
    # Bright red fire-axe head & polished steel blade edge (x=22..29, y=7..12)
    c.rect(22, 7, 29, 12, ink[0])
    c.rect(23, 8, 28, 11, red[3])
    c.hline(23, 27, 8, red[4])
    c.vline(23, 8, 11, stl[6])  # razor steel cutting bit
    c.vline(24, 8, 11, stl[4])
    c.px(29, 9, red[3])         # rear pick spike

    # --- TOP SHELF: Tactical Riot Helmet & Yellow Hard-Hat / Headlamp ---
    # Tactical olive/dark helmet with polycarbonate visor on top-right (x=29..37, y=1..7)
    c.rect(29, 1, 36, 6, ink[0])
    c.rect(30, 2, 35, 5, mid[3])
    c.hline(31, 34, 2, mid[5])
    c.rect(31, 4, 35, 5, gls[5])  # visor shield
    c.px(33, 3, yel[5])           # mounted headlamp

    # First-aid / ammo tin on top-left shelf (x=10..16, y=1..6)
    c.rect(10, 1, 16, 5, ink[0])
    c.rect(11, 2, 15, 4, aka[5])
    c.hline(11, 15, 2, cha[7])

    # --- RIGHT BAY: Navy Sling Pack, Heavy Flashlight & Combat Boots (x=29..41, y=11..27) ---
    # Navy/charcoal tactical sling bag (x=29..36, y=13..23)
    c.rect(29, 13, 36, 23, ink[0])
    c.rect(30, 14, 35, 22, nav[2])
    c.hline(30, 35, 14, nav[4])
    c.hline(31, 34, 18, stl[5])  # zipper

    # Heavy steel flashlight hanging on right post emitting warm ready glow (x=36..41, y=12..19)
    c.rect(37, 12, 40, 18, ink[0])
    c.vline(38, 13, 16, stl[4])
    c.vline(39, 13, 16, stl[2])
    c.px(38, 17, yel[5])
    c.px(39, 17, wht[6])
    c.px(38, 18, aka[6])

    # Pair of dark leather combat boots on bottom-right deck (x=31..39, y=22..27)
    for bx in (31, 35):
        c.rect(bx, 22, bx + 3, 26, ink[0])
        c.rect(bx + 1, 23, bx + 2, 25, kur[2])
        c.px(bx + 1, 25, kur[4])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w03-cmp-bed — 32x32px (2x2, Class C, decal)
# 캠프 침낭·매트리스 간이 잠자리(바닥) — Walkable rolled-out insulated foam
# pad with worn olive sleeping bag and pillow.
# ---------------------------------------------------------------------------
def make_cmp_bed() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    til = R["tile"]
    stl = R["steel"]
    mid = R["midori"]
    mos = R["moss"]
    cha = R["cha"]
    org = R["orange"]
    crm = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]
    dwd = R["darkwood"]

    # Class C flat floor decal: NO large cast drop shadow, max 1px edge thickness, irregular organic silhouette
    # Insulated closed-cell dark slate-blue EVA foam mat laid flat on floor (x=4..26, y=3..28)
    c.rect(5, 3, 25, 28, ink[0])
    c.vline(4, 5, 26, ink[0])
    c.vline(26, 5, 26, ink[0])
    for y in range(4, 28):
        x0 = 5 if y not in (4, 27) else 6
        x1 = 25 if y not in (4, 27) else 24
        for x in range(x0, x1 + 1):
            # Subtle waffle-cell foam pad texture
            waffle = ((x + y) % 2 == 0)
            if y == 27:
                col = til[1]  # 1px flat foam pad thickness
            elif x <= 7 or y <= 5:
                col = til[4] if waffle else til[3]
            else:
                col = til[3] if waffle else til[2]
            c.px(x, y, col)

    # Elastic corner pad straps
    c.line(5, 6, 7, 4, kur[2])
    c.line(23, 4, 25, 6, kur[2])

    # Compact Cream/Grey Camp Pillow nestled at head of pad (x=8..22, y=4..9)
    c.rect(8, 4, 22, 9, ink[0])
    c.rect(9, 5, 21, 8, crm[4])
    c.hline(10, 20, 5, crm[6])
    c.hline(10, 20, 8, kin[2])
    c.px(11, 6, crm[5])
    c.px(19, 7, kin[3])

    # Worn Quilted Olive Survivor Sleeping Bag laid over mat (x=6..24, y=9..27)
    for y in range(9, 27):
        # Tapered mummy/camp sleeping bag footbox at y=24..26
        inset = 0 if y < 23 else (y - 22)
        bx0, bx1 = 6 + inset, 24 - inset
        for x in range(bx0, bx1 + 1):
            if x == bx0 or x == bx1 or y == 9 or y == 26:
                c.px(x, y, ink[0])
            else:
                # Quilted horizontal baffle shading
                baffle = (y - 9) % 4
                if baffle == 0:
                    col = mid[2]  # stitched baffle crease
                elif baffle == 1:
                    col = mid[5] if x < 16 else mid[4]
                elif baffle == 2:
                    col = mid[4] if x < 17 else mid[3]
                else:
                    col = mid[3] if x < 18 else mid[2]
                c.px(x, y, col)

    # Folded-down warm tan/orange flannel inner lining cuff at chest (x=7..22, y=9..13)
    # Left half zipped, right corner folded diagonally open for lived-in feel
    c.rect(7, 9, 22, 12, ink[0])
    c.rect(8, 10, 21, 11, cha[6])
    c.hline(8, 19, 10, cha[7])
    # Diagonal folded-back corner flap on upper-right (x=17..23, y=11..15)
    for fy in range(11, 15):
        fx0 = 15 + (fy - 11)
        c.hline(fx0, 22, fy, org[4] if fy < 13 else cha[5])
        c.px(fx0 - 1, fy, dwd[2])
        c.px(23, fy, ink[0])
    c.hline(18, 22, 15, ink[0])

    # Worn patch & metal zipper track along right edge of sleeping bag
    c.rect(10, 19, 13, 21, mos[2])  # stitched field repair patch
    c.px(10, 19, cha[6])
    c.px(13, 21, cha[6])
    for zy in range(15, 24):
        c.px(23, zy, stl[5] if zy % 2 == 0 else stl[3])

    # Flat pocket flashlight & folded canteen strap lying beside pad on floor (x=26..29, y=19..24)
    c.rect(26, 20, 29, 23, ink[0])
    c.px(27, 21, stl[4])
    c.px(28, 21, yel[5])
    c.px(27, 22, stl[2])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w03-cmp-work", 3, 2, "Class A", make_cmp_work),
    ("oz-w03-cmp-fire", 2, 2, "Class A", make_cmp_fire),
    ("oz-w03-cmp-tent", 3, 3, "Class A", make_cmp_tent),
    ("oz-w03-cmp-rain", 2, 3, "Class A", make_cmp_rain),
    ("oz-w03-cmp-food", 3, 3, "Class A", make_cmp_food),
    ("oz-w03-cmp-rad", 3, 2, "Class A", make_cmp_rad),
    ("oz-w03-cmp-sol", 3, 2, "Class A", make_cmp_sol),
    ("oz-w03-cmp-med", 2, 2, "Class A", make_cmp_med),
    ("oz-w03-cmp-gear", 3, 2, "Class A", make_cmp_gear),
    ("oz-w03-cmp-bed", 2, 2, "Class C (decal)", make_cmp_bed),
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
    cell_w, cell_h = 300, 340
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz03_barricade_shelter_vehicles - Batch oz03_b02 Survivor Basecamp Props (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(27, 32, 43, 255), outline=(62, 72, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 59, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(92, 104, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 45, 58, 255), outline=(94, 106, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w03-", "")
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
