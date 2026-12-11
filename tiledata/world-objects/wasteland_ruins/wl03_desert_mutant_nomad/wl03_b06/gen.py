#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl03_b06.

World: wasteland_ruins / Wave: wl03_desert_mutant_nomad / Batch: wl03_b06
Title: 황무지 농장·온실·가축 우리 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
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
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    xs.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wl-w03-frm-ghs — 64x48px (4x3, Class A)
# 패치 유리 간이 온실 — Rusted frame greenhouse patched with mismatched glass and plastic sheets.
# ---------------------------------------------------------------------------
def make_frm_ghs() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    stn = R["stone"]
    ced = R["cedar"]
    wod = R["wood"]
    grn = R["green"]
    fol = R["foliage"]
    red = R["red"]

    # Ground contact shadow
    c.rect(3, 42, 60, 45, ink[1])

    # 1) Distinct 3/4 sloped pitched roof plane (trapezoid y=5..21, x=7..56 -> 3..60)
    c.polygon([(8, 5), (55, 5), (60, 21), (3, 21)], ink[0])
    # Roof ridge cap beam (y=5..7)
    c.hline(9, 54, 6, cha[5])
    c.hline(8, 55, 7, stl[3])

    # 6 roof glazing bays across x: mismatched glass, taped milky plastic tarp, & corrugated tin patch!
    roof_bays = [
        (8, 15, "glass"),
        (16, 23, "plastic"),  # milky plastic tarp taped with orange tape
        (24, 31, "glass"),
        (32, 39, "glass_vent"),
        (40, 47, "tin"),      # rusted sheet-metal roof patch
        (48, 55, "glass"),
    ]
    for b_idx, (tx0, tx1, kind) in enumerate(roof_bays):
        for y in range(8, 21):
            t = (y - 8) / 12.0
            shift_l = int(round((tx0 - 31.5) * 0.14 * t))
            shift_r = int(round((tx1 - 31.5) * 0.14 * t))
            xl = tx0 + shift_l
            xr = tx1 + shift_r
            c.px(xl - 1, y, cha[3] if y % 3 == 0 else ink[0])
            for x in range(xl, xr + 1):
                if kind == "plastic":
                    col = cwh[4] if (x + y) % 3 != 0 else cwh[3]
                    if y in (9, 19) or x == xl:
                        col = aka[5]  # orange duct-tape border sealing plastic sheet!
                elif kind == "tin":
                    col = ibu[5] if (x % 2 == 0) else ibu[3]
                    if (x + y) % 5 == 0:
                        col = cha[4]
                else:
                    # Translucent blue-teal glass roof with foliage tint & diagonal sky sheen
                    diag = (x - xl) + (y - 8)
                    if diag in (4, 5):
                        col = gls[5]
                    elif y > 16 and (x + y) % 2 == 0:
                        col = fol[3]
                    else:
                        col = gls[3] if y < 15 else gls[2]
                c.px(x, y, col)
        # Propped roof vent frame on bay 3
        if kind == "glass_vent":
            c.frame(32, 9, 39, 16, stl[5])

    # Eave gutter bar separating roof plane from front vertical wall (y=21..22)
    c.rect(3, 21, 60, 22, ink[0])
    c.hline(4, 59, 21, stl[4])
    c.hline(14, 22, 21, cha[4])

    # 2) Front vertical glazed wall (y=23..35) + stone/scrap knee-wall foundation (y=36..44)
    c.rect(4, 23, 59, 44, ink[0])

    # Left & right front glass windows (x=5..25 and x=38..58, y=23..35) showing lush green crops & red tomatoes inside!
    for wx0, wx1 in ((5, 25), (38, 58)):
        for y in range(23, 36):
            for x in range(wx0, wx1 + 1):
                if x in (wx0 + 7, wx0 + 14):
                    col = cha[3] if y % 4 == 0 else stl[2]  # vertical mullion
                elif wx0 == 38 and x >= 52 and y <= 29:
                    # Boarded plywood patch over broken upper-right pane
                    col = ced[4] if y % 2 == 0 else wod[3]
                elif y >= 30:
                    # Lush green tomato/crop foliage behind lower glass
                    if (x * 3 + y) % 11 == 0:
                        col = red[4]
                    elif (x + y) % 2 == 0:
                        col = grn[3]
                    else:
                        col = fol[2]
                else:
                    col = gls[4] if (x + y) % 7 == 0 else gls[2]
                c.px(x, y, col)

    # Low mortared stone & rusted corrugated tin knee-wall foundation (y=36..43)
    for wx0, wx1 in ((5, 25), (38, 58)):
        c.hline(wx0, wx1, 36, stn[4])
        for y in range(37, 44):
            for x in range(wx0, wx1 + 1):
                if wx0 == 5 and 13 <= x <= 21:
                    # Corrugated scrap metal patch on left knee-wall
                    col = ibu[4] if x % 2 == 0 else cha[3]
                else:
                    brick_seam = (y == 40) or ((x + (3 if y > 40 else 0)) % 6 == 0)
                    col = stn[1] if brick_seam else (stn[3] if (x + y) % 3 != 0 else stn[2])
                c.px(x, y, col)

    # Central weathered timber greenhouse door (x=26..37, y=19..43) jutting up into gable!
    c.rect(26, 19, 37, 44, ink[0])
    c.rect(27, 20, 36, 43, ced[3])
    c.hline(27, 36, 20, ced[5])
    c.vline(27, 20, 43, ced[4])
    # Upper glass window in door showing green plant inside
    c.rect(29, 22, 34, 31, ink[0])
    c.rect(30, 23, 33, 30, gls[3])
    c.px(30, 24, gls[5])
    c.rect(30, 28, 33, 30, grn[3])
    # Lower wooden cross-panel & brass doorknob
    c.frame(29, 34, 34, 41, wod[2])
    c.px(35, 33, cha[6])
    # Stone threshold step in front of door
    c.rect(25, 43, 38, 45, ink[0])
    c.hline(26, 37, 44, stn[4])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w03-frm-pen — 64x32px (4x2, Class B)
# 고철 목재 가축 울타리 — Scrap-timber and sheet-metal livestock pen fence with gate.
# ---------------------------------------------------------------------------
def make_frm_pen() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    ibu = R["ibushi"]
    stl = R["steel"]
    cha = R["cha"]
    ert = R["earth"]
    yel = R["yellow"]

    # Receding 3/4 side-return posts & rails at top-left (x=4..9, y=3..18) & top-right (x=54..59, y=3..18)
    for rx in (6, 55):
        c.rect(rx, 2, rx + 2, 16, dwd[0])
        c.vline(rx + 1, 3, 15, wod[3])
        c.px(rx + 1, 3, ced[4])
    # Side rails connecting rear posts forward to front corner posts (3, 11) and (58, 11)
    for ry_off in (0, 5):
        c.line(7, 6 + ry_off, 4, 13 + ry_off, wod[2])
        c.line(56, 6 + ry_off, 59, 13 + ry_off, wod[2])

    # Ground shadow & dusty earth mounds along front fence line (y=26..30)
    c.rect(2, 26, 61, 29, ink[1])
    for ex in (3, 19, 41, 57):
        c.ellipse(ex + 2, 28, 3.5, 1.6, ert[3])
        c.px(ex + 1, 28, ert[4])

    # Top barbed-wire strand spanning left & right bays
    c.hline(5, 22, 9, stl[3])
    c.hline(41, 58, 9, stl[3])
    for bx in (10, 16, 46, 52):
        c.px(bx, 8, stl[5])
        c.px(bx, 10, cha[4])

    # Left fence bay (x=5..21): horizontal rough timber planks + bolted corrugated scrap-metal sheet!
    for ry in (13, 19, 24):
        c.rect(5, ry, 21, ry + 3, dwd[0])
        c.hline(6, 20, ry + 1, flw[4])
        c.hline(6, 20, ry + 2, wod[3])
    # Rusted corrugated sheet-metal patch nailed over middle of left bay (x=9..18, y=11..25)
    c.rect(9, 11, 18, 25, ink[0])
    for x in range(10, 18):
        col = ibu[5] if x % 2 == 0 else ibu[3]
        c.vline(x, 12, 24, col)
    c.rect(11, 16, 15, 21, cha[3])
    c.px(12, 17, cha[5])

    # Right fence bay (x=42..58): timber rails + salvaged blue/rust oil-drum steel plate
    for ry in (13, 19, 24):
        c.rect(42, ry, 58, ry + 3, dwd[0])
        c.hline(43, 57, ry + 1, flw[4])
        c.hline(43, 57, ry + 2, wod[3])
    c.rect(46, 12, 54, 24, ink[0])
    c.rect(47, 13, 53, 23, R["tile"][3])
    c.hline(47, 53, 13, R["tile"][5])
    c.rect(49, 17, 52, 21, cha[4])

    # Four stout vertical front timber fence posts (x=3, 20, 40, 58) with 3/4 lit top caps
    for px0 in (3, 20, 40, 58):
        c.rect(px0, 7, px0 + 3, 28, dwd[0])
        c.rect(px0 + 1, 8, px0 + 2, 9, ced[5])  # 3/4 post top plane
        c.vline(px0 + 1, 10, 27, ced[4])
        c.vline(px0 + 2, 10, 27, wod[3])

    # Central swinging X-braced wooden livestock gate (x=23..39, y=10..26)
    c.rect(24, 11, 38, 25, None)
    # Clean explicit gate frame & diagonal X-brace
    c.rect(23, 11, 39, 13, dwd[0])
    c.hline(24, 38, 12, ced[5])
    c.rect(23, 17, 39, 19, dwd[0])
    c.hline(24, 38, 18, ced[4])
    c.rect(23, 23, 39, 25, dwd[0])
    c.hline(24, 38, 24, wod[4])
    c.rect(23, 11, 25, 25, dwd[0])
    c.vline(24, 12, 24, ced[4])
    c.rect(37, 11, 39, 25, dwd[0])
    c.vline(38, 12, 24, wod[3])
    # Diagonal wood brace across gate
    c.line(25, 23, 37, 13, dwd[0])
    c.line(25, 22, 36, 13, ced[4])
    # Iron strap hinges on left & sliding bolt latch + rope loop on right
    for hy in (12, 24):
        c.hline(22, 26, hy, stl[4])
    c.rect(37, 17, 41, 19, ink[0])
    c.hline(38, 40, 18, stl[5])
    c.vline(39, 19, 22, yel[4])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w03-frm-trg — 48x32px (3x2, Class B)
# 녹슨 사료 급여통 — Half-cut oil drum welded onto legs filled with dry grain.
# ---------------------------------------------------------------------------
def make_frm_trg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    stl = R["steel"]
    til = R["tile"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]

    # Ground shadow & spilled dry golden grain kernels on dirt
    c.rect(5, 26, 42, 29, ink[1])
    for gx, gy in ((14, 28), (19, 29), (26, 28), (31, 29), (23, 27)):
        c.px(gx, gy, yel[4])
        c.px(gx + 1, gy, cha[6])

    # Welded angle-iron cradle legs at left (x=7..11) and right (x=36..40)
    for lx in (7, 36):
        # Rear leg post
        c.rect(lx + 2, 19, lx + 4, 27, ink[0])
        c.vline(lx + 3, 20, 26, stl[2])
        # Front splayed leg post
        c.rect(lx, 20, lx + 2, 29, ink[0])
        c.vline(lx + 1, 21, 28, cha[4] if lx == 36 else stl[4])

    # Half-cut 55-gallon steel oil drum trough (x=5..42, y=7..24)
    # 1) Distinct 3/4 open top rim (y=7..15) filled with heaped golden-ochre feed grain!
    c.rect(5, 7, 42, 15, ink[0])
    c.frame(6, 8, 41, 14, stl[5])
    c.hline(6, 41, 8, stl[6])
    # Heaped dry grain interior with warm sunlit mounds & shaded troughs
    for y in range(9, 15):
        for x in range(8, 40):
            wave = math.sin(x * 0.45) * 1.2
            if y < 11 + wave * 0.4:
                col = yel[5] if (x + y) % 3 == 0 else cha[7]
            elif y < 13:
                col = cha[6] if (x * 3 + y) % 4 != 0 else yel[4]
            else:
                col = cha[5] if (x + y) % 2 == 0 else cha[4]
            c.px(x, y, col)

    # 2) Curved front belly of half-drum (x=6..41, y=15..24)
    c.rect(6, 15, 41, 23, ink[0])
    c.rect(8, 23, 39, 24, ink[0])
    for y in range(15, 24):
        xl = 7 if y < 22 else 9
        xr = 40 if y < 22 else 38
        for x in range(xl, xr + 1):
            is_rib = x in (17, 30)
            if y == 15:
                col = stl[5]  # rolled front steel lip
            elif y <= 18:
                col = til[4] if not is_rib else stl[5]
            elif y <= 21:
                col = til[3] if not is_rib else til[4]
            else:
                col = til[1]
            c.px(x, y, col)

    # Heavy rust corrosion patches along drum seams & ribs
    for rx, ry in ((11, 17), (12, 18), (17, 19), (24, 16), (25, 17), (30, 18), (35, 20)):
        c.px(rx, ry, cha[4])
        c.px(rx + 1, ry + 1, aka[3])

    # Left & right semicircular steel drum end-caps in 3/4 view
    c.vline(6, 9, 22, stl[4])
    c.vline(41, 9, 22, stl[2])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w03-frm-pln — 48x32px (3x2, Class C)
# 타이어 화단 변이 작물 — Row of halved tires planted with hardy wasteland root crops.
# ---------------------------------------------------------------------------
def make_frm_pln() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    soil = R["soil"]
    ert = R["earth"]
    grn = R["green"]
    fol = R["foliage"]
    lwn = R["lawn"]
    rft = R["rooftile"]
    pnk = R["pink"]
    aka = R["aka"]

    def draw_tire_planter(cx: int, cy: int, rx: int, ry: int, root_kind: int) -> None:
        # Ground contact shadow & dusty dirt rim
        c.ellipse(cx, cy + 3, rx + 1.2, ry + 0.8, ink[1])
        c.ellipse(cx - 2, cy + 4, 3.0, 1.2, ert[3])

        # Thick knobby off-road tire casing (3/4 cylinder: top rubber sidewall + front tread wall)
        for dy in range(3, -1, -1):
            c.ellipse(cx, cy + dy, rx, ry, ink[0])
            if dy in (1, 2):
                c.ellipse(cx, cy + dy, rx - 1, ry - 0.8, kur[2] if dy == 1 else kur[1])
        # Knobby vertical tire tread ribs along front face
        for tx in range(cx - rx + 2, cx + rx - 1, 3):
            c.vline(tx, cy + int(ry) - 1, cy + int(ry) + 2, kur[3])
            c.px(tx, cy + int(ry) - 1, asp[4])

        # Top rubber tire sidewall ring
        c.ellipse(cx, cy, rx - 0.8, ry - 0.6, kur[3])
        c.ellipse(cx - 0.5, cy - 0.3, rx - 1.5, ry - 1.0, kur[4])

        # Dark rich compost soil bed inside tire center
        c.ellipse(cx, cy, rx - 3.0, ry - 2.0, ink[0])
        c.ellipse(cx, cy + 0.3, rx - 3.6, ry - 2.4, soil[1])
        c.px(cx - 2, cy, soil[2])
        c.px(cx + 2, cy + 1, soil[0])

        # Plump mutant root bulbs & spiky hardy foliage crowning out of the soil!
        if root_kind == 0:
            # Twin bulbous magenta-purple mutant beets + vibrant spiky leaves
            for bx, by in ((cx - 2, cy), (cx + 2, cy + 1)):
                c.ellipse(bx, by, 2.2, 1.8, rft[2])
                c.px(bx - 1, by - 1, pnk[4])
                # Hardy foliage crown above bulb
                c.line(bx, by - 1, bx - 3, by - 6, fol[3])
                c.line(bx, by - 1, bx, by - 7, grn[4])
                c.line(bx, by - 1, bx + 3, by - 5, fol[4])
                c.px(bx - 1, by - 5, lwn[5])
                c.px(bx, by - 7, grn[5])
        else:
            # Swollen glowing amber-orange desert tuber + broad jagged leaves
            c.ellipse(cx, cy, 3.0, 2.0, aka[4])
            c.hline(cx - 1, cx + 1, cy - 1, aka[6])
            for dx, dy_t in ((-4, -5), (-2, -7), (0, -8), (2, -7), (4, -5)):
                c.line(cx, cy - 1, cx + dx, cy + dy_t, ink[0])
                c.line(cx, cy - 2, cx + dx, cy + dy_t + 1, grn[4] if dx <= 0 else fol[3])
            c.px(cx - 1, cy - 6, grn[5])
            c.px(cx + 1, cy - 5, fol[5])

    # Staggered 3/4 trio: rear-center tire first, then front-left and front-right tires!
    draw_tire_planter(24, 13, 9, 4, 1)
    draw_tire_planter(12, 21, 10, 5, 0)
    draw_tire_planter(35, 21, 10, 5, 1)

    return c


# ---------------------------------------------------------------------------
# 5. wl-w03-frm-scr — 32x48px (2x3, Class A)
# 방독면 고철 허수아비 — Cross-pole scarecrow wearing a tattered poncho and old gas mask.
# ---------------------------------------------------------------------------
def make_frm_scr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stn = R["stone"]
    ert = R["earth"]
    yel = R["yellow"]
    cha = R["cha"]
    aka = R["aka"]
    mid = R["midori"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]

    # Base dirt & stone anchor cairn around crooked wooden post (y=37..45)
    c.ellipse(16, 43, 8.5, 2.8, ink[1])
    for sx, sy, r_s in ((12, 42, 2.5), (19, 42, 2.6), (15, 43, 2.8)):
        c.ellipse(sx, sy, r_s, 1.8, ink[0])
        c.ellipse(sx, sy, r_s - 0.8, 1.1, stn[3])
        c.px(sx - 1, sy - 1, stn[4])
    c.px(10, 44, ert[3])
    c.px(21, 44, ert[2])

    # Lower vertical wooden stake post (x=14..17, y=31..43)
    c.rect(14, 31, 17, 42, dwd[0])
    c.vline(15, 32, 41, ced[4])
    c.vline(16, 32, 41, wod[3])

    # Horizontal cross-arm pole (x=2..29, y=16..18) + dangling tin-can rattlers & dry straw tufts!
    c.rect(2, 16, 29, 18, dwd[0])
    c.hline(3, 28, 17, ced[4])
    # Straw wisps bound at wrists
    for wx in (4, 26):
        c.px(wx, 15, yel[4])
        c.px(wx + 1, 19, yel[3])
    # Dangling salvaged tin cans on wire strings
    for cx_t, cy_t in ((5, 22), (26, 23)):
        c.vline(cx_t, 19, cy_t, stl[3])
        c.rect(cx_t - 1, cy_t, cx_t + 2, cy_t + 4, ink[0])
        c.rect(cx_t, cy_t + 1, cx_t + 1, cy_t + 3, stl[5])
        c.px(cx_t, cy_t + 2, aka[4])

    # Tattered sun-bleached desert poncho draped over shoulders (x=8..23, y=14..34)
    c.polygon([(11, 14), (20, 14), (24, 24), (21, 34), (10, 33), (7, 23)], ink[0])
    for y in range(15, 33):
        for x in range(8, 24):
            if c.buf[y, x, 3] == 255 and tuple(c.buf[y, x, :3]) == ink[0][:3]:
                # Keep outer 1px outline, fill interior with patched poncho cloth
                if (
                    c.buf[y - 1, x, 3] == 255
                    and c.buf[y + 1, x, 3] == 255
                    and c.buf[y, x - 1, 3] == 255
                    and c.buf[y, x + 1, 3] == 255
                ):
                    stripe = (x + y) % 7
                    if stripe in (0, 1):
                        col = aka[4] if x < 16 else aka[3]
                    elif y > 28 and (x % 3 == 0):
                        col = cha[2]
                    else:
                        col = yel[3] if x < 16 else yel[2]
                    c.px(x, y, col)
    # Patched burlap square & rope waist-tie on poncho
    c.rect(16, 21, 19, 24, cha[4])
    c.hline(11, 20, 25, cha[6])
    # Jagged tattered hem notches at bottom of poncho
    c.px(13, 33, None)
    c.px(18, 33, None)

    # Head: Vintage rubber GAS MASK under tilted battered steel military helmet (y=4..15)
    # Gas mask face & hanging filter snout (x=11..20, y=8..15)
    c.ellipse(15.5, 11.5, 4.5, 4.0, ink[0])
    c.ellipse(15.5, 11.5, 3.5, 3.0, kur[3])
    # Twin glowing reflective glass goggles!
    c.rect(12, 10, 14, 12, ink[0])
    c.px(13, 11, gls[5])
    c.px(13, 10, gls[6])
    c.rect(17, 10, 19, 12, ink[0])
    c.px(18, 11, gls[5])
    c.px(18, 10, gls[6])
    # Breathing valve snout & side filter canister
    c.rect(14, 13, 17, 16, ink[0])
    c.rect(15, 14, 16, 15, stl[4])
    c.rect(18, 13, 21, 16, ink[0])
    c.rect(19, 14, 20, 15, mid[3])

    # Battered olive-drab steel helmet dome on top (x=10..21, y=3..10)
    c.ellipse(15.5, 7.5, 5.8, 3.8, ink[0])
    c.ellipse(15.5, 7.2, 4.8, 2.8, mid[3])
    c.ellipse(14.5, 6.4, 3.0, 1.6, mid[5])
    c.hline(10, 21, 9, ink[0])
    c.hline(11, 20, 8, mid[4])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w03-frm-wel — 48x48px (3x3, Class A)
# 수동 펌프 우물가 — Stone-rimmed desert well with cast-iron hand pump and bucket.
# ---------------------------------------------------------------------------
def make_frm_wel() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stn = R["stone"]
    flg = R["flagstone"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    mid = R["midori"]
    cha = R["cha"]
    stl = R["steel"]
    gls = R["glass"]
    ert = R["earth"]

    # Ground contact shadow & damp dirt around well base
    c.ellipse(22, 38, 17.5, 6.2, ink[1])
    c.ellipse(37, 41, 6.0, 2.6, ink[1])

    # Circular mortared stone well curb wall (cx=21, x=6..36, y=22..40)
    for y in range(22, 40):
        for x in range(6, 37):
            nx = (x - 21.0) / 15.0
            bot_curve = 37.5 + 3.0 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if y <= bot_curve:
                if abs(nx) > 0.92 or y >= bot_curve - 0.9:
                    col = ink[0]
                else:
                    # Mortared cobble masonry courses
                    row = (y - 22) // 4
                    mortar = ((y - 22) % 4 == 0) or ((x + row * 3) % 6 == 0)
                    if mortar:
                        col = flg[0]
                    elif nx < -0.35:
                        col = stn[4]
                    elif nx < 0.35:
                        col = stn[3] if (x + row) % 2 == 0 else ert[3]
                    else:
                        col = stn[2]
                c.px(x, y, col)

    # Distinct 3/4 elliptical stone coping top ring (cx=21, cy=22, rx=15.8, ry=6.2)
    c.ellipse(21, 22, 15.8, 6.2, ink[0])
    c.ellipse(21, 22, 14.8, 5.2, stn[4])
    c.ellipse(20.5, 21.5, 13.5, 4.4, stn[5])
    # Radial mortar joints on top stone ring
    for rx_j, ry_j in ((8, 22), (34, 22), (14, 26), (27, 26), (15, 18), (27, 18)):
        c.px(rx_j, ry_j, flg[1])

    # Dark well shaft interior & half-timber plank deck bolted across top plane!
    c.ellipse(21, 22, 10.8, 3.6, ink[0])
    c.ellipse(21, 22.3, 9.8, 2.8, gls[0])
    c.hline(14, 19, 23, gls[2])  # deep water glint inside left half of well opening
    # Heavy wooden plank platform covering right/center half of well mouth (x=17..31, y=18..26)
    c.rect(17, 18, 30, 25, dwd[0])
    c.rect(18, 19, 29, 24, ced[4])
    c.hline(18, 29, 19, ced[5])
    c.vline(22, 19, 24, wod[2])
    c.vline(26, 19, 24, wod[2])

    # Vintage cast-iron pitcher HAND PUMP bolted onto wooden deck (x=20..36, y=5..22)
    # Flanged cast-iron pump base & barrel column (x=21..26, y=8..22)
    c.rect(20, 19, 27, 22, ink[0])
    c.hline(21, 26, 20, mid[4])
    c.rect(21, 7, 26, 20, ink[0])
    for y in range(8, 20):
        c.px(22, y, mid[5])
        c.px(23, y, mid[4])
        c.px(24, y, cha[4] if y in (13, 14) else mid[3])
        c.px(25, y, mid[1])
    # Top domed pump cap & plunger rod
    c.ellipse(23.5, 7, 3.2, 1.8, ink[0])
    c.ellipse(23.5, 7, 2.2, 1.0, mid[5])
    c.vline(23, 4, 7, stl[5])

    # Leftward cast-iron spout pouring clear water stream!
    c.rect(15, 12, 21, 15, ink[0])
    c.hline(16, 20, 13, mid[5])
    c.hline(16, 20, 14, cha[3])
    c.vline(16, 15, 22, gls[5])  # sparkling water trickle into well/bucket

    # Curved sweeping iron pump handle extending down-right (x=25..36, y=6..18)
    c.line(23, 5, 35, 14, ink[0])
    c.line(23, 6, 35, 15, cha[4])
    c.line(24, 5, 35, 13, mid[5])
    c.ellipse(35, 15, 1.8, 1.8, ink[0])
    c.px(35, 15, cha[5])

    # Galvanized steel water bucket resting on ground at front-right (x=32..42, y=31..43)
    c.polygon([(32, 32), (42, 32), (41, 42), (33, 42)], ink[0])
    for y in range(33, 42):
        c.px(33, y, stl[5])
        c.px(34, y, stl[6])
        c.hline(35, 39, y, stl[4])
        c.px(40, y, stl[2])
    # 3/4 elliptical bucket rim filled with bright clean water!
    c.ellipse(37, 32, 5.0, 2.0, ink[0])
    c.ellipse(37, 32, 4.0, 1.2, gls[4])
    c.hline(35, 38, 32, gls[6])
    # Wire bail handle resting over side
    c.line(32, 33, 36, 36, stl[5])
    c.line(42, 33, 37, 36, stl[4])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w03-frm-hay — 48x32px (3x2, Class C)
# 건초 더미·천막 창고 — Stacked dry golden hay bales lashed under a weathered tarp.
# ---------------------------------------------------------------------------
def make_frm_hay() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    mid = R["midori"]
    til = R["tile"]

    # Ground shadow & slatted wooden pallet base (x=3..44, y=25..29)
    c.rect(3, 27, 44, 30, ink[1])
    c.rect(4, 25, 43, 28, dwd[0])
    c.hline(5, 42, 26, ced[4])
    for gx in (11, 21, 31):
        c.rect(gx, 27, gx + 3, 28, ink[0])

    def draw_bale(x0: int, y0: int, w: int, h: int) -> None:
        # 3/4 rectangular golden hay bale: bright top plane (4px) + warm front face + twine cords
        c.rect(x0, y0, x0 + w, y0 + h, ink[0])
        # Top plane
        c.rect(x0 + 1, y0 + 1, x0 + w - 1, y0 + 4, yel[4])
        c.hline(x0 + 1, x0 + w - 1, y0 + 1, yel[5])
        for sx in range(x0 + 2, x0 + w - 1, 3):
            c.px(sx, y0 + 2, cha[6])
        # Front vertical face
        c.rect(x0 + 1, y0 + 5, x0 + w - 1, y0 + h - 1, cha[6])
        c.hline(x0 + 1, x0 + w - 1, y0 + 5, aka[6])
        for y in range(y0 + 6, y0 + h):
            for x in range(x0 + 1, x0 + w):
                if (x * 3 + y * 5) % 4 == 0:
                    c.px(x, y, cha[5])
                elif (x + y) % 5 == 0:
                    c.px(x, y, yel[4])
        # Two vertical baling-twine bindings around bale
        for tx in (x0 + 4, x0 + w - 4):
            c.vline(tx, y0 + 1, y0 + h - 1, wod[2])

    # Bottom tier: two wide golden hay bales side by side (y=15..26)
    draw_bale(5, 14, 18, 12)
    draw_bale(24, 14, 18, 12)
    # Upper tier: central hay bale stacked on top (y=7..18)
    draw_bale(14, 7, 19, 11)

    # Loose golden straw wisps poking out at corners
    for wx, wy in ((4, 24), (43, 23), (23, 25), (13, 15)):
        c.px(wx, wy, yel[4])
        c.px(wx, wy - 1, cha[7])

    # Weathered olive-drab canvas TARP with blue patch draped over top crown (x=6..41, y=4..17)
    # Folded back diagonally on front-left so golden bales remain clearly visible!
    c.polygon([(11, 4), (36, 4), (42, 13), (39, 17), (26, 14), (13, 15), (7, 11)], ink[0])
    for y in range(5, 17):
        for x in range(8, 42):
            if c.buf[y, x, 3] == 255 and tuple(c.buf[y, x, :3]) == ink[0][:3]:
                if (
                    c.buf[y - 1, x, 3] == 255
                    and c.buf[y + 1, x, 3] == 255
                    and c.buf[y, x - 1, 3] == 255
                    and c.buf[y, x + 1, 3] == 255
                ):
                    if 27 <= x <= 34 and 6 <= y <= 11:
                        # Stitched blue tarp patch
                        col = til[5] if y < 9 else til[3]
                    elif y <= 8:
                        col = mid[5] if (x + y) % 4 != 0 else mid[6]
                    elif y <= 12:
                        col = mid[4]
                    else:
                        col = mid[2]
                    c.px(x, y, col)

    # Taut tie-down ropes securing tarp corners down to pallet stakes
    c.line(8, 11, 4, 27, yel[3])
    c.line(26, 14, 23, 27, yel[3])
    c.line(39, 16, 43, 27, yel[3])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w03-frm-cop — 48x32px (3x2, Class B)
# 철망 닭장 우리 — Scrap-wood and chicken-wire coop box with tiny ramp.
# ---------------------------------------------------------------------------
def make_frm_cop() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    ibu = R["ibushi"]
    stl = R["steel"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]

    # Ground shadow
    c.rect(3, 26, 44, 29, ink[1])

    # Right half: Framed chicken-wire outdoor run enclosure (x=23..44, y=8..27)
    c.rect(23, 8, 44, 27, dwd[0])
    # Top 3/4 wire-mesh roof plane (y=9..13) + front wire-mesh wall (y=14..25)
    c.rect(24, 9, 43, 25, ink[1])
    # Straw bedding floor & tiny red feed dish visible inside wire run!
    c.rect(24, 22, 43, 25, cha[5])
    c.hline(25, 42, 23, yel[4])
    c.rect(35, 22, 39, 24, red[4])
    c.hline(36, 38, 22, red[5])
    # Criss-cross galvanized chicken-wire mesh pixels across top & front of run
    for y in range(9, 26):
        for x in range(24, 44):
            if (x + y) % 3 == 0:
                c.px(x, y, stl[5] if y < 14 else stl[4])
    # Wooden frame rails dividing top plane from front face of wire run
    c.hline(23, 44, 8, ced[5])
    c.hline(23, 44, 13, ced[4])
    c.hline(23, 44, 26, wod[3])
    c.vline(33, 13, 26, ced[3])
    c.vline(43, 8, 26, wod[3])

    # Left half: Raised wooden nesting hutch on timber stilts (x=3..24, y=4..28)
    for lx in (4, 21):
        c.rect(lx, 23, lx + 2, 28, dwd[0])
        c.vline(lx + 1, 24, 27, wod[3])

    # Sloped corrugated scrap-tin roof plane over hutch (x=2..25, y=4..12)
    c.polygon([(4, 4), (24, 4), (25, 12), (2, 12)], ink[0])
    for y in range(5, 12):
        for x in range(3, 25):
            if c.buf[y, x, 3] == 255:
                rib = x % 3
                col = ibu[6] if rib == 0 else (ibu[4] if rib == 1 else cha[4])
                c.px(x, y, col)
    c.hline(2, 25, 12, ink[0])

    # Wooden plank hutch body (x=4..23, y=13..24)
    c.rect(4, 13, 23, 24, dwd[0])
    c.rect(5, 14, 22, 23, flw[4])
    c.hline(5, 22, 17, wod[2])
    c.hline(5, 22, 20, wod[2])
    # Side egg-collection hatch door on left front with small latch
    c.frame(6, 15, 13, 22, wod[2])
    c.px(12, 18, stl[5])

    # Arched dark pop-hole doorway at right of hutch (x=16..21, y=16..23)
    c.rect(16, 16, 21, 23, dwd[0])
    c.rect(17, 17, 20, 23, ink[0])

    # Tiny cleated wooden chicken RAMP sloping from pop-hole down-right to ground (x=16..27, y=22..30)!
    c.polygon([(16, 22), (21, 22), (27, 29), (22, 29)], dwd[0])
    c.polygon([(17, 23), (20, 23), (26, 28), (23, 28)], ced[5])
    # Horizontal mini traction cleats across ramp
    c.hline(18, 21, 24, wod[3])
    c.hline(20, 23, 26, wod[3])
    c.hline(22, 25, 28, wod[3])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w03-frm-trnk — 32x32px (2x2, Class C)
# 종자 보관 철제 트렁크 — Sealed airtight metal seed vault trunk with latch locks.
# ---------------------------------------------------------------------------
def make_frm_trnk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    stl = R["steel"]
    mid = R["midori"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    wht = R["white"]
    grn = R["green"]
    gls = R["glass"]

    # Ground contact shadow
    c.rect(2, 26, 29, 29, ink[1])

    # Heavy airtight olive-steel seed vault chest (x=3..28, y=7..27)
    c.rect(3, 7, 28, 27, ink[0])

    # 1) Distinct 3/4 ribbed steel lid top plane (y=8..15)
    c.rect(4, 8, 27, 15, mid[4])
    c.hline(4, 27, 8, mid[6])
    c.vline(4, 8, 15, mid[5])
    # Stiffening ribs & stenciled white/green seed-sprout vault emblem on lid top!
    for rx in (8, 23):
        c.vline(rx, 9, 14, mid[5])
        c.vline(rx + 1, 9, 14, mid[3])
    c.rect(12, 9, 19, 14, wht[4])
    c.px(15, 12, grn[3])
    c.px(15, 11, grn[4])
    c.px(14, 10, grn[5])
    c.px(16, 10, grn[4])
    c.px(17, 11, grn[3])

    # Reinforced bolted steel corner caps on top lid
    for cx0, cy0 in ((4, 8), (25, 8), (4, 14), (25, 14)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 1, stl[5])

    # Black neoprene airtight compression gasket seam at y=16!
    c.hline(3, 28, 16, ink[0])
    c.hline(4, 27, 17, kur[2])

    # 2) Front vertical trunk wall (y=18..26)
    c.rect(4, 18, 27, 26, mid[2])
    c.hline(4, 27, 18, mid[3])
    c.hline(4, 27, 26, mid[1])
    # Reinforced lower steel corners
    c.rect(4, 24, 6, 26, stl[3])
    c.rect(25, 24, 27, 26, stl[2])

    # Twin heavy brass toggle draw-latches (x=8..10 & x=21..23, y=15..21)
    for lx in (8, 21):
        c.rect(lx, 15, lx + 2, 21, ink[0])
        c.vline(lx + 1, 16, 20, cha[6])
        c.px(lx + 1, 16, cha[7])

    # Central brass hasp & orange-gold padlock + blue silica desiccant sight glass
    c.rect(14, 17, 17, 23, ink[0])
    c.rect(15, 19, 16, 22, aka[6])
    c.px(15, 18, stl[5])
    c.px(16, 18, stl[5])
    c.px(12, 22, gls[5])  # moisture indicator window

    # Side recessed steel carry handles peeking at x=2 & x=29
    c.vline(2, 18, 22, stl[4])
    c.vline(29, 18, 22, stl[3])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w03-frm-sol — 48x32px (3x2, Class D, decal=True)
# 메마른 밭고랑 흙바닥 — Flat dry furrowed soil patch decal.
# ---------------------------------------------------------------------------
def make_frm_sol() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    soil = R["soil"]
    ert = R["earth"]
    ced = R["cedar"]
    stn = R["stone"]
    mos = R["moss"]
    mid = R["midori"]

    # Organic feathered tilled-earth plot footprint (ground-flush, NO rectangular border)
    for y in range(2, 30):
        for x in range(2, 46):
            dx = (x - 23.5) / 21.0
            dy = (y - 15.5) / 13.0
            wob = 0.09 * math.sin(x * 0.65 + y * 0.5) + 0.07 * math.cos(x * 0.35 - y * 0.85)
            dist = max(abs(dx) * 0.88, abs(dy) * 0.92) + 0.25 * (dx * dx + dy * dy) + wob
            if dist <= 0.96:
                if dist > 0.82:
                    col = ert[3] if (x + y) % 2 == 0 else ert[2]
                else:
                    # 4 horizontal plowed ridge-and-furrow soil waves across y=5..26
                    phase = (y - 5) % 5
                    if phase == 0:
                        col = ert[4] if (x * 3 + y) % 4 != 0 else ced[4]  # sun-baked ridge crown
                    elif phase == 1:
                        col = ert[2]
                    elif phase in (2, 3):
                        col = soil[1] if (x + y) % 3 == 0 else soil[2]     # damp furrow trench
                    else:
                        col = ert[1]
                c.px(x, y, col)

    # Small sun-baked dirt clods, pebbles, & tiny hardy desert sprouts along ridges
    for px_s, py_s in ((11, 10), (28, 15), (19, 25), (36, 20)):
        c.px(px_s, py_s, stn[4])
        c.px(px_s + 1, py_s, soil[2])
    for sx, sy in ((15, 6), (25, 11), (32, 16), (18, 21)):
        c.px(sx, sy, mos[4])
        c.px(sx + 1, sy, mid[4])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w03-frm-ghs", 4, 3, "Class A", make_frm_ghs),
    ("wl-w03-frm-pen", 4, 2, "Class B", make_frm_pen),
    ("wl-w03-frm-trg", 3, 2, "Class B", make_frm_trg),
    ("wl-w03-frm-pln", 3, 2, "Class C", make_frm_pln),
    ("wl-w03-frm-scr", 2, 3, "Class A", make_frm_scr),
    ("wl-w03-frm-wel", 3, 3, "Class A", make_frm_wel),
    ("wl-w03-frm-hay", 3, 2, "Class C", make_frm_hay),
    ("wl-w03-frm-cop", 3, 2, "Class B", make_frm_cop),
    ("wl-w03-frm-trnk", 2, 2, "Class C", make_frm_trnk),
    ("wl-w03-frm-sol", 3, 2, "Class D (decal)", make_frm_sol),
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
        "Wasteland Ruins wl03_desert_mutant_nomad - Batch wl03_b06 Wasteland Farm & Greenhouse (4x QA + 1x | wasteland-ruins.json)",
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

        short_id = item_id.replace("wl-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(161, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id}: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
