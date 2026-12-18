#!/usr/bin/env python3
"""
J05_B09 — Japanese Coastal & Kamakura Port Objects (j05_coast_kamakura_port)
Batch j05_b09: 폐어항·폭풍 뒤 해변·해안 미스터리 바리에이션 10종

Pure 1-Pass Carbon Medium (object-gen-v2) generator.
Strict rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv = 0)
- Binary alpha only: 0 or 255 (av = 0)
- Pure black #000000 = 0px
- Zero baked-in people
- True 3/4 top-down orthographic perspective per Form-Class A / C
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col[3] == 0:
                self.px[x, y] = TRANSPARENT
            else:
                rgb = (col[0], col[1], col[2])
                assert rgb != (0, 0, 0) and rgb in ALLOWED_RGB, f"Invalid color {col}"
                self.px[x, y] = (col[0], col[1], col[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if rx > 0 and ry > 0:
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                        self.set(x, y, col)

    def shadow_oval(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if rx > 0 and ry > 0:
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                            self.set(x, y, col)

    def shadow_rounded(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    self.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. jp-j05-abandoned-beachhut (64x48, 4x3, Class A)
# Atmospheric off-season winter Japanese beach shack (Umi no Ie) boarded up
# with nailed timber planks, tattered sun-bleached awning, and windblown sand
# ---------------------------------------------------------------------------
def gen_abandoned_beachhut() -> Image.Image:
    c = Canvas(64, 48)
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    st = R["steel"]
    kw = R["kawara"]
    br = R["brick"]
    rt = R["rooftile"]
    tl = R["tile"]
    cr = R["cream"]
    sr = R["straw"]
    pv = R["pavement"]
    kr = R["kuro"]
    rd = R["red"]
    ms = R["moss"]

    # Ground shadow (bottom-right offset)
    c.shadow_rounded(5, 42, 60, 46, pv[0])

    # --- 3/4 Sloped Corrugated Tin Roof Plane (y=2..15, 14px deep orthographic rectangle) ---
    # Strict vertical sides x=4..59 (NO trapezoid!)
    c.rect(4, 2, 59, 15, kw[2])
    c.hline(4, 59, 2, kw[1])
    c.vline(4, 2, 15, kw[1])
    c.vline(59, 2, 15, kw[0])

    # Corrugated vertical ribs across roof plane
    for x in range(5, 59):
        phase = (x - 5) % 4
        for y in range(3, 15):
            if phase == 0:
                col = kw[5] if y < 8 else kw[4]
            elif phase == 1:
                col = kw[4] if y < 9 else kw[3]
            elif phase == 2:
                col = kw[2]
            else:
                col = kw[1] if y > 10 else kw[2]
            c.set(x, y, col)

    # Mid-roof horizontal overlap seam (y=9)
    for x in range(5, 59):
        c.set(x, 9, kw[1] if (x % 2 == 0) else br[2])

    # Salt-rusted patches on corrugated tin sheets
    rust_patches = [
        (8, 4, 15, 8),
        (24, 9, 33, 14),
        (44, 3, 53, 8),
        (49, 10, 57, 14),
    ]
    for rx0, ry0, rx1, ry1 in rust_patches:
        for yy in range(ry0, ry1 + 1):
            for xx in range(rx0, rx1 + 1):
                if (xx + yy * 3) % 5 != 0:
                    col = rt[4] if ((xx - 5) % 4 in (0, 1) and yy < ry1) else br[3]
                    if (xx + yy) % 7 == 0:
                        col = br[2]
                    c.set(xx, yy, col)

    # Wooden storm battens & weighted stones holding roof down against winter gales
    for by in (5, 12):
        c.hline(6, 57, by, wd[3])
        c.hline(6, 57, by + 1, dw[2])
    for sx in (12, 28, 41, 52):
        # Grey coastal weight stones on battens
        c.rect(sx, 4, sx + 2, 6, st[4])
        c.set(sx, 4, st[5])
        c.set(sx + 2, 6, st[1])
        c.rect(sx - 1, 11, sx + 1, 13, st[4])
        c.set(sx - 1, 11, st[5])
        c.set(sx + 1, 13, st[1])

    # Crisp 1px front roof edge + dark eave shadow
    c.hline(4, 59, 15, st[5])
    for x in range(6, 58, 4):
        c.set(x, 15, br[4])
    c.hline(4, 59, 16, dw[0])

    # --- Main Shack Wall Body (x=6..57, y=17..42, strict vertical walls) ---
    c.rect(6, 17, 57, 42, dw[2])
    c.vline(6, 17, 42, dw[1])
    c.vline(57, 17, 42, dw[0])
    # Weathered vertical cedar board siding texture
    for x in range(7, 57):
        if x % 3 == 0:
            c.vline(x, 18, 41, dw[1])
        elif x % 3 == 1:
            c.vline(x, 18, 41, wd[2])
        else:
            c.vline(x, 18, 41, dw[3])
    # Salt-bleached & damp moss weathering near bottom planks
    for x in range(7, 57):
        if (x * 5) % 7 < 3:
            c.set(x, 39, ms[1])
            c.set(x, 40, ms[0])

    # Corner timber posts
    c.rect(6, 17, 8, 42, wd[2])
    c.vline(6, 17, 42, dw[1])
    c.vline(7, 18, 41, wd[3])
    c.rect(38, 17, 40, 42, wd[2])
    c.vline(39, 18, 41, wd[3])
    c.rect(55, 17, 57, 42, wd[1])
    c.vline(57, 17, 42, dw[0])

    # --- Tattered Sun-Bleached Striped Awning over Left Counter (x=5..40, y=17..23) ---
    for x in range(5, 41):
        stripe = ((x - 5) // 3) % 2 == 0
        # Jagged torn hem height varies with x
        torn_drop = 22
        if x in (13, 14, 26, 27, 28):
            torn_drop = 20  # ripped notch
        elif x in (15, 16, 35, 36, 37):
            torn_drop = 24  # hanging frayed flap
        for y in range(17, torn_drop + 1):
            if y == 17:
                col = tl[2] if stripe else cr[2]
            elif y < 20:
                col = tl[5] if stripe else cr[5]
            elif y == torn_drop:
                col = tl[2] if stripe else cr[2]
            else:
                col = tl[4] if stripe else cr[4]
            c.set(x, y, col)
        # Cast shadow of tattered awning onto wall below
        if torn_drop + 1 <= 26:
            c.set(x, torn_drop + 1, dw[0])

    # --- Shuttered Ramen / Drinks Counter Opening (x=9..37, y=22..35) ---
    c.rect(9, 23, 37, 34, dw[0])
    # Dark interior shutter boards behind nailed planks
    for y in range(24, 34, 2):
        c.hline(10, 36, y, dw[2])
        c.hline(10, 36, y + 1, dw[1])

    # Faded peeling summer menu signboard ("氷" / shaved ice banner remnant) on pillar/wall
    c.rect(31, 24, 36, 32, cr[4])
    c.rect(31, 24, 36, 25, tl[4])
    c.set(33, 27, rd[3])
    c.hline(32, 35, 28, tl[4])
    c.vline(33, 27, 30, tl[4])
    c.set(32, 30, tl[3])
    c.set(35, 30, tl[3])
    # Peeling torn corner
    c.set(36, 32, dw[1])

    # Weathered wooden service counter ledge (Class A sub-ledge: 3px top + 1px lip)
    c.rect(8, 34, 38, 36, wd[4])
    c.hline(8, 38, 34, cd[4])
    c.hline(8, 38, 36, wd[2])
    c.hline(8, 38, 37, dw[0])

    # Diagonal & horizontal raw pine boards nailed across the shuttered counter!
    # Board 1: horizontal upper bar
    c.rect(9, 25, 36, 27, cd[4])
    c.hline(9, 36, 25, cd[5])
    c.hline(9, 36, 27, wd[3])
    # Board 2: diagonal plank top-left to bottom-right
    for i in range(26):
        bx = 10 + i
        by = 23 + (i * 10) // 26
        c.set(bx, by, cd[5])
        c.set(bx, by + 1, cd[4])
        c.set(bx, by + 2, wd[3])
    # Board 3: opposing diagonal plank bottom-left to top-right
    for i in range(24):
        bx = 11 + i
        by = 32 - (i * 8) // 24
        c.set(bx, by, sr[4])
        c.set(bx, by + 1, cd[3])
    # Dark iron nail heads at board ends
    for nx, ny in [(10, 26), (35, 26), (11, 24), (34, 33), (12, 32), (33, 25)]:
        c.set(nx, ny, kr[0])

    # --- Boarded-Up Side Doorway (x=42..53, y=21..41) ---
    c.rect(42, 21, 53, 41, dw[0])
    c.rect(43, 22, 52, 41, dw[2])
    for vx in (45, 48, 51):
        c.vline(vx, 22, 40, dw[1])
    # Rusted padlock latch
    c.rect(44, 31, 45, 33, st[3])
    c.set(44, 32, br[3])
    # Two X-nailed raw timber planks barring the door
    c.rect(41, 25, 54, 27, cd[4])
    c.hline(41, 54, 25, cd[5])
    c.hline(41, 54, 27, wd[3])
    for i in range(13):
        bx = 41 + i
        by = 36 - (i * 5) // 12
        c.set(bx, by, cd[5])
        c.set(bx, by + 1, cd[3])
        c.set(bx, by + 2, wd[2])
    for nx, ny in [(42, 26), (53, 26), (42, 36), (53, 32)]:
        c.set(nx, ny, kr[0])

    # Stacked overturned plastic beer crate & driftwood leaning left (x=3..8, y=35..43)
    c.rect(3, 36, 8, 38, tl[3])
    c.hline(3, 8, 36, tl[4])
    c.rect(3, 39, 8, 43, tl[2])
    c.vline(5, 39, 42, tl[1])
    c.vline(7, 39, 42, tl[1])

    # --- Windblown Winter Beach Sand Drifts piled against base (y=39..45) ---
    sand_heights = [
        (4, 44, 45), (5, 43, 45), (6, 42, 45), (7, 42, 45), (8, 41, 45),
        (9, 40, 45), (10, 40, 45), (11, 39, 45), (12, 39, 46), (13, 39, 46),
        (14, 40, 46), (15, 40, 46), (16, 41, 46), (17, 41, 46), (18, 41, 45),
        (19, 42, 45), (20, 42, 45), (21, 42, 45), (22, 41, 45), (23, 41, 46),
        (24, 40, 46), (25, 40, 46), (26, 40, 46), (27, 41, 46), (28, 41, 45),
        (29, 42, 45), (30, 42, 45), (31, 42, 45), (32, 41, 45), (33, 41, 45),
        (34, 40, 45), (35, 40, 46), (36, 39, 46), (37, 39, 46), (38, 39, 46),
        (39, 40, 46), (40, 41, 45), (41, 42, 45), (51, 42, 45), (52, 41, 45),
        (53, 40, 46), (54, 40, 46), (55, 39, 46), (56, 39, 46), (57, 40, 46),
        (58, 41, 45), (59, 42, 45), (60, 43, 45),
    ]
    for sx, sy0, sy1 in sand_heights:
        for sy in range(sy0, sy1 + 1):
            if sy == sy0:
                col = cr[5] if sx % 3 != 0 else cr[6]
            elif sy == sy0 + 1:
                col = cr[4]
            elif sy == sy1:
                col = cr[2]
            else:
                col = cr[3] if (sx + sy) % 4 != 0 else sr[3]
            c.set(sx, sy, col)

    # Dry tangled seaweed bits & drift twigs on windblown sand
    for kx, ky in [(14, 44), (15, 44), (16, 45), (36, 44), (37, 43), (55, 44)]:
        c.set(kx, ky, ms[1])

    return c.img


# ---------------------------------------------------------------------------
# 2. jp-j05-rusted-pier-broken (64x32, 4x2, Class C)
# Melancholic storm-damaged broken coastal timber pier with missing rotten
# planks, leaning barnacled pilings, and swaying rope
# ---------------------------------------------------------------------------
def gen_rusted_pier_broken() -> Image.Image:
    c = Canvas(64, 32)
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    sn = R["stone"]
    cr = R["cream"]
    sr = R["straw"]
    gl = R["glass"]
    tl = R["teal"]
    cw = R["coolwhite"]
    ms = R["moss"]
    br = R["brick"]
    st = R["steel"]

    # --- Waterline puddle / coastal shallow water ripples around base pilings (y=23..30) ---
    # Opaque water cushion shadows under the pier & around detached pilings
    c.shadow_rounded(3, 23, 44, 29, gl[1])
    c.shadow_oval(49, 26, 5.5, 3.0, gl[2])
    c.shadow_oval(58, 25, 4.5, 2.5, gl[2])
    # Subtle water surface ripples (strictly opaque palette colors)
    for rx, ry, rw, col in [
        (5, 28, 7, gl[3]), (16, 29, 8, gl[3]), (29, 28, 9, gl[3]),
        (45, 28, 8, gl[4]), (55, 27, 6, gl[4]),
        (46, 26, 2, cw[4]), (52, 27, 2, gl[5]), (39, 27, 3, gl[4]),
    ]:
        c.hline(rx, rx + rw - 1, ry, col)

    # --- Rear Support Pilings (receded higher & darker for Class C 3/4 depth) ---
    for px_x in (7, 21, 35):
        c.rect(px_x, 18, px_x + 3, 25, dw[1])
        c.vline(px_x + 1, 18, 24, dw[2])
        # Barnacles & wet algae at waterline
        c.hline(px_x, px_x + 3, 23, ms[1])
        c.set(px_x + 1, 24, cr[3])
        c.set(px_x + 2, 24, sn[4])

    # --- Longitudinal Dark Stringer Joists beneath Deck Planks (x=2..43, y=8..18) ---
    # Exposed wherever rotten deck planks are missing!
    c.rect(2, 8, 41, 10, dw[2])
    c.hline(2, 41, 8, wd[2])
    c.rect(2, 15, 43, 17, dw[2])
    c.hline(2, 43, 15, wd[2])
    # Jagged snapped joist tips jutting right (x=42..45)
    c.hline(42, 44, 9, wd[3])
    c.hline(42, 43, 10, dw[1])
    c.hline(44, 46, 16, cd[3])
    c.hline(44, 45, 17, dw[1])

    # --- 3/4 Pier Deck Planks (boards spanning y=6..18 across joists) ---
    # Rear timber wheel-guard curb along intact left section (x=3..17, 21..31)
    c.hline(3, 17, 5, cd[4])
    c.hline(3, 17, 6, wd[2])
    c.hline(21, 31, 5, sn[4])
    c.hline(21, 31, 6, dw[2])

    # Some planks intact, some half-snapped, some completely missing!
    plank_specs = [
        (3, 6, 18, "full"),
        (6, 6, 18, "full"),
        (9, 6, 18, "full"),
        (12, 6, 14, "top_broken"),   # bottom snapped off
        (15, 6, 18, "full"),
        # x=18..20 MISSING plank gap showing joists & water!
        (21, 6, 18, "full"),
        (24, 9, 18, "bot_broken"),   # top half missing
        (27, 6, 18, "full"),
        (30, 6, 18, "rotten"),
        # x=33..35 MISSING wide storm gap!
        (36, 6, 17, "top_broken"),
        (39, 7, 18, "splintered"),
    ]
    for px0, py0, py1, state in plank_specs:
        for dx in range(2):
            x = px0 + dx
            for y in range(py0, py1 + 1):
                if state == "rotten" and y in (11, 12, 13):
                    continue
                if dx == 0:
                    col = wd[4] if (px0 % 6 == 3) else sn[3]
                    if y == py0:
                        col = cd[4] if (px0 % 6 == 3) else sn[4]
                else:
                    col = wd[3] if (px0 % 6 == 3) else sn[2]
                if y == py1:
                    col = dw[2]
                # Nail dots over the two longitudinal joists (y=9, y=16)
                if dx == 1 and y in (9, 16) and py0 < y < py1:
                    col = dw[1]
                # Green moss patches on damp wood
                if (x + y) % 13 == 0 and y > 13:
                    col = ms[2]
                c.set(x, y, col)
        # 1px dark plank seam on right edge
        for y in range(py0, py1 + 1):
            if state == "rotten" and y in (11, 12, 13):
                continue
            c.set(px0 + 2, y, dw[1])

    # --- Front Heavy Timber Fascia Beam (x=2..42, y=18..20) with Rusted Bolts ---
    c.rect(2, 18, 41, 20, wd[2])
    c.hline(2, 41, 18, wd[3])
    c.hline(2, 41, 20, dw[1])
    c.set(42, 19, cd[4])  # raw splintered break
    for bx in (5, 13, 22, 29, 38):
        c.set(bx, 19, st[2])
        c.set(bx, 20, br[3])  # rust drip under iron bolt

    # --- Front Mooring Pilings (lower & brighter than rear pilings for 3/4 depth) ---
    front_pilings = [
        (5, 14, 28, 0),    # intact left bollard piling rising above deck
        (19, 19, 28, 0),   # mid support piling under deck
        (34, 15, 28, 1),   # storm-leaning right-edge piling
    ]
    for fx, fy0, fy1, lean in front_pilings:
        for y in range(fy0, fy1 + 1):
            ox = (1 if (lean and y < 21) else 0)
            c.set(fx + ox, y, dw[1])
            c.set(fx + 1 + ox, y, wd[4])
            c.set(fx + 2 + ox, y, wd[3])
            c.set(fx + 3 + ox, y, dw[2])
        # Elliptical 3/4 cap on posts protruding above deck
        if fy0 < 18:
            ox = 1 if lean else 0
            c.hline(fx + ox, fx + 3 + ox, fy0, cd[5])
            c.hline(fx + ox, fx + 3 + ox, fy0 + 1, wd[4])
            c.set(fx + 1 + ox, fy0, cr[4])  # sun-bleached endgrain center
        # Waterline algae + crusty pale barnacles (y=24..27)
        c.hline(fx, fx + 3, 24, ms[1])
        c.set(fx + 1, 25, cr[4])
        c.set(fx + 2, 26, cr[5])
        c.set(fx, 26, sn[3])
        c.set(fx + 3, 25, cr[3])
        c.hline(fx, fx + 3, 28, gl[5])  # lapping foam ring

    # --- Detached Storm-Snapped Pilings in Open Water on Right (x=47..60) ---
    # Piling A (leaning right, jagged rotten top at y=11..26)
    for y in range(12, 27):
        ox = 1 if y < 17 else 0
        c.set(47 + ox, y, dw[1])
        c.set(48 + ox, y, wd[4])
        c.set(49 + ox, y, wd[3])
        c.set(50 + ox, y, dw[2])
    # Jagged broken splinter cap
    c.set(49, 10, cd[5])
    c.hline(48, 50, 11, cd[4])
    c.set(51, 11, wd[3])
    # Thick barnacle crust & seaweed collar
    c.hline(47, 50, 22, ms[2])
    c.hline(47, 50, 23, ms[1])
    for bx, by, bcol in [(47, 24, cr[4]), (48, 25, cr[5]), (49, 24, sn[4]), (50, 25, cr[3]), (48, 23, cr[4])]:
        c.set(bx, by, bcol)
    c.hline(46, 51, 26, cw[4])

    # Piling B (shorter submerged stump further out x=56..59, y=16..25)
    for y in range(17, 26):
        c.set(56, y, dw[1])
        c.set(57, y, sn[3])
        c.set(58, y, wd[2])
        c.set(59, y, dw[1])
    c.hline(56, 59, 16, cd[4])
    c.hline(57, 58, 15, cr[4])
    c.hline(56, 59, 22, ms[1])
    c.set(57, 23, cr[5])
    c.set(58, 24, cr[4])
    c.hline(55, 60, 25, gl[5])

    # Floating broken plank drifting between pilings (x=42..46, y=24..25)
    c.hline(42, 46, 24, wd[4])
    c.hline(41, 45, 25, dw[2])

    # --- Swaying Frayed Hemp Mooring Rope ---
    # Coiled around left piling (x=5..8, y=16..17), catenary curve to leaning piling (x=35, y=17),
    # and snapped end trailing into the water at x=41
    c.hline(5, 8, 16, sr[4])
    c.hline(5, 8, 17, sr[2])
    for x in range(9, 35):
        t = (x - 9) / 25.0
        sag = int(round(4.5 * math.sin(math.pi * t)))
        ry = 17 + sag
        c.set(x, ry, sr[4] if (x % 2 == 0) else sr[3])
        c.set(x, ry + 1, sr[1])
    c.hline(34, 38, 17, sr[4])
    # Snapped dangling rope tail on right
    for dy, rx in enumerate([39, 39, 40, 40, 41, 41]):
        c.set(rx, 18 + dy, sr[3] if dy < 4 else sr[2])

    return c.img


# ---------------------------------------------------------------------------
# 3. jp-j05-shipwreck-rib-wood (48x32, 3x2, Class C)
# Haunting weathered skeletal wooden ribs of an ancient wrecked coastal
# fishing hull half-submerged in sand and seaweeds
# ---------------------------------------------------------------------------
def gen_shipwreck_rib_wood() -> Image.Image:
    c = Canvas(48, 32)
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    sn = R["stone"]
    cr = R["cream"]
    er = R["earth"]
    sr = R["straw"]
    tl = R["tile"]
    ms = R["moss"]
    fl = R["foliage"]
    pv = R["pavement"]
    br = R["brick"]

    # Ground shadow on beach
    c.shadow_rounded(4, 23, 45, 29, pv[0])

    # --- Sculpted Beach Sand Mound Half-Burying the Wreck (y=19..29) ---
    for y in range(20, 30):
        x_start = 3 + abs(y - 25)
        x_end = 45 - abs(y - 25)
        for x in range(x_start, x_end + 1):
            wave = int(1.5 * math.sin(x * 0.35))
            if y < 22 + wave:
                col = cr[5]
            elif y < 25 + wave:
                col = cr[4] if (x + y) % 3 != 0 else cr[3]
            elif y < 28:
                col = cr[3] if (x % 4 != 0) else er[4]
            else:
                col = er[3]
            c.set(x, y, col)

    # --- Far/Back Row of Curved Hull Ribs (darker, receded y=4..19 for 3/4 hollow hull depth!) ---
    back_ribs = [11, 16, 21, 26, 31, 36]
    for idx, rx in enumerate(back_ribs):
        top_y = 5 + (idx % 2) + (1 if idx == 5 else 0)
        for y in range(top_y, 21):
            # Curve outward slightly at mid-hull then inward toward keel
            curve = int(round(2.2 * math.sin(((y - top_y) / 15.0) * math.pi)))
            cx = rx - curve
            c.set(cx, y, dw[1])
            c.set(cx + 1, y, dw[3] if y < 12 else dw[2])
        # Bleached broken rib tip
        c.set(rx, top_y, sn[3])

    # --- Heavy Half-Buried Keel Spine Timber & Broken Bow Post (x=4..43) ---
    # Curved bow stem post rising sharply on the left (x=4..10, y=5..22)
    for step in range(18):
        sy = 5 + step
        sx = 5 + (step * step) // 55
        c.set(sx - 1, sy, dw[1])
        c.set(sx, sy, cd[4] if step < 8 else wd[4])
        c.set(sx + 1, sy, wd[3])
        c.set(sx + 2, sy, dw[2])
    c.hline(4, 6, 4, cr[4])  # sun-bleached bow tip

    # Keel timber running down the spine (x=8..42, y=19..22)
    for x in range(8, 43):
        ky = 20 + (1 if 16 <= x <= 32 else 0)
        c.set(x, ky - 1, wd[3])
        c.set(x, ky, dw[3])
        c.set(x, ky + 1, dw[1])
        if x % 5 == 0:
            c.set(x, ky, br[3])  # rusted iron keel bolt

    # --- Clinging Broken Outer Strake Planks on Lower Bow & Mid-Hull ---
    # Upper fading blue-painted fishing boat gunwale remnant on left (x=6..19)
    for x in range(6, 20):
        py = 11 + (x - 6) // 4
        c.set(x, py, tl[5] if x % 3 != 0 else cd[4])
        c.set(x, py + 1, tl[3] if x % 4 != 0 else wd[3])
        c.set(x, py + 2, dw[1])
    # Lower weathered cedar hull strake planks (x=8..27)
    for x in range(8, 28):
        py = 16 + (x - 8) // 6
        if x in (23, 24):
            continue  # jagged gap
        c.set(x, py, cd[4] if (x % 5 != 0) else sn[4])
        c.set(x, py + 1, wd[3])
        c.set(x, py + 2, dw[2])

    # --- Near/Front Row of Curved Hull Ribs (brighter lit top/front edge, y=8..24) ---
    front_ribs = [13, 18, 23, 28, 33, 38]
    for idx, rx in enumerate(front_ribs):
        top_y = 8 + (1 if idx in (2, 5) else 0)
        bot_y = 24 if idx < 5 else 22
        for y in range(top_y, bot_y + 1):
            t = (y - top_y) / max(1, (bot_y - top_y))
            # Bulge outward toward viewer (down-right curve)
            curve = int(round(2.5 * math.sin(t * math.pi)))
            cx = rx + curve
            c.set(cx - 1, y, dw[1])
            c.set(cx, y, cd[5] if y < top_y + 4 else wd[4])
            c.set(cx + 1, y, wd[3] if y < top_y + 6 else dw[2])
        # Crisp 3/4 weathered end-grain cap on each rib tip
        c.set(rx, top_y - 1, cr[4])
        c.set(rx + 1, top_y - 1, cd[4])

    # --- Wind-Drifted Sand Overlaps burying lower keel & rib bases ---
    for sx, sy0, sy1 in [
        (11, 23, 26), (12, 22, 26), (13, 23, 27), (14, 23, 27),
        (22, 23, 27), (23, 22, 27), (24, 22, 27), (25, 23, 27),
        (32, 23, 26), (33, 22, 26), (34, 23, 26),
    ]:
        for sy in range(sy0, sy1 + 1):
            c.set(sx, sy, cr[5] if sy == sy0 else cr[4])

    # --- Draped Dark Seaweed / Tangled Kelp & Tiny Shells ---
    # Kelp draped over rib #3 (x=23..26, y=10..18)
    for ky, kx in [(10, 23), (11, 24), (12, 24), (13, 25), (14, 25), (15, 24), (16, 25)]:
        c.set(kx, ky, fl[2] if ky < 13 else fl[1])
        c.set(kx + 1, ky + 1, ms[1])
    # Tangled kelp mass at right stern sand (x=34..42, y=22..26)
    for kx, ky, kcol in [
        (35, 23, ms[2]), (36, 23, fl[1]), (37, 24, ms[1]), (38, 24, fl[0]),
        (39, 25, ms[2]), (40, 24, ms[1]), (41, 25, fl[1]), (17, 25, ms[1]), (18, 26, fl[1]),
    ]:
        c.set(kx, ky, kcol)
    # Tiny white seashells on sand
    for sx, sy in [(9, 25), (20, 27), (30, 26), (42, 23)]:
        c.set(sx, sy, cr[6])

    return c.img


# ---------------------------------------------------------------------------
# 4. jp-j05-drift-glass-buoys (48x32, 3x2, Class C)
# Post-typhoon beachcombing pile: cracked orange ship buoy, netted green glass
# float, weathered timber crate, and tangled kelp
# ---------------------------------------------------------------------------
def gen_drift_glass_buoys() -> Image.Image:
    c = Canvas(48, 32)
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    cr = R["cream"]
    sr = R["straw"]
    og = R["orange"]
    rd = R["red"]
    tl = R["teal"]
    gr = R["green"]
    cw = R["coolwhite"]
    wh = R["white"]
    ms = R["moss"]
    fl = R["foliage"]
    pv = R["pavement"]
    kr = R["kuro"]
    br = R["brick"]
    er = R["earth"]

    # Ground shadow & sandy beach bed cushion
    c.shadow_rounded(4, 22, 45, 29, pv[0])
    for y in range(22, 29):
        for x in range(5 + abs(y - 25), 44 - abs(y - 25)):
            c.set(x, y, cr[4] if y < 25 else (cr[3] if (x + y) % 3 != 0 else er[4]))

    # --- 1. Weathered Timber Cargo Crate in Back-Right (x=20..43, y=4..22, 3/4 Box) ---
    # 6px 3/4 open/slatted crate top plane (y=4..9)
    c.rect(20, 4, 43, 9, cd[3])
    c.hline(20, 43, 4, cd[5])
    c.hline(20, 43, 9, cd[4])
    c.vline(20, 4, 9, wd[3])
    c.vline(43, 4, 9, dw[2])
    # Dark open crate interior hollow (x=22..41, y=5..8) holding coiled hemp rope & dried kelp
    c.rect(22, 5, 41, 8, dw[0])
    c.hline(22, 41, 5, dw[2])
    # Coiled rope nested inside crate
    c.hline(24, 31, 6, sr[3])
    c.hline(25, 32, 7, sr[4])
    c.hline(24, 30, 8, sr[2])
    c.hline(35, 39, 7, tl[3])  # small blue float bit inside

    # Crate front vertical slatted face (x=20..43, y=10..22)
    c.rect(20, 10, 43, 22, wd[2])
    # Corner vertical posts
    c.rect(20, 10, 22, 22, cd[3])
    c.vline(20, 10, 22, dw[1])
    c.rect(41, 10, 43, 22, wd[3])
    c.vline(43, 10, 22, dw[0])
    # 3 horizontal front slats with dark gaps
    for sy in (11, 15, 19):
        c.rect(23, sy, 40, sy + 2, cd[4] if sy == 11 else wd[4])
        c.hline(23, 40, sy, cd[5] if sy == 11 else cd[4])
        if sy < 19:
            c.hline(23, 40, sy + 3, dw[0])
    # Faded dark stenciled port markings on middle slat
    for mx in (25, 27, 28, 36, 38):
        c.set(mx, 16, kr[1])
    # Rusted iron corner brackets
    for by in (10, 21):
        c.hline(20, 22, by, br[2])
        c.hline(41, 43, by, br[2])

    # --- 2. Tangled Post-Storm Kelp & Bleached Driftwood Branch ---
    # Bleached driftwood stick jutting left-to-center (x=3..18, y=22..25)
    c.hline(4, 14, 24, cr[5])
    c.hline(3, 15, 25, sr[3])
    c.set(6, 23, cr[5])
    # Ribbons of wet dark olive-green kombu kelp weaving across base
    kelp_pts = [
        (16, 24), (17, 25), (18, 25), (19, 24), (20, 24), (21, 25), (22, 26),
        (23, 26), (24, 25), (37, 23), (38, 24), (39, 24), (40, 25), (41, 25),
        (42, 26), (43, 25), (18, 22), (19, 23), (20, 23),
    ]
    for kx, ky in kelp_pts:
        c.set(kx, ky, fl[1] if (kx + ky) % 2 == 0 else ms[2])
        if ky + 1 < 29:
            c.set(kx, ky + 1, fl[0])

    # --- 3. Cracked Large Orange Ship Fender Buoy on Left (x=6..20, y=9..24) ---
    # Molded orange/vinyl top lug ring with transparent eyelet hole (x=11..15, y=7..11)
    c.rect(11, 8, 15, 10, rd[2])
    c.hline(12, 14, 7, og[4])
    c.vline(11, 8, 10, og[3])
    c.vline(15, 8, 10, rd[1])
    c.set(13, 8, TRANSPARENT)  # true eyelet hole!
    c.hline(11, 15, 10, rd[2])

    # Spherical/plump buoy body (cx=13, cy=17, rx=7, ry=6.5)
    cx_b, cy_b, rx_b, ry_b = 13.0, 17.0, 7.0, 6.5
    for y in range(10, 25):
        for x in range(6, 21):
            d = ((x - cx_b) / rx_b) ** 2 + ((y - cy_b) / ry_b) ** 2
            if d <= 1.0:
                if d > 0.78:
                    col = og[0] if (x > cx_b or y > cy_b) else rd[1]
                else:
                    # Top-left sunlight shading
                    ld = math.hypot(x - 10.5, y - 13.5)
                    if ld < 2.3:
                        col = og[5]
                    elif ld < 4.5:
                        col = og[4]
                    elif ld < 6.8:
                        col = og[3]
                    elif ld < 9.0:
                        col = rd[3]
                    else:
                        col = og[1]
                c.set(x, y, col)

    # Molded equatorial seam band & salt scuff marks
    c.hline(7, 19, 17, rd[2])
    c.hline(8, 13, 16, og[4])
    # Jagged storm crack splitting the lower-right side of the orange buoy!
    crack_px = [(14, 16), (15, 17), (15, 18), (16, 19), (17, 20), (16, 21), (18, 19)]
    for kx, ky in crack_px:
        c.set(kx, ky, dw[0])
    c.set(14, 17, og[5])  # bright fractured plastic lip edge
    c.set(15, 19, og[4])

    # --- 4. Vintage Netted Green Glass Fishing Float (Ukidama) in Front-Right (x=25..37, y=14..26) ---
    cx_g, cy_g, r_g = 31.0, 20.0, 6.0
    for y in range(14, 27):
        for x in range(25, 38):
            d = ((x - cx_g) / r_g) ** 2 + ((y - cy_g) / r_g) ** 2
            if d <= 1.0:
                if d > 0.76:
                    col = tl[0]
                else:
                    ld = math.hypot(x - 29.0, y - 17.5)
                    if ld < 1.8:
                        col = wh[6]  # crisp glass specular gleam
                    elif ld < 3.2:
                        col = cw[5]
                    elif ld < 5.0:
                        col = tl[4]
                    elif ld < 6.8:
                        col = tl[3]
                    else:
                        # Subtle internal glass caustic glow at bottom-right
                        col = gr[3] if (32 <= x <= 34 and 22 <= y <= 23) else tl[1]
                c.set(x, y, col)

    # Woven diamond hemp rope netting wrapping the glass sphere!
    for y in range(15, 26):
        for x in range(26, 37):
            d = ((x - cx_g) / r_g) ** 2 + ((y - cy_g) / r_g) ** 2
            if d <= 0.88:
                if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                    # Leave top-left bright glass gleam clean
                    if not (28 <= x <= 29 and 17 <= y <= 18):
                        rcol = sr[4] if (x < 32 and y < 21) else sr[2]
                        c.set(x, y, rcol)
    # Top braided hemp rope handle loop on glass float
    c.hline(29, 33, 14, sr[3])
    c.set(29, 13, sr[4])
    c.set(30, 12, sr[4])
    c.set(31, 12, sr[3])
    c.set(32, 13, sr[2])
    c.set(30, 14, sr[4])

    return c.img


# ---------------------------------------------------------------------------
# 5. jp-j05-fog-bell-tower (32x48, 2x3, Class C)
# Eerie salt-corroded dark steel coastal fog-bell tripod frame supporting a
# verdigris bronze maritime warning bell
# ---------------------------------------------------------------------------
def gen_fog_bell_tower() -> Image.Image:
    c = Canvas(32, 48)
    st = R["steel"]
    kr = R["kuro"]
    cn = R["concrete"]
    sn = R["stone"]
    br = R["brick"]
    rt = R["rooftile"]
    tl = R["teal"]
    md = R["midori"]
    yl = R["yellow"]
    sr = R["straw"]
    pv = R["pavement"]
    ms = R["moss"]
    rd = R["red"]

    # Ground shadow
    c.shadow_rounded(4, 41, 28, 46, pv[0])

    # --- Concrete Coastal Pedestal Foundation (x=3..28, y=35..44) ---
    # 3/4 Top slab (y=35..39, 5px deep)
    c.rect(3, 35, 28, 39, cn[4])
    c.hline(4, 27, 35, cn[5])
    c.hline(3, 28, 39, cn[5])
    c.vline(3, 35, 39, cn[3])
    c.vline(28, 35, 39, cn[2])
    # Front concrete riser face (y=40..44)
    c.rect(3, 40, 28, 44, cn[2])
    c.hline(3, 28, 40, cn[1])
    c.hline(3, 28, 44, cn[0])
    # Rust runoff streaks & coastal moss on concrete pad
    for rx in (5, 6, 25, 26):
        c.set(rx, 39, br[3])
        c.set(rx, 40, br[2])
        c.set(rx, 41, br[2])
    for mx, my in [(10, 43), (11, 43), (19, 43), (20, 42), (21, 43)]:
        c.set(mx, my, ms[2])

    # --- Rear Center Tripod Steel Leg (receded & darker: x=15..16, y=8..36) ---
    for y in range(8, 37):
        c.set(15, y, kr[2])
        c.set(16, y, kr[1])
        if y % 5 == 0:
            c.set(15, y, br[2])
    # Rear anchor plate on concrete top
    c.rect(14, 35, 17, 36, kr[1])

    # --- Horizontal & X-Braced Angle-Iron Struts (behind & connecting legs) ---
    # Upper crown brace bar (y=11..12)
    c.hline(9, 22, 12, kr[2])
    c.hline(9, 22, 11, st[3])
    # Lower horizontal ring struts (y=30..31)
    c.hline(6, 25, 30, st[2])
    c.hline(6, 25, 31, kr[1])
    # Thin diagonal tension rods in lower bay (y=31..37)
    c.line(7, 31, 24, 37, kr[2])
    c.line(24, 31, 7, 37, kr[2])

    # --- Front Left & Front Right Salt-Corroded Steel Tripod Legs (y=7..39) ---
    # Drawn with wider stance so the flared verdigris bronze bell hangs cleanly inside!
    for step in range(33):
        y = 7 + step
        lx = int(round(9.5 - (step * 5.0) / 32.0))
        rx = int(round(21.5 + (step * 5.0) / 32.0))

        # Left leg (2.5px riveted steel angle-iron channel with salt rust)
        c.set(lx, y, kr[1])
        c.set(lx + 1, y, st[4] if step % 4 != 0 else rt[4])
        c.set(lx + 2, y, st[2] if step % 3 != 0 else br[3])
        if step % 5 == 2:
            c.set(lx + 1, y, st[5])  # rivet head

        # Right leg
        c.set(rx - 1, y, st[3] if step % 5 != 0 else rt[3])
        c.set(rx, y, st[2] if step % 3 != 0 else br[2])
        c.set(rx + 1, y, kr[0])
        if step % 5 == 2:
            c.set(rx - 1, y, st[4])

    # Front leg bolted steel footplates on concrete pad (y=38..39)
    c.rect(4, 38, 7, 39, st[2])
    c.set(5, 38, st[4])
    c.set(6, 38, br[3])
    c.rect(24, 38, 27, 39, st[2])
    c.set(25, 38, st[4])
    c.set(26, 38, br[3])

    # --- Suspended Verdigris Bronze Maritime Warning Bell (x=10..21, y=13..26) ---
    # Heavy iron yoke & shackle (x=14..17, y=12..14)
    c.rect(14, 12, 17, 14, kr[2])
    c.set(15, 13, br[3])

    # Bell dome & waist (y=14..21) + unmistakably flared sound-bow rim (y=22..24)
    bell_rows = [
        (14, 13, 18),
        (15, 12, 19),
        (16, 12, 19),
        (17, 12, 19),
        (18, 12, 19),
        (19, 11, 20),
        (20, 11, 20),
        (21, 11, 20),
        (22, 10, 21),
        (23, 9, 22),
    ]
    for by, bx0, bx1 in bell_rows:
        w = bx1 - bx0 + 1
        for x in range(bx0, bx1 + 1):
            rel = (x - bx0) / max(1, w - 1)
            if x == bx0 or x == bx1:
                col = tl[1] if x == bx0 else tl[0]
            elif rel < 0.32:
                # Sunlit verdigris sea-green & warm antique bronze highlight
                col = tl[4] if (by + x) % 3 != 0 else yl[3]
                if by in (15, 16, 22) and rel < 0.26:
                    col = tl[5]
            elif rel < 0.64:
                # Patinated mid-bronze & verdigris mottling
                col = md[4] if (by * 2 + x) % 3 == 0 else sr[3]
                if by == 18:
                    col = yl[3]  # cast bronze inscription band
            else:
                col = md[2] if (by + x) % 2 == 0 else tl[1]
            c.set(x, by, col)

    # Elliptical 3/4 dark hollow underside mouth of bell + hanging bronze clapper ball!
    c.hline(9, 22, 23, tl[4])   # bright flared sound-bow lip
    c.set(9, 23, tl[2])
    c.set(22, 23, tl[0])
    c.hline(10, 21, 24, kr[0])  # dark hollow bell mouth
    c.hline(11, 20, 25, kr[0])
    # Glowing brass clapper ball & striker chain hanging down center!
    c.rect(15, 24, 16, 26, yl[4])
    c.set(16, 26, yl[2])
    # External pull chain draped over to right leg
    for cx_p, cy_p in [(16, 27), (17, 28), (19, 28), (21, 27), (22, 26)]:
        c.set(cx_p, cy_p, st[4])

    # --- Top Conical Weather Hood & Beacon Finial (x=9..22, y=2..8) ---
    c.hline(15, 16, 2, rd[3])
    c.hline(15, 16, 3, rd[2])  # corroded red marine finial tip
    hood_rows = [
        (4, 13, 18),
        (5, 12, 19),
        (6, 10, 21),
        (7, 9, 22),
    ]
    for hy, hx0, hx1 in hood_rows:
        for x in range(hx0, hx1 + 1):
            if x == hx0:
                col = st[4]
            elif x < 15:
                col = st[3] if (x + hy) % 3 != 0 else rt[4]
            elif x < 19:
                col = st[2] if (x + hy) % 2 == 0 else br[3]
            else:
                col = kr[1]
            c.set(x, hy, col)
    c.hline(10, 21, 8, kr[0])  # hood underside rim shadow

    return c.img


# ---------------------------------------------------------------------------
# 6. jp-j05-sea-cave-shrine (48x48, 3x3, Class A)
# Mystical Japanese coastal legend sea-cave shrine tucked inside dark wet rock
# arch with tiny vermilion torii, rope, and warm candle
# ---------------------------------------------------------------------------
def gen_sea_cave_shrine() -> Image.Image:
    c = Canvas(48, 48)
    kr = R["kuro"]
    ap = R["asphalt"]
    kw = R["kawara"]
    ik = R["ink"]
    gl = R["glass"]
    tl = R["teal"]
    cw = R["coolwhite"]
    wh = R["white"]
    rd = R["red"]
    ak = R["aka"]
    sr = R["straw"]
    yl = R["yellow"]
    og = R["orange"]
    ms = R["moss"]
    fl = R["foliage"]
    wd = R["wood"]
    dw = R["darkwood"]
    cr = R["cream"]

    # --- Shallow Tidal Sea Pool at Cave Threshold (x=4..43, y=38..46) ---
    c.shadow_rounded(3, 39, 44, 46, gl[0])
    for y in range(39, 46):
        for x in range(5 + abs(y - 42), 43 - abs(y - 42)):
            if y == 45 or x in (5 + abs(y - 42), 42 - abs(y - 42)):
                col = gl[2]
            elif y < 42:
                col = gl[1]
            else:
                col = tl[2] if (x + y) % 3 != 0 else gl[3]
            c.set(x, y, col)

    # --- Massive Craggy Volcanic Sea-Cave Rock Arch (x=2..45, y=2..43) ---
    # Sculpted outer rock silhouette + deep cavern hollow (cx=23.5, cy=28, rx=13, ry=14)
    for y in range(2, 44):
        # Craggy organic outer rock profile
        margin = 2
        if y < 6:
            margin = 6 + (5 - y) * 2
        elif y < 10:
            margin = 4 + (9 - y) // 2
        elif y > 40:
            margin = 3 + (y - 40)
        x0 = margin + ((y * 3) % 2)
        x1 = 47 - margin - ((y * 5) % 2)
        for x in range(x0, x1 + 1):
            # Check if inside cave arch mouth
            in_cave = False
            if y >= 15:
                dx = (x - 23.5) / 13.0
                dy = (y - 29.0) / 14.5
                if y >= 28 and abs(x - 23.5) <= 12.5:
                    in_cave = True
                elif dx * dx + dy * dy <= 1.0:
                    in_cave = True

            if in_cave:
                # Deep wet cavern interior wall
                if y < 21:
                    col = ik[0]
                elif abs(x - 23.5) > 10.0:
                    col = kr[1]
                else:
                    col = ik[0] if (x + y) % 5 != 0 else gl[0]
                c.set(x, y, col)
            else:
                # 3/4 Top rocky ridge plane (y=2..13) vs vertical craggy rock pillars (y=14..43)
                if y <= 13:
                    # Lit 3/4 horizontal top rock terraces!
                    ridge = int(2 * math.sin(x * 0.3))
                    if y < 6 + ridge:
                        col = kw[4] if (x + y) % 3 != 0 else kw[5]
                    elif y < 10 + ridge:
                        col = kw[3] if (x * 2 + y) % 4 != 0 else ap[4]
                    else:
                        col = kr[3]
                else:
                    # Vertical wet basalt rock columns framing the cave
                    is_left_lit = (x < 11) or (24 < x < 38 and (x - 31) < 3)
                    facet = (x // 3 + y // 4) % 3
                    if x in (x0, x1) or y == 43:
                        col = kr[0]
                    elif is_left_lit and facet == 0:
                        col = kw[3] if y < 32 else kr[3]
                    elif facet == 1:
                        col = kr[2]
                    else:
                        col = kr[1]
                    # Wet sea-spray glint streaks on dark rock
                    if (x * 7 + y * 3) % 23 == 0 and 16 <= y <= 37:
                        col = kw[5]
                c.set(x, y, col)

    # Craggy strata fissures & 3/4 rock step highlights on the cave arch
    c.hline(9, 38, 12, kw[4])
    c.hline(11, 36, 13, kr[1])
    c.hline(12, 35, 14, kr[0])
    for fx, fy in [(6, 19), (7, 20), (8, 20), (39, 22), (40, 23), (41, 23), (5, 31), (6, 32), (40, 33), (41, 34)]:
        c.set(fx, fy, kr[0])
        c.set(fx, fy + 1, kw[3])

    # Coastal moss & hardy cliff grass tufts on the 3/4 top rock ridge
    moss_clusters = [
        (10, 4, 15, 6), (27, 3, 34, 6), (36, 7, 40, 9), (6, 9, 10, 11),
    ]
    for mx0, my0, mx1, my1 in moss_clusters:
        for yy in range(my0, my1 + 1):
            for xx in range(mx0, mx1 + 1):
                if (xx + yy) % 4 != 0:
                    c.set(xx, yy, ms[3] if yy == my0 else (fl[2] if (xx % 2 == 0) else ms[2]))

    # Barnacles & white surf foam clinging to lower rock pillars (y=37..43)
    for bx, by in [(5, 39), (6, 40), (8, 41), (9, 40), (38, 40), (39, 41), (41, 39), (42, 40)]:
        c.set(bx, by, cr[4] if (bx % 2 == 0) else cr[5])
    c.hline(6, 11, 42, cw[4])
    c.hline(36, 41, 42, cw[4])

    # --- Wet Stone Altar Ledge Inside the Cavern (x=12..35, y=34..39, Class A 4px top + 2px front) ---
    c.rect(12, 34, 35, 37, ap[3])
    c.hline(13, 34, 34, kw[3])
    c.rect(12, 38, 35, 39, kr[1])
    c.hline(13, 34, 40, gl[4])  # water lapping against altar step

    # --- Miniature Dragon-God Wooden Hokora Shrine Box in Back (x=19..27, y=19..34) ---
    # 3/4 Pitched dark cedar roof (y=19..24)
    c.hline(21, 25, 19, cd_top := R["cedar"][4])
    c.rect(19, 20, 27, 23, wd[2])
    c.hline(18, 28, 23, wd[3])
    c.hline(18, 28, 24, dw[0])
    # Hokora wooden body & golden brass sanctuary doors
    c.rect(20, 25, 26, 33, dw[2])
    c.rect(22, 27, 24, 31, yl[2])
    c.set(22, 28, yl[4])
    c.set(24, 28, yl[3])

    # --- Vivid Miniature Vermilion Torii Gate Inside Cave (x=14..32, y=22..37) ---
    # Kasagi curved top lintel (x=13..33, y=22..23)
    c.hline(13, 33, 22, ak[6])
    c.set(13, 21, ak[6])
    c.set(33, 21, ak[6])
    c.hline(14, 32, 23, rd[3])
    c.hline(14, 32, 24, kr[1])  # dark cap trim shadow
    #貫 Nuki lower crossbeam (y=26)
    c.hline(15, 31, 26, rd[4])
    c.hline(15, 31, 27, rd[2])
    # Center tablet (Gaku)
    c.rect(22, 23, 24, 26, kr[1])
    c.set(23, 24, yl[4])
    # Left & Right vermilion pillars (x=16..17 and x=29..30, y=24..37)
    for px0 in (16, 29):
        c.vline(px0, 24, 36, rd[4])
        c.vline(px0 + 1, 24, 36, rd[2])
        # Black stone pillar shoes (nemaki)
        c.rect(px0, 35, px0 + 1, 37, kr[1])

    # --- Sacred Shimenawa Straw Rope & White Zig-Zag Shide Across Cave Brow (y=15..20) ---
    for x in range(11, 37):
        sag = 1 if 16 <= x <= 31 else 0
        ry = 15 + sag
        c.set(x, ry, sr[4] if x % 2 == 0 else sr[3])
        c.set(x, ry + 1, sr[2])
    # 4 crisp white shide paper lightning streamers
    for sx in (15, 20, 26, 31):
        c.set(sx, 17, wh[6])
        c.set(sx - 1, 18, wh[5])
        c.set(sx, 18, wh[6])
        c.set(sx, 19, wh[5])
        c.set(sx + 1, 20, wh[4])

    # --- Glowing Warm Offerings Candle & Golden Reflection on Right Ledge (x=32..35, y=30..36) ---
    # Small ceramic dish + cream wax candle
    c.hline(32, 35, 36, cw[3])
    c.rect(33, 33, 34, 35, cr[5])
    # Bright flickering flame + warm halo accents on nearby wet rock & water!
    c.set(33, 30, yl[4])
    c.set(33, 31, yl[5])
    c.set(34, 31, og[4])
    c.set(33, 32, og[5])
    # Warm golden candlelight glints on right torii leg, wet cave wall, and tidal water below
    c.set(30, 31, og[4])
    c.set(30, 32, og[3])
    c.set(36, 32, og[2])
    c.set(36, 33, og[3])
    c.hline(32, 35, 37, og[3])
    c.hline(32, 34, 41, yl[4])
    c.hline(31, 35, 43, og[3])
    # Turquoise water sparkles on left side of cave pool
    c.hline(14, 18, 42, cw[5])
    c.hline(20, 25, 44, gl[5])

    return c.img


# ---------------------------------------------------------------------------
# 7. jp-j05-flooded-busstop (32x48, 2x3, Class C)
# Dreamy anime-style Spirited-Away seaside bus-stop sign standing right in
# ankle-deep clear blue tidal water with ripples
# ---------------------------------------------------------------------------
def gen_flooded_busstop() -> Image.Image:
    c = Canvas(32, 48)
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    tl_r = R["tile"]
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    br = R["brick"]

    # --- Crystal-Clear Ankle-Deep Tidal Sea Water Cushion (x=2..29, y=32..46) ---
    cx_w, cy_w, rx_w, ry_w = 15.5, 39.5, 13.5, 6.5
    for y in range(32, 47):
        for x in range(2, 30):
            d = ((x - cx_w) / rx_w) ** 2 + ((y - cy_w) / ry_w) ** 2
            if d <= 1.0:
                if d > 0.82:
                    col = gl[3]
                elif y < 37:
                    col = gl[4] if (x + y) % 3 != 0 else tl[3]
                else:
                    col = gl[3] if (x + y) % 4 != 0 else bl[3]
                c.set(x, y, col)

    # Submerged coastal road curbstone visible through clear shallow water (x=5..26, y=41..44)
    c.rect(6, 41, 25, 42, tl_r[4])
    c.rect(6, 43, 25, 44, tl_r[2])
    # Refracted faded yellow curb hazard dashes underwater
    for wx in range(7, 24, 4):
        c.hline(wx, wx + 1, 42, tl[4])

    # Submerged cylindrical concrete bus-stop drum weight (x=11..20, y=35..40)
    # Top half slightly emerging/awash at water surface, lower half refracted blue-grey!
    c.ellipse(15.5, 36.0, 4.5, 1.8, cw[3])
    c.hline(12, 19, 35, cw[4])
    c.rect(11, 37, 20, 39, tl_r[3])
    c.vline(11, 37, 39, tl_r[2])
    c.vline(20, 37, 39, tl_r[1])
    c.hline(12, 19, 40, tl_r[1])
    # Small rust stain on concrete drum
    c.set(15, 36, br[4])
    c.set(16, 37, tl_r[2])

    # Concentric elliptical 3/4 water ripples & sunlit sparkles around drum & pole!
    for angle_deg in range(0, 360, 12):
        rad = math.radians(angle_deg)
        # Inner ripple ring around drum
        rx1 = int(round(15.5 + 6.5 * math.cos(rad)))
        ry1 = int(round(37.5 + 2.8 * math.sin(rad)))
        if (angle_deg // 12) % 3 != 1:
            c.set(rx1, ry1, cw[5] if ry1 >= 37 else gl[6])
        # Outer gentle ripple ring
        rx2 = int(round(15.5 + 10.8 * math.cos(rad)))
        ry2 = int(round(39.2 + 4.6 * math.sin(rad)))
        if (angle_deg // 12) % 4 in (0, 1):
            c.set(rx2, ry2, gl[6])

    # Mirror reflection hint of the red/white sign disk shimmering softly in front water
    c.hline(14, 17, 43, rd[3])
    c.hline(13, 18, 44, cw[4])
    c.set(8, 36, wh[6])
    c.set(23, 38, wh[6])

    # --- Slender Salt-Weathered Steel Sign Pole (x=15..16, y=18..36) ---
    for y in range(18, 37):
        c.set(15, y, st[5] if y % 5 != 0 else br[4])
        c.set(16, y, st[2] if y % 4 != 0 else br[3])
    # Pole base collar
    c.rect(14, 35, 17, 36, st[3])

    # --- Mid-Pole Rectangular Metal Timetable Plate (x=11..20, y=21..30) ---
    # Thin Class C sheet sign: 1px top bezel + crisp face + 1px dark frame
    c.rect(11, 21, 20, 30, st[1])
    c.hline(11, 20, 21, st[4])
    c.rect(12, 22, 19, 29, wh[5])
    # Blue header bar & tiny pixel schedule table cells
    c.hline(12, 19, 22, bl[3])
    c.hline(12, 19, 23, bl[4])
    for ty in (25, 27, 28):
        for tx in (13, 15, 17, 18):
            c.set(tx, ty, bl[2] if tx < 17 else rd[3])
    # Subtle salt-rust drip from top-right screw
    c.set(19, 24, br[4])
    c.set(19, 25, br[5])

    # --- Iconic Retro Circular Japanese Bus-Stop Disk Sign (x=8..23, y=3..18) ---
    cx_s, cy_s, r_s = 15.5, 10.5, 7.5
    # 1px 3/4 back steel flange rim shifted 1px up-right for crisp physical thickness
    for y in range(2, 19):
        for x in range(8, 25):
            if ((x - 16.2) / 7.5) ** 2 + ((y - 10.0) / 7.5) ** 2 <= 1.0:
                c.set(x, y, st[2] if y < 10 else kr[1])

    # Front painted enamel circular face
    for y in range(3, 19):
        for x in range(8, 24):
            d = ((x - cx_s) / 7.3) ** 2 + ((y - cy_s) / 7.3) ** 2
            if d <= 1.0:
                if d > 0.78:
                    col = st[4] if (x < 16 and y < 11) else st[1]
                else:
                    # Retro 3-band Japanese coastal bus emblem:
                    # Upper sky-blue crescent (y<=7), wide white middle (y=8..13) with red center stripe,
                    # lower deep ocean-blue crescent (y>=14)
                    if y <= 7:
                        col = bl[4] if x < 17 else bl[3]
                    elif y in (10, 11):
                        col = rd[3] if x < 18 else rd[2]
                    elif y <= 13:
                        col = wh[6] if x < 17 else cw[4]
                    else:
                        col = bl[3] if x < 17 else bl[2]
                c.set(x, y, col)

    # Tiny crisp pixel bus icon / kanji glyphs on the circular disk
    # Upper white route dot & miniature glyph strokes
    c.hline(14, 17, 6, wh[6])
    c.hline(13, 18, 9, kr[1])
    c.hline(11, 12, 10, wh[6])
    c.hline(14, 17, 10, wh[6])
    c.hline(19, 20, 10, wh[6])
    c.hline(13, 18, 15, yl[4])
    # Tiny weathered rust nick on upper-left rim
    c.set(11, 4, br[3])
    c.set(12, 4, br[4])

    return c.img


# ---------------------------------------------------------------------------
# 8. jp-j05-submerged-rail (64x32, 4x2, Class A)
# Iconic anime-inspired weathered steel boat-launch/train rails descending
# smoothly into sparkling turquoise shallow sea water
# ---------------------------------------------------------------------------
def gen_submerged_rail() -> Image.Image:
    c = Canvas(64, 32)
    cn = R["concrete"]
    sn = R["stone"]
    st = R["steel"]
    kr = R["kuro"]
    wd = R["wood"]
    dw = R["darkwood"]
    br = R["brick"]
    gl = R["glass"]
    tl = R["teal"]
    tl_r = R["tile"]
    bl = R["blue"]
    nv = R["navy"]
    cw = R["coolwhite"]
    wh = R["white"]
    ms = R["moss"]
    yl = R["yellow"]
    pv = R["pavement"]

    # Ground shadow under left dry stone slipway embankment
    c.shadow_rounded(2, 23, 30, 29, pv[0])

    # --- 1. Base Slipway Ramp + Shallow Sparkling Sea Water (x=2..62, y=4..28) ---
    # Left dry stone/concrete slipway top plane (x=2..26, y=5..22, 18px 3/4 surface!)
    for y in range(5, 23):
        for x in range(2, 29):
            # Gentle diagonal shoreline around x = 25 + (y - 12)//3
            shore_x = 25 + (y - 13) // 4
            if x <= shore_x:
                # Dry-to-damp coastal concrete & gravel ballast
                if y == 5:
                    col = cn[5]
                elif x > shore_x - 3:
                    col = cn[2]  # dark wet stone band kissed by tide
                else:
                    col = cn[3] if ((x * 3 + y * 5) % 7 != 0) else sn[4]
                    if (x + y) % 11 == 0:
                        col = cn[4]
                c.set(x, y, col)
    # Left vertical edge & 5px 3/4 front seawall curb face (x=2..28, y=23..27)
    c.vline(2, 5, 26, cn[1])
    for x in range(2, 28):
        c.set(x, 22, cn[4] if x < 23 else cn[2])
        for y in range(23, 28):
            col = cn[2] if y < 25 else cn[1]
            if y == 26 and (x % 3 == 0):
                col = ms[2]  # damp green algae along seawall foot
            if y == 27:
                col = cn[0]
            c.set(x, y, col)

    # Right shallow turquoise & cerulean ocean water (x=23..62, y=5..28)
    for y in range(5, 29):
        shore_x = 25 + (y - 13) // 4
        for x in range(shore_x + 1, 63):
            # Rounded right outer silhouette of water patch
            if x >= 60 and (y <= 6 or y >= 27):
                continue
            if x == 62 and (y <= 8 or y >= 25):
                continue
            depth = x - shore_x
            if depth <= 2:
                # Lapping white surf foam & shallow aqua edge
                col = cw[5] if ((x + y) % 3 != 0) else gl[6]
            elif depth <= 9:
                col = tl[4] if ((x + y * 2) % 4 != 0) else gl[5]
            elif depth <= 20:
                col = gl[4] if ((x + y) % 3 != 0) else tl[3]
            elif depth <= 30:
                col = gl[3] if ((x * 2 + y) % 4 != 0) else bl[3]
            else:
                col = bl[2] if ((x + y) % 3 != 0) else gl[2]
            c.set(x, y, col)
    # Front 3/4 water cross-section edge on bottom of submerged side (x=27..61, y=27..28)
    for x in range(27, 61):
        c.set(x, 27, gl[2] if x < 46 else bl[1])
        if x < 59:
            c.set(x, 28, gl[1])

    # --- 2. Eight Heavy Cross-Tie Sleepers Descending Left-to-Right ---
    # Dry weathered timber on left -> wet dark timber at shore -> refracted teal-blue underwater!
    sleeper_xs = [6, 13, 20, 27, 34, 41, 48, 55]
    for idx, sx in enumerate(sleeper_xs):
        # Slight 1px downward step toward the right to convey smooth downward slope into the sea!
        drop = idx // 3
        sy0 = 6 + drop
        sy1 = 20 + drop
        for dx in range(3):
            x = sx + dx
            for y in range(sy0, sy1 + 1):
                if idx <= 1:
                    # Dry salt-bleached timber sleeper
                    col = wd[4] if dx == 0 else (wd[3] if dx == 1 else dw[2])
                    if y == sy0:
                        col = R["cedar"][4]
                elif idx == 2:
                    # Damp dark tide-washed sleeper
                    col = dw[3] if dx == 0 else dw[1]
                    if y in (12, 13):
                        col = ms[1]
                elif idx == 3:
                    # Half-submerged under surf foam
                    col = tl_r[2] if (y + x) % 2 == 0 else dw[2]
                elif idx <= 5:
                    # Clearly visible underwater in shallow turquoise
                    col = tl[2] if dx < 2 else tl[1]
                else:
                    # Fading softly into deeper cerulean water
                    col = gl[2] if dx < 2 else bl[1]
                c.set(x, y, col)

    # --- 3. Twin Parallel Steel Rails Descending into the Sea ---
    # Upper rail (base y=8..10) & Lower rail (base y=17..19), sloping +2px down-right
    for rail_base in (8, 17):
        for x in range(3, 61):
            drop = (x - 3) // 21
            ry = rail_base + drop
            shore_x = 25 + (ry - 13) // 4
            if x <= shore_x - 2:
                # Dry weathered steel I-beam rail: bright top flange + rusted web + dark shadow
                top_c = st[5] if x % 5 != 0 else st[4]
                mid_c = br[3] if x % 3 != 0 else st[2]
                bot_c = kr[1]
            elif x <= shore_x + 2:
                # Wet gleaming rail entering surf
                top_c = cw[5]
                mid_c = tl_r[2]
                bot_c = gl[1]
            elif x <= 44:
                # Submerged rail refracted crisp aqua-slate under clear water
                top_c = gl[5] if x % 4 != 0 else cw[4]
                mid_c = tl_r[3]
                bot_c = tl[1]
            else:
                # Deep submerged rail fading into blue sea
                top_c = gl[4] if x < 54 else bl[3]
                mid_c = tl_r[2] if x < 54 else nv[2]
                bot_c = bl[1]

            c.set(x, ry, top_c)
            c.set(x, ry + 1, mid_c)
            c.set(x, ry + 2, bot_c)

            # Rail tie-plate spikes at sleepers
            if (x - 7) % 7 == 0 and x < 50:
                c.set(x, ry - 1, br[2] if x < 24 else tl_r[2])

    # --- 4. Sparkling Lapping Surf & Sunlit Sea Glints Over Submerged Rails ---
    # Re-overlay delicate surf foam & horizontal pixel sparkles ON TOP of submerged rails
    # so the rails truly read as UNDER the crystal-clear water surface!
    foam_pixels = [
        (25, 7), (26, 8), (26, 9), (27, 13), (26, 14), (27, 18), (28, 19), (27, 21),
    ]
    for fx, fy in foam_pixels:
        c.set(fx, fy, cw[5])
    sparkles = [
        (31, 7, wh[6]), (32, 7, cw[5]),
        (37, 14, wh[6]), (38, 14, gl[6]), (39, 14, cw[5]),
        (43, 10, wh[6]), (44, 10, cw[5]),
        (35, 22, cw[5]), (36, 22, gl[6]),
        (49, 16, cw[5]), (50, 16, wh[6]), (51, 16, gl[5]),
        (54, 9, gl[6]), (55, 9, cw[5]),
        (46, 23, gl[6]), (56, 21, gl[5]),
    ]
    for sx, sy, scol in sparkles:
        c.set(sx, sy, scol)

    # Small rusted yellow/black railway slipway marker post on dry upper-left curb (x=3..5, y=2..7)
    c.rect(4, 2, 5, 7, kr[1])
    c.hline(4, 5, 2, yl[4])
    c.hline(4, 5, 4, yl[4])
    c.hline(4, 5, 6, yl[3])

    return c.img


# ---------------------------------------------------------------------------
# 9. jp-j05-rusted-container-pt (64x48, 4x3, Class A)
# Weathered salt-rusted corrugated teal steel shipping container sitting at
# harbor edge used for fishermen's storage
# ---------------------------------------------------------------------------
def gen_rusted_container_pt() -> Image.Image:
    c = Canvas(64, 48)
    tl = R["teal"]
    gl = R["glass"]
    st = R["steel"]
    kr = R["kuro"]
    br = R["brick"]
    rt = R["rooftile"]
    ch = R["cha"]
    cn = R["concrete"]
    cw = R["coolwhite"]
    pv = R["pavement"]
    og = R["orange"]
    sr = R["straw"]
    bl = R["blue"]
    yl = R["yellow"]

    # Ground shadow (bottom-right offset)
    c.shadow_rounded(4, 41, 60, 46, pv[0])

    # Concrete harbor sleeper blocks supporting the container corners & center (y=41..44)
    for bx0, bx1 in [(5, 13), (27, 35), (49, 57)]:
        c.rect(bx0, 41, bx1, 42, cn[4])
        c.rect(bx0, 43, bx1, 44, cn[2])
        c.hline(bx0, bx1, 44, cn[0])

    # --- Class A Strict Orthographic 3/4 Container Roof Plane (x=4..58, y=4..15, 12px deep!) ---
    # Zero trapezoid, zero isometric side face!
    c.rect(4, 4, 58, 15, tl[3])
    # Top steel perimeter rails
    c.hline(4, 58, 4, tl[2])
    c.hline(5, 57, 5, tl[4])
    c.vline(4, 4, 15, tl[2])
    c.vline(58, 4, 15, tl[0])

    # Pressed roof corrugation panels (x=7..55, y=6..14)
    for x in range(7, 56):
        rib = (x - 7) % 3
        for y in range(6, 15):
            if rib == 0:
                col = tl[4] if y < 11 else tl[3]
            elif rib == 1:
                col = gl[4] if y < 9 else tl[3]
            else:
                col = tl[2]
            c.set(x, y, col)

    # Pooled salt-water rust patches & flaking primer on container roof
    roof_rust = [
        (10, 7, 18, 11),
        (27, 5, 36, 9),
        (41, 10, 51, 14),
    ]
    for rx0, ry0, rx1, ry1 in roof_rust:
        for yy in range(ry0, ry1 + 1):
            for xx in range(rx0, rx1 + 1):
                if (xx * 3 + yy) % 5 != 0:
                    col = rt[4] if ((xx - 7) % 3 == 0) else br[3]
                    if xx in (rx0, rx1) or yy in (ry0, ry1):
                        col = ch[3]
                    c.set(xx, yy, col)

    # ISO steel corner twist-lock castings at all 4 roof corners
    for cx0, cy0 in [(4, 4), (56, 4), (4, 14), (56, 14)]:
        c.rect(cx0, cy0, cx0 + 2, cy0 + 1, st[4])
        c.set(cx0 + 1, cy0, kr[1])  # twist-lock hole

    # Fishermen's folded blue tarp & spare orange float resting on left roof (x=13..23, y=8..13)
    c.rect(13, 9, 21, 12, bl[3])
    c.hline(13, 21, 9, bl[4])
    c.hline(13, 21, 12, bl[1])
    # Small orange buoy tied on tarp
    c.rect(20, 10, 23, 12, og[4])
    c.set(20, 10, og[5])
    c.set(23, 12, og[2])

    # Crisp 1px front roof beam + 1px eave shadow (y=16..17)
    c.hline(4, 58, 16, gl[5])
    for rx in range(28, 35):
        c.set(rx, 16, rt[4])
    c.hline(4, 58, 17, tl[0])

    # --- Container Front Vertical Face (x=4..58, y=18..41, 24px tall) ---
    # Heavy corner posts & bottom sill rail
    c.rect(4, 18, 6, 41, tl[2])
    c.vline(4, 18, 41, tl[1])
    c.vline(5, 18, 40, tl[3])
    c.rect(56, 18, 58, 41, tl[1])
    c.vline(58, 18, 41, tl[0])

    # Left section (x=7..38): deep vertical corrugated steel ribs
    for x in range(7, 39):
        rib = (x - 7) % 4
        for y in range(18, 40):
            if rib == 0:
                col = tl[4] if y < 28 else tl[3]
            elif rib == 1:
                col = gl[3]
            elif rib == 2:
                col = tl[2]
            else:
                col = tl[1] if y < 32 else tl[0]
            c.set(x, y, col)

    # Faded white stenciled shipping ID code & hazard diamond on corrugated wall
    # Stencil box (x=10..21, y=21..26)
    for sx in (10, 12, 13, 15, 17, 18, 20):
        c.set(sx, 21, cw[4])
        c.set(sx, 22, cw[3])
    for sx in (10, 11, 14, 15, 17, 19, 20):
        c.set(sx, 24, cw[3])
    # Small faded yellow-orange weight placard (x=25..28, y=22..25)
    c.rect(25, 22, 28, 25, yl[3])
    c.rect(26, 23, 27, 24, kr[2])

    # Right section (x=39..55, y=18..40): Retrofitted double cargo storage doors with locking bars!
    c.vline(39, 18, 40, kr[1])
    c.rect(40, 18, 55, 40, tl[2])
    c.vline(47, 18, 40, kr[1])  # center door seam with dark rubber gasket
    c.vline(48, 18, 40, tl[3])
    # Horizontal panel recesses on doors
    for py in (20, 27, 34):
        c.hline(41, 46, py, tl[3])
        c.hline(41, 46, py + 3, tl[1])
        c.hline(49, 54, py, tl[3])
        c.hline(49, 54, py + 3, tl[1])
    # Twin vertical galvanized steel locking rods, cam keepers & latch handles!
    for lx in (44, 51):
        c.vline(lx, 18, 40, st[4])
        c.set(lx, 18, st[5])
        c.set(lx, 40, st[5])
        # Latch handle at y=30
        c.hline(lx, lx + 2, 30, st[5])
        c.set(lx + 1, 31, kr[1])
    # Brass padlock on center door hasp
    c.rect(46, 30, 48, 32, yl[3])
    c.set(47, 31, yl[4])

    # Heavy salt-rust corrosion along bottom sill rail (y=38..41) and weld seams!
    c.hline(4, 58, 40, br[2])
    c.hline(4, 58, 41, ch[1])
    rust_streaks = [
        (7, 36, 15, 40), (19, 34, 25, 40), (31, 37, 38, 40),
        (41, 37, 46, 40), (52, 35, 56, 40), (16, 18, 17, 24), (35, 18, 36, 26),
    ]
    for rx0, ry0, rx1, ry1 in rust_streaks:
        for yy in range(ry0, ry1 + 1):
            for xx in range(rx0, rx1 + 1):
                if (xx + yy * 2) % 3 != 0:
                    c.set(xx, yy, br[3] if yy < 39 else ch[2])
                elif yy == ry0:
                    c.set(xx, yy, rt[4])

    # ISO bottom corner castings
    c.rect(4, 39, 6, 41, br[2])
    c.set(5, 40, kr[0])
    c.rect(56, 39, 58, 41, br[2])
    c.set(57, 40, kr[0])

    # Coiled fishermen's hemp rope & wooden net needle/crate propped at front-left base (x=8..16, y=39..45)
    c.ellipse(12.0, 43.0, 3.8, 2.0, sr[3])
    c.hline(10, 14, 42, sr[4])
    c.hline(10, 14, 44, sr[2])
    c.hline(11, 13, 43, ch[1])

    return c.img


# ---------------------------------------------------------------------------
# 10. jp-j05-storm-sandbags (48x32, 3x2, Class C)
# Stacked beige typhoon-defense sandbag barrier braced along a coastal walkway
# beside a snapping yellow storm warning cone
# ---------------------------------------------------------------------------
def gen_storm_sandbags() -> Image.Image:
    c = Canvas(48, 32)
    cr = R["cream"]
    sr = R["straw"]
    er = R["earth"]
    sl = R["soil"]
    wd = R["wood"]
    dw = R["darkwood"]
    bl = R["blue"]
    yl = R["yellow"]
    og = R["orange"]
    kr = R["kuro"]
    pv = R["pavement"]
    gl = R["glass"]
    cw = R["coolwhite"]

    # Ground shadow & storm rain puddle glint on coastal walkway
    c.shadow_rounded(2, 23, 45, 29, pv[0])
    # Small wet storm puddle in front-right (x=28..37, y=27..29)
    c.hline(29, 36, 28, gl[3])
    c.hline(30, 34, 29, gl[4])
    c.set(32, 28, cw[4])

    def draw_sandbag(x0: int, y0: int, w: int, h: int, damp: bool = False, tied_right: bool = True) -> None:
        """Draw a plump 3/4 woven burlap sandbag with 3px lit top plane & rounded front belly."""
        x1 = x0 + w - 1
        y1 = y0 + h - 1
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                # Rounded pillow corners
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                if x == x0 or x == x1 or y == y1:
                    col = sl[1] if damp else er[0]
                elif y == y0:
                    col = cr[3] if damp else cr[4]
                elif y <= y0 + 2:
                    # Plump 3/4 top surface of sandbag
                    if damp:
                        col = sr[3] if (x + y) % 3 != 0 else cr[3]
                    else:
                        col = cr[5] if (x + y) % 3 != 0 else sr[4]
                elif y == y0 + 3:
                    # Front shoulder highlight / seam stitch
                    col = sr[2] if damp else cr[4]
                else:
                    # Shaded front burlap belly
                    col = sl[2] if damp else (sr[2] if (x + y) % 2 == 0 else er[2])
                c.set(x, y, col)
        # Tied cinch-neck ear on one end
        tx = x1 + 1 if tied_right else x0 - 1
        c.set(tx, y0 + 2, sr[2] if damp else sr[3])
        c.set(tx, y0 + 3, sl[1] if damp else er[1])

    # --- Blue Waterproof Tarpaulin Folded Under & Behind Sandbag Wall (x=4..33, y=13..26) ---
    c.rect(4, 15, 33, 26, bl[2])
    c.hline(3, 34, 26, bl[3])
    c.hline(4, 12, 27, bl[4])
    c.set(7, 27, cw[4])  # tarp grommet ring

    # --- 3-Tier Staggered Typhoon Sandbag Barrier (x=3..34, y=9..26) ---
    # Bottom course (3 damp salt-sprayed sandbags, y=20..26)
    draw_sandbag(3, 20, 10, 7, damp=True, tied_right=False)
    draw_sandbag(13, 20, 10, 7, damp=True, tied_right=True)
    draw_sandbag(23, 20, 10, 7, damp=True, tied_right=True)

    # Middle course (3 staggered sandbags, y=15..21)
    draw_sandbag(5, 15, 10, 7, damp=False, tied_right=False)
    draw_sandbag(15, 15, 10, 7, damp=False, tied_right=True)
    draw_sandbag(24, 15, 9, 7, damp=True, tied_right=True)

    # Blue tarp flap tucked between middle and top courses (x=11..22, y=14..16)
    c.hline(12, 21, 15, bl[4])
    c.hline(13, 20, 16, bl[3])

    # Top course (2 plump dry sandbags crowning the barrier, y=10..16)
    draw_sandbag(7, 10, 11, 7, damp=False, tied_right=False)
    draw_sandbag(18, 10, 11, 7, damp=False, tied_right=True)

    # Diagonal wooden storm-bracing stakes driven in front of sandbags (x=10..12 & x=25..27)
    for bx in (10, 25):
        for step in range(9):
            sy = 19 + step
            sx = bx + step // 3
            c.set(sx, sy, wd[4])
            c.set(sx + 1, sy, dw[2])
        c.set(bx, 18, cd_cap := R["cedar"][5])

    # --- Snapping Yellow Storm Warning Cone & Gale Pennant Flag on Right (x=35..46, y=3..27) ---
    # Heavy black octagonal rubber cone weight base (x=35..43, y=24..27)
    c.rect(35, 25, 43, 27, kr[1])
    c.hline(36, 42, 24, kr[3])
    c.hline(35, 43, 27, kr[0])

    # Tapered yellow-and-black hazard pylon cone (x=36..42, y=15..25)
    cone_rows = [
        (15, 38, 40, yl),
        (16, 38, 40, yl),
        (17, 38, 40, kr),
        (18, 37, 41, kr),
        (19, 37, 41, yl),
        (20, 37, 41, yl),
        (21, 36, 42, kr),
        (22, 36, 42, kr),
        (23, 36, 42, yl),
        (24, 36, 42, yl),
    ]
    for cy, cx0, cx1, ramp in cone_rows:
        for x in range(cx0, cx1 + 1):
            if ramp is yl:
                col = yl[5] if x == cx0 else (yl[4] if x < cx1 else yl[2])
            else:
                col = kr[3] if x == cx0 else (kr[2] if x < cx1 else kr[1])
            c.set(x, cy, col)

    # Fiberglass flag rod rising out of cone top, bending slightly right in the gale (y=3..15)
    for y in range(3, 16):
        fx = 39 + (1 if y < 7 else 0)
        c.set(fx, y, cw[4] if y % 2 == 0 else st_col) if False else None
        c.set(fx, y, R["steel"][4] if y > 6 else R["steel"][5])

    # Snapping Bright Yellow-Orange Storm Warning Pennant Flag whipping right (x=40..46, y=4..11)
    for dx in range(1, 8):
        x = 39 + dx
        wave = 1 if dx in (3, 4) else (2 if dx >= 6 else 0)
        half_h = max(1, 4 - dx // 2)
        y_top = 4 + wave + (dx // 4)
        y_bot = y_top + half_h * 2 - 1
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = yl[5]
            elif y == y_bot or dx == 7:
                col = og[3]
            else:
                col = yl[4] if dx < 5 else og[4]
            c.set(x, y, col)
    # Bold dark warning exclamation / wave stripe inside flag
    c.vline(41, 5, 7, kr[1])
    c.set(41, 9, kr[1])
    c.set(43, 7, rd_col := R["red"][3])
    c.set(44, 8, rd_col)

    return c.img


# ---------------------------------------------------------------------------
# Manifest & 4x Contact Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("jp-j05-abandoned-beachhut", 4, 3, "A", "Boarded-up winter beachhut & torn awning", gen_abandoned_beachhut),
    ("jp-j05-rusted-pier-broken", 4, 2, "C", "Broken timber pier, pilings & swaying rope", gen_rusted_pier_broken),
    ("jp-j05-shipwreck-rib-wood", 3, 2, "C", "Skeletal wooden shipwreck ribs in sand & kelp", gen_shipwreck_rib_wood),
    ("jp-j05-drift-glass-buoys", 3, 2, "C", "Cracked orange buoy, netted glass float & crate", gen_drift_glass_buoys),
    ("jp-j05-fog-bell-tower", 2, 3, "C", "Corroded steel tripod & verdigris bronze fog bell", gen_fog_bell_tower),
    ("jp-j05-sea-cave-shrine", 3, 3, "A", "Sea-cave rock arch with miniature torii & candle", gen_sea_cave_shrine),
    ("jp-j05-flooded-busstop", 2, 3, "C", "Spirited-Away seaside bus-stop in rippling water", gen_flooded_busstop),
    ("jp-j05-submerged-rail", 4, 2, "A", "Steel slipway rails descending into turquoise sea", gen_submerged_rail),
    ("jp-j05-rusted-container-pt", 4, 3, "A", "Salt-rusted corrugated teal harbor container", gen_rusted_container_pt),
    ("jp-j05-storm-sandbags", 3, 2, "C", "Typhoon sandbag barrier & gale warning cone", gen_storm_sandbags),
]


def draw_checker(draw: ImageDraw.ImageDraw, x0: int, y0: int, w: int, h: int, cell: int = 8) -> None:
    c1 = (36, 40, 52, 255)
    c2 = (44, 49, 64, 255)
    for yy in range(0, h, cell):
        for xx in range(0, w, cell):
            col = c1 if ((xx // cell + yy // cell) % 2 == 0) else c2
            draw.rectangle([x0 + xx, y0 + yy, x0 + min(w, xx + cell) - 1, y0 + min(h, yy + cell) - 1], fill=col)


def build_preview(rendered: list[tuple[str, int, int, str, str, Image.Image]]) -> None:
    cols = 2
    rows = 5
    card_w = 430
    card_h = 340
    pad = 16
    header_h = 44
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (20, 23, 31, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J05_B09 - Abandoned Port, Post-Storm Beach & Coastal Mystery | 4x + 1x | fable-city.json",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, tw, th, fcls, desc, img) in enumerate(rendered):
        r = idx // cols
        c_idx = idx % cols
        cx = pad + c_idx * (card_w + pad)
        cy = header_h + pad + r * (card_h + pad)

        draw.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1], fill=(27, 31, 41, 255), outline=(62, 70, 88, 255))
        draw.text((cx + 12, cy + 10), f"{idx + 1}. {item_id}", fill=(246, 204, 124, 255), font=font)
        draw.text(
            (cx + 12, cy + 26),
            f"{img.width}x{img.height} ({tw}x{th}, Class {fcls}) {desc}",
            fill=(180, 188, 204, 255),
            font=font,
        )

        # 1x thumbnail in top-right corner
        thumb_pad = 6
        tx = cx + card_w - img.width - thumb_pad * 2 - 12
        ty = cy + 10
        draw_checker(draw, tx, ty, img.width + thumb_pad * 2, img.height + thumb_pad * 2, cell=4)
        draw.rectangle(
            [tx, ty, tx + img.width + thumb_pad * 2 - 1, ty + img.height + thumb_pad * 2 - 1],
            outline=(82, 92, 114, 255),
        )
        sheet.alpha_composite(img, (tx + thumb_pad, ty + thumb_pad))
        draw.text((tx, ty + img.height + thumb_pad * 2 + 3), "1x", fill=(148, 156, 174, 255), font=font)

        # 4x nearest-neighbor centerpiece
        up = img.resize((img.width * 4, img.height * 4), resample=Image.Resampling.NEAREST)
        ux = cx + (card_w - up.width) // 2
        uy = cy + 58 + (card_h - 70 - up.height) // 2
        draw_checker(draw, ux, uy, up.width, up.height, cell=8)
        sheet.alpha_composite(up, (ux, uy))
        draw.rectangle([ux - 1, uy - 1, ux + up.width, uy + up.height], outline=(78, 88, 110, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, str, Image.Image]] = []
    for item_id, tw, th, fcls, desc, fn in ITEMS:
        img = fn()
        assert img.size == (tw * 16, th * 16), f"{item_id}: size {img.size} != {(tw * 16, th * 16)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        rendered.append((item_id, tw, th, fcls, desc, img))
        print(f"[OK] {out_path.name} ({img.width}x{img.height}, Class {fcls})")

    build_preview(rendered)
    print(f"[OK] {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
