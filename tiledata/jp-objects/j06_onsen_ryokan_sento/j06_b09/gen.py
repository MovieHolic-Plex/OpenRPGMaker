#!/usr/bin/env python3
"""
J06 Onsen, Ryokan & Sento (j06_onsen_ryokan_sento) — Batch j06_b09
폐온천·유령 료칸·지옥온천·기묘한 비탕 10종 (1-Pass Pure Carbon Medium Authoring)

Strict Rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha {0, 255} only (av=0)
- Zero pure black #000000 (0px)
- No baked-in people
- Strict 3/4 top-down RPG perspective (Form-Class A / C physical depth)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as _f:
    _RAW = json.load(_f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in _RAW.items()
}

ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, color)

    def box(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        self.hline(x1, x2, y1, color)
        self.hline(x1, x2, y2, color)
        self.vline(x1, y1, y2, color)
        self.vline(x2, y1, y2, color)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.1, rx)
                dy = (y - cy) / max(0.1, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, color)

    def line(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.set(x, y, color)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}) in {name}: {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y}) in {name}"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}) in {name}: {(r,g,b)}"
        self.img.save(PIECES_DIR / f"{name}.png")


def draw_rock_34(
    c: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry_top: int,
    front_h: int,
    ramp: list[tuple[int, int, int, int]],
    outline: tuple[int, int, int, int],
    seed: int = 0,
    mossy: bool = False,
    red_stain: bool = False,
) -> None:
    """Organic faceted chiseled 3/4 Japanese boulder (angular rock slab top + craggy stepped escarpment)."""
    x0, x1 = cx - rx, cx + rx

    def jitter_top(x: int) -> int:
        v = ((x * 7 + seed * 13) % 5) - 2
        return 1 if v >= 2 else (0 if v >= -1 else -1)

    # Ground shadow under front face
    for x in range(x0 + 1, x1 + 2):
        dx = (x - (cx + 1)) / max(1.0, rx + 0.5)
        if abs(dx) <= 1.0:
            poly = int(round((1.0 - 0.45 * abs(dx) - 0.35 * dx * dx) * ry_top))
            sy = cy + poly + front_h + (1 if ((x + seed) % 4 == 0) else 0)
            c.set(x, sy, P["kuro"][0])

    # Craggy faceted front rock face
    split_x = cx + ((seed % 3) - 1) * max(1, rx // 3)
    for x in range(x0, x1 + 1):
        dx = (x - cx) / max(1.0, rx)
        if abs(dx) <= 1.0:
            # Faceted polygonal lip instead of smooth cylinder drum
            poly = int(round((1.0 - 0.42 * abs(dx) - 0.38 * dx * dx) * ry_top)) + (jitter_top(x) // 2)
            top_edge_y = cy + max(1, poly)
            step_bot = 0 if abs(dx) < 0.72 else -1
            bot_y = top_edge_y + front_h + step_bot
            # Taper outer bottom corners slightly for organic boulder mass
            for y in range(cy, bot_y + 1):
                is_edge = (x == x0 and y > cy - 1) or (x == x1 and y > cy - 1) or (y == bot_y)
                if is_edge:
                    c.set(x, y, outline)
                else:
                    # Three-plane faceted rock shading (left sunlit facet, mid facet, right shadow facet)
                    if x < split_x - 1:
                        shade = ramp[2] if y < top_edge_y + front_h - 1 else ramp[1]
                    elif x <= split_x + 2:
                        shade = ramp[1]
                    else:
                        shade = ramp[0]
                    # Upper rock lip catchlight / overhang shadow
                    if y == top_edge_y + 1:
                        shade = ramp[0] if x > split_x else ramp[1]
                    if red_stain and y >= bot_y - 3 and ((x * 3 + y) % 3 != 0):
                        shade = P["brick"][1] if x > split_x else P["brick"][2]
                    c.set(x, y, shade)

            # Diagonal/stepped rock fissure instead of straight vertical cylinder stripe
            fiss_y = top_edge_y + 2 + (x - split_x)
            if top_edge_y + 1 <= fiss_y < bot_y:
                c.set(x, fiss_y, outline)

    # Faceted 3/4 Top Slab Plane of Boulder (5-7px deep flat chiseled rock top)
    for y in range(cy - ry_top - 1, cy + ry_top + 2):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry_top)
            # Polygonal octagon/chiseled metric (L1 + L2 blend)
            metric = 0.68 * (dx * dx + dy * dy) + 0.36 * (abs(dx) + abs(dy))
            if metric <= 1.05:
                poly_front = cy + max(1, int(round((1.0 - 0.42 * abs(dx) - 0.38 * dx * dx) * ry_top)) + (jitter_top(x) // 2))
                if y > poly_front:
                    continue
                if metric > 0.84 and y < cy:
                    c.set(x, y, outline)
                elif y == poly_front:
                    # Sharp sunlit chiseled front ridge separating 3/4 top cap from vertical rock wall
                    hi = ramp[5] if len(ramp) > 5 else ramp[-1]
                    c.set(x, y, ramp[3] if dx > 0.35 else hi)
                else:
                    if dx + dy < -0.30:
                        col = ramp[5] if len(ramp) > 5 else ramp[-1]
                    elif dx + dy < 0.30:
                        col = ramp[4]
                    else:
                        col = ramp[3]
                    # Subtle horizontal stone grain
                    if (x + y * 3 + seed) % 11 == 0:
                        col = ramp[3] if col != ramp[3] else ramp[2]
                    c.set(x, y, col)

    if mossy:
        offsets = [(-rx // 2, -1), (-rx // 2 + 1, -1), (-rx // 3, 0), (1, -ry_top // 2), (2, -ry_top // 2)]
        for idx, (mx, my) in enumerate(offsets):
            px, py = cx + mx + (seed % 2), cy + my
            if x0 + 1 <= px <= x1 - 1:
                c.set(px, py, P["moss"][4 if idx in (0, 3) else (3 if mx <= 0 else 2)])


def draw_fern_clump(c: Canvas, cx: int, cy: int, scale: int = 1) -> None:
    """Wild mountain fern frond cluster in crisp pixel clusters."""
    c.set(cx, cy, P["foliage"][1])
    fronds = [
        [(-1, -1), (-2, -2), (-3, -3), (-4, -3)],
        [(1, -1), (2, -2), (3, -3), (4, -3)],
        [(0, -1), (0, -2), (-1, -3), (-1, -4)],
        [(1, 0), (2, -1), (3, -1), (4, 0)],
        [(-1, 0), (-2, -1), (-3, 0)],
    ]
    for idx, pts in enumerate(fronds):
        for step, (dx, dy) in enumerate(pts):
            if scale == 1 and step == 3:
                continue
            tone = P["foliage"][4 if step >= 2 else (3 if idx % 2 == 0 else 2)]
            if step == len(pts) - 1 or (scale == 1 and step == 2):
                tone = P["foliage"][5]
            c.set(cx + dx, cy + dy, tone)


def draw_autumn_leaf(c: Canvas, x: int, y: int, variant: int = 0) -> None:
    """Crisp 2-4px fallen maple / ginkgo leaf cluster."""
    if variant == 0:
        c.set(x, y, P["maple"][4])
        c.set(x + 1, y, P["maple"][5])
        c.set(x, y + 1, P["maple"][2])
    elif variant == 1:
        c.set(x, y, P["orange"][4])
        c.set(x - 1, y, P["orange"][3])
        c.set(x, y - 1, P["orange"][5])
    elif variant == 2:
        c.set(x, y, P["yellow"][4])
        c.set(x + 1, y, P["orange"][4])
    else:
        c.set(x, y, P["red"][3])
        c.set(x + 1, y, P["red"][4])
        c.set(x + 1, y + 1, P["maple"][2])


def draw_steam_puff(
    c: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    bright: tuple[int, int, int, int],
    mid: tuple[int, int, int, int],
    shade: tuple[int, int, int, int],
) -> None:
    """Binary-alpha sculpted vapor puff (no semi-transparent pixels)."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            if dx * dx + dy * dy <= 1.0:
                if dx + dy < -0.2:
                    c.set(x, y, bright)
                elif dy < 0.35:
                    c.set(x, y, mid)
                else:
                    c.set(x, y, shade)


def draw_onsen_mark(
    c: Canvas,
    cx: int,
    top_y: int,
    hi: tuple[int, int, int, int],
    lo: tuple[int, int, int, int],
) -> None:
    """Authentic Japanese '♨' hot-spring symbol (curved bath dish + 3 wavy steam plumes)."""
    # Left wavy steam stroke
    c.set(cx - 2, top_y + 1, lo)
    c.set(cx - 3, top_y + 2, hi)
    c.set(cx - 2, top_y + 3, lo)
    # Center taller wavy steam stroke
    c.set(cx, top_y, hi)
    c.set(cx - 1, top_y + 1, hi)
    c.set(cx, top_y + 2, lo)
    c.set(cx, top_y + 3, hi)
    # Right wavy steam stroke
    c.set(cx + 2, top_y + 1, lo)
    c.set(cx + 1, top_y + 2, hi)
    c.set(cx + 2, top_y + 3, lo)
    # Curved U-bowl dish enclosing the base of the steam
    c.set(cx - 3, top_y + 4, hi)
    c.set(cx + 3, top_y + 4, lo)
    c.set(cx - 3, top_y + 5, hi)
    c.set(cx + 3, top_y + 5, lo)
    c.set(cx - 2, top_y + 6, hi)
    c.hline(cx - 1, cx + 1, top_y + 6, hi)
    c.set(cx + 2, top_y + 6, lo)


# ==============================================================================
# 1. jp-j06-ruined-rotenburo (64x48, 4x3, Class A)
# ==============================================================================
def gen_ruined_rotenburo() -> None:
    c = Canvas(64, 48)
    st = P["stone"]
    fg = P["flagstone"]
    pv = P["pavement"]
    out = P["kuro"][0]

    # Outer ground shadow ellipse
    c.ellipse(33, 31, 29, 15, out)
    c.ellipse(32, 30, 28, 14.5, pv[0])

    # Dry drained basin base & inner 3/4 rear vertical rock wall
    c.ellipse(32, 24, 24, 12, pv[0])
    for y in range(11, 20):
        for x in range(9, 55):
            dx = (x - 32) / 22.0
            if abs(dx) <= 1.0:
                c.set(x, y, pv[1] if (x + y) % 3 != 0 else st[1])
                if y in (14, 17) and (x % 6 != 0):
                    c.set(x, y, out)
                if y == 12 and (x % 4 == 0):
                    c.set(x, y, P["moss"][1])

    # Drained cracked flagstone floor (y=18..36)
    for y in range(18, 36):
        for x in range(10, 54):
            dx = (x - 32) / 21.0
            dy = (y - 26) / 8.5
            if dx * dx + dy * dy <= 1.0:
                base = fg[2] if ((x // 5 + y // 4) % 2 == 0) else fg[3]
                if y <= 20:
                    base = fg[1]  # rear wall cast shadow on dry floor
                if y % 4 == 0 or (x + (y // 4) * 3) % 7 == 0:
                    base = fg[0]
                c.set(x, y, base)

    # Dried dark silt/mud patch in lowest depression (drained completely dry!)
    c.ellipse(36, 28, 6, 2.5, P["soil"][1])
    c.ellipse(36, 28, 3.5, 1.5, P["soil"][0])

    # Deep jagged structural cracks splitting the dry basin floor
    crack1 = [(15, 22), (18, 23), (21, 25), (25, 25), (28, 27), (32, 26), (35, 28), (39, 30), (44, 31)]
    for i in range(len(crack1) - 1):
        c.line(crack1[i][0], crack1[i][1], crack1[i + 1][0], crack1[i + 1][1], out)
    crack2 = [(28, 27), (26, 30), (23, 32), (20, 33)]
    for i in range(len(crack2) - 1):
        c.line(crack2[i][0], crack2[i][1], crack2[i + 1][0], crack2[i + 1][1], out)
    crack3 = [(33, 21), (32, 24), (32, 26)]
    for i in range(len(crack3) - 1):
        c.line(crack3[i][0], crack3[i][1], crack3[i + 1][0], crack3[i + 1][1], out)

    # Rear & side natural chiseled boulder ring (varied sizes & facets)
    rear_boulders = [
        (23, 7, 6, 3, 6, st, 1, True),
        (33, 6, 7, 3, 6, fg, 2, True),
        (44, 7, 6, 3, 6, st, 3, True),
        (13, 10, 6, 3, 6, fg, 4, True),
        (52, 11, 6, 3, 6, st, 5, True),
        (8, 16, 5, 3, 6, st, 6, True),
        (56, 17, 5, 3, 6, fg, 7, True),
        (7, 23, 5, 3, 7, fg, 8, True),
        (57, 24, 5, 3, 7, st, 9, True),
    ]
    for bx, by, brx, bry, bfh, bramp, bseed, bmoss in rear_boulders:
        draw_rock_34(c, bx, by, brx, bry, bfh, bramp, out, seed=bseed, mossy=bmoss)

    # Broken dry bamboo water spout (upper-left, split & dry)
    c.rect(10, 4, 16, 10, st[2])
    c.hline(10, 16, 4, st[4])
    c.box(9, 3, 17, 11, out)
    for i in range(9):
        px, py = 12 + i, 6 + (i // 2)
        c.set(px, py - 1, P["moss"][2] if i < 5 else P["straw"][2])
        c.set(px, py, P["straw"][3] if i % 3 != 0 else P["wood"][2])
        c.set(px, py + 1, P["wood"][1])
    c.set(21, 10, out)
    c.set(22, 11, P["wood"][0])
    c.vline(21, 12, 17, P["soil"][1])

    # Creeping moss cushions inside basin seams
    for mx, my in [(15, 20), (16, 20), (24, 19), (25, 19), (41, 20), (42, 20), (47, 23), (27, 26), (28, 26)]:
        c.set(mx, my, P["moss"][2])
        c.set(mx + 1, my, P["moss"][3])

    # Wild ferns growing out of the cracked floor & damp rock corners
    draw_fern_clump(c, 16, 25, scale=2)
    draw_fern_clump(c, 46, 25, scale=2)
    draw_fern_clump(c, 29, 24, scale=1)
    draw_fern_clump(c, 53, 14, scale=1)
    draw_fern_clump(c, 10, 14, scale=1)

    # Choked drifts of fallen autumn maple & ginkgo leaves across dry basin
    leaves = [
        (19, 21, 0), (21, 22, 1), (23, 21, 3), (26, 22, 2), (36, 21, 0),
        (39, 22, 1), (42, 24, 3), (18, 28, 0), (21, 29, 2), (24, 28, 1),
        (26, 31, 3), (31, 29, 0), (34, 31, 1), (38, 29, 2), (41, 28, 0),
        (44, 29, 3), (30, 22, 2), (14, 27, 1), (48, 27, 0),
    ]
    for lx, ly, lv in leaves:
        draw_autumn_leaf(c, lx, ly, lv)

    # Foreground asymmetric chiseled boulders (varied widths/heights so they read as rugged rocks, never cylinders)
    front_boulders = [
        (10, 31, 6, 3, 7, st, 11, True),
        (54, 31, 6, 3, 7, fg, 12, True),
        (20, 34, 7, 3, 8, fg, 13, True),
        (44, 35, 6, 3, 7, st, 14, True),
        (32, 35, 8, 4, 8, st, 15, True),
    ]
    for bx, by, brx, bry, bfh, bramp, bseed, bmoss in front_boulders:
        draw_rock_34(c, bx, by, brx, bry, bfh, bramp, out, seed=bseed, mossy=bmoss)

    # Deep fracture crack splitting the front boulder + stray autumn leaves & fern tuft
    c.line(33, 35, 35, 44, out)
    draw_autumn_leaf(c, 18, 33, 0)
    draw_autumn_leaf(c, 30, 34, 1)
    draw_autumn_leaf(c, 45, 34, 3)
    draw_fern_clump(c, 23, 43, scale=1)

    c.save("jp-j06-ruined-rotenburo")


# ==============================================================================
# 2. jp-j06-abandoned-sento-tb (64x48, 4x3, Class A)
# ==============================================================================
def gen_abandoned_sento_tb() -> None:
    c = Canvas(64, 48)
    tl = P["tile"]
    cn = P["concrete"]
    pv = P["pavement"]
    cw = P["coolwhite"]
    out = P["kuro"][0]

    # Ground shadow beneath main tiled bath only (NO baked gray floor rectangle on right!)
    c.rect(3, 44, 50, 46, out)
    c.vline(50, 9, 45, out)

    # Main rectangular Showa tiled bath pool (x=2..49, y=3..44) — STRICT vertical/horizontal parallel edges
    c.box(2, 3, 49, 44, out)

    def fill_retro_tiles(x1: int, y1: int, x2: int, y2: int, mode: str = "top") -> None:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                if (x - x1) % 4 == 0 or (y - y1) % 3 == 0:
                    c.set(x, y, tl[2] if mode == "top" else tl[1])
                else:
                    if mode == "top":
                        tone = cw[3] if ((x // 4 + y // 3) % 2 == 0) else tl[5]
                    elif mode == "wall":
                        tone = tl[3] if ((x // 4 + y // 3) % 2 == 0) else tl[2]
                    else:  # dry dusty floor
                        tone = cn[3] if ((x // 4 + y // 3) % 2 == 0) else tl[3]
                    c.set(x, y, tone)

    # 1) Top flat tiled coping rim (5px back, 5px sides, 5px front)
    fill_retro_tiles(3, 4, 48, 8, mode="top")
    fill_retro_tiles(3, 9, 7, 31, mode="top")
    fill_retro_tiles(44, 9, 48, 31, mode="top")
    fill_retro_tiles(3, 32, 48, 36, mode="top")

    c.box(8, 9, 43, 31, tl[0])
    c.hline(3, 48, 36, cw[4])
    c.hline(3, 48, 37, tl[0])

    # 2) Inner 3/4 rear vertical tiled wall (x=9..42, y=10..17, 8px tall) + left inner shadow strip
    fill_retro_tiles(9, 10, 42, 17, mode="wall")
    c.hline(9, 42, 18, tl[0])
    c.vline(9, 10, 30, tl[1])

    # Missing chipped tiles on rear inner wall exposing raw dark concrete mortar
    for mx, my, mw, mh in [(12, 11, 4, 3), (33, 12, 5, 4), (28, 10, 3, 2)]:
        c.rect(mx, my, mx + mw - 1, my + mh - 1, cn[1])
        c.hline(mx, mx + mw - 1, my, pv[0])
        c.set(mx + 1, my + 1, cn[2])

    # Dead corroded metal wall spout + ugly brown rust & green verdigris streaks
    c.rect(23, 8, 28, 12, P["steel"][1])
    c.rect(24, 9, 27, 11, P["cha"][2])
    c.rect(25, 11, 26, 13, out)
    c.vline(24, 13, 17, P["rooftile"][2])
    c.vline(25, 14, 18, P["rooftile"][3])
    c.vline(27, 13, 17, P["midori"][2])
    c.set(26, 16, P["midori"][3])

    # 3) Drained cracked pool floor (x=10..42, y=19..30)
    fill_retro_tiles(10, 19, 42, 30, mode="floor")
    c.hline(10, 42, 19, tl[1])  # shadow cast by rear inner wall onto dry pool bottom

    # Stagnant murky algae-green puddle in sunken lower-right basin (x=21..42, y=22..30)
    for y in range(22, 31):
        for x in range(21, 43):
            dx = (x - 33) / 11.5
            dy = (y - 26.5) / 4.8
            if dx * dx + dy * dy <= 1.0:
                if dx * dx + dy * dy > 0.78:
                    c.set(x, y, P["moss"][1])
                elif (x + y * 2) % 7 == 0:
                    c.set(x, y, P["moss"][3])
                elif x > 30 and y > 25:
                    c.set(x, y, P["foliage"][0])
                else:
                    c.set(x, y, P["foliage"][1] if (x + y) % 2 == 0 else P["moss"][0])
    c.hline(28, 32, 25, P["moss"][4])
    c.rect(38, 28, 40, 29, out)
    c.set(39, 28, P["steel"][1])

    # Jagged cracks across dry left floor & up rear wall + fallen loose tiles
    c.line(11, 28, 16, 25, out)
    c.line(16, 25, 20, 26, out)
    c.line(16, 25, 18, 20, out)
    c.line(18, 17, 17, 13, out)
    c.rect(13, 22, 14, 23, cw[4])
    c.set(19, 29, tl[5])

    # 4) Front vertical tiled outer wall (x=3..48, y=38..43) with missing tiles & mildew
    fill_retro_tiles(3, 38, 48, 43, mode="wall")
    c.rect(14, 33, 17, 35, cn[1])
    c.hline(14, 17, 33, pv[0])
    c.rect(36, 4, 39, 6, cn[1])
    c.rect(9, 39, 13, 42, cn[1])
    c.hline(9, 13, 39, pv[0])
    c.rect(35, 40, 38, 43, cn[0])
    c.line(25, 36, 27, 43, out)
    for mx in [5, 6, 18, 19, 20, 31, 32, 44, 45, 46]:
        c.set(mx, 43, P["moss"][1])

    # 5) Freestanding overturned cracked washbasin & overturned rusted Showa bath stool beside tub (transparent bg!)
    # Cracked yellow Showa plastic washbasin upside-down (x=52..60, y=20..26)
    c.ellipse(56, 24.5, 4.2, 2.2, out)       # ground shadow
    c.ellipse(56, 23.0, 4.0, 2.5, out)
    c.ellipse(56, 22.8, 3.2, 1.8, P["straw"][3])
    c.hline(54, 58, 21, P["yellow"][4])      # 3/4 upturned bottom rim
    c.hline(55, 57, 22, P["straw"][4])
    c.line(55, 21, 57, 24, out)              # split crack

    # Overturned rusted Showa metal-legged bath stool tipped on its side (x=51..62, y=30..43)
    c.rect(52, 41, 61, 43, out)              # crisp opaque contact shadow
    # Tilted seat shell on left (x=51..56, y=31..41)
    c.box(51, 31, 56, 41, out)
    c.rect(52, 32, 55, 40, P["midori"][3])
    c.vline(52, 32, 40, P["midori"][5])      # sunlit 3/4 seat edge
    c.rect(53, 35, 54, 37, out)              # classic oval center carry-hole!
    # Heavy rust corrosion blotches on seat
    c.rect(54, 32, 55, 33, P["rooftile"][3])
    c.rect(53, 39, 55, 40, P["cha"][2])
    # Four rusted tubular iron legs jutting right in 3/4 depth (x=56..62)
    c.line(57, 32, 61, 30, out)
    c.line(57, 33, 61, 31, P["rooftile"][3])
    c.set(59, 32, P["steel"][3])

    c.line(57, 35, 62, 34, out)
    c.line(57, 36, 62, 35, P["steel"][3])
    c.set(60, 35, P["cha"][3])

    c.line(57, 38, 62, 39, P["cha"][2])
    c.line(57, 39, 62, 40, out)

    c.line(57, 40, 61, 41, P["rooftile"][2])
    c.set(58, 40, P["steel"][2])

    c.save("jp-j06-abandoned-sento-tb")


# ==============================================================================
# 3. jp-j06-blood-hell-onsen (64x48, 4x3, Class A)
# ==============================================================================
def gen_blood_hell_onsen() -> None:
    c = Canvas(64, 48)
    out = P["kuro"][0]
    asph = P["asphalt"]
    brk = P["brick"]
    rd = P["red"]
    mp = P["maple"]

    # 1) Rustic Beppu bamboo & timber safety fence along rear rim (y=2..13)
    fence_posts = [6, 17, 29, 41, 55]
    c.hline(6, 55, 5, P["straw"][3])
    c.hline(6, 55, 6, P["wood"][1])
    c.hline(6, 55, 9, P["straw"][2])
    c.hline(6, 55, 10, P["wood"][0])
    for px in fence_posts:
        c.rect(px, 3, px + 2, 13, P["wood"][2])
        c.vline(px, 3, 13, P["wood"][0])
        c.vline(px + 2, 3, 13, P["wood"][0])
        c.hline(px, px + 2, 2, P["cedar"][4])
        c.set(px + 1, 5, P["kuro"][1])
        c.set(px + 1, 9, P["kuro"][1])

    # Beppu Chinoike danger signboard on upper-right fence (x=44..52, y=3..9)
    c.box(44, 3, 52, 9, P["wood"][0])
    c.rect(45, 4, 51, 8, P["cream"][5])
    c.hline(45, 51, 4, rd[3])
    c.hline(46, 50, 6, mp[1])
    c.hline(46, 49, 7, P["ink"][1])

    # 2) Outer volcanic crater shadow & red-clay rocky basin
    c.ellipse(33, 31, 29, 15, out)
    c.ellipse(32, 28, 28, 14, brk[0])

    # Inner 3/4 iron-clay cliff bank (y=13..19)
    for y in range(13, 20):
        for x in range(9, 55):
            dx = (x - 32) / 22.5
            if abs(dx) <= 1.0:
                col = brk[2] if (x + y) % 2 == 0 else mp[1]
                if y >= 17:
                    col = rd[2]
                c.set(x, y, col)

    # 3) Boiling Chinoike Jigoku crimson-red iron-clay hot-spring pond (y=17..36)
    for y in range(17, 37):
        for x in range(9, 55):
            dx = (x - 32) / 22.0
            dy = (y - 26.5) / 9.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.80:
                    col = brk[4] if y > 22 else brk[3]
                elif d2 > 0.52:
                    col = rd[3] if ((x + y) % 3 != 0) else brk[3]
                elif d2 > 0.22:
                    col = rd[2] if ((x // 2 + y) % 2 == 0) else mp[2]
                else:
                    col = mp[1] if ((x + y) % 2 == 0) else rd[1]
                c.set(x, y, col)

    # Thermal boiling swirls, hot upwelling vents & bubbling crimson-orange foam rings
    c.ellipse(24, 25, 6, 2.3, rd[3])
    c.ellipse(24, 25, 3.5, 1.3, rd[4])
    c.hline(22, 26, 25, P["orange"][4])
    c.set(24, 25, P["cream"][5])

    c.ellipse(39, 27, 6.5, 2.5, rd[3])
    c.ellipse(39, 27, 4.0, 1.5, P["orange"][3])
    c.hline(37, 41, 27, P["orange"][5])
    c.set(39, 27, P["kinari"][5])

    c.hline(28, 34, 31, rd[4])
    c.hline(16, 21, 28, brk[4])
    for bx, by in [(19, 23), (31, 23), (45, 25), (27, 29), (35, 31), (42, 30)]:
        c.set(bx, by, P["orange"][4])
        c.set(bx + 1, by, rd[4])

    # 4) Jagged dark volcanic basalt boulders stained crimson at waterline
    rear_rocks = [
        (13, 11, 5, 3, 5, asph, 2),
        (22, 10, 5, 2, 5, P["stone"], 5),
        (32, 10, 6, 2, 5, asph, 7),
        (42, 10, 5, 2, 5, P["pavement"], 11),
        (51, 11, 5, 3, 5, asph, 13),
        (7, 17, 5, 3, 6, P["pavement"], 17),
        (57, 17, 5, 3, 6, asph, 19),
        (6, 24, 5, 3, 7, asph, 23),
        (58, 24, 5, 3, 7, P["pavement"], 29),
    ]
    for bx, by, brx, bry, bfh, bramp, bseed in rear_rocks:
        draw_rock_34(c, bx, by, brx, bry, bfh, bramp, out, seed=bseed, red_stain=True)

    front_rocks = [
        (9, 31, 6, 3, 7, asph, 31),
        (55, 31, 6, 3, 7, P["pavement"], 37),
        (19, 35, 7, 3, 8, P["pavement"], 41),
        (45, 35, 6, 3, 7, asph, 43),
        (32, 36, 8, 3, 8, asph, 47),
    ]
    for bx, by, brx, bry, bfh, bramp, bseed in front_rocks:
        draw_rock_34(c, bx, by, brx, bry, bfh, bramp, out, seed=bseed, red_stain=True)

    for rx, ry in [(15, 33), (16, 33), (26, 34), (27, 34), (37, 34), (38, 34), (48, 33)]:
        c.set(rx, ry, brk[4])

    # 5) Billowing pinkish-white geothermal steam clouds rising from boiling vents
    kn = P["kinari"]
    wh = P["white"]
    draw_steam_puff(c, 23, 21, 3, 2, wh[5], kn[4], kn[2])
    draw_steam_puff(c, 21, 16, 4, 3, wh[6], kn[4], kn[2])
    draw_steam_puff(c, 23, 11, 5, 3, wh[6], wh[4], kn[3])
    draw_steam_puff(c, 20, 6, 4, 2, wh[6], wh[5], kn[3])

    draw_steam_puff(c, 39, 23, 3, 2, wh[5], kn[4], kn[2])
    draw_steam_puff(c, 40, 18, 5, 3, wh[6], kn[4], kn[2])
    draw_steam_puff(c, 37, 12, 5, 4, wh[6], wh[5], kn[3])
    draw_steam_puff(c, 39, 6, 4, 3, wh[6], wh[5], wh[3])
    draw_steam_puff(c, 36, 2, 3, 2, wh[6], wh[4], kn[3])

    draw_steam_puff(c, 47, 21, 2, 2, wh[5], kn[4], kn[2])

    c.save("jp-j06-blood-hell-onsen")


# ==============================================================================
# 4. jp-j06-cobalt-hell-onsen (64x48, 4x3, Class A)
# ==============================================================================
def gen_cobalt_hell_onsen() -> None:
    c = Canvas(64, 48)
    out = P["kuro"][0]
    st = P["stone"]
    cn = P["concrete"]
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    cw = P["coolwhite"]
    wh = P["white"]

    # Rear safety rope stakes behind crater (y=3..12)
    rear_stakes = [8, 22, 42, 55]
    for i in range(len(rear_stakes) - 1):
        x1, x2 = rear_stakes[i] + 1, rear_stakes[i + 1]
        for x in range(x1, x2 + 1):
            sag = 1 if (x1 + 3 < x < x2 - 3) else 0
            col = P["yellow"][4] if (x % 2 == 0) else P["kuro"][1]
            c.set(x, 6 + sag, col)
    for sx in rear_stakes:
        c.rect(sx, 4, sx + 1, 12, P["wood"][2])
        c.vline(sx, 4, 12, P["wood"][0])
        c.hline(sx, sx + 1, 3, P["cedar"][4])

    # Outer pale sinter crater base & shadow
    c.ellipse(33, 30, 28, 14.5, out)
    c.ellipse(32, 27, 27, 13.5, st[1])

    # Inner 3/4 pale silica mineral shelf (y=13..19)
    for y in range(13, 20):
        for x in range(10, 54):
            dx = (x - 32) / 21.5
            if abs(dx) <= 1.0:
                col = cn[4] if (x + y) % 2 == 0 else st[4]
                if y >= 17:
                    col = gl[4]
                c.set(x, y, col)

    # Boiling Umi Jigoku vivid cobalt-turquoise spring water (y=17..35)
    for y in range(17, 36):
        for x in range(10, 54):
            dx = (x - 32) / 21.0
            dy = (y - 25.5) / 8.5
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.80:
                    col = tl[5] if (x + y) % 2 == 0 else gl[5]
                elif d2 > 0.52:
                    col = tl[3] if ((x + y) % 3 != 0) else gl[4]
                elif d2 > 0.24:
                    col = bl[3] if ((x // 2 + y) % 2 == 0) else gl[3]
                else:
                    col = bl[2] if ((x + y) % 2 == 0) else bl[1]
                c.set(x, y, col)

    # Boiling white-cyan concentric ripples & hot bubbling surges
    c.ellipse(30, 25, 8, 3.0, bl[3])
    c.ellipse(30, 25, 5.5, 2.0, gl[4])
    c.ellipse(30, 25, 3.0, 1.1, gl[6])
    c.hline(28, 32, 25, wh[6])

    c.ellipse(41, 27, 5, 1.8, tl[4])
    c.hline(39, 43, 27, gl[6])
    c.set(41, 27, wh[6])

    for bx, by in [(18, 25), (22, 28), (35, 29), (25, 22), (44, 24)]:
        c.set(bx, by, gl[6])
        c.set(bx + 1, by, tl[4])

    # Bleached hydrothermal sinter & sulfur-crusted crater rocks
    rear_sinter = [
        (14, 11, 5, 2, 5, cn, 3),
        (23, 10, 5, 2, 5, st, 6),
        (33, 10, 6, 2, 5, cn, 9),
        (43, 10, 5, 2, 5, st, 12),
        (51, 11, 5, 3, 5, cn, 15),
        (8, 17, 5, 3, 6, st, 18),
        (56, 17, 5, 3, 6, cn, 21),
        (7, 24, 5, 3, 6, cn, 24),
        (57, 24, 5, 3, 6, st, 27),
    ]
    for bx, by, brx, bry, bfh, bramp, bseed in rear_sinter:
        draw_rock_34(c, bx, by, brx, bry, bfh, bramp, st[0], seed=bseed)

    front_sinter = [
        (11, 30, 6, 3, 6, st, 30),
        (53, 30, 6, 3, 6, st, 33),
        (20, 33, 7, 3, 7, cn, 36),
        (44, 33, 7, 3, 7, cn, 39),
        (32, 34, 8, 3, 7, st, 42),
    ]
    for bx, by, brx, bry, bfh, bramp, bseed in front_sinter:
        draw_rock_34(c, bx, by, brx, bry, bfh, bramp, out, seed=bseed)

    # Sulfur-yellow mineral deposits along warm sinter seams
    for sx, sy in [(14, 18), (15, 18), (48, 19), (49, 19), (19, 32), (20, 32), (34, 33), (35, 33), (45, 32)]:
        c.set(sx, sy, P["yellow"][4])
        c.set(sx + 1, sy, P["straw"][4])

    # Continuous front perimeter warning rope & wooden posts surrounding the crater!
    front_posts = [(3, 28, 41), (22, 35, 46), (41, 35, 46), (59, 28, 41)]
    # Draw continuous braided yellow-and-dark warning rope between the 4 front posts
    spans = [
        (4, 31, 22, 38),
        (23, 38, 41, 38),
        (42, 38, 59, 31),
    ]
    for x1, y1, x2, y2 in spans:
        for x in range(x1, x2 + 1):
            t = (x - x1) / max(1.0, x2 - x1)
            sag = math.sin(t * math.pi) * 2.2
            ry = int(round(y1 + (y2 - y1) * t + sag))
            col = P["yellow"][4] if (x % 2 == 0) else P["kuro"][1]
            c.set(x, ry, col)
            c.set(x, ry + 1, out)
    # Draw the 4 front posts over rope anchor points
    for sx, py1, py2 in front_posts:
        c.rect(sx, py1, sx + 2, py2, P["wood"][2])
        c.vline(sx, py1, py2, out)
        c.vline(sx + 2, py1, py2, out)
        c.hline(sx, sx + 2, py1 - 1, P["cedar"][5])
        c.hline(sx, sx + 3, py2, out)

    # Hanging red-and-white danger warning plaques on front rope
    for tx, ty in [(12, 37), (31, 40)]:
        c.rect(tx, ty, tx + 2, ty + 3, wh[6])
        c.hline(tx, tx + 2, ty, P["red"][3])

    # Dense billowing white geothermal vapor clouds rising from rear-center boiling core
    draw_steam_puff(c, 29, 21, 4, 2, wh[6], cw[4], cw[2])
    draw_steam_puff(c, 26, 16, 6, 3, wh[6], cw[5], cw[2])
    draw_steam_puff(c, 34, 15, 5, 3, wh[6], cw[5], cw[2])
    draw_steam_puff(c, 29, 10, 7, 4, wh[6], wh[5], cw[3])
    draw_steam_puff(c, 23, 6, 5, 3, wh[6], wh[5], cw[3])
    draw_steam_puff(c, 34, 5, 5, 3, wh[6], wh[5], cw[3])
    draw_steam_puff(c, 29, 2, 4, 2, wh[6], wh[5], cw[4])

    c.save("jp-j06-cobalt-hell-onsen")


# ==============================================================================
# 5. jp-j06-spirit-bath-lantern (32x48, 2x3, Class C)
# ==============================================================================
def gen_spirit_bath_lantern() -> None:
    c = Canvas(32, 48)
    out = P["kuro"][0]
    rd = P["red"]
    yl = P["yellow"]
    og = P["orange"]
    kw = P["kawara"]
    st = P["stone"]

    # Ground shadow
    c.rect(6, 45, 27, 46, out)
    c.set(27, 44, out)

    # 1) Carved granite pedestal base (x=5..26, y=38..45)
    c.box(5, 40, 26, 45, out)
    c.rect(6, 41, 25, 42, st[4])
    c.hline(10, 21, 41, P["rooftile"][5])
    c.hline(6, 25, 42, st[5])
    c.rect(6, 43, 25, 44, st[2])
    c.vline(24, 43, 44, st[1])
    c.set(6, 41, P["moss"][3])
    c.set(7, 42, P["moss"][2])
    c.set(24, 44, P["moss"][2])

    c.box(8, 37, 23, 40, out)
    c.hline(9, 22, 38, P["rooftile"][4])
    c.hline(9, 22, 39, st[2])

    # 2) Vermilion lacquer pillar & ornate gold-trimmed cloud brackets (y=30..37)
    c.rect(13, 30, 18, 37, rd[2])
    c.vline(13, 30, 37, rd[0])
    c.vline(14, 30, 37, rd[3])
    c.vline(17, 30, 37, rd[1])
    c.vline(18, 30, 37, rd[0])
    c.hline(13, 18, 36, yl[3])
    c.set(14, 36, yl[5])
    for sx, d in [(12, -1), (19, 1)]:
        c.vline(sx, 30, 34, rd[2])
        c.set(sx + d, 30, yl[4])
        c.set(sx + d, 31, rd[3])
        c.set(sx + d, 32, rd[0])
        c.set(sx, 35, rd[0])

    # Hanging gold tassel & bell (y=31..35)
    c.hline(15, 16, 31, yl[5])
    c.hline(15, 16, 32, rd[4])
    c.vline(15, 33, 34, yl[4])
    c.vline(16, 33, 34, yl[3])

    # 3) Grand Spirited-Away crimson-and-gold glowing lantern housing (x=5..26, y=13..30)
    c.box(5, 28, 26, 30, rd[0])
    c.hline(6, 25, 29, rd[2])
    for gx in (6, 11, 15, 16, 20, 25):
        c.set(gx, 29, yl[4])

    c.box(6, 13, 25, 15, rd[0])
    c.hline(7, 24, 14, rd[3])
    for gx in (7, 12, 19, 24):
        c.set(gx, 14, yl[4])

    for y in range(15, 28):
        inset = 1 if y in (15, 27) else 0
        lx, rx = 6 + inset, 25 - inset
        c.set(lx, y, rd[0])
        c.set(rx, y, rd[0])
        c.set(lx + 1, y, rd[3])
        c.set(rx - 1, y, rd[2])
        for x in range(lx + 2, rx - 1):
            dist = math.hypot((x - 15.5) / 7.5, (y - 21.0) / 5.8)
            if dist < 0.38:
                col = P["cream"][6]
            elif dist < 0.68:
                col = yl[5]
            elif dist < 0.90:
                col = yl[4] if y < 23 else og[4]
            else:
                col = og[3]
            if y in (18, 24) and dist >= 0.42:
                col = og[3] if dist < 0.8 else rd[3]
            c.set(x, y, col)

    for gx in (7, 24):
        c.set(gx, 16, yl[4])
        c.set(gx, 26, yl[4])

    # Authentic wavy dark-crimson '♨' bathhouse crest glowing at center
    draw_onsen_mark(c, 16, 18, rd[0], rd[1])

    # 4) Grand sweeping 3/4 dark-kawara & gold hipped temple roof (x=2..29, y=1..13)
    c.hline(15, 16, 1, yl[5])
    c.rect(14, 2, 17, 3, yl[4])
    c.set(15, 2, P["cream"][6])
    c.hline(13, 18, 4, yl[2])

    roof_spans = [
        (5, 11, 20),
        (6, 9, 22),
        (7, 8, 23),
        (8, 6, 25),
        (9, 4, 27),
        (10, 2, 29),
        (11, 2, 29),
    ]
    for ry, rx1, rx2 in roof_spans:
        c.set(rx1, ry, out)
        c.set(rx2, ry, out)
        for x in range(rx1 + 1, rx2):
            if ry == 5:
                col = kw[4]
            elif ry == 11:
                col = rd[3]
            else:
                rib = (x % 3 == 0)
                if x < 16:
                    col = kw[5] if rib else kw[3]
                else:
                    col = kw[3] if rib else kw[1]
            c.set(x, ry, col)

    c.hline(11, 20, 5, yl[3])
    c.set(12, 5, yl[5])
    c.line(11, 5, 4, 10, yl[3])
    c.line(20, 5, 27, 10, yl[2])
    for cx1, cx2, bell_x in [(2, 4, 3), (27, 29, 28)]:
        c.hline(cx1, cx2, 9, yl[4])
        c.set(bell_x, 8, yl[5])
        c.set(bell_x, 12, yl[4])
        c.set(bell_x, 13, yl[5])

    c.hline(5, 26, 12, rd[1])
    c.hline(8, 23, 12, og[3])
    c.hline(12, 19, 12, yl[4])

    c.save("jp-j06-spirit-bath-lantern")


# ==============================================================================
# 6. jp-j06-spirit-herb-cabinet (48x48, 3x3, Class A)
# ==============================================================================
def gen_spirit_herb_cabinet() -> None:
    c = Canvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    out = dw[0]

    # Ground shadow (strictly horizontal/vertical Class A cabinet footprint)
    c.rect(4, 45, 45, 47, P["kuro"][0])
    c.vline(45, 11, 46, P["kuro"][0])

    # Main rectangular cabinet outer box (x=3..44, y=4..45) — ZERO trapezoid, ZERO side face
    c.box(3, 4, 44, 45, out)

    # 1) Class A 3/4 Top Plane (x=4..43, y=5..10 — 6px flat cedar top + 1px front edge + 1px cornice shadow)
    for y in range(5, 10):
        tone = cd[3] if y < 7 else cd[4]
        c.hline(4, 43, y, tone)
    c.hline(5, 42, 7, wd[3])
    c.hline(4, 43, 10, cd[5])
    c.hline(4, 43, 11, dw[1])
    c.hline(4, 43, 12, out)

    # Herbal apothecary props resting ON TOP of the 3/4 cabinet top
    c.box(7, 3, 11, 8, P["midori"][1])
    c.rect(8, 4, 10, 7, P["midori"][4])
    c.vline(8, 4, 7, P["midori"][6])
    c.hline(8, 10, 2, cd[4])

    c.box(13, 4, 17, 8, P["stone"][1])
    c.rect(14, 5, 16, 7, P["white"][5])
    c.set(15, 6, P["red"][3])
    c.hline(14, 16, 3, P["red"][2])

    c.box(21, 5, 32, 8, wd[1])
    c.rect(22, 6, 31, 7, P["straw"][3])
    c.hline(22, 31, 5, P["straw"][4])
    for hx, hy, hcol in [
        (23, 4, P["moss"][3]), (24, 3, P["moss"][4]), (25, 4, P["foliage"][3]),
        (26, 3, P["moss"][4]), (27, 4, P["orange"][4]), (28, 3, P["orange"][5]),
        (29, 4, P["moss"][3]), (30, 4, P["orange"][3]),
    ]:
        c.set(hx, hy, hcol)

    c.box(35, 5, 41, 8, P["stone"][0])
    c.rect(36, 6, 40, 7, P["stone"][3])
    c.hline(36, 40, 5, P["stone"][5])
    c.line(39, 5, 41, 2, cd[4])

    # 2) Front Vertical Apothecary Drawer Wall (x=4..43, y=13..42)
    c.rect(4, 13, 43, 42, dw[1])
    c.rect(4, 13, 5, 42, wd[2])
    c.rect(42, 13, 43, 42, wd[1])
    c.rect(23, 13, 24, 42, wd[2])

    col_xs = [6, 12, 18, 25, 31, 37]
    row_ys = [13, 19, 25, 31, 37]
    wood_tones = [
        (wd[4], wd[3]), (cd[3], cd[2]), (fw[3], fw[2]),
        (wd[3], wd[2]), (cd[4], cd[3]), (fw[2], fw[1]),
    ]
    ajar_drawers = {(1, 1): P["moss"][4], (4, 2): P["red"][4], (2, 3): P["yellow"][4]}

    for r_idx, dy in enumerate(row_ys):
        if r_idx < 4:
            c.hline(6, 41, dy + 5, out)
        for c_idx, dx in enumerate(col_xs):
            hi_col, body_col = wood_tones[(r_idx * 5 + c_idx * 2) % len(wood_tones)]
            c.rect(dx, dy, dx + 4, dy + 4, body_col)
            c.hline(dx, dx + 4, dy, hi_col)
            c.vline(dx + 4, dy, dy + 4, dw[2])
            if c_idx not in (2, 5):
                c.vline(dx + 5, dy, dy + 4, out)

            if (c_idx, r_idx) in ajar_drawers:
                herb_col = ajar_drawers[(c_idx, r_idx)]
                c.hline(dx, dx + 4, dy, dw[0])
                c.hline(dx + 1, dx + 3, dy + 1, herb_col)
                c.rect(dx, dy + 2, dx + 4, dy + 5, hi_col)
                c.hline(dx + 1, dx + 2, dy + 3, P["cream"][6])
                c.set(dx + 3, dy + 4, P["yellow"][4])
                c.hline(dx, dx + 4, dy + 6, out)
            else:
                c.set(dx + 1, dy + 1, P["cream"][6])
                c.set(dx + 1, dy + 2, P["cream"][4])
                c.set(dx + 3, dy + 2, P["yellow"][4])
                c.set(dx + 3, dy + 3, dw[0])

    # 3) Base plinth & corner bracket feet (y=43..45)
    c.hline(4, 43, 42, out)
    c.rect(4, 43, 43, 44, wd[2])
    c.hline(4, 43, 43, wd[3])
    c.rect(10, 44, 37, 45, P["kuro"][0])
    c.rect(4, 44, 9, 45, wd[1])
    c.rect(38, 44, 43, 45, wd[1])

    # 4) Hanging aromatic cloth herb sachets & dried herb bunches
    c.set(4, 13, P["yellow"][4])
    c.line(4, 14, 2, 16, P["straw"][3])
    c.rect(1, 17, 3, 22, P["moss"][2])
    c.vline(2, 17, 23, P["moss"][4])
    c.set(1, 23, P["foliage"][3])
    c.set(3, 23, P["moss"][3])
    c.hline(1, 3, 17, P["red"][3])

    c.set(5, 16, P["red"][3])
    c.rect(3, 18, 6, 22, P["kinari"][4])
    c.rect(4, 19, 5, 21, P["cream"][6])
    c.hline(4, 5, 17, P["red"][3])

    c.set(43, 13, P["yellow"][4])
    c.hline(43, 44, 15, P["red"][3])
    c.rect(42, 16, 45, 20, P["kinari"][4])
    c.rect(43, 17, 44, 19, P["cream"][5])

    c.vline(45, 15, 18, P["straw"][3])
    c.hline(44, 46, 19, P["red"][3])
    c.rect(44, 20, 46, 25, P["moss"][2])
    c.vline(45, 20, 26, P["moss"][4])
    c.set(44, 26, P["orange"][4])
    c.set(46, 25, P["maple"][4])

    c.save("jp-j06-spirit-herb-cabinet")


# ==============================================================================
# 7. jp-j06-broken-noren-inn (48x32, 3x2, Class C)
# ==============================================================================
def gen_broken_noren_inn() -> None:
    c = Canvas(48, 32)
    out = P["kuro"][0]
    wd = P["wood"]
    dw = P["darkwood"]
    kw = P["kawara"]
    nv = P["navy"]
    fg = P["flagstone"]

    # Ground shadow & mossy stone threshold slab (x=4..44, y=26..30)
    c.rect(5, 29, 45, 30, out)
    c.box(4, 26, 43, 29, out)
    c.rect(5, 27, 42, 28, fg[3])
    c.hline(5, 42, 27, fg[4])
    c.line(22, 26, 24, 29, out)
    c.hline(6, 9, 27, P["moss"][3])
    c.hline(36, 41, 28, P["moss"][2])

    # Eerie dark interior doorway void (x=8..39, y=8..26)
    c.rect(8, 8, 39, 26, out)
    c.rect(10, 9, 37, 25, P["ink"][0])
    c.vline(28, 12, 25, P["pavement"][0])
    c.hline(20, 36, 21, P["pavement"][0])

    # Crooked derailed wooden lattice shutter leaning on left side of doorway
    for y in range(10, 27):
        shift = (y - 10) // 5
        lx, rx = 8 + shift, 17 + shift
        c.set(lx, y, wd[3])
        c.set(rx, y, wd[2])
        if y in (10, 15, 20, 26):
            c.hline(lx, rx, y, wd[3])
        else:
            for gx in range(lx + 2, rx, 2):
                if not (16 <= y <= 19 and gx == lx + 4):
                    c.set(gx, y, wd[1] if y > 18 else wd[2])

    # Heavy weathered cedar portal pillars & lintel beam
    for px in (4, 40):
        c.box(px, 8, px + 3, 27, dw[0])
        c.vline(px + 1, 8, 26, wd[3])
        c.vline(px + 2, 8, 26, wd[2])
        c.rect(px, 25, px + 3, 27, P["stone"][2])
        c.hline(px, px + 3, 25, P["stone"][4])
    c.rect(5, 7, 42, 8, wd[2])
    c.hline(5, 42, 8, dw[0])

    # 3/4 Sloped dark kawara-tiled canopy eave (x=2..45, y=1..7)
    for ry in range(1, 7):
        inset = (6 - ry) // 2
        x1, x2 = 2 + inset, 45 - inset
        c.set(x1, ry, out)
        c.set(x2, ry, out)
        for x in range(x1 + 1, x2):
            if ry == 1:
                col = kw[5]
            elif ry == 6:
                col = kw[1]
            else:
                col = kw[4] if (x % 3 == 0) else kw[2]
            c.set(x, ry, col)

    c.rect(16, 3, 18, 5, dw[0])
    c.set(17, 6, out)
    for mx, my in [(8, 2), (9, 2), (10, 3), (27, 4), (28, 4), (29, 5)]:
        c.set(mx, my, P["moss"][3 if my < 4 else 2])

    # Faded torn '♨' indigo noren curtain hung on sagging bamboo rod
    c.hline(10, 39, 9, P["straw"][3])
    c.hline(17, 32, 10, P["straw"][2])

    panel1_bots = [17, 18, 16, 18, 19, 17, 15, 16]
    for i, x in enumerate(range(12, 20)):
        by = panel1_bots[i]
        for y in range(10, by + 1):
            col = nv[3] if x in (12, 13) else nv[2]
            if y == by:
                col = P["tile"][3]
            c.set(x, y, col)

    panel2_bots = [21, 22, 22, 20, 19, 21, 22, 22, 20]
    for i, x in enumerate(range(21, 30)):
        by = panel2_bots[i]
        for y in range(10, by + 1):
            col = nv[2] if (x + y) % 5 != 0 else P["tile"][2]
            if y == 10:
                col = nv[1]
            if y == by:
                col = P["tile"][4]
            c.set(x, y, col)

    # Authentic wavy '♨' mark on center noren panel
    draw_onsen_mark(c, 25, 11, P["cream"][5], P["cream"][3])

    panel3_bots = [20, 21, 18, 14, 19, 20, 18, 17]
    for i, x in enumerate(range(31, 39)):
        by = panel3_bots[i]
        for y in range(10, by + 1):
            col = nv[2] if x < 36 else nv[1]
            if (x, y) in [(35, 12), (36, 13), (36, 14)]:
                col = P["moss"][2]
            if y == by:
                col = P["tile"][3]
            c.set(x, y, col)

    # Creeping wild ivy climbing right pillar, canopy roof, and drooping beside noren
    ivy_clusters = [
        (43, 27), (44, 26), (42, 25), (41, 23), (42, 21), (40, 19), (41, 17),
        (42, 15), (41, 13), (40, 11), (39, 9), (38, 7), (36, 5), (34, 4),
        (37, 3), (40, 4), (42, 5), (38, 10), (37, 12),
    ]
    for ix, iy in ivy_clusters:
        c.set(ix, iy, P["foliage"][2])
        c.set(ix + 1, iy, P["foliage"][4])
        c.set(ix, iy - 1, P["foliage"][5] if (ix + iy) % 2 == 0 else P["moss"][3])
    draw_fern_clump(c, 6, 28, scale=1)
    draw_fern_clump(c, 43, 28, scale=1)

    c.save("jp-j06-broken-noren-inn")


# ==============================================================================
# 8. jp-j06-sulfur-rock-crust (48x32, 3x2, Class C)
# ==============================================================================
def gen_sulfur_rock_crust() -> None:
    c = Canvas(48, 32)
    out = P["kuro"][0]
    asph = P["asphalt"]
    pv = P["pavement"]
    st = P["stone"]
    yl = P["yellow"]
    sw = P["straw"]

    # Ground shadow under volcanic boulder mound
    c.ellipse(25, 25, 21, 6, out)

    # Multi-tiered chiseled volcanic basalt boulder mound in 3/4 view (y=9..29)
    draw_rock_34(c, 23, 13, 10, 4, 9, asph, out, seed=5, red_stain=True)
    draw_rock_34(c, 11, 18, 7, 3, 8, pv, out, seed=11, red_stain=True)
    draw_rock_34(c, 36, 18, 8, 3, 8, asph, out, seed=17, red_stain=True)
    draw_rock_34(c, 21, 21, 9, 3, 8, pv, out, seed=23, red_stain=True)
    draw_rock_34(c, 32, 22, 6, 3, 7, st, out, seed=29, red_stain=True)

    # Primary steaming sulfur fumarole crater mouth (x=17..27, y=15..22)
    c.ellipse(22, 18.5, 5.5, 3.2, yl[2])
    c.ellipse(22, 18.5, 4.5, 2.5, yl[4])
    for sx, sy in [(18, 17), (19, 16), (21, 16), (24, 16), (26, 17), (19, 20), (22, 21), (25, 20)]:
        c.set(sx, sy, yl[5])
    for sx, sy in [(17, 19), (20, 21), (26, 19), (27, 18)]:
        c.set(sx, sy, P["moss"][5])
    c.rect(20, 18, 24, 19, out)
    c.hline(21, 23, 19, P["brick"][2])
    c.set(22, 18, P["orange"][3])

    # Secondary fumarole fissure on right boulder
    c.ellipse(36.5, 19.5, 3.8, 2.2, yl[3])
    c.ellipse(36.5, 19.5, 2.8, 1.5, yl[5])
    c.rect(35, 19, 38, 20, out)
    c.set(36, 19, P["orange"][2])

    # Sulfur crystal veins & mineral crust trickling down front rock crevices
    sulfur_veins = [
        (21, 22, yl[4]), (21, 23, yl[5]), (22, 23, yl[3]), (22, 24, sw[4]), (22, 25, yl[3]),
        (23, 26, yl[2]), (14, 20, yl[4]), (15, 21, yl[5]), (15, 22, yl[3]), (14, 23, sw[3]),
        (35, 21, yl[4]), (36, 22, yl[5]), (36, 23, yl[3]), (37, 24, sw[4]),
        (28, 17, yl[4]), (29, 18, yl[3]),
    ]
    for sx, sy, scol in sulfur_veins:
        c.set(sx, sy, scol)

    for rx, ry in [(8, 24), (9, 25), (17, 27), (18, 28), (39, 25), (40, 24)]:
        c.set(rx, ry, P["rooftile"][2])

    # Hazy geothermal mist / sulfur vapor venting upward from both fumaroles
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    draw_steam_puff(c, 22, 15, 3, 2, wh[5], cr[5], cw[3])
    draw_steam_puff(c, 21, 11, 4, 3, wh[6], cr[6], cw[3])
    draw_steam_puff(c, 23, 6, 4, 3, wh[6], wh[5], cw[4])
    draw_steam_puff(c, 21, 2, 3, 2, wh[6], wh[4], cw[3])

    draw_steam_puff(c, 37, 16, 2, 2, wh[5], cr[5], cw[3])
    draw_steam_puff(c, 38, 12, 3, 2, wh[6], wh[5], cw[3])
    draw_steam_puff(c, 36, 8, 3, 2, wh[6], wh[4], cw[3])

    c.save("jp-j06-sulfur-rock-crust")


# ==============================================================================
# 9. jp-j06-closed-onsen-sign (32x32, 2x2, Class C)
# ==============================================================================
def gen_closed_onsen_sign() -> None:
    c = Canvas(32, 32)
    out = P["kuro"][0]
    wd = P["wood"]
    dw = P["darkwood"]
    st = P["stone"]
    ch = P["cha"]
    sl = P["steel"]

    # Ground shadow
    c.rect(3, 28, 29, 29, out)

    # 1) Two mossy barrier posts (left x=4..8, right x=23..27, y=4..28) with 3/4 post caps
    for px in (4, 23):
        c.box(px - 1, 23, px + 5, 28, out)
        c.hline(px, px + 4, 24, st[4])
        c.rect(px, 25, px + 4, 27, st[2])
        c.set(px, 24, P["moss"][3])
        c.set(px + 3, 25, P["moss"][2])

        c.box(px, 4, px + 4, 24, dw[0])
        c.rect(px + 1, 5, px + 3, 7, P["cedar"][4])
        c.hline(px + 1, px + 3, 7, P["cedar"][5])
        c.vline(px + 1, 8, 23, wd[3])
        c.vline(px + 2, 8, 23, wd[2])
        c.vline(px + 3, 8, 23, wd[1])
        c.set(px + 1, 5, P["moss"][4])
        c.set(px + 2, 5, P["moss"][3])
        c.set(px + 3, 6, P["moss"][2])

    # 2) Weathered rusted hot-spring closure signboard (x=6..25, y=8..20)
    c.box(6, 8, 25, 20, out)
    c.hline(7, 24, 9, sl[3])
    c.set(10, 9, ch[3])
    c.set(19, 9, P["rooftile"][3])
    c.box(7, 10, 24, 19, ch[2])

    # Peeling stained cream-enamel signboard face (x=8..23, y=11..18)
    for y in range(11, 19):
        for x in range(8, 24):
            col = P["cream"][5] if (x + y) % 4 != 0 else P["kinari"][3]
            if y == 18:
                col = P["cream"][3]
            c.set(x, y, col)

    # Rust streaks dripping from corner bolts
    c.set(8, 11, ch[2]); c.vline(8, 12, 14, P["rooftile"][3])
    c.set(23, 11, ch[2]); c.vline(23, 12, 15, P["rooftile"][3])
    c.set(16, 18, ch[3]); c.set(17, 18, P["rooftile"][2])

    # Unmistakable faded crimson '♨' mark clearly legible on left half (x=9..15, y=11..17)
    draw_onsen_mark(c, 12, 11, P["red"][3], P["brick"][3])

    # Faded red '閉' / CLOSED notice stamp box & dark text strokes on right half (x=17..22, y=11..17)
    c.box(17, 11, 21, 14, P["red"][2])
    c.set(19, 12, P["red"][3])
    c.hline(18, 21, 16, P["ink"][2])
    c.hline(18, 20, 17, P["ink"][1])

    # 3) Heavy high-contrast rusted iron chain & padlock sagging across the two posts (y=19..25)
    c.set(5, 19, sl[4]); c.set(6, 20, sl[3])
    c.set(26, 19, sl[4]); c.set(25, 20, sl[3])
    chain_pts = [
        (7, 20), (8, 21), (9, 21), (10, 22), (11, 22), (12, 23), (13, 23),
        (14, 23), (15, 23), (16, 23), (17, 23), (18, 23), (19, 23), (20, 22),
        (21, 22), (22, 21), (23, 21), (24, 20),
    ]
    for idx, (cx, cy) in enumerate(chain_pts):
        link_col = sl[5] if idx % 2 == 0 else ch[3]
        c.set(cx, cy, link_col)
        c.set(cx, cy + 1, sl[1] if idx % 2 == 0 else out)
    # Rusted brass/iron padlock dangling at center of chain (x=15..16, y=24..26)
    c.rect(15, 24, 16, 26, out)
    c.set(15, 25, P["yellow"][4])
    c.set(16, 25, ch[4])

    # 4) Overgrown weeds, tall wild grass blades & dry stalks around post bases
    draw_fern_clump(c, 4, 28, scale=1)
    draw_fern_clump(c, 27, 28, scale=1)
    weed_blades = [
        [(9, 28), (10, 26), (10, 25)],
        [(11, 29), (12, 27), (13, 26)],
        [(20, 29), (19, 27), (18, 26)],
        [(22, 28), (21, 26), (22, 25)],
        [(2, 27), (1, 25), (1, 24)],
        [(29, 27), (30, 25), (30, 24)],
    ]
    for idx, blade in enumerate(weed_blades):
        for step, (wx, wy) in enumerate(blade):
            if idx in (1, 3):
                col = P["straw"][3 if step == 2 else 2]
            else:
                col = P["foliage"][4 if step == 2 else (3 if step == 1 else 2)]
            c.set(wx, wy, col)

    c.save("jp-j06-closed-onsen-sign")


# ==============================================================================
# 10. jp-j06-dark-hall-andon (16x32, 1x2, Class A)
# ==============================================================================
def gen_dark_hall_andon() -> None:
    c = Canvas(16, 32)
    out = P["kuro"][0]
    dw = P["darkwood"]
    wd = P["wood"]
    cr = P["cream"]
    yl = P["yellow"]
    og = P["orange"]

    # Ground shadow + dim warm corridor glow on floor
    c.rect(3, 29, 14, 30, out)
    c.hline(6, 9, 30, P["rooftile"][1])

    # Arched top wooden carrying handle bar (x=4..11, y=2..3)
    c.hline(5, 10, 2, wd[3])
    c.set(4, 3, wd[2])
    c.set(11, 3, wd[2])

    # 1) Class A 3/4 Top Wooden Frame & Recessed Open Lantern Top (x=2..13, y=3..7 — 5px deep!)
    c.box(2, 3, 13, 7, dw[0])
    c.hline(3, 12, 4, wd[3])
    c.vline(3, 4, 6, wd[3])
    c.vline(12, 4, 6, wd[2])
    c.hline(4, 11, 4, dw[1])
    c.hline(4, 11, 5, og[2])
    c.hline(5, 10, 5, og[3])
    c.hline(4, 11, 6, yl[3])
    c.hline(3, 12, 7, P["cedar"][4])
    c.hline(2, 13, 8, dw[0])

    # 2) Front Vertical Andon Frame & Torn Yellowed Washi Paper Body (x=2..13, y=9..23)
    c.box(2, 8, 13, 24, dw[0])
    c.vline(3, 9, 23, wd[2])
    c.vline(12, 9, 23, wd[1])

    for y in range(9, 24):
        for x in range(4, 12):
            dist = math.hypot((x - 7.3) / 3.8, (y - 18.5) / 5.2)
            if dist < 0.32:
                col = cr[6]
            elif dist < 0.58:
                col = yl[5]
            elif dist < 0.85:
                col = og[4] if y >= 18 else cr[4]
            elif y < 14:
                col = P["straw"][3] if (x + y) % 3 != 0 else cr[2]
            else:
                col = cr[3]
            c.set(x, y, col)

    c.hline(4, 11, 13, dw[2])
    c.hline(4, 11, 19, dw[2])
    c.set(7, 18, cr[6])
    c.set(8, 18, yl[5])
    c.set(7, 17, yl[5])

    # Spooky jagged tear / hole in upper-right yellowed washi panel (x=7..11, y=9..12)
    tear_void = [(8, 9), (9, 9), (10, 9), (7, 10), (8, 10), (9, 10), (10, 10), (11, 10), (8, 11), (9, 11), (10, 11)]
    for tx, ty in tear_void:
        c.set(tx, ty, out if tx >= 9 else dw[0])
    c.set(7, 11, cr[4])
    c.set(8, 12, cr[5])
    c.set(9, 12, cr[4])
    c.set(11, 11, P["straw"][4])

    # 3) Lower 3/4 Wooden Oil-Tray Stand & Four Corner Feet (x=2..13, y=24..29)
    c.box(2, 24, 13, 26, dw[0])
    c.hline(3, 12, 25, wd[3])
    c.hline(6, 9, 25, P["rooftile"][4])
    c.rect(2, 27, 4, 29, dw[1])
    c.vline(3, 27, 28, wd[2])
    c.rect(11, 27, 13, 29, dw[1])
    c.vline(12, 27, 28, wd[1])
    c.rect(5, 27, 10, 28, out)

    c.save("jp-j06-dark-hall-andon")


ITEMS = [
    ("jp-j06-ruined-rotenburo", 4, 3, "A"),
    ("jp-j06-abandoned-sento-tb", 4, 3, "A"),
    ("jp-j06-blood-hell-onsen", 4, 3, "A"),
    ("jp-j06-cobalt-hell-onsen", 4, 3, "A"),
    ("jp-j06-spirit-bath-lantern", 2, 3, "C"),
    ("jp-j06-spirit-herb-cabinet", 3, 3, "A"),
    ("jp-j06-broken-noren-inn", 3, 2, "C"),
    ("jp-j06-sulfur-rock-crust", 3, 2, "C"),
    ("jp-j06-closed-onsen-sign", 2, 2, "C"),
    ("jp-j06-dark-hall-andon", 1, 2, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 316
    cell_h = 336
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J06 Onsen, Ryokan & Sento - Batch j06_b09 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 10 + (260 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 86, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 76, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 114, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 114, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j06-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_ruined_rotenburo()
    gen_abandoned_sento_tb()
    gen_blood_hell_onsen()
    gen_cobalt_hell_onsen()
    gen_spirit_bath_lantern()
    gen_spirit_herb_cabinet()
    gen_broken_noren_inn()
    gen_sulfur_rock_crust()
    gen_closed_onsen_sign()
    gen_dark_hall_andon()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
