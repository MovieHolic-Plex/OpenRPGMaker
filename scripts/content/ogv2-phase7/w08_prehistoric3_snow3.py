#!/usr/bin/env python3
"""OGv2 Phase 7 Worker P7-08 — Prehistoric Props & Snow North Buildings (Pure 1-Pass).

Generates 3 `prehistoric` outdoor props + 3 `snow_north` 3/4 architectural buildings
strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (binary alpha 0/255,
pv=0, av=0, pure_black=0, zero English/Latin letters or numerals):
  1. ph-ogv2-megalith-dolmen-gate.png (64x48,  4x3) — Prehistoric moss-topped granite dolmen trilithon
  2. ph-ogv2-hide-tanning-rack.png    (48x32,  3x2) — Lashed wooden frame stretching spotted beast pelt
  3. ph-ogv2-amber-tar-seep.png       (48x32,  3x2) — Bubbling dark-pitch & glowing golden-amber resin pool
  4. sn-ogv2-bld-viking-meadhall.png  (128x112,8x7) — Snow-capped Nordic timber longhouse mead-hall (dx=3..4)
  5. sn-ogv2-bld-igloo-ice-dome.png   (80x64,  5x4) — Spiral-cut snow-brick igloo dome in 3/4 view (dx=2)
  6. sn-ogv2-bld-nordic-sauna.png     (80x80,  5x5) — Frosted pine-log northern sauna cabin (dx=2)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-phase7" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


def rc(name: str, idx: int) -> Color:
    ramp = R[name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for pixel-cluster micro-texture."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) >> 8) & 0xFF


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and locked palette."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        row = self.buf[y]
        for x in range(xa, xb + 1):
            row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            self.buf[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.px(x, y, c)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        if rx <= 0 or ry <= 0:
            return
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.buf for px in row])
        im.save(path, "PNG")


# ---------------------------------------------------------------------------
# Shared Helpers
# ---------------------------------------------------------------------------


def draw_moss_cluster(cv: Canvas, cx: int, cy: int, rx: int, ry: int, seed: int = 1) -> None:
    """Lush layered 3/4 moss cushion with top-left highlight and organic scalloped edge."""
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / max(1.0, rx)
            ny = (y - cy) / max(1.0, ry)
            n = hnoise(x, y, seed) / 255.0
            d = nx * nx + ny * ny - (n - 0.5) * 0.35
            if d <= 1.0:
                if d > 0.78 and ny > 0.1:
                    cv.px(x, y, rc("moss", 0))
                elif nx + ny < -0.55:
                    cv.px(x, y, rc("moss", 5 if n > 0.55 else 4))
                elif nx + ny < 0.05:
                    cv.px(x, y, rc("moss", 3 if n > 0.3 else 4))
                elif nx + ny < 0.55:
                    cv.px(x, y, rc("moss", 2 if n > 0.35 else 1))
                else:
                    cv.px(x, y, rc("moss", 1))


def draw_ember_bowl(cv: Canvas, cx: int, cy: int) -> None:
    """Handmade prehistoric clay ritual bowl (9x7) with 3/4 elliptical rim & glowing embers."""
    # Ground contact shadow
    cv.ellipse(cx + 0.5, cy + 2.5, 4.8, 2.0, rc("ink", 0))
    # Clay body
    for dy in range(-2, 4):
        half_w = 4 if dy <= 1 else (3 if dy == 2 else 2)
        for dx in range(-half_w, half_w + 1):
            x, y = cx + dx, cy + dy
            if abs(dx) == half_w or dy == 3:
                c = rc("brick", 0)
            elif dy == -2:
                c = rc("brick", 5 if dx < 0 else 4)
            elif dx < -1:
                c = rc("brick", 4 if dy <= 0 else 3)
            elif dx <= 1:
                c = rc("brick", 3 if dy <= 1 else 2)
            else:
                c = rc("brick", 2 if dy <= 0 else 1)
            cv.px(x, y, c)
    # 3/4 elliptical bowl interior filled with charcoal & glowing embers
    for dx in range(-3, 4):
        cv.px(cx + dx, cy - 2, rc("brick", 5 if dx <= 0 else 3))
        cv.px(cx + dx, cy - 1, rc("red", 2 if abs(dx) == 3 else 4))
        if abs(dx) <= 2:
            cv.px(cx + dx, cy, rc("orange", 4 if abs(dx) <= 1 else 3))
    cv.px(cx - 1, cy - 1, rc("orange", 5))
    cv.px(cx, cy - 1, rc("yellow", 5))
    cv.px(cx + 1, cy - 1, rc("orange", 4))
    cv.px(cx, cy - 2, rc("yellow", 4))
    # Tiny rising ember sparks
    cv.px(cx - 1, cy - 4, rc("orange", 4))
    cv.px(cx + 1, cy - 3, rc("yellow", 5))


def draw_spiral_sun(cv: Canvas, cx: int, cy: int) -> None:
    """Chiseled Neolithic concentric spiral sun carving with ochre-lit bevels (no letters)."""
    # Outer sun rays (N, S, E, W + diagonals)
    rays = [
        (0, -4), (0, 4), (-4, 0), (4, 0),
        (-3, -3), (3, -3), (-3, 3), (3, 3),
    ]
    for dx, dy in rays:
        cv.px(cx + dx, cy + dy, rc("stone", 1))
        if dx <= 0 and dy <= 0:
            cv.px(cx + dx, cy + dy, rc("orange", 3))
    # Spiral groove + warm ochre/sunlit lower-right bevel catchlight
    spiral_dark = [
        (0, 0), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1),
        (0, -2), (1, -2), (2, -1), (2, 0), (2, 1), (1, 2), (0, 2), (-1, 2), (-2, 1), (-2, 0),
    ]
    for dx, dy in spiral_dark:
        cv.px(cx + dx, cy + dy, rc("stone", 1))
    # Ochre/sunlit inner ridge pixels between spiral turns
    ochre_pts = [(0, -1), (1, -1), (-2, -1), (0, 0), (2, 2), (-1, 3)]
    for dx, dy in ochre_pts:
        cv.px(cx + dx, cy + dy, rc("orange", 4))
    cv.px(cx, cy, rc("yellow", 4))
    cv.px(cx - 1, cy - 2, rc("cream", 4))


def draw_fern_frond(
    cv: Canvas, x0: int, y0: int, dx: float, dy: float, length: int, side_scale: float = 1.0
) -> None:
    """Pinnate prehistoric fern frond radiating from (x0, y0)."""
    px_dir, py_dir = -dy, dx
    for step in range(length):
        t = step / max(1, length - 1)
        bx = round(x0 + dx * step)
        by = round(y0 + dy * step)
        # Central rachis stem
        cv.px(bx, by, rc("foliage", 2 if t < 0.4 else (4 if t < 0.8 else 5)))
        if 1 <= step < length - 1:
            span = max(1, round((1.0 - abs(t - 0.35) * 1.15) * 3.0 * side_scale))
            for s in range(1, span + 1):
                lx = round(bx + px_dir * s - dx * 0.25)
                ly = round(by + py_dir * s - dy * 0.25)
                rx_p = round(bx - px_dir * s - dx * 0.25)
                ry_p = round(by - py_dir * s - dy * 0.25)
                shade = 5 if (s == span and t > 0.45) else (4 if ly <= by else 3)
                cv.px(lx, ly, rc("foliage", shade))
                cv.px(rx_p, ry_p, rc("foliage", max(1, shade - 1)))


def draw_icicles(cv: Canvas, x0: int, x1: int, y_top: int, seed: int = 7) -> None:
    """Crisp hanging icicles along snowy roof eaves."""
    for x in range(x0, x1 + 1):
        h = hnoise(x, y_top, seed)
        if x % 3 == 0:
            ln = 2 + (h % 3)
            for dy in range(ln):
                c = rc("white", 6) if dy == 0 else (rc("glass", 6) if dy < ln - 1 else rc("glass", 4))
                cv.px(x, y_top + dy, c)
        elif x % 3 == 1 and h > 120:
            cv.px(x, y_top, rc("coolwhite", 5))
            cv.px(x, y_top + 1, rc("glass", 5))


# ---------------------------------------------------------------------------
# 1. ph-ogv2-megalith-dolmen-gate.png (64x48, 4x3 tiles)
# ---------------------------------------------------------------------------


def make_ph_megalith_dolmen_gate() -> Canvas:
    cv = Canvas(64, 48)

    # 1. Ground stone threshold apron & cast shadow (y=36..46)
    for y in range(36, 47):
        for x in range(4, 61):
            nx = (x - 32.0) / 28.0
            ny = (y - 41.0) / 5.5
            n = hnoise(x, y, 11) / 255.0
            d = nx * nx + ny * ny - (n - 0.5) * 0.2
            if d <= 1.0:
                # Portal threshold flagstones in center, packed earth & cast shadow on right
                if 21 <= x <= 42 and 37 <= y <= 44:
                    if y in (37, 44) or x in (21, 31, 42):
                        cv.px(x, y, rc("flagstone", 1))
                    else:
                        cv.px(x, y, rc("flagstone", 4 if (x + y) % 5 != 0 else 3))
                elif x > 38 and y >= 39:
                    cv.px(x, y, rc("ink", 0) if d < 0.7 else rc("soil", 0))
                else:
                    cv.px(x, y, rc("soil", 2 if n > 0.45 else 1))

    # Small mossy base stones behind/beside orthostats
    draw_moss_cluster(cv, 19, 41, 4, 2, seed=21)
    draw_moss_cluster(cv, 44, 41, 4, 2, seed=22)

    # 2. Two massive upright granite orthostat pillars:
    # Left orthostat (x=8..23, y=15..41), Right orthostat (x=40..55, y=15..41)
    for side, (px0, px1, seed) in enumerate([(8, 23, 31), (40, 55, 32)]):
        for y in range(15, 42):
            taper = 1 if y < 19 else 0
            x_left = px0 + taper + (1 if (y in (15, 41)) else 0)
            x_right = px1 - taper - (1 if (y in (15, 41)) else 0)
            for x in range(x_left, x_right + 1):
                n = hnoise(x, y, seed)
                # Outline & under-capstone shadow
                if x == x_left or y == 41:
                    c = rc("stone", 0)
                elif x == x_right:
                    c = rc("ink", 0)
                elif y <= 18:
                    # Deep overhang shadow cast by massive capstone
                    c = rc("ink", 0) if y <= 16 else rc("stone", 1)
                elif x <= x_left + 2:
                    # Left sunlit chiseled bevel
                    c = rc("stone", 5 if n > 110 else 4)
                elif x >= x_right - 2:
                    # Right shaded bevel
                    c = rc("stone", 1 if n > 80 else 0)
                else:
                    # Broad granite front face with horizontal fracture lines & mineral grain
                    if y in (26, 35) and n > 95:
                        c = rc("stone", 1)
                    elif n > 210:
                        c = rc("stone", 4)
                    elif n < 45:
                        c = rc("flagstone", 2)
                    else:
                        c = rc("stone", 3 if side == 0 or x < (x_left + x_right) // 2 else 2)
                cv.px(x, y, c)

        # Spiral sun petroglyphs carved onto each orthostat front face
        cx_carve = (px0 + px1) // 2
        draw_spiral_sun(cv, cx_carve, 28)

    # Inner portal arch soffit shadow right under lintel (x=23..40, y=17..20)
    for y in range(17, 21):
        for x in range(23, 41):
            if y <= 18 or (y == 19 and (x <= 26 or x >= 37)) or (y == 20 and x in (24, 39)):
                cv.px(x, y, rc("ink", 0))

    # 3. Massive prehistoric granite capstone lintel (x=3..60, y=2..18)
    # 3/4 Top plane: y=2..11 (10px deep broad boulder plateau!), Front vertical cliff: y=12..18
    for y in range(2, 19):
        # Organic megalithic silhouette wider in middle rows
        if y == 2:
            x0, x1 = 12, 51
        elif y == 3:
            x0, x1 = 8, 55
        elif y == 4:
            x0, x1 = 5, 58
        elif y <= 14:
            x0, x1 = 3 + (1 if y in (5, 14) else 0), 60 - (1 if y in (5, 14) else 0)
        elif y <= 16:
            x0, x1 = 4, 59
        elif y == 17:
            x0, x1 = 5, 58
        else:
            x0, x1 = 7, 56

        for x in range(x0, x1 + 1):
            n = hnoise(x, y, 55)
            is_edge = x in (x0, x1) or y == 2 or (y == 3 and (x <= 11 or x >= 52))
            if is_edge:
                c = rc("stone", 0) if y <= 11 else rc("ink", 0)
            elif y <= 11:
                # 3/4 Top granite plane — sunlit top-left to mid-stone right
                grad = (x - 3) / 57.0 * 0.55 + (y - 2) / 10.0 * 0.45
                if y == 11:
                    # Crisp sunlit front brow ridge before vertical drop
                    c = rc("stone", 6 if x < 42 else 5)
                elif grad < 0.35:
                    c = rc("stone", 6 if n > 100 else 5)
                elif grad < 0.70:
                    c = rc("stone", 5 if n > 120 else 4)
                else:
                    c = rc("stone", 4 if n > 90 else 3)
                # Natural weathered granite fissure cracks on top plane
                if (x + y * 2) in (34, 35) and 4 <= y <= 9:
                    c = rc("stone", 2)
                elif (x - y) == 38 and 5 <= y <= 10:
                    c = rc("stone", 2)
            elif y == 18:
                c = rc("ink", 0)
            else:
                # Thick rugged chiseled front cliff face of capstone (y=12..17)
                facet = ((x // 9) + (1 if y > 14 else 0)) % 3
                if y == 17:
                    c = rc("stone", 1 if n > 80 else 0)
                elif x < 14:
                    c = rc("stone", 4 if n > 90 else 3)
                elif x > 48:
                    c = rc("stone", 2 if n > 100 else 1)
                else:
                    base_idx = 3 if facet != 2 else 2
                    c = rc("stone", base_idx + (1 if (y == 12 and n > 110) else 0))
            cv.px(x, y, c)

    # Central ancient solar-spiral emblem carved into capstone front brow (x=31, y=14)
    for dx in range(-3, 4):
        for dy in range(-2, 3):
            dist = abs(dx) + abs(dy)
            if dist == 3 or (abs(dx) == 2 and abs(dy) == 1):
                cv.px(31 + dx, 14 + dy, rc("stone", 1))
    cv.hline(30, 32, 13, rc("orange", 4))
    cv.px(31, 14, rc("yellow", 4))
    cv.px(32, 14, rc("stone", 1))
    cv.hline(30, 32, 15, rc("cream", 4))

    # 4. Thick prehistoric moss blanket across top of capstone + hanging moss tendrils
    draw_moss_cluster(cv, 15, 6, 9, 4, seed=71)
    draw_moss_cluster(cv, 30, 5, 7, 3, seed=72)
    draw_moss_cluster(cv, 47, 7, 9, 4, seed=73)
    # Moss draping over the front brow edge (y=11..15)
    for mx, mlen in [(11, 3), (12, 4), (13, 2), (16, 3), (46, 3), (47, 4), (48, 2), (51, 2)]:
        for dy in range(mlen):
            cv.px(mx, 11 + dy, rc("moss", 4 if dy == 0 else (3 if dy == 1 else 1)))

    # 5. Twin clay ember bowls flanking the dolmen base
    draw_ember_bowl(cv, 9, 41)
    draw_ember_bowl(cv, 54, 41)

    return cv


# ---------------------------------------------------------------------------
# 2. ph-ogv2-hide-tanning-rack.png (48x32, 3x2 tiles)
# ---------------------------------------------------------------------------


def make_ph_hide_tanning_rack() -> Canvas:
    cv = Canvas(48, 32)

    # 1. Compacted earth & stone ground work area + cast shadows (y=22..30)
    for y in range(22, 31):
        for x in range(3, 46):
            nx = (x - 24.0) / 21.5
            ny = (y - 26.5) / 4.5
            n = hnoise(x, y, 101) / 255.0
            if nx * nx + ny * ny <= 1.0 + (n - 0.5) * 0.2:
                if y >= 25 and 6 <= x <= 34:
                    cv.px(x, y, rc("soil", 0) if y in (26, 27) else rc("soil", 1))
                else:
                    cv.px(x, y, rc("soil", 2 if n > 0.45 else 1))

    # Rear diagonal support prop-poles (giving unmistakable 3/4 depth behind the tilted rack)
    for x_top, x_bot in [(10, 14), (28, 33)]:
        cv.line(x_top, 5, x_bot, 24, rc("wood", 1))
        cv.line(x_top + 1, 5, x_bot + 1, 24, rc("wood", 3))
        cv.px(x_bot + 1, 24, rc("ink", 0))

    # 2. Tilted lashed sapling frame:
    # Left upright pole: (6,3) -> (4,27), Right upright pole: (31,3) -> (29,27)
    # Upper crossbeam (3px thick showing 3/4 top + front): y=3..5, x=2..35
    # Lower crossbeam: y=23..24, x=1..33
    for step in range(25):
        y = 3 + step
        lx = 6 - (step // 9)
        rx = 31 - (step // 9)
        # Left sapling pole (3px wide with bark shadow & top-left highlight)
        cv.px(lx - 1, y, rc("wood", 0))
        cv.px(lx, y, rc("cedar", 5 if step % 5 != 0 else 4))
        cv.px(lx + 1, y, rc("wood", 3))
        cv.px(lx + 2, y, rc("wood", 0))
        # Right sapling pole
        cv.px(rx - 1, y, rc("wood", 0))
        cv.px(rx, y, rc("cedar", 4 if step % 5 != 0 else 3))
        cv.px(rx + 1, y, rc("wood", 2))
        cv.px(rx + 2, y, rc("wood", 0))

    # Upper horizontal sapling cross-pole (y=3..5, x=2..35) with 3/4 sunlit top edge
    cv.hline(3, 34, 2, rc("wood", 0))
    cv.hline(2, 35, 3, rc("cedar", 6))  # 3/4 top plane of upper pole
    cv.hline(2, 35, 4, rc("cedar", 4))
    cv.hline(3, 34, 5, rc("wood", 1))
    # Lower horizontal cross-pole (y=23..25, x=1..33)
    cv.hline(2, 32, 22, rc("wood", 0))
    cv.hline(1, 33, 23, rc("cedar", 5))
    cv.hline(1, 33, 24, rc("wood", 3))
    cv.hline(2, 32, 25, rc("wood", 0))

    # Rawhide/sinew X-lashings at all 4 pole intersections
    for jx, jy in [(6, 4), (31, 4), (4, 23), (29, 23)]:
        cv.rect(jx - 1, jy - 1, jx + 2, jy + 1, rc("straw", 3))
        cv.px(jx - 1, jy - 1, rc("cream", 5))
        cv.px(jx + 1, jy, rc("cream", 4))
        cv.px(jx, jy - 1, rc("straw", 5))
        cv.px(jx + 2, jy + 1, rc("wood", 1))

    # 3. Taut sinew cords radiating from frame to stretched hide tabs
    cords = [
        (8, 5, 11, 8),     # top-left leg
        (18, 5, 18, 7),    # neck top
        (29, 5, 25, 8),    # top-right leg
        (6, 13, 10, 13),   # mid-left flank
        (29, 13, 25, 13),  # mid-right flank
        (6, 22, 10, 19),   # bottom-left leg
        (17, 22, 17, 20),  # tail tab
        (28, 22, 24, 19),  # bottom-right leg
    ]
    for x0, y0, x1, y1 in cords:
        cv.line(x0, y0, x1, y1, rc("cream", 5))
        cv.px(x0, y0, rc("straw", 4))

    # 4. Stretched spotted beast pelt (x=9..26, y=7..20)
    for y in range(7, 21):
        for x in range(9, 27):
            cx_h = 17.5 - (y - 13.5) * 0.08
            dx = x - cx_h
            dy = y - 13.5
            # Scalloped beast-hide silhouette: pinched waist, stretched corner leg tabs + neck/tail
            in_body = abs(dx) <= 5.8 and abs(dy) <= 5.2
            in_tl_leg = -8.0 <= dx <= -4.5 and -6.2 <= dy <= -3.2
            in_tr_leg = 4.5 <= dx <= 8.0 and -6.2 <= dy <= -3.2
            in_bl_leg = -8.0 <= dx <= -4.5 and 3.2 <= dy <= 6.2
            in_br_leg = 4.5 <= dx <= 8.0 and 3.2 <= dy <= 6.2
            in_neck = abs(dx) <= 2.2 and -6.6 <= dy <= -4.5
            in_tail = abs(dx) <= 1.6 and 4.5 <= dy <= 6.6
            # Concave scalloped cutouts at top/bottom/sides
            cut_side = abs(dx) > 4.6 and abs(dy) < 2.6
            cut_top = abs(dx) > 2.4 and abs(dx) < 4.6 and dy < -4.4
            cut_bot = abs(dx) > 1.8 and abs(dx) < 4.6 and dy > 4.4

            if (in_body or in_tl_leg or in_tr_leg or in_bl_leg or in_br_leg or in_neck or in_tail) and not (
                cut_side or cut_top or cut_bot
            ):
                # Check if boundary of hide for crisp pale-rawhide / dark-leather edge
                is_rim = abs(dx) > 4.2 or abs(dy) > 4.2
                if abs(dx) > 6.8 or abs(dy) > 5.8:
                    c = rc("wood", 1)
                elif is_rim:
                    c = rc("cream", 5 if dy < 0 else 3)
                else:
                    # Golden-tawny fur gradient
                    if dx + dy < -2.5:
                        c = rc("cedar", 6)
                    elif dx + dy < 2.5:
                        c = rc("floorwood", 5 if (x + y) % 3 != 0 else 4)
                    else:
                        c = rc("cedar", 4 if dx < 2 else 3)
                cv.px(x, y, c)

    # Dark rosette spots on beast pelt + dorsal stripe
    for y in range(9, 19):
        cv.px(17 if y < 15 else 16, y, rc("wood", 2))
    rosettes = [(13, 10), (21, 10), (14, 14), (20, 14), (13, 17), (21, 17), (17, 12)]
    for rx, ry in rosettes:
        cv.px(rx, ry, rc("orange", 3))
        cv.px(rx - 1, ry, rc("darkwood", 1))
        cv.px(rx + 1, ry, rc("darkwood", 1))
        cv.px(rx, ry - 1, rc("darkwood", 2))
        cv.px(rx, ry + 1, rc("wood", 1))

    # 5. Ochre clay pot on right foreground (x=36..45, y=18..28) with 3/4 open mouth
    cv.ellipse(41.0, 27.5, 5.0, 2.0, rc("ink", 0))
    for y in range(19, 28):
        ry_off = y - 23
        hw = 4 if abs(ry_off) <= 2 else 3
        for x in range(41 - hw, 41 + hw + 1):
            if x in (41 - hw, 41 + hw) or y == 27:
                c = rc("brick", 0)
            elif x < 40:
                c = rc("brick", 5 if y <= 22 else 4)
            elif x <= 42:
                c = rc("brick", 3)
            else:
                c = rc("brick", 2 if y <= 23 else 1)
            cv.px(x, y, c)
    # 3/4 elliptical pot rim + red/orange ochre pigment inside
    cv.ellipse(41.0, 19.5, 4.2, 1.8, rc("brick", 5))
    cv.ellipse(41.0, 19.5, 3.0, 1.1, rc("red", 3))
    cv.px(40, 19, rc("orange", 4))
    cv.px(41, 19, rc("red", 4))
    cv.px(42, 20, rc("orange", 3))
    # Ochre drip on front lip + bone stirring stick protruding top-right
    cv.px(40, 21, rc("red", 4))
    cv.px(40, 22, rc("orange", 3))
    cv.line(42, 19, 45, 15, rc("cream", 5))
    cv.px(45, 15, rc("cream", 6))

    # 6. Flat stone slab & two curved bone scrapers (x=27..36, y=25..30)
    cv.ellipse(31.5, 27.5, 4.8, 2.3, rc("stone", 1))
    cv.ellipse(31.5, 27.0, 4.2, 1.8, rc("stone", 4))
    # First bone scraper (rib-blade with leather grip)
    cv.line(28, 28, 33, 25, rc("cream", 6))
    cv.line(28, 29, 33, 26, rc("cream", 3))
    cv.px(28, 28, rc("wood", 3))
    cv.px(29, 28, rc("wood", 4))
    # Second bone scapula scraper beside it
    cv.rect(32, 28, 35, 29, rc("cream", 5))
    cv.px(35, 28, rc("orange", 3))  # ochre residue on scraper edge
    cv.px(32, 29, rc("kinari", 1))

    return cv


# ---------------------------------------------------------------------------
# 3. ph-ogv2-amber-tar-seep.png (48x32, 3x2 tiles)
# ---------------------------------------------------------------------------


def make_ph_amber_tar_seep() -> Canvas:
    cv = Canvas(48, 32)

    # 1. Warm rock basin rim & earthy outer apron (3/4 elliptical crater)
    for y in range(3, 31):
        for x in range(2, 46):
            nx = (x - 24.0) / 21.5
            ny = (y - 17.0) / 13.0
            n = hnoise(x, y, 202) / 255.0
            d = nx * nx + ny * ny + (n - 0.5) * 0.18
            if d <= 1.02:
                if d > 0.88:
                    cv.px(x, y, rc("soil", 0) if y > 18 else rc("stone", 0))
                else:
                    # Warm sandstone / prehistoric rock shelf
                    cv.px(x, y, rc("cha", 5 if (x + y < 36 and n > 0.4) else (4 if n > 0.35 else 3)))

    # Sculpt individual warm boulders around the rim so it is chunky, not a flat ring
    boulders = [
        (10, 8, 5.5, 3.5, "stone"),
        (19, 6, 5.0, 3.0, "cha"),
        (29, 6, 5.5, 3.2, "stone"),
        (38, 9, 5.2, 3.5, "cha"),
        (6, 15, 4.2, 4.0, "stone"),
        (41, 16, 4.2, 4.0, "stone"),
        (8, 23, 5.0, 3.2, "cha"),
        (18, 26, 5.5, 2.8, "stone"),
        (30, 26, 5.8, 2.8, "cha"),
        (39, 23, 4.8, 3.2, "stone"),
    ]
    for bx, by, rx, ry, ramp in boulders:
        for y in range(int(by - ry - 1), int(by + ry + 2)):
            for x in range(int(bx - rx - 1), int(bx + rx + 2)):
                dx = (x - bx) / rx
                dy = (y - by) / ry
                n = hnoise(x, y, bx * 7 + by) / 255.0
                d = dx * dx + dy * dy + (n - 0.5) * 0.16
                if d <= 1.0:
                    if d > 0.80:
                        c = rc(ramp, 1 if dy < 0 else 0)
                    elif dx + dy < -0.45:
                        c = rc(ramp, 6 if n > 0.45 else 5)
                    elif dx + dy < 0.25:
                        c = rc(ramp, 4 if n > 0.35 else 3)
                    else:
                        c = rc(ramp, 2)
                    cv.px(x, y, c)

    # 2. Inner pit recessed wall & bubbling dark-pitch tar pool (x=8..40, y=9..25)
    for y in range(8, 26):
        for x in range(8, 41):
            nx = (x - 24.0) / 15.8
            ny = (y - 17.0) / 7.8
            n = hnoise(x, y, 211) / 255.0
            d = nx * nx + ny * ny + (n - 0.5) * 0.14
            if d <= 1.0:
                if y <= 10 and d > 0.55:
                    # Steep north rock overhang wall visible above tar level (key 3/4 cue!)
                    cv.px(x, y, rc("stone", 1) if y == 9 else rc("ink", 0))
                elif d > 0.86:
                    # Sticky tar meniscus wetting the rocks
                    cv.px(x, y, rc("ink", 0))
                else:
                    # Glossy dark asphalt/kuro pitch with concentric viscous ripples
                    ring = int(math.sqrt(nx * nx + ny * ny) * 9.0)
                    if ring in (3, 6) and (x + y) % 3 == 0:
                        c = rc("asphalt", 3)
                    elif n > 0.72:
                        c = rc("kuro", 2)
                    elif n > 0.30:
                        c = rc("kuro", 1)
                    else:
                        c = rc("kuro", 0)
                    cv.px(x, y, c)

    # Glossy tar highlight arcs
    cv.hline(12, 15, 20, rc("steel", 3))
    cv.px(13, 20, rc("steel", 5))
    cv.hline(33, 36, 15, rc("steel", 3))

    # 3. Glowing golden-amber resin pool & oozing amber vein (x=20..36, y=8..22)
    # Amber resin oozing down from cracked warm resin-rock on north-east rim
    for y in range(8, 13):
        cv.px(28, y, rc("orange", 4))
        cv.px(29, y, rc("yellow", 5))
        cv.px(30, y, rc("orange", 3))
    for y in range(11, 23):
        for x in range(19, 36):
            nx = (x - 27.5) / 7.8
            ny = (y - 17.0) / 5.2
            n = hnoise(x, y, 233) / 255.0
            d = nx * nx + ny * ny + (n - 0.5) * 0.20
            if d <= 1.0:
                if d > 0.82:
                    c = rc("orange", 1)  # translucent dark amber-tar transition
                elif d > 0.62:
                    c = rc("orange", 2 if n < 0.5 else 3)
                elif d > 0.36:
                    c = rc("orange", 4 if n < 0.55 else 5)
                elif d > 0.14:
                    c = rc("yellow", 4 if n < 0.45 else 5)
                else:
                    c = rc("white", 6) if (x == 27 and y == 16) else rc("yellow", 5)
                cv.px(x, y, c)

    # Plump bubbling tar & amber domes (3D spherical specular highlights)
    # Dark pitch bubbles
    for bcx, bcy, br in [(14, 15, 2.1), (20, 21, 1.6), (35, 19, 1.8)]:
        cv.disc(bcx, bcy, br, rc("ink", 0))
        cv.disc(bcx, bcy, br - 0.6, rc("asphalt", 2))
        cv.px(int(bcx - 1), int(bcy - 1), rc("coolwhite", 4))
        cv.px(int(bcx), int(bcy - 1), rc("steel", 4))
    # Glowing amber bubble
    cv.disc(25, 15, 2.0, rc("orange", 3))
    cv.disc(25, 15, 1.3, rc("yellow", 5))
    cv.px(24, 14, rc("white", 6))

    # 4. Prehistoric fern fronds sprouting from upper-left & right boulders
    draw_fern_frond(cv, 8, 9, -0.85, -0.55, 7, side_scale=0.9)
    draw_fern_frond(cv, 10, 8, -0.35, -0.85, 6, side_scale=0.8)
    draw_fern_frond(cv, 7, 11, -0.95, 0.15, 6, side_scale=0.8)
    draw_fern_frond(cv, 39, 12, 0.90, -0.45, 7, side_scale=0.85)
    draw_fern_frond(cv, 40, 14, 0.95, 0.25, 6, side_scale=0.75)

    # 5. Half-submerged prehistoric fossil rib bones curving out of the dark pitch (x=11..22, y=8..19)
    ribs = [
        [(12, 18), (11, 15), (12, 12), (14, 10), (16, 10), (17, 11)],
        [(15, 19), (14, 16), (15, 13), (17, 11), (19, 11), (20, 12)],
        [(18, 19), (17, 16), (18, 14), (20, 12), (22, 12)],
    ]
    for rib in ribs:
        # Sticky tar ring around entry point
        bx, by = rib[0]
        cv.px(bx - 1, by, rc("ink", 0))
        cv.px(bx + 1, by, rc("ink", 0))
        for idx, (rx, ry) in enumerate(rib):
            if idx == 0:
                cv.px(rx, ry, rc("straw", 2))  # tar-stained bone base
            else:
                cv.px(rx, ry, rc("cream", 6 if idx >= 2 else 4))
                cv.px(rx + 1, ry + 1, rc("cream", 2))  # underside bone thickness/shadow

    # Bleached fossil vertebra / bone shard on front-left boulder
    cv.line(7, 25, 11, 23, rc("cream", 5))
    cv.px(7, 24, rc("cream", 6))
    cv.px(11, 24, rc("cream", 3))
    cv.px(9, 25, rc("kinari", 1))

    return cv


# ---------------------------------------------------------------------------
# 4. sn-ogv2-bld-viking-meadhall.png (128x112, 8x7 tiles, door dx=3..4 -> x=48..79)
# ---------------------------------------------------------------------------


def draw_dragon_finial(cv: Canvas, base_x: int, base_y: int, dir_x: int) -> None:
    """Carved Nordic timber dragon-prow gable finial facing dir_x (-1 left, +1 right)."""
    # Sweeping curved neck & snout
    neck_pts = [
        (0, 0), (dir_x * 1, -1), (dir_x * 2, -2), (dir_x * 3, -4),
        (dir_x * 4, -6), (dir_x * 3, -8), (dir_x * 5, -9), (dir_x * 7, -9),
        (dir_x * 8, -8),
    ]
    for dx, dy in neck_pts:
        x, y = base_x + dx, base_y + dy
        cv.rect(x - 1, y - 1, x + 1, y + 1, rc("wood", 1))
    for dx, dy in neck_pts:
        x, y = base_x + dx, base_y + dy
        cv.px(x, y, rc("cedar", 5))
        cv.px(x, y - 1, rc("cedar", 6))
        cv.px(x, y + 1, rc("wood", 3))
    # Open lower jaw + gilt eye + dorsal crest spines + snow dust on head
    hx, hy = base_x + dir_x * 6, base_y - 9
    cv.px(hx, hy - 1, rc("white", 6))  # snow fleck on dragon crest
    cv.px(hx - dir_x * 1, hy - 1, rc("yellow", 4))  # gilt eye/brow
    cv.line(hx, hy + 2, hx + dir_x * 2, hy + 3, rc("cedar", 4))  # lower jaw
    cv.px(hx + dir_x * 1, hy + 1, rc("orange", 4))  # carved tongue/gilt accent
    # Dorsal spines along neck
    cv.px(base_x + dir_x * 2, base_y - 5, rc("yellow", 3))
    cv.px(base_x + dir_x * 1, base_y - 7, rc("yellow", 4))


def draw_viking_shield(cv: Canvas, cx: int, cy: int, variant: int) -> None:
    """Round painted wooden Viking shield (radius 4.6) with iron rim & central boss."""
    pal_a, pal_b = [
        (("red", 3), ("cream", 5)),
        (("blue", 3), ("yellow", 4)),
        (("teal", 3), ("white", 5)),
    ][variant % 3]
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            if d2 <= 23:
                if d2 >= 16:
                    # Iron shield rim
                    c = rc("steel", 5 if (dx + dy < 0) else 2)
                elif d2 <= 2:
                    # Central iron boss
                    c = rc("steel", 6 if (dx <= 0 and dy <= 0) else 3)
                else:
                    # Quartered / pinwheel painted wooden planks (zero letters!)
                    q = (dx >= 0) ^ (dy >= 0)
                    ramp_name, base_i = pal_a if q else pal_b
                    shade = base_i + (1 if dx + dy < -2 else (-1 if dx + dy > 3 else 0))
                    c = rc(ramp_name, shade)
                cv.px(cx + dx, cy + dy, c)


def make_sn_viking_meadhall() -> Canvas:
    cv = Canvas(128, 112)

    # 1. Snow-banked granite foundation & forecourt apron (y=94..110, x=5..122)
    for y in range(95, 110):
        for x in range(5, 123):
            if 46 <= x <= 81 and y >= 99:
                continue  # swept central stone stair court handled below
            edge_dist = min(x - 5, 122 - x, 109 - y)
            n = hnoise(x, y, 301)
            if edge_dist == 0 and (n < 110 or x in (5, 122)):
                continue
            if y <= 98:
                # Heavy Nordic granite plinth blocks
                is_joint = (x % 9 == 0) or y == 98
                cv.px(x, y, rc("stone", 1 if is_joint else (4 if n > 120 else 3)))
            else:
                # Fluffy banked snowdrifts around foundation
                if y == 109 or x <= 7 or x >= 120:
                    cv.px(x, y, rc("coolwhite", 1))
                elif y <= 102:
                    cv.px(x, y, rc("white", 6 if n > 100 else 5))
                elif y <= 106:
                    cv.px(x, y, rc("coolwhite", 4 if n > 90 else 3))
                else:
                    cv.px(x, y, rc("coolwhite", 2))

    # 2. Timber longhouse front wall (y=56..96, x=9..118)
    for y in range(56, 97):
        course = (y - 56) // 4
        in_groove = (y - 56) % 4 == 3
        for x in range(9, 119):
            n = hnoise(x, y, 305)
            if x in (9, 118):
                c = rc("wood", 0)
            elif y <= 58:
                # Deep eaves shadow under overhanging roof
                c = rc("darkwood", 0 if y == 56 else 1)
            elif in_groove:
                c = rc("wood", 1 if n > 70 else 0)
            else:
                # Horizontal oiled Nordic timber logs with subtle grain
                row_pos = (y - 56) % 4
                if row_pos == 0:
                    c = rc("cedar", 4 if (n > 90 and x < 95) else 3)
                elif row_pos == 1:
                    c = rc("wood", 5 if n > 140 else 4)
                else:
                    c = rc("wood", 3 if (course + x // 16) % 2 == 0 else 2)
            cv.px(x, y, c)

    # Carved vertical stave pillars (corners + flanking wings + portal posts)
    stave_cols = [(10, 14), (42, 46), (81, 85), (113, 117)]
    for sx0, sx1 in stave_cols:
        for y in range(56, 98):
            for x in range(sx0, sx1 + 1):
                if x in (sx0, sx1):
                    c = rc("wood", 1)
                elif y <= 58:
                    c = rc("darkwood", 1)
                else:
                    # Geometric Nordic interlace braid relief
                    braid = ((y - 58) + (x - sx0)) % 4 == 0 or ((y - 58) - (x - sx0)) % 4 == 0
                    c = rc("cedar", 5 if x == sx0 + 1 else 4) if braid else rc("wood", 2)
                cv.px(x, y, c)

    # 3. Broad 3/4 pitched longhouse roof (y=13..56, x=5..122 — 44px tall = 39% height!)
    # Steeply pitched Nordic wood-shingle roof blanketed in sculpted drifts of fresh snow
    for y in range(13, 57):
        t = (y - 13) / 43.0
        inset = round((1.0 - t) * 7.0)
        rx0, rx1 = 5 + inset, 122 - inset
        for x in range(rx0, rx1 + 1):
            n = hnoise(x, y, 311)
            if x in (rx0, rx1):
                cv.px(x, y, rc("tile", 0))
                continue
            if y <= 16:
                # Heavy carved oak ridge beam dusted with snow along top
                if y == 13:
                    c = rc("white", 6 if x < 90 else 5)
                elif y == 14:
                    c = rc("coolwhite", 4) if (n > 85 and not (54 <= x <= 73)) else rc("wood", 4)
                else:
                    c = rc("wood", 2 if (x % 6 != 0) else 5)
                cv.px(x, y, c)
                continue

            # Sculpted snow blanket wave vs dark oiled Nordic oak/slate shingles
            # Snow sits thick on upper/middle slopes & eaves, melting back near warm central smoke-louvre
            dist_center = abs(x - 63.5)
            melt_zone = dist_center < 14 and y < 29
            snow_wave = math.sin(x * 0.14) * 2.5 + math.cos(x * 0.07) * 2.0
            is_eave_snow = 50 <= y <= 54
            is_upper_snow = (17 <= y <= 39 + snow_wave) and not melt_zone

            if y in (55, 56):
                # Thick carved timber eaves fascia
                c = rc("wood", 1 if y == 56 else 3)
            elif is_eave_snow:
                c = rc("white", 6 if y <= 51 and x < 95 else 5) if y <= 52 else rc("coolwhite", 3)
            elif is_upper_snow:
                # Layered 3/4 snow drift shading (bright sunlit NW, cool slate-blue SE folds)
                slope_s = (x / 128.0) * 0.45 + ((y - 17) / 26.0) * 0.55
                if y >= 37 + snow_wave:
                    c = rc("coolwhite", 2 if n > 100 else 3)
                elif slope_s < 0.36:
                    c = rc("white", 6 if n > 75 else 5)
                elif slope_s < 0.65:
                    c = rc("white", 5) if n > 120 else rc("coolwhite", 4)
                else:
                    c = rc("coolwhite", 3 if n > 90 else 2)
            else:
                # Dark oiled Nordic dragon-scale wooden shingles
                sh_row = (y - 17) // 4
                sh_off = (sh_row % 2) * 3
                is_seam = ((x + sh_off) % 6 == 0) or ((y - 17) % 4 == 3)
                if is_seam:
                    c = rc("kawara", 0)
                else:
                    c = rc("kawara", 3 if (n > 150 and x < 85) else (2 if n > 70 else 1))
            cv.px(x, y, c)

    # Central raised hearth smoke-louvre turret on ridge (x=55..72, y=7..21) + warm hearth smoke
    cv.rect(56, 10, 71, 20, rc("wood", 2))
    cv.frame(56, 10, 71, 20, rc("wood", 0))
    # Snow-capped mini-gable on smoke louvre
    cv.hline(54, 73, 10, rc("coolwhite", 4))
    cv.hline(55, 72, 9, rc("white", 6))
    cv.hline(58, 69, 8, rc("white", 6))
    # Warm ember-tinted hearth vent slats + rising steam/smoke wisps
    for vx in (59, 63, 67):
        cv.rect(vx, 13, vx + 1, 17, rc("orange", 4))
        cv.px(vx, 13, rc("yellow", 4))
    for sx, sy, sr in [(63, 5, 2.2), (66, 3, 2.5), (70, 2, 1.8)]:
        cv.disc(sx, sy, sr, rc("coolwhite", 4))
        cv.disc(sx - 0.5, sy - 0.5, sr - 0.7, rc("white", 6))

    # Crossed dragon-prow gable finials at West ridge end (x=12, y=14) & East ridge end (x=115, y=14)
    draw_dragon_finial(cv, 13, 14, -1)
    draw_dragon_finial(cv, 114, 14, 1)

    # 4. Grand forward-projecting central entrance gable over dx=3..4 (x=42..85, y=18..62)
    for y in range(18, 61):
        half_span = min(22, 2 + int((y - 18) * 0.72))
        gx0, gx1 = 63 - half_span, 64 + half_span
        for x in range(gx0, gx1 + 1):
            dist_edge = min(x - gx0, gx1 - x)
            if dist_edge == 0:
                c = rc("wood", 0)
            elif dist_edge <= 2:
                # Snow-topped carved bargeboard rafters
                c = rc("white", 6) if y < 44 and dist_edge == 1 else rc("cedar", 5 if x < 64 else 3)
            elif dist_edge <= 4:
                c = rc("wood", 1)
            else:
                # Recessed carved timber tympanum under the entrance gable
                if y < 34:
                    c = rc("wood", 3 if (x + y) % 3 != 0 else 2)
                else:
                    c = rc("darkwood", 2 if (x % 4 != 0) else 1)
            cv.px(x, y, c)

    # Crossed dragon-prow gable finials crowning the central entrance apex (x=63..64, y=18)!
    # Crossed diagonal timber beams forming iconic X-apex
    cv.line(58, 23, 68, 13, rc("cedar", 5))
    cv.line(69, 23, 59, 13, rc("cedar", 4))
    draw_dragon_finial(cv, 62, 16, -1)
    draw_dragon_finial(cv, 65, 16, 1)
    # Carved golden solar boss medallion in center of gable tympanum (no letters!)
    cv.disc(63.5, 34.0, 4.2, rc("wood", 1))
    cv.disc(63.5, 34.0, 3.2, rc("yellow", 3))
    cv.disc(63.5, 34.0, 1.8, rc("yellow", 5))
    cv.px(63, 33, rc("white", 6))

    # Hanging icicles along left & right eaves + porch gable eaves
    draw_icicles(cv, 9, 41, 56, seed=321)
    draw_icicles(cv, 86, 118, 56, seed=322)

    # 5. Six round painted Nordic shields hung along the eaves beam!
    for idx, sh_x in enumerate([17, 28, 39, 88, 99, 110]):
        draw_viking_shield(cv, sh_x, 59, idx)

    # 6. Warm firelit mullioned hall windows on left & right wings
    for wx0, wx1 in [(18, 36), (91, 109)]:
        cv.rect(wx0 - 1, 68, wx1 + 1, 83, rc("wood", 0))
        cv.frame(wx0, 69, wx1, 82, rc("cedar", 4))
        for y in range(70, 82):
            for x in range(wx0 + 1, wx1):
                if x in (wx0 + 6, wx0 + 12) or y == 75:
                    c = rc("darkwood", 1)  # timber mullions
                elif y <= 73:
                    c = rc("orange", 4 if (x + y) % 2 == 0 else 3)
                elif y <= 78:
                    c = rc("yellow", 5 if abs(x - (wx0 + 9)) <= 4 else 4)
                else:
                    c = rc("orange", 5)
                cv.px(x, y, c)
        # Frosty snow-piled window sill
        cv.hline(wx0 - 2, wx1 + 2, 83, rc("white", 6))
        cv.hline(wx0 - 2, wx1 + 2, 84, rc("coolwhite", 3))
        cv.hline(wx0 - 1, wx1 + 1, 85, rc("wood", 1))

    # 7. Warm firelit double doors strictly spanning dx=3..4 (x=48..79, y=52..99)
    # Heavy carved stave portal surround across x=48..79
    cv.rect(48, 52, 79, 99, rc("wood", 0))
    for y in range(53, 99):
        for x in range(49, 79):
            if x <= 51 or x >= 76:
                # Carved stave door jambs with warm firelight bounce on inner edge
                if x in (51, 76):
                    c = rc("orange", 3 if y > 62 else 2)
                else:
                    c = rc("cedar", 4 if (y % 4 != 0) else 2)
                cv.px(x, y, c)

    # Arched firelit transom grille above double doors (x=52..75, y=54..65)
    for y in range(54, 66):
        for x in range(52, 76):
            dx_c = (x - 63.5) / 12.0
            dy_c = (y - 65.0) / 11.0
            if dx_c * dx_c + dy_c * dy_c <= 1.0:
                # Wooden lattice bars over blazing hearth firelight
                if (x + y) % 4 == 0 or (x - y) % 4 == 0 or y == 65:
                    c = rc("darkwood", 2)
                else:
                    c = rc("yellow", 5 if abs(x - 63.5) < 6 else 4)
            else:
                c = rc("wood", 2)
            cv.px(x, y, c)

    # Heavy oak double door leaves (x=52..75, y=66..98; center seam x=63..64 glowing with firelight!)
    for y in range(66, 99):
        for x in range(52, 76):
            if x in (63, 64):
                # Warm firelight spilling between the double doors!
                c = rc("yellow", 5 if x == 63 and 72 <= y <= 94 else 4) if y >= 68 else rc("darkwood", 1)
            elif y >= 97:
                # Blazing golden hearth glow spilling out under the door sill!
                c = rc("yellow", 5 if 56 <= x <= 71 else 4)
            elif x in (52, 75) or y == 66:
                c = rc("darkwood", 1)
            else:
                plank = (x - 52) % 4 == 0
                c = rc("wood", 2) if plank else rc("floorwood", 3 if x < 64 else 2)
            cv.px(x, y, c)

    # Ornate wrought-iron strap hinges + twin brass ring knockers on double doors
    for hy in (71, 82, 92):
        cv.hline(53, 60, hy, rc("kuro", 2))
        cv.hline(53, 59, hy + 1, rc("steel", 4))
        cv.hline(67, 74, hy, rc("kuro", 2))
        cv.hline(68, 74, hy + 1, rc("steel", 4))
    for kx in (60, 67):
        cv.frame(kx - 1, 79, kx + 1, 82, rc("yellow", 4))
        cv.px(kx, 79, rc("yellow", 5))

    # Blazing iron wall-torches flanking the portal (x=45, x=82)
    for tx in (45, 82):
        cv.vline(tx, 72, 78, rc("kuro", 1))
        cv.hline(tx - 1, tx + 1, 72, rc("steel", 3))
        cv.rect(tx - 1, 69, tx + 1, 71, rc("orange", 4))
        cv.px(tx, 68, rc("yellow", 5))
        cv.px(tx, 70, rc("yellow", 5))
        cv.px(tx, 67, rc("red", 4))

    # 8. Swept wide granite steps across dx=3..4 (x=48..79, y=99..109) warmed by golden firelight
    for step_i, (sy0, sy1, sx0, sx1) in enumerate([
        (99, 102, 48, 79),
        (103, 106, 46, 81),
        (107, 109, 44, 83),
    ]):
        for y in range(sy0, sy1 + 1):
            for x in range(sx0, sx1 + 1):
                dist_mid = abs(x - 63.5)
                if y == sy1 or x in (sx0, sx1):
                    c = rc("stone", 1)
                elif dist_mid < 10 - step_i * 2:
                    # Warm amber hearth light spilled onto stone steps
                    c = rc("orange", 5 if step_i == 0 and y == sy0 else 4) if dist_mid < 5 else rc("cream", 4)
                elif x < sx0 + 4 or x > sx1 - 4:
                    # Snow dusted step corners
                    c = rc("white", 5) if y == sy0 else rc("coolwhite", 3)
                else:
                    c = rc("stone", 5 if y == sy0 else 3)
                cv.px(x, y, c)

    # Outdoor details: snow-capped wooden mead barrels on left (x=13..26, y=91..104)
    for bx in (15, 22):
        cv.rect(bx - 3, 93, bx + 3, 103, rc("wood", 3))
        cv.frame(bx - 3, 93, bx + 3, 103, rc("wood", 0))
        cv.hline(bx - 3, bx + 3, 96, rc("steel", 3))
        cv.hline(bx - 3, bx + 3, 100, rc("steel", 3))
        # Snow cap on top of barrel
        cv.hline(bx - 3, bx + 3, 92, rc("white", 6))
        cv.hline(bx - 2, bx + 2, 93, rc("coolwhite", 4))

    # Stacked snow-topped firewood pile on right (x=99..114, y=93..104)
    for ly in (101, 98, 95):
        for lx in range(101 + (101 - ly) // 2, 113 - (101 - ly) // 2, 3):
            cv.disc(lx, ly, 1.5, rc("wood", 1))
            cv.px(lx, ly, rc("cream", 4))
            cv.px(lx - 1, ly, rc("cedar", 5))
    cv.hline(101, 112, 93, rc("white", 6))
    cv.hline(100, 113, 94, rc("coolwhite", 4))

    return cv


# ---------------------------------------------------------------------------
# 5. sn-ogv2-bld-igloo-ice-dome.png (80x64, 5x4 tiles, tunnel entrance dx=2 -> x=32..47)
# ---------------------------------------------------------------------------


def make_sn_igloo_ice_dome() -> Canvas:
    cv = Canvas(80, 64)

    # 1. Ground snowdrift apron (y=42..61, x=4..75)
    for y in range(42, 62):
        for x in range(4, 76):
            nx = (x - 40.0) / 35.5
            ny = (y - 51.5) / 9.8
            n = hnoise(x, y, 401) / 255.0
            d = nx * nx + ny * ny + (n - 0.5) * 0.14
            if d <= 1.0:
                if d > 0.88 and y >= 54:
                    cv.px(x, y, rc("tile", 3))
                elif x < 34 and y < 53:
                    cv.px(x, y, rc("white", 6 if n > 0.4 else 5))
                elif x > 50 and y > 49:
                    cv.px(x, y, rc("coolwhite", 2 if n < 0.5 else 3))
                else:
                    cv.px(x, y, rc("coolwhite", 4 if n > 0.45 else 3))

    # 2. Main 3/4 hemispherical spiral-cut snow-brick igloo dome (cx=39.5, x=9..70, y=4..49)
    cx_d, cy_d = 39.5, 36.0
    rx_d, ry_d = 30.5, 31.5
    for y in range(4, 50):
        for x in range(8, 72):
            nx = (x - cx_d) / rx_d
            # Flatten base below cy_d so dome sits on ground plane at y=48
            if y <= cy_d:
                ny = (y - cy_d) / ry_d
                r2 = nx * nx + ny * ny
            else:
                ny_b = (y - cy_d) / 12.5
                r2 = nx * nx + ny_b * ny_b
            if r2 > 1.0:
                continue

            # Outer silhouette outline in cool glacial slate (never pure black)
            if r2 > 0.91:
                cv.px(x, y, rc("tile", 1 if x > 40 or y > 38 else 3))
                continue

            # 3D spherical surface normal for subarctic top-left lighting
            nz = math.sqrt(max(0.02, 1.0 - min(0.98, r2)))
            ny_s = (y - cy_d) / ry_d
            light = (-0.52 * nx - 0.58 * ny_s + 0.62 * nz)  # range ~ -0.7 .. +1.0

            # Spiral-cut snow-brick courses!
            # Angle around dome shifts course height slightly to form an authentic continuous spiral!
            angle = math.atan2(y - 20.0, x - cx_d)  # -pi..pi
            spiral_y = (y - 4.0) + (angle / (2.0 * math.pi)) * 6.0
            course_idx = int(spiral_y // 6.0)
            course_frac = spiral_y - math.floor(spiral_y / 6.0) * 6.0

            # Staggered vertical snow-brick joints along each course
            brick_w = max(7, int(12 * math.sqrt(max(0.18, 1.0 - min(0.85, ((y - 36.0) / 33.0) ** 2)))))
            stagger = (course_idx * 5) % brick_w
            is_h_mortar = course_frac < 0.95 and y > 7
            is_v_mortar = ((x + stagger) % brick_w == 0) and y > 9

            if is_h_mortar or is_v_mortar:
                # Icy blue-silver snow-mortar groove
                if light > 0.35:
                    c = rc("coolwhite", 3)
                elif light > -0.05:
                    c = rc("glass", 5)
                else:
                    c = rc("tile", 3)
            elif 0.95 <= course_frac < 1.95 and light > 0.05 and y > 8:
                # Crisp sunlit top lip bevel of each snow block
                c = rc("white", 6)
            else:
                n = hnoise(x, y, 409)
                if light > 0.48:
                    c = rc("white", 6 if n > 60 else 5)
                elif light > 0.22:
                    c = rc("white", 5) if n > 110 else rc("coolwhite", 5)
                elif light > -0.02:
                    c = rc("coolwhite", 4 if n > 95 else 3)
                elif light > -0.24:
                    c = rc("coolwhite", 2) if n > 100 else rc("glass", 5)
                else:
                    c = rc("tile", 4 if n > 110 else 3)
            cv.px(x, y, c)

    # Small warm ventilation hole near upper-right crown (x=48..51, y=11..13) + vapor puff
    cv.rect(48, 11, 50, 12, rc("tile", 1))
    cv.px(49, 12, rc("orange", 4))
    cv.px(50, 9, rc("white", 6))
    cv.px(51, 7, rc("white", 5))
    cv.px(52, 6, rc("coolwhite", 4))

    # 3. Arched snow-brick tunnel entrance projecting forward strictly at dx=2 (x=32..47, y=28..57)
    # Outer snow-brick barrel vault (x=28..51, y=28..57) with 3/4 top barrel & arched front ring
    for y in range(28, 58):
        for x in range(28, 52):
            dx = (x - 39.5) / 11.8
            if y < 41:
                dy = (y - 41.0) / 13.0
                if dx * dx + dy * dy > 1.0:
                    continue
            # 3/4 barrel roof of tunnel (y=28..37) vs front arch portal ring (y=37..57)
            if y < 37:
                is_joint = (y in (31, 35)) or (x in (34, 39, 45))
                if abs(dx) > 0.88 or y == 28:
                    c = rc("tile", 2)
                elif is_joint:
                    c = rc("glass", 5 if x < 41 else 4)
                elif x < 40:
                    c = rc("white", 6 if y < 34 else 5)
                else:
                    c = rc("coolwhite", 4 if x < 46 else 2)
                cv.px(x, y, c)
            else:
                # Front portal arch spanning dx=2 (outer frame x=29..50, inner opening x=33..46)
                in_dx = (x - 39.5) / 7.2
                in_dy = (y - 46.0) / 8.5 if y < 46 else 0.0
                inside_opening = abs(x - 39.5) <= 6.8 and (y >= 46 or (in_dx * in_dx + in_dy * in_dy <= 1.0))
                if not inside_opening:
                    if x in (28, 51) or y == 57:
                        c = rc("tile", 1)
                    elif (y % 4 == 0) or (y < 43 and abs(x - 39.5) < 3):
                        # Radial voussoir mortar joints on tunnel arch
                        c = rc("glass", 4)
                    elif abs(x - 39.5) <= 8.2 and y >= 42:
                        # Warm amber light bouncing onto inner snow-brick arch jambs!
                        c = rc("cream", 5 if x < 40 else 4)
                    elif x < 40:
                        c = rc("white", 5)
                    else:
                        c = rc("coolwhite", 3 if x < 47 else 2)
                    cv.px(x, y, c)
                else:
                    # 4. Warm amber seal-oil lamp glow inside the tunnel!
                    dist_lamp = math.hypot(x - 39.5, (y - 49.0) * 1.15)
                    if y <= 40:
                        c = rc("rooftile", 2)
                    elif dist_lamp < 2.2:
                        c = rc("white", 6) if dist_lamp < 1.1 else rc("yellow", 5)
                    elif dist_lamp < 4.5:
                        c = rc("yellow", 4) if y >= 47 else rc("orange", 5)
                    elif dist_lamp < 7.0:
                        c = rc("orange", 4 if y >= 48 else 3)
                    else:
                        c = rc("orange", 2)
                    cv.px(x, y, c)

    # Carved soapstone seal-oil lamp dish visible inside the tunnel (x=37..42, y=50..52)
    cv.hline(37, 42, 51, rc("stone", 2))
    cv.hline(38, 41, 52, rc("stone", 1))
    cv.px(39, 49, rc("white", 6))
    cv.px(40, 49, rc("yellow", 5))
    cv.px(39, 48, rc("yellow", 5))

    # Warm golden-amber light pool spilling out of dx=2 onto the snow threshold (x=32..47, y=55..61)
    for y in range(55, 62):
        half_g = 7 - (y - 55) // 2
        for x in range(40 - half_g, 40 + half_g):
            dist = abs(x - 39.5) + (y - 55) * 0.9
            if dist < 4.2:
                cv.px(x, y, rc("yellow", 5))
            elif dist < 6.8:
                cv.px(x, y, rc("orange", 5))
            elif dist < 8.8:
                cv.px(x, y, rc("cream", 5))

    # 5. Pair of traditional wooden snowshoes & poles leaning outside left of tunnel (x=12..25, y=38..56)
    for sx_c, sy_c in [(16, 47), (22, 48)]:
        # Teardrop bent-ash wooden frame + rawhide lattice webbing + pointed tail at bottom
        for dy in range(-7, 9):
            hw = 3 if -4 <= dy <= 3 else (2 if -6 <= dy <= 5 else (1 if dy <= 7 else 0))
            for dx in range(-hw, hw + 1):
                x, y = sx_c + dx, sy_c + dy
                if abs(dx) == hw or dy in (-7, 7, 8):
                    c = rc("wood", 2 if dx > 0 else 4)
                    if dy == -7:
                        c = rc("cedar", 5)
                else:
                    # Rawhide lattice cross-webbing + leather toe strap
                    if dy in (-1, 0):
                        c = rc("wood", 3)  # leather foot binding
                    elif (dx + dy) % 2 == 0:
                        c = rc("straw", 5)
                    else:
                        c = rc("cream", 3)
                cv.px(x, y, c)
    # Bone-tipped trekking pole planted beside snowshoes
    cv.vline(11, 36, 54, rc("wood", 2))
    cv.px(11, 36, rc("cream", 6))
    cv.hline(10, 12, 52, rc("cedar", 4))

    # Fur-lashed supply sled pack dusted with snow on right (x=55..68, y=46..56)
    cv.hline(55, 68, 55, rc("wood", 1))
    cv.hline(56, 67, 54, rc("cedar", 4))
    cv.px(54, 54, rc("cedar", 5))  # curved front sled runner tip
    cv.rect(57, 48, 66, 53, rc("wood", 3))
    cv.frame(57, 48, 66, 53, rc("wood", 1))
    cv.vline(60, 48, 53, rc("straw", 4))  # sinew lashing strap
    cv.vline(63, 48, 53, rc("straw", 4))
    cv.hline(57, 66, 47, rc("white", 6))  # snow dusting on pack
    cv.hline(58, 65, 48, rc("coolwhite", 4))

    return cv


# ---------------------------------------------------------------------------
# 6. sn-ogv2-bld-nordic-sauna.png (80x80, 5x5 tiles, wooden door dx=2 -> x=32..47)
# ---------------------------------------------------------------------------


def draw_birch_bundle(cv: Canvas, cx: int, top_y: int) -> None:
    """Bound fragrant birch-twig sauna whisk bundle (vihta/vasta) hanging from eaves."""
    # Hanging peg & birch-bark tied handle at top
    cv.px(cx, top_y, rc("wood", 1))
    cv.rect(cx - 1, top_y + 1, cx + 1, top_y + 3, rc("cream", 5))
    cv.hline(cx - 1, cx + 1, top_y + 2, rc("brick", 3))  # twine tie band
    # Fanning green/dried birch leaf cluster below
    for dy in range(4, 11):
        hw = 2 if dy <= 5 else (3 if dy <= 8 else 2)
        for dx in range(-hw, hw + 1):
            n = hnoise(cx + dx, top_y + dy, 611)
            if abs(dx) == hw and dy in (4, 10) and n < 110:
                continue
            if dy == 10 or dx == hw:
                c = rc("foliage", 1)
            elif dx < 0 and dy <= 7:
                c = rc("foliage", 5 if n > 120 else 4)
            elif (dx + dy) % 3 == 0:
                c = rc("moss", 4)
            else:
                c = rc("foliage", 3 if n > 90 else 2)
            cv.px(cx + dx, top_y + dy, c)


def make_sn_nordic_sauna() -> Canvas:
    cv = Canvas(80, 80)

    # 1. Ground snowbanks, fieldstone plinth & swept porch duckboard at dx=2 (y=65..77)
    for y in range(65, 78):
        for x in range(6, 74):
            if 31 <= x <= 48 and y >= 69:
                continue
            n = hnoise(x, y, 501)
            if (x in (6, 73) or y == 77) and n < 120:
                continue
            if y <= 68 and 11 <= x <= 68:
                # Fieldstone sauna foundation
                cv.px(x, y, rc("stone", 1 if (x % 7 == 0 or y == 68) else (4 if n > 115 else 3)))
            else:
                if y == 77 or x <= 8 or x >= 71:
                    cv.px(x, y, rc("coolwhite", 2))
                elif y <= 72:
                    cv.px(x, y, rc("white", 6 if (x < 35 and n > 80) else 5))
                else:
                    cv.px(x, y, rc("coolwhite", 4 if n > 95 else 3))

    # 2. Steaming river-stone sauna chimney (x=53..63, y=11..28) + billowing white sauna steam (y=1..12)
    for y in range(12, 29):
        for x in range(53, 64):
            n = hnoise(x, y, 509)
            if x in (53, 63) or y == 12:
                c = rc("stone", 0)
            elif y <= 14:
                # Snow-rimmed stone chimney cap
                c = rc("white", 6 if x < 60 else 5) if y == 13 else rc("coolwhite", 3)
            else:
                is_mortar = (y % 4 == 0) or ((x + (y // 4) * 3) % 5 == 0)
                if is_mortar:
                    c = rc("stone", 1)
                elif x <= 56:
                    c = rc("stone", 5 if n > 110 else 4)
                elif x <= 60:
                    c = rc("stone", 3)
                else:
                    c = rc("stone", 2)
            cv.px(x, y, c)
    # Dark flue mouth + warm stove glow hint + fluffy rising white sauna steam puffs!
    cv.hline(55, 61, 12, rc("ink", 0))
    cv.px(58, 12, rc("orange", 3))
    steam_puffs = [
        (58, 9, 3.2),
        (60, 6, 3.8),
        (63, 4, 3.2),
        (66, 2, 2.2),
    ]
    for sx, sy, sr in steam_puffs:
        cv.disc(sx, sy, sr, rc("coolwhite", 3))
        cv.disc(sx - 0.5, sy - 0.5, sr - 0.7, rc("white", 5))
        cv.disc(sx - 1.0, sy - 0.8, max(0.9, sr - 1.5), rc("white", 6))

    # 3. Frosted pine-log northern sauna walls (x=11..68, y=41..67) with saddle-notched corners!
    for y in range(41, 68):
        log_idx = (y - 41) // 4
        row_in_log = (y - 41) % 4
        for x in range(11, 69):
            n = hnoise(x, y, 515)
            if x in (11, 68):
                c = rc("wood", 0)
            elif y <= 43:
                c = rc("darkwood", 0 if y == 41 else 1)
            elif row_in_log == 3:
                # Moss/oakum chinking seam with subtle frost flecks
                c = rc("coolwhite", 3) if (n > 225 and (x < 28 or x > 50)) else rc("wood", 1)
            elif row_in_log == 0:
                # Upper round log curve catching frost & light
                c = rc("coolwhite", 4) if (n > 230 and x < 24) else rc("cedar", 5 if x < 52 else 4)
            elif row_in_log == 1:
                c = rc("floorwood", 4 if (n > 110 and x < 54) else 3)
            else:
                c = rc("cedar", 3 if (log_idx + x // 14) % 2 == 0 else 2)
            cv.px(x, y, c)

    # Interlocking saddle-notched round pine log ends protruding at West (x=8..13) & East (x=66..71) corners!
    for log_y in range(43, 66, 4):
        for cx_end in (10, 69):
            cv.rect(cx_end - 2, log_y - 1, cx_end + 1, log_y + 2, rc("wood", 1))
            cv.rect(cx_end - 1, log_y, cx_end, log_y + 1, rc("cream", 5))
            cv.px(cx_end, log_y + 1, rc("cedar", 4))
            # Frost cap on protruding log end
            cv.hline(cx_end - 1, cx_end + 1, log_y - 1, rc("coolwhite", 5))

    # 4. Thick snow-blanketed 3/4 sauna roof (x=6..73, y=16..43 — 28px tall = 35% height!)
    for y in range(16, 44):
        t = (y - 16) / 27.0
        inset = round((1.0 - t) * 5.0)
        rx0, rx1 = 6 + inset, 73 - inset
        for x in range(rx0, rx1 + 1):
            # Keep chimney base visible where it emerges through roof slope (x=54..62, y=16..24)
            if 54 <= x <= 62 and y <= 23:
                continue
            n = hnoise(x, y, 523)
            # Pillowed scalloped bottom edge of thick overhanging snow blanket (y=41..43)
            pillow_drop = round(math.sin(x * 0.28) * 1.1)
            if y == 43 and pillow_drop < 0:
                continue
            if x in (rx0, rx1) or y == 16:
                c = rc("coolwhite", 1) if y < 39 else rc("tile", 1)
            elif y >= 40 + max(0, pillow_drop):
                # Timber eave fascia + underside shadow of thick snow overhang
                c = rc("wood", 2) if y == 43 else rc("coolwhite", 2)
            elif y >= 37 + pillow_drop:
                # Plump rounded snow-pillow front brow
                c = rc("coolwhite", 3 if x > 45 else 4)
            else:
                # Broad 3/4 snow-blanketed roof top plane
                grad = (x - 6) / 67.0 * 0.48 + (y - 16) / 24.0 * 0.52
                # Warmth ring around stone chimney melts snow slightly to wet slate-ice
                dist_chim = math.hypot(x - 58.0, y - 22.0)
                if dist_chim < 6.8 and y <= 26:
                    c = rc("coolwhite", 2 if dist_chim > 5.4 else 1)
                elif grad < 0.36:
                    c = rc("white", 6 if n > 65 else 5)
                elif grad < 0.66:
                    c = rc("white", 5) if n > 110 else rc("coolwhite", 5)
                else:
                    c = rc("coolwhite", 4 if n > 95 else 3)
            cv.px(x, y, c)

    # Protruding round pine roof-purlin ends under the snowy eaves + icicles
    for px_c in (13, 39, 66):
        cv.rect(px_c - 1, 41, px_c + 1, 43, rc("wood", 1))
        cv.px(px_c, 42, rc("cream", 5))
        cv.px(px_c - 1, 42, rc("cedar", 5))
    draw_icicles(cv, 9, 70, 43, seed=531)

    # 5. Frosted steamy sauna window on left log wall (x=17..26, y=49..58)
    cv.rect(16, 48, 27, 59, rc("wood", 0))
    cv.frame(17, 49, 26, 58, rc("cedar", 4))
    for y in range(50, 58):
        for x in range(18, 26):
            if x == 21 or y == 53:
                c = rc("wood", 2)  # cross muntin
            elif x + y <= 70:
                # Frosty steam condensation in top-left corner of warm pane
                c = rc("white", 5) if x + y <= 68 else rc("cream", 5)
            else:
                c = rc("yellow", 5 if (x in (22, 23) and y in (54, 55)) else 4) if y < 56 else rc("orange", 4)
            cv.px(x, y, c)
    cv.hline(16, 27, 59, rc("white", 6))
    cv.hline(16, 27, 60, rc("coolwhite", 3))

    # 6. Heavy insulated pine sauna door strictly at dx=2 (x=32..47, y=45..68)
    cv.rect(32, 45, 47, 68, rc("wood", 0))
    cv.frame(33, 46, 46, 68, rc("cedar", 4))
    # Snow-dusted timber lintel hood over door
    cv.hline(31, 48, 44, rc("white", 6))
    cv.hline(31, 48, 45, rc("cedar", 5))
    for y in range(47, 68):
        for x in range(34, 46):
            if y == 67:
                # Warm stove-glow peeking beneath the low sauna door sill
                c = rc("orange", 5 if 37 <= x <= 42 else 3)
            elif (x - 34) % 3 == 0:
                c = rc("wood", 2)  # vertical tongue-and-groove cedar plank seam
            else:
                c = rc("cedar", 5 if x < 40 else 4)
            cv.px(x, y, c)
    # Wrought-iron strap hinges & wooden sauna latch handle (no metal burn!)
    cv.hline(34, 41, 50, rc("kuro", 2))
    cv.hline(34, 41, 62, rc("kuro", 2))
    cv.rect(43, 55, 44, 58, rc("cream", 5))
    cv.px(43, 56, rc("wood", 2))
    # Small diamond/square steamy sauna door peep-window (x=38..41, y=51..54)
    cv.frame(37, 50, 42, 55, rc("wood", 1))
    cv.rect(38, 51, 41, 54, rc("orange", 4))
    cv.rect(39, 52, 40, 53, rc("yellow", 5))
    cv.px(38, 51, rc("white", 5))  # steam mist corner

    # 7. Birch-twig sauna whisk bundles (vihta) hanging on right wall + stave bucket & birch logs!
    draw_birch_bundle(cv, 53, 46)
    draw_birch_bundle(cv, 61, 47)

    # Wooden stave sauna bucket (kiulu) with ladle + warm steam wisp on snowy right bench (x=50..58, y=61..71)
    cv.rect(49, 63, 66, 65, rc("cedar", 4))  # low exterior pine bench
    cv.hline(49, 66, 62, rc("white", 5))     # snow on bench edge
    cv.vline(51, 66, 70, rc("wood", 2))
    cv.vline(64, 66, 70, rc("wood", 2))
    # Wooden stave bucket sitting on bench/step (x=50..56, y=58..64)
    cv.rect(50, 59, 56, 64, rc("cedar", 5))
    cv.frame(50, 59, 56, 64, rc("wood", 1))
    cv.hline(50, 56, 61, rc("steel", 3))  # iron hoop
    cv.hline(51, 55, 59, rc("glass", 5))  # warm water inside bucket
    cv.line(54, 59, 57, 56, rc("cream", 5))  # wooden ladle handle sticking out
    cv.px(52, 57, rc("white", 5))  # rising water steam fleck
    cv.px(53, 55, rc("white", 6))

    # White-barked birch firewood stack under right bench/eaves (x=58..66, y=66..72)
    for by in (71, 69, 67):
        for bx in (59, 62, 65):
            if by == 67 and bx == 65:
                continue
            cv.rect(bx - 1, by - 1, bx + 1, by, rc("white", 5))
            cv.px(bx, by, rc("cream", 4))  # golden birch heartwood end
            cv.px(bx - 1, by - 1, rc("kuro", 2))  # black-grey birch bark lenticel

    # 8. Swept wooden sauna duckboard step centered at dx=2 (x=32..47, y=69..76)
    cv.rect(32, 69, 47, 76, rc("wood", 1))
    for y in range(69, 76):
        for x in range(33, 47):
            if y in (71, 74):
                c = rc("wood", 1)  # slatted duckboard gap
            elif x <= 34 or x >= 45:
                c = rc("white", 5) if y == 69 else rc("coolwhite", 3)  # snow on outer corners
            elif 37 <= x <= 42 and y == 69:
                c = rc("orange", 4)  # warm stove glow on top slat
            else:
                c = rc("cedar", 5 if y in (69, 72) else 4)
            cv.px(x, y, c)

    return cv


# ---------------------------------------------------------------------------
# Entrypoint & Strict Verification
# ---------------------------------------------------------------------------


SPRITES = [
    ("ph-ogv2-megalith-dolmen-gate.png", (64, 48), make_ph_megalith_dolmen_gate),
    ("ph-ogv2-hide-tanning-rack.png", (48, 32), make_ph_hide_tanning_rack),
    ("ph-ogv2-amber-tar-seep.png", (48, 32), make_ph_amber_tar_seep),
    ("sn-ogv2-bld-viking-meadhall.png", (128, 112), make_sn_viking_meadhall),
    ("sn-ogv2-bld-igloo-ice-dome.png", (80, 64), make_sn_igloo_ice_dome),
    ("sn-ogv2-bld-nordic-sauna.png", (80, 80), make_sn_nordic_sauna),
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)
    all_ok = True

    for filename, expected_size, builder in SPRITES:
        cv = builder()
        assert (cv.w, cv.h) == expected_size, f"{filename}: size {(cv.w, cv.h)} != {expected_size}"
        out_path = OUT_DIR / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{status} | {filename:34s} | {rep.width:3d}x{rep.height:<3d} | "
            f"opaque={rep.opaque_pixels:5d} | colors={rep.unique_colors:3d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256}"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
