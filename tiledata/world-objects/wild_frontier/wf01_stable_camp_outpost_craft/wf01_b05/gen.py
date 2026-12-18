#!/usr/bin/env python3
"""1-Pass pixel-art generator for WF01 batch wf01_b05.

Slug: wf01_stable_camp_outpost_craft / Batch: wf01_b05
Title: 산장 대장간·제재소·탄광 수레·수차·목공방 (10)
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
# 1. wf-w01-crf-frg (3x3 = 48x48, Class B)
# Fieldstone frontier blacksmith hearth glowing fiery coals with wooden hand-bellows and quenching barrel.
# ---------------------------------------------------------------------------
def make_crf_frg() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    sn = R["stone"]
    ms = R["moss"]
    br = R["brick"]
    kr = R["kuro"]
    st = R["steel"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]

    # Tapered fieldstone chimney stack & hood (x=16..34, y=5..24)
    c.poly([(19, 5), (31, 5), (34, 23), (16, 23)], sn[3])
    c.poly([(19, 5), (25, 5), (25, 23), (16, 23)], sn[4])
    c.rect(18, 4, 32, 6, sn[5])
    c.hline(20, 30, 4, kr[1])  # Sooty chimney flue opening
    # Stone mortar courses on chimney
    for cy_m in (9, 13, 17, 21):
        c.hline(17, 33, cy_m, sn[2])

    # Wide 3/4 fieldstone forge hearth table & masonry base (x=13..37, y=22..42)
    c.poly([(15, 22), (35, 22), (37, 29), (13, 29)], sn[5])
    c.rect(13, 30, 37, 42, sn[3])
    c.hline(13, 37, 30, sn[4])
    c.hline(13, 37, 36, sn[2])
    for vx in (19, 26, 32):
        c.vline(vx, 30, 42, sn[2])
    c.rect(14, 40, 17, 42, ms[3])

    # Firebrick coal basin & blazing blacksmith coals inside hearth (x=17..33, y=23..29)
    c.ellipse(25, 26, 7.5, 3, kr[1])
    c.ellipse(25, 26, 6, 2.3, rd[3])
    c.ellipse(25, 26, 4.2, 1.6, og[4])
    # Arched front stoking recess under hearth
    c.rect(21, 34, 29, 42, kr[1])
    c.hline(21, 29, 33, br[3])

    # Left: Wooden & pleated-leather hand bellows on timber frame pumping into hearth (x=4..15, y=24..41)
    c.rect(5, 34, 12, 41, wd[3])
    c.poly([(4, 27), (13, 25), (13, 33), (4, 31)], ch[2])  # Pleated leather accordion
    c.poly([(4, 26), (13, 24), (13, 27), (4, 28)], cd[5])  # Top cedar bellows paddle
    c.hline(3, 5, 26, cd[6])                               # Bellows handles
    c.hline(13, 16, 27, st[4])                             # Iron tuyere nozzle pipe

    # Right: Iron-hooped oak water-quenching barrel brimming with cool water (x=35..44, y=29..43)
    c.rect(35, 31, 43, 42, wd[3])
    c.vline(36, 31, 42, cd[4])
    c.hline(35, 43, 34, st[3])
    c.hline(35, 43, 39, st[2])
    c.ellipse(39, 31, 4, 1.6, cd[5])
    c.hline(36, 42, 31, gl[4])

    c.shadow_under(5, 43, 42, 44, sn[1])
    c.outline_silhouette(kr[0])

    # Post-outline white-hot/gold forge coals & quenching water sheen
    for fx, fy, fcol in (
        (24, 26, R["cream"][6]), (25, 25, yl[5]), (26, 26, yl[5]),
        (23, 27, og[5]), (27, 25, og[5]), (22, 26, rd[4]),
        (38, 31, gl[6]),
    ):
        c.px_if_opaque(fx, fy, fcol)
    return c


# ---------------------------------------------------------------------------
# 2. wf-w01-crf-anv (2x2 = 32x32, Class B)
# Forged iron anvil spiked onto an oak stump beside tongs, hammer, and glowing steel blade blank.
# ---------------------------------------------------------------------------
def make_crf_anv() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    kr = R["kuro"]
    og = R["orange"]
    yl = R["yellow"]

    # Heavy oak anvil stump with root flare & iron retaining band (x=7..24, y=16..28)
    c.rect(8, 17, 23, 27, wd[3])
    c.poly([(8, 24), (5, 28), (10, 28)], wd[3])
    c.poly([(23, 24), (26, 28), (21, 28)], wd[2])
    for bx, bcol in ((9, cd[4]), (12, wd[2]), (15, wd[4]), (18, dw[2]), (21, wd[2])):
        c.vline(bx, 18, 27, bcol)
    c.hline(8, 23, 21, st[2])  # Iron hoop around stump
    c.ellipse(15.5, 17, 7.8, 2.5, cd[5])

    # Classic forged steel blacksmith anvil spiked onto stump (x=5..26, y=8..18)
    # Flared anvil foot & narrow waist
    c.rect(10, 15, 21, 17, kr[3])
    c.hline(10, 21, 15, st[3])
    c.rect(12, 12, 19, 14, kr[2])
    # Pointed conical horn on left (x=4..11, y=9..12)
    c.poly([(4, 10), (11, 8), (11, 13)], st[4])
    c.line(5, 10, 11, 9, st[5])
    # Flat sunlit 3/4 anvil working face & hardy heel on right (x=10..25, y=8..11)
    c.poly([(11, 8), (24, 8), (25, 11), (10, 11)], st[5])
    c.hline(11, 24, 8, st[6])
    c.hline(10, 25, 11, st[3])
    c.px(22, 9, kr[1])  # Square hardy hole

    # Glowing orange-hot sword blade blank held across anvil face + blacksmith hammer
    c.line(13, 10, 19, 9, og[4])
    # Cross-peen hammer resting on right heel / stump
    c.line(19, 13, 23, 17, cd[5])
    c.rect(17, 12, 19, 13, st[4])

    # Iron blacksmith tongs leaning against front-left of stump
    c.line(7, 17, 10, 28, st[3])
    c.line(8, 17, 11, 28, st[4])

    c.shadow_under(5, 26, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])

    # Post-outline glowing white-hot blade blank highlights
    c.px_if_opaque(14, 10, R["cream"][6])
    c.px_if_opaque(15, 10, yl[5])
    c.px_if_opaque(17, 9, og[5])
    return c


# ---------------------------------------------------------------------------
# 3. wf-w01-crf-saw (4x2 = 64x32, Class B)
# Heavy timber logging trestle holding a massive felled cedar trunk and two-handed lumberjack saw.
# ---------------------------------------------------------------------------
def make_crf_saw() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sw = R["straw"]
    st = R["steel"]

    # Golden sawdust mound beneath center saw cut (cx=32, cy=27)
    c.ellipse(32, 27, 6, 2, sw[4])
    c.ellipse(31, 26.5, 3.5, 1.2, sw[5])

    # Twin heavy X-frame logging sawhorse trestles + connecting stretcher beam (y=16..28)
    c.hline(12, 51, 22, wd[2])
    for tx in (14, 48):
        c.line(tx - 4, 15, tx + 4, 28, wd[3])
        c.line(tx - 3, 15, tx + 5, 28, cd[4])
        c.line(tx + 4, 15, tx - 4, 28, wd[3])
        c.line(tx + 3, 15, tx - 5, 28, cd[4])

    # Massive felled frontier cedar trunk cradled horizontally (x=6..57, y=9..19)
    c.rect(7, 9, 57, 19, wd[3])
    c.rect(7, 9, 57, 12, cd[3])   # Sunlit upper bark ridge
    c.hline(7, 57, 9, cd[4])
    c.hline(7, 57, 19, dw[1])
    # Furrowed cedar bark streaks & branch knot
    for gy, gcol in ((11, wd[4]), (14, dw[2]), (16, wd[2])):
        for gx in range(10, 55, 7):
            c.hline(gx, gx + 4, gy, gcol)
    # Bright concentric growth-ring heartwood face on left cut end (cx=7, cy=14, rx=2.5, ry=5)
    c.ellipse(7, 14, 2.5, 5, cd[5])
    c.ellipse(7, 14, 1.4, 3, cd[6])
    c.px(7, 14, cd[3])
    # Rounded dark bark end on right
    c.ellipse(57, 14, 2, 4.8, wd[2])

    # V-shaped saw kerf cut halfway down trunk at x=31..33 + gleaming two-man crosscut saw!
    c.rect(31, 9, 32, 14, cd[5])
    # Diagonal wide steel saw blade cutting from upper-left (27, 4) through kerf (32, 13) to lower-right (37, 23)
    c.line(27, 5, 37, 23, st[5])
    c.line(28, 5, 38, 23, st[4])
    c.line(28, 6, 37, 24, st[6])  # Toothed lower saw edge
    # Twin upright wooden lumberjack saw handles at both ends
    c.line(26, 6, 29, 3, cd[6])
    c.line(37, 25, 40, 22, cd[5])

    c.shadow_under(8, 55, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(30, 9, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 4. wf-w01-crf-whl (2x4 = 32x64, Class C)
# Weathered oak frontier mill waterwheel dripping sparkling cyan stream droplets over mossy paddles.
# ---------------------------------------------------------------------------
def make_crf_whl() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sn = R["stone"]
    ms = R["moss"]
    gl = R["glass"]
    tl = R["teal"]
    st = R["steel"]

    # Lower stone millrace basin & foamy cyan stream pool at base (x=3..28, y=51..60)
    c.rect(4, 52, 27, 59, sn[3])
    c.hline(4, 27, 52, sn[5])
    c.rect(6, 54, 25, 58, gl[3])
    c.hline(7, 24, 55, gl[5])
    c.rect(5, 57, 8, 59, ms[3])

    # Rear stone wheelhouse wall pier on left
    c.rect(4, 14, 9, 52, sn[2])
    for sy in range(18, 50, 5):
        c.hline(4, 9, sy, sn[1])
    c.rect(5, 24, 8, 28, ms[3])

    # Foreshortened 3/4 Oak Mill Waterwheel (cx=17, cy=33, rx=8, ry=18)
    # Far wheel rim (x-shifted left) + Near wheel rim (x-shifted right) connected by mossy bucket paddles
    c.ellipse_ring(14, 33, 7, 17, wd[2], 64)
    c.ellipse_ring(19, 33, 7, 17, cd[4], 64)
    # Wheel spokes radiating from iron axle hub
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        x_end = int(round(19 + 6.5 * math.cos(rad)))
        y_end = int(round(33 + 16.0 * math.sin(rad)))
        c.line(19, 33, x_end, y_end, wd[3])

    # Horizontal wooden paddles across wheel perimeter + green moss & cascading cyan water!
    for py in (17, 22, 27, 33, 39, 44, 49):
        t = abs(py - 33) / 17.0
        dx = int(round(6.5 * math.sqrt(max(0.0, 1.0 - t * t))))
        px_front = 17 + (dx if py != 33 else 7)
        c.rect(px_front - 5, py - 1, px_front, py, cd[4])
        c.hline(px_front - 5, px_front, py - 1, cd[5])
        if py in (27, 39, 44):
            c.px(px_front - 4, py, ms[4])  # Mossy wet paddle edge
        # Cascading cyan water pouring off front paddles
        c.vline(px_front, py, min(55, py + 4), gl[4])
        c.px(px_front - 1, py + 1, gl[5])

    # Front timber A-frame axle bearing post & iron hub (x=17..26, y=31..53)
    c.line(20, 33, 17, 52, wd[3])
    c.line(21, 33, 24, 52, cd[4])
    c.rect(18, 32, 21, 34, st[4])

    # Overhead wooden flume sluice trough pouring cyan stream onto top of wheel (x=3..18, y=5..14)
    c.rect(3, 6, 17, 10, wd[3])
    c.hline(3, 17, 6, cd[5])
    c.hline(4, 17, 7, gl[4])
    # Waterfall arc spilling from flume mouth (x=16..21, y=7..17)
    c.poly([(16, 7), (19, 8), (21, 16), (17, 16)], gl[4])
    c.vline(18, 8, 16, gl[5])

    c.shadow_under(4, 28, 59, 60, sn[1])
    c.outline_silhouette(dw[0])

    # Post-outline sparkling water foam & droplet glints
    for wx, wy, wcol in (
        (18, 9, R["white"][6]), (19, 13, gl[6]), (23, 29, gl[6]),
        (24, 35, R["white"][6]), (22, 46, gl[6]), (18, 55, R["white"][6]), (12, 56, tl[5]),
    ):
        c.px_if_opaque(wx, wy, wcol)
    return c


# ---------------------------------------------------------------------------
# 5. wf-w01-crf-crt (2x2 = 32x32, Class B)
# Iron-strapped wooden frontier minecart loaded with glittering sapphire ore chunks and pickaxe.
# ---------------------------------------------------------------------------
def make_crf_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    kr = R["kuro"]
    sn = R["stone"]
    bl = R["blue"]
    gl = R["glass"]
    yl = R["yellow"]

    # Short iron rail & timber sleeper ties under cart wheels (y=26..28)
    c.hline(4, 27, 27, wd[2])
    c.hline(3, 28, 26, st[3])

    # Heaped raw stone & glittering sapphire/amber ore chunks rising out of minecart top (x=7..24, y=5..13)
    c.ellipse(15.5, 11, 8, 3.5, sn[3])
    # Faceted sapphire crystal clusters & amber nugget
    c.poly([(9, 12), (11, 7), (14, 12)], bl[3])
    c.vline(11, 8, 11, bl[5])
    c.poly([(14, 12), (17, 5), (20, 12)], bl[4])
    c.vline(16, 6, 11, gl[5])
    c.poly([(19, 12), (22, 8), (24, 12)], sn[4])
    c.rect(20, 9, 21, 11, R["orange"][4])

    # 3/4 Flared trapezoidal oak-and-iron minecart body (x=5..26, y=11..23)
    c.hline(5, 26, 11, st[4])  # Top steel rim collar
    c.poly([(5, 12), (26, 12), (24, 22), (7, 22)], wd[3])
    c.hline(6, 25, 16, cd[4])  # Plank seam highlight
    # Riveted vertical iron reinforcing straps
    for sx in (7, 15, 23):
        c.vline(sx, 12, 22, kr[3])
        c.px(sx, 13, st[5])
        c.px(sx, 20, st[4])

    # Twin flanged cast-iron rail wheels at base (cx=10 & 21, cy=24)
    for wcx in (10, 21):
        c.ellipse(wcx, 24, 2.8, 2.8, kr[2])
        c.ellipse(wcx, 24, 1.8, 1.8, st[4])
        c.px(wcx, 24, yl[4])

    # Steel miner's pickaxe leaning against front-right corner (x=21..28, y=13..28)
    c.line(25, 15, 22, 27, cd[5])
    c.poly([(21, 14), (25, 14), (29, 17), (25, 16)], st[5])

    c.shadow_under(4, 27, 28, 29, sn[1])
    c.outline_silhouette(kr[0])

    # Post-outline sapphire crystal & amber ore glints
    c.px_if_opaque(16, 6, R["white"][6])
    c.px_if_opaque(17, 8, gl[6])
    c.px_if_opaque(11, 8, gl[6])
    c.px_if_opaque(20, 9, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. wf-w01-crf-tan (2x3 = 32x48, Class B)
# Timber frontier hunter frame stretching a tanned hide tightly with perimeter leather thongs.
# ---------------------------------------------------------------------------
def make_crf_tan() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    cr = R["cream"]
    sw = R["straw"]

    # Notched timber skid feet & tall lashed peeled-cedar rectangular stretching frame (x=4..27, y=5..43)
    c.rect(4, 41, 9, 43, wd[2])
    c.rect(22, 41, 27, 43, wd[2])
    for px0 in (5, 25):
        c.rect(px0, 5, px0 + 1, 42, wd[3])
        c.vline(px0, 5, 42, cd[5])
    c.rect(4, 7, 27, 8, cd[5])    # Upper crossbar
    c.rect(4, 37, 27, 38, cd[4])  # Lower crossbar
    # Rope lashings at all 4 frame corners
    for lx, ly in ((5, 7), (25, 7), (5, 37), (25, 37)):
        c.rect(lx, ly - 1, lx + 1, ly + 1, sw[4])

    # Taut stretched hourglass golden-tan deer hide suspended inside frame (x=9..22, y=12..33)
    # Radiating rawhide lacing thongs tying hide corners/edges to timber frame first
    thongs = [
        (10, 12, 7, 8), (15, 13, 15, 8), (21, 12, 24, 8),
        (10, 18, 7, 17), (9, 23, 7, 23), (10, 28, 7, 29),
        (21, 18, 24, 17), (22, 23, 24, 23), (21, 28, 24, 29),
        (10, 33, 7, 36), (15, 32, 15, 36), (21, 33, 24, 36),
    ]
    for x0, y0, x1, y1 in thongs:
        c.line(x0, y0, x1, y1, cr[4])

    # Stretched hide silhouette with natural curved leg tabs & warm suede center gradient
    c.poly([(9, 12), (13, 14), (18, 14), (22, 12), (20, 22), (22, 33), (18, 31), (13, 31), (9, 33), (11, 22)], ch[4])
    c.poly([(11, 14), (18, 15), (18, 30), (12, 30)], ch[5])
    c.poly([(12, 16), (16, 16), (16, 28), (12, 28)], ch[6])

    # Bone/steel hide-fleshing scraper tool resting on lower cross-rail
    c.hline(13, 18, 37, R["steel"][5])
    c.hline(11, 12, 37, cr[6])

    c.shadow_under(4, 27, 43, 44, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 7. wf-w01-crf-kil (3x3 = 48x48, Class B)
# Beehive-shaped clay-and-stone charcoal burning kiln venting pale smoke over a glowing fire-door.
# ---------------------------------------------------------------------------
def make_crf_kil() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ea = R["earth"]
    sl = R["soil"]
    br = R["brick"]
    sn = R["stone"]
    kr = R["kuro"]
    cn = R["concrete"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]

    # Soft pale smoke puffs rising from top vent flue (x=22..29, y=3..10)
    c.ellipse(24, 8, 2.5, 1.8, cn[5])
    c.ellipse(26, 5, 2.2, 1.6, cn[6])

    # Beehive-shaped baked-clay & earth dome body (x=7..40, y=11..41)
    for y in range(11, 41):
        t = (y - 11) / 29.0
        half_w = int(round(5 + 11.5 * math.sin(t * math.pi * 0.52)))
        cx_row = 23.5
        xl = int(round(cx_row - half_w))
        xr = int(round(cx_row + half_w))
        for x in range(xl, xr + 1):
            nx = (x - cx_row) / max(1, half_w)
            # Warm top-left sunlight across spherical clay dome
            if y < 16 and nx < 0.3:
                col = ea[5]
            elif nx < -0.25:
                col = ea[4]
            elif nx < 0.35:
                col = ea[3] if (y // 5) % 2 == 0 else sl[3]
            else:
                col = sl[2]
            c.px(x, y, col)
        # Clay coil seam bands every 6px
        if y in (17, 23, 29):
            c.hline(xl + 1, xr - 1, y, sl[2])

    # Top clay chimney collar around smoke vent (cx=23.5, cy=11)
    c.ellipse(23.5, 11, 4.5, 1.8, br[4])
    c.ellipse(23.5, 11, 2.8, 1.0, kr[1])

    # Fieldstone retaining base ring around bottom of clay dome (y=36..42)
    for sx in range(8, 39, 5):
        c.ellipse(sx + 1.5, 40, 2.8, 2.2, sn[3] if sx < 26 else sn[2])
        c.px(sx + 1, 39, sn[5])

    # Arched stone-and-brick front stoking tunnel glowing with burning charcoal embers (x=18..29, y=28..42)
    c.poly([(18, 42), (18, 31), (21, 28), (26, 28), (29, 31), (29, 42)], sn[4])
    c.poly([(20, 42), (20, 32), (22, 30), (25, 30), (27, 32), (27, 42)], kr[1])
    # Glowing red-orange charcoal bed inside stoking door
    c.ellipse(23.5, 39, 3.2, 2.2, rd[3])
    c.ellipse(23.5, 39.5, 2.2, 1.4, og[4])

    # Small pile of finished black charcoal chunks beside kiln door on right (x=33..41, y=39..43)
    c.ellipse(37, 41.5, 4, 2, kr[2])
    c.px(36, 40, kr[3])
    c.px(38, 41, kr[1])

    c.shadow_under(7, 42, 42, 44, sn[1])
    c.outline_silhouette(sl[0])

    # Post-outline bright charcoal fire glow inside kiln mouth
    c.px_if_opaque(23, 39, R["cream"][6])
    c.px_if_opaque(24, 39, yl[5])
    c.px_if_opaque(22, 40, og[5])
    c.px_if_opaque(25, 40, og[5])
    return c


# ---------------------------------------------------------------------------
# 8. wf-w01-crf-api (3x2 = 48x32, Class B)
# Slatted cedar bench holding three shingled wooden frontier beehives dripping golden honey.
# ---------------------------------------------------------------------------
def make_crf_api() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    md = R["midori"]
    sw = R["straw"]
    yl = R["yellow"]
    og = R["orange"]

    # Low slatted cedar apiary bench & four sturdy legs (x=4..43, y=21..28)
    c.poly([(5, 21), (42, 21), (43, 24), (4, 24)], cd[4])
    c.hline(5, 42, 21, cd[5])
    c.rect(4, 24, 43, 25, wd[3])
    for lx in (6, 18, 29, 40):
        c.rect(lx, 26, lx + 1, 28, wd[2])

    # Three distinct frontier wooden/skep beehives sitting side-by-side (y=7..22)
    hives = [
        (6, 15, cr, cd),   # Left: Cream painted box hive with cedar roof
        (19, 28, sw, md),  # Center: Golden straw-banded hive with forest-green roof
        (32, 41, cd, wd),  # Right: Natural cedar hive with dark oak shingle roof
    ]
    for x0, x1, body_r, roof_r in hives:
        mid = (x0 + x1) // 2
        # Hive brood box super
        c.rect(x0 + 1, 12, x1 - 1, 22, body_r[4])
        c.vline(x0 + 1, 12, 22, body_r[5])
        c.hline(x0 + 1, x1 - 1, 16, body_r[3])  # Super box seam
        # Landing board & dark bee entrance slot + golden honey drip!
        c.hline(x0 + 1, x1 - 1, 21, cd[5])
        c.hline(mid - 1, mid + 1, 20, dw[0])
        c.px(mid + 2, 21, yl[4])
        c.px(mid + 2, 22, og[4])
        # Pitched 3/4 gable shingle roof over hive
        c.poly([(mid, 7), (x1, 12), (x0, 12)], roof_r[4])
        c.line(mid, 7, x0, 12, roof_r[5])

    # Tiny hovering golden honeybees near hive entrances (self-contained inside silhouette or touching roof)
    c.px(16, 14, yl[5])
    c.px(17, 14, dw[1])
    c.px(30, 13, yl[5])
    c.px(31, 13, dw[1])

    c.shadow_under(5, 42, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])

    # Post-outline golden honey drips & bee highlights
    c.px_if_opaque(12, 21, yl[5])
    c.px_if_opaque(25, 21, yl[5])
    c.px_if_opaque(38, 21, yl[5])
    c.px_if_opaque(16, 14, yl[5])
    c.px_if_opaque(30, 13, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. wf-w01-crf-grn (2x2 = 32x32, Class B)
# Treadle-powered circular stone grindstone wheel mounted in an oak frame with water drip tin.
# ---------------------------------------------------------------------------
def make_crf_grn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sn = R["stone"]
    cr = R["cream"]
    st = R["steel"]
    gl = R["glass"]

    # Rear oak legs & water trough belly under wheel
    c.rect(7, 16, 8, 27, wd[2])
    c.rect(22, 16, 23, 27, wd[2])
    c.rect(9, 17, 21, 20, wd[2])

    # Thick 3/4 circular sandstone grinding wheel (back edge cx=16, front sunlit stone face cx=14.5, cy=13, r=6.5)
    c.ellipse(16, 13, 6.5, 6.5, sn[3])
    c.ellipse(14.5, 13, 6.5, 6.5, cr[3])
    c.ellipse(14.5, 13, 5.2, 5.2, sn[5])
    c.px(13, 10, cr[5])

    # Front oak trestle frame beam & front splayed legs (x=4..26, y=15..28)
    c.rect(4, 15, 26, 17, cd[4])
    c.hline(4, 26, 15, cd[5])
    c.line(6, 17, 5, 28, cd[4])
    c.line(7, 17, 6, 28, wd[3])
    c.line(23, 17, 24, 28, cd[4])
    c.line(24, 17, 25, 28, wd[3])

    # Iron axle crank & angled wooden foot treadle pedal linked by steel connecting rod
    c.rect(14, 12, 16, 14, st[4])
    c.line(15, 14, 17, 25, st[3])     # Crank pitman rod
    c.line(9, 27, 19, 25, cd[5])      # Foot treadle plank

    # Upright iron support rod & tin water-drip can suspended above wheel right (x=20..25, y=4..14)
    c.vline(24, 6, 15, wd[3])
    c.hline(20, 24, 6, wd[4])
    c.rect(19, 4, 22, 8, st[4])
    c.vline(19, 4, 8, st[6])
    c.px(19, 9, gl[5])                # Water drop dripping onto wheel rim

    c.shadow_under(4, 26, 28, 29, sn[1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(19, 9, gl[6])
    return c


# ---------------------------------------------------------------------------
# 10. wf-w01-crf-ore (2x2 = 32x32, Class B, decal=True)
# Flat scatter of raw metallic iron chunks and glinting mineral pebbles on rocky trail.
# ---------------------------------------------------------------------------
def make_crf_ore() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    sn = R["stone"]
    pv = R["pavement"]
    st = R["steel"]
    ib = R["ibushi"]
    bl = R["blue"]
    gl = R["glass"]
    yl = R["yellow"]

    # Flat ground decal: crushed gravel & mineral dust bed (NO 3D thickness, NO drop shadow, NO ink ring)
    c.ellipse(15.5, 16.5, 10, 6.5, pv[2])
    c.ellipse(14.5, 16, 7.5, 4.8, sn[3])
    c.ellipse(18, 17.5, 5.5, 3.5, pv[3])

    # Angular metallic iron-ore nuggets scattered flat across gravel
    nuggets = [
        (9, 15, 2.5, 1.8, ib[2], st[4]),
        (14, 19, 2.8, 1.8, st[2], st[5]),
        (20, 14, 2.5, 1.7, ib[2], st[4]),
        (22, 19, 2.2, 1.5, st[2], ib[5]),
        (13, 12, 2.0, 1.4, ib[3], st[5]),
    ]
    for nx, ny, rx, ry, base_c, hi_c in nuggets:
        c.ellipse(nx, ny, rx, ry, base_c)
        c.px(int(nx - 1), int(ny - 1), hi_c)

    # Glinting blue crystal mineral shards & golden pyrite flecks
    c.rect(15, 14, 17, 16, bl[4])
    c.px(15, 14, gl[6])
    c.rect(10, 18, 11, 19, bl[3])
    c.px(10, 18, gl[5])
    c.px(18, 17, yl[5])
    c.px(19, 17, yl[3])
    c.px(24, 16, sn[4])
    c.px(6, 17, sn[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wf-w01-crf-frg", 3, 3, "Class B", make_crf_frg),
    ("wf-w01-crf-anv", 2, 2, "Class B", make_crf_anv),
    ("wf-w01-crf-saw", 4, 2, "Class B", make_crf_saw),
    ("wf-w01-crf-whl", 2, 4, "Class C", make_crf_whl),
    ("wf-w01-crf-crt", 2, 2, "Class B", make_crf_crt),
    ("wf-w01-crf-tan", 2, 3, "Class B", make_crf_tan),
    ("wf-w01-crf-kil", 3, 3, "Class B", make_crf_kil),
    ("wf-w01-crf-api", 3, 2, "Class B", make_crf_api),
    ("wf-w01-crf-grn", 2, 2, "Class B", make_crf_grn),
    ("wf-w01-crf-ore", 2, 2, "Class B (decal)", make_crf_ore),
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
        "WF01 Wild Frontier - Batch wf01_b05 Highland Smithy, Waterwheel, Kiln & Crafts (4x QA | fable-city.json)",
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

    verify_against_catalog("wf01_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
