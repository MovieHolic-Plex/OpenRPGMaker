#!/usr/bin/env python3
"""1-Pass Carbon Medium generator for Batch c01_b07 (실내 대형 화분·플랜테리어 10종).

Outputs 10 pixel-locked 3/4 top-down sprites into ./pieces/<id>.png and renders
a 4x nearest-neighbor inspection sheet at ./preview_4x.png.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.px: list[list[tuple[int, int, int, int]]] = [
            [CLEAR for _ in range(self.w)] for _ in range(self.h)
        ]

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def clear_px(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = CLEAR

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.01)
                ny = (y - cy) / max(ry, 0.01)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def ground_shadow(self, cx: float, cy: float, rx: float, ry: float) -> None:
        """Crisp 2-tone grounded shadow offset slightly bottom-right (top-left light)."""
        self.ellipse_fill(cx + 0.8, cy + 0.4, rx, ry, R["asphalt"][1])
        self.ellipse_fill(cx + 0.3, cy, rx - 1.0, max(1.0, ry - 0.5), R["ink"][0])

    def save(self, name: str) -> Path:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.px for c in row]
        im.putdata(flat)
        out = PIECES_DIR / f"{name}.png"
        im.save(out)
        return out


def draw_cylinder_pot(
    cv: Canvas,
    cx: float,
    top_y: int,
    bot_y: int,
    top_rx: float,
    bot_rx: float,
    rim_ry: float,
    ramp: list[tuple[int, int, int, int]],
    *,
    soil_mode: str = "soil",
    fluted: bool = False,
    rolled_collar: bool = False,
) -> None:
    """Draw a 3/4 cylindrical/tapered planter with true elliptical top opening."""
    span_y = max(1, bot_y - top_y)
    # Start cylindrical wall 1px below top_y so side tips don't poke above the ellipse curve
    wall_start = top_y + 1
    for y in range(wall_start, bot_y + 1):
        t = (y - top_y) / span_y
        rx = top_rx * (1.0 - t) + bot_rx * t
        x_left = int(round(cx - rx))
        x_right = int(round(cx + rx))
        w = max(1, x_right - x_left)
        for x in range(x_left, x_right + 1):
            u = (x - x_left) / w
            if x == x_left or x == x_right:
                col = ramp[0]
            else:
                if u < 0.18:
                    idx = 3
                elif u < 0.44:
                    idx = 5
                elif u < 0.68:
                    idx = 4
                elif u < 0.86:
                    idx = 2
                else:
                    idx = 1
                if fluted and (x - x_left) % 2 == 1 and 0.15 < u < 0.85:
                    idx = max(1, idx - 1)
                col = ramp[min(idx, len(ramp) - 1)]
            cv.set(x, y, col)

    # Rounded elliptical bottom base curve
    base_ry = max(1.6, rim_ry * 0.72)
    for x in range(int(round(cx - bot_rx)), int(round(cx + bot_rx)) + 1):
        nx = (x - cx) / max(bot_rx, 0.5)
        if nx * nx <= 1.0:
            max_dy = math.sqrt(max(0.0, 1.0 - nx * nx)) * base_ry
            y = bot_y + int(round(max_dy))
            u = (x - (cx - bot_rx)) / max(1.0, 2 * bot_rx)
            for fy in range(bot_y, y):
                if x == int(round(cx - bot_rx)) or x == int(round(cx + bot_rx)):
                    cv.set(x, fy, ramp[0])
                else:
                    idx2 = 4 if u < 0.45 else (3 if u < 0.72 else 1)
                    cv.set(x, fy, ramp[min(idx2, len(ramp) - 1)])
            cv.set(x, y, ramp[0])

    # Optional rolled terracotta collar just under top ellipse
    if rolled_collar:
        col_rx = top_rx + 0.8
        for dy in range(1, 4):
            y = top_y + dy
            xl = int(round(cx - col_rx))
            xr = int(round(cx + col_rx))
            for x in range(xl, xr + 1):
                u = (x - xl) / max(1, xr - xl)
                if x == xl or x == xr:
                    cv.set(x, y, ramp[0])
                elif dy == 3:
                    cv.set(x, y, ramp[1])
                else:
                    idx = 5 if u < 0.5 else (3 if u < 0.8 else 2)
                    cv.set(x, y, ramp[min(idx, len(ramp) - 1)])

    # 3/4 Elliptical rim (crisp full oval ring + inner soil/pebbles)
    outer_rx = top_rx + (0.8 if rolled_collar else 0.25)
    outer_ry = rim_ry
    for y in range(int(math.floor(top_y - outer_ry - 1)), int(math.ceil(top_y + outer_ry + 1))):
        for x in range(int(math.floor(cx - outer_rx - 1)), int(math.ceil(cx + outer_rx + 1))):
            nx = (x - cx) / max(outer_rx, 0.5)
            ny = (y - top_y) / max(outer_ry, 0.5)
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.56:
                    # Crisp rim lip visible all around the 3/4 oval
                    if d2 >= 0.86 and ny < -0.25:
                        cv.set(x, y, ramp[0])
                    elif ny > 0.20:
                        cv.set(x, y, ramp[min(6, len(ramp) - 1)] if nx < 0.30 else ramp[min(4, len(ramp) - 1)])
                    else:
                        cv.set(x, y, ramp[min(4, len(ramp) - 1)] if nx < 0.25 else ramp[min(3, len(ramp) - 1)])
                else:
                    if soil_mode == "pebbles":
                        k = (x * 7 + y * 13) % 5
                        pcol = (
                            R["white"][6]
                            if k == 0
                            else (R["white"][4] if k in (1, 2) else (R["stone"][4] if k == 3 else R["soil"][2]))
                        )
                        cv.set(x, y, pcol)
                    elif soil_mode == "gravel":
                        k = (x * 5 + y * 11) % 4
                        gcol = R["stone"][4] if k == 0 else (R["soil"][2] if k == 1 else R["soil"][1])
                        cv.set(x, y, gcol)
                    elif soil_mode == "lid":
                        cv.set(x, y, ramp[min(5, len(ramp) - 1)] if nx < 0.2 else ramp[min(3, len(ramp) - 1)])
                    else:
                        k = (x * 3 + y * 7) % 4
                        scol = R["soil"][2] if (k == 0 and ny > -0.1) else (R["soil"][1] if k != 3 else R["soil"][0])
                        cv.set(x, y, scol)


def draw_shaped_leaf(
    cv: Canvas,
    cx: float,
    cy: float,
    angle_deg: float,
    length: float,
    half_w: float,
    tones: tuple[
        tuple[int, int, int, int],
        tuple[int, int, int, int],
        tuple[int, int, int, int],
        tuple[int, int, int, int],
    ],
    *,
    fenestrate: bool = False,
    fiddle: bool = False,
    vein_col: tuple[int, int, int, int] | None = None,
) -> None:
    """Sculpt an oriented organic botanical leaf blade (outline, dark, mid, highlight)."""
    out_c, shd_c, mid_c, hi_c = tones
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pad = int(math.ceil(max(length, half_w) + 2))
    icx, icy = int(round(cx)), int(round(cy))
    for y in range(icy - pad, icy + pad + 1):
        for x in range(icx - pad, icx + pad + 1):
            dx = x - cx
            dy = y - cy
            u = (dx * ca + dy * sa) / max(length, 1.0) + 0.45
            v = (-dx * sa + dy * ca) / max(half_w, 0.8)
            if u < 0.0 or u > 1.0:
                continue
            if fiddle:
                if u < 0.35:
                    prof = math.sin(u / 0.35 * (math.pi * 0.5)) * 0.72
                elif u < 0.52:
                    prof = 0.72 - 0.12 * math.sin((u - 0.35) / 0.17 * math.pi)
                else:
                    prof = math.sin((1.0 - (u - 0.52) / 0.48) * (math.pi * 0.5)) * 1.05
            else:
                prof = (math.sin(math.pi * (u ** 0.72))) * (1.08 - 0.22 * u)
            if prof <= 0.05:
                continue
            av = abs(v)
            if av > prof:
                continue

            # Monstera fenestration slits cut cleanly into leaf lobes
            if fenestrate:
                slot = int(round(u * 5.0))
                if slot in (2, 4) and av > prof * 0.40 and abs(u * 5.0 - slot) < 0.21:
                    continue

            edge = av / max(prof, 0.1)
            sun = (-dx * 0.65 - dy * 0.75) / max(length * 0.6, 1.0)
            if edge > 0.83 or u > 0.93:
                col = out_c
            elif vein_col is not None and av < 0.17 and 0.12 < u < 0.84:
                col = vein_col
            elif sun > 0.12 and v < 0.25:
                col = hi_c
            elif sun > -0.22:
                col = mid_c
            else:
                col = shd_c
            cv.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. mo2k-c01-plant-monstera (2x2 = 32x32, Class C)
# ---------------------------------------------------------------------------
def gen_plant_monstera() -> Path:
    cv = Canvas(2, 2)
    cv.ground_shadow(16.0, 29.0, 7.6, 2.2)

    # Continuous terracotta saucer dish under fluted terracotta pot
    cv.ellipse_fill(16.0, 28.6, 5.4, 2.1, R["brick"][0])
    cv.ellipse_fill(16.0, 28.3, 4.7, 1.6, R["brick"][4])
    draw_cylinder_pot(
        cv,
        cx=16.0,
        top_y=21,
        bot_y=27,
        top_rx=5.4,
        bot_rx=4.2,
        rim_ry=2.2,
        ramp=R["brick"],
        soil_mode="soil",
        fluted=True,
    )

    # Arching petioles out of soil
    stems = [
        (15, 21, 6, 12),
        (17, 21, 25, 12),
        (16, 21, 10, 6),
        (16, 21, 21, 6),
        (15, 21, 8, 17),
        (17, 21, 24, 17),
        (16, 20, 16, 8),
    ]
    for x0, y0, x1, y1 in stems:
        cv.line(x0, y0, x1, y1, R["foliage"][1])
        cv.set((x0 + x1) // 2, (y0 + y1) // 2, R["foliage"][3])

    back_tones = (R["foliage"][0], R["foliage"][1], R["foliage"][2], R["foliage"][3])
    draw_shaped_leaf(cv, 6.5, 11.5, -145, 9.8, 4.6, back_tones, fenestrate=True, vein_col=R["foliage"][3])
    draw_shaped_leaf(cv, 25.0, 11.5, -35, 9.8, 4.6, back_tones, fenestrate=True, vein_col=R["foliage"][3])
    draw_shaped_leaf(cv, 16.0, 5.5, -90, 9.2, 4.4, back_tones, fenestrate=True, vein_col=R["foliage"][4])

    mid_tones = (R["foliage"][0], R["foliage"][2], R["foliage"][4], R["foliage"][5])
    draw_shaped_leaf(cv, 8.0, 17.0, 155, 9.0, 4.3, mid_tones, fenestrate=True, vein_col=R["foliage"][5])
    draw_shaped_leaf(cv, 24.0, 17.0, 25, 9.0, 4.3, mid_tones, fenestrate=True, vein_col=R["foliage"][5])
    draw_shaped_leaf(cv, 21.5, 7.5, -52, 9.5, 4.5, mid_tones, fenestrate=True, vein_col=R["foliage"][5])

    sun_tones = (R["foliage"][1], R["foliage"][3], R["foliage"][5], R["foliage"][6])
    draw_shaped_leaf(cv, 10.5, 7.5, -125, 9.8, 4.7, sun_tones, fenestrate=True, vein_col=R["foliage"][6])
    draw_shaped_leaf(cv, 16.0, 14.0, -88, 9.6, 4.8, sun_tones, fenestrate=True, vein_col=R["foliage"][6])

    return cv.save("mo2k-c01-plant-monstera")


# ---------------------------------------------------------------------------
# 2. mo2k-c01-plant-fiddle-fig (2x3 = 32x48, Class C)
# ---------------------------------------------------------------------------
def gen_plant_fiddle_fig() -> Path:
    cv = Canvas(2, 3)
    cv.ground_shadow(16.0, 44.5, 8.0, 2.4)

    # Woven belly seagrass basket (x=9..23, y=34..45)
    top_y, bot_y = 34, 44
    for y in range(top_y, bot_y + 1):
        t = (y - top_y) / (bot_y - top_y)
        rx = 5.6 + math.sin(t * math.pi) * 1.4 - t * 0.5
        xl, xr = int(round(16.0 - rx)), int(round(16.0 + rx))
        for x in range(xl, xr + 1):
            u = (x - xl) / max(1, xr - xl)
            if x == xl or x == xr or y == bot_y:
                cv.set(x, y, R["straw"][0])
            else:
                weave = ((x + (y // 2)) % 2 == 0)
                base = 4 if u < 0.42 else (3 if u < 0.72 else 1)
                if weave and base < 5:
                    base += 1
                if y >= 40:
                    base = max(1, base - 1)
                cv.set(x, y, R["straw"][base])

    for x in range(11, 22):
        cv.set(x, 45, R["straw"][0])
        cv.set(x, 44, R["straw"][2] if x < 17 else R["straw"][1])

    # 3/4 elliptical woven rim + dark potting soil inside
    for y in range(31, 37):
        for x in range(9, 24):
            nx = (x - 16.0) / 6.1
            ny = (y - 33.8) / 2.3
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.60:
                    if d2 >= 0.86 and ny < -0.1:
                        cv.set(x, y, R["straw"][0])
                    else:
                        idx = 5 if (nx < 0.2 and ny > 0) else (4 if nx < 0.3 else 2)
                        cv.set(x, y, R["straw"][idx])
                else:
                    cv.set(x, y, R["soil"][1] if (x + y) % 3 else R["soil"][2])

    # Solidly attached braided loop handles on left & right rim of seagrass basket
    # Left loop handle (x=8..10, y=32..35)
    cv.set(9, 32, R["straw"][4])
    cv.set(8, 33, R["straw"][5])
    cv.set(8, 34, R["straw"][3])
    cv.set(9, 34, R["straw"][1])
    cv.set(9, 35, R["straw"][3])
    # Right loop handle (x=22..24, y=32..35)
    cv.set(22, 32, R["straw"][3])
    cv.set(23, 33, R["straw"][4])
    cv.set(23, 34, R["straw"][2])
    cv.set(22, 34, R["straw"][1])
    cv.set(22, 35, R["straw"][2])

    # Woody trunk & branches rising from basket soil
    for y in range(17, 35):
        cv.set(15, y, R["wood"][4])
        cv.set(16, y, R["wood"][2])
        if y > 28:
            cv.set(14, y, R["wood"][5])
    cv.line(15, 25, 10, 17, R["wood"][3])
    cv.line(16, 23, 21, 15, R["wood"][2])
    cv.line(15, 18, 13, 10, R["wood"][4])

    dark_t = (R["foliage"][0], R["foliage"][1], R["foliage"][2], R["foliage"][3])
    mid_t = (R["foliage"][0], R["foliage"][2], R["foliage"][3], R["foliage"][5])
    sun_t = (R["foliage"][1], R["foliage"][3], R["foliage"][5], R["foliage"][6])

    draw_shaped_leaf(cv, 9.0, 21.0, -160, 8.0, 3.6, dark_t, fiddle=True, vein_col=R["foliage"][4])
    draw_shaped_leaf(cv, 23.0, 21.0, -20, 8.0, 3.6, dark_t, fiddle=True, vein_col=R["foliage"][3])
    draw_shaped_leaf(cv, 8.5, 13.0, -140, 8.2, 3.8, dark_t, fiddle=True, vein_col=R["foliage"][4])
    draw_shaped_leaf(cv, 23.5, 13.0, -40, 8.2, 3.8, dark_t, fiddle=True, vein_col=R["foliage"][3])
    draw_shaped_leaf(cv, 16.0, 6.0, -90, 7.8, 3.6, dark_t, fiddle=True, vein_col=R["foliage"][4])

    draw_shaped_leaf(cv, 21.0, 25.0, 25, 7.6, 3.5, mid_t, fiddle=True, vein_col=R["foliage"][5])
    draw_shaped_leaf(cv, 11.0, 25.0, 155, 7.6, 3.5, mid_t, fiddle=True, vein_col=R["foliage"][5])
    draw_shaped_leaf(cv, 21.0, 16.5, -25, 8.4, 3.8, mid_t, fiddle=True, vein_col=R["foliage"][5])
    draw_shaped_leaf(cv, 19.5, 9.0, -58, 8.0, 3.7, mid_t, fiddle=True, vein_col=R["foliage"][5])

    draw_shaped_leaf(cv, 11.5, 16.5, -150, 8.5, 3.9, sun_t, fiddle=True, vein_col=R["foliage"][6])
    draw_shaped_leaf(cv, 12.5, 9.0, -118, 8.2, 3.8, sun_t, fiddle=True, vein_col=R["foliage"][6])
    draw_shaped_leaf(cv, 16.0, 13.0, -86, 8.0, 3.8, sun_t, fiddle=True, vein_col=R["foliage"][6])
    draw_shaped_leaf(cv, 16.0, 20.5, -92, 7.6, 3.6, sun_t, fiddle=True, vein_col=R["foliage"][6])

    return cv.save("mo2k-c01-plant-fiddle-fig")


# ---------------------------------------------------------------------------
# 3. mo2k-c01-plant-olive-tree (2x3 = 32x48, Class C)
# ---------------------------------------------------------------------------
def gen_plant_olive_tree() -> Path:
    cv = Canvas(2, 3)
    cv.ground_shadow(16.0, 45.0, 7.8, 2.2)

    # Low wooden cross plant stand (back legs + crossbar)
    cv.vline(10, 38, 43, R["wood"][1])
    cv.vline(21, 38, 43, R["wood"][1])
    cv.hline(9, 22, 42, R["wood"][2])
    cv.hline(10, 21, 41, R["wood"][4])

    # Cream stoneware pot sitting inside the stand
    draw_cylinder_pot(
        cv,
        cx=15.5,
        top_y=31,
        bot_y=41,
        top_rx=5.5,
        bot_rx=4.7,
        rim_ry=2.2,
        ramp=R["cream"],
        soil_mode="gravel",
    )

    # Front gripping wooden stand posts
    for lx, c_hi, c_sh in ((9, R["cedar"][5], R["wood"][2]), (22, R["cedar"][3], R["wood"][1])):
        cv.vline(lx, 35, 45, c_hi)
        cv.vline(lx + (1 if lx < 16 else -1), 36, 45, c_sh)
        cv.set(lx, 34, R["cedar"][6])
        cv.set(lx, 46, R["wood"][0])

    # Continuous graceful pale-bark Mediterranean olive trunk (every row y=16..31!)
    for y in range(16, 32):
        # Gentle organic S-curve
        tx = 15 if (y >= 27 or y <= 19) else 16
        cv.set(tx - 1, y, R["stone"][5] if y % 3 != 0 else R["stone"][4])
        cv.set(tx, y, R["stone"][3])
        cv.set(tx + 1, y, R["stone"][1])
    # Woody boughs spreading into the crown
    cv.line(15, 22, 9, 17, R["stone"][3])
    cv.line(15, 21, 9, 16, R["stone"][4])
    cv.line(16, 21, 22, 16, R["stone"][2])
    cv.line(15, 17, 11, 10, R["stone"][4])
    cv.line(15, 17, 20, 10, R["stone"][3])

    # Cohesive sculpted silvery-green olive leaf clusters (3-5px lance leaves, NOT 1px noise!)
    dark_olive = (R["midori"][0], R["midori"][1], R["midori"][2], R["midori"][3])
    mid_olive = (R["midori"][1], R["midori"][2], R["midori"][4], R["midori"][5])
    sun_olive = (R["midori"][1], R["midori"][3], R["midori"][5], R["midori"][6])

    # Back boughs (airy open gaps around center trunk fork!)
    for cx, cy, ang in [
        (7.5, 17.5, -165), (9.5, 15.0, -135),
        (23.5, 17.5, -15), (22.0, 14.5, -45),
        (15.5, 6.5, -90), (19.0, 7.5, -60), (12.0, 7.5, -120),
        (13.5, 18.5, 140), (19.0, 18.5, 40),
    ]:
        draw_shaped_leaf(cv, cx, cy, ang, 5.6, 2.3, dark_olive)

    # Mid silvery-sage boughs
    for cx, cy, ang in [
        (7.0, 14.0, -150), (11.0, 12.0, -130),
        (24.0, 14.0, -30), (20.5, 11.5, -50),
        (16.0, 11.5, -85), (21.0, 17.5, 20), (10.0, 18.5, 160),
        (18.0, 9.0, -65),
    ]:
        draw_shaped_leaf(cv, cx, cy, ang, 5.5, 2.2, mid_olive)

    # Sunlit upper-left & crown silvery-olive leaf clusters
    for cx, cy, ang in [
        (10.5, 9.0, -130), (13.5, 6.5, -105), (8.5, 11.5, -155),
        (13.0, 13.5, -115), (16.5, 8.5, -80), (9.5, 16.0, -170),
        (19.5, 13.5, -40),
    ]:
        draw_shaped_leaf(cv, cx, cy, ang, 5.4, 2.2, sun_olive, vein_col=R["midori"][7])

    # Tiny ripe purple-black & olive-green olives tucked under leaf clusters
    for ox, oy, ocol in [
        (9, 17, R["ink"][1]),
        (20, 16, R["ink"][1]),
        (13, 11, R["moss"][4]),
        (18, 12, R["ink"][1]),
        (11, 15, R["moss"][5]),
    ]:
        cv.set(ox, oy, ocol)
        cv.set(ox, oy + 1, R["ink"][0] if ocol == R["ink"][1] else R["moss"][2])

    return cv.save("mo2k-c01-plant-olive-tree")


# ---------------------------------------------------------------------------
# 4. mo2k-c01-plant-palm-areca (2x3 = 32x48, Class C)
# ---------------------------------------------------------------------------
def gen_plant_palm_areca() -> Path:
    cv = Canvas(2, 3)
    cv.ground_shadow(16.0, 45.0, 7.8, 2.2)

    # Tall matte-white cylindrical planter (crisp full 3/4 oval opening)
    draw_cylinder_pot(
        cv,
        cx=15.5,
        top_y=31,
        bot_y=44,
        top_rx=5.3,
        bot_rx=5.0,
        rim_ry=2.2,
        ramp=R["white"],
        soil_mode="soil",
    )

    # Golden-green clustered bamboo-like Areca palm stems rising from soil
    for sx, top_s, c_stem in [
        (13, 22, R["moss"][4]),
        (14, 20, R["foliage"][5]),
        (15, 19, R["foliage"][4]),
        (16, 20, R["foliage"][3]),
        (17, 22, R["green"][2]),
        (18, 24, R["green"][1]),
    ]:
        cv.vline(sx, top_s, 31, c_stem)
        for ny in range(top_s + 3, 31, 4):
            cv.set(sx, ny, R["straw"][4] if sx <= 15 else R["foliage"][2])

    def draw_palm_frond(
        x0: float,
        y0: float,
        ctrl_x: float,
        ctrl_y: float,
        x1: float,
        y1: float,
        rachis_c: tuple[int, int, int, int],
        pinna_hi: tuple[int, int, int, int],
        pinna_sh: tuple[int, int, int, int],
        droop_dir: int,
    ) -> None:
        steps = 16
        prev = None
        for i in range(steps + 1):
            t = i / steps
            mt = 1.0 - t
            bx = mt * mt * x0 + 2 * mt * t * ctrl_x + t * t * x1
            by = mt * mt * y0 + 2 * mt * t * ctrl_y + t * t * y1
            ix, iy = int(round(bx)), int(round(by))
            cv.set(ix, iy, rachis_c)
            if prev and prev != (ix, iy) and 2 <= i <= steps - 1 and i % 2 == 0:
                plen = int(round(4.2 * math.sin(t * math.pi) + 1.2))
                for p in range(1, plen + 1):
                    cv.set(ix + droop_dir * (p // 2), iy + p, pinna_sh if p == plen else pinna_hi)
                    if p <= max(1, plen - 1):
                        cv.set(ix - droop_dir * ((p + 1) // 3), iy - p, pinna_hi)
            prev = (ix, iy)

    draw_palm_frond(14, 26, 7, 18, 2, 24, R["green"][2], R["green"][2], R["green"][0], -1)
    draw_palm_frond(17, 26, 24, 18, 29, 24, R["green"][2], R["green"][1], R["green"][0], 1)
    draw_palm_frond(15, 22, 15, 9, 18, 4, R["foliage"][3], R["green"][3], R["green"][1], 1)

    draw_palm_frond(14, 24, 6, 12, 1, 16, R["foliage"][4], R["foliage"][4], R["foliage"][2], -1)
    draw_palm_frond(17, 24, 25, 12, 30, 17, R["foliage"][4], R["foliage"][3], R["foliage"][1], 1)
    draw_palm_frond(16, 21, 22, 8, 27, 10, R["foliage"][5], R["foliage"][4], R["foliage"][2], 1)

    draw_palm_frond(14, 21, 9, 7, 4, 9, R["foliage"][6], R["foliage"][6], R["foliage"][4], -1)
    draw_palm_frond(15, 20, 12, 5, 10, 3, R["foliage"][6], R["foliage"][6], R["foliage"][4], -1)
    draw_palm_frond(16, 25, 11, 20, 6, 27, R["foliage"][5], R["foliage"][5], R["foliage"][3], -1)
    draw_palm_frond(16, 25, 21, 20, 25, 27, R["foliage"][5], R["foliage"][4], R["foliage"][2], 1)

    return cv.save("mo2k-c01-plant-palm-areca")


# ---------------------------------------------------------------------------
# 5. mo2k-c01-plant-snake (1x2 = 16x32, Class C)
# ---------------------------------------------------------------------------
def gen_plant_snake() -> Path:
    cv = Canvas(1, 2)
    cv.ground_shadow(8.0, 29.5, 5.8, 1.8)

    # Minimalist concrete pot (x=3..12, y=20..29)
    draw_cylinder_pot(
        cv,
        cx=7.5,
        top_y=20,
        bot_y=28,
        top_rx=4.5,
        bot_rx=4.2,
        rim_ry=1.9,
        ramp=R["concrete"],
        soil_mode="gravel",
    )
    cv.set(5, 24, R["concrete"][3])
    cv.set(9, 26, R["concrete"][1])

    def draw_sword_blade(
        base_x: float,
        tip_x: float,
        tip_y: int,
        base_y: int,
        width: float,
        is_front: bool,
    ) -> None:
        span = max(1, base_y - tip_y)
        for y in range(tip_y, base_y + 1):
            t = (y - tip_y) / span
            # Slight organic S-twist taper to a sharp 1px sword tip
            cx = tip_x * (1.0 - t) + base_x * t
            if y == tip_y:
                cv.set(int(round(cx)), y, R["yellow"][4] if is_front else R["foliage"][4])
                continue
            if y == tip_y + 1:
                ix = int(round(cx))
                cv.set(ix, y, R["yellow"][4] if is_front else R["green"][2])
                cv.set(ix + (1 if tip_x >= base_x else -1), y, R["green"][2] if is_front else R["green"][0])
                continue
            hw = (width * 0.5) * min(1.0, (t - 0.05) * 2.8)
            xl = int(round(cx - hw))
            xr = int(round(cx + hw))
            for x in range(xl, xr + 1):
                if x == xl or x == xr:
                    if is_front:
                        cv.set(x, y, R["yellow"][4] if x == xl else R["yellow"][2])
                    else:
                        cv.set(x, y, R["foliage"][4] if x == xl else R["green"][0])
                else:
                    band = ((y + int(base_x)) // 2) % 2 == 0
                    if is_front:
                        cv.set(x, y, R["foliage"][3] if band else R["green"][0])
                    else:
                        cv.set(x, y, R["green"][2] if band else R["green"][0])

    # Back darker fanning blades at staggered natural heights
    draw_sword_blade(5.0, 2.5, 8, 20, 2.2, is_front=False)
    draw_sword_blade(10.0, 12.5, 9, 20, 2.2, is_front=False)
    draw_sword_blade(8.5, 9.5, 2, 20, 2.4, is_front=False)

    # Front vivid gold-margined variegated sword blades
    draw_sword_blade(5.5, 4.5, 5, 21, 2.8, is_front=True)
    draw_sword_blade(9.5, 10.5, 6, 21, 2.8, is_front=True)
    draw_sword_blade(7.2, 6.8, 3, 21, 2.9, is_front=True)

    return cv.save("mo2k-c01-plant-snake")


# ---------------------------------------------------------------------------
# 6. mo2k-c01-plant-cactus-tall (1x3 = 16x48, Class C)
# ---------------------------------------------------------------------------
def gen_plant_cactus_tall() -> Path:
    cv = Canvas(1, 3)
    cv.ground_shadow(8.0, 45.0, 6.0, 2.0)

    # Warm terracotta clay pot with rolled rim collar & white pebbles
    draw_cylinder_pot(
        cv,
        cx=7.5,
        top_y=34,
        bot_y=44,
        top_rx=4.8,
        bot_rx=3.8,
        rim_ry=2.0,
        ramp=R["brick"],
        soil_mode="pebbles",
        rolled_collar=True,
    )

    # Main tall ribbed columnar cactus stem (x=5..10, y=6..34)
    for y in range(6, 35):
        xs = range(6, 10) if y == 6 else range(5, 11)
        for x in xs:
            if x == 5:
                col = R["green"][1] if y > 7 else R["foliage"][2]
            elif x == 6:
                col = R["foliage"][6] if y < 18 else R["foliage"][5]
            elif x == 7:
                col = R["green"][2]
            elif x == 8:
                col = R["foliage"][4]
            elif x == 9:
                col = R["green"][1]
            else:
                col = R["green"][0]
            cv.set(x, y, col)
        # Spine areole glints right on the cactus ridges (no stray floating dust!)
        if y % 5 == 2 and 9 <= y <= 31:
            cv.set(6, y, R["cream"][6])
            cv.set(8, y + 1, R["cream"][5])

    # Right upward-curving sculptural Saguaro side arm (smooth rounded elbow!)
    for x in range(10, 14):
        cv.set(x, 22, R["foliage"][4])
        cv.set(x, 23, R["green"][2])
        if x < 13:
            cv.set(x, 24, R["green"][0])
    for y in range(13, 24):
        if y == 13:
            cv.set(12, y, R["foliage"][5])
            cv.set(13, y, R["green"][2])
        else:
            cv.set(12, y, R["foliage"][5])
            cv.set(13, y, R["green"][2])
            if y < 23:
                cv.set(14, y, R["green"][0])
        if y in (16, 20):
            cv.set(12, y, R["cream"][5])

    # Left shorter sculptural side arm (smooth rounded elbow!)
    for x in range(2, 6):
        cv.set(x, 26, R["foliage"][5])
        cv.set(x, 27, R["green"][2])
        if x > 2:
            cv.set(x, 28, R["green"][0])
    for y in range(18, 27):
        if y == 18:
            cv.set(2, y, R["foliage"][6])
            cv.set(3, y, R["green"][2])
        else:
            if y < 26:
                cv.set(1, y, R["green"][1])
            cv.set(2, y, R["foliage"][6])
            cv.set(3, y, R["green"][3])
            cv.set(4, y, R["green"][0])
        if y in (21, 24):
            cv.set(2, y, R["cream"][6])

    # Coral-pink desert cactus bloom on crown
    cv.set(7, 4, R["pink"][5])
    cv.set(8, 4, R["pink"][4])
    cv.set(6, 5, R["pink"][4])
    cv.set(7, 5, R["yellow"][5])
    cv.set(8, 5, R["pink"][3])
    cv.set(9, 5, R["pink"][2])

    return cv.save("mo2k-c01-plant-cactus-tall")


# ---------------------------------------------------------------------------
# 7. mo2k-c01-plant-stand-3tier (2x2 = 32x32, Class C)
# ---------------------------------------------------------------------------
def gen_plant_stand_3tier() -> Path:
    cv = Canvas(2, 2)
    cv.ground_shadow(16.0, 29.2, 12.5, 2.2)

    def draw_wood_shelf(x0: int, x1: int, y_top: int, leg_bot: int) -> None:
        cv.vline(x0 + 1, y_top + 3, leg_bot - 2, R["wood"][1])
        cv.vline(x1 - 1, y_top + 3, leg_bot - 2, R["wood"][1])
        cv.hline(x0 + 1, x1 - 1, leg_bot - 4, R["wood"][2])
        cv.vline(x0, y_top + 3, leg_bot, R["cedar"][4])
        cv.vline(x1, y_top + 3, leg_bot, R["cedar"][3])
        cv.set(x0, leg_bot, R["wood"][0])
        cv.set(x1, leg_bot, R["wood"][0])
        cv.rect(x0, y_top, x1, y_top + 2, R["cedar"][5])
        cv.hline(x0, x1, y_top, R["cedar"][2])
        cv.hline(x0, x1, y_top + 2, R["cedar"][6])
        cv.hline(x0, x1, y_top + 3, R["wood"][2])

    draw_wood_shelf(3, 13, 13, 29)
    draw_wood_shelf(19, 28, 16, 29)
    cv.hline(11, 21, 25, R["wood"][3])
    draw_wood_shelf(10, 21, 21, 30)

    # Tier 1 (Left High): White ceramic pot + cascading trailing Pothos
    draw_cylinder_pot(
        cv, cx=8.0, top_y=8, bot_y=13, top_rx=3.2, bot_rx=2.6, rim_ry=1.3, ramp=R["white"], soil_mode="soil"
    )
    pothos_leaves = [
        (6, 6, 5), (8, 5, 6), (10, 6, 4), (7, 7, 5), (9, 7, 3), (11, 8, 4),
        (4, 9, 5), (3, 12, 6), (4, 15, 4), (2, 18, 5), (3, 21, 4), (2, 24, 3),
        (6, 11, 6), (5, 14, 5), (6, 17, 4), (5, 20, 3),
    ]
    cv.line(5, 8, 2, 24, R["foliage"][2])
    cv.line(6, 9, 5, 20, R["foliage"][2])
    for lx, ly, lidx in pothos_leaves:
        cv.set(lx, ly, R["foliage"][lidx])
        cv.set(lx + 1, ly, R["foliage"][max(2, lidx - 1)])
        cv.set(lx, ly + 1, R["foliage"][max(1, lidx - 2)])

    # Tier 2 (Right Mid): Terracotta pot + sculptural blue-green Echeveria rosette
    draw_cylinder_pot(
        cv, cx=23.5, top_y=12, bot_y=16, top_rx=3.0, bot_rx=2.3, rim_ry=1.2, ramp=R["brick"], soil_mode="soil"
    )
    rosette = [
        (23, 8, R["teal"][5]), (24, 8, R["teal"][4]),
        (21, 9, R["teal"][5]), (22, 9, R["teal"][5]), (23, 9, R["teal"][3]), (24, 9, R["teal"][4]), (25, 9, R["teal"][2]),
        (21, 10, R["teal"][4]), (22, 10, R["teal"][5]), (23, 10, R["white"][6]), (24, 10, R["teal"][4]), (26, 10, R["teal"][1]),
        (22, 11, R["teal"][3]), (23, 11, R["teal"][4]), (24, 11, R["teal"][2]), (25, 11, R["teal"][1]),
    ]
    for rx, ry, rcol in rosette:
        cv.set(rx, ry, rcol)

    # Tier 3 (Front Center): Powder-blue ceramic watering can (pure blue lid + fill opening, no soil!)
    draw_cylinder_pot(
        cv, cx=16.0, top_y=17, bot_y=21, top_rx=2.4, bot_rx=2.5, rim_ry=1.2, ramp=R["tile"], soil_mode="lid"
    )
    cv.set(16, 17, R["tile"][0])
    cv.set(17, 17, R["tile"][1])
    cv.set(15, 17, R["tile"][6])
    # Diagonal spout + brass rose sprinkler head
    cv.line(14, 20, 11, 17, R["tile"][5])
    cv.line(14, 21, 12, 18, R["tile"][2])
    cv.set(11, 16, R["yellow"][4])
    cv.set(10, 16, R["yellow"][5])
    # Curved loop handle on right
    cv.set(19, 17, R["tile"][5])
    cv.set(20, 18, R["tile"][4])
    cv.set(20, 19, R["tile"][3])
    cv.set(19, 20, R["tile"][2])

    return cv.save("mo2k-c01-plant-stand-3tier")


# ---------------------------------------------------------------------------
# 8. mo2k-c01-plant-terrarium (1x2 = 16x32, Class C)
# ---------------------------------------------------------------------------
def gen_plant_terrarium() -> Path:
    cv = Canvas(1, 2)
    cv.ground_shadow(8.0, 29.5, 6.2, 1.8)

    # Rich walnut cylindrical pedestal stand with short feet
    cv.vline(3, 28, 30, R["darkwood"][1])
    cv.vline(12, 28, 30, R["darkwood"][0])
    cv.vline(4, 28, 30, R["wood"][3])
    draw_cylinder_pot(
        cv,
        cx=7.5,
        top_y=22,
        bot_y=27,
        top_rx=5.5,
        bot_rx=5.3,
        rim_ry=2.0,
        ramp=R["wood"],
        soil_mode="soil",
    )

    def dome_bounds(y: int) -> tuple[int, int]:
        if y == 3:
            return (7, 8)
        if y == 4:
            return (6, 9)
        if y == 5:
            return (5, 10)
        if y == 6:
            return (4, 11)
        if y in (7, 8):
            return (3, 12)
        return (2, 13)

    # Tinted glass interior
    for y in range(4, 23):
        xl, xr = dome_bounds(y)
        for x in range(xl + 1, xr):
            cv.set(x, y, R["glass"][3] if x < 8 else R["glass"][2])

    # Substrate layer inside bottom of glass dome (dark soil + mini white pebbles)
    for y in range(19, 23):
        for x in range(3, 13):
            if y == 21 and (x % 2 == 0):
                cv.set(x, y, R["white"][5])
            elif y >= 20:
                cv.set(x, y, R["soil"][1] if x > 8 else R["soil"][2])
            else:
                cv.set(x, y, R["soil"][3] if x < 7 else R["soil"][1])

    # Pillowy lush moss mounds
    moss_pts = [
        (4, 18, 4), (5, 17, 5), (6, 17, 4), (5, 18, 3), (4, 19, 2), (6, 18, 3),
        (9, 18, 4), (10, 17, 4), (11, 18, 3), (10, 19, 2), (12, 19, 1),
        (7, 18, 5), (8, 18, 4), (7, 19, 3), (8, 19, 2),
    ]
    for mx, my, mi in moss_pts:
        cv.set(mx, my, R["moss"][mi])

    # Miniature feathery fern fronds inside dome
    cv.line(7, 17, 5, 10, R["foliage"][5])
    for fy, fx in ((15, 4), (13, 4), (11, 4), (14, 7), (12, 6)):
        cv.set(fx, fy, R["foliage"][6] if fx <= 5 else R["foliage"][4])
    cv.line(8, 17, 10, 11, R["green"][3])
    for fy, fx in ((15, 11), (13, 11), (12, 9), (14, 9)):
        cv.set(fx, fy, R["green"][4] if fx == 9 else R["green"][2])
    cv.line(7, 16, 8, 8, R["foliage"][5])
    cv.set(7, 9, R["foliage"][6])
    cv.set(9, 10, R["foliage"][4])

    # Tiny red-cap terrarium mushroom accent
    cv.set(9, 17, R["cream"][5])
    cv.set(9, 16, R["red"][4])
    cv.set(10, 16, R["red"][3])
    cv.set(9, 15, R["white"][6])

    # Geometric brass Wardian dome frame + front walnut cradle rim + glass sheen
    for y in range(3, 22):
        xl, xr = dome_bounds(y)
        cv.set(xl, y, R["straw"][3] if y <= 9 else R["straw"][2])
        cv.set(xr, y, R["straw"][0])
    cv.line(7, 4, 5, 9, R["straw"][3])
    cv.line(8, 4, 10, 9, R["straw"][2])
    cv.hline(3, 12, 9, R["straw"][2])
    cv.vline(5, 10, 21, R["straw"][3])
    cv.vline(10, 10, 21, R["straw"][1])
    # Front 3/4 elliptical brass & walnut rim overlapping bottom of glass at y=22..23
    cv.hline(4, 11, 22, R["straw"][3])
    cv.hline(5, 10, 23, R["wood"][5])
    cv.set(7, 2, R["yellow"][4])
    cv.set(8, 2, R["yellow"][3])
    # Crisp glass reflection highlights
    cv.line(4, 11, 4, 14, R["white"][6])
    cv.set(6, 6, R["white"][6])
    cv.set(6, 7, R["glass"][6])

    return cv.save("mo2k-c01-plant-terrarium")


# ---------------------------------------------------------------------------
# 9. mo2k-c01-vase-pampas (1x2 = 16x32, Class C)
# ---------------------------------------------------------------------------
def gen_vase_pampas() -> Path:
    cv = Canvas(1, 2)
    cv.ground_shadow(8.0, 29.5, 5.5, 1.8)

    # Tall matte-cream ceramic amphora floor vase (y=17..29)
    vase_profile = [
        (17, 2.4),
        (18, 2.4),
        (19, 3.1),
        (20, 3.9),
        (21, 4.4),
        (22, 4.6),
        (23, 4.6),
        (24, 4.5),
        (25, 4.3),
        (26, 4.0),
        (27, 3.7),
        (28, 3.4),
        (29, 3.0),
    ]
    for y, rx in vase_profile:
        xl = int(round(7.5 - rx))
        xr = int(round(7.5 + rx))
        for x in range(xl, xr + 1):
            u = (x - xl) / max(1, xr - xl)
            if x == xl or x == xr or y == 29:
                cv.set(x, y, R["cream"][0])
            else:
                idx = 6 if u < 0.35 else (5 if u < 0.62 else (3 if u < 0.82 else 2))
                if y in (21, 24, 27) and idx > 2:
                    idx -= 1
                cv.set(x, y, R["cream"][idx])

    # Slender reed stems emerging from vase mouth (y=10..17) BEFORE front lip
    cv.line(7, 16, 3, 8, R["straw"][2])
    cv.line(8, 16, 12, 8, R["straw"][2])
    cv.line(7, 16, 5, 6, R["straw"][3])
    cv.line(8, 16, 10, 6, R["straw"][2])
    cv.vline(7, 7, 16, R["straw"][4])

    # 3/4 elliptical ceramic mouth overlapping stems cleanly at y=16..18
    for x in range(5, 11):
        cv.set(x, 16, R["cream"][4] if x < 9 else R["cream"][2])
        if x in (5, 10):
            cv.set(x, 17, R["cream"][0])
        elif 6 <= x <= 9:
            # Stems tucked inside dark mouth opening
            if cv.get(x, 17) == CLEAR:
                cv.set(x, 17, R["kinari"][0])
        cv.set(x, 18, R["cream"][6] if x < 8 else R["cream"][4])

    def draw_feather_plume(
        bx: float,
        by: int,
        tx: float,
        ty: int,
        ramp: list[tuple[int, int, int, int]],
        hi_idx: int,
        mid_idx: int,
        sh_idx: int,
    ) -> None:
        """Distinct arching feathery pampas plume with serrated wispy edges."""
        span = max(3, by - ty)
        for i in range(span + 1):
            t = i / span  # 0 at plume base -> 1 at plume tip
            y = by - i
            x_center = bx * (1.0 - t) + tx * t
            # Narrow feathery base & tip, fluffy 3px middle
            half_w = math.sin(t * math.pi) * 1.45 + 0.25
            xl = int(round(x_center - half_w))
            xr = int(round(x_center + half_w))
            for x in range(xl, xr + 1):
                # Wispy feather notches on outer edges
                if (x == xl or x == xr) and (xr - xl >= 2) and ((y + x) % 2 == 1):
                    continue
                if x < x_center - 0.15:
                    cv.set(x, y, ramp[hi_idx])
                elif x <= x_center + 0.35:
                    cv.set(x, y, ramp[mid_idx])
                else:
                    cv.set(x, y, ramp[sh_idx])

    # 5 clearly separated fanning feathery plumes!
    # Outer left & outer right oat/blush-beige plumes
    draw_feather_plume(5.0, 12, 1.5, 5, R["straw"], 5, 4, 2)
    draw_feather_plume(10.0, 12, 13.5, 5, R["kinari"], 4, 3, 1)
    # Upper-left & upper-right warm blush/cream plumes
    draw_feather_plume(6.0, 10, 4.0, 2, R["kinari"], 5, 4, 2)
    draw_feather_plume(9.0, 10, 11.0, 2, R["cream"], 5, 4, 2)
    # Tall luminous center cream plume
    draw_feather_plume(7.5, 11, 7.5, 1, R["cream"], 6, 5, 3)

    return cv.save("mo2k-c01-vase-pampas")


# ---------------------------------------------------------------------------
# 10. mo2k-c01-aquarium-living (3x2 = 48x32, Class A STRICT!)
# ---------------------------------------------------------------------------
def gen_aquarium_living() -> Path:
    cv = Canvas(3, 2)

    # Grounded rectangular drop shadow at bottom-right
    cv.rect(3, 30, 46, 31, R["asphalt"][1])
    cv.rect(3, 29, 45, 30, R["ink"][0])

    # Strictly vertical left/right bounds: x=2..45 across entire height y=2..29
    X0, X1 = 2, 45

    # --- 1. Class A Top Hood: 5px deep rectangular top plane (y=2..6) + 1px front lip + 1px shadow ---
    cv.rect(X0, 2, X1, 6, R["kuro"][3])
    cv.hline(X0, X1, 2, R["kuro"][1])
    cv.vline(X0, 2, 7, R["kuro"][0])
    cv.vline(X1, 2, 7, R["kuro"][0])
    cv.hline(X0 + 1, X1 - 1, 3, R["kuro"][4])
    # Recessed full-spectrum LED light strip on hood top
    cv.rect(8, 3, 39, 5, R["kuro"][1])
    cv.hline(9, 38, 4, R["glass"][6])
    cv.hline(14, 33, 4, R["white"][6])
    # 1px crisp front hood edge (y=6) + 1px overhang shadow (y=7)
    cv.hline(X0 + 1, X1 - 1, 6, R["kuro"][5])
    cv.hline(X0 + 1, X1 - 1, 7, R["kuro"][0])

    # --- 2. Glowing Cyan-Lit Freshwater Planted Glass Tank (y=8..18, x=2..45) ---
    for y in range(8, 19):
        cv.set(X0, y, R["glass"][1])
        cv.set(X0 + 1, y, R["glass"][5])
        cv.set(X1 - 1, y, R["glass"][4])
        cv.set(X1, y, R["glass"][0])
        for x in range(X0 + 2, X1 - 1):
            if y == 8:
                col = R["glass"][6] if (x % 5 in (0, 1)) else R["glass"][5]
            elif y <= 11:
                col = R["glass"][5] if (10 <= x <= 37) else R["glass"][4]
            elif y <= 15:
                col = R["teal"][3] if (9 <= x <= 38) else R["glass"][3]
            else:
                col = R["glass"][2]
            cv.set(x, y, col)

    # Aquasoil substrate & foreground Monte Carlo green carpet (y=16..18)
    for x in range(X0 + 2, X1 - 1):
        cv.set(x, 18, R["soil"][0])
        cv.set(x, 17, R["soil"][1] if x % 3 else R["soil"][2])
    for cx_c in (7, 8, 9, 10, 21, 22, 23, 24, 25, 34, 35, 36, 37):
        cv.set(cx_c, 17, R["foliage"][5])
        if cx_c % 2 == 0:
            cv.set(cx_c, 16, R["foliage"][6])
    # Seiryu aquascape stones
    for rx, ry, rc in [
        (13, 16, R["stone"][4]), (14, 16, R["stone"][3]), (15, 17, R["stone"][2]),
        (29, 16, R["stone"][4]), (30, 16, R["stone"][2]), (30, 15, R["stone"][5]),
    ]:
        cv.set(rx, ry, rc)

    # Left Vallisneria / Amazon Sword cluster
    for bx, top_b, bc in [
        (5, 10, R["green"][3]), (6, 9, R["foliage"][5]), (7, 11, R["foliage"][6]),
        (8, 9, R["green"][4]), (9, 11, R["green"][2]), (11, 12, R["foliage"][4]),
    ]:
        cv.vline(bx, top_b, 16, bc)
        cv.set(bx + (1 if bx % 2 == 0 else 0), top_b, R["foliage"][6])

    # Red Ludwigia stem accent
    for rx, rtop in ((31, 11), (32, 9), (33, 10), (34, 12)):
        for ry in range(rtop, 17):
            cv.set(rx, ry, R["red"][4] if (ry + rx) % 2 == 0 else R["red"][2])
        cv.set(rx, rtop, R["pink"][4])

    # Right feathery green aquatic stems
    for bx, top_b in ((39, 10), (40, 9), (41, 10), (42, 12)):
        cv.vline(bx, top_b, 16, R["green"][4] if bx <= 40 else R["green"][2])
        for fy in range(top_b + 1, 16, 2):
            cv.set(bx - 1, fy, R["foliage"][6])

    # Sculpted branching Spiderwood / Driftwood centerpiece
    cv.line(15, 17, 21, 13, R["wood"][3])
    cv.line(16, 17, 22, 13, R["wood"][2])
    cv.line(21, 13, 27, 10, R["cedar"][4])
    cv.line(19, 14, 16, 10, R["cedar"][3])
    cv.line(23, 12, 26, 14, R["wood"][3])
    for mx, my in ((19, 13), (20, 12), (23, 11), (24, 11)):
        cv.set(mx, my, R["foliage"][5])

    # CO2 bubble stream near right glass
    for by in (15, 13, 10):
        cv.set(37, by, R["white"][6])

    # School of 5 glowing Neon Tetras (vivid electric-blue head/stripe + bright red rear stripe)
    tetras = [
        (13, 11, 1),
        (18, 10, 1),
        (25, 13, -1),
        (28, 11, -1),
        (35, 13, -1),
    ]
    for fx, fy, fdir in tetras:
        cv.set(fx + fdir, fy, R["white"][6])
        cv.set(fx, fy, R["blue"][4])
        cv.set(fx - fdir, fy, R["red"][4])

    # Subtle diagonal front-glass reflection sheen
    cv.line(5, 9, 7, 11, R["white"][6])

    # --- 3. Lower Modern Dark-Oak Aquarium Cabinet (y=19..29, strictly vertical X0..X1) ---
    cv.hline(X0, X1, 19, R["wood"][4])
    cv.set(X0, 19, R["darkwood"][0])
    cv.set(X1, 19, R["darkwood"][0])
    cv.hline(X0, X1, 20, R["darkwood"][1])

    cv.rect(X0, 21, X1, 28, R["darkwood"][3])
    cv.vline(X0, 19, 29, R["darkwood"][0])
    cv.vline(X1, 19, 29, R["darkwood"][0])
    cv.rect(X0 + 1, 28, X1 - 1, 29, R["darkwood"][1])
    cv.hline(X0, X1, 29, R["darkwood"][0])

    # 3 flush modern dark-oak doors with clean horizontal wood grain streaks (zero noisy speckles)
    doors = [(3, 15), (17, 30), (32, 44)]
    cv.vline(16, 21, 27, R["darkwood"][0])
    cv.vline(31, 21, 27, R["darkwood"][0])
    for di, (dx0, dx1) in enumerate(doors):
        base = 4 if di == 0 else 3
        for y in range(21, 28):
            for x in range(dx0, dx1 + 1):
                if y == 21:
                    col = R["darkwood"][min(5, base + 1)]
                elif y == 27:
                    col = R["darkwood"][1]
                elif x == dx0:
                    col = R["darkwood"][min(5, base + 1)]
                elif x == dx1:
                    col = R["darkwood"][2]
                else:
                    col = R["darkwood"][base]
                cv.set(x, y, col)
        # Subtle 3px horizontal wood-grain highlight bands
        cv.hline(dx0 + 2, dx0 + 5, 24, R["darkwood"][min(5, base + 1)])
        cv.hline(dx1 - 5, dx1 - 2, 26, R["darkwood"][2])
        # Brushed-steel minimal pull handles
        hx = dx1 - 3 if di == 0 else (dx0 + 2 if di == 2 else (dx0 + dx1) // 2 - 1)
        cv.hline(hx, hx + 2, 22, R["steel"][5])
        cv.set(hx + 2, 22, R["steel"][3])

    return cv.save("mo2k-c01-aquarium-living")


def build_preview_4x(paths: list[Path]) -> Path:
    """Render crisp 4x nearest-neighbor visual QA sheet at ./preview_4x.png."""
    cols = 5
    rows = 2
    cell_w, cell_h = 224, 240
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (30, 34, 44, 255))
    draw = ImageDraw.Draw(sheet)
    for idx, p in enumerate(paths):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 24, x0 + cell_w - 8, y0 + cell_h - 8
        for cy in range(sy0, sy1, 12):
            for cx in range(sx0, sx1, 12):
                chk = (52, 58, 72, 255) if ((cx // 12 + cy // 12) % 2 == 0) else (44, 49, 62, 255)
                draw.rectangle([cx, cy, min(cx + 11, sx1), min(cy + 11, sy1)], fill=chk)
        draw.rectangle([sx0, sy0, sx1, sy1], outline=(82, 92, 112, 255))
        im = Image.open(p).convert("RGBA")
        label = f"{idx + 1}. {p.stem.replace('mo2k-c01-', '')} ({im.width}x{im.height})"
        draw.text((x0 + 8, y0 + 6), label, fill=(235, 240, 248, 255))
        up = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - up.width) // 2
        py = sy0 + ((sy1 - sy0) - up.height) // 2
        sheet.alpha_composite(up, (px, py))
    out = HERE / "preview_4x.png"
    sheet.save(out)
    return out


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    builders = [
        gen_plant_monstera,
        gen_plant_fiddle_fig,
        gen_plant_olive_tree,
        gen_plant_palm_areca,
        gen_plant_snake,
        gen_plant_cactus_tall,
        gen_plant_stand_3tier,
        gen_plant_terrarium,
        gen_vase_pampas,
        gen_aquarium_living,
    ]
    written = [fn() for fn in builders]
    sheet = build_preview_4x(written)
    print(f"Generated {len(written)} pieces -> {PIECES_DIR}")
    print(f"Rendered 4x preview -> {sheet}")


if __name__ == "__main__":
    main()
