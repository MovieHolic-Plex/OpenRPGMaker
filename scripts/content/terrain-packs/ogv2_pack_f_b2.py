#!/usr/bin/env python3
"""Pack F Batch 2 — 7 Apocalypse Debris, Fire & Street Hazard Props (`object-gen-v2` Carbon Medium remake).

Generates & verifies:
  1. burn-barrel      (16x32, 1x2)
  2. rubble-pile-sm   (32x16, 2x1)
  3. rubble-pile-lg   (32x32, 2x2)
  4. toppled-barrier  (32x16, 2x1)
  5. biohazard-sign   (16x32, 1x2)
  6. bent-streetlamp  (16x48, 1x3)
  7. rebar-debris     (32x16, 2x1)

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, black=0`).
Writes a 4x QA contact sheet to `tiledata/modern-city/global2000/terrain_packs/pack_f_props/_qa_b2_4x.png`.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_ROOT = ROOT / "tiledata" / "modern-city" / "global2000" / "terrain_packs" / "pack_f_props"
QA_SHEET_PATH = OUT_ROOT / "_qa_b2_4x.png"

Color = tuple[int, int, int, int]


def _load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = _load_ramps()


def c(ramp: str, idx: int) -> Color:
    lst = R[ramp]
    return lst[max(0, min(len(lst) - 1, idx))]


def px(arr: np.ndarray, x: int, y: int, col: Color) -> None:
    h, w, _ = arr.shape
    if 0 <= x < w and 0 <= y < h:
        arr[y, x] = col


def px_if_empty(arr: np.ndarray, x: int, y: int, col: Color) -> None:
    h, w, _ = arr.shape
    if 0 <= x < w and 0 <= y < h and arr[y, x, 3] == 0:
        arr[y, x] = col


def hspan(arr: np.ndarray, y: int, x0: int, x1: int, col: Color) -> None:
    for x in range(x0, x1 + 1):
        px(arr, x, y, col)


def vspan(arr: np.ndarray, x: int, y0: int, y1: int, col: Color) -> None:
    for y in range(y0, y1 + 1):
        px(arr, x, y, col)


def line_px(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        px(arr, x, y, col)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def ellipse_shadow(
    arr: np.ndarray,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    core: Color | None = None,
    rim: Color | None = None,
) -> None:
    """Grounded opaque 2-tone cast shadow (only paints on empty or shadow pixels)."""
    c_core = core or c("kuro", 0)
    c_rim = rim or c("asphalt", 0)
    h, w, _ = arr.shape
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            d = ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2
            if d <= 0.62:
                arr[y, x] = c_core
            elif d <= 1.0:
                if tuple(arr[y, x]) != c_core:
                    arr[y, x] = c_rim


def point_in_poly(x: float, y: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside


def fill_poly_shaded(
    arr: np.ndarray,
    poly: list[tuple[float, float]],
    shader: Callable[[int, int], Color],
) -> None:
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    h, w, _ = arr.shape
    for y in range(max(0, int(math.floor(min(ys)))), min(h, int(math.ceil(max(ys))) + 1)):
        for x in range(max(0, int(math.floor(min(xs)))), min(w, int(math.ceil(max(xs))) + 1)):
            if point_in_poly(x + 0.5, y + 0.5, poly):
                arr[y, x] = shader(x, y)


def hash_noise(x: int, y: int, seed: int = 17) -> int:
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (n & 0x7FFFFFFF) % 100


def draw_rebar_rod(
    arr: np.ndarray,
    pts: list[tuple[int, int]],
    bright: Color,
    mid: Color,
    dark: Color,
) -> None:
    """Draw a bent rusting rebar rod with top-left glint and underside shadow."""
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            t = s / steps
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            px(arr, x, y + 1, dark)
            px(arr, x, y, bright if (x + y) % 3 == 0 else mid)


def draw_slab_34(
    arr: np.ndarray,
    top_poly: list[tuple[float, float]],
    thick: int,
    ramp: str,
    seed: int,
    *,
    top_base: int = 4,
    front_base: int = 2,
) -> None:
    """Sculpt an irregular 3/4 fractured masonry/asphalt slab with top face, front thickness & outline."""
    xs = [p[0] for p in top_poly]
    ys = [p[1] for p in top_poly]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    h, w, _ = arr.shape

    top_mask = np.zeros((h, w), dtype=bool)
    for y in range(max(0, int(min_y) - 1), min(h, int(max_y) + 2)):
        for x in range(max(0, int(min_x) - 1), min(w, int(max_x) + 2)):
            if point_in_poly(x + 0.5, y + 0.5, top_poly):
                top_mask[y, x] = True

    # Extrude vertical front/side thickness downward
    side_mask = np.zeros((h, w), dtype=bool)
    for y in range(h):
        for x in range(w):
            if top_mask[y, x]:
                for dy in range(1, thick + 1):
                    if y + dy < h and not top_mask[y + dy, x]:
                        side_mask[y + dy, x] = True

    union = top_mask | side_mask

    # Paint side thickness first (darker toward right and bottom)
    cx_mid = 0.5 * (min_x + max_x)
    for y in range(h):
        for x in range(w):
            if side_mask[y, x]:
                n = hash_noise(x, y, seed + 5)
                idx = front_base
                if x > cx_mid + 1:
                    idx -= 1
                if n < 22:
                    idx -= 1
                elif n > 82:
                    idx += 1
                # Bottom edge of side gets deep shadow outline
                if y + 1 >= h or not union[y + 1, x]:
                    arr[y, x] = c(ramp, 0)
                elif x + 1 >= w or not union[y, x + 1]:
                    arr[y, x] = c(ramp, 0)
                elif x - 1 < 0 or not union[y, x - 1]:
                    arr[y, x] = c(ramp, max(0, front_base - 1))
                else:
                    arr[y, x] = c(ramp, max(1, idx))

    # Paint top 3/4 surface with top-left light gradient & aggregate speckle
    span = max(1.0, (max_x - min_x) + (max_y - min_y))
    for y in range(h):
        for x in range(w):
            if top_mask[y, x]:
                light = 1.0 - (((x - min_x) * 0.55 + (y - min_y) * 0.85) / span)
                n = hash_noise(x, y, seed)
                idx = top_base
                if light > 0.68:
                    idx += 1
                elif light < 0.30:
                    idx -= 1
                if n < 16:
                    idx -= 1
                elif n > 86:
                    idx += 1

                # Crisp top-left outer rim & front lip bevel
                on_top_edge = y - 1 < 0 or not union[y - 1, x]
                on_left_edge = x - 1 < 0 or not union[y, x - 1]
                on_right_edge = x + 1 >= w or not union[y, x + 1]
                on_front_lip = y + 1 < h and side_mask[y + 1, x]

                if on_top_edge or on_left_edge:
                    arr[y, x] = c(ramp, max(1, top_base - 2))
                elif on_right_edge:
                    arr[y, x] = c(ramp, max(0, front_base - 1))
                elif on_front_lip:
                    arr[y, x] = c(ramp, min(len(R[ramp]) - 1, top_base + 2 if x <= cx_mid else top_base + 1))
                else:
                    arr[y, x] = c(ramp, max(1, min(len(R[ramp]) - 1, idx)))


# ─────────────────────────────────────────────────────────────────────────────
# 1. burn-barrel (16x32, 1x2)
# ─────────────────────────────────────────────────────────────────────────────
def make_burn_barrel() -> np.ndarray:
    arr = np.zeros((32, 16, 4), dtype=np.uint8)

    # Grounded bottom-right cast shadow
    ellipse_shadow(arr, cx=9.2, cy=28.8, rx=6.0, ry=2.3)

    # Cylindrical drum body: x=2..13, y=12..29 with curved bottom & 3/4 top ellipse
    for y in range(13, 30):
        # Taper/curve bottom row
        x_lo, x_hi = 2, 13
        if y == 29:
            x_lo, x_hi = 4, 11
        elif y == 28:
            x_lo, x_hi = 3, 12

        is_rib_hi = y in (18, 23)
        is_rib_sh = y in (19, 24)
        is_bottom_rim = y == 29 or (y == 28 and x_lo == 3)

        for x in range(x_lo, x_hi + 1):
            # Outline edges
            if x == x_lo:
                px(arr, x, y, c("cha", 1) if y < 26 else c("kuro", 0))
                continue
            if x == x_hi or y == 29 or (y == 28 and x in (3, 12)):
                px(arr, x, y, c("kuro", 0))
                continue

            # Cylindrical horizontal normal (-1 left .. +1 right), light at -0.45
            nx = (x - 7.5) / 5.5
            n = hash_noise(x, y, 31)

            # Mix weathered steel and heat-oxidized rust zones
            rusty = (y >= 20 and (n < 58 or x in (6, 7, 10))) or (y in (15, 16) and x in (8, 9))
            if nx < -0.55:
                col = c("cha", 3) if rusty else c("steel", 2)
            elif nx < -0.15:
                col = c("cha", 5) if rusty else c("steel", 4)
            elif nx < 0.25:
                col = c("cha", 4) if rusty else c("steel", 3)
            elif nx < 0.62:
                col = c("cha", 2) if rusty else c("steel", 2)
            else:
                col = c("cha", 1) if rusty else c("steel", 1)

            # Rolling ribs wrap elliptically (dip +1px in center x=5..10)
            rib_y = y - (1 if 5 <= x <= 10 else 0)
            if rib_y in (17, 22):
                if nx < 0.2:
                    col = c("cha", 5) if rusty else c("steel", 5)
                else:
                    col = c("cha", 3) if rusty else c("steel", 3)
            elif rib_y in (18, 23):
                col = c("cha", 1) if rusty else c("kuro", 1)

            # Subtle scorch / soot mottling near top
            if y <= 16 and n < 35:
                col = c("kuro", 1) if nx > 0 else c("kuro", 2)

            px(arr, x, y, col)

    # Rolled 3/4 elliptical top opening (x=2..13, y=11..15)
    # Back outer rim (y=11, x=4..11; y=12, x=3..12)
    for x in range(4, 12):
        px(arr, x, 11, c("steel", 3) if x < 9 else c("steel", 2))
    px(arr, 3, 12, c("steel", 4))
    px(arr, 2, 13, c("steel", 4))
    px(arr, 12, 12, c("steel", 2))
    px(arr, 13, 13, c("kuro", 1))

    # Interior dark charred rim & glowing ember bed (y=12..14, x=4..11)
    for x in range(4, 12):
        px(arr, x, 12, c("darkwood", 1) if x < 8 else c("ink", 0))
        px(arr, x, 13, c("red", 2) if x in (4, 11) else c("orange", 3))
        px(arr, x, 14, c("orange", 4) if 5 <= x <= 9 else c("red", 3))
    px(arr, 3, 13, c("darkwood", 1))
    px(arr, 12, 13, c("ink", 0))

    # Front rolled steel lip (y=14..15) catching bright fire + top-left light
    px(arr, 3, 14, c("steel", 4))
    px(arr, 4, 15, c("steel", 5))
    px(arr, 5, 15, c("orange", 5))  # warm firelight bounce on rim
    px(arr, 6, 15, c("steel", 5))
    px(arr, 7, 15, c("orange", 4))
    px(arr, 8, 15, c("steel", 4))
    px(arr, 9, 15, c("steel", 4))
    px(arr, 10, 15, c("steel", 3))
    px(arr, 11, 15, c("steel", 2))
    px(arr, 12, 14, c("steel", 2))

    # Punched glowing ventilation holes & rising soot streaks + rust drips
    vent_holes = [(4, 17, c("yellow", 4)), (7, 17, c("orange", 5)), (10, 17, c("orange", 3)),
                  (5, 21, c("orange", 4)), (9, 21, c("red", 3)), (11, 20, c("red", 2))]
    for hx, hy, glow in vent_holes:
        px(arr, hx, hy, glow)
        px(arr, hx, hy - 1, c("kuro", 0))  # soot streak above hole
        if hy + 1 < 28:
            px(arr, hx, hy + 1, c("brick", 1))  # rust lip under hole

    # Layered flickering flames rising from y=13 up to y=3 (NO dark outline around fire!)
    # Outer dark-red / crimson flame aura & tips
    red_pts = [
        (4, 11), (3, 10), (4, 9), (5, 7), (6, 5), (7, 3),
        (8, 4), (9, 6), (10, 5), (11, 7), (11, 9), (12, 10), (11, 11),
        (5, 4), (10, 4), (8, 2),
    ]
    for fx, fy in red_pts:
        px(arr, fx, fy, c("red", 3) if fy > 5 else c("red", 2))
    px(arr, 4, 7, c("red", 4))
    px(arr, 11, 8, c("red", 4))
    px(arr, 7, 4, c("red", 4))
    px(arr, 10, 6, c("red", 4))

    # Mid orange dancing tongues
    orange_pts = [
        (4, 12), (4, 10), (5, 11), (5, 9), (5, 8), (6, 7), (6, 6), (7, 5),
        (8, 6), (8, 5), (9, 7), (9, 8), (10, 8), (10, 9), (10, 10), (11, 12),
        (9, 11), (6, 8),
    ]
    for fx, fy in orange_pts:
        px(arr, fx, fy, c("orange", 4) if fy >= 8 else c("orange", 3))
    px(arr, 5, 10, c("orange", 5))
    px(arr, 8, 7, c("orange", 5))
    px(arr, 9, 9, c("orange", 5))

    # Bright incandescent yellow-white core nestled inside drum mouth
    yellow_core = [
        (5, 13), (6, 13), (7, 13), (8, 13), (9, 13), (10, 13),
        (5, 12), (6, 12), (7, 12), (8, 12), (9, 12), (10, 12),
        (6, 11), (7, 11), (8, 11), (9, 11),
        (6, 10), (7, 10), (8, 10),
        (7, 9), (8, 9), (7, 8),
    ]
    for fx, fy in yellow_core:
        px(arr, fx, fy, c("yellow", 4) if fy <= 10 else c("yellow", 5))
    for fx, fy in [(6, 13), (7, 13), (8, 13), (7, 12), (8, 12), (7, 11)]:
        px(arr, fx, fy, c("cream", 6))

    # Floating ember sparks & delicate curling smoke wisps drifting up-right
    px(arr, 4, 5, c("orange", 4))
    px(arr, 11, 4, c("orange", 4))
    px(arr, 6, 2, c("red", 3))
    smoke_pts = [
        (9, 2, c("ibushi", 2)),
        (10, 1, c("ibushi", 3)),
        (11, 1, c("ibushi", 2)),
        (12, 0, c("ibushi", 3)),
        (7, 1, c("ibushi", 2)),
        (8, 0, c("ibushi", 3)),
    ]
    for sx, sy, scol in smoke_pts:
        px(arr, sx, sy, scol)

    return arr


# ─────────────────────────────────────────────────────────────────────────────
# 2. rubble-pile-sm (32x16, 2x1)
# ─────────────────────────────────────────────────────────────────────────────
def make_rubble_pile_sm() -> np.ndarray:
    arr = np.zeros((16, 32, 4), dtype=np.uint8)

    # Organic multi-lobe grounded cast shadow
    ellipse_shadow(arr, cx=11.5, cy=12.5, rx=9.5, ry=2.6)
    ellipse_shadow(arr, cx=21.5, cy=12.8, rx=8.0, ry=2.4)

    # Back-right rusty rebar poking diagonally up-right BEFORE front slabs overlap
    draw_rebar_rod(arr, [(20, 7), (26, 3), (29, 3)], c("steel", 4), c("cha", 4), c("cha", 1))
    # Back-left bent rebar rod poking out
    draw_rebar_rod(arr, [(8, 7), (3, 4), (2, 6)], c("cha", 5), c("cha", 3), c("cha", 1))

    # Back-center concrete slab fragment
    draw_slab_34(
        arr,
        [(10, 2), (19, 2), (21, 5), (16, 7), (9, 6)],
        thick=3,
        ramp="pavement",
        seed=11,
        top_base=4,
        front_base=2,
    )

    # Main left tilted jagged concrete slab
    draw_slab_34(
        arr,
        [(4, 5), (13, 4), (16, 8), (12, 10), (5, 9)],
        thick=3,
        ramp="concrete",
        seed=23,
        top_base=5,
        front_base=2,
    )
    # Hairline fracture crack across left slab top
    line_px(arr, 8, 5, 11, 8, c("concrete", 2))
    px(arr, 9, 6, c("concrete", 1))

    # Deep crevasse shadow pocket between left and right slabs
    for cx, cy in [(14, 9), (15, 9), (15, 10), (16, 10), (14, 10), (16, 9)]:
        px(arr, cx, cy, c("ink", 0))

    # Right overlapping fractured concrete block
    draw_slab_34(
        arr,
        [(16, 5), (25, 5), (27, 8), (22, 11), (16, 9)],
        thick=3,
        ramp="concrete",
        seed=47,
        top_base=4,
        front_base=2,
    )
    line_px(arr, 20, 6, 22, 9, c("concrete", 2))

    # Red terracotta brick chunks wedged into foreground left, center & right
    def draw_brick_chunk(bx: int, by: int, bw: int, flip: bool = False) -> None:
        # 3/4 small brick with top face, front face, dark outline & mortar fleck
        for dx in range(bw):
            px(arr, bx + dx, by, c("brick", 5 if dx < bw - 1 else 4))
            px(arr, bx + dx, by + 1, c("brick", 4 if not flip else 3))
            px(arr, bx + dx, by + 2, c("brick", 2 if dx < bw - 1 else 1))
            px(arr, bx + dx, by + 3, c("brick", 0))
        px(arr, bx - 1, by + 1, c("brick", 1))
        px(arr, bx - 1, by + 2, c("brick", 0))
        px(arr, bx + bw, by + 1, c("brick", 0))
        px(arr, bx + bw, by + 2, c("brick", 0))
        px(arr, bx + 1, by, c("kinari", 3))  # mortar remnant

    draw_brick_chunk(4, 10, 4)
    draw_brick_chunk(12, 11, 4, flip=True)
    draw_brick_chunk(23, 10, 4)

    # Short foreground rebar stub emerging from crack
    draw_rebar_rod(arr, [(15, 9), (18, 12)], c("steel", 4), c("cha", 4), c("kuro", 0))

    # Scattered mortar dust & small 2px pebbles around perimeter
    pebbles = [
        (2, 11, "concrete", 4), (3, 12, "concrete", 2),
        (9, 13, "pavement", 4), (10, 13, "pavement", 1),
        (19, 13, "concrete", 5), (20, 13, "concrete", 2),
        (28, 11, "pavement", 4), (29, 11, "pavement", 1),
        (27, 7, "brick", 4), (28, 7, "brick", 1),
    ]
    for x, y, rmp, idx in pebbles:
        px(arr, x, y, c(rmp, idx))

    return arr


# ─────────────────────────────────────────────────────────────────────────────
# 3. rubble-pile-lg (32x32, 2x2)
# ─────────────────────────────────────────────────────────────────────────────
def make_rubble_pile_lg() -> np.ndarray:
    arr = np.zeros((32, 32, 4), dtype=np.uint8)

    # Broad multi-lobed grounded cast shadow at base
    ellipse_shadow(arr, cx=16.5, cy=27.2, rx=13.8, ry=3.6)
    ellipse_shadow(arr, cx=23.0, cy=25.5, rx=7.5, ry=4.0)

    # Protruding rusted steel I-beam girder jutting diagonally up-right (x=18..30, y=2..13)
    # Draw I-beam: bright top flange, dark recessed web, lit lower flange lip
    for step in range(13):
        bx = 17 + step
        by = 13 - (step * 9) // 12
        # Top flange (3px wide)
        px(arr, bx - 1, by - 2, c("cha", 2))
        px(arr, bx, by - 2, c("steel", 5) if step % 3 != 0 else c("cha", 5))
        px(arr, bx + 1, by - 2, c("cha", 4))
        # Recessed dark web
        px(arr, bx, by - 1, c("cha", 1))
        px(arr, bx + 1, by - 1, c("kuro", 1))
        px(arr, bx + 1, by, c("cha", 0))
        # Bottom flange rim
        px(arr, bx + 2, by, c("cha", 3) if step < 9 else c("steel", 3))
        px(arr, bx + 2, by + 1, c("kuro", 0))
    # Cross-section I-profile at cut end (top-right tip around x=29, y=4)
    for ox, oy, col in [
        (28, 3, c("steel", 5)), (29, 3, c("steel", 4)), (30, 3, c("cha", 3)),
        (29, 4, c("steel", 3)), (29, 5, c("cha", 2)),
        (28, 6, c("cha", 4)), (29, 6, c("steel", 3)), (30, 6, c("kuro", 0)),
    ]:
        px(arr, ox, oy, col)

    # Upper-left broken red-brick masonry wall corner (x=5..18, y=3..14)
    draw_slab_34(
        arr,
        [(6, 3), (16, 2), (19, 6), (14, 9), (5, 7)],
        thick=6,
        ramp="brick",
        seed=61,
        top_base=4,
        front_base=3,
    )
    # Exposed staggered mortar courses on brick wall front face (y=8..13, x=6..18)
    for row_idx, my in enumerate((8, 10, 12)):
        for mx in range(6, 18):
            if tuple(arr[my, mx]) != (0, 0, 0, 0):
                if my == 8 or my == 10 or my == 12:
                    if (mx + row_idx * 2) % 4 == 0:
                        px(arr, mx, my - 1, c("kinari", 3))
                    if mx % 2 == 0:
                        px(arr, mx, my, c("kinari", 2) if mx < 13 else c("stone", 2))
    # Pale mortar plaster remnant patch on top of brick corner
    for px_x, px_y in [(8, 4), (9, 4), (10, 4), (11, 5), (9, 5), (12, 4)]:
        px(arr, px_x, px_y, c("kinari", 4))

    # Left twisted rebar rods jutting out from mid-upper masonry
    draw_rebar_rod(arr, [(7, 11), (3, 9), (1, 11)], c("steel", 4), c("cha", 4), c("cha", 1))
    draw_rebar_rod(arr, [(8, 13), (2, 14), (2, 16)], c("cha", 5), c("cha", 3), c("kuro", 0))

    # Heavy fractured concrete floor slab (mid-tier center-left, x=4..19, y=12..21)
    draw_slab_34(
        arr,
        [(4, 13), (14, 11), (19, 15), (15, 19), (5, 18)],
        thick=4,
        ramp="concrete",
        seed=73,
        top_base=5,
        front_base=2,
    )
    line_px(arr, 9, 13, 13, 17, c("concrete", 2))
    line_px(arr, 13, 14, 16, 15, c("concrete", 1))

    # Mid-right tilted concrete lintel slab overlapping below the I-beam (x=15..28, y=10..21)
    draw_slab_34(
        arr,
        [(16, 10), (26, 11), (28, 15), (22, 18), (15, 15)],
        thick=4,
        ramp="pavement",
        seed=89,
        top_base=5,
        front_base=2,
    )
    line_px(arr, 20, 12, 24, 15, c("pavement", 2))

    # Deep dark crevasse shadow pockets between upper & lower tiers
    crevasse = [
        (14, 18), (15, 18), (16, 18), (17, 18), (15, 19), (16, 19), (17, 19),
        (18, 16), (18, 17), (14, 10), (15, 10), (16, 9), (17, 9),
    ]
    for cx, cy in crevasse:
        px(arr, cx, cy, c("ink", 0))

    # Lower-left tumbled masonry block (x=3..14, y=20..27)
    draw_slab_34(
        arr,
        [(3, 21), (11, 20), (14, 23), (10, 25), (3, 24)],
        thick=3,
        ramp="stone",
        seed=101,
        top_base=5,
        front_base=2,
    )

    # Lower-center fractured concrete chunk (x=11..22, y=21..29)
    draw_slab_34(
        arr,
        [(12, 21), (20, 20), (22, 24), (17, 27), (11, 25)],
        thick=3,
        ramp="concrete",
        seed=113,
        top_base=4,
        front_base=1,
    )

    # Lower-right collapsed brick & slab cluster + bent rebar
    draw_rebar_rod(arr, [(22, 19), (28, 18), (30, 20)], c("steel", 4), c("cha", 4), c("kuro", 0))
    draw_slab_34(
        arr,
        [(20, 19), (27, 19), (29, 23), (24, 25), (19, 23)],
        thick=3,
        ramp="concrete",
        seed=127,
        top_base=4,
        front_base=2,
    )

    # Tumbled individual red bricks across mid & foreground
    bricks = [(7, 18, 4), (15, 25, 4), (23, 24, 4), (5, 25, 3), (19, 16, 3)]
    for bx, by, bw in bricks:
        for dx in range(bw):
            px(arr, bx + dx, by, c("brick", 5 if dx < bw - 1 else 4))
            px(arr, bx + dx, by + 1, c("brick", 3))
            px(arr, bx + dx, by + 2, c("brick", 1))
            px(arr, bx + dx, by + 3, c("kuro", 0))
        px(arr, bx - 1, by + 1, c("brick", 1))
        px(arr, bx + bw, by + 1, c("kuro", 0))

    # Cracked blue-gray ceramic tile shards & scattered pebbles along apron
    shards = [
        (10, 27, "tile", 5), (11, 27, "tile", 3), (11, 28, "tile", 1),
        (21, 27, "concrete", 5), (22, 27, "concrete", 3), (22, 28, "kuro", 0),
        (27, 25, "brick", 4), (28, 25, "brick", 2),
        (2, 25, "concrete", 4), (2, 26, "concrete", 1),
    ]
    for sx, sy, rmp, idx in shards:
        px(arr, sx, sy, c(rmp, idx))

    return arr


# ─────────────────────────────────────────────────────────────────────────────
# 4. toppled-barrier (32x16, 2x1)
# ─────────────────────────────────────────────────────────────────────────────
def make_toppled_barrier() -> np.ndarray:
    arr = np.zeros((16, 32, 4), dtype=np.uint8)

    # Grounded cast shadow slightly tilted downward to the right
    for x in range(3, 31):
        y_sh = 13 + (1 if x >= 16 else 0)
        px(arr, x, y_sh, c("kuro", 0))
        if y_sh + 1 < 16:
            px(arr, x, y_sh + 1, c("asphalt", 0))
    for y in range(7, 14):
        px(arr, 29, y, c("asphalt", 0))
        if y >= 9:
            px(arr, 30, y, c("asphalt", 0))

    # Jersey barrier tilted +1px from left to right for weathered toppled feel:
    # Left trapezoidal end-face visible at x=2..6, main body spanning x=5..28
    for x in range(5, 29):
        tilt = 1 if x >= 17 else 0
        # Chipped notch in upper crest around x=19..22 and broken right corner x=26..28
        in_notch = 19 <= x <= 22
        in_right_break = x >= 26

        y_top = 2 + tilt + (1 if in_notch else 0) + (2 if x == 28 else (1 if x == 27 else 0))
        y_lip = 4 + tilt + (1 if in_notch else 0)
        y_flare = 9 + tilt
        y_bot = 12 + tilt

        # Upper outline
        px(arr, x, y_top - 1, c("concrete", 1) if x < 24 else c("concrete", 0))

        # 3/4 Top crest plane (y_top .. y_lip)
        for y in range(y_top, y_lip + 1):
            n = hash_noise(x, y, 151)
            if in_notch:
                # Chipped gouge exposing darker inner aggregate
                px(arr, x, y, c("concrete", 2) if y == y_top else c("concrete", 3))
            elif y == y_lip:
                # Crisp bright front bevel edge of top crest
                px(arr, x, y, c("concrete", 6) if x < 22 else c("concrete", 5))
            else:
                px(arr, x, y, c("concrete", 5) if n > 30 else c("concrete", 4))

        # Sloped upper front wall (y_lip+1 .. y_flare-1) with hazard chevron band!
        for y in range(y_lip + 1, y_flare):
            n = hash_noise(x, y, 163)
            # Painted yellow/dark diagonal chevron banner across x=7..25, y=(y_lip+1)..(y_flare-1)
            if 7 <= x <= 25 and not (in_notch and y == y_lip + 1):
                stripe = ((x + y) // 2) % 2 == 0
                scuffed = (n < 18) or (x in (14, 21) and y == y_flare - 1)
                if scuffed:
                    col = c("concrete", 3)
                elif stripe:
                    col = c("yellow", 4) if y == y_lip + 1 else (c("yellow", 3) if x < 20 else c("orange", 3))
                else:
                    col = c("kuro", 2) if y == y_lip + 1 else c("kuro", 1)
            else:
                col = c("concrete", 3) if x < 24 else c("concrete", 2)
            px(arr, x, y, col)

        # Flared Jersey skirt step bevel at y_flare (catches upward sky bounce!)
        if not (x == 28 and y_flare < y_top):
            px(arr, x, y_flare, c("concrete", 5) if x < 21 else c("concrete", 4))

        # Lower vertical foot skirt (y_flare+1 .. y_bot)
        for y in range(y_flare + 1, y_bot + 1):
            is_slot = (9 <= x <= 13 or 20 <= x <= 24) and y >= y_bot - 1
            if is_slot:
                px(arr, x, y, c("kuro", 0) if y == y_bot - 1 else c("asphalt", 0))
            elif y == y_bot:
                px(arr, x, y, c("concrete", 0))
            else:
                px(arr, x, y, c("concrete", 2) if x < 22 else c("concrete", 1))

    # Sculpted 3/4 trapezoidal left end-cap (x=2..5) widening from narrow top to wide flared base
    left_profile = [
        (4, 2, "concrete", 2), (4, 3, "concrete", 4), (4, 4, "concrete", 4),
        (3, 4, "concrete", 2), (3, 5, "concrete", 3), (4, 5, "concrete", 3),
        (3, 6, "concrete", 3), (4, 6, "concrete", 4),
        (3, 7, "concrete", 3), (4, 7, "concrete", 3),
        (2, 8, "concrete", 1), (3, 8, "concrete", 3), (4, 8, "concrete", 3),
        (2, 9, "concrete", 2), (3, 9, "concrete", 4), (4, 9, "concrete", 4),
        (1, 10, "concrete", 1), (2, 10, "concrete", 3), (3, 10, "concrete", 3), (4, 10, "concrete", 2),
        (1, 11, "concrete", 1), (2, 11, "concrete", 2), (3, 11, "concrete", 2), (4, 11, "concrete", 2),
        (2, 12, "concrete", 0), (3, 12, "concrete", 0), (4, 12, "concrete", 0),
    ]
    for lx, ly, rmp, idx in left_profile:
        px(arr, lx, ly, c(rmp, idx))

    # Steel lifting eye loops on top crest (x=8, x=24)
    for lx, ly in [(8, 1), (9, 1), (24, 2)]:
        px(arr, lx, ly, c("steel", 4) if lx == 8 else c("steel", 2))

    # Exposed rusted steel rebar inside chipped center notch & broken right corner!
    draw_rebar_rod(arr, [(19, 3), (22, 3)], c("steel", 4), c("cha", 4), c("cha", 1))
    draw_rebar_rod(arr, [(26, 4), (29, 3)], c("cha", 5), c("cha", 3), c("cha", 1))
    px(arr, 28, 6, c("cha", 3))
    px(arr, 29, 6, c("cha", 4))

    # Broken concrete rubble chunks spilled at bottom-right corner
    chunks = [
        (26, 12, "concrete", 5), (27, 12, "concrete", 4), (28, 12, "concrete", 2),
        (26, 13, "concrete", 2), (27, 13, "concrete", 1), (28, 13, "kuro", 0),
        (29, 11, "concrete", 4), (30, 11, "concrete", 2), (30, 12, "kuro", 0),
        (16, 13, "concrete", 4), (17, 13, "concrete", 2),
    ]
    for cx, cy, rmp, idx in chunks:
        px(arr, cx, cy, c(rmp, idx))

    return arr


# ─────────────────────────────────────────────────────────────────────────────
# 5. biohazard-sign (16x32, 1x2)
# ─────────────────────────────────────────────────────────────────────────────
def make_biohazard_sign() -> np.ndarray:
    arr = np.zeros((32, 16, 4), dtype=np.uint8)

    # Grounded cast shadow extending bottom-right from concrete plinth
    ellipse_shadow(arr, cx=9.8, cy=28.8, rx=5.2, ry=2.0)

    # Bolted octagonal concrete base plinth (x=3..12, y=24..29)
    # 3/4 Top plane (y=24..26)
    hspan(arr, 24, 4, 11, c("concrete", 2))
    hspan(arr, 25, 3, 12, c("concrete", 5))
    px(arr, 3, 25, c("concrete", 2))
    px(arr, 12, 25, c("concrete", 1))
    px(arr, 4, 25, c("concrete", 6))
    px(arr, 5, 25, c("concrete", 6))
    hspan(arr, 26, 3, 12, c("concrete", 6))
    px(arr, 3, 26, c("concrete", 2))
    px(arr, 11, 26, c("concrete", 4))
    px(arr, 12, 26, c("concrete", 1))
    # Rusted anchor bolts & collar flange on plinth top
    px(arr, 5, 25, c("cha", 3))
    px(arr, 10, 25, c("cha", 2))
    hspan(arr, 25, 6, 9, c("steel", 3))
    px(arr, 6, 25, c("steel", 5))
    # Plinth vertical front skirt (y=27..29) with chipped right corner
    for x in range(3, 13):
        if x == 3:
            px(arr, x, 27, c("concrete", 1))
            px(arr, x, 28, c("concrete", 0))
        elif x == 12:
            px(arr, x, 27, c("concrete", 0))
        else:
            px(arr, x, 27, c("concrete", 3) if x < 8 else c("concrete", 2))
            px(arr, x, 28, c("concrete", 2) if x < 8 else c("concrete", 1))
            px(arr, x, 29, c("kuro", 0))

    # Galvanized steel tubular post (x=6..9, y=15..25) with cylindrical lighting & rust drips
    for y in range(15, 25):
        px(arr, 6, y, c("steel", 2) if y % 4 != 0 else c("cha", 2))
        px(arr, 7, y, c("steel", 5) if y > 17 else c("steel", 3))
        px(arr, 8, y, c("steel", 3) if y % 3 != 0 else c("cha", 3))
        px(arr, 9, y, c("kuro", 1))
    # Cast shadow right under the diamond sign onto top of post
    hspan(arr, 15, 6, 9, c("kuro", 0))
    px(arr, 7, 16, c("steel", 2))

    # Slightly crooked yellow diamond quarantine warning sign!
    # Center at (7.5, 8.0), radius=7 -> spans x=1..14, y=1..15 with subtle tilt asymmetry
    cx, cy = 7.5, 8.0
    for y in range(1, 16):
        for x in range(1, 15):
            # Subtle 1px clockwise tilt: shift x slightly with (y - cy) and y with -(x - cx)
            u = (x - cx) + 0.08 * (y - cy)
            v = (y - cy) - 0.08 * (x - cx)
            md = abs(u) + abs(v)
            if md <= 6.85:
                # Chipped notch on upper-right edge (x=12, y=5)
                if x == 12 and y == 5:
                    px(arr, x, y, c("steel", 3))
                    continue

                # Outer rim bevel (top-left bright rim, bottom-right dark 3D plate edge)
                if md >= 5.85:
                    if u + v < -0.5:
                        px(arr, x, y, c("yellow", 2))
                    elif u + v > 1.2:
                        px(arr, x, y, c("kuro", 0))
                    else:
                        px(arr, x, y, c("yellow", 1))
                elif md >= 4.95:
                    # Crisp dark inner hazard border line
                    if u + v < 0:
                        px(arr, x, y, c("yellow", 5))
                    else:
                        px(arr, x, y, c("yellow", 1))
                else:
                    # Interior yellow warning plate with top-left -> bottom-right gradient & grime
                    grad = u * 0.5 + v * 0.8
                    if grad < -2.2:
                        col = c("yellow", 5)
                    elif grad < 0.8:
                        col = c("yellow", 4)
                    elif grad < 2.6:
                        col = c("yellow", 3)
                    else:
                        col = c("orange", 3)
                    px(arr, x, y, col)

    # Crisp dark Biohazard Trefoil Emblem centered around (7..8, 8)
    # Three interlocking crescent lobes (top-left/top, top-right, bottom) + central void ring
    trefoil_dark = [
        # Upper-left crescent lobe
        (5, 6), (6, 5), (7, 5), (5, 7), (6, 7),
        # Upper-right crescent lobe
        (9, 5), (10, 6), (9, 7), (10, 7),
        # Bottom crescent lobe
        (6, 10), (7, 11), (8, 11), (9, 10), (7, 9), (8, 9),
        # Inner ring connectors around bright center hole (7..8, 8)
        (6, 8), (9, 8), (7, 7), (8, 7),
    ]
    for tx, ty in trefoil_dark:
        px(arr, tx, ty, c("kuro", 0))
    # Bright center pinpoint & outer crescent horn tips for iconic biohazard silhouette
    px(arr, 7, 8, c("yellow", 5))
    px(arr, 8, 8, c("yellow", 4))
    for hx, hy in [(4, 6), (11, 6), (7, 12), (8, 4)]:
        px(arr, hx, hy, c("yellow", 0))

    # Mounting rivets (top & bottom vertical centerline) + rust drip trails
    px(arr, 7, 3, c("steel", 3))
    px(arr, 7, 4, c("cha", 3))
    px(arr, 8, 12, c("steel", 2))
    px(arr, 8, 13, c("cha", 2))

    return arr


# ─────────────────────────────────────────────────────────────────────────────
# 6. bent-streetlamp (16x48, 1x3)
# ─────────────────────────────────────────────────────────────────────────────
def make_bent_streetlamp() -> np.ndarray:
    arr = np.zeros((48, 16, 4), dtype=np.uint8)

    # Grounded cast shadow stretching right-downward under bent overhang
    ellipse_shadow(arr, cx=7.5, cy=44.8, rx=5.8, ry=2.1)
    ellipse_shadow(arr, cx=11.8, cy=45.4, rx=3.8, ry=1.4)

    # Cracked concrete foundation plinth at bottom-left (x=1..9, y=41..46)
    hspan(arr, 41, 3, 7, c("concrete", 2))
    hspan(arr, 42, 2, 8, c("concrete", 5))
    px(arr, 2, 42, c("concrete", 2))
    px(arr, 8, 42, c("concrete", 3))
    hspan(arr, 43, 2, 9, c("concrete", 6))
    px(arr, 2, 43, c("concrete", 2))
    px(arr, 7, 43, c("concrete", 2))  # crack across plinth!
    px(arr, 8, 43, c("concrete", 4))
    px(arr, 9, 43, c("concrete", 1))
    for x in range(2, 10):
        px(arr, x, 44, c("concrete", 3) if x < 6 else c("concrete", 2))
        px(arr, x, 45, c("concrete", 2) if x < 6 else c("concrete", 1))
        px(arr, x, 46, c("kuro", 0))
    px(arr, 7, 44, c("kuro", 1))  # vertical crack seam
    # Spilled concrete chip beside base
    px(arr, 11, 44, c("concrete", 4))
    px(arr, 11, 45, c("kuro", 0))

    # Fluted cast-iron decorative lower pole boot (x=3..7, y=34..42)
    for y in range(34, 43):
        widen = 1 if y >= 39 else 0
        xl, xr = 4 - widen, 6 + widen
        for x in range(xl, xr + 1):
            if x == xl:
                col = c("steel", 3) if y < 39 else c("steel", 2)
            elif x == xl + 1:
                col = c("steel", 5) if y not in (36, 39) else c("steel", 4)
            elif x == xr:
                col = c("kuro", 0)
            else:
                col = c("steel", 2) if y % 2 == 0 else c("steel", 1)
            px(arr, x, y, col)
    # Ornamental collar rings on boot
    hspan(arr, 34, 3, 7, c("steel", 4))
    px(arr, 7, 34, c("kuro", 1))
    hspan(arr, 39, 3, 7, c("steel", 4))
    px(arr, 7, 39, c("kuro", 1))

    # Snapped & curved steel pole trajectory from (5, 33) -> buckle at (4, 23) -> curving right to (8, 5)
    pole_center_x: dict[int, float] = {}
    for y in range(5, 34):
        if y >= 24:
            # Slight lean left into the impact buckle
            pole_center_x[y] = 5.0 - (33 - y) * 0.08
        elif y >= 13:
            # Sharp rightward bend above impact dent at y=23
            t = (24 - y) / 11.0
            pole_center_x[y] = 4.3 + t * 2.5
        else:
            # Upper curved gooseneck mast arm sweeping right toward x=9.5
            t = (13 - y) / 8.0
            pole_center_x[y] = 6.8 + (t ** 1.2) * 2.6

    for y in range(5, 34):
        cx_p = pole_center_x[y]
        x0 = int(round(cx_p)) - 1
        rusty_band = y in (22, 23, 24, 14, 15)
        px(arr, x0, y, c("cha", 4) if rusty_band else c("steel", 5))
        px(arr, x0 + 1, y, c("cha", 3) if rusty_band else c("steel", 3))
        px(arr, x0 + 2, y, c("cha", 1) if rusty_band else c("kuro", 1))

    # Kinked impact dent & rust fracture scar at y=22..24
    px(arr, 3, 23, c("cha", 2))
    px(arr, 4, 23, c("kuro", 1))
    px(arr, 5, 22, c("steel", 6))
    px(arr, 6, 24, c("kuro", 0))

    # Overhanging arched gooseneck bracket at top (x=8..12, y=3..5) curving over to cobra-head
    neck_pts = [
        (8, 4, c("steel", 5)), (9, 3, c("steel", 5)), (10, 3, c("steel", 5)), (11, 4, c("steel", 4)),
        (9, 4, c("steel", 3)), (10, 4, c("steel", 3)), (11, 5, c("kuro", 1)),
        (8, 5, c("kuro", 1)), (9, 5, c("kuro", 1)),
    ]
    for nx, ny, ncol in neck_pts:
        px(arr, nx, ny, ncol)

    # Tilted broken Horizontal Teardrop Cobra-Head Luminaire drooping right-downward (x=9..15, y=5..11)
    # Sleek aluminum top hood (tilted ~25 deg downward to the right)
    px(arr, 10, 5, c("coolwhite", 4))
    px(arr, 11, 5, c("coolwhite", 4))
    px(arr, 12, 5, c("steel", 4))
    hspan(arr, 6, 9, 14, c("steel", 5))
    px(arr, 9, 6, c("steel", 4))
    px(arr, 11, 6, c("coolwhite", 5))
    px(arr, 14, 6, c("steel", 3))
    hspan(arr, 7, 9, 15, c("steel", 3))
    px(arr, 10, 7, c("steel", 4))
    px(arr, 15, 7, c("kuro", 1))
    # Dark tilted bezel & shattered cyan-white glass diffuser lens underneath (y=8..10, x=10..15)
    px(arr, 9, 8, c("kuro", 0))
    px(arr, 10, 8, c("glass", 5))
    px(arr, 11, 8, c("glass", 6))
    px(arr, 12, 8, c("kuro", 0))  # jagged dark crack across glass bowl!
    px(arr, 13, 8, c("glass", 4))
    px(arr, 14, 8, c("steel", 2))
    px(arr, 15, 8, c("kuro", 0))

    px(arr, 10, 9, c("kuro", 1))
    px(arr, 11, 9, c("glass", 4))
    px(arr, 12, 9, c("ink", 0))  # broken open lamp socket cavity
    px(arr, 13, 9, c("glass", 5))
    px(arr, 14, 9, c("kuro", 1))
    px(arr, 15, 9, c("kuro", 0))

    px(arr, 13, 10, c("glass", 3))  # jagged hanging glass shard
    px(arr, 14, 10, c("kuro", 0))

    # Frayed dangling electrical wires hanging from broken lamp socket!
    wire_a = [(12, 10), (12, 11), (13, 12), (13, 13), (12, 14), (12, 15), (13, 16)]
    for wx, wy in wire_a:
        px(arr, wx, wy, c("kuro", 1))
    px(arr, 13, 17, c("yellow", 4))  # exposed copper/spark wire tip!

    wire_b = [(11, 10), (10, 11), (10, 12), (11, 13)]
    for wx, wy in wire_b:
        px(arr, wx, wy, c("blue", 2))
    px(arr, 11, 14, c("cha", 4))  # copper strand tip

    return arr


# ─────────────────────────────────────────────────────────────────────────────
# 7. rebar-debris (32x16, 2x1)
# ─────────────────────────────────────────────────────────────────────────────
def make_rebar_debris() -> np.ndarray:
    arr = np.zeros((16, 32, 4), dtype=np.uint8)

    # Irregular grounded cast shadow beneath upheaved asphalt & curb chunks
    ellipse_shadow(arr, cx=11.0, cy=12.8, rx=9.2, ry=2.4)
    ellipse_shadow(arr, cx=22.5, cy=12.6, rx=7.8, ry=2.5)

    # Back criss-crossing rusted rebar rods bursting upward behind slabs
    draw_rebar_rod(arr, [(7, 7), (4, 2), (2, 2)], c("steel", 4), c("cha", 4), c("cha", 1))
    draw_rebar_rod(arr, [(11, 7), (16, 2), (19, 3)], c("cha", 5), c("cha", 3), c("cha", 1))
    draw_rebar_rod(arr, [(18, 7), (13, 2), (11, 1)], c("steel", 4), c("cha", 4), c("cha", 1))
    draw_rebar_rod(arr, [(23, 7), (28, 2), (30, 4)], c("cha", 5), c("cha", 3), c("kuro", 0))

    # Left upheaved dark asphalt road slab (tilted upward toward center seam!)
    draw_slab_34(
        arr,
        [(2, 7), (12, 4), (15, 8), (10, 11), (2, 10)],
        thick=3,
        ramp="asphalt",
        seed=181,
        top_base=4,
        front_base=2,
    )
    # Pale broken stone aggregate rim along fractured inner right edge of asphalt slab
    for ax, ay in [(12, 5), (13, 6), (14, 7), (14, 8), (13, 9)]:
        px(arr, ax, ay, c("concrete", 4))
    # Weathered yellow road lane-marking stripe remnant painted across tilted asphalt top!
    for lx, ly in [(5, 7), (6, 7), (7, 6), (8, 6), (9, 6), (6, 8), (7, 7)]:
        px(arr, lx, ly, c("yellow", 4) if lx < 8 else c("yellow", 3))

    # Center-back smaller buckled asphalt wedge
    draw_slab_34(
        arr,
        [(13, 6), (19, 5), (21, 8), (16, 10)],
        thick=3,
        ramp="asphalt",
        seed=193,
        top_base=3,
        front_base=1,
    )

    # Deep dark rupture trench shadow between upheaved asphalt & concrete curb
    for tx, ty in [(14, 10), (15, 10), (16, 10), (15, 11), (16, 11), (17, 11), (13, 11)]:
        px(arr, tx, ty, c("kuro", 0))

    # Right chipped pale-gray granite/concrete curb chunk wedged upward
    draw_slab_34(
        arr,
        [(18, 6), (27, 6), (29, 9), (23, 11), (18, 9)],
        thick=3,
        ramp="concrete",
        seed=211,
        top_base=5,
        front_base=2,
    )
    line_px(arr, 22, 7, 24, 10, c("concrete", 2))

    # Foreground twisted rebar rods crossing OVER the fractured seam with cast shadows
    # Drop shadow on slab top first
    line_px(arr, 10, 9, 17, 7, c("kuro", 0))
    draw_rebar_rod(arr, [(9, 8), (14, 5), (18, 5)], c("steel", 5), c("cha", 4), c("cha", 1))
    draw_rebar_rod(arr, [(16, 9), (21, 12), (24, 13)], c("steel", 4), c("cha", 3), c("kuro", 0))

    # Scattered tarmac crumbs, curb chips & gravel clusters around base
    gravel = [
        (3, 13, "asphalt", 4), (4, 13, "kuro", 0),
        (8, 13, "concrete", 4), (9, 13, "concrete", 2),
        (12, 12, "asphalt", 5), (13, 12, "asphalt", 2),
        (18, 13, "concrete", 5), (19, 13, "concrete", 2),
        (26, 13, "asphalt", 4), (27, 13, "kuro", 0),
        (29, 11, "concrete", 4), (30, 11, "concrete", 1),
    ]
    for gx, gy, rmp, idx in gravel:
        px(arr, gx, gy, c(rmp, idx))

    return arr


BUILDERS: list[tuple[str, int, int, Callable[[], np.ndarray]]] = [
    ("burn-barrel", 16, 32, make_burn_barrel),
    ("rubble-pile-sm", 32, 16, make_rubble_pile_sm),
    ("rubble-pile-lg", 32, 32, make_rubble_pile_lg),
    ("toppled-barrier", 32, 16, make_toppled_barrier),
    ("biohazard-sign", 16, 32, make_biohazard_sign),
    ("bent-streetlamp", 16, 48, make_bent_streetlamp),
    ("rebar-debris", 32, 16, make_rebar_debris),
]


def build_qa_sheet_4x(paths: list[Path], out_path: Path) -> None:
    """Render a crisp 4x nearest-neighbor QA contact sheet on dual dark/mid ground tiles."""
    cols = 4
    rows = (len(paths) + cols - 1) // cols
    cell_w, cell_h = 210, 240
    scale = 4
    canvas = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 26, 36, 255))
    draw = ImageDraw.Draw(canvas)

    for i, sp in enumerate(paths):
        col_i, row_i = i % cols, i // cols
        x0, y0 = col_i * cell_w, row_i * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 24, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(48, 52, 66, 255),
            outline=(82, 90, 112, 255),
        )
        # Checkerboard inner stage so silhouette & opaque shadow read cleanly
        st_x0, st_y0 = x0 + 10, y0 + 28
        st_x1, st_y1 = x0 + cell_w - 10, y0 + cell_h - 10
        step = 16
        for cy in range(st_y0, st_y1, step):
            for cx in range(st_x0, st_x1, step):
                even = ((cx - st_x0) // step + (cy - st_y0) // step) % 2 == 0
                tone = (62, 64, 78, 255) if even else (52, 54, 68, 255)
                draw.rectangle([cx, cy, min(cx + step - 1, st_x1), min(cy + step - 1, st_y1)], fill=tone)

        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        draw.text((x0 + 8, y0 + 6), f"{i + 1}. {sp.stem} ({w}x{h})", fill=(235, 240, 248, 255))
        scaled = im.resize((w * scale, h * scale), Image.NEAREST)
        px_x = x0 + (cell_w - scaled.width) // 2
        py_y = y0 + 26 + ((cell_h - 34) - scaled.height) // 2
        canvas.alpha_composite(scaled, (px_x, py_y))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def main() -> int:
    allowed = load_palette(PALETTE_PATH)
    written: list[Path] = []
    all_ok = True

    print(f"Loaded locked palette {PALETTE_PATH.name} ({len(allowed)} unique RGB colors)")
    print("-" * 78)
    for slug, exp_w, exp_h, fn in BUILDERS:
        arr = fn()
        assert arr.shape == (exp_h, exp_w, 4), f"{slug}: bad shape {arr.shape}"
        out_p = OUT_ROOT / slug / f"{slug}.png"
        out_p.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(arr, mode="RGBA").save(out_p)
        written.append(out_p)

        rep = verify_sprite(out_p, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        if not rep.ok:
            all_ok = False
        print(
            f"[{status}] {slug:<16} size={rep.width}x{rep.height:<5} "
            f"opaque={rep.opaque_pixels:<4} colors={rep.unique_colors:<3} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels}"
        )

    print("-" * 78)
    build_qa_sheet_4x(written, QA_SHEET_PATH)
    print(f"Saved 4x QA contact sheet -> {QA_SHEET_PATH}")
    if not all_ok:
        return 1
    print("7/7 PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
