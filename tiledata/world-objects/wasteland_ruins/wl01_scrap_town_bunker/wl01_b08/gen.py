#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl01_b08.

World: wasteland_ruins / Wave: wl01_scrap_town_bunker / Batch: wl01_b08
Title: 레이더 약탈단 아지트·감옥 (10)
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

    def outline_opaque(self, col: RGBA) -> None:
        """Add a 4-connected 1px non-black colored outline around existing opaque pixels."""
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    if (
                        (x > 0 and snap[y, x - 1] == 255)
                        or (x + 1 < self.w and snap[y, x + 1] == 255)
                        or (y > 0 and snap[y - 1, x] == 255)
                        or (y + 1 < self.h and snap[y + 1, x] == 255)
                    ):
                        self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wl-w01-rdr-cag — 48x48px (3x3, Class A)
# 가시 철창 포로 감옥 — Welded rebar prison cage topped with coiled barbed wire.
# ---------------------------------------------------------------------------
def make_rdr_cag() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    pav = R["pavement"]
    yel = R["yellow"]

    # Heavy rusted iron & concrete cage floor pan (3/4 plane y=33..45)
    c.rect(5, 33, 42, 45, ink[0])
    c.rect(6, 34, 41, 41, pav[1])
    # Dirty straw & tin bowl inside prisoner cell floor
    for sx, sy in ((11, 37), (12, 38), (14, 37), (13, 39), (15, 38), (10, 39)):
        c.px(sx, sy, yel[2])
        c.px(sx + 1, sy, yel[3])
    c.ellipse(32, 38, 2.5, 1.5, ink[0])
    c.ellipse(32, 38, 1.6, 0.9, stl[4])
    # Front base sill of cage floor
    c.rect(6, 42, 41, 44, cha[2])
    c.hline(6, 41, 42, stl[3])

    # Back rebar bars (darker, recessed at y=10..34)
    for bx in range(9, 40, 5):
        c.vline(bx, 10, 34, kur[1])
        c.vline(bx + 1, 10, 34, cha[1])
    c.hline(7, 40, 22, kur[2])

    # Side 3/4 depth bars connecting back to front on left & right
    for sy in (13, 25, 36):
        c.line(6, sy + 4, 9, sy, cha[2])
        c.line(41, sy + 4, 38, sy, cha[2])

    # Distinct 3/4 flat ceiling grid plane (x=5..42, y=9..16)
    c.frame(5, 9, 42, 16, ink[0])
    c.hline(6, 41, 10, stl[4])
    c.hline(6, 41, 12, cha[3])
    c.hline(6, 41, 15, stl[5])
    for gx in range(9, 40, 5):
        c.vline(gx, 10, 15, stl[3])

    # Corner steel angle-iron posts (back & front)
    for px_c in (5, 40):
        c.rect(px_c, 9, px_c + 2, 45, ink[0])
        c.vline(px_c + 1, 10, 44, stl[4] if px_c == 5 else stl[3])

    # Front rebar prison bars & central hinged cell door (y=15..43)
    for fx in (10, 14, 19, 24, 28, 33, 37):
        c.vline(fx - 1, 16, 42, ink[0])
        c.vline(fx, 16, 42, stl[4] if fx % 2 == 0 else cha[4])
        c.px(fx, 17, stl[5])
    # Door frame & horizontal welded rebar braces
    c.rect(18, 16, 29, 17, stl[3])
    c.hline(6, 41, 29, ink[0])
    c.hline(6, 41, 30, cha[4])
    # Heavy rusted padlock plate & brass/iron shackle on door (x=26..30, y=27..33)
    c.rect(26, 27, 30, 33, ink[0])
    c.rect(27, 29, 29, 32, cha[5])
    c.px(27, 29, cha[7])
    c.px(28, 28, stl[5])

    # Coiled razor barbed wire crowning the top perimeter (y=3..10)
    for cx_w in range(8, 41, 5):
        c.ellipse(cx_w, 7, 3.0, 3.2, ink[0])
        c.ellipse(cx_w, 7, 2.1, 2.2, None)
        c.px(cx_w - 2, 6, stl[5])
        c.px(cx_w - 1, 4, stl[6])
        c.px(cx_w, 4, stl[5])
        c.px(cx_w + 1, 5, stl[4])
        c.px(cx_w + 2, 7, cha[4])
        # Sharp 1px razor barbs sticking out
        c.px(cx_w - 1, 3, stl[6])
        c.px(cx_w + 2, 4, cha[5])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w01-rdr-tot — 32x48px (2x3, Class A)
# 고철 해골 토템 기둥 — Intimidating raider totem pole with scrap spikes and faded banner.
# ---------------------------------------------------------------------------
def make_rdr_tot() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    crm = R["cream"]
    yel = R["yellow"]

    # Weighted rubber tire & concrete rubble base (y=38..46)
    c.ellipse(15.5, 42.5, 9.5, 3.5, ink[0])
    c.ellipse(15.5, 42.0, 8.5, 2.6, kur[2])
    c.ellipse(15.5, 40.5, 8.2, 2.8, ink[0])
    c.ellipse(15.5, 40.2, 7.2, 2.0, kur[3])
    for tx in range(9, 23, 3):
        c.vline(tx, 41, 43, ink[0])

    # Central welded iron & timber totem mast (x=13..18, y=10..41)
    c.rect(13, 10, 18, 41, ink[0])
    c.vline(14, 11, 40, stl[4])
    c.vline(15, 11, 40, cha[4])
    c.vline(16, 11, 40, cha[3])
    c.vline(17, 11, 40, cha[1])

    # Horizontal rebar cross-beam holding war banner (x=4..27, y=15..18)
    c.rect(4, 15, 27, 18, ink[0])
    c.hline(5, 26, 16, stl[5])
    c.hline(5, 26, 17, cha[3])

    # Jutting scrap spikes & rusted half-sawblade welded to mast
    # Upper-left & mid-right spikes
    c.line(13, 21, 5, 13, ink[0])
    c.line(13, 22, 6, 14, stl[5])
    c.line(18, 22, 26, 14, ink[0])
    c.line(18, 23, 25, 15, cha[5])
    # Lower spikes
    c.line(13, 32, 6, 27, ink[0])
    c.line(13, 33, 7, 28, stl[4])
    c.line(18, 31, 25, 26, ink[0])
    c.line(18, 32, 24, 27, cha[4])

    # Jagged circular saw-blade plate bolted at center (cx=15.5, cy=18)
    c.ellipse(15.5, 18, 4.5, 4.5, ink[0])
    c.ellipse(15.5, 18, 3.5, 3.5, stl[4])
    c.px(14, 16, stl[6])
    c.px(15, 18, cha[3])

    # Tattered crimson raider war banner hanging below crossbar (x=8..23, y=18..36)
    for y in range(18, 36):
        for x in range(9, 23):
            # Ragged torn V-notches at bottom hem
            hem = 34 - ((x * 5) % 4)
            if y <= hem:
                if x in (9, 22) or y == hem:
                    col = ink[0]
                elif x < 13:
                    col = red[3]
                elif x < 18:
                    col = mpl[3]
                else:
                    col = mpl[2]
                c.px(x, y, col)
    # Painted bone-white skull/cross emblem on banner front
    c.rect(14, 23, 17, 25, yel[4])
    c.px(14, 24, ink[0])
    c.px(17, 24, ink[0])
    c.line(12, 27, 19, 29, yel[3])
    c.line(19, 27, 12, 29, yel[3])

    # Crowned horned wasteland skull & scrap metal horns at top (y=2..14)
    # Sweeping rusted scrap-blade horns left & right
    c.line(11, 8, 4, 3, ink[0])
    c.line(11, 9, 5, 4, cha[6])
    c.line(11, 10, 6, 6, cha[4])
    c.line(20, 8, 27, 3, ink[0])
    c.line(20, 9, 26, 4, cha[5])
    c.line(20, 10, 25, 6, cha[3])

    # Bleached animal/humanoid skull cranium (x=11..20, y=4..13)
    c.ellipse(15.5, 7.5, 4.8, 4.2, ink[0])
    c.ellipse(15.5, 7.5, 3.8, 3.2, crm[4])
    c.ellipse(14.8, 6.5, 2.4, 1.8, crm[6])
    # Jaw & teeth
    c.rect(13, 10, 18, 13, ink[0])
    c.rect(14, 10, 17, 12, yel[4])
    c.px(15, 12, ink[0])
    # Dark hollow eye sockets & nasal cavity
    c.rect(13, 7, 14, 8, ink[0])
    c.rect(17, 7, 18, 8, ink[0])
    c.px(15, 9, ink[1])
    c.px(16, 9, red[4])  # glowing red paint dot on skull brow
    c.px(15, 6, red[4])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w01-rdr-bar — 64x32px (4x2, Class B)
# 철조망 스파이크 방벽 — Angled scrap-metal roadblock bristling with rebar spikes and wire.
# ---------------------------------------------------------------------------
def make_rdr_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    ert = R["earth"]

    # Ground contact shadow across full barricade footprint
    c.rect(3, 27, 60, 29, ink[1])

    # Forward-jutting sharpened rebar pikes angled out from behind & under plates
    spike_specs = [
        (9, 17, 3, 7),
        (17, 15, 13, 4),
        (26, 15, 24, 3),
        (36, 15, 38, 3),
        (46, 15, 50, 4),
        (54, 17, 60, 7),
    ]
    for x0, y0, x1, y1 in spike_specs:
        c.line(x0 - 1, y0, x1 - 1, y1, ink[0])
        c.line(x0 + 1, y0, x1 + 1, y1, ink[0])
        c.line(x0, y0, x1, y1, stl[5] if x0 < 32 else cha[5])
        c.px(x1, y1, stl[6])

    # Rear timber/iron A-frame brace legs visible behind top edge (3/4 depth!)
    for bx in (12, 31, 50):
        c.rect(bx, 10, bx + 3, 27, ink[0])
        c.vline(bx + 1, 11, 26, cha[3])

    # Left & Right corrugated scrap-iron roadblock plates (y=12..27)
    # Left angled corrugated panel (x=5..25, y=12..27)
    c.rect(5, 12, 25, 27, ink[0])
    c.hline(6, 24, 13, ibu[6])  # top bevel edge
    for y in range(14, 27):
        lvl = 5 if (y % 3 == 0) else (3 if (y % 3 == 1) else 2)
        c.hline(6, 24, y, ibu[lvl])
    # Rust blotches on left plate
    c.rect(9, 18, 13, 22, cha[3])
    c.hline(9, 13, 18, cha[5])

    # Right angled rusted highway guardrail panel (x=38..58, y=12..27)
    c.rect(38, 12, 58, 27, ink[0])
    c.hline(39, 57, 13, stl[5])
    for y in range(14, 27):
        col = stl[4] if y in (15, 16, 21, 22) else stl[2]
        c.hline(39, 57, y, col)
    c.rect(46, 16, 53, 23, cha[4])
    c.rect(47, 17, 52, 22, aka[4])

    # Center heavy hazard-striped steel blast shield overlapping both (x=21..42, y=10..28)
    c.rect(21, 10, 42, 28, ink[0])
    # Top thickness plane of center shield (y=11..13)
    c.rect(22, 11, 41, 13, stl[5])
    c.hline(22, 41, 11, stl[6])
    # Diagonal hazard stripes (faded ochre-yellow & dark gunmetal) on front face
    for y in range(14, 28):
        for x in range(22, 42):
            band = ((x + y) // 4) % 2
            if band == 0:
                col = cha[6] if y < 20 else cha[5]
            else:
                col = kur[2] if y < 22 else kur[1]
            c.px(x, y, col)
    # Bolted corner rivets on center shield
    for rx, ry in ((23, 15), (40, 15), (23, 26), (40, 26)):
        c.px(rx, ry, stl[6])

    # Sandbags weighting down the front base left & right (y=23..29)
    for sx in (8, 46):
        c.ellipse(sx + 4, 26.5, 5.5, 2.8, ink[0])
        c.ellipse(sx + 4, 26.2, 4.5, 2.0, yel[2])
        c.hline(sx + 1, sx + 7, 25, ert[4])

    # Tangled barbed-wire coils strung across the upper crest (x=8..55, y=6..12)
    for wx in range(10, 55, 6):
        c.ellipse(wx, 9.5, 3.2, 2.8, ink[0])
        c.ellipse(wx, 9.5, 2.2, 1.8, None)
        c.px(wx - 1, 7, stl[5])
        c.px(wx, 7, stl[6])
        c.px(wx + 2, 8, cha[4])
        c.px(wx + 1, 6, stl[6])  # barb tip

    # Low front spike caltrops jutting forward at ground level
    for fx in (16, 31, 43):
        c.line(fx, 28, fx - 2, 23, ink[0])
        c.line(fx + 1, 28, fx - 1, 23, stl[5])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w01-rdr-flm — 32x48px (2x3, Class A)
# 화염방사기 연료 탱크 — Red pressurized fuel drum cluster with warning stencils.
# ---------------------------------------------------------------------------
def make_rdr_flm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    mpl = R["maple"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    wod = R["wood"]

    # Rusted metal/timber pallet skid at base (y=39..45)
    c.rect(3, 39, 28, 45, ink[0])
    c.rect(4, 40, 27, 42, wod[4])
    c.hline(4, 27, 40, wod[5])
    c.rect(4, 43, 27, 44, wod[2])
    for bx in (7, 15, 23):
        c.rect(bx, 43, bx + 2, 44, ink[0])

    # Helper to draw a pressurized red promethium cylinder in 3/4 view
    def draw_red_tank(cx_i: int, rx_i: int, y_top: int, y_bot: int) -> None:
        for y in range(y_top, y_bot + 1):
            is_rib = y in (y_top + 7, y_bot - 7)
            for x in range(cx_i - rx_i, cx_i + rx_i + 1):
                nx = (x - cx_i) / max(rx_i, 1)
                if abs(nx) >= 0.88:
                    col = ink[0]
                elif nx < -0.4:
                    col = red[3] if not is_rib else aka[5]
                elif nx < 0.0:
                    col = red[4] if not is_rib else red[5]
                elif nx < 0.38:
                    col = mpl[4] if not is_rib else red[3]
                elif nx < 0.7:
                    col = mpl[2]
                else:
                    col = mpl[1]
                c.px(x, y, col)
        # 3/4 elliptical domed tank shoulder & top plane
        c.ellipse(cx_i, y_top, rx_i, 3.0, ink[0])
        c.ellipse(cx_i, y_top, rx_i - 1, 2.2, red[3])
        c.ellipse(cx_i - 1, y_top - 0.3, rx_i - 2.3, 1.3, red[5])

    # Rear-left taller cylinder + Front-right slightly offset cylinder
    draw_red_tank(11, 6, 12, 39)
    draw_red_tank(20, 6, 15, 40)

    # Heavy galvanized steel ratchet straps binding both tanks together
    for sy in (22, 33):
        c.rect(5, sy, 26, sy + 2, ink[0])
        c.hline(6, 25, sy + 1, stl[4])
        c.rect(14, sy, 17, sy + 2, stl[5])  # center buckle

    # Yellow diamond FLAMMABLE hazard stencil on front-right tank (cx=20, cy=27)
    for dy in range(-3, 4):
        span = 3 - abs(dy)
        c.hline(20 - span, 20 + span, 27 + dy, yel[4])
    c.px(20, 26, red[3])
    c.px(20, 27, red[4])
    c.px(19, 27, aka[5])
    # Chipped paint scratch on left tank
    c.vline(9, 25, 29, stl[4])
    c.px(10, 27, stl[5])

    # Brass manifold valves, pressure gauge & twin protective valve cages on top (y=4..15)
    # Left tank valve & regulator gauge
    c.rect(9, 6, 13, 12, ink[0])
    c.rect(10, 7, 12, 11, cha[6])
    c.hline(8, 14, 6, red[4])  # small red handwheel
    # Right tank valve + brass bridge pipe
    c.rect(18, 9, 22, 15, ink[0])
    c.rect(19, 10, 21, 14, cha[6])
    c.rect(12, 8, 20, 10, ink[0])
    c.hline(12, 19, 9, cha[7])
    # Round white pressure gauge dial at (15, 6)
    c.ellipse(15, 6, 2.6, 2.6, ink[0])
    c.ellipse(15, 6, 1.6, 1.6, R["white"][5])
    c.px(15, 6, red[3])

    # Coiled black armored flamethrower hose + brass nozzle hung on right side (x=25..29, y=13..37)
    c.line(21, 11, 27, 15, ink[0])
    c.line(21, 12, 27, 16, kur[3])
    for hy in range(16, 35):
        c.px(27, hy, ink[0])
        c.px(28, hy, kur[2] if hy % 2 == 0 else kur[3])
        c.px(29, hy, ink[0])
    # Igniter nozzle tip hanging at (27, 36)
    c.rect(26, 34, 29, 38, ink[0])
    c.vline(27, 35, 37, cha[6])
    c.px(28, 37, aka[6])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w01-rdr-thr — 48x48px (3x3, Class A)
# 고철 타이어 보스 의자 — Raider warlord throne welded from car seat, gears, and exhaust pipes.
# ---------------------------------------------------------------------------
def make_rdr_thr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    brk = R["brick"]
    mpl = R["maple"]
    yel = R["yellow"]

    # Elevated bolted diamond-plate steel dais platform (3/4 view y=38..46)
    c.rect(5, 38, 42, 45, ink[0])
    c.rect(6, 39, 41, 41, ibu[4])
    c.hline(6, 41, 39, stl[5])
    c.rect(6, 42, 41, 44, cha[2])
    for dx in range(8, 40, 4):
        c.px(dx, 40, stl[6])
        c.px(dx + 1, 43, cha[5])

    # Twin angled V8 chrome/soot exhaust stacks flaring out behind backrest (y=3..28)
    for side in (-1, 1):
        base_x = 24 + side * 8
        for step in range(22):
            sy = 26 - step
            sx = base_x + (side * (step // 3))
            c.rect(sx - 2, sy, sx + 2, sy + 1, ink[0])
            if side == -1:
                c.px(sx - 1, sy, stl[6])
                c.px(sx, sy, stl[5])
                c.px(sx + 1, sy, ibu[3])
            else:
                c.px(sx - 1, sy, stl[5])
                c.px(sx, sy, ibu[4])
                c.px(sx + 1, sy, ibu[2])
            # Perforated heat-shield holes along mid pipe
            if 8 < sy < 20 and sy % 3 == 0:
                c.px(sx, sy, ink[0])
        # Dark soot-blackened flared exhaust mouth at top
        top_x = base_x + side * 7
        c.ellipse(top_x, 4.5, 2.6, 1.6, ink[0])
        c.ellipse(top_x, 4.5, 1.6, 0.9, kur[1])

    # Welded iron cogwheel / gear halo crest crowning behind headrest (cx=23.5, cy=11)
    for ang_deg in range(0, 180, 22):
        rad = math.radians(ang_deg)
        tx = int(round(23.5 - 9.5 * math.cos(rad)))
        ty = int(round(13.0 - 8.5 * math.sin(rad)))
        c.rect(tx - 1, ty - 1, tx + 1, ty + 1, ink[0])
        c.px(tx, ty, cha[5])
    c.ellipse(23.5, 13, 8.2, 7.2, ink[0])
    c.ellipse(23.5, 13, 7.0, 6.0, cha[4])
    c.ellipse(23.5, 13, 5.2, 4.4, cha[2])

    # Tall quilted red-brown leather car bucket backrest (x=16..31, y=10..30)
    c.rect(16, 10, 31, 30, ink[0])
    # Headrest cushion at top (x=18..29, y=8..14)
    c.rect(18, 8, 29, 14, ink[0])
    c.rect(19, 9, 28, 13, brk[4])
    c.hline(19, 28, 9, brk[5])
    # Quilted horizontal pleats on leather backrest
    for y in range(15, 30):
        is_seam = (y - 15) % 4 == 0
        for x in range(17, 31):
            if x in (17, 18) or x in (29, 30):
                # Side bolsters
                col = brk[5] if x < 20 else brk[2]
            else:
                col = mpl[1] if is_seam else (brk[4] if x < 24 else brk[3])
            c.px(x, y, col)
    # Duct-tape X patch over torn upholstery on backrest
    c.line(21, 18, 25, 22, stl[5])
    c.line(25, 18, 21, 22, stl[5])

    # Distinct 3/4 horizontal seat cushion plane (x=15..32, y=28..35) + front skirt (y=35..39)
    c.rect(15, 28, 32, 39, ink[0])
    c.rect(16, 29, 31, 34, brk[5])
    c.hline(16, 31, 29, brk[6])
    c.rect(16, 35, 31, 38, mpl[2])
    c.hline(16, 31, 35, brk[3])

    # Massive stacked rubber truck-tire armrests flanking left (x=7..16) & right (x=31..40)
    for ax in (7, 31):
        for stack_y in (33, 27):
            c.rect(ax, stack_y, ax + 9, stack_y + 6, ink[0])
            # 3/4 tire top sidewall rim
            c.rect(ax + 1, stack_y + 1, ax + 8, stack_y + 2, kur[4])
            # Tire rubber tread front with vertical lugs
            c.rect(ax + 1, stack_y + 3, ax + 8, stack_y + 5, kur[2])
            for lx in range(ax + 2, ax + 8, 2):
                c.vline(lx, stack_y + 3, stack_y + 5, ink[0])
        # Spiked steel hubcap bolted onto top of each tire armrest!
        c.ellipse(ax + 4.5, 27, 3.2, 1.6, ink[0])
        c.ellipse(ax + 4.5, 27, 2.2, 1.0, stl[5])
        c.px(ax + 4, 25, stl[6])

    # Bleached skull trophy bolted to front-left armrest
    c.rect(9, 30, 12, 33, yel[4])
    c.px(9, 31, ink[0])
    c.px(11, 31, ink[0])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w01-rdr-lut — 48x32px (3x2, Class C)
# 약탈품 철제 금고 더미 — Pried-open lockbox piled with salvage crates and chains.
# ---------------------------------------------------------------------------
def make_rdr_lut() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    mid = R["midori"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]

    # Ground shadow
    c.rect(3, 27, 44, 29, ink[1])

    # Back-left: Stenciled olive-drab military ammo/salvage crate (x=3..22, y=9..26)
    c.rect(3, 9, 22, 26, ink[0])
    # Top 3/4 lid plane (y=10..15)
    c.rect(4, 10, 21, 15, mid[5])
    c.hline(4, 21, 10, mid[6])
    c.hline(6, 19, 12, mid[3])
    # Front face of olive crate (y=16..25) with yellow stencil & latches
    c.rect(4, 16, 21, 25, mid[3])
    c.hline(4, 21, 16, mid[4])
    c.hline(7, 15, 20, yel[4])
    c.hline(7, 12, 22, yel[3])
    for lx in (7, 18):
        c.rect(lx, 15, lx + 1, 17, stl[5])

    # Back-right wooden crate tucked behind strongbox (x=26..44, y=7..22)
    c.rect(26, 7, 44, 22, ink[0])
    c.rect(27, 8, 43, 12, ced[4])
    c.hline(27, 43, 8, ced[5])
    c.rect(27, 13, 43, 21, wod[3])
    c.hline(27, 43, 17, wod[1])

    # Foreground center-right: Heavy pried-open iron lockbox / safe (x=15..38, y=11..28)
    # Tilted pried-back steel lid leaning open behind safe mouth (x=16..37, y=6..14)
    c.rect(16, 6, 37, 14, ink[0])
    c.rect(17, 7, 36, 10, kur[5])
    c.hline(17, 36, 7, stl[5])
    c.rect(17, 11, 36, 13, kur[2])  # inner underside of open lid

    # Open interior cavity of lockbox overflowing with gleaming brass caps, gold & red flare!
    c.rect(15, 13, 38, 28, ink[0])
    c.rect(16, 14, 37, 19, kur[1])
    # Pile of loot inside safe cavity
    loot_pixels = [
        (19, 17, cha[6]), (20, 16, cha[7]), (21, 17, yel[5]), (22, 16, cha[6]),
        (23, 15, yel[5]), (24, 16, cha[7]), (25, 17, cha[5]), (26, 15, cha[7]),
        (27, 16, yel[4]), (28, 17, cha[6]), (29, 16, red[4]), (30, 16, red[5]),
        (31, 17, stl[6]), (32, 16, cha[7]), (33, 17, yel[5]), (24, 18, cha[6]),
        (21, 18, cha[5]), (28, 18, yel[5]), (31, 18, cha[6]),
    ]
    for lx, ly, col in loot_pixels:
        c.px(lx, ly, col)

    # Thick front steel wall of lockbox with bent/busted lock dial (y=19..27)
    c.hline(16, 37, 19, stl[5])  # thick front lip top edge
    c.rect(16, 20, 37, 27, kur[3])
    c.frame(17, 21, 36, 26, kur[2])
    # Busted brass combination dial & pry marks
    c.ellipse(26.5, 23.5, 2.5, 2.5, ink[0])
    c.ellipse(26.5, 23.5, 1.5, 1.5, cha[6])
    c.line(23, 19, 25, 22, stl[6])  # bright gouged pry-mark

    # Red steel crowbar resting diagonally across the front-right!
    c.line(34, 16, 43, 28, ink[0])
    c.line(35, 16, 44, 28, red[4])
    c.line(34, 16, 32, 18, red[5])  # hooked crowbar claw

    # Heavy rusty chains draped from left crate across front ground
    chain_pts = [(8, 15), (9, 18), (10, 21), (11, 24), (13, 27), (16, 28), (19, 28)]
    for cx_p, cy_p in chain_pts:
        c.rect(cx_p - 1, cy_p - 1, cx_p + 1, cy_p + 1, ink[0])
        c.px(cx_p, cy_p, cha[5] if (cx_p + cy_p) % 2 == 0 else stl[4])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w01-rdr-fir — 32x32px (2x2, Class C)
# 불타는 드럼통 화덕 — Perforated rusted oil drum glowing with bright embers and flames.
# ---------------------------------------------------------------------------
def make_rdr_fir() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]
    ibu = R["ibushi"]
    asp = R["asphalt"]

    # Ash & warm ember glow reflection ring on ground around drum base
    c.ellipse(15.5, 28, 10.5, 2.8, asp[1])
    c.ellipse(15.5, 28, 8.5, 2.0, cha[2])

    # Cylindrical rusted 55-gallon oil drum (x=8..23, y=12..29)
    for y in range(13, 29):
        is_rib = y in (18, 23)
        for x in range(8, 24):
            nx = (x - 15.5) / 7.8
            if abs(nx) >= 0.88:
                col = ink[0]
            else:
                # Warm firelit + top-left rusted metal shading
                if nx < -0.35:
                    lvl = 5 if not is_rib else 6
                    col = cha[lvl]
                elif nx < 0.25:
                    lvl = 4 if not is_rib else 5
                    col = cha[lvl] if (x + y) % 3 != 0 else ibu[3]
                elif nx < 0.65:
                    col = cha[2] if not is_rib else cha[3]
                else:
                    col = cha[1]
            c.px(x, y, col)

    # Bottom curved rim of drum
    c.ellipse(15.5, 28, 7.6, 2.0, ink[0])
    c.ellipse(15.5, 27.6, 6.6, 1.3, cha[2])

    # Punched draft holes around drum glowing bright orange-red from inside fire!
    ember_holes = [
        (11, 16), (15, 16), (19, 16),
        (10, 20), (13, 20), (17, 20), (21, 20),
        (12, 25), (16, 25), (20, 25),
    ]
    for hx, hy in ember_holes:
        c.px(hx, hy, aka[7] if hy < 22 else red[4])
        c.px(hx + 1, hy, red[3])

    # Open 3/4 elliptical top mouth of drum brimming with glowing coals (y=10..15)
    c.ellipse(15.5, 12.5, 7.8, 2.6, ink[0])
    c.ellipse(15.5, 12.5, 6.8, 1.8, red[3])
    c.ellipse(15.5, 12.5, 5.5, 1.2, aka[6])

    # Charred scrap wood sticks poking out of barrel rim
    c.line(11, 12, 9, 8, ink[0])
    c.line(20, 12, 22, 9, ink[0])
    c.px(10, 9, red[4])
    c.px(21, 10, aka[5])

    # Licking multi-tongue pixel flames rising out of the barrel mouth (y=2..13)
    # Outer dark crimson/ink silhouette + mid red/orange + hot yellow-white core!
    flame_rows = {
        12: (10, 21),
        11: (10, 21),
        10: (10, 20),
        9: (11, 20),
        8: (11, 19),
        7: (12, 19),
        6: (12, 18),
        5: (13, 17),
        4: (14, 16),
        3: (15, 15),
    }
    for fy, (x0, x1) in flame_rows.items():
        for fx in range(x0, x1 + 1):
            dist_edge = min(fx - x0, x1 - fx)
            if dist_edge == 0 and fy < 11:
                col = red[3]
            elif dist_edge <= 1 or fy <= 5:
                col = red[4] if fy < 7 else aka[6]
            elif dist_edge == 2:
                col = aka[7]
            else:
                col = yel[5]
            c.px(fx, fy, col)

    # Secondary side flame tongues & rising sparks!
    c.px(11, 6, red[4])
    c.px(11, 7, aka[6])
    c.px(19, 6, red[4])
    c.px(13, 3, red[4])
    # Floating bright ember sparks
    c.px(10, 3, aka[6])
    c.px(18, 2, aka[7])
    c.px(21, 5, red[4])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w01-rdr-map — 48x48px (3x3, Class A)
# 습격 경로 작전 보드 — Corrugated metal board pinned with route maps and warning signs.
# ---------------------------------------------------------------------------
def make_rdr_map() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    yel = R["yellow"]
    crm = R["cream"]
    red = R["red"]

    # Ground contact shadow (front easel legs + angled rear 3/4 support struts)
    c.rect(5, 42, 42, 45, ink[1])

    # Rear A-frame easel support legs extending back-right/back-left (y=28..42)
    c.line(11, 24, 15, 41, ink[0])
    c.line(12, 24, 16, 41, cha[2])
    c.line(36, 24, 32, 41, ink[0])
    c.line(35, 24, 31, 41, cha[2])

    # Main front welded rebar posts (x=6..8 and x=39..41, y=5..45)
    for px_p in (6, 39):
        c.rect(px_p, 5, px_p + 2, 45, ink[0])
        c.vline(px_p + 1, 6, 44, stl[4] if px_p == 6 else cha[4])

    # Top cantilevered overhang rain-hood strip (3/4 top plane y=4..8!)
    c.rect(5, 4, 42, 8, ink[0])
    c.rect(6, 5, 41, 6, ibu[5])
    c.hline(6, 41, 5, stl[6])
    c.hline(6, 41, 7, cha[3])

    # Corrugated metal backing board (x=8..39, y=8..35)
    c.rect(8, 8, 39, 35, ink[0])
    for x in range(9, 39):
        lvl = 4 if (x % 3 == 0) else (3 if (x % 3 == 1) else 2)
        c.vline(x, 9, 34, ibu[lvl])
    # Rust patches along lower edge of corrugated board
    c.rect(9, 31, 14, 34, cha[3])
    c.rect(33, 30, 38, 34, cha[3])

    # Bottom chalk/marker tray ledge sticking forward in 3/4 view (y=34..37)
    c.rect(7, 34, 40, 37, ink[0])
    c.hline(8, 39, 35, stl[5])
    c.hline(8, 39, 36, cha[3])

    # Pinned large yellowed wasteland sector raid map on left-center (x=11..28, y=11..30)
    c.rect(11, 11, 28, 30, ink[0])
    c.rect(12, 12, 27, 29, yel[4])
    c.hline(12, 27, 12, crm[5])
    # Drawn highway grid lines & terrain contours on map
    c.hline(13, 26, 19, yel[2])
    c.vline(19, 13, 28, yel[2])
    c.line(13, 26, 25, 14, cha[4])
    # Red raid route arrows & X target markers!
    c.line(14, 25, 22, 17, red[3])
    c.rect(22, 15, 24, 17, red[4])  # X target stronghold
    c.px(23, 16, yel[5])
    c.px(15, 15, red[3])  # red magnet pin
    c.px(26, 13, red[3])

    # Diamond/triangular yellow road warning sign bolted to upper-right (x=30..37, y=11..19)
    for dy in range(-4, 5):
        span = 4 - abs(dy)
        c.hline(33 - span, 33 + span, 15 + dy, ink[0])
        if span >= 1:
            c.hline(33 - span + 1, 33 + span - 1, 15 + dy, cha[7])
    c.vline(33, 13, 15, ink[0])
    c.px(33, 17, ink[0])

    # Smaller torn bounty photo / note pinned with a combat dagger at lower-right (x=29..37, y=22..31)
    c.rect(29, 22, 36, 30, ink[0])
    c.rect(30, 23, 35, 29, crm[4])
    c.rect(31, 24, 34, 26, ibu[2])
    c.line(30, 24, 35, 28, red[3])  # red slash across target!
    # Dagger handle jutting out at (35, 22)
    c.line(34, 23, 37, 20, stl[6])
    c.rect(36, 19, 38, 21, cha[5])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w01-rdr-chn — 32x48px (2x3, Class A)
# 족쇄 걸린 쇠사슬 기둥 — Heavy iron mooring post draped with thick rusty chains.
# ---------------------------------------------------------------------------
def make_rdr_chn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    con = R["concrete"]

    # Cracked concrete mooring block embedded in floor (3/4 view y=36..45)
    c.rect(5, 36, 26, 45, ink[0])
    c.rect(6, 37, 25, 40, con[3])
    c.hline(6, 25, 37, con[4])
    c.rect(6, 41, 25, 44, con[1])
    # Crack line on concrete plinth
    c.line(9, 38, 12, 43, ink[1])

    # Base flange collar & 4 anchor bolts on concrete pad
    c.ellipse(15.5, 37.5, 6.2, 2.5, ink[0])
    c.ellipse(15.5, 37.2, 5.2, 1.8, kur[4])
    for bx in (11, 20):
        c.px(bx, 37, stl[5])

    # Thick cast-iron mooring bollard shaft (x=11..20, y=9..37)
    for y in range(9, 38):
        for x in range(11, 21):
            nx = (x - 15.5) / 4.8
            if x in (11, 20):
                col = ink[0]
            elif nx < -0.35:
                col = ibu[4]
            elif nx < 0.1:
                col = stl[5]
            elif nx < 0.45:
                col = kur[4] if (x + y) % 5 != 0 else cha[3]
            else:
                col = kur[2]
            c.px(x, y, col)

    # Horizontal mooring horn cross-ears near top (x=7..24, y=13..16)
    c.rect(7, 13, 24, 16, ink[0])
    c.hline(8, 11, 14, stl[5])
    c.hline(8, 11, 15, cha[3])
    c.hline(20, 23, 14, stl[4])
    c.hline(20, 23, 15, kur[2])

    # Mushroomed 3/4 domed cast-iron cap plane at top (y=6..12)
    c.ellipse(15.5, 9, 5.8, 3.0, ink[0])
    c.ellipse(15.5, 8.8, 4.8, 2.2, ibu[5])
    c.ellipse(14.8, 8.2, 3.0, 1.2, stl[6])

    # Thick rusted iron chains wrapped three times around post waist (y=18..27)
    for wy in (18, 22, 26):
        c.rect(10, wy, 21, wy + 2, ink[0])
        for wx in range(11, 21):
            col = cha[5] if wx % 2 == 0 else stl[4]
            if wx < 14:
                col = cha[6] if wx % 2 == 0 else stl[5]
            c.px(wx, wy + 1, col)

    # Heavy hanging chains draping down left & right to iron prisoner manacles!
    left_chain = [(10, 24), (9, 27), (8, 30), (7, 33), (7, 36), (8, 39)]
    right_chain = [(21, 23), (22, 26), (23, 29), (24, 32), (24, 35), (23, 38)]
    for idx_l, (lx, ly) in enumerate(left_chain):
        c.rect(lx - 1, ly - 1, lx + 1, ly + 1, ink[0])
        c.px(lx, ly, cha[5] if idx_l % 2 == 0 else stl[5])
    for idx_r, (rx_c, ry_c) in enumerate(right_chain):
        c.rect(rx_c - 1, ry_c - 1, rx_c + 1, ry_c + 1, ink[0])
        c.px(rx_c, ry_c, cha[4] if idx_r % 2 == 0 else stl[4])

    # Open circular iron wrist/ankle shackles resting at bottom left & right!
    for sx, sy in ((8, 41), (23, 40)):
        c.ellipse(sx, sy, 2.8, 2.2, ink[0])
        c.ellipse(sx, sy, 1.8, 1.2, stl[5])
        c.px(sx, sy, con[1])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w01-rdr-ash — 48x32px (3x2, Class D, decal=True)
# 그을린 잿더미 바닥 — Scorched ash and soot floor patch decal.
# ---------------------------------------------------------------------------
def make_rdr_ash() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    asp = R["asphalt"]
    pav = R["pavement"]
    stw = R["straw"]
    dwd = R["darkwood"]
    cha = R["cha"]
    red = R["red"]
    aka = R["aka"]

    # Organic scorched blast / firepit soot & ash patch (ground-flush decal)
    for y in range(2, 30):
        for x in range(3, 45):
            dx = (x - 23.5) / 19.5
            dy = (y - 15.5) / 13.0
            jag = 0.12 * math.sin(x * 0.85 - y * 0.6) + 0.09 * math.cos(x * 0.45 + y * 1.1)
            r2 = dx * dx + dy * dy + jag
            if r2 <= 0.96:
                if r2 > 0.72:
                    # Outer scorched dust ring
                    col = pav[2] if (x + y) % 2 == 0 else asp[2]
                elif r2 > 0.40:
                    # Mid soot & gray wood-ash drift
                    col = asp[1] if (x * 3 + y * 5) % 3 != 0 else stw[2]
                else:
                    # Deep charcoal & pale ash center bed
                    col = asp[0] if (x + y * 2) % 3 != 0 else pav[3]
                c.px(x, y, col)

    # Pale wind-blown white-gray ash mounds near center
    ash_spots = [
        (18, 14), (19, 14), (20, 15), (21, 15), (22, 14),
        (25, 16), (26, 17), (27, 16), (24, 18),
        (16, 18), (17, 19), (29, 13), (30, 14),
    ]
    for ax, ay in ash_spots:
        c.px(ax, ay, stw[3] if (ax + ay) % 2 == 0 else pav[4])

    # Charred blackened timber splinters criss-crossing center ash bed
    c.line(15, 13, 23, 18, dwd[0])
    c.line(15, 14, 22, 18, dwd[2])
    c.line(31, 13, 21, 19, dwd[0])
    c.line(30, 13, 21, 18, dwd[1])
    c.line(19, 21, 29, 20, dwd[0])

    # Tiny smoldering dull-orange ember specks deep inside charcoal bed
    embers = [
        (22, 16, aka[6]),
        (23, 16, red[4]),
        (20, 17, red[3]),
        (26, 15, aka[5]),
        (24, 19, cha[4]),
        (18, 15, red[3]),
    ]
    for ex, ey, ecol in embers:
        c.px(ex, ey, ecol)

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w01-rdr-cag", 3, 3, "Class A", make_rdr_cag),
    ("wl-w01-rdr-tot", 2, 3, "Class A", make_rdr_tot),
    ("wl-w01-rdr-bar", 4, 2, "Class B", make_rdr_bar),
    ("wl-w01-rdr-flm", 2, 3, "Class A", make_rdr_flm),
    ("wl-w01-rdr-thr", 3, 3, "Class A", make_rdr_thr),
    ("wl-w01-rdr-lut", 3, 2, "Class C", make_rdr_lut),
    ("wl-w01-rdr-fir", 2, 2, "Class C", make_rdr_fir),
    ("wl-w01-rdr-map", 3, 3, "Class A", make_rdr_map),
    ("wl-w01-rdr-chn", 2, 3, "Class A", make_rdr_chn),
    ("wl-w01-rdr-ash", 3, 2, "Class D (decal)", make_rdr_ash),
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
        "Wasteland Ruins wl01_scrap_town_bunker - Batch wl01_b08 Raider Hideout & Prison (4x QA + 1x | wasteland-ruins.json)",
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

        short_id = item_id.replace("wl-w01-", "")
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
