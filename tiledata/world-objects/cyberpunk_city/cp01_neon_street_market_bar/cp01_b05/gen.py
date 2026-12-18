#!/usr/bin/env python3
"""Strict 1-Pass generator for cyberpunk_city / cp01_neon_street_market_bar / cp01_b05.

Produces 10 3/4 top-down pixel-art black-market weapons, cyberware & pawnshop objects
locked 100% to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, no #000000),
plus a 5x2 4x NEAREST + 1x inset preview sheet (preview_4x.png).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in raw["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            rgb = (int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps(PALETTE_PATH)
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Integer-grid RGBA pixel canvas strictly locked to ALLOWED_RGB and binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[tuple[int, int, int, int]] = [CLEAR] * (w * h)

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] != 0:
                rgb = (c[0], c[1], c[2])
                assert c[3] == 255 and rgb in ALLOWED_RGB and rgb != (0, 0, 0), f"Illegal color {c}"
            self.buf[y * self.w + x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y * self.w + x]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.px(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def bevel_panel(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        hi: tuple[int, int, int, int],
        sh: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1 - 1, y0, hi)
        self.vline(x0, y0, y1 - 1, hi)
        self.hline(x0 + 1, x1, y1, sh)
        self.vline(x1, y0 + 1, y1, sh)

    def save(self, path: Path) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)
        return im


# ---------------------------------------------------------------------------
# 1. cp-w01-blk-gunw.png — 48x48 (3x3, Class A)
#    강화유리 스마트건 무기 진열 벽장
# ---------------------------------------------------------------------------
def draw_gunw() -> Canvas:
    c = Canvas(48, 48)
    OUT = R["kuro"][0]
    k1, k2, k3, k4, k5 = R["kuro"][1], R["kuro"][2], R["kuro"][3], R["kuro"][4], R["kuro"][5]
    s2, s3, s4, s5, s6 = R["steel"][2], R["steel"][3], R["steel"][4], R["steel"][5], R["steel"][6]
    g0, g1, g2, g3, g4, g5, g6 = R["glass"]

    # 3/4 Top Armored Roof (y=2..11, 10px visible top depth)
    c.hline(4, 43, 2, OUT)
    c.hline(3, 44, 3, OUT)
    c.rect(4, 3, 43, 3, s4)
    c.box(2, 4, 45, 11, OUT, k3)
    c.hline(3, 43, 4, k5)
    c.vline(3, 4, 10, k4)
    c.vline(44, 4, 10, k2)

    # Top exhaust louvers (left & right) + power junction box (center)
    for vx0, vx1 in ((6, 18), (29, 41)):
        c.bevel_panel(vx0, 5, vx1, 8, k2, k1, k4)
        for vy in (6, 7):
            for vx in range(vx0 + 1, vx1, 2):
                c.px(vx, vy, OUT)
    c.bevel_panel(20, 4, 27, 8, R["kawara"][3], R["kawara"][5], R["kawara"][1])
    c.px(22, 6, g6)
    c.px(23, 6, R["teal"][4])
    c.px(25, 6, R["pink"][4])

    # Overhanging front brow cornice
    c.hline(3, 44, 10, s5)
    c.hline(3, 44, 11, k2)
    for hx in (5, 6, 9, 10, 37, 38, 41, 42):
        c.px(hx, 11, R["yellow"][4])
    c.hline(2, 45, 12, OUT)

    # Main Cabinet Body (y=13..44)
    c.box(2, 12, 45, 44, OUT, k2)
    # Armored side pillars & center mullion
    for px0, px1 in ((3, 4), (23, 24), (43, 44)):
        c.rect(px0, 13, px1, 35, k3)
        c.vline(px0, 13, 35, k4)
        for ry in (15, 21, 28, 33):
            c.px(px0, ry, s5)

    # Glass Display Bays (left x=5..22, right x=25..42, y=13..34)
    for bx0, bx1 in ((5, 22), (25, 42)):
        c.rect(bx0, 13, bx1, 34, g0)
        # Pegboard grid inside
        for py in range(16, 33, 3):
            for px in range(bx0 + 1, bx1, 3):
                c.px(px, py, g1)
        # Top interior neon cyan strip + wash
        c.hline(bx0 + 1, bx1 - 1, 13, g6)
        c.hline(bx0, bx1, 14, g3)
        c.hline(bx0, bx1, 15, g1)
        # Bottom interior shelf inside glass
        c.hline(bx0, bx1, 33, s3)
        c.hline(bx0, bx1, 34, k1)

    # Left Bay: Upper Smart Rail-Rifle (y=17..22)
    c.rect(6, 18, 9, 20, k3)          # tactical stock
    c.px(6, 21, k2)
    c.rect(10, 17, 16, 19, s4)        # receiver
    c.hline(10, 16, 17, s5)
    c.rect(11, 16, 13, 16, k2)        # holo-scope
    c.px(12, 16, R["pink"][5])        # magenta optic
    c.rect(10, 20, 11, 21, k2)        # pistol grip
    c.rect(13, 20, 14, 22, k2)        # magazine
    c.px(13, 21, R["orange"][4])
    c.hline(17, 21, 17, s5)           # upper rail
    c.hline(17, 21, 18, g6)           # glowing cyan plasma rail
    c.hline(17, 20, 19, s3)           # lower rail

    # Left Bay: Lower Heavy Amber-Coil Carbine (y=25..30)
    c.rect(6, 26, 9, 28, R["cedar"][3])
    c.hline(6, 9, 26, R["cedar"][4])
    c.rect(10, 25, 16, 28, R["kawara"][3])
    c.hline(10, 15, 25, R["kawara"][5])
    c.px(12, 24, g5)                  # reflex sight
    c.rect(11, 29, 12, 30, k2)        # grip
    c.rect(14, 29, 15, 31, s3)        # drum/box mag
    c.hline(16, 19, 26, R["orange"][5])  # glowing amber rail coils
    c.hline(16, 19, 27, R["orange"][3])
    c.rect(20, 26, 21, 27, s4)        # muzzle brake
    # Left bay bottom ammo packs
    c.rect(7, 32, 10, 32, R["yellow"][4])
    c.rect(12, 32, 15, 32, g5)
    c.rect(17, 32, 20, 32, R["orange"][4])

    # Right Bay: Two Smart-Pistols (top) + Tactical SMG (mid) + Energy Cells (bottom)
    # Pistol 1 (left)
    c.rect(26, 17, 31, 18, s5)
    c.px(27, 17, g6)
    c.px(31, 17, R["pink"][4])
    c.rect(26, 19, 27, 21, k2)
    # Pistol 2 (right, chrome magnum)
    c.rect(35, 17, 41, 18, s6)
    c.hline(36, 39, 19, s4)
    c.rect(35, 19, 36, 21, R["wood"][4])
    c.px(40, 17, R["orange"][5])
    # SMG (middle)
    c.rect(27, 24, 37, 26, R["kawara"][4])
    c.hline(28, 36, 24, s5)
    c.hline(38, 41, 25, s4)           # suppressor
    c.hline(34, 37, 26, R["pink"][4]) # magenta laser underbarrel
    c.px(38, 26, R["pink"][5])
    c.rect(29, 27, 30, 29, k2)        # grip
    c.rect(33, 27, 34, 30, s3)        # extended mag
    c.px(33, 29, g5)
    # Right bay bottom cells
    for cx, col in ((27, R["pink"][4]), (30, g6), (33, R["teal"][4]), (36, R["yellow"][4]), (39, R["orange"][4])):
        c.rect(cx, 32, cx + 1, 32, col)

    # Reinforced Glass Specular Glints & Corner Clamps
    c.line(7, 16, 10, 19, g5)
    c.line(8, 16, 11, 19, g3)
    c.line(17, 29, 20, 32, g3)
    c.line(28, 16, 32, 20, g5)
    c.line(29, 16, 33, 20, g3)
    c.line(37, 28, 40, 31, g4)
    for gx in (5, 22, 25, 42):
        c.px(gx, 13, s4)
        c.px(gx, 34, s4)

    # Center Biometric Lock Pad (x=22..25, y=22..27)
    c.box(22, 22, 25, 27, OUT, k2)
    c.rect(23, 23, 24, 24, g6)
    c.px(23, 26, R["green"][4])
    c.px(24, 26, R["orange"][4])

    # Lower Armored Ammo Drawers (y=35..44)
    c.hline(3, 44, 35, OUT)
    c.hline(3, 44, 36, s4)
    c.bevel_panel(5, 37, 22, 42, k3, k4, k1)
    c.bevel_panel(25, 37, 42, 42, k3, k4, k1)
    c.hline(11, 16, 39, s5)
    c.hline(11, 16, 40, OUT)
    c.hline(31, 36, 39, s5)
    c.hline(31, 36, 40, OUT)
    c.rect(6, 38, 8, 39, R["orange"][4])
    c.rect(39, 38, 41, 39, g5)
    # Hazard stripe bar at y=43
    for hx in range(4, 44):
        c.px(hx, 43, R["yellow"][3] if (hx // 2) % 2 == 0 else k1)

    # Grounded Armored Feet (y=45..46)
    c.box(3, 44, 9, 46, OUT, k2)
    c.hline(4, 8, 45, s3)
    c.box(38, 44, 44, 46, OUT, k2)
    c.hline(39, 43, 45, s3)
    c.hline(10, 37, 45, OUT)
    return c


# ---------------------------------------------------------------------------
# 2. cp-w01-blk-cnt.png — 64x32 (4x2, Class A)
#    방탄 유리 암시장 무기상 카운터
# ---------------------------------------------------------------------------
def draw_cnt() -> Canvas:
    c = Canvas(64, 32)
    OUT = R["kuro"][0]
    k1, k2, k3, k4, k5 = R["kuro"][1], R["kuro"][2], R["kuro"][3], R["kuro"][4], R["kuro"][5]
    s2, s3, s4, s5, s6 = R["steel"][2], R["steel"][3], R["steel"][4], R["steel"][5], R["steel"][6]
    g0, g1, g2, g3, g4, g5, g6 = R["glass"]

    # Countertop 3/4 Horizontal Surface (y=5..16, 12px deep)
    c.hline(3, 60, 5, OUT)
    c.box(1, 6, 62, 16, OUT, k3)
    c.hline(2, 61, 6, s5)
    c.vline(2, 6, 15, s4)
    c.vline(61, 6, 15, k2)
    c.hline(2, 61, 15, s4)
    c.hline(2, 61, 16, s5)  # overhanging front nose highlight

    # Left: Flush Bulletproof Glass Showcase Insert (x=4..24, y=7..14)
    c.box(4, 7, 24, 14, OUT, g1)
    c.hline(5, 23, 8, g4)
    # Smart pistol + knife + glowing cells under glass
    c.rect(6, 10, 11, 11, s6)
    c.rect(6, 12, 7, 13, k1)
    c.px(11, 10, R["pink"][5])
    c.hline(14, 18, 9, R["coolwhite"][5])   # combat blade
    c.hline(13, 14, 9, R["orange"][4])      # hilt
    for ax, col in ((14, R["yellow"][4]), (16, R["yellow"][4]), (19, g6), (21, R["orange"][4])):
        c.rect(ax, 12, ax + 1, 13, col)
    # Diagonal glass sheen
    c.line(8, 8, 12, 12, g6)
    c.line(9, 8, 13, 12, g3)

    # Center: Rubberized Ammo Tray (x=26..34) + Biometric Scanner Pad (x=35..43)
    c.box(26, 7, 34, 14, OUT, R["asphalt"][1])
    for ax in (28, 30, 32):
        c.vline(ax, 9, 11, R["yellow"][4])
        c.px(ax, 8, R["orange"][4])
    c.hline(28, 32, 13, s4)

    c.box(35, 7, 43, 14, OUT, R["teal"][0])
    c.rect(36, 8, 41, 13, R["teal"][1])
    c.hline(36, 41, 10, R["teal"][5])  # active laser scanline
    c.vline(39, 8, 13, R["teal"][3])
    c.vline(42, 8, 10, R["pink"][4])   # credit shard reader
    c.px(42, 12, R["green"][5])

    # Right: Dual Tactical Monitors rising above counter rear (x=45..60, y=2..13)
    # Left angled tactical screen
    c.box(45, 2, 52, 11, OUT, R["kawara"][3])
    c.hline(46, 51, 3, R["kawara"][5])  # visible monitor top bevel
    c.rect(46, 4, 51, 9, g1)
    c.hline(47, 50, 5, g6)
    c.hline(47, 49, 7, R["teal"][4])
    c.px(50, 8, R["pink"][4])
    c.rect(48, 11, 49, 13, s3)          # stand
    # Right angled market screen
    c.box(53, 3, 60, 12, OUT, R["kawara"][2])
    c.hline(54, 59, 4, R["kawara"][4])
    c.rect(54, 5, 59, 10, R["kuro"][1])
    c.hline(55, 58, 6, R["orange"][5])
    c.hline(55, 57, 8, R["yellow"][4])
    c.px(58, 9, g5)
    c.rect(56, 12, 57, 13, s3)
    c.hline(46, 59, 13, k2)
    c.px(45, 13, R["yellow"][4])        # power cable

    # Front Armored Facade (y=17..30)
    c.box(1, 17, 62, 29, OUT, k2)
    # Under-counter neon accent strip at y=18
    c.hline(2, 61, 17, OUT)
    c.hline(4, 22, 18, g6)
    c.hline(25, 42, 18, R["teal"][4])
    c.hline(45, 60, 18, R["pink"][4])

    # Vertical heavy steel pilasters
    for px0 in (2, 23, 43, 60):
        c.rect(px0, 18, px0 + 1, 27, s3)
        c.vline(px0, 18, 27, s4)
        c.px(px0, 20, s6)
        c.px(px0, 25, s6)

    # 3 Armored Ballistic Front Panels
    for bx0, bx1 in ((4, 22), (25, 42), (45, 59)):
        c.bevel_panel(bx0, 19, bx1, 26, k3, k4, k1)
        c.rect(bx0 + 2, 21, bx1 - 2, 24, R["kawara"][1])
        c.hline(bx0 + 2, bx1 - 2, 24, k4)

    # Stenciled hazard badge on center panel
    c.rect(31, 21, 36, 24, R["orange"][3])
    c.hline(32, 35, 22, R["yellow"][5])
    c.hline(32, 35, 23, OUT)

    # Bottom yellow/dark hazard bumper (y=27..28) + recessed plinth (y=29..30)
    for hx in range(2, 62):
        col = R["yellow"][3] if ((hx + 1) // 3) % 2 == 0 else k1
        c.px(hx, 27, col)
        c.px(hx, 28, R["yellow"][2] if col == R["yellow"][3] else OUT)
    c.rect(2, 29, 61, 30, OUT)
    for fx in (3, 23, 43, 58):
        c.rect(fx, 29, fx + 2, 30, k2)
        c.hline(fx, fx + 2, 30, OUT)
    return c


# ---------------------------------------------------------------------------
# 3. cp-w01-blk-limb.png — 48x32 (3x2, Class A)
#    사이버네틱 의수·의족 유리 쇼케이스
# ---------------------------------------------------------------------------
def draw_limb() -> Canvas:
    c = Canvas(48, 32)
    OUT = R["kuro"][0]
    k1, k2, k3, k4 = R["kuro"][1], R["kuro"][2], R["kuro"][3], R["kuro"][4]
    s2, s3, s4, s5, s6 = R["steel"][2], R["steel"][3], R["steel"][4], R["steel"][5], R["steel"][6]
    g0, g1, g2, g3, g4, g5, g6 = R["glass"]
    cw4, cw5 = R["coolwhite"][4], R["coolwhite"][5]

    # 3/4 Top Glass Lid & Brushed Chrome Frame (y=3..13, 11px visible top)
    c.hline(4, 43, 3, OUT)
    c.box(2, 4, 45, 13, OUT, s4)
    c.hline(3, 44, 4, s6)
    c.vline(3, 4, 12, s5)
    c.vline(44, 4, 12, s3)
    c.hline(3, 44, 12, s6)
    c.hline(3, 44, 13, s3)

    # Top glass window looking down into cyan-lit vitrine
    c.box(5, 5, 42, 11, k1, g1)
    c.rect(6, 6, 41, 10, g2)
    # Subtle top silhouette of chrome arm & implants seen through top glass
    c.hline(8, 22, 8, g4)
    c.hline(10, 19, 9, s4)
    c.rect(29, 7, 32, 9, g4)
    c.px(37, 8, g5)
    c.px(40, 8, R["pink"][4])
    # Top glass diagonal specular streaks
    c.line(10, 6, 14, 10, cw5)
    c.line(11, 6, 15, 10, g5)
    c.line(25, 6, 29, 10, g6)
    c.line(34, 6, 37, 9, g5)

    # Front Glass Vitrine Window (y=14..23)
    c.box(2, 13, 45, 24, OUT, g0)
    # Chrome corner posts
    c.rect(3, 14, 4, 23, s4)
    c.vline(3, 14, 23, s5)
    c.rect(43, 14, 44, 23, s3)
    c.vline(43, 14, 23, s4)

    # Interior cyan surgical lighting & padded display bed
    c.hline(5, 42, 14, g5)
    c.hline(5, 42, 15, g2)
    c.rect(5, 20, 42, 23, R["teal"][1])
    c.hline(5, 42, 20, R["teal"][3])

    # Left-Center: Chrome Cybernetic Prosthetic Arm (x=6..24, y=16..21)
    c.rect(6, 16, 9, 20, k2)           # shoulder socket cradle
    c.px(7, 18, R["orange"][5])        # amber power coupling
    c.px(8, 18, R["yellow"][5])
    c.rect(10, 16, 14, 19, s5)         # chrome bicep
    c.hline(10, 14, 16, cw5)
    c.hline(10, 14, 19, s3)
    c.vline(15, 16, 19, k1)            # elbow servo joint
    c.px(15, 17, g6)
    c.rect(16, 16, 20, 19, s5)         # forearm
    c.hline(16, 20, 16, cw5)
    c.hline(17, 19, 18, g6)            # glowing cyan neural conduit
    c.vline(21, 16, 19, k2)            # wrist ring
    # Articulated chrome fingers
    c.hline(22, 24, 16, cw4)
    c.hline(22, 24, 18, s5)
    c.hline(22, 23, 20, s4)

    # Glass mullion divider
    c.vline(26, 14, 23, g3)

    # Center-Right: Hydraulic Cyber-Leg / Calf Actuator (x=28..34, y=15..22)
    c.rect(29, 15, 32, 17, s5)         # knee mount
    c.hline(29, 32, 15, cw5)
    c.vline(30, 18, 20, R["yellow"][4])  # gold hydraulic piston
    c.vline(31, 18, 20, k1)
    c.vline(32, 17, 20, s5)            # shin strut
    c.rect(28, 21, 34, 22, s4)         # cyber-foot blade
    c.hline(29, 33, 21, cw4)

    # Far-Right: Pair of Cyber-Optic Eye Implants on Pedestals (x=36..41)
    # Optic 1 (crimson targeter)
    c.rect(36, 20, 38, 22, k2)
    c.rect(36, 17, 38, 19, cw4)
    c.px(37, 18, R["red"][5])
    c.px(37, 17, cw5)
    # Optic 2 (cyan scanner)
    c.rect(39, 20, 41, 22, k2)
    c.rect(39, 17, 41, 19, cw4)
    c.px(40, 18, g6)
    c.px(40, 19, R["yellow"][4])       # gold optic nerve lead

    # Front glass sheen
    c.line(7, 15, 9, 17, cw5)
    c.line(34, 15, 36, 17, g6)

    # Heavy Armored Cryo/Diagnostic Base (y=24..30)
    c.hline(2, 45, 24, s5)
    c.box(2, 25, 45, 29, OUT, k2)
    c.hline(3, 44, 25, k3)
    # Cooling vents
    for vx in range(6, 17, 2):
        c.vline(vx, 26, 28, OUT)
    # Diagnostic readout bar
    c.box(19, 26, 29, 28, OUT, k1)
    c.hline(20, 24, 27, R["pink"][4])
    c.hline(26, 28, 27, R["teal"][4])
    # Hazard badge
    c.rect(34, 26, 40, 27, R["yellow"][3])
    c.hline(35, 39, 27, k1)
    # Feet
    c.box(3, 29, 9, 30, OUT, k2)
    c.box(38, 29, 44, 30, OUT, k2)
    c.hline(10, 37, 29, OUT)
    return c


# ---------------------------------------------------------------------------
# 4. cp-w01-blk-chip.png — 32x32 (2x2, Class A)
#    불법 브레인칩·데이터샤드 진열대
# ---------------------------------------------------------------------------
def draw_chip() -> Canvas:
    c = Canvas(32, 32)
    OUT = R["kuro"][0]
    k1, k2, k3, k4 = R["kuro"][1], R["kuro"][2], R["kuro"][3], R["kuro"][4]
    s3, s4, s5 = R["steel"][3], R["steel"][4], R["steel"][5]
    g4, g5, g6 = R["glass"][4], R["glass"][5], R["glass"][6]

    # 3/4 Top Kiosk Hood (y=2..9, 8px deep)
    c.hline(5, 26, 2, OUT)
    c.box(4, 3, 27, 8, OUT, R["kawara"][3])
    c.hline(5, 26, 3, R["kawara"][5])
    c.vline(5, 3, 7, R["kawara"][4])
    for rx in range(8, 24, 3):
        c.vline(rx, 4, 6, k1)

    # Neon Header Marquee Brow (y=8..9)
    c.box(3, 7, 28, 10, OUT, k1)
    c.hline(5, 14, 8, R["pink"][5])
    c.hline(5, 14, 9, R["pink"][3])
    c.hline(17, 26, 8, g6)
    c.hline(17, 26, 9, g4)

    # Stepped 3-Tier Neural Chip & Shard Display Body (y=10..24)
    c.box(3, 10, 28, 25, OUT, k2)
    # Side armored cheeks
    c.vline(4, 11, 24, s4)
    c.vline(27, 11, 24, k3)

    # Tier 1 (y=11..14): Cyan ICE-Breaker Shards
    c.rect(5, 11, 26, 14, k1)
    c.hline(5, 26, 14, s3)
    for sx in (6, 10, 14, 18, 22):
        c.rect(sx, 11, sx + 2, 13, g5)
        c.hline(sx, sx + 2, 11, g6)
        c.px(sx + 1, 13, R["yellow"][4])  # gold contact pin

    # Tier 2 (y=16..19): Neon Magenta BTL Brainchips
    c.rect(5, 15, 26, 19, k1)
    c.hline(5, 26, 19, s4)
    for sx in (6, 10, 14, 18, 22):
        c.rect(sx, 16, sx + 2, 18, R["pink"][3])
        c.hline(sx, sx + 2, 16, R["pink"][5])
        c.px(sx + 1, 18, R["yellow"][4])

    # Tier 3 (y=20..24): Amber & Emerald Encrypted Drives
    c.rect(5, 20, 26, 24, k1)
    c.hline(5, 26, 24, s5)
    tier3_cols = [
        (R["orange"][5], R["orange"][3]),
        (R["green"][5], R["green"][3]),
        (R["orange"][5], R["orange"][3]),
        (R["teal"][5], R["teal"][3]),
        (R["yellow"][5], R["yellow"][3]),
    ]
    for idx, sx in enumerate((6, 10, 14, 18, 22)):
        hi, mid = tier3_cols[idx]
        c.rect(sx, 21, sx + 2, 23, mid)
        c.hline(sx, sx + 2, 21, hi)
        c.px(sx + 1, 23, R["yellow"][4])

    # Base Encryption Tester Console (y=25..30)
    c.box(3, 25, 28, 29, OUT, k3)
    c.hline(4, 27, 25, k4)
    c.rect(6, 26, 12, 27, OUT)         # shard test slot
    c.hline(7, 10, 27, R["teal"][5])
    c.px(15, 27, s5)                   # security keylock
    c.rect(19, 26, 25, 27, R["yellow"][3])
    c.px(21, 27, OUT)
    c.px(23, 27, OUT)
    # Grounded flange feet
    c.box(3, 29, 8, 30, OUT, k2)
    c.box(23, 29, 28, 30, OUT, k2)
    c.hline(9, 22, 29, OUT)
    return c


# ---------------------------------------------------------------------------
# 5. cp-w01-blk-work.png — 48x32 (3x2, Class A)
#    총기·드론 개조 공구 작업대
# ---------------------------------------------------------------------------
def draw_work() -> Canvas:
    c = Canvas(48, 32)
    OUT = R["kuro"][0]
    k1, k2, k3, k4 = R["kuro"][1], R["kuro"][2], R["kuro"][3], R["kuro"][4]
    s2, s3, s4, s5, s6 = R["steel"][2], R["steel"][3], R["steel"][4], R["steel"][5], R["steel"][6]
    g5, g6 = R["glass"][5], R["glass"][6]

    # Back Tool Organizer Rail (x=16..45, y=4..7)
    c.box(16, 4, 45, 8, OUT, k3)
    c.hline(17, 44, 5, s4)
    # Colored micro-part bins on rail
    c.rect(18, 5, 21, 7, R["red"][3])
    c.hline(18, 21, 5, R["red"][4])
    c.rect(23, 5, 26, 7, R["orange"][3])
    c.hline(23, 26, 5, R["orange"][4])
    c.rect(28, 5, 31, 7, R["blue"][3])
    c.hline(28, 31, 5, R["blue"][4])
    # Solder wire spool on rail right
    c.rect(37, 5, 41, 7, s4)
    c.rect(38, 5, 40, 7, R["orange"][4])

    # Broad 3/4 Workbench Tabletop (x=1..46, y=7..19, 13px visible top plane!)
    c.hline(3, 45, 7, OUT)
    c.box(1, 8, 46, 19, OUT, R["asphalt"][3])
    c.hline(2, 45, 8, s4)
    c.vline(2, 8, 18, R["asphalt"][4])
    c.vline(45, 8, 18, R["asphalt"][1])
    # Front steel tabletop apron lip (y=19..20)
    c.hline(2, 45, 18, s4)
    c.hline(2, 45, 19, s3)
    c.hline(1, 46, 20, OUT)

    # Left: Green/Teal ESD Cutting Mat + Disassembled Drone PCB (x=4..16, y=10..16)
    c.box(4, 9, 17, 17, R["teal"][2], R["teal"][0])
    c.rect(6, 11, 14, 15, R["green"][2])     # drone mainboard
    c.hline(7, 13, 12, R["green"][4])
    c.px(8, 13, R["orange"][4])              # copper rotor coil
    c.px(12, 13, R["orange"][4])
    c.px(6, 10, s5)                          # rotor arm
    c.px(15, 10, s5)
    c.px(6, 16, s5)
    c.px(15, 16, s5)

    # Articulated Robotic Micro-Soldering Arm (arching from x=6,y=7 over mat to x=12,y=11)
    c.box(5, 5, 9, 9, OUT, k2)               # swivel base
    c.line(7, 5, 9, 2, R["yellow"][4])       # lower boom
    c.line(8, 5, 10, 2, R["yellow"][3])
    c.px(10, 2, s5)                          # elbow joint
    c.px(10, 3, OUT)
    c.line(11, 3, 13, 7, R["yellow"][4])     # upper boom
    c.vline(13, 7, 9, s5)                    # laser solder head
    c.px(13, 10, g6)                         # glowing cyan plasma arc
    c.px(12, 11, R["white"][6])              # bright white solder spark!
    c.px(13, 11, R["yellow"][5])

    # Center: Heavy Blue-Steel Gunsmith Vise clamping a Smart-Rifle Receiver (x=19..31)
    # Rifle clamped horizontally
    c.rect(19, 11, 31, 13, k2)
    c.hline(19, 29, 11, s5)                  # top picatinny rail
    c.hline(26, 30, 12, g6)                  # exposed cyan plasma core
    c.hline(31, 33, 12, s5)                  # muzzle barrel
    # Vise jaws & body clamping over/around receiver
    c.box(22, 9, 27, 11, OUT, R["kawara"][4])   # rear jaw
    c.box(22, 13, 27, 17, OUT, R["kawara"][4])  # front jaw
    c.hline(23, 26, 14, R["kawara"][5])
    c.vline(24, 17, 19, s5)                  # vise screw spindle jutting out front
    c.hline(22, 26, 19, s6)                  # T-bar handle

    # Right: Unrolled Blue Weapon Blueprint + Hand Tools (x=34..44, y=9..17)
    c.box(34, 9, 43, 16, R["blue"][4], R["blue"][2])
    c.hline(36, 41, 11, R["coolwhite"][5])   # wireframe gun schematic on blueprint
    c.hline(36, 39, 12, g5)
    c.px(36, 13, R["coolwhite"][4])
    c.hline(38, 41, 14, R["blue"][5])
    # Screwdriver & wrench beside blueprint
    c.vline(32, 13, 15, R["red"][4])         # red screwdriver handle
    c.vline(32, 16, 17, s5)
    c.vline(44, 10, 15, s5)                  # chrome wrench
    c.px(44, 10, s6)

    # Lower Tool Chest (Left) & Open Steel Frame / Shelf (Right) (y=21..30)
    # Left 2-drawer red/steel mechanic cabinet (x=2..18, y=21..30)
    c.box(2, 20, 18, 30, OUT, k2)
    c.bevel_panel(4, 21, 16, 24, R["red"][2], R["red"][4], R["red"][0])
    c.hline(8, 12, 22, s5)
    c.bevel_panel(4, 25, 16, 28, R["red"][2], R["red"][4], R["red"][0])
    c.hline(8, 12, 26, s5)

    # Right leg & lower shelf (x=19..45, y=21..30)
    c.rect(19, 21, 42, 25, k1)               # dark kneehole recess
    c.box(42, 20, 45, 30, OUT, k3)           # heavy right steel leg
    c.vline(43, 21, 29, s4)
    # Lower storage cross-shelf (y=26..28)
    c.box(18, 26, 42, 28, OUT, s3)
    # Olive ammo crate + power supply sitting on lower shelf
    c.box(21, 22, 29, 26, OUT, R["moss"][2])
    c.hline(22, 28, 23, R["moss"][4])
    c.px(25, 24, R["yellow"][4])
    c.box(32, 22, 40, 26, OUT, R["kawara"][2])
    c.px(34, 24, R["green"][4])
    c.px(36, 24, R["orange"][4])
    c.hline(38, 39, 25, R["yellow"][4])
    return c


# ---------------------------------------------------------------------------
# 6. cp-w01-blk-case.png — 32x32 (2x2, Class A)
#    잠금장치 군용 무기 하드케이스 더미
# ---------------------------------------------------------------------------
def draw_case() -> Canvas:
    c = Canvas(32, 32)
    OUT = R["kuro"][0]
    k1, k2, k3 = R["kuro"][1], R["kuro"][2], R["kuro"][3]
    s3, s4, s5 = R["steel"][3], R["steel"][4], R["steel"][5]
    m1, m2, m3, m4 = R["moss"][1], R["moss"][2], R["moss"][3], R["moss"][4]
    y2, y3, y4, y5 = R["yellow"][2], R["yellow"][3], R["yellow"][4], R["yellow"][5]

    # Bottom Larger Military Olive-Drab Hardcase (x=1..30, y=13..29)
    # 3/4 Top Lid Perimeter visible around upper case (y=13..18)
    c.hline(3, 28, 13, OUT)
    c.box(1, 14, 30, 19, OUT, m3)
    c.hline(2, 29, 14, m4)
    c.vline(2, 14, 18, m4)
    c.vline(29, 14, 18, m2)
    # Dark rubberized corner bumpers on bottom case top
    c.rect(2, 14, 4, 16, k2)
    c.rect(27, 14, 29, 16, k2)
    c.rect(2, 17, 4, 18, k1)
    c.rect(27, 17, 29, 18, k1)
    # Cast shadow right under upper case
    c.rect(4, 15, 27, 16, OUT)
    c.hline(5, 26, 17, m2)
    c.hline(5, 26, 18, m4)

    # Bottom Case Front Face (y=19..29)
    c.box(1, 19, 30, 29, OUT, m2)
    c.hline(2, 29, 20, m3)
    c.hline(2, 29, 21, OUT)            # watertight lid gasket seam
    # Corner guards on front
    c.rect(2, 19, 4, 28, k2)
    c.vline(2, 19, 28, k3)
    c.rect(27, 19, 29, 28, k1)
    # Molded vertical ribs
    for rx in (9, 11, 20, 22):
        c.vline(rx, 22, 27, m1)
        c.vline(rx + 1, 22, 27, m3)
    # Fold-down steel haul handle in center (x=13..18, y=22..26)
    c.box(12, 22, 19, 26, OUT, k1)
    c.hline(13, 18, 24, s5)
    c.px(13, 23, s4)
    c.px(18, 23, s4)
    # Heavy yellow hazard latches on bottom case (x=6..7, x=24..25)
    for lx in (6, 24):
        c.box(lx - 1, 19, lx + 2, 25, OUT, y3)
        c.rect(lx, 20, lx + 1, 22, y5)
        c.rect(lx, 23, lx + 1, 24, y2)
    # Stenciled ordnance code
    c.hline(13, 17, 27, R["coolwhite"][4])

    # Upper Compact Slate-Blue Tactical Case (x=4..27, y=3..15)
    # 3/4 Visible Top Lid (y=3..10, 8px deep!)
    c.hline(6, 25, 3, OUT)
    c.box(4, 4, 27, 11, OUT, R["kawara"][3])
    c.hline(5, 26, 4, R["kawara"][5])
    c.vline(5, 4, 10, R["kawara"][4])
    # Corner bumpers on upper lid
    c.rect(5, 4, 6, 5, k2)
    c.rect(25, 4, 26, 5, k2)
    # Raised molded structural ribs on upper lid
    for ry in (6, 8):
        c.hline(8, 17, ry, R["kawara"][5])
        c.hline(8, 17, ry + 1, R["kawara"][2])
    # Orange/yellow hazard decal on upper lid right
    c.rect(19, 6, 23, 8, R["orange"][4])
    c.px(20, 7, y5)
    c.px(22, 7, OUT)

    # Upper Case Front Rim & Biometric Lock (y=11..15)
    c.box(4, 11, 27, 15, OUT, R["kawara"][2])
    c.hline(5, 26, 12, OUT)            # gasket seam
    # Twin yellow hazard clasps
    for lx in (8, 22):
        c.rect(lx, 11, lx + 1, 14, y4)
        c.hline(lx, lx + 1, 11, y5)
    # Center digital lock & grip
    c.box(12, 11, 19, 14, OUT, k1)
    c.px(14, 12, R["red"][5])          # armed red LED
    c.px(17, 12, R["glass"][6])        # cyan bio-pip
    c.hline(14, 17, 13, s4)

    # Grounded base shadow line
    c.hline(2, 29, 30, OUT)
    return c


# ---------------------------------------------------------------------------
# 7. cp-w01-blk-pawn.png — 48x48 (3x3, Class A)
#    전당포 잡동사니·구형 전자기기 선반
# ---------------------------------------------------------------------------
def draw_pawn() -> Canvas:
    c = Canvas(48, 48)
    OUT = R["kuro"][0]
    k1, k2, k3 = R["kuro"][1], R["kuro"][2], R["kuro"][3]
    s1, s2, s3, s4, s5, s6 = R["steel"][1], R["steel"][2], R["steel"][3], R["steel"][4], R["steel"][5], R["steel"][6]
    g4, g5, g6 = R["glass"][4], R["glass"][5], R["glass"][6]

    # Rear steel posts & dark backing shadow for shelf depth
    c.rect(4, 5, 43, 43, k1)
    c.vline(5, 4, 43, s2)
    c.vline(42, 4, 43, s2)

    # --- TOP SHELF DECK (3/4 visible top surface y=5..12 + front beam y=12..13) ---
    c.box(3, 5, 44, 13, OUT, s3)
    c.hline(4, 43, 5, s4)
    c.hline(4, 43, 12, s5)

    # Top Item 1 (Left x=6..16, y=2..11): Retro Beige 90s CRT Monitor (green phosphor)
    c.box(6, 2, 16, 11, OUT, R["kinari"][3])
    c.hline(7, 15, 3, R["kinari"][5])          # 3/4 CRT top plane
    c.hline(7, 15, 4, R["kinari"][4])
    c.box(7, 5, 15, 10, k1, R["green"][0])     # CRT screen
    c.hline(8, 13, 6, R["green"][5])           # phosphor text/waveform
    c.hline(8, 11, 8, R["green"][4])
    c.px(14, 9, R["yellow"][4])                # yellow pawn sticker

    # Top Item 2 (Center x=18..29, y=3..11): Cedar Pawn Crate of Chrome Parts & Wires
    c.box(18, 4, 29, 11, OUT, R["cedar"][3])
    c.rect(19, 5, 28, 6, k1)                   # open crate interior
    c.rect(20, 3, 22, 6, s6)                   # protruding chrome piston
    c.rect(24, 4, 27, 6, R["green"][3])        # salvaged PCB
    c.px(25, 4, R["yellow"][4])
    c.hline(19, 28, 7, R["cedar"][4])          # crate front rim
    c.hline(19, 28, 9, R["cedar"][2])
    c.vline(23, 7, 12, g5)                     # dangling cyan cable

    # Top Item 3 (Right x=31..42, y=3..11): Chrome Boombox / Tape Deck
    c.hline(34, 39, 2, OUT)
    c.vline(34, 2, 4, s5)
    c.vline(39, 2, 4, s5)
    c.hline(35, 38, 2, s5)                     # carry handle
    c.box(31, 4, 42, 11, OUT, s4)
    c.hline(32, 41, 5, s6)                     # top bevel
    c.rect(32, 7, 34, 10, k1)                  # left speaker
    c.rect(39, 7, 41, 10, k1)                  # right speaker
    c.rect(36, 7, 37, 9, R["orange"][4])       # amber tape window
    c.px(36, 6, R["red"][4])                   # VU LED

    # --- MIDDLE SHELF (y=14..28) ---
    c.rect(5, 24, 42, 26, s2)                  # visible shelf floor
    c.box(3, 26, 44, 28, OUT, s4)              # front steel beam
    c.hline(4, 43, 27, s5)

    # Mid Item 1 (Left x=6..17, y=17..25): Two Vintage SLR Cameras + Brass Lens
    c.box(6, 18, 12, 24, OUT, k2)
    c.hline(7, 11, 18, s5)                     # chrome top plate
    c.rect(8, 17, 10, 18, s4)                  # pentaprism
    c.box(8, 20, 11, 23, s5, g5)               # glass lens
    c.px(9, 21, R["white"][6])
    # Second compact camera + price tag
    c.box(13, 20, 17, 25, OUT, s4)
    c.px(15, 22, g6)
    c.rect(14, 27, 15, 29, R["yellow"][4])     # dangling yellow pawn tag!

    # Mid Item 2 (Center x=19..30, y=16..25): Amber-CRT Oscilloscope
    c.box(19, 16, 30, 25, OUT, R["kawara"][3])
    c.hline(20, 29, 17, R["kawara"][5])        # top face bevel
    c.box(20, 18, 26, 24, k1, R["orange"][1])  # amber CRT
    c.px(21, 21, R["orange"][5])
    c.px(22, 20, R["yellow"][5])
    c.px(23, 21, R["orange"][5])
    c.px(24, 22, R["orange"][5])
    c.px(25, 21, R["yellow"][5])
    c.px(28, 19, R["coolwhite"][5])            # rotary dials
    c.px(28, 21, R["coolwhite"][4])
    c.px(28, 23, R["red"][4])

    # Mid Item 3 (Right x=32..41, y=16..25): Chrome Cyber-Skull + Data Cassettes
    c.box(32, 17, 37, 24, OUT, s5)
    c.hline(33, 36, 18, R["coolwhite"][5])
    c.px(33, 20, R["red"][5])                  # glowing red cyber-eye
    c.px(35, 20, OUT)
    c.hline(33, 36, 22, k2)                    # jaw grille
    # Stacked cassettes
    c.rect(38, 19, 41, 20, R["pink"][4])
    c.rect(38, 21, 41, 22, g5)
    c.rect(38, 23, 41, 24, R["yellow"][4])

    # --- BOTTOM SHELF (y=29..44) ---
    c.rect(5, 40, 42, 42, s2)
    c.box(3, 42, 44, 44, OUT, s4)
    c.hline(4, 43, 43, s5)

    # Bot Item 1 (Left x=6..15, y=33..41): Heavy Battery Bank / Power Cell
    c.box(6, 33, 15, 41, OUT, k2)
    c.hline(7, 14, 34, k3)
    c.px(8, 33, R["red"][4])                   # + terminal
    c.px(13, 33, g5)                           # - terminal
    c.vline(8, 36, 39, g6)                     # cyan charge bar
    c.vline(10, 37, 39, g5)
    c.vline(12, 38, 39, R["teal"][4])

    # Bot Item 2 (Center x=17..30, y=31..41): Wood-Grain Vintage CRT TV (Neon Test Bars)
    c.line(22, 29, 20, 31, s4)                 # rabbit-ear antenna
    c.line(25, 29, 27, 31, s4)
    c.box(17, 31, 30, 41, OUT, R["wood"][3])
    c.hline(18, 29, 32, R["wood"][5])          # top wood bevel
    c.box(18, 33, 26, 40, k1, k2)
    c.vline(19, 34, 39, R["coolwhite"][5])     # SMPTE neon color bars!
    c.vline(20, 34, 39, R["yellow"][4])
    c.vline(21, 34, 39, g6)
    c.vline(22, 34, 39, R["green"][4])
    c.vline(23, 34, 39, R["pink"][4])
    c.vline(24, 34, 39, R["red"][4])
    c.vline(25, 34, 39, R["blue"][4])
    c.px(28, 35, s5)                           # VHF/UHF knobs
    c.px(28, 37, s5)

    # Bot Item 3 (Right x=32..41, y=33..41): Red Toolbox + Copper Coil
    c.box(32, 36, 41, 41, OUT, R["red"][2])
    c.hline(33, 40, 37, R["red"][4])
    c.px(36, 38, s6)                           # chrome latch
    c.box(34, 32, 39, 36, OUT, R["orange"][4]) # copper wire coil on top
    c.hline(35, 38, 33, R["yellow"][4])

    # Front Slotted Angle-Steel Vertical Posts (x=2..4 & x=43..45, y=3..46)
    for px0 in (2, 43):
        c.box(px0, 3, px0 + 2, 46, OUT, s4)
        c.vline(px0 + 1, 4, 45, s5)
        for sy in range(6, 44, 3):
            c.px(px0 + 1, sy, k1)
        c.rect(px0, 45, px0 + 2, 46, k2)
        c.hline(px0, px0 + 2, 46, OUT)
    return c


# ---------------------------------------------------------------------------
# 8. cp-w01-blk-safe.png — 32x32 (2x2, Class A)
#    생체인식 암시장 강철 금고
# ---------------------------------------------------------------------------
def draw_safe() -> Canvas:
    c = Canvas(32, 32)
    OUT = R["kuro"][0]
    k1, k2, k3, k4 = R["kuro"][1], R["kuro"][2], R["kuro"][3], R["kuro"][4]
    s2, s3, s4, s5, s6 = R["steel"][2], R["steel"][3], R["steel"][4], R["steel"][5], R["steel"][6]
    g4, g5, g6 = R["glass"][4], R["glass"][5], R["glass"][6]

    # 3/4 Thick Armored Vault Roof (y=2..11, 10px visible top depth)
    c.hline(5, 26, 2, OUT)
    c.hline(4, 27, 3, OUT)
    c.rect(5, 3, 26, 3, s5)
    c.box(3, 4, 28, 11, OUT, k3)
    c.hline(4, 27, 4, s4)
    c.vline(4, 4, 10, s4)
    c.vline(27, 4, 10, k2)

    # Top recessed armor plate + corner rivets + lifting lug
    c.bevel_panel(6, 5, 25, 9, s2, k1, s4)
    for rx, ry in ((7, 6), (24, 6), (7, 8), (24, 8)):
        c.px(rx, ry, s6)
    c.rect(13, 6, 18, 8, k2)
    c.hline(14, 17, 7, s5)
    c.hline(4, 27, 10, s5)
    c.hline(3, 28, 11, OUT)

    # Front Heavy Vault Body (y=12..28)
    c.box(3, 12, 28, 28, OUT, k2)
    c.vline(4, 12, 27, s3)
    for ry in (13, 18, 23, 27):
        c.px(4, ry, s5)

    # External Heavy Barrel Hinges on Right (x=26..28)
    for hy in (14, 22):
        c.box(26, hy, 28, hy + 4, OUT, s4)
        c.vline(27, hy + 1, hy + 3, s6)

    # Recessed Vault Door (x=6..25, y=13..26)
    c.box(6, 13, 25, 26, OUT, k3)
    c.hline(7, 24, 14, s3)
    # Visible chrome locking bolts on left door seam
    for by in (15, 19, 24):
        c.px(6, by, R["coolwhite"][5])

    # Left: 3-Spoke Chrome Tri-Handle Wheel (x=8..15, y=16..23)
    c.rect(9, 17, 14, 22, k1)          # cast shadow disc
    c.hline(10, 13, 16, s5)            # outer wheel rim
    c.hline(10, 13, 23, s3)
    c.vline(8, 18, 21, s5)
    c.vline(15, 18, 21, s3)
    # 3 spokes + gleaming chrome hub
    c.vline(11, 17, 19, s6)
    c.line(9, 22, 11, 20, s5)
    c.line(14, 22, 12, 20, s4)
    c.rect(11, 19, 12, 20, R["coolwhite"][5])

    # Right: Glowing Neon Cyan Biometric Fingerprint Scanner (x=17..23, y=15..23)
    c.box(17, 15, 24, 23, OUT, k1)
    c.px(18, 16, R["green"][5])        # power LED
    c.px(20, 16, R["pink"][4])         # encrypted link LED
    c.px(22, 16, R["orange"][4])
    # Illuminated cyan fingerprint pad
    c.rect(18, 18, 23, 22, g4)
    c.rect(19, 19, 22, 21, g6)
    c.px(20, 20, R["teal"][4])         # fingerprint ridge whorl
    c.px(21, 20, R["white"][6])

    # Caution stripe on door bottom (y=25)
    for hx in range(8, 24):
        c.px(hx, 25, R["yellow"][3] if (hx // 2) % 2 == 0 else k1)

    # Heavy Vault Base Feet (y=29..30)
    c.box(4, 28, 10, 30, OUT, k2)
    c.hline(5, 9, 29, s3)
    c.box(21, 28, 27, 30, OUT, k2)
    c.hline(22, 26, 29, s3)
    c.hline(11, 20, 28, OUT)
    return c


# ---------------------------------------------------------------------------
# 9. cp-w01-blk-turr.png — 32x32 (2x2, Class A)
#    진열용 접이식 소형 경비 포탑
# ---------------------------------------------------------------------------
def draw_turr() -> Canvas:
    c = Canvas(32, 32)
    OUT = R["kuro"][0]
    k1, k2, k3, k4 = R["kuro"][1], R["kuro"][2], R["kuro"][3], R["kuro"][4]
    s2, s3, s4, s5, s6 = R["steel"][2], R["steel"][3], R["steel"][4], R["steel"][5], R["steel"][6]

    # Rear 3rd Stabilizer Leg (drawn first so it sits cleanly behind center column)
    c.box(14, 21, 17, 25, OUT, k2)
    c.hline(15, 16, 24, s3)

    # Central Rotating Azimuth Pedestal (x=12..19, y=15..21)
    c.box(12, 15, 19, 21, OUT, k2)
    c.hline(13, 18, 18, R["glass"][6])     # glowing cyan servo ring
    c.hline(13, 18, 19, s4)

    # Front-Left & Front-Right Deployed Tripod Legs (splaying to y=29)
    # Left leg
    for step in range(6):
        lx = 11 - step
        ly = 20 + step
        c.rect(lx - 1, ly, lx + 1, ly + 1, s3)
        c.px(lx - 1, ly, OUT)
        c.px(lx + 2, ly + 1, OUT)
        c.px(lx, ly, s5)
    # Left yellow hazard knee servo + wide claw footpad
    c.box(7, 22, 9, 24, OUT, R["yellow"][4])
    c.box(2, 26, 7, 29, OUT, k3)
    c.hline(3, 6, 27, s4)
    c.px(4, 28, R["yellow"][3])

    # Right leg
    for step in range(6):
        rx = 20 + step
        ry = 20 + step
        c.rect(rx - 1, ry, rx + 1, ry + 1, s3)
        c.px(rx + 1, ry, OUT)
        c.px(rx - 2, ry + 1, OUT)
        c.px(rx, ry, s4)
    # Right yellow hazard knee servo + wide claw footpad
    c.box(22, 22, 24, 24, OUT, R["yellow"][4])
    c.box(24, 26, 29, 29, OUT, k3)
    c.hline(25, 28, 27, s4)
    c.px(27, 28, R["yellow"][3])

    # Left Side Olive Ammo Drum + Brass Bullet Belt (x=4..8, y=7..13)
    c.box(4, 7, 8, 13, OUT, R["moss"][2])
    c.hline(5, 7, 8, R["moss"][4])
    c.vline(8, 9, 11, R["yellow"][4])      # brass ammo feed

    # Right Side Comms Antenna & Targeter Pod (x=23..26, y=3..12)
    c.vline(25, 3, 7, OUT)
    c.vline(24, 4, 7, s5)
    c.px(24, 3, R["teal"][5])              # glowing antenna tip
    c.box(23, 8, 26, 13, OUT, R["kawara"][3])
    c.px(24, 10, R["orange"][5])

    # 3/4 Turret Head Carapace (x=8..23, y=3..15)
    # Visible Top Sloped Armor Shell (y=3..9, 7px deep!)
    c.hline(10, 21, 3, OUT)
    c.box(8, 4, 23, 10, OUT, R["kawara"][4])
    c.hline(9, 22, 4, R["kawara"][6])
    c.vline(9, 4, 9, R["kawara"][5])
    # Top ammo-access hatch + hazard ticks
    c.bevel_panel(12, 5, 19, 8, k2, k1, s4)
    c.px(10, 8, R["yellow"][4])
    c.px(21, 8, R["yellow"][4])

    # Front Turret Gimbal & Menacing Crimson Optical Eye (x=8..23, y=10..15)
    c.box(8, 10, 23, 15, OUT, k2)
    # Central Red Optical Sensor Eye (x=13..18, y=10..14)
    c.box(13, 10, 18, 15, OUT, R["red"][1])
    c.rect(14, 11, 17, 14, R["red"][3])
    c.rect(15, 12, 16, 13, R["red"][5])
    c.px(15, 11, R["white"][6])            # hot laser glint

    # Twin Perforated Gun Barrels jutting forward in 3/4 (x=9..11 & x=20..22, y=11..18)
    for bx in (9, 20):
        c.box(bx, 11, bx + 2, 18, OUT, s4)
        c.vline(bx + 1, 12, 16, s6)
        c.px(bx + 1, 13, OUT)              # cooling shroud port
        c.px(bx + 1, 15, OUT)
        c.px(bx + 1, 17, OUT)              # muzzle bore
    return c


# ---------------------------------------------------------------------------
# 10. cp-w01-blk-mat.png — 48x32 (3x2, Class C, decal=true)
#     노란 경고선 작업장 고무 매트(바닥)
# ---------------------------------------------------------------------------
def draw_mat() -> Canvas:
    c = Canvas(48, 32)
    OUT = R["kuro"][0]
    a0, a1, a2, a3 = R["asphalt"][0], R["asphalt"][1], R["asphalt"][2], R["asphalt"][3]
    y1, y2, y3 = R["yellow"][1], R["yellow"][2], R["yellow"][3]

    # Flat walkable decal (1px chamfered rubber corners, no vertical wall)
    c.rect(1, 2, 46, 29, OUT)
    c.hline(2, 45, 1, a3)              # 1px top rubber bevel
    c.vline(1, 2, 29, a2)              # 1px left rubber bevel
    c.hline(2, 45, 30, OUT)            # 1px bottom rubber edge
    c.vline(46, 2, 29, OUT)            # 1px right rubber edge

    # 3px Industrial Yellow/Dark-Slate Hazard Chevron Frame (x=2..45, y=2..29)
    for py in range(2, 30):
        for px in range(2, 46):
            if 5 <= px <= 42 and 5 <= py <= 26:
                continue
            stripe = (px + py) % 6
            if stripe < 3:
                col = y3 if stripe == 1 else y2
            else:
                col = a0 if stripe == 4 else a1
            c.px(px, py, col)

    # Recessed 1px groove separating chevron border from anti-static core
    c.box(5, 5, 42, 26, OUT, a1)

    # Calm Walkable Ribbed Anti-Static Rubber Core (x=6..41, y=6..25)
    for py in range(7, 25, 2):
        c.hline(7, 17, py, a2)
        c.hline(19, 28, py, a2)
        c.hline(30, 40, py, a2)
    # Subtle vertical drainage channels
    c.vline(18, 6, 25, a0)
    c.vline(29, 6, 25, a0)

    # 4 Corner Brass Grounding Studs + Small ESD Caution Tag (bottom-right)
    for gx, gy in ((7, 7), (40, 7), (7, 24), (40, 24)):
        c.px(gx, gy, y2)
    c.box(34, 21, 39, 24, a0, y1)
    c.hline(35, 38, 22, y3)
    return c


ITEMS: list[tuple[str, int, int, callable]] = [
    ("cp-w01-blk-gunw.png", 48, 48, draw_gunw),
    ("cp-w01-blk-cnt.png", 64, 32, draw_cnt),
    ("cp-w01-blk-limb.png", 48, 32, draw_limb),
    ("cp-w01-blk-chip.png", 32, 32, draw_chip),
    ("cp-w01-blk-work.png", 48, 32, draw_work),
    ("cp-w01-blk-case.png", 32, 32, draw_case),
    ("cp-w01-blk-pawn.png", 48, 48, draw_pawn),
    ("cp-w01-blk-safe.png", 32, 32, draw_safe),
    ("cp-w01-blk-turr.png", 32, 32, draw_turr),
    ("cp-w01-blk-mat.png", 48, 32, draw_mat),
]


def build_preview_4x(rendered: list[tuple[str, Image.Image]], out_path: Path) -> None:
    """Build 5x2 contact sheet with 4x NEAREST main view + 1x native inset."""
    cols, rows = 5, 2
    cell_w, cell_h = 280, 250
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (fname, im) in enumerate(rendered):
        col, row = idx % cols, idx // cols
        x0, y0 = col * cell_w, row * cell_h
        w, h = im.size
        stem = Path(fname).stem

        # Cell card & checker stage
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 7, y0 + cell_h - 7],
            fill=(32, 30, 48, 255),
            outline=(65, 66, 87, 255),
        )
        draw.text((x0 + 12, y0 + 11), f"{idx + 1}. {stem} ({w}x{h})", fill=(221, 226, 232, 255))

        stage_x0, stage_y0 = x0 + 12, y0 + 30
        stage_w, stage_h = cell_w - 24, cell_h - 42
        for cy in range(stage_y0, stage_y0 + stage_h, 16):
            for cx in range(stage_x0, stage_x0 + stage_w, 16):
                shade = (42, 40, 58, 255) if ((cx // 16 + cy // 16) % 2 == 0) else (36, 34, 50, 255)
                draw.rectangle(
                    [cx, cy, min(cx + 15, stage_x0 + stage_w - 1), min(cy + 15, stage_y0 + stage_h - 1)],
                    fill=shade,
                )

        # 4x NEAREST main sprite
        im_4x = im.resize((w * 4, h * 4), Image.NEAREST)
        px = stage_x0 + (stage_w - 68 - im_4x.width) // 2 + 4
        py = stage_y0 + (stage_h - im_4x.height) // 2
        sheet.alpha_composite(im_4x, (max(stage_x0 + 4, px), max(stage_y0 + 4, py)))

        # 1x native inset box (top-right inside stage)
        in_x0 = x0 + cell_w - 80
        in_y0 = stage_y0 + 6
        draw.rectangle(
            [in_x0, in_y0, in_x0 + 66, in_y0 + 66],
            fill=(26, 18, 38, 255),
            outline=(84, 144, 168, 255),
        )
        draw.text((in_x0 + 4, in_y0 + 2), "1x", fill=(134, 184, 200, 255))
        ix = in_x0 + (68 - w) // 2
        iy = in_y0 + 12 + (54 - h) // 2
        sheet.alpha_composite(im, (ix, iy))

    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, Image.Image]] = []
    for fname, exp_w, exp_h, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (exp_w, exp_h), f"{fname} size mismatch"
        im = canvas.save(PIECES_DIR / fname)
        rendered.append((fname, im))
        print(f"Generated {fname} ({exp_w}x{exp_h})")
    build_preview_4x(rendered, PREVIEW_PATH)
    print(f"Generated preview sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
