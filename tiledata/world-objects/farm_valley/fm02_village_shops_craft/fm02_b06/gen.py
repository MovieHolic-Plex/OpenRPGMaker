#!/usr/bin/env python3
"""1-Pass pixel-art generator for FM02 batch fm02_b06.

World: farm_valley
Wave: fm02_village_shops_craft / Batch: fm02_b06
Title: 풍차·물레방아·수로·돌다리 인프라 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top plane + front elevation,
             top-left warm daylight; formClass=C decal lies flat and walkable on ground).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared Craft Primitives (Fieldstones, Grass/Flowers, Burlap Sacks)
# ---------------------------------------------------------------------------
def draw_cobble(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    ramp: list[RGBA] | None = None,
    top_plane: bool = False,
    mossy: bool = False,
) -> None:
    """Draw a rounded 3/4 dry-stacked stone block with top-left key light."""
    stn = ramp if ramp is not None else R["stone"]
    mos = R["moss"]
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # Round outer corners on larger stones
            if w >= 4 and h >= 4 and (x in (x0, x1)) and (y in (y0, y1)):
                continue
            if x == x0 or y == y0:
                if x == x0 and y == y0:
                    col = stn[2]
                elif y == y0:
                    col = stn[1]
                else:
                    col = stn[1]
            elif x == x1 or y == y1:
                col = stn[0]
            else:
                if top_plane:
                    if y == y0 + 1 or x == x0 + 1:
                        col = stn[min(len(stn) - 1, 6)]
                    elif y >= y1 - 1:
                        col = stn[3]
                    else:
                        col = stn[4] if (x + y) % 3 != 0 else stn[5]
                else:
                    if y == y0 + 1 and x < x1 - 1:
                        col = stn[5]
                    elif x == x0 + 1 and y < y1 - 1:
                        col = stn[4]
                    elif y == y1 - 1 or x == x1 - 1:
                        col = stn[2]
                    else:
                        col = stn[3] if (x * 3 + y) % 4 != 0 else stn[4]
            c.px(x, y, col)

    if mossy and w >= 4 and h >= 3:
        c.px(x0 + 1, y0 + 1, mos[4])
        c.px(x0 + 2, y0 + 1, mos[3])
        if w >= 5:
            c.px(x0 + 3, y0 + 1, mos[2])
            c.px(x0 + 2, y0 + 2, mos[2])


def draw_grass_tuft(c: Canvas, x: int, y: int, variant: int = 0) -> None:
    """Draw a small cozy pasture grass/clover tuft with optional blossom."""
    lwn = R["lawn"]
    grn = R["green"]
    mos = R["moss"]
    c.px(x, y, lwn[0])
    c.px(x - 1, y, lwn[1])
    c.px(x + 1, y, lwn[1])
    c.px(x - 1, y - 1, lwn[3])
    c.px(x, y - 1, grn[3])
    c.px(x + 1, y - 1, lwn[4])
    c.px(x, y - 2, grn[4] if variant % 2 == 0 else mos[4])
    if variant % 3 == 0:
        c.px(x - 2, y - 1, lwn[2])
        c.px(x - 2, y - 2, grn[4])
    elif variant % 3 == 1:
        c.px(x + 2, y - 1, lwn[2])
        c.px(x + 2, y - 2, lwn[5])


def draw_wildflower(c: Canvas, x: int, y: int, color_kind: str = "yellow") -> None:
    """Tiny 16-bit meadow flower perched on grass."""
    lwn = R["lawn"]
    c.px(x, y + 1, lwn[1])
    if color_kind == "yellow":
        yel = R["yellow"]
        c.px(x, y, yel[5])
        c.px(x - 1, y, yel[4])
        c.px(x, y - 1, yel[4])
    elif color_kind == "pink":
        pnk = R["pink"]
        c.px(x, y, R["yellow"][5])
        c.px(x - 1, y, pnk[4])
        c.px(x + 1, y, pnk[3])
        c.px(x, y - 1, pnk[5])
    else:
        wht = R["white"]
        c.px(x, y, R["yellow"][4])
        c.px(x - 1, y, wht[6])
        c.px(x + 1, y, wht[5])
        c.px(x, y - 1, wht[6])


def draw_burlap_sack(
    c: Canvas,
    cx: int,
    y_bot: int,
    w: int = 12,
    h: int = 14,
    *,
    tone: str = "straw",
    tie_kind: str = "red",
    open_flour: bool = False,
    emblem: str | None = None,
) -> None:
    """Draw a plump 3/4 burlap grain/flour sack with top shoulder, twine tie & ears."""
    if tone == "cream":
        ramp = R["cream"]
        out_dark = R["straw"][0]
        hi_col = R["white"][6]
    elif tone == "kinari":
        ramp = R["kinari"]
        out_dark = R["wood"][1]
        hi_col = R["kinari"][5]
    else:
        ramp = R["straw"]
        out_dark = R["wood"][0]
        hi_col = R["straw"][5]

    cha = R["cha"]
    half = w // 2
    y_neck = y_bot - h + 3

    # Plump rounded sack belly
    for dy in range(y_neck, y_bot + 1):
        t = (dy - y_neck) / max(1, (y_bot - y_neck))
        # Bulge outward around lower-middle belly
        bulge = int(round(math.sin(t * math.pi * 0.88) * 2.0))
        if dy == y_bot:
            bulge = -1
        elif dy == y_neck:
            bulge = -2
        lx = cx - half - bulge // 2 + (1 if bulge < 0 else 0)
        rx = cx + half + (bulge - bulge // 2) - (1 if bulge < 0 else 0)
        for x in range(lx, rx + 1):
            if x == lx or x == rx or dy == y_bot:
                col = out_dark
            elif dy == y_neck:
                col = ramp[1]
            else:
                nx = (x - lx) / max(1, rx - lx)
                # Top-left 3/4 shoulder lighting + woven burlap dither
                weave = ((x + dy) % 3 == 0)
                if t < 0.36 and nx < 0.65:
                    col = hi_col if (t < 0.22 and nx < 0.45) else ramp[min(len(ramp) - 1, 4)]
                elif nx < 0.25 or t < 0.48:
                    col = ramp[4] if not weave else ramp[3]
                elif nx > 0.78 or t > 0.82:
                    col = ramp[1] if nx > 0.88 else ramp[2]
                else:
                    col = ramp[3] if not weave else ramp[2]
            c.px(x, dy, col)

    # Diagonal sack fold crease
    c.px(cx - 2, y_bot - 4, ramp[2])
    c.px(cx - 1, y_bot - 5, ramp[2])
    c.px(cx + 2, y_bot - 3, ramp[1])

    if open_flour:
        # Rolled burlap cuff with bright mounded white flour visible in 3/4 top mouth
        wht = R["white"]
        yel = R["yellow"]
        c.hline(cx - 4, cx + 4, y_neck, out_dark)
        c.hline(cx - 4, cx + 4, y_neck + 1, cha[5])
        c.hline(cx - 3, cx + 3, y_neck + 2, cha[3])
        # Flour mound inside mouth
        c.hline(cx - 3, cx + 3, y_neck, wht[5])
        c.hline(cx - 2, cx + 2, y_neck - 1, wht[6])
        c.px(cx - 1, y_neck - 2, wht[6])
        c.px(cx, y_neck - 2, wht[6])
        c.px(cx + 1, y_neck - 1, yel[5])
        c.px(cx - 4, y_neck, out_dark)
        c.px(cx + 4, y_neck, out_dark)
        c.px(cx - 3, y_neck - 1, out_dark)
        c.px(cx + 3, y_neck - 1, out_dark)
    else:
        # Tied neck twine & flared burlap sack ears
        if tie_kind == "blue":
            tie_hi, tie_lo = R["blue"][4], R["blue"][2]
        elif tie_kind == "hemp":
            tie_hi, tie_lo = cha[6], cha[3]
        else:
            tie_hi, tie_lo = R["aka"][5], R["aka"][2]

        c.hline(cx - 2, cx + 2, y_neck, tie_lo)
        c.px(cx - 1, y_neck, tie_hi)
        c.px(cx, y_neck, tie_hi)
        # Sack ears above tie
        c.hline(cx - 3, cx + 3, y_neck - 1, ramp[4])
        c.px(cx - 3, y_neck - 2, ramp[5 if len(ramp) > 5 else 4])
        c.px(cx - 2, y_neck - 2, hi_col)
        c.px(cx + 2, y_neck - 2, ramp[3])
        c.px(cx + 3, y_neck - 2, ramp[2])
        c.px(cx, y_neck - 1, ramp[2])
        # Crisp ear outline dots
        c.px(cx - 4, y_neck - 1, out_dark)
        c.px(cx + 4, y_neck - 1, out_dark)
        c.px(cx - 3, y_neck - 3, out_dark)
        c.px(cx - 2, y_neck - 3, out_dark)
        c.px(cx + 2, y_neck - 3, out_dark)
        c.px(cx + 3, y_neck - 3, out_dark)
        c.px(cx - 1, y_neck - 2, out_dark)
        c.px(cx + 1, y_neck - 2, out_dark)

    # Optional front mill stencil or patch
    if emblem == "wheat":
        blu = R["blue"]
        c.px(cx, y_bot - 6, blu[3])
        c.px(cx - 1, y_bot - 5, blu[3])
        c.px(cx + 1, y_bot - 5, blu[2])
        c.px(cx, y_bot - 4, blu[2])
    elif emblem == "patch":
        c.rect(cx - 3, y_bot - 6, cx - 1, y_bot - 4, cha[5])
        c.px(cx - 3, y_bot - 6, cha[6])
        c.px(cx - 1, y_bot - 4, cha[3])


# ---------------------------------------------------------------------------
# 1. fm-w02-mil-wheel.png — 48x48 (3x3, Class A)
# 개울가 회전 목조 물레방아 수차
# ---------------------------------------------------------------------------
def make_mil_wheel() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    drk = R["darkwood"]
    flr = R["floorwood"]
    stn = R["stone"]
    mos = R["moss"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    cwt = R["coolwhite"]
    wht = R["white"]
    stl = R["steel"]
    cha = R["cha"]

    # 1) Creek millrace bed & flowing blue stream across bottom (y=33..46)
    # Back stone stream curb
    for bx, bw in ((2, 6), (8, 7), (15, 6), (21, 7), (28, 6), (34, 6), (40, 6)):
        draw_cobble(c, bx, 32, bw, 4, top_plane=True, mossy=(bx % 3 == 0))

    # Stream water body (y=35..43)
    for y in range(35, 44):
        for x in range(2, 46):
            if x in (2, 45):
                col = stn[0]
            elif y == 35:
                col = gls[2] if (x % 4 != 0) else blu[2]
            elif y >= 42:
                col = tel[2] if (x % 3 != 0) else blu[2]
            else:
                wave = (x + y * 2) % 7
                if wave == 0:
                    col = gls[5]
                elif wave in (1, 2):
                    col = blu[4]
                elif wave in (3, 4):
                    col = gls[4]
                else:
                    col = tel[3]
            c.px(x, y, col)

    # Front mossy stone creek bank (left & right edges framing stream)
    for bx, bw in ((2, 7), (9, 6), (35, 6), (41, 5)):
        draw_cobble(c, bx, 42, bw, 5, top_plane=False, mossy=True)
    c.hline(15, 34, 44, gls[2])
    c.hline(16, 33, 45, stn[0])

    # 2) Elevated wooden flume aqueduct on upper-left feeding water onto wheel
    # Trestle support legs under flume (x=4..8, y=10..34)
    c.rect(4, 10, 7, 33, wod[2])
    c.vline(4, 10, 33, wod[0])
    c.vline(5, 10, 33, ced[4])
    c.vline(7, 10, 33, wod[0])
    # Diagonal timber brace
    c.line(7, 18, 14, 10, wod[3])
    c.line(7, 19, 15, 10, wod[1])

    # Overhead flume trough (3/4 open top water channel + cedar side plank)
    c.rect(1, 3, 22, 10, wod[0])
    c.hline(2, 21, 3, ced[5])  # Back flume lip
    # Flowing blue water visible in 3/4 open top channel
    for y in range(4, 7):
        for x in range(1, 23):
            col = gls[5] if (x + y) % 3 != 0 else cwt[5]
            if y == 4:
                col = blu[4] if x % 4 != 0 else gls[5]
            c.px(x, y, col)
    c.hline(2, 22, 7, ced[6])  # Front rim top bevel
    c.hline(2, 21, 8, ced[3])  # Front flume plank face
    c.hline(2, 21, 9, wod[2])
    # Iron flume strap
    c.vline(13, 7, 10, stl[2])
    c.px(13, 7, stl[5])

    # Back stone pier behind wheel axle (x=18..25, y=26..35)
    draw_cobble(c, 18, 28, 7, 6, top_plane=False, mossy=True)

    # 3) 3/4 Timber Waterwheel Drum (back rim at (24,22), front rim at (30,23), R=14)
    cx_b, cy_b = 23.5, 21.5
    cx_f, cy_f = 29.5, 22.5
    rx, ry = 13.5, 14.5

    # Back wheel rim & dark interior spokes
    for deg in range(0, 360, 2):
        rad = math.radians(deg)
        for rr in (0.86, 0.93, 1.0):
            bx = int(round(cx_b + math.cos(rad) * rx * rr))
            by = int(round(cy_b + math.sin(rad) * ry * rr))
            col = drk[1] if rr > 0.96 else (wod[2] if deg > 180 else drk[3])
            c.px(bx, by, col)

    for s_idx in range(8):
        ang = math.radians(s_idx * 45 + 15)
        c.line(
            int(round(cx_b)),
            int(round(cy_b)),
            int(round(cx_b + math.cos(ang) * (rx - 2))),
            int(round(cy_b + math.sin(ang) * (ry - 2))),
            drk[2],
        )

    # 12 Transverse 3/4 Paddle Buckets spanning between back rim and front rim
    # Ordered back-to-front by depth/verticality so overlapping planks layer cleanly
    bucket_angles = [210, 240, 180, 270, 150, 300, 120, 330, 90, 0, 60, 30]
    for deg in bucket_angles:
        rad = math.radians(deg)
        ux, uy = math.cos(rad), math.sin(rad)
        bx0 = int(round(cx_b + ux * (rx - 1.2)))
        by0 = int(round(cy_b + uy * (ry - 1.2)))
        fx0 = int(round(cx_f + ux * (rx - 1.2)))
        fy0 = int(round(cy_f + uy * (ry - 1.2)))
        bx1 = int(round(cx_b + ux * (rx + 0.6)))
        by1 = int(round(cy_b + uy * (ry + 0.6)))
        fx1 = int(round(cx_f + ux * (rx + 0.6)))
        fy1 = int(round(cy_f + uy * (ry + 0.6)))

        # Choose top/front shading based on paddle normal
        if 200 <= deg <= 340:
            # Upper paddles: clearly visible sunlit 3/4 horizontal top planks!
            plank_hi = ced[5] if deg <= 290 else ced[4]
            plank_mid = flr[4]
            plank_edg = wod[1]
        elif deg >= 340 or deg <= 75:
            # Descending wet right-side buckets carrying blue water!
            plank_hi = gls[5]
            plank_mid = wod[3]
            plank_edg = wod[0]
        else:
            # Bottom/lower-left shaded paddles
            plank_hi = wod[3]
            plank_mid = wod[2]
            plank_edg = drk[1]

        for t_step in range(8):
            tf = t_step / 7.0
            px0 = int(round(bx0 + (fx0 - bx0) * tf))
            py0 = int(round(by0 + (fy0 - by0) * tf))
            px1 = int(round(bx1 + (fx1 - bx1) * tf))
            py1 = int(round(by1 + (fy1 - by1) * tf))
            col = plank_edg if t_step in (0, 7) else (plank_hi if t_step <= 3 else plank_mid)
            c.line(px0, py0, px1, py1, col)
            # Moss flecks on some paddles
            if t_step == 4 and deg in (210, 240, 150):
                c.px(px1, py1, mos[3])

    # Waterfall pouring from flume mouth (x=21..25, y=5..12) onto upper buckets + cascading right side
    for y in range(5, 13):
        dx_arc = (y - 5) // 2
        c.px(22 + dx_arc, y, gls[5])
        c.px(23 + dx_arc, y, cwt[5] if y % 2 == 0 else wht[6])
        c.px(24 + dx_arc, y, blu[4])

    # Front wheel spokes (8 sturdy oak spokes)
    for s_idx in range(8):
        ang = math.radians(s_idx * 45 + 15)
        sx1 = int(round(cx_f + math.cos(ang) * (rx - 2.2)))
        sy1 = int(round(cy_f + math.sin(ang) * (ry - 2.2)))
        c.line(int(round(cx_f)), int(round(cy_f)), sx1, sy1, wod[1])
        c.line(int(round(cx_f)) - 1, int(round(cy_f)), sx1 - 1, sy1, ced[4] if sy1 < cy_f else wod[3])

    # Front circular segmented oak rim (3px wide band)
    for y in range(6, 40):
        for x in range(14, 46):
            dx = (x - cx_f) / rx
            dy = (y - cy_f) / ry
            d = math.sqrt(dx * dx + dy * dy)
            if 0.79 <= d <= 1.03:
                if d >= 0.97 or d <= 0.83:
                    col = wod[0]
                else:
                    # Top-left warm sunlight on oak rim + damp moss & water sheen on lower-right
                    if dx + dy < -0.35:
                        col = ced[5] if (x + y) % 5 != 0 else cha[6]
                    elif dx + dy < 0.35:
                        col = ced[4] if (x * 2 + y) % 6 != 0 else mos[3]
                    else:
                        col = wod[2] if (x + y) % 4 != 0 else mos[2]
                c.px(x, y, col)

    # Rim iron bolts
    for s_idx in range(8):
        ang = math.radians(s_idx * 45 + 15)
        bx = int(round(cx_f + math.cos(ang) * (rx * 0.9)))
        by = int(round(cy_f + math.sin(ang) * (ry * 0.9)))
        c.px(bx, by, stl[4])

    # Central axle & iron hub
    c.ellipse(cx_f, cy_f, 3.2, 3.2, stl[1])
    c.ellipse(cx_f, cy_f, 2.2, 2.2, stl[3])
    c.px(int(cx_f) - 1, int(cy_f) - 1, stl[5])
    c.hline(int(cx_b), int(cx_f), int(cy_f), wod[2])

    # 4) Cascading stream spray & splashing droplets on descending paddles & stream surface
    for sx, sy, scol in (
        (41, 14, cwt[5]), (43, 17, gls[5]), (44, 20, wht[6]), (43, 24, gls[6]),
        (45, 26, cwt[4]), (43, 29, wht[6]), (41, 32, gls[5]), (44, 33, cwt[5]),
        (38, 35, wht[6]), (39, 36, cwt[5]), (36, 37, wht[6]), (24, 38, wht[6]),
        (26, 37, cwt[5]), (28, 39, gls[6]), (33, 38, wht[6]), (35, 39, cwt[4]),
        (20, 37, gls[6]), (17, 39, cwt[5]), (40, 39, wht[6]), (42, 37, gls[5]),
    ):
        c.px(sx, sy, scol)
    # Frothy white foam pillow at wheel splash zone
    c.hline(21, 39, 37, cwt[4])
    c.hline(23, 37, 36, wht[6])
    c.hline(34, 41, 38, wht[5])

    # 5) Foreground Mossy Cut-Stone Plinth & A-Frame Axle Bearing Trestle (x=25..35, y=22..44)
    # A-frame diagonal timber legs rising to axle beam
    c.line(26, 36, 29, 24, wod[0])
    c.line(27, 36, 29, 25, ced[4])
    c.line(28, 36, 30, 25, wod[3])
    c.line(34, 36, 31, 24, wod[0])
    c.line(33, 36, 31, 25, wod[2])
    c.line(32, 36, 30, 25, wod[3])
    # Horizontal bearing beam + greased iron pillow block
    c.rect(26, 23, 34, 25, wod[0])
    c.hline(27, 33, 23, ced[5])
    c.hline(27, 33, 24, wod[3])
    c.rect(29, 22, 31, 24, stl[2])
    c.px(29, 22, stl[5])

    # Foreground mossy stone pier base (3/4 top capstone + front masonry)
    draw_cobble(c, 25, 35, 11, 4, top_plane=True, mossy=True)
    draw_cobble(c, 25, 39, 6, 5, top_plane=False, mossy=True)
    draw_cobble(c, 30, 39, 6, 5, top_plane=False, mossy=False)

    # Creek bank grass & wildflower touches
    draw_grass_tuft(c, 4, 42, 0)
    draw_grass_tuft(c, 43, 42, 1)
    draw_wildflower(c, 6, 41, "yellow")
    return c


# ---------------------------------------------------------------------------
# 2. fm-w02-mil-hopper.png — 32x48 (2x3, Class A)
# 방앗간 곡물 투입 목재 호퍼·자루
# ---------------------------------------------------------------------------
def make_mil_hopper() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    ced = R["cedar"]
    flr = R["floorwood"]
    stl = R["steel"]
    cha = R["cha"]
    yel = R["yellow"]
    aka = R["aka"]
    wht = R["white"]

    # 1) Ground contact shadow & low 3/4 timber mill platform (y=33..46)
    c.hline(4, 29, 45, wod[0])
    c.hline(5, 28, 46, wod[0])

    # Platform top plane (x=3..28, y=33..41)
    c.rect(3, 33, 28, 44, wod[0])
    for y in range(34, 42):
        for x in range(4, 28):
            if y in (36, 39):
                col = wod[2]
            elif y == 34 or x == 4:
                col = ced[5]
            else:
                col = flr[4] if (x + y) % 4 != 0 else flr[3]
            c.px(x, y, col)
    # Platform front apron & skid blocks (y=42..44)
    c.hline(4, 27, 42, ced[3])
    c.hline(4, 27, 43, wod[2])
    c.rect(5, 42, 7, 44, wod[1])
    c.px(6, 43, ced[4])
    c.rect(24, 42, 26, 44, wod[1])
    c.px(25, 43, ced[4])

    # 2) Back vertical frame posts (x=5..7, x=24..26)
    for px0 in (5, 24):
        c.rect(px0, 5, px0 + 2, 34, wod[0])
        c.vline(px0 + 1, 6, 33, wod[3])
    # Lower horizontal cross-brace behind chute
    c.hline(6, 25, 25, wod[0])
    c.hline(6, 25, 26, wod[2])

    # 3) 3/4 Open Top Wooden Grain Hopper Mouth (x=3..28, y=2..12)
    c.rect(3, 2, 28, 12, wod[0])
    # Outer sunlit oak rim bevels
    c.hline(4, 27, 3, ced[6])
    c.hline(4, 27, 4, ced[4])
    c.vline(4, 3, 11, ced[5])
    c.vline(27, 3, 11, ced[3])

    # Recessed interior of hopper brimming with mounded golden wheat grain!
    c.hline(5, 26, 5, wod[1])  # North inner hopper wall shadow
    for y in range(6, 11):
        for x in range(5, 27):
            dist_c = abs(x - 15.5) / 11.0
            if y == 6 and dist_c > 0.75:
                col = wod[2]
            else:
                # Golden mounded grain kernels catching top-left sun
                k = (x * 3 + y * 5) % 7
                if y <= 8 and x <= 18:
                    col = yel[5] if k in (0, 1) else (cha[7] if k in (2, 3) else cha[6])
                elif x >= 22 or y == 10:
                    col = cha[4] if k % 2 == 0 else yel[3]
                else:
                    col = cha[6] if k % 2 == 0 else yel[4]
            c.px(x, y, col)

    # Front upper hopper lip (y=11..12) showing crisp 3/4 rim thickness
    c.hline(4, 27, 11, ced[6])
    c.hline(4, 27, 12, wod[1])

    # 4) Tapered Trapezoidal Hopper Funnel Panels (y=13..24)
    for y in range(13, 25):
        t = (y - 13) / 11.0
        inset = int(round(t * 7.0))
        lx = 4 + inset
        rx = 27 - inset
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                col = wod[0]
            elif y in (17, 18):
                # Riveted wrought-iron hoop band
                if x in (lx + 2, 15, rx - 2) and y == 17:
                    col = stl[5]
                else:
                    col = stl[3] if x < 16 else stl[2]
            else:
                # Vertical cedar planks with sunlit left facet & shaded right facet
                if x in (11, 16, 20):
                    col = wod[2]
                elif x < 12:
                    col = ced[5] if y < 17 else ced[4]
                elif x < 19:
                    col = ced[4] if y < 19 else ced[3]
                else:
                    col = ced[2] if x < rx - 1 else wod[2]
            c.px(x, y, col)

    # 5) Bottom Discharge Spout & Wooden Slide-Gate Handle (x=12..19, y=25..30)
    c.rect(12, 25, 19, 29, wod[0])
    c.rect(13, 25, 18, 28, ced[3])
    c.vline(13, 25, 28, ced[5])
    c.hline(12, 19, 25, stl[3])
    c.px(13, 25, stl[5])
    # Slide-gate pull handle protruding right
    c.hline(19, 23, 26, wod[0])
    c.hline(19, 23, 27, aka[5])
    c.hline(19, 23, 28, wod[0])
    c.px(23, 26, aka[6])

    # 6) Foreground Timber Support Posts (x=3..5, x=26..28, y=12..41)
    for px0, is_left in ((3, True), (26, False)):
        c.rect(px0, 12, px0 + 2, 41, wod[0])
        c.vline(px0 + 1, 13, 40, ced[5] if is_left else ced[3])
        # Iron corner brackets fastening hopper to front posts
        c.px(px0 + 1, 13, stl[4])
        c.px(px0 + 1, 14, stl[2])

    # 7) Plump Burlap Flour Sacks Below Spout + Pouring Flour Stream!
    # Right-side tied full sack (drawn first so active center-left sack overlaps slightly)
    draw_burlap_sack(c, 21, 41, w=9, h=12, tone="kinari", tie_kind="red")
    # Center-left open receiving sack directly under chute
    draw_burlap_sack(c, 14, 42, w=11, h=12, tone="straw", open_flour=True, emblem="patch")

    # Active golden-cream grain/flour stream pouring from spout into open sack mouth
    for y in range(29, 33):
        c.px(15, y, wht[6] if y % 2 == 0 else yel[5])
        c.px(16, y, yel[4] if y % 2 == 0 else wht[5])
    # Flour dust pinch on deck
    c.px(8, 40, wht[5])
    c.px(9, 41, yel[5])
    c.px(19, 42, wht[6])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w02-mil-sack.png — 48x32 (3x2, Class A)
# 방앗간 밀가루·곡물 포대 피라미드
# ---------------------------------------------------------------------------
def make_mil_sack() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    flr = R["floorwood"]
    stl = R["steel"]
    cha = R["cha"]
    wht = R["white"]
    yel = R["yellow"]

    # 1) Ground contact shadow (x=4..45, y=28..30)
    c.hline(4, 45, 29, wod[0])
    c.hline(6, 44, 30, wod[0])

    # 2) 3/4 Timber Duckboard Pallet (x=2..45, y=19..28)
    c.rect(2, 19, 45, 28, wod[0])
    # 4 horizontal top deck slats (y=20..25) with dark gaps
    for sy in (20, 22, 24, 25):
        for x in range(3, 45):
            col = ced[5] if (sy == 20 or x < 8) else (flr[4] if (x + sy) % 3 != 0 else flr[3])
            c.px(x, sy, col)
    # Nail dots on slats
    for nx in (6, 23, 41):
        for ny in (20, 22, 25):
            c.px(nx, ny, stl[2])

    # Pallet front cross-beam & 3 square timber runner blocks (y=26..28)
    c.hline(3, 44, 26, ced[3])
    c.hline(3, 44, 27, wod[2])
    for bx in (4, 22, 39):
        c.rect(bx, 26, bx + 4, 28, wod[0])
        c.rect(bx + 1, 26, bx + 3, 27, ced[4])
        c.px(bx + 1, 26, ced[5])

    # 3) Pyramid Stack of Plump Tied Flour & Grain Sacks
    # Back-middle row (2 sacks)
    draw_burlap_sack(c, 16, 21, w=11, h=14, tone="kinari", tie_kind="hemp")
    draw_burlap_sack(c, 31, 21, w=11, h=14, tone="straw", tie_kind="red")

    # Top crown sack perched atop the pyramid (horizontal plump sack)
    # Custom horizontal tied flour sack at (x=16..31, y=2..12)
    crm = R["cream"]
    aka = R["aka"]
    for y in range(3, 12):
        inset = 2 if y in (3, 11) else (1 if y in (4, 10) else 0)
        for x in range(16 + inset, 30 - inset + 1):
            if x in (16 + inset, 30 - inset) or y in (3, 11):
                col = wod[1]
            elif y <= 5:
                col = wht[6] if x < 25 else crm[5]
            elif y <= 8:
                col = crm[5] if (x + y) % 3 != 0 else crm[4]
            else:
                col = crm[3] if x < 26 else crm[2]
            c.px(x, y, col)
    # Tied right neck & flared ears of crown sack at x=30..33
    c.vline(30, 5, 9, aka[3])
    c.px(30, 6, aka[5])
    c.px(30, 7, aka[5])
    c.rect(31, 5, 32, 9, crm[4])
    c.px(31, 4, crm[5])
    c.px(32, 4, wod[1])
    c.px(33, 5, wod[1])
    c.px(33, 6, wod[1])
    c.px(33, 8, wod[1])
    c.px(33, 9, wod[1])
    c.px(32, 10, wod[1])
    c.px(32, 7, wod[1])

    # Front row (3 stout sacks resting on the duckboard)
    draw_burlap_sack(c, 11, 25, w=11, h=14, tone="straw", tie_kind="red", emblem="patch")
    draw_burlap_sack(c, 23, 26, w=12, h=14, tone="cream", tie_kind="blue", emblem="wheat")
    draw_burlap_sack(c, 36, 25, w=11, h=13, tone="kinari", open_flour=True)

    # Wooden flour scoop tucked into the open right sack!
    c.line(38, 13, 41, 10, cha[6])
    c.line(39, 13, 42, 10, wod[1])
    c.px(41, 9, cha[7])

    # Spilled flour & golden wheat grains on pallet corners
    c.px(5, 25, yel[5])
    c.px(6, 24, cha[6])
    c.px(41, 25, wht[6])
    c.px(42, 25, wht[5])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w02-mil-bridge.png — 64x32 (4x2, Class A)
# 개울 위 소박한 원목 판자 다리
# ---------------------------------------------------------------------------
def make_mil_bridge() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wod = R["wood"]
    ced = R["cedar"]
    drk = R["darkwood"]
    flr = R["floorwood"]
    stn = R["stone"]
    flg = R["flagstone"]
    mos = R["moss"]
    cha = R["cha"]
    strw = R["straw"]
    stl = R["steel"]

    def arch(x: int) -> int:
        u = (x - 31.5) / 25.0
        if abs(u) >= 1.0:
            return 0
        return int(round(3.0 * (1.0 - u * u)))

    # 1) Left & Right Stone Bank Abutments (x=1..8 and x=55..62, y=10..28)
    for side_x in (1, 55):
        # Soft contact shadow
        c.hline(side_x, side_x + 7, 28, stn[0])
        # 3/4 Top capstones (y=10..19)
        draw_cobble(c, side_x, 10, 4, 5, top_plane=True, mossy=True)
        draw_cobble(c, side_x + 4, 10, 4, 5, ramp=flg, top_plane=True)
        draw_cobble(c, side_x, 15, 5, 5, ramp=flg, top_plane=True)
        draw_cobble(c, side_x + 4, 15, 4, 5, top_plane=True, mossy=True)
        # Front stone abutment face (y=20..27)
        draw_cobble(c, side_x, 20, 4, 4, top_plane=False)
        draw_cobble(c, side_x + 4, 20, 4, 4, top_plane=False, mossy=True)
        draw_cobble(c, side_x + 1, 24, 6, 4, ramp=flg, top_plane=False)

    # 2) Back Post-and-Rope Handrail (4 posts at x=8, 23, 40, 55)
    back_posts = [8, 23, 40, 55]
    for px0 in back_posts:
        ay = arch(px0 + 1)
        yt = 4 - min(2, ay)
        yb = 12 - ay
        c.rect(px0, yt, px0 + 3, yb, wod[0])
        # Crisp 3/4 sunlit square post cap
        c.hline(px0 + 1, px0 + 2, yt + 1, ced[6])
        c.vline(px0 + 1, yt + 2, yb - 1, ced[4])
        c.vline(px0 + 2, yt + 2, yb - 1, wod[3])

    # Sagging braided hemp rope connecting back posts
    for i in range(len(back_posts) - 1):
        x_a = back_posts[i] + 2
        x_b = back_posts[i + 1] + 1
        for x in range(x_a, x_b + 1):
            t = (x - x_a) / max(1, x_b - x_a)
            sag = math.sin(t * math.pi) * 2.2
            ya = (6 - min(2, arch(back_posts[i] + 1))) * (1.0 - t) + (
                6 - min(2, arch(back_posts[i + 1] + 1))
            ) * t
            ry = int(round(ya + sag))
            c.px(x, ry, cha[6] if x % 2 == 0 else strw[4])
            c.px(x, ry + 1, wod[1])

    # 3) Arched Walkable Timber Plank Deck (x=7..56)
    for x in range(7, 57):
        ay = arch(x)
        yt = 11 - ay
        yb = 21 - ay
        is_gap = ((x - 7) % 4 == 0) and (7 < x < 56)
        plank_idx = (x - 7) // 4
        for y in range(yt, yb + 1):
            if y == yt:
                col = wod[0]
            elif y == yt + 1:
                # North timber curb rail
                col = ced[5] if not is_gap else wod[2]
            elif y == yb:
                # South deck edge brow
                col = ced[6] if not is_gap else wod[1]
            elif is_gap:
                col = drk[1] if y % 3 != 0 else wod[1]
            else:
                # Individual rustic plank variation + subtle center wear sheen
                if plank_idx % 3 == 0:
                    base = ced[5] if 14 - ay <= y <= 18 - ay else ced[4]
                elif plank_idx % 3 == 1:
                    base = flr[4] if 14 - ay <= y <= 18 - ay else flr[3]
                else:
                    base = ced[4] if (x + y) % 4 != 0 else cha[6]
                # Nail dots near top & bottom stringers
                if (x - 7) % 4 == 2 and y in (yt + 2, yb - 1):
                    base = stl[2]
                col = base
            c.px(x, y, col)

    # 4) Front Structural Arch Girder, Plank End-Grain & Knee Braces
    for x in range(7, 57):
        ay = arch(x)
        ye = 22 - ay
        # Plank end-grain & front stringer
        is_gap = ((x - 7) % 4 == 0) and (7 < x < 56)
        c.px(x, ye, wod[1] if is_gap else ced[3])
        c.px(x, ye + 1, wod[0] if is_gap else wod[2])
        # Heavy curved darkwood arch beam below deck
        c.px(x, ye + 2, drk[3] if x < 34 else drk[2])
        c.px(x, ye + 3, drk[1])
        c.px(x, ye + 4, drk[0])

    # Diagonal timber knee-braces against stone abutments
    for kx, dx_dir in ((9, 1), (54, -1)):
        for step in range(6):
            bx = kx + dx_dir * step
            by = 26 - step // 2
            c.px(bx, by, wod[3])
            c.px(bx, by + 1, wod[0])

    # 5) Foreground Post-and-Rope Handrail (4 posts at x=8, 23, 40, 55)
    for i in range(len(back_posts) - 1):
        x_a = back_posts[i] + 2
        x_b = back_posts[i + 1] + 1
        for x in range(x_a, x_b + 1):
            t = (x - x_a) / max(1, x_b - x_a)
            sag = math.sin(t * math.pi) * 2.3
            ya = (16 - arch(back_posts[i] + 1)) * (1.0 - t) + (
                16 - arch(back_posts[i + 1] + 1)
            ) * t
            ry = int(round(ya + sag))
            c.px(x, ry, cha[7] if x % 2 == 0 else strw[5])
            c.px(x, ry + 1, cha[3])
            c.px(x, ry + 2, wod[0])

    for px0 in back_posts:
        ay = arch(px0 + 1)
        yt = 13 - ay
        yb = 24 - ay
        c.rect(px0, yt, px0 + 3, yb, wod[0])
        # Distinct 3/4 sunlit square top cap on every foreground post!
        c.hline(px0 + 1, px0 + 2, yt + 1, ced[6])
        c.px(px0 + 1, yt + 2, cha[7])
        c.px(px0 + 2, yt + 2, ced[5])
        c.vline(px0 + 1, yt + 3, yb - 1, ced[4])
        c.vline(px0 + 2, yt + 3, yb - 1, wod[2])
        # Rope wrap collar on post
        c.hline(px0, px0 + 3, yt + 3, cha[5])
        c.px(px0 + 3, yt + 3, cha[3])

    # Grass tufts hugging both stone abutments
    draw_grass_tuft(c, 3, 27, 0)
    draw_grass_tuft(c, 60, 27, 1)
    draw_wildflower(c, 5, 26, "yellow")

    return c


# ---------------------------------------------------------------------------
# 5. fm-w02-mil-dam.png — 64x32 (4x2, Class A)
# 개울 수위 조절 돌보·목재 보
# ---------------------------------------------------------------------------
def make_mil_dam() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stn = R["stone"]
    flg = R["flagstone"]
    con = R["concrete"]
    mos = R["moss"]
    wod = R["wood"]
    ced = R["cedar"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    cwt = R["coolwhite"]
    wht = R["white"]
    stl = R["steel"]

    # 1) Upper Impounded Millpond Water behind Weir (x=11..52, y=3..11)
    c.hline(12, 51, 3, gls[1])
    for y in range(4, 12):
        for x in range(11, 53):
            wave = (x + y * 3) % 9
            if y == 4:
                col = tel[2] if x % 3 != 0 else gls[2]
            elif wave == 0:
                col = cwt[4]
            elif wave in (1, 2):
                col = gls[5]
            elif wave in (3, 4, 5):
                col = blu[4] if y > 7 else blu[3]
            else:
                col = gls[3]
            c.px(x, y, col)

    # 2) Timber Stop-Log Weir Wall spanning between piers (x=14..49, y=9..24)
    c.rect(14, 10, 49, 24, wod[0])
    # Exposed wet oak stop-logs at left & right spillway shoulders (x=15..18, x=45..48)
    for y in range(10, 24):
        plank_row = (y - 10) // 3
        for x in range(15, 49):
            if (y - 10) % 3 == 0:
                col = wod[1]
            elif y == 11:
                col = ced[5]
            else:
                col = ced[3] if plank_row % 2 == 0 else wod[3]
            c.px(x, y, col)

    # 3) Central Spillway Crest & Foaming Waterfall Sheet (x=18..45, y=9..28)
    # Glossy curved water crest spilling over the notched upper timber board
    c.hline(18, 45, 9, gls[5])
    c.hline(18, 45, 10, cwt[5])
    c.hline(19, 44, 11, wht[6])

    # Vertical falling water sheet with translucent wet-plank glint & bright foam streaks
    for y in range(12, 24):
        for x in range(18, 46):
            streak = (x * 3 + y) % 8
            if x in (18, 45):
                col = gls[3]
            elif (x in (23, 24, 31, 32, 39)) and (y % 3 != 0):
                col = wht[6] if y < 18 else cwt[5]
            elif streak in (0, 1):
                col = cwt[4] if y % 2 == 0 else gls[6]
            elif streak in (2, 3, 4):
                col = gls[5] if y < 19 else blu[5]
            elif streak in (5, 6):
                col = blu[4]
            else:
                col = tel[4]
            c.px(x, y, col)

    # Churning white foam apron & tailwater pool at foot of weir (x=12..51, y=22..29)
    for y in range(23, 30):
        inset = 2 if y == 29 else (1 if y == 28 else 0)
        for x in range(13 + inset, 50 - inset + 1):
            if y == 29 or x in (13 + inset, 50 - inset):
                col = gls[1]
            elif y <= 25:
                # Billowing white water foam
                f = (x * 5 + y * 3) % 7
                if f in (0, 1, 2):
                    col = wht[6]
                elif f in (3, 4):
                    col = cwt[5]
                else:
                    col = gls[6]
            elif y <= 27:
                f = (x + y * 2) % 6
                col = wht[5] if f == 0 else (gls[5] if f in (1, 2) else blu[4])
            else:
                col = tel[3] if (x + y) % 3 != 0 else cwt[4]
            c.px(x, y, col)

    # Extra foam crests at y=22
    for fx in (19, 20, 23, 24, 27, 30, 31, 34, 37, 38, 41, 43):
        c.px(fx, 22, wht[6])

    # 4) Left & Right Fieldstone Weir Wing Buttresses (x=1..15 and x=48..62, y=5..28)
    for px0, is_left in ((1, True), (48, False)):
        c.hline(px0 + 1, px0 + 13, 28, stn[0])
        # 3/4 Flat top capstone deck (y=5..13)
        draw_cobble(c, px0, 5, 7, 5, ramp=con, top_plane=True, mossy=True)
        draw_cobble(c, px0 + 7, 5, 7, 5, top_plane=True, mossy=not is_left)
        draw_cobble(c, px0, 9, 8, 5, top_plane=True, mossy=False)
        draw_cobble(c, px0 + 7, 9, 7, 5, ramp=flg, top_plane=True, mossy=True)
        # Stepped front river-stone masonry (y=14..27)
        draw_cobble(c, px0, 14, 6, 5, top_plane=False, mossy=True)
        draw_cobble(c, px0 + 6, 14, 8, 5, ramp=flg, top_plane=False)
        draw_cobble(c, px0, 19, 8, 4, ramp=flg, top_plane=False)
        draw_cobble(c, px0 + 8, 19, 6, 4, top_plane=False, mossy=True)
        draw_cobble(c, px0 + 1, 23, 6, 5, top_plane=False)
        draw_cobble(c, px0 + 7, 23, 7, 5, top_plane=False)

    # 5) Slotted Timber Sluice Posts & Iron Handwheel Crank on Weir Piers
    # Left pier sluice post + iron crank wheel (x=12..16, y=2..15)
    c.rect(12, 3, 15, 16, wod[0])
    c.hline(13, 14, 3, ced[6])
    c.vline(13, 4, 15, ced[4])
    c.vline(14, 4, 15, wod[2])
    # Small iron adjusting wheel on top of left sluice post
    c.hline(11, 16, 2, stl[2])
    c.hline(12, 15, 1, stl[4])
    c.px(12, 1, stl[6])
    c.px(13, 2, stl[5])

    # Right pier matching timber slot post (x=48..51, y=4..16)
    c.rect(48, 4, 51, 16, wod[0])
    c.hline(49, 50, 4, ced[6])
    c.vline(49, 5, 15, ced[4])
    c.vline(50, 5, 15, wod[2])
    c.px(49, 3, stl[4])

    # Creek bank grass tufts
    draw_grass_tuft(c, 3, 27, 0)
    draw_grass_tuft(c, 60, 27, 2)

    return c


# ---------------------------------------------------------------------------
# 6. fm-w02-mil-stone.png — 16x32 (1x2, Class A)
# 마을 어귀 이끼 낀 이정표 돌기둥
# ---------------------------------------------------------------------------
def make_mil_stone() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    stn = R["stone"]
    con = R["concrete"]
    mos = R["moss"]
    lwn = R["lawn"]
    cha = R["cha"]

    # 1) Ground shadow & back grass blades (y=24..30)
    c.hline(2, 13, 28, stn[0])
    c.hline(3, 12, 29, lwn[0])
    draw_grass_tuft(c, 3, 26, 0)
    draw_grass_tuft(c, 12, 26, 1)

    # 2) Weathered Carved Granite Milepost Pillar (x=3..12, y=4..27)
    # Outer dark granite silhouette with rounded-arch chamfered crown
    for y in range(4, 28):
        inset = 2 if y == 4 else (1 if y in (5, 6) else 0)
        lx = 3 + inset
        rx = 12 - inset
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y in (4, 27):
                col = stn[0]
            elif y <= 9:
                # 3/4 Sloped/domed granite top cap plane catching top-left sun!
                if y == 9:
                    col = con[6] if x <= 9 else stn[4]  # Crisp front brow highlight
                elif x <= 8:
                    col = con[6] if y <= 6 else con[5]
                else:
                    col = stn[4]
            elif x >= 11:
                # Shaded east side plane of granite pillar
                col = stn[2] if y < 18 else stn[1]
            elif x == 4:
                # Sunlit west chamfer
                col = con[5] if y < 20 else stn[4]
            else:
                # Front granite face with subtle weathered lichen speckle
                col = stn[4] if (x * 3 + y) % 5 != 0 else con[3]
                if y >= 24:
                    col = stn[2]
            c.px(x, y, col)

    # 3) Recessed Chiseled Directional Plaque & Carved Arrow (x=5..9, y=12..22)
    c.rect(5, 12, 9, 18, stn[2])
    c.hline(5, 9, 12, stn[1])
    c.vline(5, 12, 18, stn[1])
    c.hline(5, 9, 19, con[5])  # Bottom catch-light on carved recess
    # Warm-ochre / chiseled right-pointing village arrow inside plaque
    c.hline(6, 8, 15, cha[6])
    c.px(8, 14, cha[6])
    c.px(8, 16, cha[5])
    c.px(9, 15, cha[7])
    # Chiseled distance milestone notches below plaque
    c.px(6, 21, stn[1])
    c.px(8, 21, stn[1])
    c.px(6, 22, con[5])
    c.px(8, 22, con[5])

    # 4) Velvety Green Moss Cushion draped on upper-right cap & lower-left base
    for mx, my, mi in (
        (8, 5, 4), (9, 5, 5), (10, 6, 4), (9, 6, 4), (8, 6, 3),
        (10, 7, 3), (11, 7, 2), (10, 8, 3), (11, 8, 2), (9, 7, 2),
        (11, 9, 2), (11, 10, 1),
        (4, 22, 3), (5, 23, 4), (4, 23, 3), (4, 24, 2), (5, 24, 2), (6, 25, 2),
    ):
        c.px(mx, my, mos[mi])

    # 5) Foreground Meadow Grass & Wildflowers tucking the base
    draw_grass_tuft(c, 5, 28, 2)
    draw_grass_tuft(c, 10, 28, 0)
    draw_wildflower(c, 3, 27, "yellow")
    draw_wildflower(c, 12, 27, "pink")

    return c


# ---------------------------------------------------------------------------
# 7. fm-w02-mil-wall.png — 64x32 (4x2, Class A)
# 시골 밭 경계 자연석 돌담 (가로)
# ---------------------------------------------------------------------------
def make_mil_wall() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stn = R["stone"]
    flg = R["flagstone"]
    con = R["concrete"]
    ibu = R["ibushi"]
    mos = R["moss"]

    # 1) Soft bottom-right ground contact shadow (x=2..62, y=27..29)
    c.hline(3, 62, 28, stn[0])
    c.hline(5, 61, 29, stn[0])

    # 2) Dry-Stacked Front Fieldstone Courses (3 staggered courses, y=14..27)
    # Bottom course (y=22..27)
    bot_widths = [6, 7, 5, 7, 6, 6, 7, 5, 6, 5]
    cx = 2
    for idx, bw in enumerate(bot_widths):
        ramp = flg if idx % 3 == 1 else (ibu if idx % 4 == 2 else stn)
        draw_cobble(c, cx, 22, bw, 6, ramp=ramp, top_plane=False, mossy=(idx in (2, 7)))
        cx += bw

    # Middle course (y=18..22, staggered joints)
    mid_widths = [4, 7, 6, 6, 7, 5, 7, 6, 7, 5]
    cx = 2
    for idx, bw in enumerate(mid_widths):
        ramp = stn if idx % 2 == 0 else flg
        draw_cobble(c, cx, 18, bw, 5, ramp=ramp, top_plane=False, mossy=(idx in (1, 5, 8)))
        cx += bw

    # Upper front course right under capstones (y=14..18)
    top_f_widths = [7, 5, 6, 7, 5, 6, 6, 7, 5, 6]
    cx = 2
    for idx, bw in enumerate(top_f_widths):
        ramp = con if idx % 4 == 0 else (flg if idx % 3 == 1 else stn)
        draw_cobble(c, cx, 14, bw, 5, ramp=ramp, top_plane=False)
        cx += bw

    # 3) Broad 3/4 Flat Top Capstone Course (x=2..61, y=7..14 — 8px deep top plane!)
    cap_widths = [6, 5, 6, 6, 5, 7, 5, 6, 5, 5, 4]
    cx = 2
    for idx, cw in enumerate(cap_widths):
        y_off = 1 if idx % 3 == 1 else 0
        ramp = con if idx % 3 == 0 else (stn if idx % 3 == 1 else flg)
        draw_cobble(
            c,
            cx,
            7 + y_off,
            cw,
            8 - y_off,
            ramp=ramp,
            top_plane=True,
            mossy=(idx in (1, 4, 5, 8)),
        )
        cx += cw

    # 4) Lush Moss Cushions & Meadow Wildflowers along Wall Top & Base
    for mx0 in (11, 30, 48):
        c.hline(mx0, mx0 + 3, 8, mos[4])
        c.hline(mx0 - 1, mx0 + 4, 9, mos[3])
        c.hline(mx0, mx0 + 2, 14, mos[2])
        c.px(mx0 + 1, 15, mos[2])

    for gx, var in ((5, 0), (16, 1), (26, 2), (38, 0), (47, 1), (58, 2)):
        draw_grass_tuft(c, gx, 28, var)

    draw_wildflower(c, 12, 8, "yellow")
    draw_wildflower(c, 32, 8, "pink")
    draw_wildflower(c, 49, 8, "white")
    draw_wildflower(c, 18, 27, "yellow")
    draw_wildflower(c, 39, 27, "pink")
    draw_wildflower(c, 56, 27, "white")

    return c


# ---------------------------------------------------------------------------
# 8. fm-w02-mil-wall-v.png — 16x48 (1x3, Class A)
# 시골 밭 경계 자연석 돌담 (세로)
# ---------------------------------------------------------------------------
def make_mil_wall_v() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    stn = R["stone"]
    flg = R["flagstone"]
    con = R["concrete"]
    mos = R["moss"]

    # 1) East-side ground contact shadow (x=12..13, y=4..45)
    c.vline(13, 4, 44, stn[0])
    c.hline(4, 13, 46, stn[0])

    # 2) Shaded Right/East Vertical Masonry Flank (x=10..12, y=3..38)
    for y in range(3, 39):
        c.px(11, y, stn[2] if (y % 5 != 0) else stn[0])
        c.px(12, y, stn[0])

    # 3) South-Facing Front End-Pier Elevation (x=3..12, y=36..45)
    # 3 courses of dry-stacked fieldstones showing full 3/4 wall height at south end
    draw_cobble(c, 3, 41, 5, 5, top_plane=False, mossy=True)
    draw_cobble(c, 8, 41, 5, 5, ramp=flg, top_plane=False)
    draw_cobble(c, 3, 38, 6, 4, ramp=flg, top_plane=False)
    draw_cobble(c, 8, 38, 5, 4, top_plane=False)
    draw_cobble(c, 3, 35, 9, 4, top_plane=False, mossy=True)

    # 4) 3/4 Flat Top Capstone Spine running North-to-South (x=3..11, y=1..36)
    cap_spans = [
        (1, 6, con, False),
        (6, 5, stn, True),
        (11, 6, flg, False),
        (16, 6, con, False),
        (21, 5, stn, True),
        (26, 6, flg, False),
        (31, 6, con, True),
    ]
    for idx, (cy, ch, ramp, has_moss) in enumerate(cap_spans):
        x_jiggle = 2 if (idx % 3 == 1) else 3
        w_cap = 9 if x_jiggle == 3 else 10
        draw_cobble(c, x_jiggle, cy, w_cap, ch, ramp=ramp, top_plane=True, mossy=has_moss)

    # Extra velvety moss cushions & south foot grass/wildflower
    c.px(9, 10, mos[4])
    c.px(10, 10, mos[3])
    c.px(10, 11, mos[2])
    c.px(4, 24, mos[4])
    c.px(5, 24, mos[3])

    draw_grass_tuft(c, 4, 46, 0)
    draw_grass_tuft(c, 11, 46, 1)
    draw_wildflower(c, 11, 45, "yellow")

    return c


# ---------------------------------------------------------------------------
# 9. fm-w02-mil-gate.png — 64x32 (4x2, Class A)
# 목장 흰색 목재 피켓 울타리·대문
# ---------------------------------------------------------------------------
def make_mil_gate() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wht = R["white"]
    cwt = R["coolwhite"]
    con = R["concrete"]
    ink = R["ink"]
    stl = R["steel"]
    wod = R["wood"]

    out_col = con[0]  # Crisp cool-slate outline (#323a45, never pure black!)
    shd_col = wod[0]

    # 1) Ground contact shadow along fence & gate line
    c.hline(3, 23, 28, shd_col)
    c.hline(40, 61, 28, shd_col)
    c.hline(24, 39, 27, shd_col)

    # 2) Horizontal Fence Rails behind Pickets (Left wing x=2..19, Right wing x=44..61)
    for rx0, rx1 in ((2, 19), (44, 61)):
        for ry in (13, 21):
            c.hline(rx0, rx1, ry - 1, out_col)
            c.hline(rx0, rx1, ry, wht[5])      # 3/4 top bevel of rail
            c.hline(rx0, rx1, ry + 1, cwt[3])  # Front shaded rail face
            c.hline(rx0, rx1, ry + 2, out_col)

    # Helper for a pointed 3/4 white wooden picket (4px wide incl outline, 2px white body)
    def draw_picket(px0: int, y_tip: int, y_bot: int) -> None:
        # Pointed spearhead tip showing bright 3/4 top-left bevel
        c.px(px0 + 1, y_tip, out_col)
        c.px(px0 + 2, y_tip, out_col)
        c.px(px0, y_tip + 1, out_col)
        c.px(px0 + 1, y_tip + 1, wht[6])
        c.px(px0 + 2, y_tip + 1, wht[5])
        c.px(px0 + 3, y_tip + 1, out_col)
        for y in range(y_tip + 2, y_bot):
            c.px(px0, y, out_col)
            c.px(px0 + 1, y, wht[6] if y < y_tip + 7 else wht[5])
            c.px(px0 + 2, y, wht[4] if y < y_tip + 10 else cwt[3])
            c.px(px0 + 3, y, out_col)
        c.hline(px0, px0 + 3, y_bot, out_col)
        # Subtle nail dots at rail intersections
        c.px(px0 + 2, 14, cwt[2])
        c.px(px0 + 2, 22, cwt[2])

    # 3) Left & Right Wing White Pickets (with open gaps between pickets)
    for px0 in (2, 7, 11, 15):
        draw_picket(px0, 8, 27)
    for px0 in (45, 49, 53, 58):
        draw_picket(px0, 8, 27)

    # 4) Central Arched Garden Gate (x=24..39, y=5..26)
    # Gate back rails & diagonal Z-brace
    for ry in (12, 21):
        c.hline(24, 39, ry, out_col)
        c.hline(24, 39, ry + 1, wht[5])
        c.hline(24, 39, ry + 2, cwt[3])
        c.hline(24, 39, ry + 3, out_col)
    # Diagonal gate brace visible between slats
    c.line(25, 21, 38, 14, cwt[4])
    c.line(25, 22, 38, 15, cwt[2])

    # 4 Arched Gate Pickets rising to a graceful cottage arch in the center!
    for px0, y_tip in ((24, 8), (28, 5), (32, 5), (36, 8)):
        draw_picket(px0, y_tip, 26)

    # 5) Stout Flanking Square Gateposts with 3/4 Pyramid Finial Caps (x=19..24, x=39..44)
    for gx in (19, 39):
        # Finial cap (y=3..8) — crisp 3/4 horizontal/pyramidal sunlit top plane
        c.hline(gx + 1, gx + 4, 3, out_col)
        c.px(gx, 4, out_col)
        c.hline(gx + 1, gx + 3, 4, wht[6])
        c.px(gx + 4, 4, wht[5])
        c.px(gx + 5, 4, out_col)

        c.px(gx, 5, out_col)
        c.hline(gx + 1, gx + 3, 5, wht[6])
        c.px(gx + 4, 5, cwt[4])
        c.px(gx + 5, 5, out_col)

        c.hline(gx, gx + 5, 6, out_col)
        c.hline(gx + 1, gx + 4, 6, cwt[3])  # Cap collar molding
        c.hline(gx, gx + 5, 7, out_col)

        # Main square post shaft (y=8..27)
        for y in range(8, 28):
            c.px(gx, y, out_col)
            c.px(gx + 1, y, wht[6] if y < 18 else wht[5])
            c.px(gx + 2, y, wht[5])
            c.px(gx + 3, y, wht[4] if y < 20 else cwt[3])
            c.px(gx + 4, y, cwt[2])
            c.px(gx + 5, y, out_col)
        c.hline(gx, gx + 5, 28, ink[1])

    # 6) Wrought-Iron Strap Hinges (left) & Arched Garden Thumb-Latch (right)
    for hy in (13, 22):
        c.vline(24, hy - 1, hy + 1, stl[1])
        c.hline(24, 28, hy, stl[2])
        c.px(25, hy, stl[4])
        c.px(27, hy, stl[4])
        c.px(29, hy, stl[1])

    # Right gate thumb-latch & catch bar (x=36..40, y=15..17)
    c.hline(36, 40, 16, stl[1])
    c.px(37, 15, stl[4])
    c.px(38, 16, stl[3])
    c.px(40, 15, stl[2])
    c.px(40, 17, stl[1])

    # 7) Cozy Cottage Grass & Blossoms hugging Gateposts
    for tx, var in ((4, 0), (19, 1), (44, 2), (59, 0)):
        draw_grass_tuft(c, tx, 28, var)
    draw_wildflower(c, 18, 27, "pink")
    draw_wildflower(c, 45, 27, "yellow")
    draw_wildflower(c, 6, 27, "white")

    return c


# ---------------------------------------------------------------------------
# 10. fm-w02-mil-step-dc.png — 48x32 (3x2, Class C, decal=true)
# 정원 잔디 위 납작 디딤돌 길(바닥)
# ---------------------------------------------------------------------------
def make_mil_step_dc() -> Canvas:
    c = Canvas(3, 2)  # 48x32 — Flat walkable ground decal (no vertical walls!)
    flg = R["flagstone"]
    stn = R["stone"]
    con = R["concrete"]
    lwn = R["lawn"]
    grn = R["green"]
    mos = R["moss"]
    wht = R["white"]
    pnk = R["pink"]
    yel = R["yellow"]

    def draw_clover_patch(cx: float, cy: float, rx: float, ry: float, seed: int) -> None:
        x_min = max(1, int(cx - rx - 1))
        x_max = min(c.w - 2, int(cx + rx + 1))
        y_min = max(1, int(cy - ry - 1))
        y_max = min(c.h - 2, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                d2 = dx * dx + dy * dy
                # Scalloped organic clover edge
                wobble = 0.16 * math.sin(x * 1.3 + y * 0.9 + seed)
                if d2 <= 1.0 + wobble:
                    if d2 > 0.80 + wobble:
                        col = lwn[0] if (x + y) % 2 == 0 else lwn[1]
                    else:
                        k = (x * 5 + y * 3 + seed) % 7
                        if k == 0:
                            col = grn[4]
                        elif k in (1, 2):
                            col = lwn[4]
                        elif k in (3, 4):
                            col = lwn[3]
                        elif k == 5:
                            col = mos[3]
                        else:
                            col = lwn[2]
                    c.px(x, y, col)

    def draw_flat_flagstone(
        cx: float, cy: float, rx: float, ry: float, *, ramp: list[RGBA], seed: int
    ) -> None:
        """Walkable flush garden flagstone with 1px subtle bevel (Class C decal)."""
        x_min = max(1, int(cx - rx - 1))
        x_max = min(c.w - 2, int(cx + rx + 1))
        y_min = max(1, int(cy - ry - 1))
        y_max = min(c.h - 2, int(cy + ry + 1))
        mask: set[tuple[int, int]] = set()
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                poly = 0.12 * math.cos((x - cx) * 0.9 + seed) + 0.10 * math.sin(
                    (y - cy) * 1.1 - seed
                )
                if dx * dx + dy * dy <= 1.0 + poly:
                    mask.add((x, y))

        for (x, y) in mask:
            is_edge = any(
                (nx, ny) not in mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            if is_edge:
                # Flush dark slate rim nestled into clover
                col = ramp[1] if (y <= cy and x <= cx) else ramp[0]
            elif (x - 1, y) not in mask or (x, y - 1) not in mask:
                # 1px top-left catchlight bevel on flat stone face
                col = ramp[min(len(ramp) - 1, 5)]
            elif (x + 1, y) not in mask or (x, y + 1) not in mask:
                col = ramp[3]
            else:
                col = ramp[4] if ((x * 3 + y + seed) % 5 != 0) else ramp[3]
            c.px(x, y, col)

    # 1) Organic framing clover bed meandering along an S-curve (transparent outside!)
    clover_nodes = [
        (9.5, 20.5, 6.8, 5.6, 1),
        (16.5, 16.5, 7.2, 6.2, 2),
        (24.0, 16.0, 7.5, 6.5, 3),
        (31.5, 15.0, 7.2, 6.2, 4),
        (38.5, 13.5, 6.8, 5.6, 5),
    ]
    for cx, cy, rx, ry, sd in clover_nodes:
        draw_clover_patch(cx, cy, rx, ry, sd)

    # 2) Curved Walkable Path of 7 Flat Grey Garden Flagstones + Small Stepping Chips
    stones = [
        (8.5, 20.5, 4.4, 3.2, flg, 1),
        (15.5, 14.5, 4.6, 3.3, stn, 2),
        (18.0, 20.5, 3.6, 2.6, con, 3),
        (24.0, 15.5, 5.0, 3.5, flg, 4),
        (30.5, 19.0, 3.8, 2.7, stn, 5),
        (32.0, 12.5, 4.5, 3.2, con, 6),
        (39.0, 14.0, 4.4, 3.2, flg, 7),
    ]
    for cx, cy, rx, ry, rmp, sd in stones:
        draw_flat_flagstone(cx, cy, rx, ry, ramp=rmp, seed=sd)

    # Small flat pebble chips nestled between flagstones
    for px, py in ((13, 18), (21, 12), (28, 15), (36, 17)):
        c.px(px, py, stn[5])
        c.px(px + 1, py, flg[3])
        c.px(px, py + 1, flg[1])

    # 3) Tiny Clover Leaves & White/Pink Clover Blossoms framing the stones
    for bx, by, is_pink in (
        (5, 18, False), (12, 23, True), (19, 11, False),
        (26, 20, True), (28, 11, False), (36, 10, True), (42, 16, False),
    ):
        if is_pink:
            c.px(bx, by, pnk[5])
            c.px(bx + 1, by, pnk[4])
        else:
            c.px(bx, by, wht[6])
            c.px(bx + 1, by, yel[5])

    return c


# ---------------------------------------------------------------------------
# Batch Registry, Strict Self-Verification & 5x2 4x QA Sheet Builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w02-mil-wheel", 3, 3, "Class A", make_mil_wheel),
    ("fm-w02-mil-hopper", 2, 3, "Class A", make_mil_hopper),
    ("fm-w02-mil-sack", 3, 2, "Class A", make_mil_sack),
    ("fm-w02-mil-bridge", 4, 2, "Class A", make_mil_bridge),
    ("fm-w02-mil-dam", 4, 2, "Class A", make_mil_dam),
    ("fm-w02-mil-stone", 1, 2, "Class A", make_mil_stone),
    ("fm-w02-mil-wall", 4, 2, "Class A", make_mil_wall),
    ("fm-w02-mil-wall-v", 1, 3, "Class A", make_mil_wall_v),
    ("fm-w02-mil-gate", 4, 2, "Class A", make_mil_gate),
    ("fm-w02-mil-step-dc", 3, 2, "Class C (decal)", make_mil_step_dc),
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
    cell_w, cell_h = 300, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM02 Farm Valley Village Shops & Craft - Batch fm02_b06 Mill, Waterwheel, Weir & Stone Bridge (4x QA + 1x | farm-valley.json)",
        fill=(228, 236, 240, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 38, 46, 255),
            outline=(58, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (204 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 54, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 63, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 78, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 78, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(86, 98, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 52, 62, 255),
            outline=(88, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 246, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(154, 168, 184, 255),
        )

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
