#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c18_b09
(중장비 어태치먼트·소형장비·공사 도구 10종)
Blank-slate 1-Pass object-gen-v2 pixel art generator locked 100% to fable-city.json.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette(PALETTE_PATH)


class Canvas:
    """Palette-locked integer pixel canvas with crisp pixel-art primitives."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        if col is None:
            self.px[x, y] = (0, 0, 0, 0)
            return
        rgb = (col[0], col[1], col[2])
        assert rgb in ALLOWED_RGB and rgb != (0, 0, 0) and col[3] == 255, f"Invalid color {col}"
        self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return (0, 0, 0, 0)
        return self.px[x, y]

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                self.set(xx, yy, col)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for xx in range(x0, x1 + 1):
            self.set(xx, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for yy in range(y0, y1 + 1):
            self.set(x, yy, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for yy in range(y_min, y_max + 1):
            for xx in range(x_min, x_max + 1):
                nx = (xx - cx) / max(rx, 0.01)
                ny = (yy - cy) / max(ry, 0.01)
                if nx * nx + ny * ny <= 1.0:
                    self.set(xx, yy, col)

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx_out: float,
        ry_out: float,
        rx_in: float,
        ry_in: float,
        col: tuple[int, int, int, int],
    ) -> None:
        x_min = int(math.floor(cx - rx_out - 1))
        x_max = int(math.ceil(cx + rx_out + 1))
        y_min = int(math.floor(cy - ry_out - 1))
        y_max = int(math.ceil(cy + ry_out + 1))
        for yy in range(y_min, y_max + 1):
            for xx in range(x_min, x_max + 1):
                nxo = (xx - cx) / max(rx_out, 0.01)
                nyo = (yy - cy) / max(ry_out, 0.01)
                nxi = (xx - cx) / max(rx_in, 0.01)
                nyi = (yy - cy) / max(ry_in, 0.01)
                if nxo * nxo + nyo * nyo <= 1.0 and nxi * nxi + nyi * nyi >= 1.0:
                    self.set(xx, yy, col)

    def save(self, path: Path) -> None:
        # Final self-check before writing
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
        self.img.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. mo2k-c18-mini-excavator (3x3 = 48x48, Form-Class C)
# Compact bright-yellow rubber-tracked mini hydraulic construction excavator
# with glass cab, articulated boom arm, and toothed steel bucket
# ---------------------------------------------------------------------------
def gen_mini_excavator() -> Image.Image:
    c = Canvas(3, 3)  # 48x48
    YL = P["yellow"]
    KR = P["kuro"]
    ST = P["steel"]
    GL = P["glass"]
    OR = P["orange"]
    RD = P["red"]
    SL = P["soil"]
    AS = P["asphalt"]
    WH = P["white"]

    # Ground contact shadow beneath tracks, dozer blade, and bucket
    c.ellipse_fill(15.5, 43.5, 13.0, 2.2, AS[0])
    c.rect(25, 42, 31, 44, AS[0])
    c.ellipse_fill(40.0, 43.5, 6.0, 2.0, AS[0])

    # Far-side rubber track peek (3/4 depth)
    c.rect(6, 33, 24, 35, KR[1])
    c.hline(7, 23, 33, KR[0])

    # Front hydraulic dozer leveling blade (x=24..30, y=35..43)
    c.line(23, 39, 27, 40, KR[2])
    c.line(24, 38, 27, 39, ST[4])  # hydraulic ram
    c.rect(27, 35, 30, 42, YL[0])
    c.rect(28, 36, 29, 40, YL[3])
    c.vline(30, 36, 41, ST[4])
    c.hline(28, 30, 42, ST[2])
    c.set(28, 36, YL[4])

    # Slewing turntable ring under upper house
    c.rect(9, 31, 21, 34, KR[1])
    c.hline(10, 20, 32, ST[2])
    c.hline(10, 20, 33, KR[0])

    # Foreground rubber track assembly (x=4..25, y=35..43)
    c.rect(5, 35, 24, 43, KR[0])
    c.rect(4, 36, 25, 42, KR[0])
    c.rect(5, 36, 24, 42, KR[2])
    # Rubber tread lugs along top and bottom
    for tx in range(6, 24, 2):
        c.set(tx, 35, KR[2])
        c.set(tx, 43, KR[1])
    # Track frame & rollers inside belt
    c.rect(7, 38, 22, 40, KR[1])
    c.hline(8, 21, 38, ST[2])
    for rx in (11, 14, 17, 20):
        c.set(rx, 40, ST[3])
        c.set(rx, 41, KR[3])
    # Rear yellow drive sprocket & front steel idler wheel
    c.rect(5, 37, 8, 41, YL[2])
    c.rect(6, 38, 7, 40, YL[4])
    c.set(6, 39, KR[1])
    c.rect(21, 37, 24, 41, ST[2])
    c.rect(22, 38, 23, 40, ST[4])
    c.set(22, 39, KR[1])

    # Upper rotating house: Rear engine hood & counterweight (x=3..12, y=19..31)
    # Exhaust pipe rising from hood
    c.vline(6, 15, 19, KR[1])
    c.vline(7, 16, 19, ST[2])
    c.set(5, 14, KR[2])
    c.set(6, 14, ST[3])
    # 3/4 Top plane of engine hood
    c.rect(4, 19, 12, 22, YL[4])
    c.hline(4, 12, 19, YL[1])
    c.hline(5, 11, 20, YL[5])
    c.vline(3, 21, 30, YL[0])
    # Side & counterweight body
    c.rect(4, 23, 12, 30, YL[3])
    c.hline(4, 12, 23, YL[5])  # crisp 1px front-top edge
    c.rect(4, 28, 12, 30, YL[2])
    c.hline(3, 22, 31, KR[0])  # bottom trim
    # Black cooling grille louvers & rear taillight
    c.rect(6, 24, 10, 27, KR[0])
    c.hline(7, 9, 25, KR[3])
    c.hline(7, 9, 27, KR[2])
    c.set(4, 25, RD[3])
    c.set(4, 26, RD[4])
    # Black counterweight rub bumper
    c.rect(3, 29, 8, 30, KR[1])

    # Enclosed Glass ROPS Operator Cab (x=11..23, y=9..30)
    # Amber rotating safety beacon on roof
    c.rect(13, 7, 15, 8, OR[3])
    c.set(14, 7, YL[5])
    c.hline(13, 15, 9, KR[1])
    # Cab 3/4 roof slab (y=9..12, 4px deep!)
    c.rect(11, 9, 22, 12, YL[4])
    c.hline(11, 22, 9, YL[1])
    c.hline(12, 21, 10, YL[5])
    c.hline(11, 23, 12, KR[1])  # ROPS roof drip rail
    # Cab glass interior & pillars
    c.rect(11, 13, 22, 24, KR[1])
    # Left side window (x=12..16, y=13..23)
    c.rect(12, 13, 16, 22, GL[1])
    c.line(12, 17, 15, 14, GL[5])
    c.line(13, 19, 16, 16, GL[4])
    # Operator seat & control lever visible through glass
    c.rect(13, 19, 15, 22, KR[2])
    c.vline(19, 19, 22, KR[2])
    c.set(19, 18, OR[4])
    # Right/front angled windshield (x=18..22, y=13..23)
    c.rect(18, 13, 21, 22, GL[2])
    c.vline(22, 14, 23, KR[1])
    c.line(18, 16, 20, 14, GL[6])
    c.line(18, 20, 21, 17, GL[5])
    # Lower yellow cab door & front cowling (y=23..30)
    c.rect(11, 23, 23, 30, YL[3])
    c.hline(12, 22, 23, YL[4])
    c.vline(11, 13, 30, KR[0])
    c.vline(17, 13, 30, KR[1])  # door frame seam
    c.rect(15, 25, 16, 26, KR[1])  # door latch
    c.rect(12, 28, 22, 30, YL[2])
    # Cab front work light
    c.rect(22, 13, 23, 14, WH[6])
    c.set(23, 24, YL[5])

    # Boom base kingpost mount (x=22..26, y=24..29)
    c.rect(22, 25, 25, 29, YL[2])
    c.rect(23, 26, 24, 28, YL[4])
    c.set(24, 27, ST[4])

    # Main Hydraulic Boom rising from (24,26) up-right to apex (33,8)
    # Lower hydraulic lift cylinder under main boom
    c.line(25, 28, 29, 21, KR[1])
    c.line(26, 28, 30, 21, KR[2])
    c.line(29, 21, 32, 15, ST[5])  # shiny chrome piston rod
    # Main curved box-section boom
    for step in range(19):
        bx = 24 + (step * 9) // 18
        by = 26 - step
        c.rect(bx - 1, by - 1, bx + 2, by + 2, YL[0])
    for step in range(19):
        bx = 24 + (step * 9) // 18
        by = 26 - step
        c.rect(bx, by, bx + 1, by + 1, YL[3])
        c.set(bx, by - 1, YL[5])  # 3/4 bright top bevel along boom
        c.set(bx + 1, by + 1, YL[2])

    # Hydraulic hose arches & top dipper-stick cylinder (x=26..37, y=4..11)
    c.line(25, 17, 27, 11, KR[1])  # flexible black hydraulic hose
    c.line(28, 11, 32, 6, KR[0])   # cylinder dark outline
    c.line(28, 10, 32, 5, KR[0])
    c.line(29, 10, 32, 6, KR[2])   # cylinder barrel
    c.line(32, 5, 36, 5, ST[0])    # dark outline above chrome rod for light-tile contrast
    c.line(32, 6, 36, 6, ST[6])    # shiny chrome piston rod to stick ear
    c.line(33, 7, 36, 7, ST[1])
    c.rect(32, 7, 35, 10, YL[4])
    c.set(33, 8, ST[4])            # main boom-to-stick pivot pin
    c.set(34, 8, KR[1])

    # Dipper Stick (Arm) descending from (34,8) down-right to wrist (41,31)
    for step in range(23):
        sx = 34 + (step * 7) // 22
        sy = 9 + step
        c.rect(sx - 1, sy, sx + 2, sy + 1, YL[0])
    for step in range(23):
        sx = 34 + (step * 7) // 22
        sy = 9 + step
        c.set(sx, sy, YL[4])
        c.set(sx + 1, sy, YL[5])   # 3/4 outer-top highlight
        c.set(sx, sy + 1, YL[2])
    # Stick-top bracket ear
    c.rect(35, 5, 37, 8, YL[3])
    c.set(36, 6, ST[4])

    # Bucket hydraulic cylinder along outer face of dipper stick
    c.line(37, 11, 40, 20, KR[1])
    c.line(38, 11, 41, 20, KR[2])
    c.line(40, 21, 42, 28, ST[5])  # chrome rod
    # Wrist linkage dogbones
    c.line(40, 29, 43, 31, YL[3])
    c.set(41, 31, ST[4])

    # Excavated soil/gravel mound under bucket teeth (x=33..40, y=41..44)
    c.rect(34, 42, 40, 44, SL[1])
    c.rect(35, 41, 39, 43, SL[3])
    c.set(36, 41, SL[4])
    c.set(38, 42, ST[2])

    # Heavy Toothed Steel Digging Bucket (x=36..45, y=31..42)
    c.rect(39, 31, 44, 34, ST[0])
    c.rect(40, 32, 43, 34, ST[3])
    c.set(42, 32, YL[3])  # bucket pin
    # Curved steel back shell
    c.rect(40, 34, 45, 40, ST[0])
    c.rect(41, 34, 44, 39, ST[2])
    c.vline(44, 34, 38, ST[4])  # bright 3/4 outer curve
    c.rect(38, 37, 43, 41, ST[0])
    c.rect(39, 37, 42, 40, ST[1])  # dark hollow scoop interior
    c.hline(39, 43, 35, ST[4])
    # Forged steel digging teeth pointing down-left into dirt
    for ty, tx in ((38, 36), (40, 37), (42, 39)):
        c.set(tx, ty, ST[6])
        c.set(tx + 1, ty, ST[4])
        c.set(tx + 1, ty + 1, ST[0])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c18-scissor-lift-yl (2x3 = 32x48, Form-Class C)
# Safety-orange and steel mobile electric scissor-lift aerial work platform
# with criss-cross hydraulic struts and top guardrail deck
# ---------------------------------------------------------------------------
def gen_scissor_lift() -> Image.Image:
    c = Canvas(2, 3)  # 32x48
    OR = P["orange"]
    YL = P["yellow"]
    KR = P["kuro"]
    ST = P["steel"]
    RD = P["red"]
    AS = P["asphalt"]
    BL = P["blue"]

    # Ground contact shadow
    c.rect(3, 44, 28, 46, AS[0])
    c.hline(4, 27, 43, AS[0])

    # Rear wheels (offset higher & darker for 3/4 depth)
    for wx in (4, 24):
        c.rect(wx, 37, wx + 3, 41, KR[0])
        c.rect(wx + 1, 38, wx + 2, 40, KR[2])

    # Scissor Pantograph Struts (2 stacked X stages: y=16..26 & y=26..36)
    # 1) Rear scissor plane (shifted 2px up, shaded darker for authentic 3/4 depth)
    for y_top, y_bot in ((15, 25), (25, 35)):
        c.line(7, y_top, 24, y_bot, OR[0])
        c.line(7, y_top + 1, 24, y_bot + 1, OR[1])
        c.line(24, y_top, 7, y_bot, OR[0])
        c.line(24, y_top + 1, 7, y_bot + 1, OR[1])

    # 2) Internal Diagonal Chrome Hydraulic Lift Cylinders
    c.line(11, 33, 17, 27, KR[2])
    c.line(12, 33, 18, 27, ST[2])
    c.line(17, 27, 21, 22, ST[5])  # lower ram chrome piston
    c.line(10, 23, 15, 19, KR[2])
    c.line(15, 19, 19, 16, ST[6])  # upper ram chrome piston

    # 3) Foreground scissor plane (bright safety-orange struts + steel pivot pins)
    for y_top, y_bot in ((17, 26), (26, 35)):
        # Bar A: top-left to bottom-right
        c.line(6, y_top, 25, y_bot, OR[3])
        c.line(6, y_top + 1, 25, y_bot + 1, OR[0])
        c.line(7, y_top, 25, y_bot - 1, OR[4])
        # Bar B: bottom-left to top-right (crossing in front)
        c.line(6, y_bot, 25, y_top, OR[4])
        c.line(6, y_bot + 1, 25, y_top + 1, OR[1])
        # Center & end steel pivot pins
        cy = (y_top + y_bot) // 2
        c.rect(15, cy, 16, cy + 1, ST[5])
        c.set(7, y_top, ST[4])
        c.set(24, y_top, ST[4])
        c.set(7, y_bot, ST[4])
        c.set(24, y_bot, ST[4])

    # Coiled black control cable along right side of scissor stack
    for yy in range(17, 36, 3):
        c.set(25, yy, KR[1])
        c.set(26, yy + 1, KR[0])

    # Mobile Electric Base Chassis (x=3..28, y=35..43)
    # 3/4 Top deck of base frame
    c.rect(4, 35, 27, 37, KR[2])
    c.hline(4, 27, 35, KR[0])
    c.hline(5, 26, 36, ST[2])
    # Front body of chassis with orange battery & hydraulic compartments
    c.rect(3, 37, 28, 42, OR[0])
    c.rect(4, 38, 27, 41, OR[3])
    c.hline(4, 27, 37, OR[4])  # crisp 1px front edge
    # Left battery box & voltage sticker, center entry ladder step, right motor louvers
    c.rect(5, 38, 12, 41, OR[2])
    c.box_outline(5, 38, 12, 41, OR[0])
    c.rect(8, 39, 9, 40, YL[4])  # hazard decal
    c.rect(13, 38, 18, 42, KR[1])  # center entry step & pothole bar
    c.hline(14, 17, 39, ST[4])
    c.hline(14, 17, 41, ST[3])
    c.rect(19, 38, 26, 41, OR[2])
    c.hline(20, 25, 39, KR[1])
    c.hline(20, 25, 40, OR[4])

    # Foreground heavy non-marking industrial wheels (x=4..8 and x=23..27, y=40..45)
    for wx in (4, 23):
        c.rect(wx, 40, wx + 4, 45, KR[0])
        c.rect(wx + 1, 41, wx + 3, 44, KR[2])
        c.rect(wx + 1, 42, wx + 3, 43, ST[4])
        c.set(wx + 2, 42, ST[6])

    # Top Aerial Work Platform & Open 3/4 Guardrail Cage (x=3..28, y=2..17)
    # Rear guardrail (y=2..11, darker orange for 3/4 depth)
    c.hline(4, 27, 2, OR[0])
    c.hline(4, 27, 3, OR[2])   # back top rail
    c.hline(4, 27, 7, OR[1])   # back mid rail
    for px in (4, 12, 19, 27):
        c.vline(px, 3, 11, OR[1])
    # Side rails connecting back (y=3) to front (y=5)
    c.line(3, 5, 4, 3, OR[3])
    c.line(28, 5, 27, 3, OR[3])
    c.line(3, 9, 4, 7, OR[2])
    c.line(28, 9, 27, 7, OR[2])

    # 3/4 Non-slip Diamond-Plate Steel Platform Deck Floor (y=11..14)
    c.rect(4, 11, 27, 14, ST[2])
    c.hline(4, 27, 11, ST[1])
    for dx in range(5, 27, 2):
        c.set(dx, 12, ST[4])
        c.set(dx + 1, 13, ST[5])

    # Foreground Guardrail (y=5..14, bright safety-orange!)
    for px in (3, 11, 19, 28):
        c.vline(px, 5, 14, OR[4])
        if px in (3, 28):
            c.vline(px, 5, 14, OR[0])
            inner = px + 1 if px == 3 else px - 1
            c.vline(inner, 5, 14, OR[4])
    c.hline(3, 28, 5, OR[5])   # bright front top rail
    c.hline(3, 28, 6, OR[2])
    c.hline(4, 27, 10, OR[4])  # bright front mid rail

    # Solid Orange Perimeter Toe-Board / Kickplate (y=14..17)
    c.rect(3, 14, 28, 17, OR[0])
    c.rect(4, 14, 27, 16, OR[3])
    c.hline(4, 27, 14, OR[5])
    # Yellow/black hazard corner stripes on platform base
    for hx in (4, 6, 25, 27):
        c.set(hx, 15, YL[4])
        c.set(hx, 16, KR[1])
    for hx in (5, 7, 24, 26):
        c.set(hx, 15, KR[1])
        c.set(hx, 16, YL[4])

    # Upper Operator Joystick Control Console mounted on front-right rail (x=21..26, y=3..8)
    c.rect(21, 4, 26, 8, KR[0])
    c.rect(22, 4, 25, 7, KR[2])
    c.hline(22, 25, 4, ST[4])
    c.set(22, 2, OR[4])        # joystick knob
    c.set(22, 3, ST[4])        # joystick shaft
    c.set(24, 5, RD[4])        # red E-stop button
    c.set(25, 6, BL[4])        # drive mode LED

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c18-road-roller-sm (2x2 = 32x32, Form-Class A)
# Compact yellow-and-black walk-behind/ride-on asphalt compaction road roller
# with heavy steel cylindrical drum
# ---------------------------------------------------------------------------
def gen_road_roller() -> Image.Image:
    c = Canvas(2, 2)  # 32x32
    YL = P["yellow"]
    KR = P["kuro"]
    ST = P["steel"]
    OR = P["orange"]
    RD = P["red"]
    AS = P["asphalt"]
    WH = P["white"]

    # Ground shadow under tandem drums
    c.rect(2, 27, 29, 29, AS[0])
    c.hline(3, 28, 26, AS[0])

    # Rear Steel Compaction Drum protruding clearly at rear-left (x=2..10, y=16..28)
    c.rect(2, 17, 10, 27, ST[0])
    c.rect(3, 16, 9, 28, ST[0])
    c.rect(3, 17, 9, 19, ST[4])   # 3/4 cylindrical upper surface
    c.hline(3, 9, 20, ST[6])      # bright metallic highlight band
    c.hline(3, 9, 21, ST[5])
    c.rect(3, 22, 9, 25, ST[2])
    c.rect(3, 26, 9, 27, ST[1])
    c.vline(2, 18, 26, ST[1])

    # ROPS Safety Roll-Bar & Amber Strobe Beacon (x=10..12, y=2..12)
    c.rect(10, 2, 12, 3, KR[0])
    c.set(11, 2, YL[5])
    c.set(11, 3, OR[4])
    c.rect(10, 4, 12, 12, KR[0])
    c.vline(11, 4, 11, KR[2])

    # Operator Seat & Steering Console (x=12..19, y=7..15)
    c.rect(12, 7, 15, 12, KR[0])
    c.rect(13, 8, 14, 11, KR[2])
    c.hline(12, 15, 12, KR[3])
    c.line(16, 8, 19, 9, KR[0])
    c.line(16, 9, 19, 10, KR[3])
    c.vline(17, 10, 13, KR[1])

    # Class A Thick Yellow Rear Engine Hood & Chassis (x=5..19, y=11..23)
    c.vline(7, 8, 11, KR[0])
    c.vline(8, 9, 11, KR[2])
    c.set(6, 8, KR[1])
    # 5px flat 3/4 rectangular top plane on engine hood (x=6..13, y=11..15)
    c.rect(5, 11, 14, 16, YL[0])
    c.rect(6, 11, 13, 15, YL[4])
    c.hline(6, 13, 11, YL[2])
    c.hline(6, 13, 12, YL[5])
    c.set(9, 13, KR[1])  # fuel cap
    # 1px bright front-top edge (y=15) + 1px eave shadow (y=16) + vertical engine body (y=17..22)
    c.hline(6, 18, 15, YL[5])
    c.rect(5, 16, 19, 23, YL[0])
    c.hline(6, 18, 16, YL[2])
    c.rect(6, 17, 18, 22, YL[3])
    c.rect(15, 13, 19, 16, YL[4])  # front steering pedestal 3/4 top
    c.hline(15, 18, 13, YL[5])
    c.vline(19, 13, 21, YL[0])
    c.set(17, 14, RD[4])           # dashboard gauge LED
    # Engine side dark louver vents
    c.rect(7, 17, 12, 20, KR[0])
    c.hline(8, 11, 18, KR[2])
    c.hline(8, 11, 20, KR[2])
    # Articulated center hinge & black/yellow hazard skirt
    c.vline(14, 16, 22, KR[1])
    for hx in range(6, 18, 2):
        c.set(hx, 21, KR[1])
        c.set(hx + 1, 21, YL[4])
    # Rear drum yellow axle fork & black scraper bar
    c.rect(5, 22, 7, 25, YL[3])
    c.hline(3, 9, 23, KR[1])

    # Massive Front Vibratory Steel Compaction Drum (x=20..29, y=14..28)
    c.rect(20, 15, 29, 27, ST[0])
    c.rect(21, 14, 28, 28, ST[0])
    # 5px 3/4 cylindrical top plane + metallic barrel curvature
    c.rect(21, 15, 28, 19, ST[4])
    c.hline(21, 28, 16, ST[5])
    c.hline(21, 28, 19, ST[6])  # bright cylinder highlight ridge
    c.hline(21, 28, 20, ST[5])
    c.rect(21, 21, 28, 24, ST[3])
    c.rect(21, 25, 28, 26, ST[2])
    c.hline(21, 28, 27, ST[1])
    c.vline(28, 16, 26, ST[2])  # curved right cylinder bevel

    # Heavy yellow front yoke fork & water sprinkler bar over front drum
    c.rect(20, 13, 28, 14, ST[0])
    c.hline(21, 27, 13, WH[5])  # white water-sprinkler pipe
    c.set(22, 13, OR[4])
    c.set(26, 13, OR[4])
    # Side yoke arm gripping front drum hub
    c.rect(18, 16, 24, 19, YL[0])
    c.rect(19, 17, 23, 18, YL[4])
    c.hline(19, 23, 16, YL[5])
    c.rect(22, 19, 25, 23, YL[0])
    c.rect(23, 19, 24, 22, YL[3])
    c.set(23, 21, RD[4])        # red vibratory exciter hub cap
    c.set(19, 14, WH[6])        # front work lamp

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c18-plate-compactor (2x2 = 32x32, Form-Class C)
# Construction sidewalk paving equipment pair: yellow vibrating plate compactor
# beside a wheeled red concrete floor saw
# ---------------------------------------------------------------------------
def gen_plate_compactor() -> Image.Image:
    c = Canvas(2, 2)  # 32x32
    YL = P["yellow"]
    RD = P["red"]
    KR = P["kuro"]
    ST = P["steel"]
    WH = P["white"]
    GL = P["glass"]
    BL = P["blue"]
    AS = P["asphalt"]

    # Ground shadows for both machines
    c.rect(2, 27, 15, 29, AS[0])
    c.rect(17, 27, 30, 29, AS[0])

    # === LEFT: Yellow Vibrating Plate Compactor (x=1..15, y=6..28) ===
    # Angled folding black tubular operator handle (x=1..6, y=6..18)
    c.line(2, 7, 6, 17, KR[0])
    c.line(3, 7, 7, 17, KR[2])
    c.line(1, 9, 5, 19, KR[1])
    c.rect(1, 6, 4, 8, KR[2])  # top foam grip crossbar
    c.hline(1, 4, 6, KR[4])

    # Heavy flat steel vibrating baseplate with upturned front ski nose (x=2..15, y=23..28)
    c.rect(2, 25, 14, 28, ST[0])
    c.rect(3, 25, 13, 27, ST[3])
    c.hline(3, 13, 25, ST[5])  # 3/4 top surface of base plate
    # Upturned front ski lip at right (x=13..15, y=23..26)
    c.set(14, 24, ST[5])
    c.set(15, 23, ST[6])
    c.set(14, 25, ST[3])
    c.set(15, 24, ST[2])

    # Eccentric vibrator housing at front of plate (x=10..13, y=21..25)
    c.rect(10, 21, 13, 25, YL[0])
    c.rect(11, 22, 12, 24, YL[3])
    c.set(11, 22, YL[5])

    # Yellow tubular protective roll cage & 4-stroke gasoline engine (x=3..13, y=13..24)
    c.rect(4, 13, 12, 24, YL[0])
    # Engine interior details
    c.rect(5, 14, 11, 23, KR[1])
    # White fuel tank on top-left
    c.rect(5, 15, 8, 17, WH[5])
    c.hline(5, 8, 15, WH[6])
    c.set(6, 14, RD[3])  # red fuel cap
    # Black muffler & silver cylinder fins on right
    c.rect(9, 15, 11, 18, KR[2])
    c.rect(9, 19, 11, 21, ST[4])
    # Red circular recoil pull-starter on lower left
    c.rect(5, 19, 8, 22, RD[3])
    c.set(6, 20, KR[1])
    c.set(7, 20, RD[4])
    # Yellow roll-cage bars framing the engine
    c.hline(4, 12, 13, YL[5])
    c.hline(4, 12, 14, YL[3])
    c.vline(4, 14, 23, YL[4])
    c.vline(12, 14, 21, YL[3])
    c.hline(4, 11, 23, YL[3])

    # === RIGHT: Wheeled Red Concrete Floor Saw (x=16..30, y=5..28) ===
    # Push handlebars & top depth-adjustment screw crank (x=16..23, y=5..15)
    c.line(16, 6, 18, 15, KR[1])
    c.line(17, 6, 19, 15, KR[3])
    c.rect(16, 5, 18, 6, KR[2])  # handlebar grip
    # Depth crank wheel on top
    c.hline(20, 23, 7, KR[1])
    c.vline(21, 7, 11, ST[4])
    c.set(23, 6, RD[4])  # crank spinner knob

    # Translucent white cooling water tank mounted on top (x=18..24, y=10..15)
    c.rect(18, 10, 24, 15, WH[1])
    c.rect(19, 10, 23, 12, WH[6])  # 3/4 tank top
    c.rect(19, 13, 23, 14, GL[5])  # visible blue water level inside translucent tank!
    c.set(21, 9, BL[3])            # blue filler cap

    # Red steel floor-saw body chassis (x=17..27, y=15..25)
    c.rect(17, 15, 27, 25, RD[0])
    c.rect(18, 15, 26, 18, RD[4])  # 4px 3/4 top deck
    c.hline(18, 26, 15, RD[5])
    c.rect(18, 19, 25, 24, RD[2])  # front/side body
    c.rect(19, 20, 22, 23, KR[1])  # black drive belt cover
    c.set(20, 21, ST[4])

    # Rear wheels (x=17..20, y=23..28)
    c.rect(17, 23, 20, 28, KR[0])
    c.rect(18, 24, 19, 27, KR[2])
    c.set(18, 25, ST[5])

    # Circular Diamond Concrete Saw Blade & Red Splash Guard at front-right (x=23..30, y=17..28)
    # Gleaming circular silver diamond blade cutting pavement
    c.ellipse_fill(26.5, 23.5, 3.8, 4.3, ST[0])
    c.ellipse_fill(26.5, 23.5, 2.9, 3.4, ST[4])
    c.ellipse_ring(26.5, 23.5, 3.0, 3.5, 2.1, 2.5, ST[6])  # bright diamond cutting rim
    c.set(28, 25, ST[2])        # expansion kerf slot
    c.set(25, 26, ST[2])
    c.set(26, 23, KR[1])        # blade arbor center nut
    # Arched red upper blade guard hood covering upper half of circular disc (y=17..22)
    c.rect(23, 18, 29, 21, RD[0])
    c.rect(24, 17, 28, 21, RD[0])
    c.rect(24, 18, 28, 20, RD[3])
    c.hline(24, 28, 18, RD[5])
    c.set(26, 19, YL[4])        # caution sticker on blade guard
    # Thin water feed hose to blade guard
    c.line(23, 14, 26, 17, BL[3])

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c18-jackhammer-cart (2x2 = 32x32, Form-Class C)
# Heavy pneumatic street-breaking jackhammer leaning on a yellow wheel cart
# trailing a thick coiled air-compressor hose
# ---------------------------------------------------------------------------
def gen_jackhammer_cart() -> Image.Image:
    c = Canvas(2, 2)  # 32x32
    YL = P["yellow"]
    KR = P["kuro"]
    ST = P["steel"]
    OR = P["orange"]
    RD = P["red"]
    AS = P["asphalt"]

    # Ground shadow under cart, breaker tip, and hose coil
    c.ellipse_fill(10.5, 28.0, 8.5, 2.2, AS[0])
    c.ellipse_fill(23.5, 27.5, 6.5, 2.5, AS[0])

    # Broken dark asphalt rubble chunks around breaker tip (x=7..16, y=27..30)
    c.rect(8, 28, 10, 29, AS[3])
    c.set(9, 28, AS[4])
    c.rect(14, 28, 16, 30, AS[2])
    c.set(15, 28, AS[4])

    # === Yellow 2-Wheel Pneumatic Breaker Transport Cart (x=2..18, y=3..28) ===
    # Rear/upper yellow tubular cart handle loop (x=6..14, y=3..19)
    c.rect(7, 3, 13, 4, KR[1])     # top black rubber grip
    c.hline(8, 12, 3, KR[3])
    c.vline(6, 4, 21, YL[3])
    c.vline(5, 5, 20, YL[0])
    c.vline(14, 4, 21, YL[3])
    c.vline(15, 5, 20, YL[0])
    c.hline(6, 14, 13, YL[2])      # cart middle crossbar
    # Cart lower steel cradle & spare chisel bit holder
    c.rect(6, 20, 14, 25, ST[1])
    c.hline(6, 14, 21, YL[4])
    # Spare steel flat chisel bit holstered on left side of cart (x=6..7, y=13..25)
    c.vline(6, 14, 24, ST[5])
    c.vline(7, 14, 24, ST[2])

    # Left & Right Solid Rubber Cart Wheels (x=2..6 & x=14..18, y=20..28)
    for wx in (2, 14):
        c.rect(wx, 21, wx + 4, 27, KR[0])
        c.rect(wx + 1, 20, wx + 3, 28, KR[0])
        c.rect(wx + 1, 21, wx + 3, 27, KR[2])
        c.rect(wx + 1, 23, wx + 3, 25, YL[4])  # bright yellow wheel hub
        c.set(wx + 2, 24, ST[5])

    # === Heavy Pneumatic Street-Breaking Jackhammer (x=5..17, y=6..30) ===
    # Heavy Cast-Iron T-Handlebar & Red Squeeze Throttle (x=5..17, y=6..9)
    c.rect(5, 7, 17, 9, KR[0])
    c.hline(5, 9, 7, KR[3])        # left rubber T-handgrip
    c.hline(13, 17, 7, KR[3])      # right rubber T-handgrip
    c.rect(10, 6, 12, 9, ST[3])    # central valve head
    c.hline(10, 12, 6, ST[5])
    c.hline(13, 16, 6, RD[4])      # red throttle trigger lever!

    # Massive Bolted Pneumatic Hammer Cylinder Body (x=8..14, y=9..22)
    c.rect(8, 9, 14, 22, KR[0])
    # Upper forged steel head
    c.rect(9, 9, 13, 12, ST[3])
    c.vline(10, 9, 12, ST[5])
    # Yellow mid-body silencer/jacket (y=12..17)
    c.rect(9, 12, 13, 17, YL[3])
    c.vline(10, 12, 17, YL[5])
    c.vline(13, 12, 17, YL[1])
    # Side tie-rod bolts & lower fronthead chuck (y=18..22)
    c.vline(8, 11, 20, ST[2])
    c.vline(14, 11, 20, ST[2])
    c.rect(9, 18, 13, 21, ST[2])
    c.vline(10, 18, 21, ST[4])
    # Retainer collar latch (y=21..23)
    c.rect(9, 21, 13, 23, KR[1])
    c.hline(10, 12, 22, ST[3])
    # Long hexagonal steel moil-point breaker bit tapering cleanly to sharp tip (x=10..12, y=23..30)
    c.vline(10, 23, 28, ST[1])
    c.vline(11, 23, 29, ST[6])
    c.vline(12, 23, 28, ST[3])
    c.set(11, 30, ST[4])

    # Brass air-inlet swivel & whip connector on right side of hammer (x=14..17, y=11..13)
    c.rect(14, 11, 16, 13, YL[4])
    c.set(15, 11, YL[5])

    # === Thick Coiled Air-Compressor Hose (x=16..30, y=12..29) ===
    # Trailing hose swooping down from inlet (16,12) into ground coil
    c.line(16, 13, 19, 20, OR[0])
    c.line(17, 13, 20, 20, OR[3])
    c.set(17, 14, OR[4])

    # 3/4 Multi-ring thick orange-red air hose coil on ground (x=17..30, y=19..29)
    c.ellipse_fill(23.5, 24.0, 6.5, 4.8, OR[0])
    # Outer hose ring
    c.ellipse_ring(23.5, 24.0, 6.0, 4.3, 4.3, 2.8, OR[3])
    c.ellipse_ring(23.5, 23.5, 5.8, 3.8, 4.7, 2.9, OR[4])
    # Inner hose coil ring
    c.ellipse_ring(23.5, 24.2, 3.8, 2.5, 2.1, 1.2, OR[2])
    c.hline(21, 26, 22, OR[4])
    # Hollow center ground shadow inside coil
    c.ellipse_fill(23.5, 24.3, 1.8, 1.0, AS[0])
    # Brass Chicago-claw quick-coupler fitting on hose tail (x=27..29, y=25..27)
    c.rect(27, 25, 29, 27, YL[4])
    c.set(28, 25, YL[5])
    c.set(29, 26, ST[4])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c18-survey-total-st (2x3 = 32x48, Form-Class C)
# Bright-yellow surveyor's aluminum tripod mounting a precision
# orange-and-black optical total-station laser transit instrument
# ---------------------------------------------------------------------------
def gen_survey_total_station() -> Image.Image:
    c = Canvas(2, 3)  # 32x48
    YL = P["yellow"]
    OR = P["orange"]
    KR = P["kuro"]
    ST = P["steel"]
    GL = P["glass"]
    RD = P["red"]
    WH = P["white"]
    AS = P["asphalt"]
    CD = P["cedar"]

    # Ground contact shadows at the 3 planted tripod spikes + center benchmark stake
    c.ellipse_fill(5.0, 45.0, 2.5, 1.2, AS[0])
    c.ellipse_fill(26.0, 45.0, 2.5, 1.2, AS[0])
    c.ellipse_fill(18.0, 40.0, 2.2, 1.1, AS[0])
    c.ellipse_fill(15.5, 44.5, 3.0, 1.3, AS[0])

    # Survey wooden benchmark stake & red flagging ribbon directly under plumb center
    c.rect(15, 41, 16, 44, CD[3])
    c.set(15, 41, WH[6])       # white survey tack point
    c.set(14, 42, RD[4])       # red flagging tape tail
    c.set(13, 43, RD[3])
    c.set(17, 42, RD[4])

    # === Rear Tripod Leg (3/4 depth: shorter, ending at y=40, darker yellow) ===
    c.line(16, 20, 18, 32, YL[1])
    c.line(17, 20, 19, 32, YL[2])
    c.rect(17, 32, 19, 33, KR[1])  # leg clamp
    c.line(18, 34, 18, 40, ST[2])  # telescoping aluminum lower spike

    # === Foreground Left & Right Twin-Strut Yellow Surveyor Tripod Legs ===
    # Front-left leg: (11..13, 20) -> (4..6, 35) -> steel spike (4..5, 45)
    for t in range(16):
        lx0 = 11 - (t * 6) // 15
        lx1 = 13 - (t * 6) // 15
        ly = 20 + t
        c.set(lx0 - 1, ly, YL[0])
        c.set(lx0, ly, YL[4])
        c.set(lx1, ly, YL[3])
        c.set(lx1 + 1, ly, YL[0])
        if 3 <= t <= 12:
            c.set((lx0 + lx1) // 2, ly, YL[1])  # twin-strut slot detail
    # Left leg quick-clamp collar & lower aluminum point + foot stirrup
    c.rect(4, 35, 8, 36, KR[1])
    c.set(4, 35, OR[4])  # orange clamp lever
    c.line(6, 37, 5, 44, ST[5])
    c.line(5, 37, 4, 44, ST[2])
    c.hline(3, 6, 42, ST[3])  # foot step spur
    c.set(4, 45, ST[4])

    # Front-right leg: (18..20, 20) -> (24..26, 35) -> steel spike (26..27, 45)
    for t in range(16):
        rx0 = 18 + (t * 6) // 15
        rx1 = 20 + (t * 6) // 15
        ly = 20 + t
        c.set(rx0 - 1, ly, YL[0])
        c.set(rx0, ly, YL[4])
        c.set(rx1, ly, YL[2])
        c.set(rx1 + 1, ly, YL[0])
        if 3 <= t <= 12:
            c.set((rx0 + rx1) // 2, ly, YL[1])
    # Right leg quick-clamp collar & lower aluminum point + foot stirrup
    c.rect(23, 35, 27, 36, KR[1])
    c.set(27, 35, OR[4])
    c.line(25, 37, 26, 44, ST[5])
    c.line(26, 37, 27, 44, ST[2])
    c.hline(25, 28, 42, ST[3])
    c.set(27, 45, ST[4])

    # Center plumb-bob hook under tripod head
    c.vline(15, 21, 23, ST[3])
    c.set(15, 24, YL[4])

    # === Cast-Aluminum Yellow Tripod Head Plate (x=10..21, y=18..20) ===
    c.rect(10, 18, 21, 20, YL[0])
    c.hline(10, 21, 18, YL[5])
    c.hline(11, 20, 19, YL[3])

    # === Black Tribrach Leveling Base & Brass Foot Screws (x=11..20, y=15..17) ===
    c.rect(11, 15, 20, 17, KR[1])
    c.hline(12, 19, 15, KR[3])
    for sx in (12, 16, 19):
        c.set(sx, 17, YL[4])  # 3 brass leveling thumbscrews

    # === Precision Orange-and-Black Optical Total-Station Head (x=10..21, y=3..15) ===
    # Top black carry handle (x=12..19, y=3..5)
    c.hline(12, 19, 3, KR[3])
    c.hline(12, 19, 4, KR[0])
    c.set(12, 5, KR[1])
    c.set(19, 5, KR[1])

    # Safety-orange U-yoke standards & lower alidade housing (x=10..21, y=6..14)
    c.rect(10, 6, 21, 14, OR[0])
    # Left & right orange upright standards
    c.rect(11, 6, 12, 14, OR[4])
    c.set(11, 6, OR[5])
    c.rect(19, 6, 20, 14, OR[3])
    c.set(19, 6, OR[4])
    # Lower alidade body & glowing cyan LCD keyboard screen
    c.rect(11, 12, 20, 14, OR[3])
    c.rect(12, 12, 15, 14, KR[1])
    c.rect(13, 12, 14, 13, GL[5])  # LCD readout
    c.set(17, 13, YL[4])           # tangent motion knob
    c.set(21, 9, YL[4])            # side vertical fine knob

    # Central rotatable black optical telescope & coated laser EDM objective lens (x=13..18, y=6..11)
    c.rect(13, 6, 18, 11, KR[1])
    c.hline(14, 17, 6, KR[3])
    # Circular glass objective lens bezel
    c.rect(14, 7, 17, 10, KR[0])
    c.rect(15, 8, 16, 9, GL[2])
    c.set(15, 8, GL[6])  # crisp lens specular highlight
    c.set(16, 9, GL[4])
    c.set(16, 7, RD[4])  # red laser EDM transceiver aperture!

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c18-site-wheelbarrow (2x2 = 32x32, Form-Class C)
# Weathered blue steel construction wheelbarrow heaped with grey mortar mix,
# brick trowel, and rubber boots beside it
# ---------------------------------------------------------------------------
def gen_site_wheelbarrow() -> Image.Image:
    c = Canvas(2, 2)  # 32x32
    BL = P["blue"]
    NV = P["navy"]
    CN = P["concrete"]
    ST = P["steel"]
    KR = P["kuro"]
    YL = P["yellow"]
    WD = P["wood"]
    FW = P["floorwood"]
    AS = P["asphalt"]

    # Ground contact shadow under wheelbarrow & rubber boots
    c.ellipse_fill(12.5, 27.5, 10.5, 2.0, AS[0])
    c.ellipse_fill(26.8, 28.0, 3.8, 1.8, AS[0])

    # Rear & Front wooden/steel handles extending left (x=1..7, y=13..17)
    c.line(2, 13, 6, 14, WD[2])
    c.set(1, 13, KR[1])
    c.line(1, 15, 6, 16, WD[4])
    c.line(1, 16, 6, 17, WD[1])
    c.rect(1, 15, 2, 16, KR[2])  # foreground black rubber grip

    # Twin steel rear support legs (3/4 staggered: back leg higher/darker, front leg lower/brighter)
    c.line(6, 20, 7, 25, ST[1])
    c.line(8, 25, 9, 21, ST[1])
    c.line(7, 20, 8, 27, ST[3])
    c.line(8, 27, 10, 27, ST[4])
    c.line(10, 27, 11, 21, ST[2])

    # Front steel wheel forks & protruding knobby black pneumatic tire (x=17..23, y=19..28)
    c.line(14, 21, 20, 23, ST[3])
    c.line(14, 22, 20, 24, ST[1])
    c.ellipse_fill(20.2, 23.5, 3.2, 4.2, KR[0])
    c.ellipse_fill(20.2, 23.5, 2.2, 3.1, KR[2])
    c.rect(19, 23, 21, 24, YL[4])  # yellow wheel rim hub
    c.set(20, 23, ST[5])

    # Deep Weathered Royal-Blue Stamped-Steel Tray (x=4..20, y=9..21)
    for yy in range(12, 22):
        inset_l = 4 + (yy - 12) // 2
        inset_r = 20 - (yy - 12) // 3
        c.hline(inset_l, inset_r, yy, BL[2] if yy < 18 else BL[1])
        c.set(inset_l, yy, NV[0])
        c.set(inset_r, yy, NV[0])
    c.hline(8, 17, 21, NV[0])
    # Tray highlight & weathered mortar splatters / steel scratches
    c.hline(6, 17, 15, BL[3])
    c.hline(7, 15, 16, BL[3])
    c.set(10, 17, CN[4])  # dried mortar splash
    c.set(11, 16, CN[5])
    c.set(15, 18, ST[4])  # weathered steel scrape

    # 3/4 Open Rolled Blue Rim & Heaped Wet Grey Mortar Mix (x=4..20, y=7..14)
    c.ellipse_fill(12.2, 11.8, 7.8, 3.0, NV[0])
    c.ellipse_fill(12.2, 11.8, 7.2, 2.5, BL[4])
    c.ellipse_ring(12.2, 11.8, 7.4, 2.7, 6.4, 2.0, BL[5])
    # Plump mounded grey Portland mortar mix rising out of tray
    c.ellipse_fill(12.2, 11.1, 6.2, 2.4, CN[2])
    c.ellipse_fill(12.0, 10.3, 5.0, 2.0, CN[3])
    c.ellipse_fill(11.7, 9.6, 3.6, 1.5, CN[4])
    c.hline(10, 13, 9, CN[5])
    c.set(9, 11, CN[5])
    c.set(15, 11, CN[1])

    # Pointed Steel Mason's Brick Trowel stuck into the mortar heap (x=12..18, y=3..10)
    c.line(12, 9, 14, 6, ST[0])    # crisp dark steel edge for light-ground readability
    c.line(13, 10, 15, 7, ST[5])   # gleaming steel trowel blade
    c.line(14, 10, 15, 8, ST[3])
    c.set(15, 6, ST[1])            # tang neck
    c.line(16, 6, 18, 4, WD[0])    # handle contour
    c.line(16, 5, 18, 3, FW[4])    # turned wooden handle
    c.set(18, 3, FW[5])

    # Pair of Construction Rubber Work Boots beside wheelbarrow (x=24..30, y=18..29)
    # Rear boot (x=24..26, y=18..27)
    c.rect(24, 18, 26, 26, KR[0])
    c.rect(25, 19, 26, 25, NV[1])
    c.hline(24, 26, 18, YL[3])     # yellow cuff stripe
    c.hline(24, 27, 27, YL[2])     # yellow lug sole
    # Foreground boot (x=26..30, y=20..29)
    c.rect(26, 20, 28, 28, KR[0])
    c.vline(27, 21, 27, KR[2])
    c.hline(26, 28, 20, YL[4])     # bright yellow top cuff trim
    c.rect(26, 26, 30, 28, KR[1])  # boot vamp & toe
    c.set(29, 27, YL[4])           # reinforced yellow steel-toe cap
    c.hline(26, 30, 29, YL[3])     # yellow sole

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c18-step-ladder-al (2x3 = 32x48, Form-Class C)
# Tall silver folding aluminum construction A-frame stepladder perched with
# a yellow paint bucket, roller, and warning cone
# ---------------------------------------------------------------------------
def gen_step_ladder() -> Image.Image:
    c = Canvas(2, 3)  # 32x48
    ST = P["steel"]
    YL = P["yellow"]
    BL = P["blue"]
    OR = P["orange"]
    RD = P["red"]
    WH = P["white"]
    KR = P["kuro"]
    AS = P["asphalt"]

    # Ground shadows under all 4 ladder feet & warning cone
    c.line(4, 45, 9, 41, AS[0])
    c.line(18, 45, 22, 41, AS[0])
    c.hline(4, 19, 45, AS[0])
    c.rect(21, 44, 30, 46, AS[0])

    # === Rear Support Frame of A-Frame Ladder (3/4 depth offset right & higher, y=8..41) ===
    c.line(10, 8, 8, 41, ST[1])
    c.line(11, 8, 9, 41, ST[2])
    c.line(17, 8, 22, 41, ST[1])
    c.line(18, 8, 23, 41, ST[3])
    # Rear horizontal X/cross braces
    c.hline(10, 19, 17, ST[1])
    c.hline(9, 21, 28, ST[1])
    c.hline(9, 22, 37, ST[1])
    c.line(10, 18, 20, 27, ST[1])
    c.line(19, 18, 10, 27, ST[1])
    # Rear rubber feet (y=41)
    c.rect(8, 40, 9, 41, KR[1])
    c.rect(22, 40, 23, 41, KR[1])

    # Hinged metal spreader bars linking front and rear stiles (y=23..25)
    c.line(6, 24, 9, 23, ST[3])
    c.line(17, 24, 21, 23, ST[4])
    c.set(19, 24, ST[5])

    # === Foreground Extruded Aluminum Climbing Frame (x=3..19, y=8..45) ===
    # 5 Wide Ribbed Horizontal Aluminum Steps (drawn between front stiles with 3/4 tread!)
    step_ys = (14, 20, 26, 32, 38)
    for sy in step_ys:
        t = (sy - 8) / 37.0
        xl = int(round(8 - 4 * t))
        xr = int(round(16 + 2 * t))
        c.hline(xl, xr, sy, ST[6])      # bright 3/4 step top surface
        c.hline(xl, xr, sy + 1, ST[3])  # step front edge thickness
        c.hline(xl, xr, sy + 2, ST[0])  # under-step shadow
        for rx in range(xl + 2, xr, 2):
            c.set(rx, sy, ST[4])        # anti-slip tread ribs

    # Front-left extruded aluminum channel rail: (8,8) -> (4,44)
    for yy in range(8, 45):
        t = (yy - 8) / 36.0
        xl = int(round(8 - 4 * t))
        c.set(xl - 1, yy, ST[0])
        c.set(xl, yy, ST[5])
        c.set(xl + 1, yy, ST[2])

    # Front-right extruded aluminum channel rail: (16,8) -> (18,44)
    for yy in range(8, 45):
        t = (yy - 8) / 36.0
        xr = int(round(16 + 2 * t))
        c.set(xr - 1, yy, ST[2])
        c.set(xr, yy, ST[5])
        c.set(xr + 1, yy, ST[0])

    # Front non-slip black rubber feet (y=43..45)
    c.rect(3, 43, 5, 45, KR[0])
    c.set(4, 44, KR[2])
    c.rect(17, 43, 19, 45, KR[0])
    c.set(18, 44, KR[2])

    # Molded Heavy-Duty Blue Top Platform Cap (x=7..18, y=6..9)
    c.rect(7, 6, 18, 9, BL[0])
    c.rect(8, 6, 17, 8, BL[4])
    c.hline(8, 17, 6, BL[5])
    c.hline(8, 17, 8, BL[2])

    # === Yellow Paint Bucket Perched on Top Cap (x=9..15, y=0..6) ===
    c.rect(9, 1, 15, 6, YL[0])
    c.hline(10, 14, 0, ST[1])       # crisp dark top rim contour
    c.rect(10, 2, 14, 6, YL[3])
    c.vline(10, 2, 6, YL[4])
    c.vline(11, 2, 6, YL[5])
    # Wet white paint top rim & drip down bucket side
    c.hline(10, 14, 1, WH[6])
    c.hline(10, 14, 2, WH[4])
    c.vline(12, 2, 4, WH[6])        # realistic white paint drip!
    # Wire bail handle hanging to right
    c.set(15, 3, ST[3])
    c.set(16, 4, ST[4])
    c.set(15, 5, ST[2])

    # === Paint Roller Perched on Upper Shelf/Step (x=13..22, y=9..14) ===
    c.rect(16, 9, 22, 13, ST[1])    # crisp outline around white roller cover
    c.rect(17, 10, 21, 12, WH[5])   # fluffy white paint roller cover
    c.hline(17, 21, 10, WH[6])
    c.hline(17, 21, 12, WH[3])
    c.line(16, 11, 16, 13, ST[4])   # chrome roller cage wire
    c.line(15, 13, 13, 14, RD[4])   # red roller handle resting on top step!

    # === Orange & White Reflective Safety Warning Cone at Right Base (x=21..30, y=32..45) ===
    # Square dark-rubber & orange base pad (x=21..30, y=42..45)
    c.rect(21, 43, 30, 45, KR[0])
    c.rect(21, 42, 30, 44, OR[1])
    c.hline(22, 29, 42, OR[3])
    # Tapered cone body (y=32..42)
    for cy in range(32, 43):
        half = 1 + (cy - 32) // 4
        cx0 = 25 - half
        cx1 = 26 + half
        is_stripe = cy in (35, 36, 39, 40)
        c.set(cx0 - 1 if half < 3 else cx0, cy, OR[0])
        for xx in range(cx0, cx1 + 1):
            if is_stripe:
                col = WH[6] if xx <= 25 else WH[4]
            else:
                col = OR[4] if xx <= 25 else OR[2]
            c.set(xx, cy, col)
        c.set(cx1, cy, OR[0])
    c.hline(25, 26, 32, OR[5])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c18-flood-pump-hose (2x2 = 32x32, Form-Class C)
# Red tubular-frame portable gasoline dewatering pump connected to a
# flat-rolled blue heavy-duty discharge hose
# ---------------------------------------------------------------------------
def gen_flood_pump_hose() -> Image.Image:
    c = Canvas(2, 2)  # 32x32
    RD = P["red"]
    BL = P["blue"]
    NV = P["navy"]
    ST = P["steel"]
    KR = P["kuro"]
    YL = P["yellow"]
    OR = P["orange"]
    WH = P["white"]
    AS = P["asphalt"]

    # Ground shadows under pump skid & blue hose coil
    c.rect(2, 27, 19, 29, AS[0])
    c.ellipse_fill(24.5, 27.8, 5.8, 2.0, AS[0])

    # === Red Tubular Roll-Cage Rear Frame (3/4 depth offset higher/darker: y=6..24) ===
    c.hline(4, 17, 6, RD[1])
    c.hline(4, 17, 7, RD[2])
    c.vline(4, 7, 24, RD[1])
    c.vline(17, 7, 14, RD[1])
    # Side top link pipes connecting back frame (y=6) to front frame (y=8)
    c.line(2, 8, 4, 6, RD[3])
    c.line(18, 8, 17, 6, RD[3])

    # === Engine & Centrifugal Trash Pump Inside Cage (x=4..17, y=9..25) ===
    # Left: 4-Stroke Gasoline Engine (x=4..11, y=9..24)
    # Black muffler & air box at top-rear
    c.rect(9, 9, 12, 13, KR[1])
    c.hline(9, 11, 9, KR[3])
    # Red top fuel tank (x=4..10, y=10..13)
    c.rect(4, 10, 10, 13, RD[3])
    c.hline(5, 9, 10, RD[5])
    c.set(7, 9, KR[1])  # black gas cap
    # Silver finned cylinder head & crankcase
    c.rect(8, 14, 11, 23, ST[2])
    c.hline(9, 11, 15, ST[4])
    c.hline(9, 11, 17, ST[4])
    # Round crimson recoil pull-cord starter on front-left (x=4..9, y=15..22)
    c.rect(4, 15, 9, 22, RD[0])
    c.rect(5, 16, 8, 21, RD[3])
    c.rect(6, 18, 7, 19, KR[1])  # starter center hub
    c.set(9, 15, WH[5])          # white pull-cord T-handle

    # Right: Cast-Aluminum Volute Centrifugal Water Pump Casing (x=11..17, y=12..24)
    c.rect(11, 13, 17, 24, ST[0])
    c.rect(12, 14, 16, 23, ST[3])
    c.hline(12, 16, 14, ST[5])  # bright 3/4 top of snail volute
    c.set(14, 12, YL[4])        # brass priming plug on top!
    c.set(14, 13, ST[4])
    # Dark front suction intake port flange (x=13..16, y=18..22)
    c.rect(13, 18, 16, 22, ST[1])
    c.rect(14, 19, 15, 21, KR[0])
    c.set(13, 18, ST[5])
    c.set(16, 18, ST[5])
    # Top-right discharge outlet elbow pointing right into Camlock coupling (x=15..19, y=13..16)
    c.rect(15, 13, 18, 16, ST[4])
    c.hline(15, 18, 13, ST[6])

    # === Foreground Red Tubular Roll-Cage Frame (x=2..18, y=8..28) ===
    c.hline(2, 18, 8, RD[4])    # bright front top crossbar
    c.hline(2, 18, 9, RD[1])
    c.vline(2, 8, 26, RD[0])
    c.vline(3, 9, 25, RD[4])    # left front upright tube
    c.vline(18, 8, 26, RD[0])
    c.vline(17, 17, 25, RD[3])  # right front upright tube below discharge pipe
    c.hline(2, 18, 25, RD[3])   # lower front skid bar
    c.hline(2, 18, 26, RD[0])
    # 4 black rubber anti-vibration feet
    for fx in (3, 16):
        c.rect(fx, 27, fx + 1, 28, KR[1])

    # === Aluminum Camlock Quick-Coupler & Flat-Rolled Blue Discharge Hose (x=18..30, y=13..29) ===
    # Camlock quick-coupler linking pump discharge to blue layflat hose
    c.rect(18, 13, 20, 16, ST[5])
    c.set(19, 13, YL[4])        # brass cam-lock lever
    c.set(19, 16, ST[2])
    # Connecting blue layflat ribbon feeding into upright/tilted spiral roll
    c.rect(20, 14, 23, 16, BL[4])
    c.hline(20, 23, 14, BL[5])

    # Large 3/4 Flat-Rolled Royal-Blue Heavy-Duty PVC Hose Reel/Roll (x=19..30, y=15..28)
    c.ellipse_fill(23.8, 21.3, 4.8, 5.8, NV[0])
    c.ellipse_fill(23.6, 21.3, 4.0, 5.0, BL[4])  # 3/4 ribbon width across top-left
    # Foreground spiral face of the rolled flat hose (x=20..29, y=16..28)
    c.ellipse_fill(25.0, 22.0, 4.5, 5.6, NV[0])
    c.ellipse_fill(25.0, 22.0, 3.7, 4.7, BL[3])
    # Concentric spiral grooves showing tightly wound flat hose layers
    c.ellipse_ring(25.0, 22.0, 3.2, 4.0, 2.5, 3.1, NV[1])
    c.ellipse_ring(25.0, 22.0, 2.4, 3.0, 1.7, 2.1, BL[4])
    # Bright 3/4 top-left ribbon sheen across flat roll width
    c.hline(22, 26, 16, BL[5])
    c.hline(21, 24, 17, BL[4])
    # Center aluminum hub & flat hose tail lying on floor at bottom-right with silver coupling
    c.rect(24, 21, 26, 23, ST[5])
    c.set(25, 22, KR[1])
    c.rect(24, 26, 30, 28, NV[0])
    c.hline(25, 28, 27, BL[4])
    c.rect(28, 26, 30, 28, ST[1])
    c.set(29, 27, ST[6])        # gleaming aluminum discharge coupling nozzle
    c.line(23, 16, 25, 18, OR[4])  # orange cinch strap across top of roll

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c18-site-blueprint-t (3x2 = 48x32, Form-Class A)
# Plywood sawhorse jobsite supervisor table spread with unrolled architectural
# blue-line drawings, yellow hardhat, radio, and coffee thermos
# ---------------------------------------------------------------------------
def gen_site_blueprint_table() -> Image.Image:
    c = Canvas(3, 2)  # 48x32
    CD = P["cedar"]
    WD = P["wood"]
    YL = P["yellow"]
    BL = P["blue"]
    NV = P["navy"]
    WH = P["white"]
    KR = P["kuro"]
    ST = P["steel"]
    RD = P["red"]
    GR = P["green"]
    OR = P["orange"]
    AS = P["asphalt"]

    # Ground contact shadow underneath both sawhorses
    c.rect(4, 27, 44, 30, AS[0])
    c.hline(5, 43, 26, AS[0])

    # === Twin Jobsite Sawhorses Underneath Table (x=5..15 & x=32..42, y=19..29) ===
    # Rear sawhorse legs (3/4 depth offset ending higher at y=26, darker tone)
    for rx in (8, 14, 33, 39):
        c.vline(rx, 20, 26, YL[1])
        c.vline(rx + 1, 20, 26, WD[1])

    # Lower sawhorse shelf crossbar holding spare rolled white blueprint tubes (x=9..39, y=23..26)
    c.hline(8, 39, 25, WD[2])
    c.hline(8, 39, 26, WD[0])
    # Two rolled spare white architectural drawing tubes resting on the lower shelf!
    c.rect(15, 22, 31, 24, WH[4])
    c.hline(15, 31, 22, WH[6])
    c.vline(23, 22, 24, RD[3])  # red rubber band around blueprint roll
    c.set(31, 23, BL[2])        # spiral roll end opening
    c.rect(17, 24, 33, 25, WH[2])
    c.vline(26, 24, 25, BL[3])

    # Foreground bright-yellow steel A-frame sawhorse legs (y=20..29)
    for lx0, lx1 in ((5, 13), (34, 42)):
        # Left leg of sawhorse
        c.line(lx0 + 2, 20, lx0, 28, YL[0])
        c.line(lx0 + 3, 20, lx0 + 1, 28, YL[4])
        c.line(lx0 + 4, 20, lx0 + 2, 28, YL[2])
        c.rect(lx0, 28, lx0 + 2, 29, KR[1])  # rubber foot
        # Right leg of sawhorse
        c.line(lx1 - 2, 20, lx1, 28, YL[2])
        c.line(lx1 - 1, 20, lx1 + 1, 28, YL[4])
        c.line(lx1, 20, lx1 + 2, 28, YL[0])
        c.rect(lx1, 28, lx1 + 2, 29, KR[1])
        # Horizontal sawhorse A-brace
        c.hline(lx0 + 2, lx1, 24, YL[3])

    # === Class A Rectangular Plywood Jobsite Tabletop (x=2..45, y=6..20) ===
    # Strictly vertical left & right edges (zero trapezoid, zero side face!)
    c.rect(2, 6, 45, 20, WD[0])
    # 12px deep flat 3/4 plywood top plane (x=3..44, y=7..17)
    c.rect(3, 7, 44, 17, CD[5])
    # Subtle warm plywood grain streaks
    c.hline(4, 18, 9, CD[4])
    c.hline(28, 42, 11, CD[4])
    c.hline(5, 22, 14, CD[6])
    c.hline(31, 43, 15, CD[4])
    c.hline(3, 44, 7, CD[4])
    # 1px crisp front-top highlight edge (y=17) + 2px laminated plywood front slab (y=18..19) + 1px eave shadow (y=20)
    c.hline(3, 44, 17, CD[6])
    c.hline(3, 44, 18, CD[3])
    c.hline(3, 44, 19, WD[3])
    c.hline(4, 43, 20, WD[0])

    # === Tabletop Props ===
    # 1) Unrolled Architectural Blue-Line Drawings / Blueprint Sheet (x=9..32, y=7..16)
    c.rect(9, 7, 32, 16, NV[1])
    # Main cyanotype blueprint field
    c.rect(11, 8, 30, 15, BL[3])
    c.box_outline(12, 8, 29, 15, WH[5])  # architectural drawing border frame
    # Crisp white & light-blue floorplan schematic rooms, grid lines & title block
    c.rect(14, 9, 23, 13, BL[2])
    c.box_outline(14, 9, 23, 13, WH[6])
    c.vline(18, 9, 13, WH[5])            # interior partition wall
    c.hline(18, 23, 11, WH[5])           # room divider
    c.set(16, 13, BL[3])                 # doorway gap
    c.rect(25, 12, 28, 14, WH[5])        # bottom-right architectural title block
    c.set(26, 10, RD[4])                 # red supervisor markup checkmark!
    c.set(27, 9, RD[4])
    # Rolled curls at left (x=9..10) and right (x=31..32) edges of unrolled sheet
    c.vline(9, 7, 16, WH[4])
    c.vline(10, 7, 16, WH[6])
    c.vline(31, 7, 16, WH[6])
    c.vline(32, 7, 16, BL[5])
    # Steel scale ruler & red pen resting below/beside blueprint
    c.hline(13, 21, 16, ST[5])
    c.hline(24, 27, 16, RD[4])

    # 2) Rugged Two-Way Jobsite Walkie-Talkie Radio on Left (x=4..7, y=3..15)
    c.vline(5, 3, 8, KR[1])              # whip antenna rising above tabletop
    c.set(5, 3, KR[2])
    c.rect(4, 8, 7, 15, KR[0])
    c.rect(5, 9, 6, 14, KR[2])
    c.set(6, 8, OR[4])                   # orange channel knob
    c.set(5, 10, GR[4])                  # green RX active LED
    c.hline(5, 6, 11, ST[4])             # small LCD / speaker trim
    c.set(4, 11, OR[3])                  # side PTT button

    # 3) Bright-Yellow Construction Supervisor Hardhat on Top-Right (x=33..41, y=3..10)
    c.ellipse_fill(37.5, 8.8, 4.0, 2.0, WD[2])   # contact shadow on plywood
    c.ellipse_fill(37.5, 6.8, 4.1, 3.5, YL[0])   # crisp dark dome contour above tabletop
    c.rect(34, 8, 40, 10, YL[2])                 # helmet brim & front visor
    c.set(33, 9, YL[3])                          # visor lip facing left
    c.ellipse_fill(37.5, 7.0, 3.2, 2.6, YL[3])   # dome
    c.hline(36, 39, 5, YL[5])                    # bright crown ridge highlight
    c.hline(36, 38, 6, YL[4])
    c.set(35, 7, WH[6])                          # front safety badge

    # 4) Stainless-Steel & Red Insulated Coffee Thermos + White Coffee Cup (x=34..43, y=9..16)
    # White coffee mug at (34..37, 12..16)
    c.rect(34, 12, 37, 16, WD[1])
    c.rect(35, 13, 36, 15, WH[5])
    c.hline(35, 36, 12, WD[2])           # dark hot coffee inside rim
    c.set(34, 13, WH[6])
    # Tall stainless thermos bottle with crimson drinking-cup cap at (39..43, 9..16)
    c.rect(39, 9, 43, 16, KR[0])
    c.rect(40, 9, 42, 11, RD[3])         # red thermos cap
    c.hline(40, 42, 9, RD[5])
    c.rect(40, 12, 42, 15, ST[4])        # brushed stainless cylinder body
    c.vline(40, 12, 15, ST[6])           # bright vertical chrome highlight
    c.vline(42, 12, 15, ST[2])

    return c.img


ITEMS = [
    ("mo2k-c18-mini-excavator", "mini-excavator (3x3 Cls-C)", 3, 3, gen_mini_excavator),
    ("mo2k-c18-scissor-lift-yl", "scissor-lift-yl (2x3 Cls-C)", 2, 3, gen_scissor_lift),
    ("mo2k-c18-road-roller-sm", "road-roller-sm (2x2 Cls-A)", 2, 2, gen_road_roller),
    ("mo2k-c18-plate-compactor", "plate-compactor (2x2 Cls-C)", 2, 2, gen_plate_compactor),
    ("mo2k-c18-jackhammer-cart", "jackhammer-cart (2x2 Cls-C)", 2, 2, gen_jackhammer_cart),
    ("mo2k-c18-survey-total-st", "survey-total-st (2x3 Cls-C)", 2, 3, gen_survey_total_station),
    ("mo2k-c18-site-wheelbarrow", "site-wheelbarrow (2x2 Cls-C)", 2, 2, gen_site_wheelbarrow),
    ("mo2k-c18-step-ladder-al", "step-ladder-al (2x3 Cls-C)", 2, 3, gen_step_ladder),
    ("mo2k-c18-flood-pump-hose", "flood-pump-hose (2x2 Cls-C)", 2, 2, gen_flood_pump_hose),
    ("mo2k-c18-site-blueprint-t", "site-blueprint-t (3x2 Cls-A)", 3, 2, gen_site_blueprint_table),
]


def build_preview_4x(rendered: list[tuple[str, str, int, int, Image.Image]]) -> None:
    scale = 4
    cols = 4
    rows = math.ceil(len(rendered) / cols)
    card_w, card_h = 300, 290
    pad = 16
    header_h = 38
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    bg_col = (38, 40, 52, 255)
    card_bg = (46, 49, 64, 255)
    card_border = (86, 90, 110, 255)
    chk_a = (54, 57, 74, 255)
    chk_b = (62, 66, 84, 255)
    grid_border = (98, 103, 126, 255)
    txt_col = (232, 234, 242, 255)
    sub_col = (182, 188, 208, 255)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg_col)
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 12),
        "Modern Objects 2000 - c18_b09 (Construction Equipment & Tools 10 pcs) | 4x QA Preview | fable-city.json locked",
        fill=txt_col,
        font=font,
    )

    for idx, (_item_id, label, wt, ht, img) in enumerate(rendered):
        r = idx // cols
        c_idx = idx % cols
        cx = pad + c_idx * (card_w + pad)
        cy = header_h + pad + r * (card_h + pad)

        draw.rectangle([cx, cy, cx + card_w, cy + card_h], fill=card_bg, outline=card_border, width=1)
        draw.text((cx + 10, cy + 8), label, fill=sub_col, font=font)

        up_w = img.width * scale
        up_h = img.height * scale
        gx = cx + (card_w - up_w) // 2
        gy = cy + 28 + (card_h - 36 - up_h) // 2

        # Draw 16px tile checkerboard (each 16px tile = 64x64 at 4x, sub-checkers 8px = 32x32)
        for ty in range(ht * 2):
            for tx in range(wt * 2):
                bx = gx + tx * (8 * scale)
                by = gy + ty * (8 * scale)
                draw.rectangle(
                    [bx, by, bx + 8 * scale - 1, by + 8 * scale - 1],
                    fill=chk_a if (tx + ty) % 2 == 0 else chk_b,
                )
        # 16px tile lines
        for tx in range(wt + 1):
            lx = gx + tx * 16 * scale
            draw.line([(lx, gy), (lx, gy + up_h)], fill=grid_border, width=1)
        for ty in range(ht + 1):
            ly = gy + ty * 16 * scale
            draw.line([(gx, ly), (gx + up_w, ly)], fill=grid_border, width=1)

        up_img = img.resize((up_w, up_h), resample=Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (gx, gy))

    sheet.save(PREVIEW_PATH, format="PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, int, int, Image.Image]] = []
    for item_id, label, wt, ht, fn in ITEMS:
        img = fn()
        assert img.size == (wt * 16, ht * 16), f"Size mismatch for {item_id}: {img.size}"
        out_path = PIECES_DIR / f"{item_id}.png"
        # Save via Canvas validation already checked or validate again
        px = img.load()
        for y in range(img.height):
            for x in range(img.width):
                r, g, b, a = px[x, y]
                assert a in (0, 255), f"{item_id} alpha={a}"
                if a == 255:
                    assert (r, g, b) in ALLOWED_RGB and (r, g, b) != (0, 0, 0), f"{item_id} rgb={(r,g,b)}"
        img.save(out_path, format="PNG")
        rendered.append((item_id, label, wt, ht, img))
        print(f"[OK] {out_path.name} ({img.width}x{img.height})")

    build_preview_4x(rendered)
    print(f"[OK] {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
