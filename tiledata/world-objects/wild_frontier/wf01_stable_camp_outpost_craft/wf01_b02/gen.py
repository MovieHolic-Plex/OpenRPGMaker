#!/usr/bin/env python3
"""1-Pass pixel-art generator for WF01 batch wf01_b02.

Slug: wf01_stable_camp_outpost_craft / Batch: wf01_b02
Title: 모험가 야영지 요리솥·화덕·텐트·침낭·배낭·장작 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left sunlight)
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

PALETTE_PATH = HARNESS_ROOT / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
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
# 1. wf-w01-cmp-pot (2x2 = 32x32, Class B)
# Iconic wide hammered-iron frontier cooking pot simmering bright stew over crackling timber campfire logs.
# ---------------------------------------------------------------------------
def make_cmp_pot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sn = R["stone"]
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    fl = R["foliage"]

    # Campfire stone ring on ground (cx=15.5, cy=24)
    for sx, sy, sr in ((7, 23, 2.2), (10, 26, 2.5), (15, 27, 2.5), (21, 26, 2.5), (24, 23, 2.2), (8, 20, 2.0), (23, 20, 2.0)):
        c.ellipse(sx, sy, sr, 1.8, sn[3])
        c.px(int(sx - 1), int(sy - 1), sn[5])

    # Crossed crackling campfire logs under pot
    c.line(8, 25, 23, 20, wd[3])
    c.line(8, 24, 23, 19, cd[4])
    c.line(9, 20, 22, 25, wd[2])
    c.px(8, 25, cd[5])
    c.px(22, 25, cd[5])

    # Blazing campfire base under cauldron (bright tongues enhanced post-outline)
    c.ellipse(15.5, 22, 5.5, 2.5, rd[3])
    c.ellipse(15.5, 21.5, 4, 2, og[4])

    # Wrought-iron tripod legs framing wide cooking pot
    c.line(15, 3, 4, 26, st[2])
    c.line(16, 3, 27, 26, st[2])
    c.vline(15, 3, 8, st[3])  # Hanging hook chain

    # Wide hammered-iron cauldron belly (cx=15.5, cy=14.5, rx=7.5, ry=5.5)
    c.ellipse(15.5, 15, 7.5, 5.2, kr[2])
    c.ellipse(14.5, 14.5, 5.8, 4.0, st[2])
    c.ellipse(13.5, 14, 3.5, 2.5, st[3])
    # Side iron ring handles
    c.px(7, 14, st[4])
    c.px(8, 13, st[4])
    c.px(23, 14, st[3])

    # Wide open pot rim & bubbling golden-orange frontier stew (cx=15.5, cy=11, rx=7, ry=3)
    c.ellipse(15.5, 11, 7, 3, st[4])
    c.ellipse(15.5, 11, 5.8, 2.2, og[3])
    c.ellipse(15, 11, 4.2, 1.5, og[4])
    # Simmering carrot/herb/meat chunks + wooden stirring ladle handle sticking out right
    c.px(13, 11, fl[5])
    c.px(17, 11, rd[4])
    c.px(15, 10, yl[4])
    c.line(18, 11, 22, 7, cd[5])

    c.shadow_under(5, 26, 28, 29, sn[1])
    c.outline_silhouette(kr[0])

    # Post-outline crackling fire tongues, glowing embers & simmering stew highlights
    for fx, fy, fcol in (
        (13, 21, yl[5]), (15, 20, yl[5]), (17, 21, yl[4]),
        (11, 20, og[5]), (19, 20, og[5]), (15, 22, og[5]),
        (12, 23, rd[4]), (18, 23, og[4]),
        (14, 11, yl[5]), (16, 10, R["cream"][6]),
    ):
        c.px_if_opaque(fx, fy, fcol)
    return c


# ---------------------------------------------------------------------------
# 2. wf-w01-cmp-tnt (3x3 = 48x48, Class B)
# Steep-pitched cream-and-forest-green canvas adventurer A-frame tent staked with guy ropes and lantern.
# ---------------------------------------------------------------------------
def make_cmp_tnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    md = R["midori"]
    fl = R["foliage"]
    sw = R["straw"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]

    # Taut guy ropes & wooden ground stakes on left and right
    c.line(11, 22, 4, 36, sw[4])
    c.line(16, 14, 5, 31, sw[3])
    c.line(37, 24, 43, 37, sw[3])
    for sx, sy in ((4, 36), (5, 31), (43, 37)):
        c.vline(sx, sy, sy + 2, cd[4])
        c.px(sx, sy, cd[6])

    # 3/4 Steep-pitched A-frame tent:
    # Sunlit left-side roof plane receding toward rear-left (ridge from (20,10)->(30,7), eave (6,31)->(18,26))
    c.poly([(20, 10), (30, 7), (18, 26), (6, 31)], cr[4])
    c.poly([(20, 10), (28, 8), (15, 27), (7, 30)], cr[5])
    # Forest-green reinforcing canvas band along lower eave & seam ribs
    c.poly([(9, 26), (21, 21), (18, 26), (6, 31)], md[4])
    c.line(24, 9, 12, 28, cr[3])
    c.line(27, 8, 15, 27, cr[3])

    # Tent front gable triangle facing viewer-right (apex (24,10), bottom-left (10,38), bottom-right (39,38))
    c.poly([(24, 10), (39, 38), (10, 38)], cr[3])
    # Sunlit left front canvas wing & forest-green trim border
    c.poly([(24, 10), (24, 38), (10, 38)], cr[4])
    c.line(24, 10, 10, 38, md[4])
    c.line(24, 11, 11, 38, md[3])
    c.line(24, 10, 39, 38, md[2])
    c.hline(11, 38, 37, md[3])

    # Open triangular tent doorway & tied-back canvas flaps revealing cozy interior + bedroll
    c.poly([(24, 17), (31, 38), (17, 38)], dw[0])
    c.poly([(20, 34), (28, 34), (29, 38), (19, 38)], R["cha"][4])  # Cozy tan bedroll peek inside
    c.hline(21, 27, 34, cr[5])
    # Rolled-back cream flap ties on doorway edges
    c.line(24, 17, 16, 38, cr[5])
    c.line(24, 17, 32, 38, cr[4])
    c.px(18, 30, rd[4])
    c.px(30, 30, rd[3])

    # Protruding timber ridge pole, vertical front pole, and crimson adventurer pennant at peak
    c.line(30, 7, 23, 10, cd[5])
    c.vline(24, 5, 17, wd[3])
    c.poly([(25, 5), (32, 7), (25, 9)], rd[4])
    c.px(26, 7, yl[4])

    # Glowing brass camp lantern hanging from front ridge pole overhang (x=21..24, y=12..18)
    c.vline(22, 11, 13, R["steel"][3])
    c.rect(21, 14, 23, 17, og[4])
    c.hline(21, 23, 13, yl[3])
    c.hline(21, 23, 18, yl[2])

    c.shadow_under(9, 40, 39, 41, R["stone"][1])
    c.outline_silhouette(dw[0])

    # Post-outline warm lantern glow illuminating tent peak
    c.px_if_opaque(22, 15, yl[5])
    c.px_if_opaque(22, 16, og[5])
    c.px_if_opaque(21, 15, yl[4])
    return c


# ---------------------------------------------------------------------------
# 3. wf-w01-cmp-rol (2x2 = 32x32, Class B)
# Unrolled quilted wool bedroll resting beside a buckled leather explorer rucksack and canteen.
# ---------------------------------------------------------------------------
def make_cmp_rol() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    cr = R["cream"]
    ak = R["aka"]
    ch = R["cha"]
    md = R["midori"]
    st = R["steel"]
    yl = R["yellow"]

    # Ground canvas tarp beneath bedroll (x=3..24, y=14..28)
    c.poly([(6, 14), (22, 14), (24, 27), (3, 27)], md[2])
    c.hline(6, 22, 14, md[3])

    # Unrolled warm crimson-rust quilted wool bedroll (x=4..22, y=15..26)
    c.poly([(6, 15), (21, 15), (22, 25), (4, 25)], ak[4])
    c.hline(4, 22, 26, ak[2])  # Thick mattress edge
    # Diamond/grid wool quilt stitching
    for qx in (10, 14, 18):
        c.line(qx, 16, qx - 1, 25, ak[3])
    c.hline(6, 21, 20, ak[3])
    c.hline(7, 20, 16, ak[5])

    # Plump cream fleece pillow & rolled fur collar at head of bedroll (left x=5..10, y=13..23)
    c.rect(5, 14, 9, 22, cr[5])
    c.vline(5, 14, 22, cr[6])
    c.vline(9, 15, 22, cr[3])

    # Buckled brown leather explorer rucksack upright at rear-right (x=18..28, y=5..20)
    c.ellipse(23, 14, 4.8, 5.5, ch[3])
    c.ellipse(22, 13, 3.5, 4.2, ch[4])
    # Rolled green bed-strap atop rucksack
    c.rect(19, 5, 27, 8, md[4])
    c.hline(19, 27, 5, md[5])
    # Leather flap & twin brass buckle straps
    c.rect(19, 9, 27, 12, ch[5])
    c.vline(21, 9, 17, ch[2])
    c.vline(25, 9, 17, ch[2])
    c.px(21, 13, yl[4])
    c.px(25, 13, yl[4])

    # Round steel & leather trail canteen resting at front-right (x=23..28, y=21..27)
    c.ellipse(25.5, 24.5, 2.8, 2.5, st[4])
    c.px(25, 24, st[5])
    c.hline(24, 27, 25, ch[3])  # Leather sling strap
    c.px(25, 21, cd := R["cedar"][5])  # Cork stopper

    c.shadow_under(4, 28, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(21, 13, yl[5])
    c.px_if_opaque(25, 23, st[6])
    return c


# ---------------------------------------------------------------------------
# 4. wf-w01-cmp-log (3x2 = 48x32, Class B)
# Split-timber camp log bench beside a chopping stump with a steel hand-hatchet embedded on top.
# ---------------------------------------------------------------------------
def make_cmp_log() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]

    # Notched support chocks under split-log bench
    c.rect(7, 22, 10, 25, wd[2])
    c.rect(24, 22, 27, 25, wd[2])

    # 3/4 Split-timber camp log bench on left (x=4..30, y=13..23)
    # Smooth split heartwood flat top seat plane
    c.poly([(6, 13), (29, 13), (30, 17), (5, 17)], cd[5])
    c.hline(6, 29, 13, cd[6])
    c.hline(8, 26, 15, cd[4])  # Heartwood grain streak
    # Rounded furrowed bark front belly
    c.rect(5, 18, 29, 22, wd[3])
    c.hline(5, 29, 18, cd[3])
    c.hline(5, 29, 20, wd[2])
    c.hline(6, 28, 22, dw[2])
    # Cut half-circle log end-grain on left end
    c.ellipse(5, 18, 2, 3.5, cd[4])
    c.px(5, 17, cd[6])

    # Round oak chopping stump on right (x=33..44, y=12..26)
    c.rect(34, 15, 43, 25, wd[3])
    c.poly([(34, 22), (32, 26), (36, 26)], wd[3])
    c.poly([(43, 22), (45, 26), (41, 26)], wd[2])
    for bx, bcol in ((35, cd[4]), (37, wd[2]), (40, wd[4]), (42, dw[2])):
        c.vline(bx, 16, 25, bcol)
    # Stump growth-ring top ellipse
    c.ellipse(38.5, 14, 4.8, 2.5, cd[5])
    c.ellipse_ring(38.5, 14, 2.8, 1.3, cd[4], 20)

    # Gleaming steel hand-hatchet embedded diagonally into stump top (x=35..44, y=4..14)
    # Curved steel blade bitten into wood at (36..40, 10..14)
    c.poly([(36, 14), (40, 12), (39, 9), (35, 10)], st[4])
    c.vline(36, 10, 14, st[6])  # Sharp sunlit bevel
    # Curved hickory hatchet handle rising up-right
    c.line(39, 10, 44, 4, cd[5])
    c.line(40, 11, 44, 5, cd[3])

    # Fresh pale wood chips scattered around stump base
    c.hline(30, 31, 25, cd[6])
    c.hline(36, 38, 27, cd[5])

    c.shadow_under(5, 44, 26, 27, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(36, 11, st[6])
    return c


# ---------------------------------------------------------------------------
# 5. wf-w01-cmp-spt (2x2 = 32x32, Class B)
# Tripod of lashed frontier branches roasting a sizzling meat haunch and mushrooms over glowing coals.
# ---------------------------------------------------------------------------
def make_cmp_spt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sn = R["stone"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    br = R["brick"]
    cr = R["cream"]
    sw = R["straw"]

    # Stone-rimmed glowing ember bed on ground (y=21..27)
    c.ellipse(15.5, 24, 9, 3.2, sn[3])
    c.ellipse(15.5, 24, 6.5, 2.2, rd[2])
    c.ellipse(15.5, 24, 4.5, 1.5, og[3])
    for sx, sy in ((7, 24), (11, 26), (16, 27), (21, 26), (24, 24)):
        c.rect(sx, sy, sx + 1, sy, sn[5])

    # Left & right Y-forked wooden spit tripods lashed with hemp rope
    # Left tripod
    c.line(6, 10, 3, 26, wd[4])
    c.line(6, 10, 9, 25, wd[2])
    c.px(5, 9, cd[5])
    c.px(7, 9, cd[4])
    c.hline(5, 7, 11, sw[4])
    # Right tripod
    c.line(25, 10, 22, 25, wd[3])
    c.line(25, 10, 28, 26, wd[2])
    c.px(24, 9, cd[4])
    c.px(26, 9, cd[3])
    c.hline(24, 26, 11, sw[4])

    # Horizontal spit rod spanning between forks (y=11)
    c.hline(5, 27, 11, R["steel"][4])

    # Skewered forest mushrooms flanking the roast
    for mx in (10, 21):
        c.ellipse(mx, 11, 1.5, 2, rd[3])
        c.px(mx, 10, cr[6])

    # Sizzling glazed meat haunch with protruding white marrow bone ends (x=12..19, y=8..15)
    c.hline(11, 20, 11, cr[6])  # Bone ends
    c.ellipse(15.5, 11.5, 4, 3.2, br[3])
    c.ellipse(15, 10.5, 3, 2.2, br[4])
    c.ellipse(14.5, 10, 1.8, 1.2, og[4])  # Crispy honey-glazed highlight
    # Grill sear marks
    c.vline(14, 9, 13, br[1])
    c.vline(17, 9, 13, br[1])

    c.shadow_under(4, 28, 27, 28, sn[1])
    c.outline_silhouette(dw[0])

    # Post-outline glowing ember coals & sizzling fat drip highlights
    for ex, ey, ecol in ((13, 24, yl[5]), (16, 23, og[5]), (18, 24, yl[4]), (15, 25, og[4]), (15, 19, yl[5])):
        c.px_if_opaque(ex, ey, ecol)
    return c


# ---------------------------------------------------------------------------
# 6. wf-w01-cmp-wdr (3x2 = 48x32, Class B)
# Slatted timber firewood storage rack stacked neatly with split birch and oak campfire logs.
# ---------------------------------------------------------------------------
def make_cmp_wdr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]

    # Rack base floor skids & rear dark interior cavity
    c.rect(6, 10, 39, 25, dw[1])
    c.rect(5, 25, 40, 27, wd[3])
    c.hline(5, 40, 25, cd[4])

    # Neatly stacked split oak & white-birch logs inside rack (3 rows, showing cut end-grains on front)
    row_specs = [
        (22, [(8, cd[5], wd[3]), (13, cd[4], wd[2]), (18, cr[5], cr[6]), (23, cd[5], wd[3]), (28, cd[6], cd[4]), (33, cr[5], cr[6]), (37, cd[4], wd[3])]),
        (18, [(9, cr[5], cr[6]), (14, cd[5], wd[3]), (19, cd[6], cd[4]), (24, cd[4], wd[2]), (29, cr[5], cr[6]), (34, cd[5], wd[3])]),
        (14, [(10, cd[5], wd[3]), (15, cd[6], cd[4]), (20, cr[5], cr[6]), (25, cd[5], wd[3]), (30, cd[4], wd[2]), (35, cd[6], cd[4])]),
    ]
    for cy_row, logs in row_specs:
        for lx, face_c, bark_c in logs:
            # Receding log barrel top + bright split end-grain face
            c.line(lx, cy_row - 1, lx + 2, cy_row - 3, bark_c)
            c.ellipse(lx, cy_row, 2, 1.8, face_c)
            c.px(lx - 1, cy_row - 1, cd[6])

    # Front timber corner posts & side slatted braces
    for px0 in (5, 39):
        c.rect(px0, 9, px0 + 2, 27, wd[3])
        c.vline(px0, 9, 27, cd[5])

    # Sloped weathered cedar-shingle shelter roof (y=3..10, x=3..42)
    c.poly([(6, 3), (39, 3), (42, 10), (3, 10)], cd[4])
    c.hline(6, 39, 3, cd[6])
    c.hline(5, 40, 6, wd[3])  # Shingle course overlap line
    c.hline(5, 40, 7, cd[5])
    c.hline(3, 42, 10, wd[2])
    for sx in range(7, 40, 5):
        c.vline(sx, 4, 6, wd[3])
        c.vline(sx + 2, 7, 9, wd[3])

    # Pair of loose split logs leaning at right foot (x=41..45, y=21..27)
    c.ellipse(43, 25, 2, 1.8, cd[5])
    c.line(42, 24, 44, 21, wd[3])

    c.shadow_under(5, 44, 27, 28, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 7. wf-w01-cmp-dry (2x2 = 32x32, Class B)
# Simple lashed sapling camp drying frame hung with a hooded green ranger cloak and herb bundles.
# ---------------------------------------------------------------------------
def make_cmp_dry() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fl = R["foliage"]
    md = R["midori"]
    sw = R["straw"]
    yl = R["yellow"]
    rd = R["red"]
    pk = R["pink"]

    # Rear & front sapling A-frame legs + top drying crossbar
    c.line(6, 6, 3, 27, wd[3])
    c.line(7, 6, 10, 26, wd[2])
    c.line(25, 6, 22, 26, wd[2])
    c.line(25, 6, 28, 27, wd[3])
    c.rect(4, 6, 27, 7, cd[5])
    c.hline(4, 27, 7, wd[3])
    # Hemp rope lashings at frame corners
    c.rect(5, 6, 7, 8, sw[4])
    c.rect(24, 6, 26, 8, sw[4])

    # Hooded forest-green ranger cloak draped over left half of bar (x=7..16, y=5..24)
    c.poly([(8, 6), (15, 6), (16, 23), (7, 24)], md[3])
    c.poly([(8, 6), (12, 6), (12, 23), (7, 24)], md[4])
    # Pointed ranger hood folded at top-left + vertical cloth folds & brass cloak brooch
    c.poly([(8, 5), (13, 5), (11, 11), (7, 9)], md[5])
    c.vline(10, 10, 23, md[2])
    c.vline(13, 8, 22, md[2])
    c.hline(7, 16, 23, yl[3])  # Gold embroidered cloak hem
    c.px(12, 8, yl[5])  # Brass clasp

    # Two upside-down tied medicinal herb & wildflower bundles hanging on right (x=18..24)
    # Bundle 1: Emerald sage/mint herbs (x=18..20, y=8..17)
    c.vline(19, 8, 10, sw[4])
    c.poly([(19, 10), (21, 16), (17, 16)], fl[4])
    c.vline(18, 11, 16, fl[5])
    c.px(19, 17, rd[4])
    # Bundle 2: Lavender/pink & red frontier blossoms (x=22..24, y=8..18)
    c.vline(23, 8, 10, sw[4])
    c.poly([(23, 10), (25, 16), (21, 16)], fl[3])
    c.px(22, 16, pk[4])
    c.px(24, 17, pk[5])
    c.px(23, 17, rd[4])

    c.shadow_under(3, 28, 27, 28, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(12, 8, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. wf-w01-cmp-map (2x2 = 32x32, Class B)
# Flat mossy boulder used as a frontier scouting table spread with an inked topographical map and compass.
# ---------------------------------------------------------------------------
def make_cmp_map() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    sn = R["stone"]
    fg = R["flagstone"]
    ms = R["moss"]
    cr = R["cream"]
    gl = R["glass"]
    rd = R["red"]
    yl = R["yellow"]
    st = R["steel"]
    ch = R["cha"]

    # Heavy granite frontier boulder base & faceted front rock wall (x=3..28, y=8..27)
    c.ellipse(15.5, 20, 12, 7, sn[2])
    c.ellipse(15.5, 17, 12, 6.5, sn[3])
    # Flat sunlit table-top boulder surface (y=9..18)
    c.ellipse(15.5, 13.5, 11, 5, sn[5])
    c.ellipse(14.5, 13, 9, 4, sn[6])
    # Faceted rock cracks on front face
    c.line(10, 19, 12, 25, sn[1])
    c.line(21, 18, 19, 25, sn[1])
    c.hline(13, 18, 22, fg[2])

    # Lush green moss patches creeping over left shoulder & lower crevices
    for mx, my, mr, mcol in ((6, 15, 2.5, ms[3]), (7, 14, 1.8, ms[4]), (9, 23, 2.5, ms[2]), (24, 22, 2.2, ms[3])):
        c.ellipse(mx, my, mr, 1.6, mcol)
    c.px(6, 13, ms[5])

    # Unrolled cream parchment scouting map spread across boulder top (x=8..23, y=9..17)
    c.poly([(9, 9), (22, 9), (23, 16), (8, 16)], cr[5])
    c.hline(9, 22, 9, cr[6])
    c.vline(8, 10, 16, cr[6])  # Rolled parchment left curl
    # Inked blue river trail, brown mountain chevrons & red X target on map
    c.line(11, 15, 18, 10, gl[4])
    c.px(13, 11, ch[3])
    c.px(14, 10, ch[3])
    c.px(19, 13, rd[3])
    c.px(20, 14, rd[4])

    # Gleaming brass scouting compass at front-left of map (x=9..12, y=14..17)
    c.ellipse(10.5, 15.5, 1.8, 1.5, yl[4])
    c.px(10, 15, R["white"][6])
    c.px(11, 15, rd[4])

    # Steel scouting dagger pinned upright into right corner of map (x=21..23, y=4..13)
    c.vline(22, 7, 12, st[5])
    c.hline(21, 23, 7, yl[4])  # Brass crossguard
    c.vline(22, 4, 6, ch[4])   # Leather hilt

    c.shadow_under(4, 27, 27, 28, sn[1])
    c.outline_silhouette(sn[0])
    c.px_if_opaque(10, 15, yl[5])
    c.px_if_opaque(22, 9, st[6])
    return c


# ---------------------------------------------------------------------------
# 9. wf-w01-cmp-lnt (1x3 = 16x48, Class A)
# Crooked timber camp lamp post suspending a warm glowing brass trail lantern above a packsack.
# ---------------------------------------------------------------------------
def make_cmp_lnt() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    sn = R["stone"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]

    # Mossy stone collar at post foot (x=2..10, y=41..44)
    c.ellipse(6, 43, 4, 1.8, sn[3])
    c.px(4, 42, R["moss"][4])

    # Crooked peeled-cedar camp lamp post rising up left and curving into top hook arm
    c.rect(4, 14, 6, 42, wd[3])
    c.vline(4, 14, 42, cd[5])
    c.line(5, 14, 7, 7, wd[3])
    c.line(4, 14, 6, 7, cd[5])
    # Crooked top branch arm extending right (x=6..12, y=6..8)
    c.line(6, 7, 12, 8, cd[5])
    c.line(6, 8, 12, 9, wd[3])
    c.line(6, 12, 9, 8, wd[2])  # Small branch crotch brace

    # Explorer leather packsack leaning against lower post base (x=6..13, y=34..43)
    c.ellipse(9.5, 39.5, 3.8, 4, ch[3])
    c.ellipse(9, 39, 2.6, 3, ch[4])
    c.hline(7, 12, 36, ch[5])
    c.px(9, 39, yl[4])

    # Suspended warm glowing brass trail lantern (x=9..13, y=10..20)
    c.vline(11, 9, 11, st[4])
    c.hline(10, 12, 12, yl[3])
    c.rect(10, 13, 12, 17, og[4])
    c.hline(9, 13, 18, yl[2])

    c.shadow_under(2, 13, 44, 45, sn[1])
    c.outline_silhouette(dw[0])

    # Post-outline bright glowing lantern core
    c.px_if_opaque(11, 14, R["cream"][6])
    c.px_if_opaque(11, 15, yl[5])
    c.px_if_opaque(11, 16, og[5])
    c.px_if_opaque(10, 15, yl[4])
    return c


# ---------------------------------------------------------------------------
# 10. wf-w01-cmp-ash (2x2 = 32x32, Class B, decal=True)
# Flat ring of gray ash, charred wood embers, and campfire stones on grass.
# ---------------------------------------------------------------------------
def make_cmp_ash() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cn = R["concrete"]
    ib = R["ibushi"]
    kr = R["kuro"]
    sn = R["stone"]
    rd = R["red"]
    og = R["orange"]

    # Flat ground decal: powdery soot & gray ash bed (NO thickness, NO shadow, NO outer ink outline)
    c.ellipse(15.5, 16.5, 10, 6.5, ib[2])
    c.ellipse(15.5, 16.5, 7.8, 5.0, cn[3])
    c.ellipse(15, 16, 5.2, 3.3, cn[4])
    c.ellipse(14.5, 16, 2.8, 1.8, cn[5])

    # Scattered soot-darkened campfire stones around flat ring
    stones = [
        (6, 15, 2.2, 1.5), (8, 20, 2.4, 1.6), (14, 22, 2.5, 1.5), (20, 21, 2.4, 1.6),
        (24, 17, 2.3, 1.6), (22, 12, 2.2, 1.5), (16, 10, 2.4, 1.5), (10, 11, 2.2, 1.5),
    ]
    for sx, sy, rx, ry in stones:
        c.ellipse(sx, sy, rx, ry, sn[2])
        c.ellipse(sx - 0.5, sy - 0.4, rx * 0.65, ry * 0.65, sn[4])

    # Crossed blackened charred wood sticks lying flat in ash
    c.line(10, 18, 20, 14, kr[1])
    c.line(11, 18, 20, 15, kr[2])
    c.line(12, 13, 19, 19, kr[1])
    # Tiny faint dying ember specks inside charcoal cracks
    c.px(15, 16, og[4])
    c.px(16, 16, rd[3])
    c.px(14, 17, rd[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wf-w01-cmp-pot", 2, 2, "Class B", make_cmp_pot),
    ("wf-w01-cmp-tnt", 3, 3, "Class B", make_cmp_tnt),
    ("wf-w01-cmp-rol", 2, 2, "Class B", make_cmp_rol),
    ("wf-w01-cmp-log", 3, 2, "Class B", make_cmp_log),
    ("wf-w01-cmp-spt", 2, 2, "Class B", make_cmp_spt),
    ("wf-w01-cmp-wdr", 3, 2, "Class B", make_cmp_wdr),
    ("wf-w01-cmp-dry", 2, 2, "Class B", make_cmp_dry),
    ("wf-w01-cmp-map", 2, 2, "Class B", make_cmp_map),
    ("wf-w01-cmp-lnt", 1, 3, "Class A", make_cmp_lnt),
    ("wf-w01-cmp-ash", 2, 2, "Class B (decal)", make_cmp_ash),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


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
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 360, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 21, 18, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "WF01 Wild Frontier - Batch wf01_b02 Adventurer Campfire, Tent & Gear (4x QA | fable-city.json)",
        fill=(244, 236, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 32, 28, 255),
            outline=(86, 76, 66, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 326
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 48, 44, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(64, 58, 52, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(86, 78, 70, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(86, 78, 70, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(120, 106, 92, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 42, 36, 255), outline=(126, 112, 96, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wf-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(190, 176, 158, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"{item_id}: objectgen_v2 verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("wf01_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
