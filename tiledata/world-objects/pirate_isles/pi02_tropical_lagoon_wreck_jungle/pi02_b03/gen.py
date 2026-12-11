#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI02 batch pi02_b03.

Slug: pi02_tropical_lagoon_wreck_jungle / Batch: pi02_b03
Title: 난파선 잔해 부서진 선체·돛대·대포·유령선 조각 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top-left tropical sunlight)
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

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "pirate-isles.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "pi02_b03"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to pirate-isles.json RGBA tuples."""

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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            self.buf[y, x] = col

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
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 64) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            self.px(int(round(cx + rx * math.cos(ang))), int(round(cy + ry * math.sin(ang))), col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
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
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. pi-w02-wrk-bow (5x4 = 80x64, Class C)
# Broken barnacle-encrusted wooden galleon bow shipwreck half-buried in beach sand with snapped bowsprit.
# ---------------------------------------------------------------------------
def make_wrk_bow() -> Canvas:
    c = Canvas(5, 4)  # 80x64
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    ch = R["cha"]
    st = R["straw"]
    fl = R["foliage"]
    cr = R["cream"]
    rd = R["red"]
    gl = R["glass"]
    ink = R["ink"][0]

    # Beach sand berm & tidal lagoon foam half-burying lower hull (x=5..68, y=45..58)
    c.poly([(5, 52), (18, 46), (52, 45), (67, 51), (62, 58), (11, 58)], yl[3])
    c.poly([(9, 51), (20, 46), (48, 46), (55, 51), (16, 54)], yl[4])
    c.hline(16, 44, 57, gl[4])
    c.hline(20, 38, 58, gl[6])

    # Shattered aft dark interior hold cavity on left (x=7..24, y=21..48)
    c.poly([(8, 25), (22, 18), (26, 36), (22, 48), (9, 49)], dw[0])
    # Exposed broken interior deck ribs & snapped deck beams on left break
    for ry in (24, 30, 36, 42):
        c.hline(7 + (ry % 3), 23, ry, wd[3])
        c.hline(8 + (ry % 3), 21, ry - 1, fw[3])
    for rx in (11, 16, 21):
        c.vline(rx, 20, 47, dw[2])

    # 3/4 Tilted Galleon Foredeck Top Plane (tapers to sharp prow on right x=17..61, y=14..32)
    c.poly([(17, 17), (43, 14), (61, 22), (44, 32), (15, 30)], fw[3])
    # Deck planking seams & sunlit upper-left deck planks
    for dy in range(16, 31, 3):
        c.hline(18, min(58, 66 - abs(dy - 22) * 2), dy, wd[2])
        c.hline(19, min(52, 60 - abs(dy - 21) * 2), dy - 1, fw[4] if dy < 24 else fw[3])
    # Open dark hatchway & snapped foremast stump on foredeck (x=28..37, y=19..26)
    c.rect(27, 21, 34, 26, dw[0])
    c.rect(27, 21, 34, 21, cd[4])
    c.ellipse(40, 21, 3.0, 2.2, wd[3])
    c.rect(38, 13, 42, 21, wd[4])  # Snapped foremast stump
    c.vline(38, 13, 21, fw[4])
    c.px(39, 12, fw[5])
    c.px(41, 12, wd[3])

    # Raised bulwark rail around foredeck (top gunwale + front gunwale)
    c.line(17, 16, 43, 13, cd[5])
    c.line(43, 13, 61, 21, cd[4])
    c.line(15, 30, 44, 32, cd[5])
    c.line(44, 32, 61, 22, cd[4])

    # Sweeping curved Galleon Starboard Hull Side Elevation (x=13..61, y=23..51)
    c.poly([(14, 31), (44, 33), (61, 23), (57, 42), (43, 50), (13, 49)], wd[3])
    # Curved clinker hull strake lines, faded gold wales, and dark waterlogged lower hull
    for row_off in range(0, 18, 3):
        y_l = 32 + row_off
        y_m = 34 + row_off
        y_r = 24 + int(row_off * 1.05)
        col_strake = yl[3] if row_off == 3 else (fw[3] if row_off < 9 else (wd[2] if row_off < 13 else dw[1]))
        c.line(14, min(49, y_l), 44, min(50, y_m), col_strake)
        c.line(44, min(50, y_m), 58, min(43, y_r), col_strake)

    # Two dark square cannon gunports along hull side + tattered red port lids
    for gx, gy in ((24, 37), (36, 38)):
        c.rect(gx, gy, gx + 4, gy + 4, dw[0])
        c.hline(gx, gx + 4, gy - 1, rd[2])
        c.hline(gx, gx + 4, gy - 2, rd[3])

    # Curved cutwater stempost at prow (x=57..63, y=21..44) + gilded scroll trim
    c.line(61, 22, 56, 44, fw[4])
    c.line(62, 22, 57, 44, wd[2])
    c.line(55, 27, 60, 24, yl[4])

    # Snapped diagonal Bowsprit spar jutting forward-right (x=59..76, y=10..23)
    for d in range(18):
        bx = 59 + d
        by = 21 - int(round(d * 0.58))
        c.rect(bx, by, bx + 1, by + 2, fw[3])
        c.px(bx, by, cd[5])
        c.px(bx, by + 2, wd[1])
    # Jagged splintered tip + dangling frayed rigging ropes & tattered crimson pennant
    c.px(77, 10, cd[5])
    c.line(68, 17, 64, 33, st[3])
    c.line(73, 14, 71, 27, st[2])
    c.poly([(70, 15), (74, 13), (73, 21), (69, 19)], rd[3])

    # Barnacle clusters & wet emerald sea-kelp draping lower hull & prow
    for kx, ky, kh in ((19, 44, 6), (31, 45, 6), (45, 44, 7), (54, 39, 6)):
        for dy in range(kh):
            c.px(kx + (dy % 2), ky + dy, fl[2] if dy > 2 else fl[4])
    for bx, by in ((17, 47), (26, 48), (39, 48), (49, 46), (55, 42)):
        c.rect(bx, by, bx + 1, by + 1, cr[4])
        c.px(bx, by, cr[6])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 2. pi-w02-wrk-rib (4x3 = 64x48, Class C)
# Curved skeletal oak shipwreck hull ribs jutting out of wet coastal sand draped in kelp.
# ---------------------------------------------------------------------------
def make_wrk_rib() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    ch = R["cha"]
    fl = R["foliage"]
    gn = R["green"]
    cr = R["cream"]
    gl = R["glass"]
    ink = R["ink"][0]

    # Wet coastal sand bar & shallow turquoise tide puddle down the center keel (x=6..58, y=27..42)
    c.poly([(7, 35), (17, 28), (48, 27), (58, 35), (53, 42), (12, 42)], yl[3])
    c.ellipse(32, 35, 16, 4.2, gl[3])
    c.hline(22, 39, 35, gl[5])

    # Rear row of 5 curved dark-oak hull ribs curving away (3/4 depth)
    rib_xs = [13, 22, 31, 40, 49]
    for idx, rx in enumerate(rib_xs):
        top_y = 9 + abs(idx - 2) * 2
        for y in range(top_y, 33):
            t = (y - top_y) / max(1, 32 - top_y)
            curve_x = rx - int(round(3.5 * math.sin(t * 1.4)))
            c.rect(curve_x, y, curve_x + 2, y, wd[2])
            c.px(curve_x, y, cd[3])
            c.px(curve_x + 2, y, dw[0])

    # Thick waterlogged central Keel spine beam running horizontally along sand bed (x=8..56, y=32..36)
    c.poly([(8, 34), (55, 31), (57, 35), (10, 38)], wd[3])
    c.line(8, 34, 55, 31, cd[4])
    c.line(10, 38, 57, 35, dw[1])

    # Foreground row of 5 taller curved sunlit-oak skeletal hull ribs arching forward-upward!
    for idx, rx in enumerate(rib_xs):
        fx = rx + 2
        top_y = 13 + (idx % 2) * 3
        for y in range(top_y, 40):
            t = (y - top_y) / max(1, 39 - top_y)
            curve_x = fx + int(round(4.0 * math.sin(t * 1.5)))
            c.rect(curve_x, y, curve_x + 2, y, wd[4])
            c.px(curve_x, y, cd[5] if y < 28 else cd[3])
            c.px(curve_x + 2, y, wd[1])
        # Splintered rib tip
        c.px(fx + 1, top_y - 1, cd[5])

    # Broken longitudinal hull strake plank still bolted across ribs 2..4
    c.poly([(21, 24), (44, 22), (44, 25), (21, 27)], wd[3])
    c.line(21, 24, 44, 22, cd[5])

    # Draped emerald kelp strands & pale barnacles clinging to ribs
    for kx, ky, kl in ((15, 22, 8), (33, 19, 9), (43, 24, 7), (51, 21, 8)):
        for dy in range(kl):
            c.px(kx + (dy % 2), ky + dy, gn[3] if dy < 3 else fl[2])
    for bx, by in ((16, 36), (25, 37), (35, 36), (45, 35)):
        c.px(bx, by, cr[5])
        c.px(bx + 1, by, cr[3])

    c.shadow_under(10, 54, 42, 43, ch[1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 3. pi-w02-wrk-mst (4x2 = 64x32, Class B)
# Splintered fallen ship mainmast spar tangled with ragged cream sailcloth and rusted rigging.
# ---------------------------------------------------------------------------
def make_wrk_mst() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    kn = R["kinari"]
    rd = R["red"]
    st = R["straw"]
    ink = R["ink"][0]

    # Ragged torn cream-and-crimson sailcloth pooled on beach beneath & over mast (x=14..50, y=9..27)
    c.poly([(16, 18), (27, 9), (46, 11), (51, 21), (42, 27), (33, 23), (25, 27), (15, 24)], cr[3])
    c.poly([(19, 17), (28, 10), (43, 12), (45, 19), (23, 22)], cr[5])
    # Red pirate stripe & jagged tear cutouts on sailcloth
    c.poly([(29, 11), (35, 11), (38, 22), (32, 22)], rd[3])
    c.poly([(30, 11), (33, 11), (35, 17), (31, 17)], rd[4])
    # Cloth fold shadows
    c.line(22, 14, 26, 24, kn[1])
    c.line(39, 13, 43, 24, kn[1])

    # Fallen thick cylindrical wooden mainmast spar lying diagonally across (x=4..59, y=13..22)
    for x in range(5, 58):
        t = (x - 5) / 52.0
        yc = int(round(19 - t * 4.0))
        c.vline(x, yc - 2, yc + 2, fw[3])
        c.px(x, yc - 2, cd[5])
        c.px(x, yc - 1, fw[4])
        c.px(x, yc + 2, wd[1])
        # Iron mast bands every 12px
        if x in (16, 29, 43):
            c.vline(x, yc - 2, yc + 2, R["steel"][2])
            c.px(x, yc - 2, R["steel"][4])

    # Jagged splintered mast break on left (x=3..7, y=17..21)
    c.hline(3, 6, 18, cd[5])
    c.hline(2, 5, 20, fw[3])
    c.px(4, 19, dw[1])

    # Tilted broken wooden crow's-nest ring & cross-yardarm on right (x=46..58, y=6..25)
    c.ellipse_ring(50, 15, 3, 6, wd[3], 36)
    c.ellipse_ring(49, 15, 3, 6, cd[4], 36)
    c.line(44, 6, 54, 26, fw[4])
    c.line(45, 6, 55, 26, wd[2])

    # Tangled hemp rigging ropes & wooden pulley blocks draped over mast & sail
    c.line(17, 17, 25, 25, st[4])
    c.line(30, 15, 45, 9, st[3])
    c.line(44, 15, 51, 24, st[4])
    c.rect(24, 24, 26, 25, wd[3])  # Pulley deadeye block

    c.shadow_under(6, 56, 27, 28, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 4. pi-w02-wrk-whl (2x2 = 32x32, Class B)
# Half-submerged fractured wooden ship steering wheel encrusted with green seaweed and barnacles.
# ---------------------------------------------------------------------------
def make_wrk_whl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    gl = R["glass"]
    fl = R["foliage"]
    gn = R["green"]
    cr = R["cream"]
    ink = R["ink"][0]

    # Wet golden sand & turquoise tidal ripple burying bottom third of wheel (x=4..28, y=21..28)
    c.poly([(4, 24), (11, 21), (22, 21), (28, 24), (25, 28), (7, 28)], yl[3])
    c.hline(7, 25, 26, gl[4])
    c.hline(10, 21, 27, gl[6])

    # Ship helm wheel center at (16, 16), outer ring rx=9, ry=8 — fractured gap on top-right!
    cx, cy = 16, 16
    for deg in range(0, 360, 4):
        # Missing broken rim arc between -55° and +15° (upper-right shattered gap!)
        if -52 <= deg <= 12 or 308 <= deg <= 360:
            continue
        rad = math.radians(deg)
        for r_off, col in ((7.2, wd[2]), (8.2, fw[4]), (9.0, cd[3])):
            px = int(round(cx + r_off * math.cos(rad)))
            py = int(round(cy + r_off * 0.90 * math.sin(rad)))
            if py <= 23:
                c.px(px, py, col)

    # Turned wooden spokes + protruding outer grip handles (with 2 snapped spokes on top-right)
    spoke_angles = [
        (-135, 11.5), (-90, 11.5), (-30, 5.5),  # -30 is snapped short!
        (20, 4.5),    # +20 is snapped short!
        (65, 9.0), (130, 9.5), (180, 11.5),
    ]
    for ang, max_r in spoke_angles:
        rad = math.radians(ang)
        steps = int(max_r * 1.5)
        for i in range(2, steps + 1):
            r = i / 1.5
            px = int(round(cx + r * math.cos(rad)))
            py = int(round(cy + r * 0.90 * math.sin(rad)))
            if py <= 23:
                col = yl[4] if r > 9.6 else (cd[5] if ang < 0 else fw[3])
                c.px(px, py, col)

    # Central tarnished brass helm hub (cx=16, cy=16)
    c.ellipse(16, 16, 2.8, 2.5, yl[2])
    c.ellipse(15.6, 15.6, 1.8, 1.6, yl[4])
    c.px(16, 16, wd[1])

    # Draped green seaweed & pale barnacles clinging to left rim & hub
    for ky in range(13, 21):
        c.px(8 + (ky % 2), ky, gn[3] if ky < 16 else fl[2])
    c.px(11, 10, fl[3])
    c.px(12, 11, gn[4])
    c.px(12, 21, cr[5])
    c.px(19, 21, cr[5])

    c.outline_silhouette(ink)
    c.px_if_opaque(15, 15, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w02-wrk-can (3x2 = 48x32, Class B)
# Corroded green-patina bronze ship cannon half-sunk in tidal sand amid splintered carriage wheels.
# ---------------------------------------------------------------------------
def make_wrk_can() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tl = R["teal"]
    ms = R["moss"]
    ch = R["cha"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    st = R["steel"]
    yl = R["yellow"]
    cr = R["cream"]
    ink = R["ink"][0]

    # Sandy beach mound half-sinking the broken gun carriage (x=5..43, y=20..27)
    c.poly([(5, 24), (14, 20), (36, 20), (43, 24), (39, 28), (9, 28)], yl[3])
    c.hline(11, 35, 21, yl[4])

    # Splintered oak naval gun-carriage stepped cheeks under cannon (x=13..34, y=14..24)
    c.poly([(13, 23), (14, 15), (28, 14), (33, 18), (33, 23)], wd[3])
    c.hline(15, 27, 15, fw[4])
    # Broken carriage wooden truck wheel half-buried in sand at front (cx=26, cy=23) + loose wheel left
    c.ellipse(26, 23, 3.8, 3.2, fw[3])
    c.ellipse(26, 23, 1.5, 1.5, st[2])
    c.ellipse(11, 24, 3.2, 2.0, wd[2])

    # Heavy tilted Corroded Verdigris-Bronze Ship Cannon Barrel aiming upper-right (x=9..41, y=7..20)
    # Cascabel breech knob at bottom-left (9, 18) -> flared muzzle at upper-right (40, 10)
    c.ellipse(9, 18, 2.0, 2.0, ch[3])
    for i in range(31):
        t = i / 30.0
        cx_b = 11.0 + i
        cy_b = 17.5 - t * 6.5
        hw = 3.6 - 1.1 * t + (0.9 if i >= 28 else 0.0)  # Taper toward muzzle, then flared muzzle ring
        ring = i in (4, 13, 22, 29)
        y0, y1 = int(round(cy_b - hw)), int(round(cy_b + hw))
        for y in range(y0, y1 + 1):
            v = (y - y0) / max(1, y1 - y0)
            # Verdigris turquoise patina mixed with tarnished bronze (cha)
            patina = ((i * 5 + y * 7) % 5 != 0) or ring
            if v < 0.28:
                col = tl[5] if patina else ch[6]
            elif v < 0.58:
                col = tl[3] if patina else ch[4]
            elif v < 0.82:
                col = ms[2] if patina else ch[2]
            else:
                col = tl[0]
            c.px(int(cx_b), y, col)

    # Dark hollow cannon muzzle bore at right end (41, 11)
    c.ellipse(41, 11, 1.6, 2.6, tl[2])
    c.rect(41, 10, 42, 12, ink)

    # Pair of rusted iron cannonballs & pale barnacles in sand beside carriage
    for bx, by in ((35, 24), (38, 25)):
        c.ellipse(bx, by, 2.0, 2.0, st[2])
        c.px(bx - 1, by - 1, st[4])
    c.px(18, 22, cr[5])
    c.px(21, 23, cr[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 6. pi-w02-wrk-box (2x2 = 32x32, Class B)
# Waterlogged split shipwreck crate spilling green glass rum bottles, soggy charts, and gold coins.
# ---------------------------------------------------------------------------
def make_wrk_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    st = R["steel"]
    gn = R["green"]
    fl = R["foliage"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    ink = R["ink"][0]

    # 3/4 Split waterlogged cargo crate on upper-left (x=4..21, y=5..23)
    # Dark interior of split open crate
    c.rect(5, 8, 20, 22, dw[0])
    # Top lid planks (pried half-open at angle, exposing rum & gold inside!)
    c.poly([(4, 9), (15, 5), (21, 8), (11, 12)], fw[4])
    c.line(4, 9, 15, 5, cd[5])
    c.line(7, 10, 18, 6, wd[2])
    # Left & front slatted crate walls with a busted gap on front-right!
    c.poly([(4, 10), (11, 12), (11, 23), (4, 21)], wd[3])
    c.rect(11, 13, 17, 23, fw[2])
    c.hline(11, 16, 16, dw[1])
    c.hline(11, 18, 19, dw[1])
    # Rusted iron corner brackets
    c.vline(4, 10, 21, st[2])
    c.vline(11, 12, 23, st[3])

    # Spilled contents pouring out front-right onto sand (x=13..28, y=13..28):
    # 1) Rolled soggy parchment sea chart with red wax ribbon (x=18..27, y=16..20)
    c.poly([(18, 18), (26, 15), (28, 18), (20, 21)], cr[4])
    c.line(18, 18, 26, 15, cr[6])
    c.px(23, 17, R["red"][3])

    # 2) Two green glass pirate rum bottles (one upright inside/beside crate, one lying tilted!)
    # Upright green rum bottle (x=15..18, y=9..16)
    c.rect(15, 12, 18, 16, fl[3])
    c.vline(15, 12, 16, gn[4])
    c.rect(16, 9, 17, 11, gn[3])
    c.px(16, 8, ch_cork := R["cha"][5])
    # Lying green rum bottle on sand (x=19..26, y=22..25)
    c.rect(19, 22, 24, 25, fl[3])
    c.hline(19, 24, 22, gn[4])
    c.rect(25, 23, 27, 24, gn[3])
    c.px(27, 23, ch_cork)

    # 3) Scatter of gleaming spilled gold doubloons (x=11..23, y=22..27)
    coins = [(13, 24), (15, 23), (16, 25), (14, 26), (17, 27), (21, 27)]
    for cx_c, cy_c in coins:
        c.rect(cx_c, cy_c, cx_c + 1, cy_c + 1, og[4])
        c.px(cx_c, cy_c, yl[5])

    c.shadow_under(5, 26, 27, 28, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glass rum glint & gold coin sparkles!
    c.px_if_opaque(15, 13, R["white"][6])
    c.px_if_opaque(20, 22, gn[5])
    c.px_if_opaque(15, 23, yl[5])
    c.px_if_opaque(16, 25, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w02-wrk-anc (2x3 = 32x48, Class B)
# Monumental rusted iron galleon anchor embedded diagonally into beach rocks with trailing kelp.
# ---------------------------------------------------------------------------
def make_wrk_anc() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["steel"]
    kr = R["kuro"]
    br = R["brick"]
    rt = R["rooftile"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    fl = R["foliage"]
    gn = R["green"]
    ink = R["ink"][0]

    # Dark coastal basalt rock mound at base gripping the embedded left fluke (x=4..27, y=33..43)
    c.poly([(4, 40), (9, 34), (22, 34), (27, 40), (24, 43), (7, 43)], kr[2])
    c.poly([(7, 38), (10, 34), (19, 34), (21, 38), (11, 39)], kr[4])

    # Heavy iron anchor ring shackle at top (cx=18, cy=7)
    c.ellipse_ring(18, 7, 3.2, 3.0, st[3], 32)
    c.ellipse_ring(17.5, 6.5, 3.0, 2.8, st[4], 32)

    # Thick iron-banded wooden Anchor Stock crossbeam near top (x=7..28, y=10..17)
    c.poly([(7, 11), (28, 15), (27, 18), (6, 14)], fw[3])
    c.line(7, 11, 28, 15, cd[5])
    c.line(6, 14, 27, 18, wd[1])
    # Iron stock bands
    for bx, by in ((12, 13), (23, 15)):
        c.vline(bx, by - 1, by + 2, st[2])

    # Monumental rusted iron Shank running diagonally from top (18, 10) to crown (14, 37)
    for i in range(28):
        t = i / 27.0
        sx = int(round(18.0 - t * 4.0))
        sy = 10 + i
        rust = ((i * 7) % 5 in (0, 1))
        c.hline(sx - 1, sx + 2, sy, br[3] if rust else st[2])
        c.px(sx - 1, sy, rt[4] if rust else st[4])
        c.px(sx + 2, sy, kr[1])

    # Sweeping curved iron Crown Arms & Broad Triangular Flukes at bottom (x=5..26, y=27..39)
    # Left arm plunges into rock; Right arm curves up into sharp rusted fluke point!
    for deg in range(25, 165, 3):
        rad = math.radians(deg)
        ax = int(round(15 + 9.5 * math.cos(rad)))
        ay = int(round(29 + 7.5 * math.sin(rad)))
        c.rect(ax - 1, ay - 1, ax + 1, ay + 1, st[2])
        c.px(ax - 1, ay - 1, br[4] if deg % 9 == 0 else st[4])

    # Right prominent triangular iron anchor fluke (x=21..27, y=26..32)
    c.poly([(22, 32), (26, 25), (27, 31), (24, 34)], st[3])
    c.line(22, 32, 26, 25, st[5])
    c.px(25, 29, br[4])

    # Trailing emerald sea-kelp ribbons wrapped around anchor shank & cross-stock!
    for ky in range(15, 33):
        kx = int(round(17 - (ky - 15) * 0.15 + 2.2 * math.sin(ky * 0.55)))
        c.px(kx, ky, gn[3] if ky % 3 != 0 else fl[4])
        c.px(kx + 1, ky, fl[2])

    c.shadow_under(6, 25, 43, 44, kr[0])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. pi-w02-wrk-fig (3x2 = 48x32, Class B)
# Weathered carved wooden pirate-queen figurehead washed ashore half-buried in tide sand.
# ---------------------------------------------------------------------------
def make_wrk_fig() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    fl = R["foliage"]
    gl = R["glass"]
    ink = R["ink"][0]

    # Golden wet tide sand & foam half-burying the carved figurehead (x=4..43, y=19..28)
    c.poly([(4, 24), (14, 19), (36, 19), (44, 24), (40, 28), (8, 28)], yl[3])
    c.hline(12, 35, 20, yl[4])
    c.hline(10, 38, 27, gl[4])

    # Snapped rear prow timber bracket & carved scroll volute on left (x=6..20, y=13..23)
    c.poly([(6, 17), (15, 13), (21, 15), (19, 23), (8, 23)], wd[3])
    c.ellipse_ring(12, 18, 3, 2.5, yl[3], 24)  # Faded gilded volute curl
    c.line(7, 16, 15, 13, fw[4])

    # Carved wooden Pirate-Queen Figurehead reclining forward-right (x=17..41, y=8..23)
    # Flowing carved wooden hair & turquoise-painted sea-cloak drapery streaming back (x=17..32, y=10..21)
    c.poly([(17, 13), (29, 10), (31, 18), (19, 21)], tl[2])
    c.line(18, 13, 28, 11, tl[4])
    c.line(19, 16, 29, 14, fw[4])  # Carved wooden hair waves
    c.line(18, 18, 28, 16, cd[5])

    # Sculpted pale-painted cedar torso, outstretched prow arm & head on right (x=28..41, y=8..21)
    c.poly([(27, 15), (34, 13), (38, 17), (33, 22), (26, 21)], cd[4])
    c.hline(28, 34, 14, cr[4])
    # Head in profile facing right-upward (cx=34, cy=11) + weathered golden tiara/crown!
    c.ellipse(34, 11, 3.2, 3.0, cr[4])
    c.px(33, 10, cr[6])
    c.px(35, 11, wd[2])  # Carved eye hollow
    # Faded gold pirate crown atop figurehead brow
    c.poly([(31, 9), (33, 6), (35, 8), (37, 6), (36, 9)], yl[4])
    c.px(33, 6, yl[5])
    c.px(35, 8, og[4])
    # Outstretched carved wooden hand/scroll pointing right (x=36..42, y=15..18)
    c.poly([(36, 16), (42, 15), (41, 18), (36, 18)], cr[4])

    # Sea moss & barnacles on lower timber mount
    c.hline(14, 19, 22, fl[3])
    c.px(23, 21, cr[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. pi-w02-wrk-row (3x2 = 48x32, Class B)
# Capsized splintered ship lifeboat resting upside-down on beach with cracked ribs and barnacles.
# ---------------------------------------------------------------------------
def make_wrk_row() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    cr = R["cream"]
    fl = R["foliage"]
    ink = R["ink"][0]

    # Beach sand drift around the overturned gunwale rim (x=4..43, y=20..28)
    c.poly([(4, 24), (13, 20), (36, 20), (44, 24), (40, 28), (8, 28)], yl[3])
    c.hline(10, 34, 26, yl[4])

    # Capsized 3/4 overturned wooden rowboat hull (pointed bow on left x=6, flat transom stern on right x=41)
    c.poly([(6, 20), (14, 11), (35, 10), (41, 15), (40, 23), (28, 25), (12, 24)], fw[3])
    # Sunlit upper-left hull side vs shaded lower-front clinker planks
    c.poly([(8, 18), (15, 11), (35, 10), (39, 13), (25, 16), (11, 18)], cd[4])
    # Prominent upturned central Keel spine ridge running bow-to-stern along top!
    c.line(7, 19, 15, 11, cd[5])
    c.line(15, 11, 36, 10, cd[6])
    c.line(15, 12, 36, 11, wd[2])
    # Clinker plank seams curving bow-to-stern
    for py_off in (15, 18, 21):
        c.line(9, py_off + 2, 26, py_off, wd[2])
        c.line(26, py_off, 40, py_off - 1, wd[1])

    # Flat angled stern transom on right (x=37..41, y=13..23)
    c.poly([(37, 13), (41, 15), (40, 23), (36, 22)], wd[2])

    # Shattered jagged hole smashed into mid-hull planks exposing dark interior & oak ribs! (x=20..29, y=14..22)
    c.poly([(20, 16), (25, 14), (30, 17), (28, 22), (21, 21)], dw[0])
    for rx in (22, 25, 28):
        c.vline(rx, 15, 21, fw[3])
        c.px(rx, 15, cd[5])

    # Snapped wooden oar lying diagonally in foreground sand (x=13..31, y=25..27)
    c.line(13, 26, 25, 25, cd[5])
    c.rect(26, 24, 31, 26, fw[4])  # Flat oar paddle blade

    # Barnacles & wet sea moss along hull skirt
    c.hline(13, 18, 23, fl[2])
    c.px(32, 22, cr[5])
    c.px(34, 22, cr[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. pi-w02-wrk-plk (3x2 = 48x32, Class B, decal=True)
# Flat scatter of waterlogged broken ship hull planks, rusted iron nails, and frayed rope on sand.
# ---------------------------------------------------------------------------
def make_wrk_plk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st_r = R["straw"]
    stl = R["steel"]
    br = R["brick"]
    yl = R["yellow"]
    ink = R["ink"][0]

    # Subtle sand indentations under scattered debris (decal=True)
    for sx, sy, rx, ry in ((19, 15, 12, 4), (27, 21, 13, 4)):
        c.ellipse(sx, sy, rx, ry, yl[2])

    # 1) Long waterlogged oak hull plank angled top-left to center-right (x=6..34, y=9..17)
    c.poly([(6, 11), (32, 8), (34, 12), (8, 15)], fw[3])
    c.line(6, 11, 32, 8, cd[5])
    c.line(8, 15, 34, 12, wd[1])
    # Jagged splinter teeth on right end + nail holes
    c.px(35, 9, cd[4])
    c.px(35, 11, fw[3])
    c.px(10, 12, dw[0])
    c.px(28, 10, dw[0])

    # 2) Shorter darker broken plank crossing obliquely below (x=13..39, y=17..25)
    c.poly([(13, 21), (37, 16), (39, 20), (15, 25)], wd[3])
    c.line(13, 21, 37, 16, fw[4])
    c.line(15, 25, 39, 20, dw[1])
    c.px(12, 22, fw[3])
    c.px(12, 24, wd[2])

    # 3) Bent rusted iron hull spikes / nails sticking out & lying on sand!
    # Nail 1 protruding from plank 1
    c.line(21, 10, 22, 6, stl[3])
    c.hline(21, 23, 6, br[4])
    # Loose bent iron nails on sand
    c.line(9, 19, 12, 18, br[3])
    c.px(9, 19, stl[4])
    c.line(35, 24, 39, 25, stl[2])
    c.px(39, 25, br[4])

    # 4) Coiled frayed hemp ship rope on right-top / bottom-left (cx=38, cy=13 & trailing tail)
    c.ellipse_ring(38, 13, 4, 2.5, st_r[3], 24)
    c.ellipse_ring(38, 13, 2.5, 1.5, st_r[4], 16)
    c.line(40, 15, 43, 18, st_r[4])
    c.px(44, 18, st_r[5])
    c.px(43, 19, st_r[3])
    c.px(38, 16, ink)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w02-wrk-bow", 5, 4, "Class C", make_wrk_bow),
    ("pi-w02-wrk-rib", 4, 3, "Class C", make_wrk_rib),
    ("pi-w02-wrk-mst", 4, 2, "Class B", make_wrk_mst),
    ("pi-w02-wrk-whl", 2, 2, "Class B", make_wrk_whl),
    ("pi-w02-wrk-can", 3, 2, "Class B", make_wrk_can),
    ("pi-w02-wrk-box", 2, 2, "Class B", make_wrk_box),
    ("pi-w02-wrk-anc", 2, 3, "Class B", make_wrk_anc),
    ("pi-w02-wrk-fig", 3, 2, "Class B", make_wrk_fig),
    ("pi-w02-wrk-row", 3, 2, "Class B", make_wrk_row),
    ("pi-w02-wrk-plk", 3, 2, "Class B (decal)", make_wrk_plk),
]


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 360, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI02 Tropical Lagoon, Wreck & Jungle - Batch pi02_b03 Galleon Shipwreck & Relics (4x QA | pirate-isles.json)",
        fill=(235, 244, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 36, 48, 255),
            outline=(64, 92, 108, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 304
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 54, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 66, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 96, 114, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 96, 114, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 134, 154, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 46, 58, 255), outline=(104, 144, 164, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(235, 245, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(160, 192, 206, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog(BATCH_KEY, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
