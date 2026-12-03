#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V25) — Hunter-Gate Dungeon Biomes, Mana Crystals & Loot.

Handcrafted 16px-grid 3/4 top-down pixel-art generator strictly locked to
`harness/object-gen-v2/palettes/hunter-gate.json` (`pv=0`, `av=0`, `#000000 = 0`),
with material-specific `ramp[0]` dark contours, clear 3/4 top facets (25-45%),
top-left directional lighting, 2-tone opaque contact shadows, and ZERO text/letters.

Generates 12 Hunter-Gate Dungeon Pieces:
  1.  hg-f18-dng-gold-mana-cluster.png     (2x3 = 32x48px, tall_furniture)
  2.  hg-f18-dng-emerald-mana-cluster.png  (2x3 = 32x48px, tall_furniture)
  3.  hg-f18-dng-minecart-track-h.png      (3x1 = 48x16px, ground_deco, place=ground)
  4.  hg-f18-dng-excavator-drill-rig.png   (3x3 = 48x48px, vehicle)
  5.  hg-f18-dng-silver-chest-arank.png    (2x2 = 32x32px, low_furniture)
  6.  hg-f18-dng-mimic-cursed-chest.png    (2x2 = 32x32px, low_furniture)
  7.  hg-f18-dng-spike-floor-trap.png      (2x2 = 32x32px, ground_deco, place=ground)
  8.  hg-f18-dng-rune-seal-pedestal.png    (2x2 = 32x32px, low_furniture)
  9.  hg-f18-dng-frost-ice-spire.png       (2x3 = 32x48px, tall_furniture)
  10. hg-f18-dng-ice-crystal-arch.png      (4x3 = 64x48px, structure, doorway={dx:1,dy:2})
  11. hg-f18-dng-magma-vent-crater.png     (3x2 = 48x32px, low_furniture)
  12. hg-f18-dng-shadow-obelisk.png        (2x4 = 32x64px, landmark)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "meta_v25.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas locked to hunter-gate ramps."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def poly(self, pts: list[tuple[float, float]], c: Color) -> None:
        if len(pts) < 3:
            return
        miny = max(0, int(math.floor(min(pt[1] for pt in pts))))
        maxy = min(self.h - 1, int(math.ceil(max(pt[1] for pt in pts))))
        n = len(pts)
        for y in range(miny, maxy + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.px[y][x] = c

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata([px for row in self.px for px in row])
        img.save(path, format="PNG")


# ==============================================================================
# Shared 3/4 Geological, Crystal & Shadow Helpers
# ==============================================================================
def draw_ellipse_shadow(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    inner_c: Color,
    outer_c: Color,
) -> None:
    y0 = max(0, int(math.floor(cy - ry)))
    y1 = min(cv.h - 1, int(math.ceil(cy + ry)))
    x0 = max(0, int(math.floor(cx - rx)))
    x1 = min(cv.w - 1, int(math.ceil(cx - rx + 2 * rx)))
    for y in range(y0, y1 + 1):
        dy = (y - cy) / ry
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                cv.p_under(x, y, inner_c if d2 <= 0.62 else outer_c)


def draw_cavern_slate_base(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    seam_colors: tuple[Color, Color],
    snow_cap: bool = False,
    seed: int = 11,
) -> None:
    """3/4 faceted dark cavern slate mound with glowing base ore seams or snow."""
    # Contact shadow offset to SE (top-left lighting)
    draw_ellipse_shadow(
        cv,
        cx + 1.2,
        cy + 2.2,
        rx + 1.5,
        ry * 0.85,
        C("kuro", 0),
        C("pavement", 0) if not snow_cap else C("tile", 0),
    )

    y0 = max(0, int(math.floor(cy - ry)))
    y1 = min(cv.h - 1, int(math.ceil(cy + ry + 1)))
    x0 = max(0, int(math.floor(cx - rx)))
    x1 = min(cv.w - 1, int(math.ceil(cx + rx)))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            ang = math.atan2((y - cy) / ry, (x - cx) / rx)
            # Polygonal rock silhouette perturbation
            jag = (
                0.08 * math.sin(ang * 5.0 + seed)
                + 0.06 * math.cos(ang * 3.0 - seed * 0.7)
            )
            dx = (x - cx) / (rx * (1.0 + jag))
            dy = (y - cy) / (ry * (1.0 + jag))
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue

            if d2 > 0.84:
                cv.p(x, y, C("asphalt", 0) if not snow_cap else C("tile", 0))
                continue

            n = _hnoise(x, y, seed)
            # 3/4 top shelf vs front stepped cliff face
            if dy < -0.05:
                if snow_cap:
                    c = C("white", 5 if dx < 0 else 4) if n > 70 else C("coolwhite", 4)
                else:
                    c = C("stone", 3 if dx < -0.15 else 2) if n > 95 else C("asphalt", 3)
            elif dy < 0.38:
                if snow_cap and (dy < 0.16 + 0.12 * math.sin(x * 0.7)):
                    c = C("coolwhite", 4 if dx < 0 else 3)
                else:
                    c = C("asphalt", 2 if dx < 0 else 1) if n > 90 else C("stone", 1)
            else:
                c = C("asphalt", 1 if dx < -0.2 else 0)

            # Glowing crystal/ore seam cracks radiating from base center
            fissure = (
                abs((x - cx) + (y - cy) * 1.4) <= 0.75 and -0.25 <= dy <= 0.55
            ) or (
                abs((x - cx) - (y - cy) * 1.6) <= 0.75 and -0.15 <= dy <= 0.60
            )
            if fissure and d2 < 0.72:
                c = seam_colors[0] if (x + y) % 2 == 0 else seam_colors[1]
            cv.p(x, y, c)


def draw_hex_crystal_prism(
    cv: Canvas,
    top_cx: float,
    top_cy: float,
    bot_cx: float,
    bot_cy: float,
    half_w: float,
    cap_h: float,
    outline_c: Color,
    cap_bright: Color,
    cap_mid: Color,
    cap_shade: Color,
    face_left: Color,
    face_mid: Color,
    face_right: Color,
    gleam_c: Color,
    base_glow: Color,
) -> None:
    """3/4 tilted hexagonal crystal prism with explicit 3/4 top bevel cap & 3 vertical faces."""
    # Vertices of hexagonal top table + pyramid tip
    apex = (top_cx, top_cy - cap_h * 0.55)
    nw = (top_cx - half_w * 0.88, top_cy - cap_h * 0.10)
    ne = (top_cx + half_w * 0.88, top_cy - cap_h * 0.10)
    w_pt = (top_cx - half_w, top_cy + cap_h * 0.42)
    c_mid = (top_cx - half_w * 0.12, top_cy + cap_h * 0.68)
    c_mid_r = (top_cx + half_w * 0.36, top_cy + cap_h * 0.58)
    e_pt = (top_cx + half_w, top_cy + cap_h * 0.36)

    # Bottom vertices anchored into rock
    bw = (bot_cx - half_w * 0.96, bot_cy)
    bm = (bot_cx - half_w * 0.10, bot_cy + 2.0)
    bm_r = (bot_cx + half_w * 0.38, bot_cy + 1.5)
    be = (bot_cx + half_w * 0.96, bot_cy - 0.5)

    # 1. Three vertical prism faces
    cv.poly([w_pt, c_mid, bm, bw], face_left)
    cv.poly([c_mid, c_mid_r, bm_r, bm], face_mid)
    cv.poly([c_mid_r, e_pt, be, bm_r], face_right)

    # Internal diagonal refraction band + base seam glow on shaft
    y_min = int(min(w_pt[1], e_pt[1]))
    y_max = int(max(bm[1], bw[1], be[1]))
    for y in range(max(0, y_min), min(cv.h - 1, y_max) + 1):
        t = (y - y_min) / max(1, (y_max - y_min))
        for x in range(max(0, int(min(w_pt[0], bw[0])) - 1), min(cv.w - 1, int(max(e_pt[0], be[0])) + 1) + 1):
            cur = cv.get(x, y)
            if cur == face_left and ((x + y) % 7 in (0, 1)) and 0.18 < t < 0.72:
                cv.p(x, y, cap_bright)
            elif cur in (face_left, face_mid, face_right) and t > 0.80:
                if t > 0.90 or (x + y) % 2 == 0:
                    cv.p(x, y, base_glow)

    # 2. Crisp 3/4 Top Pyramidal/Hexagonal Cap Facets (NW sunlit, Center table, NE/SE bevel)
    cv.poly([apex, nw, w_pt, c_mid], cap_bright)
    cv.poly([apex, c_mid, c_mid_r], cap_mid)
    cv.poly([apex, ne, e_pt, c_mid_r], cap_shade)

    # 3. Crisp non-black dark material contour around outer silhouette
    outer = [apex, nw, w_pt, bw, bm, bm_r, be, e_pt, ne]
    for i in range(len(outer)):
        p1 = outer[i]
        p2 = outer[(i + 1) % len(outer)]
        cv.line(int(round(p1[0])), int(round(p1[1])), int(round(p2[0])), int(round(p2[1])), outline_c)

    # 4. Specular facet ridge lines (top-left illumination)
    cv.line(
        int(round(w_pt[0])) + 1,
        int(round(w_pt[1])),
        int(round(c_mid[0])),
        int(round(c_mid[1])),
        gleam_c,
    )
    cv.line(
        int(round(c_mid[0])),
        int(round(c_mid[1])),
        int(round(bm[0])),
        int(round(bm[1])) - 2,
        cap_bright,
    )
    cv.p(int(round(apex[0])), int(round(apex[1])) + 1, gleam_c)


# ==============================================================================
# 1. hg-f18-dng-gold-mana-cluster (2x3 = 32x48px)
# ==============================================================================
def build_gold_mana_cluster() -> Canvas:
    cv = Canvas(32, 48)
    draw_cavern_slate_base(
        cv,
        cx=15.5,
        cy=39.5,
        rx=13.0,
        ry=6.0,
        seam_colors=(C("aka", 7), C("orange", 5)),
        snow_cap=False,
        seed=17,
    )

    # Back-left secondary amber prism
    draw_hex_crystal_prism(
        cv,
        top_cx=8.0,
        top_cy=16.5,
        bot_cx=10.5,
        bot_cy=36.0,
        half_w=4.2,
        cap_h=5.2,
        outline_c=C("cha", 0),
        cap_bright=C("aka", 7),
        cap_mid=C("orange", 5),
        cap_shade=C("orange", 3),
        face_left=C("orange", 5),
        face_mid=C("orange", 4),
        face_right=C("orange", 2),
        gleam_c=C("white", 6),
        base_glow=C("cha", 7),
    )

    # Back-right angled golden prism
    draw_hex_crystal_prism(
        cv,
        top_cx=23.8,
        top_cy=13.5,
        bot_cx=21.2,
        bot_cy=35.5,
        half_w=4.4,
        cap_h=5.5,
        outline_c=C("cha", 0),
        cap_bright=C("aka", 7),
        cap_mid=C("cha", 7),
        cap_shade=C("orange", 3),
        face_left=C("orange", 5),
        face_mid=C("cha", 6),
        face_right=C("cha", 3),
        gleam_c=C("white", 6),
        base_glow=C("orange", 5),
    )

    # Towering central S-rank monarch golden prism
    draw_hex_crystal_prism(
        cv,
        top_cx=15.5,
        top_cy=6.2,
        bot_cx=15.8,
        bot_cy=37.5,
        half_w=5.6,
        cap_h=7.2,
        outline_c=C("cha", 0),
        cap_bright=C("aka", 7),
        cap_mid=C("orange", 5),
        cap_shade=C("orange", 3),
        face_left=C("orange", 5),
        face_mid=C("orange", 4),
        face_right=C("cha", 3),
        gleam_c=C("white", 6),
        base_glow=C("aka", 7),
    )

    # Foreground left & right jutting golden shards
    draw_hex_crystal_prism(
        cv,
        top_cx=8.2,
        top_cy=27.5,
        bot_cx=11.0,
        bot_cy=40.5,
        half_w=3.4,
        cap_h=4.2,
        outline_c=C("cha", 0),
        cap_bright=C("aka", 7),
        cap_mid=C("orange", 5),
        cap_shade=C("orange", 3),
        face_left=C("cha", 7),
        face_mid=C("orange", 4),
        face_right=C("orange", 2),
        gleam_c=C("white", 6),
        base_glow=C("aka", 7),
    )
    draw_hex_crystal_prism(
        cv,
        top_cx=22.8,
        top_cy=26.2,
        bot_cx=20.0,
        bot_cy=40.0,
        half_w=3.6,
        cap_h=4.4,
        outline_c=C("cha", 0),
        cap_bright=C("aka", 7),
        cap_mid=C("orange", 5),
        cap_shade=C("cha", 4),
        face_left=C("orange", 5),
        face_mid=C("orange", 4),
        face_right=C("orange", 1),
        gleam_c=C("white", 6),
        base_glow=C("orange", 5),
    )

    # Slate rock collar teeth overlapping base of crystals + floating S-rank mana motes
    for rx_c, ry_c in ((6, 39), (14, 41), (15, 42), (24, 39)):
        cv.rect(rx_c, ry_c, rx_c + 2, ry_c + 2, C("asphalt", 1))
        cv.p(rx_c, ry_c, C("stone", 3))

    for mx, my in ((5, 9), (26, 6), (28, 20)):
        cv.p(mx, my, C("white", 6))
        cv.p(mx + 1, my, C("orange", 5))
        cv.p(mx, my + 1, C("cha", 6))

    return cv


# ==============================================================================
# 2. hg-f18-dng-emerald-mana-cluster (2x3 = 32x48px)
# ==============================================================================
def build_emerald_mana_cluster() -> Canvas:
    cv = Canvas(32, 48)
    draw_cavern_slate_base(
        cv,
        cx=15.5,
        cy=39.5,
        rx=13.2,
        ry=6.2,
        seam_colors=(C("teal", 5), C("foliage", 6)),
        snow_cap=False,
        seed=43,
    )

    # Outer splayed emerald-teal ore blades
    draw_hex_crystal_prism(
        cv,
        top_cx=6.2,
        top_cy=19.0,
        bot_cx=10.5,
        bot_cy=36.5,
        half_w=3.8,
        cap_h=4.8,
        outline_c=C("foliage", 0),
        cap_bright=C("teal", 5),
        cap_mid=C("foliage", 5),
        cap_shade=C("teal", 2),
        face_left=C("foliage", 5),
        face_mid=C("lawn", 3),
        face_right=C("foliage", 2),
        gleam_c=C("white", 6),
        base_glow=C("teal", 5),
    )
    draw_hex_crystal_prism(
        cv,
        top_cx=25.2,
        top_cy=17.5,
        bot_cx=21.0,
        bot_cy=36.5,
        half_w=3.9,
        cap_h=5.0,
        outline_c=C("foliage", 0),
        cap_bright=C("foliage", 6),
        cap_mid=C("teal", 4),
        cap_shade=C("foliage", 2),
        face_left=C("teal", 4),
        face_mid=C("foliage", 4),
        face_right=C("foliage", 1),
        gleam_c=C("white", 6),
        base_glow=C("foliage", 6),
    )

    # Twin cathedral emerald-jade central columns (distinct silhouette from gold cluster)
    draw_hex_crystal_prism(
        cv,
        top_cx=12.2,
        top_cy=6.8,
        bot_cx=13.5,
        bot_cy=38.0,
        half_w=4.8,
        cap_h=6.6,
        outline_c=C("foliage", 0),
        cap_bright=C("foliage", 6),
        cap_mid=C("teal", 4),
        cap_shade=C("teal", 2),
        face_left=C("foliage", 5),
        face_mid=C("lawn", 4),
        face_right=C("foliage", 2),
        gleam_c=C("white", 6),
        base_glow=C("teal", 5),
    )
    draw_hex_crystal_prism(
        cv,
        top_cx=19.8,
        top_cy=9.2,
        bot_cx=18.5,
        bot_cy=38.2,
        half_w=4.6,
        cap_h=6.2,
        outline_c=C("foliage", 0),
        cap_bright=C("teal", 5),
        cap_mid=C("foliage", 5),
        cap_shade=C("foliage", 2),
        face_left=C("teal", 4),
        face_mid=C("foliage", 4),
        face_right=C("teal", 1),
        gleam_c=C("white", 6),
        base_glow=C("green", 5),
    )

    # Center foreground tabular emerald crystal with wide 3/4 top facet
    draw_hex_crystal_prism(
        cv,
        top_cx=15.5,
        top_cy=24.8,
        bot_cx=15.5,
        bot_cy=41.0,
        half_w=4.5,
        cap_h=5.6,
        outline_c=C("foliage", 0),
        cap_bright=C("green", 5),
        cap_mid=C("foliage", 5),
        cap_shade=C("teal", 2),
        face_left=C("foliage", 5),
        face_mid=C("teal", 3),
        face_right=C("foliage", 1),
        gleam_c=C("white", 6),
        base_glow=C("teal", 5),
    )

    # Glowing base ore vein seams + cavern slate teeth
    for gx, gy in ((8, 38), (9, 39), (22, 38), (23, 39), (15, 41)):
        cv.p(gx, gy, C("teal", 5))
    for rx_c, ry_c in ((5, 38), (11, 41), (20, 41), (25, 38)):
        cv.rect(rx_c, ry_c, rx_c + 1, ry_c + 1, C("asphalt", 1))
        cv.p(rx_c, ry_c, C("stone", 2))

    # Luminous emerald-cyan motes
    for mx, my in ((4, 11), (16, 3), (27, 9)):
        cv.p(mx, my, C("white", 6))
        cv.p(mx + 1, my, C("teal", 5))
        cv.p(mx, my + 1, C("foliage", 5))

    return cv


# ==============================================================================
# 3. hg-f18-dng-minecart-track-h (3x1 = 48x16px, place="ground")
# ==============================================================================
def build_minecart_track_h() -> Canvas:
    """Horizontally seamless (`x=0` <-> `x=47`) steel minecart rails on timber sleepers."""
    cv = Canvas(48, 16)

    # 1. Crushed cavern stone ballast bed (`y=1..14, x=0..47`), periodic modulo 48 for seamless X tiling
    for x in range(48):
        xm = x % 16  # 16px sub-period guarantees seamless x=0..47 wrap!
        top_edge = 1 if (xm in (1, 2, 5, 6, 9, 10, 11, 14, 15)) else 2
        bot_edge = 14 if (xm in (0, 2, 3, 6, 7, 8, 11, 12, 14)) else 13
        for y in range(top_edge, bot_edge + 1):
            if y == top_edge or y == bot_edge:
                cv.p(x, y, C("tarmac", 0))
            else:
                h = _hnoise(xm, y, 71)
                if h < 65:
                    cv.p(x, y, C("tarmac", 1))
                elif h < 150:
                    cv.p(x, y, C("tarmac", 2))
                elif h < 215:
                    cv.p(x, y, C("tarmac", 3))
                else:
                    cv.p(x, y, C("flagstone", 2))

    # 2. Six weathered timber sleepers spaced every 8px (`x = 2..5, 10..13, 18..21, 26..29, 34..37, 42..45`)
    for s_idx in range(6):
        sx0 = 2 + s_idx * 8
        sx1 = sx0 + 3
        # Cast shadow to right of sleeper on ballast
        for y in range(2, 15):
            if cv.get(sx1 + 1, y)[3] == 255:
                cv.p(sx1 + 1, y, C("asphalt", 0))
        # Sleeper 3/4 top wood face (`y=2..11`) + south end thickness (`y=12..13`)
        for y in range(2, 14):
            for x in range(sx0, sx1 + 1):
                if x == sx0 and y < 13:
                    cv.p(x, y, C("wood", 4 if (y + s_idx) % 3 else 3))
                elif y >= 12:
                    cv.p(x, y, C("darkwood", 1 if y == 13 else 2))
                elif x == sx1:
                    cv.p(x, y, C("darkwood", 2))
                else:
                    grain = (y + s_idx * 2 + x) % 4
                    cv.p(x, y, C("wood", 3 if grain in (0, 1) else 2))

    # 3. Parallel heavy steel I-beam rails across full `x=0..47` (`y=3..6` north, `y=9..12` south)
    for ry in (3, 9):
        for x in range(48):
            # Dark rail web + north outline (`ry`)
            cv.p(x, ry, C("steel", 1))
            # Sunlit 3/4 steel rail head (`ry + 1`) — expansion seam nick at x=23
            if x == 23:
                cv.p(x, ry + 1, C("steel", 2))
            else:
                cv.p(x, ry + 1, C("steel", 5 if (x % 8 != 7) else 4))
            # Steel gauge bevel (`ry + 2`)
            cv.p(x, ry + 2, C("steel", 3))
            # Under-rail shadow flange (`ry + 3`)
            cv.p(x, ry + 3, C("asphalt", 0))

        # Bolted tie-plates & weathered bronze/iron spikes on every sleeper
        for s_idx in range(6):
            sx0 = 2 + s_idx * 8
            cv.p(sx0, ry, C("ibushi", 2))
            cv.p(sx0 + 3, ry, C("ibushi", 2))
            cv.p(sx0, ry + 3, C("cha", 4))
            cv.p(sx0 + 3, ry + 3, C("ibushi", 1))

    return cv


# ==============================================================================
# 4. hg-f18-dng-excavator-drill-rig (3x3 = 48x48px)
# ==============================================================================
def build_excavator_drill_rig() -> Canvas:
    """Heavy 3/4 hunter mana-crystal mining drill rig on rubberized treads (`48x48`)."""
    cv = Canvas(48, 48)

    # 1. 2-Tone Opaque Ground Contact Shadow (`y=37..45, x=4..45`)
    draw_ellipse_shadow(cv, 26.0, 41.0, 20.0, 4.8, C("kuro", 0), C("pavement", 0))
    draw_ellipse_shadow(cv, 10.5, 41.5, 8.5, 3.2, C("kuro", 0), C("pavement", 0))

    # 2. Far-side (North-West) Rubberized Tread Pod (`x=14..35, y=26..34`)
    cv.rect(14, 26, 35, 33, C("kuro", 0))
    cv.rect(15, 27, 34, 30, C("asphalt", 3))
    for tx in range(16, 34, 3):
        cv.vline(tx, 27, 29, C("kuro", 1))

    # 3. Heavy Armored Hull & Rear Mana-Diesel Engine Deck (`x=17..44, y=17..36`)
    # Outer dark contour box with 3/4 beveled rear
    cv.poly([(18, 17), (41, 17), (44, 21), (44, 34), (17, 34), (17, 21)], C("kuro", 0))
    # 3/4 Top Engine Deck (`y=18..24, x=30..43`) — gunmetal + amber armor cowling
    cv.poly([(30, 18), (40, 18), (43, 21), (43, 24), (30, 24)], C("orange", 4))
    cv.hline(31, 40, 18, C("aka", 7))  # NW sunlit top bevel
    # Recessed gunmetal radiator louvers on top deck
    cv.rect(33, 19, 40, 22, C("steel", 1))
    for lx in range(34, 40, 2):
        cv.vline(lx, 19, 22, C("steel", 4))
    # Vertical Exhaust Stack (`x=40..42, y=9..18`)
    cv.rect(40, 9, 42, 18, C("kuro", 0))
    cv.vline(41, 10, 17, C("steel", 4))
    cv.hline(40, 42, 9, C("steel", 5))

    # Side Hull Armor Skirt (`y=24..34, x=18..43`) — hunter amber-gold + hazard chevrons + mana cell
    cv.rect(18, 24, 43, 31, C("orange", 4))
    cv.hline(18, 43, 24, C("orange", 5))
    cv.rect(34, 25, 43, 31, C("orange", 3))  # East side shaded
    # Glowing cyan mana-capacitor core cylinder on hull side (`x=34..40, y=26..29`)
    cv.rect(33, 25, 41, 30, C("steel", 1))
    cv.rect(34, 26, 40, 29, C("teal", 4))
    cv.hline(34, 39, 26, C("glass", 6))
    cv.vline(37, 26, 29, C("steel", 2))
    # Lower hazard chevron bumper (`y=31..33, x=18..43`)
    for y in range(31, 34):
        for x in range(18, 44):
            if ((x + y) % 6) < 3:
                cv.p(x, y, C("orange", 5 if y == 31 else 4))
            else:
                cv.p(x, y, C("kuro", 1))

    # 4. Reinforced Roll-Cage Cab (`x=18..33, y=7..25`) with Clear 3/4 Roof Plane (`y=7..14`)
    # Cab roof 3/4 top plane (`y=7..13, x=19..33`)
    cv.poly([(20, 7), (32, 7), (34, 11), (34, 13), (18, 13), (18, 10)], C("kuro", 0))
    cv.poly([(21, 8), (31, 8), (33, 11), (19, 11)], C("orange", 5))
    cv.hline(21, 31, 8, C("aka", 7))
    cv.hline(19, 33, 12, C("orange", 3))
    # Roof FOPS ribs + Twin halogen/mana floodlights at front of roof (`x=19..21` & `x=24..26`)
    cv.hline(22, 30, 10, C("orange", 4))
    for lx in (19, 24):
        cv.rect(lx, 10, lx + 2, 12, C("steel", 1))
        cv.p(lx, 11, C("white", 6))
        cv.p(lx + 1, 11, C("glass", 6))

    # Armored 3/4 Cockpit Glass & Roll Cage Pillars (`y=13..24, x=18..33`)
    cv.rect(18, 13, 33, 24, C("steel", 1))
    # Front-left sloped windshield (`x=19..25, y=14..22`)
    cv.rect(19, 14, 25, 22, C("glass", 2))
    cv.line(20, 15, 24, 19, C("glass", 6))
    cv.line(20, 16, 23, 19, C("glass", 5))
    cv.line(22, 14, 25, 17, C("glass", 4))
    # Side cab window (`x=27..31, y=14..21`)
    cv.rect(27, 14, 31, 21, C("glass", 1))
    cv.line(28, 15, 30, 17, C("glass", 5))
    # Heavy steel roll-cage bars
    cv.vline(18, 12, 24, C("kuro", 0))
    cv.vline(26, 13, 24, C("steel", 2))
    cv.vline(32, 13, 24, C("steel", 3))
    cv.vline(33, 13, 24, C("kuro", 0))

    # 5. Near-Side (Foreground) Heavy Rubberized Caterpillar Tread Pod (`x=19..42, y=33..43`)
    cv.poly([(21, 33), (40, 33), (42, 36), (42, 41), (40, 43), (21, 43), (19, 41), (19, 36)], C("kuro", 0))
    # 3/4 Top surface of rubber track (`y=34..36`) with cleats
    cv.hline(21, 40, 34, C("asphalt", 4))
    cv.hline(20, 41, 35, C("asphalt", 3))
    for tx in range(21, 41, 3):
        cv.p(tx, 34, C("kuro", 1))
        cv.p(tx, 35, C("kuro", 2))
    # Steel bogie frame & 3 roadwheels + drive sprockets (`y=36..42`)
    cv.rect(21, 36, 40, 41, C("steel", 1))
    cv.hline(22, 39, 37, C("orange", 3))
    for wx in (22, 28, 34, 39):
        cv.rect(wx - 1, 38, wx + 1, 41, C("steel", 3))
        cv.p(wx, 39, C("steel", 5))
        cv.p(wx, 40, C("kuro", 1))
    # Bottom track cleats
    for tx in range(21, 41, 2):
        cv.p(tx, 42, C("asphalt", 2))

    # 6. Hydraulic Boom Arms & Chrome Pistons (`x=10..22, y=19..33`)
    # Upper hydraulic cylinder (chrome rod + amber jacket)
    cv.line(19, 19, 13, 25, C("steel", 6))
    cv.line(19, 20, 13, 26, C("steel", 3))
    # Heavy articulated amber boom arm
    cv.poly([(21, 23), (23, 26), (14, 32), (11, 29)], C("kuro", 0))
    cv.poly([(21, 24), (22, 26), (14, 31), (12, 29)], C("orange", 5))
    cv.line(21, 25, 13, 30, C("orange", 3))

    # 7. Angled Tungsten-Mana Rotary Auger Drill Head (`x=2..16, y=26..43`)
    # Gearbox motor housing (`x=10..16, y=26..33`)
    cv.poly([(11, 26), (16, 28), (15, 34), (9, 31)], C("kuro", 0))
    cv.poly([(11, 27), (15, 29), (14, 33), (10, 31)], C("ibushi", 4))
    cv.p(12, 28, C("ibushi", 6))
    cv.p(13, 30, C("teal", 5))  # Mana torque indicator

    # Conical Spiral Auger Bit pointing SW (`(12,31)` -> tip `(3,41)`)
    # Draw conical tungsten body with helical cutting blades & glowing cyan mana flutes
    tip_x, tip_y = 3.0, 41.0
    base_x, base_y = 12.5, 31.5
    ux, uy = (tip_x - base_x), (tip_y - base_y)
    ulen = math.hypot(ux, uy)
    ux, uy = ux / ulen, uy / ulen
    px_n, py_n = -uy, ux  # Perpendicular normal (pointing NW when negative)

    for y in range(28, 44):
        for x in range(2, 17):
            rx = x - base_x
            ry = y - base_y
            along = rx * ux + ry * uy
            if along < -0.5 or along > ulen + 1.0:
                continue
            t = max(0.0, min(1.0, along / ulen))
            perp = rx * px_n + ry * py_n
            # Helical flute modulation along cone radius!
            spiral = math.sin(along * 1.65 + perp * 0.45)
            max_r = (1.0 - t * 0.84) * 4.7 + (0.65 if spiral > 0.25 else 0.0)
            if abs(perp) > max_r:
                continue
            if abs(perp) > max_r - 0.95 or along > ulen - 0.2:
                cv.p(x, y, C("steel", 0))
            elif spiral > 0.35:
                # Raised tungsten spiral cutting ridge
                cv.p(x, y, C("white", 6) if perp < 0 else C("steel", 5))
            elif spiral < -0.45 and t < 0.85:
                # Glowing mana-infused groove channel
                cv.p(x, y, C("glass", 6) if perp < 0 else C("teal", 4))
            else:
                cv.p(x, y, C("ibushi", 5 if perp < -0.5 else (3 if perp < 1.2 else 2)))

    # Carbide tip point + mana drilling sparks at ground impact (`x=2..7, y=40..44`)
    cv.p(3, 41, C("white", 6))
    cv.p(2, 42, C("steel", 5))
    cv.p(5, 43, C("aka", 7))
    cv.p(6, 43, C("orange", 5))
    cv.p(2, 39, C("teal", 5))

    return cv


# ==============================================================================
# 5. hg-f18-dng-silver-chest-arank (2x2 = 32x32px)
# ==============================================================================
def build_silver_chest_arank() -> Canvas:
    """Ornate brushed-silver & royal-navy A-rank relic chest (`32x32`)."""
    cv = Canvas(32, 32)

    # 1. 2-Tone Opaque Ground Contact Shadow (`y=26..30, x=3..29`)
    for y in range(26, 31):
        for x in range(3, 30):
            if (x in (3, 29) and y in (26, 30)):
                continue
            cv.p_under(x, y, C("kuro", 0) if y <= 28 and 5 <= x <= 27 else C("pavement", 0))

    # 2. Outer Silhouette Contour (`x=4..27, y=5..27`) — deep navy-steel `steel[0]`/`navy[0]`
    cv.poly([(6, 5), (25, 5), (27, 8), (27, 27), (4, 27), (4, 8)], C("steel", 0))

    # 3. Clear 3/4 Vaulted Top Lid Plane (`y=6..15, x=5..26` -> ~43% height!)
    for y in range(6, 16):
        lx = 6 if y == 6 else (5 if y >= 7 else 6)
        rx = 25 if y == 6 else 26
        for x in range(lx, rx + 1):
            # Ornate brushed-silver outer border & twin center straps (`x=5..6`, `11..12`, `19..20`, `25..26`)
            is_silver_trim = (
                y in (6, 15)
                or x in (lx, lx + 1, rx - 1, rx)
                or x in (11, 19)
            )
            if is_silver_trim:
                if y <= 8 and x < 22:
                    cv.p(x, y, C("white", 6 if (y == 6 and x < 16) else 5))
                elif y <= 12:
                    cv.p(x, y, C("white", 4 if x < 18 else 3))
                else:
                    cv.p(x, y, C("steel", 5 if x < 18 else 4))
            else:
                # Vaulted royal-navy enamel lid panels with top-left cylindrical sheen
                if y <= 7:
                    cv.p(x, y, C("blue", 4 if x < 18 else 3))
                elif y <= 10:
                    cv.p(x, y, C("navy", 4 if x < 17 else 3))
                elif y <= 13:
                    cv.p(x, y, C("navy", 3 if x < 16 else 2))
                else:
                    cv.p(x, y, C("navy", 1))

    # Rivet studs & filigree crown ridge along lid
    for rx_s in (6, 11, 19, 25):
        cv.p(rx_s, 8, C("white", 6))
        cv.p(rx_s, 13, C("white", 5))
    # Central top crest inlay (`x=14..17, y=9..12`)
    cv.rect(14, 9, 17, 12, C("white", 4))
    cv.rect(15, 10, 16, 11, C("teal", 4))
    cv.p(15, 10, C("glass", 6))

    # 4. Lid Seam Shadow (`y=16, x=4..27`)
    cv.hline(5, 26, 16, C("navy", 0))

    # 5. Front Vertical Chest Body (`y=17..26, x=5..26`)
    for y in range(17, 27):
        for x in range(5, 27):
            is_frame = (
                y == 26
                or x in (5, 6, 11, 19, 25, 26)
                or (y == 21 and x not in range(12, 20))
            )
            if is_frame:
                if x <= 6:
                    cv.p(x, y, C("white", 4 if y < 23 else 3))
                elif x >= 25:
                    cv.p(x, y, C("steel", 3 if y < 23 else 2))
                else:
                    cv.p(x, y, C("steel", 5 if y < 22 else 4))
            else:
                cv.p(x, y, C("navy", 2 if (y < 21 and x < 18) else 1))

    # Brushed-silver claw feet at front corners (`x=4..7` & `x=24..27`, `y=25..27`)
    for fx0 in (4, 24):
        cv.rect(fx0, 25, fx0 + 3, 27, C("steel", 0))
        cv.rect(fx0 + 1, 25, fx0 + 2, 26, C("white", 5 if fx0 == 4 else 3))

    # 6. Ornate Shield Lockplate + Glowing Cyan Mana Gem (`x=12..19, y=14..23`)
    cv.poly([(12, 14), (19, 14), (19, 20), (16, 23), (15, 23), (12, 20)], C("steel", 0))
    cv.poly([(13, 15), (18, 15), (18, 19), (16, 22), (15, 22), (13, 19)], C("white", 4))
    cv.hline(13, 17, 15, C("white", 6))
    # Gold-accented bezel + cyan mana core gem (`x=14..17, y=16..20`)
    cv.rect(14, 16, 17, 20, C("cha", 6))
    cv.rect(15, 17, 16, 19, C("teal", 4))
    cv.p(15, 17, C("white", 6))
    cv.p(16, 17, C("glass", 6))
    cv.p(15, 18, C("glass", 5))

    return cv


# ==============================================================================
# 6. hg-f18-dng-mimic-cursed-chest (2x2 = 32x32px)
# ==============================================================================
def build_mimic_cursed_chest() -> Canvas:
    """Sinister iron-bound dark chest slightly ajar revealing fangs, violet aura & amber eye."""
    cv = Canvas(32, 32)

    # 1. Cursed Violet-Shadow Ground Contact Pool (`y=25..30, x=2..29`)
    draw_ellipse_shadow(cv, 16.0, 27.8, 13.5, 3.0, C("navy", 0), C("pink", 0))

    # Rising violet shadow miasma wisps behind & around lid (`navy[1..4]`, `pink[1..3]`)
    wisps = [
        (3, 14, 2), (2, 11, 1), (3, 9, 3),
        (28, 15, 2), (29, 12, 1), (28, 9, 3),
        (7, 3, 2), (8, 2, 3), (22, 3, 2), (23, 2, 1),
    ]
    for wx, wy, wi in wisps:
        cv.p(wx, wy, C("navy", wi))
        cv.p_under(wx, wy + 1, C("pink", 1))

    # 2. Lower Chest Box (`y=18..28, x=4..27`)
    cv.rect(4, 18, 27, 27, C("darkwood", 0))
    for y in range(19, 27):
        for x in range(5, 27):
            if x in (5, 6, 25, 26) or y == 26:
                # Forged dark-iron bands
                cv.p(x, y, C("ibushi", 3 if (x <= 6 and y < 24) else 1))
            else:
                cv.p(x, y, C("darkwood", 3 if (y in (20, 23) and x < 18) else 2))
    # Iron corner spikes/feet
    for fx in (4, 25):
        cv.rect(fx, 25, fx + 2, 28, C("kuro", 0))
        cv.p(fx + 1, 26, C("ibushi", 4))

    # 3. Tilted Ajar 3/4 Upper Lid (`y=4..14, x=4..27` — lifted at front to expose gaping maw!)
    cv.poly([(6, 4), (25, 4), (27, 7), (27, 13), (4, 14), (4, 7)], C("darkwood", 0))
    for y in range(5, 14):
        lx = 6 if y == 5 else 5
        rx = 25 if y == 5 else 26
        for x in range(lx, rx + 1):
            is_iron = (
                y in (5, 13)
                or x in (lx, lx + 1, 11, 20, rx - 1, rx)
            )
            if is_iron:
                cv.p(x, y, C("ibushi", 4 if (y <= 8 and x < 18) else (3 if y <= 11 else 2)))
            else:
                # 3/4 dark cursed wood planks with woodgrain
                if y <= 7:
                    cv.p(x, y, C("wood", 3 if x < 17 else 2))
                elif y <= 10:
                    cv.p(x, y, C("darkwood", 4 if x < 17 else 3))
                else:
                    cv.p(x, y, C("darkwood", 2))
    # Spiked iron studs along top lid straps
    for sx in (6, 11, 20, 25):
        cv.p(sx, 6, C("white", 4))
        cv.p(sx, 10, C("ibushi", 5))

    # Broken/cursed iron lock hasp dangling from upper lid (`x=14..17, y=11..14`)
    cv.rect(14, 11, 17, 14, C("kuro", 0))
    cv.rect(15, 11, 16, 13, C("cha", 5))

    # 4. Gaping Sinister Maw Interior (`y=13..20, x=5..26`)
    cv.rect(5, 13, 26, 20, C("navy", 0))
    cv.rect(6, 14, 25, 19, C("red", 0))
    # Violet-crimson abyssal glow inside throat
    for x in range(8, 24):
        cv.p(x, 16, C("pink", 1 if x % 2 else 2))
        cv.p(x, 17, C("navy", 2 if x < 15 else 1))

    # Glowing Predatory Amber-Gold Eye peering from right-center of maw (`x=17..21, y=15..18`)
    cv.rect(17, 15, 21, 17, C("orange", 4))
    cv.hline(18, 20, 15, C("aka", 7))
    cv.hline(18, 20, 16, C("orange", 5))
    cv.vline(19, 15, 17, C("red", 0))  # Vertical slit pupil!
    cv.p(18, 15, C("white", 6))  # Eye glint

    # Curling crimson-violet mimic tongue (`x=9..15, y=17..22`)
    cv.poly([(10, 17), (15, 18), (13, 22), (8, 21)], C("red", 2))
    cv.line(10, 18, 13, 21, C("red", 4))
    cv.p(9, 21, C("pink", 3))

    # Jagged Ivory Fangs (upper row hanging from `y=13..16`, lower row jutting up from `y=18..20`)
    upper_fangs = [7, 10, 13, 16, 22, 24]
    for fx in upper_fangs:
        flen = 3 if fx in (10, 16, 22) else 2
        for dy in range(flen):
            cv.p(fx, 13 + dy, C("aka", 7) if dy == 0 else C("cha", 7))
        cv.p(fx + 1, 13, C("cha", 5))

    lower_fangs = [8, 12, 15, 19, 23]
    for fx in lower_fangs:
        flen = 3 if fx in (8, 19) else 2
        for dy in range(flen):
            cv.p(fx, 20 - dy, C("cha", 7) if dy > 0 else C("cha", 5))

    # Extra floating violet shadow sparks
    cv.p(4, 16, C("pink", 3))
    cv.p(27, 16, C("navy", 4))
    cv.p(26, 5, C("pink", 2))

    return cv


# ==============================================================================
# 7. hg-f18-dng-spike-floor-trap (2x2 = 32x32px, place="ground")
# ==============================================================================
def build_spike_floor_trap() -> Canvas:
    """Recessed 32x32 dungeon stone pressure grate with steel spikes & bronze warning border."""
    cv = Canvas(32, 32)

    # 1. Beveled Ancient Dungeon Stone Outer Slab (`x=1..30, y=1..30` with notched corners)
    for y in range(1, 31):
        for x in range(1, 31):
            if (x in (1, 30) and y in (1, 2, 29, 30)) or (y in (1, 30) and x in (1, 2, 29, 30)):
                continue
            if x == 1 or y == 1 or x == 30 or y == 30:
                cv.p(x, y, C("flagstone", 0))
            elif y == 2 or x == 2:
                cv.p(x, y, C("flagstone", 3 if (x + y) % 5 else 2))
            else:
                cv.p(x, y, C("flagstone", 2 if (x + y) % 4 else 1))

    # Masonry joint notches on outer stone curb
    for m in (10, 21):
        cv.vline(m, 2, 3, C("flagstone", 0))
        cv.vline(m, 28, 29, C("flagstone", 0))
        cv.hline(2, 3, m, C("flagstone", 0))
        cv.hline(28, 29, m, C("flagstone", 0))

    # 2. Warning Bronze Border Trim (`x=4..27, y=4..27`, thickness 2px)
    for y in range(4, 28):
        for x in range(4, 28):
            if 6 <= x <= 25 and 6 <= y <= 25:
                continue
            # Diagonal bronze-and-dark-iron warning bevel segments (zero text)
            seg = ((x + y) // 3) % 2
            if x in (4, 27) and y in (4, 27):
                cv.p(x, y, C("cha", 6))  # Corner bronze rivets
            elif seg == 0:
                cv.p(x, y, C("cha", 5 if (y <= 5 or x <= 5) else 4))
            else:
                cv.p(x, y, C("cha", 2))

    # 3. Recessed Pit Cavity (`x=6..25, y=6..25`) with 3/4 North & West Inner Step Walls
    cv.rect(6, 6, 25, 25, C("kuro", 0))
    # 3/4 visible north & west recessed stone pit walls (`y=6..7`, `x=6..7`)
    cv.hline(6, 25, 6, C("asphalt", 1))
    cv.hline(6, 25, 7, C("asphalt", 2))
    cv.vline(6, 6, 25, C("asphalt", 1))
    cv.vline(7, 7, 25, C("asphalt", 2))

    # Heavy recessed iron grate lattice (`x=8..25, y=8..25`) dividing 3x3 spike sockets
    for gy in (8, 13, 19, 25):
        cv.hline(7, 25, gy, C("steel", 2 if gy in (8, 13, 19) else 1))
    for gx in (8, 13, 19, 25):
        cv.vline(gx, 7, 25, C("steel", 2 if gx in (8, 13, 19) else 1))
    # Grate intersection rivets
    for gy in (8, 13, 19):
        for gx in (8, 13, 19):
            cv.p(gx, gy, C("steel", 3))

    # 4. Nine 3x3 Conical Steel Spikes (mix of half-emerged razor tips & poised socket tips)
    # Cell centers: rows at y_base in (12, 18, 24), cols at x_center in (10, 16, 22)
    socket_rows = [12, 18, 24]
    socket_cols = [10, 16, 22]
    for r_i, yb in enumerate(socket_rows):
        for c_i, xc in enumerate(socket_cols):
            # Dark socket collar
            cv.rect(xc - 1, yb - 2, xc + 2, yb, C("kuro", 0))
            emerged = (r_i + c_i) % 2 == 0 or (r_i == 1 and c_i == 1)
            if emerged:
                # Half-emerged 3/4 conical steel spike (`5px` tall)
                cv.p(xc, yb - 4, C("white", 6))
                cv.p(xc + 1, yb - 4, C("steel", 4))
                cv.p(xc, yb - 3, C("steel", 6))
                cv.p(xc + 1, yb - 3, C("steel", 3))
                cv.p(xc - 1, yb - 2, C("steel", 4))
                cv.p(xc, yb - 2, C("steel", 5))
                cv.p(xc + 1, yb - 2, C("steel", 2))
                cv.p(xc + 2, yb - 2, C("kuro", 1))
                cv.hline(xc - 1, xc + 1, yb - 1, C("steel", 2))
                # Subtle crimson battle-scar speck on 2 spikes
                if (r_i == 0 and c_i == 2) or (r_i == 2 and c_i == 0):
                    cv.p(xc + 1, yb - 3, C("brick", 3))
            else:
                # Poised retracted spike glinting inside dark socket
                cv.p(xc, yb - 2, C("steel", 5))
                cv.p(xc + 1, yb - 2, C("steel", 3))
                cv.p(xc, yb - 1, C("steel", 3))
                cv.p(xc + 1, yb - 1, C("steel", 1))

    return cv


# ==============================================================================
# 8. hg-f18-dng-rune-seal-pedestal (2x2 = 32x32px)
# ==============================================================================
def build_rune_seal_pedestal() -> Canvas:
    """Carved stone pedestal cradling a levitating crystalline cyan-violet mana orb (`32x32`)."""
    cv = Canvas(32, 32)

    # 1. 2-Tone Opaque Ground Contact Shadow (`y=26..30, x=4..28`)
    draw_ellipse_shadow(cv, 16.2, 28.0, 12.0, 2.8, C("kuro", 0), C("pavement", 0))

    # 2. Stepped Octagonal Stone Plinth Base (`y=23..29, x=5..26`)
    cv.poly([(7, 23), (24, 23), (26, 25), (26, 28), (24, 29), (7, 29), (5, 28), (5, 25)], C("stone", 0))
    # 3/4 Top tread of base step (`y=24..25`)
    cv.hline(7, 24, 24, C("stone", 4))
    cv.hline(6, 25, 25, C("stone", 3))
    # Front riser of base step (`y=26..28`)
    for x in range(6, 26):
        cv.vline(x, 26, 28, C("stone", 3 if x < 12 else (2 if x < 20 else 1)))

    # 3. Carved Fluted Stone Column Waist (`y=18..24, x=8..23`) with Glowing Seal Grooves
    cv.rect(8, 18, 23, 24, C("stone", 0))
    for y in range(19, 24):
        for x in range(9, 23):
            if x in (11, 20):
                cv.p(x, y, C("stone", 1))
            elif x in (15, 16) and 20 <= y <= 23:
                # Pure vertical geometric mana conduit channel (ZERO text)
                cv.p(x, y, C("teal", 5 if y == 20 else 4))
            else:
                cv.p(x, y, C("stone", 4 if x < 14 else (3 if x < 19 else 2)))
    # Horizontal cyan ring band on waist
    cv.hline(12, 19, 21, C("teal", 4))
    cv.p(15, 21, C("glass", 6))

    # 4. 3/4 Octagonal Altar Capital Top Table (`y=13..18, x=6..25`)
    cv.poly([(8, 13), (23, 13), (25, 15), (25, 17), (23, 18), (8, 18), (6, 17), (6, 15)], C("stone", 0))
    # Sunlit 3/4 top table surface (`y=14..16`) bathed in cyan orb under-glow
    for y in range(14, 17):
        lx = 8 if y == 14 else 7
        rx = 23 if y == 14 else 24
        for x in range(lx, rx + 1):
            dist = abs(x - 15.5)
            if dist < 3.5 and y in (14, 15):
                cv.p(x, y, C("glass", 6 if dist < 1.8 else 5))
            elif dist < 6.0 and y == 15:
                cv.p(x, y, C("teal", 4))
            else:
                cv.p(x, y, C("stone", 5 if x < 16 else 4))
    cv.hline(8, 23, 17, C("stone", 2))

    # 5. Four Curved Golden Prongs Cradling the Orb (`y=9..16`)
    # Back-left & back-right prongs (`x=8..10`, `x=21..23`, `y=9..14`)
    for px0, dir_x in ((8, 1), (23, -1)):
        cv.line(px0, 14, px0 - dir_x, 11, C("cha", 5))
        cv.line(px0 - dir_x, 11, px0, 9, C("orange", 5 if dir_x == 1 else 4))
        cv.p(px0, 8, C("aka", 7))
    # Front-left & front-right prongs (`x=6..9`, `x=22..25`, `y=10..16`)
    cv.poly([(6, 15), (8, 16), (9, 12), (7, 10)], C("cha", 0))
    cv.line(7, 15, 8, 11, C("orange", 5))
    cv.p(7, 10, C("aka", 7))

    cv.poly([(25, 15), (23, 16), (22, 12), (24, 10)], C("cha", 0))
    cv.line(24, 15, 23, 11, C("cha", 6))
    cv.p(24, 10, C("orange", 5))

    # 6. Levitating Crystalline Cyan-Violet Mana Orb (`cx=15.5, cy=8.2, r=5.4`)
    cx, cy, rad = 15.5, 8.2, 5.4
    for y in range(2, 15):
        for x in range(9, 23):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if d > rad:
                continue
            if d > rad - 0.95:
                # Faceted dark violet-indigo crystal rim
                cv.p(x, y, C("navy", 1 if dx > 0 else 2))
            elif d > rad - 2.1:
                # Swirling violet-sapphire outer mana shell
                cv.p(x, y, C("pink", 3) if (x + y) % 3 == 0 else C("navy", 4 if dx < 0 else 3))
            elif d > 1.9:
                # Luminous cyan-teal crystalline inner core
                cv.p(x, y, C("glass", 5 if dx < 0.5 else 4) if (x - y) % 2 == 0 else C("teal", 4))
            else:
                cv.p(x, y, C("glass", 6))

    # Crisp NW specular diamond gleam on orb + orbiting mana motes
    cv.rect(13, 5, 14, 6, C("white", 6))
    cv.p(15, 5, C("glass", 6))
    cv.p(17, 10, C("pink", 4))
    for mx, my, mc in ((7, 5, C("teal", 5)), (24, 4, C("pink", 4)), (11, 2, C("glass", 6))):
        cv.p(mx, my, mc)

    return cv


# ==============================================================================
# 9. hg-f18-dng-frost-ice-spire (2x3 = 32x48px)
# ==============================================================================
def build_frost_ice_spire() -> Canvas:
    """Red Gate pale-cyan & deep-blue glacial ice spire cluster on snow-dusted rock (`32x48`)."""
    cv = Canvas(32, 48)
    draw_cavern_slate_base(
        cv,
        cx=15.5,
        cy=39.5,
        rx=13.2,
        ry=6.2,
        seam_colors=(C("glass", 6), C("blue", 4)),
        snow_cap=True,
        seed=89,
    )

    # Back-left swept glacial fang
    draw_hex_crystal_prism(
        cv,
        top_cx=7.2,
        top_cy=15.0,
        bot_cx=10.8,
        bot_cy=37.0,
        half_w=4.3,
        cap_h=5.8,
        outline_c=C("glass", 0),
        cap_bright=C("white", 6),
        cap_mid=C("glass", 6),
        cap_shade=C("blue", 4),
        face_left=C("glass", 5),
        face_mid=C("blue", 4),
        face_right=C("blue", 2),
        gleam_c=C("white", 6),
        base_glow=C("coolwhite", 5),
    )

    # Back-right stepped glacier column
    draw_hex_crystal_prism(
        cv,
        top_cx=24.0,
        top_cy=12.0,
        bot_cx=21.2,
        bot_cy=36.8,
        half_w=4.5,
        cap_h=5.8,
        outline_c=C("glass", 0),
        cap_bright=C("white", 6),
        cap_mid=C("glass", 5),
        cap_shade=C("blue", 3),
        face_left=C("glass", 5),
        face_mid=C("glass", 3),
        face_right=C("blue", 1),
        gleam_c=C("white", 6),
        base_glow=C("coolwhite", 4),
    )

    # Towering central Red Gate glacial spire (`y=2..38`)
    draw_hex_crystal_prism(
        cv,
        top_cx=15.5,
        top_cy=5.2,
        bot_cx=15.5,
        bot_cy=38.5,
        half_w=5.5,
        cap_h=7.5,
        outline_c=C("glass", 0),
        cap_bright=C("white", 6),
        cap_mid=C("glass", 6),
        cap_shade=C("blue", 4),
        face_left=C("glass", 5),
        face_mid=C("blue", 4),
        face_right=C("blue", 2),
        gleam_c=C("white", 6),
        base_glow=C("white", 5),
    )

    # Internal translucent deep-sapphire refraction chevrons inside central spire
    for ry in (15, 22, 29):
        cv.line(12, ry + 2, 15, ry, C("white", 6))
        cv.line(16, ry, 19, ry + 2, C("blue", 1))

    # Foreground left & right frost shards + snowdrift cushions
    draw_hex_crystal_prism(
        cv,
        top_cx=9.0,
        top_cy=27.5,
        bot_cx=11.5,
        bot_cy=40.5,
        half_w=3.5,
        cap_h=4.4,
        outline_c=C("glass", 0),
        cap_bright=C("white", 6),
        cap_mid=C("glass", 6),
        cap_shade=C("blue", 3),
        face_left=C("glass", 6),
        face_mid=C("glass", 4),
        face_right=C("blue", 2),
        gleam_c=C("white", 6),
        base_glow=C("white", 5),
    )
    draw_hex_crystal_prism(
        cv,
        top_cx=22.2,
        top_cy=26.5,
        bot_cx=19.8,
        bot_cy=40.5,
        half_w=3.5,
        cap_h=4.4,
        outline_c=C("glass", 0),
        cap_bright=C("white", 6),
        cap_mid=C("glass", 5),
        cap_shade=C("blue", 3),
        face_left=C("glass", 5),
        face_mid=C("blue", 3),
        face_right=C("glass", 1),
        gleam_c=C("white", 6),
        base_glow=C("coolwhite", 5),
    )

    # Pillowy snowdrifts overlapping crystal bases (`y=38..42`)
    for sx0, sy0, sw in ((5, 38, 5), (12, 40, 7), (21, 39, 5)):
        cv.hline(sx0, sx0 + sw, sy0, C("white", 6))
        cv.hline(sx0, sx0 + sw, sy0 + 1, C("coolwhite", 4))

    # Floating frost diamond sparkles
    for fx, fy in ((4, 8), (27, 6), (28, 20)):
        cv.p(fx, fy, C("white", 6))
        cv.p(fx + 1, fy, C("glass", 5))
        cv.p(fx, fy + 1, C("blue", 4))

    return cv


# ==============================================================================
# 10. hg-f18-dng-ice-crystal-arch (4x3 = 64x48px, doorway={"dx":1,"dy":2})
# ==============================================================================
def build_ice_crystal_arch() -> Canvas:
    """Natural frozen archway of interlocking blue ice shards (`64x48`), central span `dx=1..2` clear."""
    cv = Canvas(64, 48)

    # IMPORTANT: Central doorway span `dx=1..2, dy=2` (`x=16..47, y=32..47`) MUST stay 100% transparent!
    # 1. Left & Right Pillar Snow-Dusted Cavern Bases strictly within `x=1..15` and `x=48..62`
    for side_x0, side_cx in ((1, 8.0), (48, 55.5)):
        # Contact shadow confined inside pillar column (`x=1..15` or `x=48..62`)
        for y in range(38, 47):
            for x in range(side_x0, side_x0 + 15):
                dx = (x - side_cx) / 7.2
                dy = (y - 42.5) / 4.2
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    cv.p_under(x, y, C("glass", 0) if d2 <= 0.6 else C("tile", 0))

        # Frozen slate & snow pedestal (`y=35..45`)
        cv.poly(
            [
                (side_x0 + 2, 35),
                (side_x0 + 12, 35),
                (side_x0 + 14, 39),
                (side_x0 + 13, 45),
                (side_x0 + 1, 45),
                (side_x0, 39),
            ],
            C("tile", 0),
        )
        cv.poly(
            [
                (side_x0 + 2, 36),
                (side_x0 + 12, 36),
                (side_x0 + 13, 39),
                (side_x0 + 1, 39),
            ],
            C("white", 5),
        )
        cv.hline(side_x0 + 3, side_x0 + 10, 36, C("white", 6))
        cv.rect(side_x0 + 2, 40, side_x0 + 12, 44, C("stone", 2))
        cv.rect(side_x0 + 7, 40, side_x0 + 12, 44, C("asphalt", 1))

    # 2. Left & Right Vertical Interlocking Ice Crystal Pillars (`x=2..15` & `x=48..61`, `y=11..42`)
    draw_hex_crystal_prism(
        cv,
        top_cx=7.5,
        top_cy=13.0,
        bot_cx=8.0,
        bot_cy=41.5,
        half_w=5.2,
        cap_h=5.8,
        outline_c=C("glass", 0),
        cap_bright=C("white", 6),
        cap_mid=C("glass", 6),
        cap_shade=C("blue", 4),
        face_left=C("glass", 5),
        face_mid=C("blue", 4),
        face_right=C("blue", 2),
        gleam_c=C("white", 6),
        base_glow=C("white", 5),
    )
    draw_hex_crystal_prism(
        cv,
        top_cx=56.0,
        top_cy=13.0,
        bot_cx=55.5,
        bot_cy=41.5,
        half_w=5.2,
        cap_h=5.8,
        outline_c=C("glass", 0),
        cap_bright=C("white", 6),
        cap_mid=C("glass", 5),
        cap_shade=C("blue", 3),
        face_left=C("glass", 5),
        face_mid=C("blue", 3),
        face_right=C("blue", 1),
        gleam_c=C("white", 6),
        base_glow=C("coolwhite", 5),
    )

    # Secondary outer buttress ice shards on pillars (`x=2..8` & `x=55..61`, `y=24..43`)
    draw_hex_crystal_prism(
        cv,
        top_cx=5.0,
        top_cy=25.5,
        bot_cx=6.2,
        bot_cy=42.5,
        half_w=3.3,
        cap_h=4.0,
        outline_c=C("glass", 0),
        cap_bright=C("white", 6),
        cap_mid=C("glass", 6),
        cap_shade=C("blue", 3),
        face_left=C("glass", 6),
        face_mid=C("glass", 4),
        face_right=C("blue", 2),
        gleam_c=C("white", 6),
        base_glow=C("white", 5),
    )
    draw_hex_crystal_prism(
        cv,
        top_cx=58.5,
        top_cy=25.5,
        bot_cx=57.2,
        bot_cy=42.5,
        half_w=3.3,
        cap_h=4.0,
        outline_c=C("glass", 0),
        cap_bright=C("white", 6),
        cap_mid=C("glass", 5),
        cap_shade=C("blue", 3),
        face_left=C("glass", 5),
        face_mid=C("blue", 3),
        face_right=C("glass", 1),
        gleam_c=C("white", 6),
        base_glow=C("coolwhite", 5),
    )

    # 3. Overhead Interlocking Crystalline Arch Span (`x=8..55, y=2..30`)
    # Vaulted arch soffit curve: `y_soffit(x)` rises from `y=30` at `x=15,48` up to `y=18` at `x=31.5`
    for x in range(8, 56):
        nx = (x - 31.5) / 21.0
        y_top = int(round(4.0 + 7.5 * (nx * nx)))
        y_ridge = y_top + 5  # Broad 5px 3/4 snow-and-ice top arch deck!
        if 15 <= x <= 48:
            span_n = (x - 31.5) / 17.5
            y_bot = int(round(18.5 + 10.5 * (span_n * span_n)))
        else:
            y_bot = 30

        # Faceted angular shard step every 6px so it reads as interlocking crystals, not smooth plastic
        shard_id = (x - 8) // 6
        y_top_s = y_top - (1 if shard_id in (2, 3, 5) else 0)
        y_bot_s = min(30, y_bot + (1 if (x in (19, 25, 38, 44)) else 0))

        for y in range(y_top_s, y_bot_s + 1):
            if y == y_top_s or y == y_bot_s:
                cv.p(x, y, C("glass", 0))
            elif y <= y_ridge:
                # 3/4 Top snow-and-crystal arch plane!
                if y == y_top_s + 1:
                    cv.p(x, y, C("white", 6 if x < 38 else 5))
                else:
                    cv.p(x, y, C("coolwhite", 5 if (shard_id % 2 == 0) else 4))
            elif y <= y_bot_s - 4:
                # Vertical faceted crystal front face of arch voussoirs
                if (x - 8) % 6 == 0:
                    cv.p(x, y, C("blue", 2))  # Interlocking shard seam
                elif (x - 8) % 6 in (1, 2):
                    cv.p(x, y, C("glass", 5))
                else:
                    cv.p(x, y, C("blue", 4 if x < 34 else 3))
            else:
                # Shadowed underside soffit of frozen arch
                cv.p(x, y, C("blue", 2 if y < y_bot_s - 1 else 1))

    # 4. Dramatic Central Keystone Ice Prism (`x=27..36, y=1..21`)
    draw_hex_crystal_prism(
        cv,
        top_cx=31.5,
        top_cy=4.2,
        bot_cx=31.5,
        bot_cy=20.0,
        half_w=4.2,
        cap_h=4.8,
        outline_c=C("glass", 0),
        cap_bright=C("white", 6),
        cap_mid=C("glass", 6),
        cap_shade=C("blue", 4),
        face_left=C("glass", 6),
        face_mid=C("glass", 4),
        face_right=C("blue", 2),
        gleam_c=C("white", 6),
        base_glow=C("glass", 5),
    )

    # 5. Sharp Hanging Icicle Stalactites along overhead span (strictly `y <= 30` so `dy=2` stays 0px!)
    icicles = [(18, 26, 4), (23, 22, 5), (28, 20, 4), (35, 20, 4), (40, 22, 5), (45, 26, 4)]
    for ix, iy0, ilen in icicles:
        for dy in range(ilen):
            yy = min(30, iy0 + dy)
            cv.p(ix, yy, C("white", 6) if dy < 2 else C("glass", 5))
            if dy < ilen - 1:
                cv.p(ix + 1, yy, C("blue", 2))

    # Guarantee 100% transparency in central passable span `dx=1..2, dy=2` (`x=16..47, y=32..47`)
    for y in range(32, 48):
        for x in range(16, 48):
            cv.p(x, y, TRANSPARENT)

    return cv


# ==============================================================================
# 11. hg-f18-dng-magma-vent-crater (3x2 = 48x32px)
# ==============================================================================
def build_magma_vent_crater() -> Canvas:
    """Cracked basalt lava fissure crater in 3/4 top-down view with molten orange-gold pool (`48x32`)."""
    cv = Canvas(48, 32)

    # 1. 2-Tone Opaque Ground Contact Shadow (`y=22..30, x=3..45`)
    draw_ellipse_shadow(cv, 24.5, 24.0, 21.0, 6.2, C("kuro", 0), C("asphalt", 0))

    # 2. Scorched Volcanic Basalt Rim Mound (`x=2..45, y=3..29`)
    cx, cy = 23.5, 16.5
    rx_o, ry_o = 21.2, 12.2
    for y in range(2, 30):
        for x in range(2, 46):
            ang = math.atan2((y - cy) / ry_o, (x - cx) / rx_o)
            jag = 0.07 * math.sin(ang * 6.0 + 1.2) + 0.05 * math.cos(ang * 4.0 - 0.5)
            dx = (x - cx) / (rx_o * (1.0 + jag))
            dy = (y - cy) / (ry_o * (1.0 + jag))
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue

            if d2 > 0.86:
                cv.p(x, y, C("kuro", 0))
                continue

            # Polygonal basalt rim slope shading (top-left lit, warm rim near caldera)
            n = _hnoise(x, y, 59)
            if d2 < 0.42:
                # Warm scorched inner lip
                cv.p(x, y, C("maple", 1) if n > 120 else C("kuro", 2))
            elif dy < -0.15:
                cv.p(x, y, C("kuro", 3 if dx < 0.1 else 2) if n > 85 else C("asphalt", 2))
            elif dy < 0.35:
                cv.p(x, y, C("kuro", 2 if dx < -0.1 else 1))
            else:
                cv.p(x, y, C("kuro", 1 if (n > 150 and dx < 0) else 0))

    # Radial glowing lava fissures cracking across the outer basalt slopes
    fissure_lines = [
        [(9, 14), (5, 13), (3, 15)],
        [(14, 23), (11, 26), (8, 27)],
        [(33, 23), (37, 26), (40, 26)],
        [(38, 14), (42, 13), (44, 15)],
        [(20, 6), (18, 4)],
        [(29, 6), (32, 4)],
    ]
    for seg in fissure_lines:
        for i in range(len(seg) - 1):
            x0, y0 = seg[i]
            x1, y1 = seg[i + 1]
            cv.line(x0, y0, x1, y1, C("orange", 4 if i == 0 else 3))
            cv.p(x0, y0, C("orange", 5))

    # 3. Recessed Caldera Throat (`x=9..38, y=7..23`):
    #    3/4 Visible North Inner Cliff Wall (`y=7..12`) + Molten Magma Pool (`y=11..22`)
    mcx, mcy = 23.5, 15.0
    mrx, mry = 14.2, 7.2
    for y in range(7, 24):
        for x in range(9, 39):
            ang = math.atan2((y - mcy) / mry, (x - mcx) / mrx)
            jag = 0.08 * math.cos(ang * 5.0 + 0.8)
            dx = (x - mcx) / (mrx * (1.0 + jag))
            dy = (y - mcy) / (mry * (1.0 + jag))
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue

            # North 3/4 vertical inner basalt cliff wall (`y < 11.5 + ...`) lit from below by lava!
            pool_dy = (y - (mcy + 1.8)) / (mry * 0.76)
            pool_d2 = dx * dx + pool_dy * pool_dy
            if pool_d2 > 1.0:
                if d2 > 0.84:
                    cv.p(x, y, C("kuro", 0))
                elif y >= 10:
                    cv.p(x, y, C("maple", 3 if (x % 3 == 0) else 2))
                else:
                    cv.p(x, y, C("maple", 1) if (x + y) % 2 == 0 else C("kuro", 1))
            else:
                # Molten incandescent magma pool!
                core_d = math.hypot(dx * 0.9, pool_dy)
                if core_d > 0.82:
                    cv.p(x, y, C("maple", 4))
                elif core_d > 0.58:
                    cv.p(x, y, C("orange", 4 if (x + y) % 2 == 0 else 5))
                elif core_d > 0.30:
                    cv.p(x, y, C("orange", 5) if (x * 3 + y) % 4 else C("aka", 7))
                else:
                    cv.p(x, y, C("aka", 7))

    # Floating dark cooled basalt crust islands on the magma surface (`x=14..18, y=15..17` & `x=28..32, y=17..19`)
    cv.rect(14, 15, 17, 16, C("kuro", 1))
    cv.hline(14, 17, 17, C("orange", 5))
    cv.rect(28, 17, 31, 18, C("kuro", 1))
    cv.hline(28, 31, 16, C("orange", 5))

    # Incandescent bubbling lava dome & rising ember sparks
    cv.rect(22, 15, 25, 17, C("aka", 7))
    cv.rect(23, 15, 24, 16, C("white", 6))
    for ex, ey, ec in ((16, 10, C("aka", 7)), (25, 9, C("white", 6)), (31, 11, C("orange", 5))):
        cv.p(ex, ey, ec)

    return cv


# ==============================================================================
# 12. hg-f18-dng-shadow-obelisk (2x4 = 32x64px)
# ==============================================================================
def build_shadow_obelisk() -> Canvas:
    """Towering black-stone monolith obelisk with 3/4 pyramidal cap, pure geometric violet runes & shards (`32x64`)."""
    cv = Canvas(32, 64)

    # 1. 2-Tone Shadow-Legion Contact Shadow (`y=56..62, x=2..29`)
    draw_ellipse_shadow(cv, 16.0, 59.0, 13.5, 3.4, C("navy", 0), C("kuro", 0))

    # 2. Stepped Black-Stone Altar Pedestal (`y=46..61, x=4..27`)
    # Lower tier (`y=53..61, x=4..27`)
    cv.poly([(6, 53), (25, 53), (27, 55), (27, 59), (25, 61), (6, 61), (4, 59), (4, 55)], C("kuro", 0))
    cv.hline(6, 25, 54, C("kawara", 3))
    cv.hline(5, 26, 55, C("kawara", 2))
    # Glowing violet geometric seal groove along lower step tread
    cv.hline(8, 23, 55, C("navy", 4))
    cv.hline(12, 19, 55, C("pink", 4))
    for x in range(5, 27):
        cv.vline(x, 56, 60, C("kuro", 2 if x < 13 else (1 if x < 21 else 0)))

    # Upper tier (`y=46..54, x=6..25`)
    cv.poly([(8, 46), (23, 46), (25, 48), (25, 53), (6, 53), (6, 48)], C("kuro", 0))
    cv.hline(8, 23, 47, C("kawara", 4))
    cv.hline(7, 24, 48, C("kawara", 3))
    for x in range(7, 25):
        cv.vline(x, 49, 53, C("kuro", 3 if x < 13 else (2 if x < 20 else 1)))
    # Geometric diamond node on pedestal front (pure symmetry, ZERO text)
    cv.p(15, 50, C("pink", 4))
    cv.p(16, 50, C("pink", 4))
    cv.p(15, 51, C("white", 6))
    cv.p(16, 51, C("navy", 5))

    # 3. Towering Tapered Black-Stone Monolith Shaft (`y=13..48, x=8..23`)
    for y in range(13, 49):
        t = (y - 13) / 35.0
        half_w = int(round(6.0 + t * 1.5))  # Tapers from 12px top to 15px base
        lx = 16 - half_w
        rx = 15 + half_w
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                cv.p(x, y, C("kuro", 0))
            elif x <= lx + 2:
                # Sunlit NW/left bevel plane
                cv.p(x, y, C("kawara", 3 if (y % 11 != 0) else 2))
            elif x >= rx - 2:
                # Deep shadowed SE/right bevel plane
                cv.p(x, y, C("kuro", 1 if x == rx - 2 else 0))
            else:
                # Broad front obsidian monolith face with subtle ashlar stone courses
                if y in (23, 35):
                    cv.p(x, y, C("kuro", 0))
                else:
                    cv.p(x, y, C("kuro", 2 if x < 16 else 1))

    # 4. Crisp 3/4 Pyramidal Cap Top Face (`y=3..14, x=9..22`)
    apex = (15.5, 3.0)
    nw = (10.0, 10.0)
    ne = (21.0, 10.0)
    sw = (10.0, 13.0)
    sm = (15.5, 14.5)
    se = (21.0, 13.0)
    # Left sunlit pyramidion facet, front-left facet, front-right shaded facet
    cv.poly([apex, nw, sw, sm], C("kawara", 4))
    cv.poly([apex, sm, se, ne], C("kawara", 2))
    cv.line(15, 3, 10, 10, C("kuro", 0))
    cv.line(16, 3, 21, 10, C("kuro", 0))
    cv.line(10, 13, 15, 14, C("kawara", 5))
    cv.line(16, 14, 21, 13, C("kuro", 1))
    cv.line(15, 4, 15, 14, C("kawara", 5))
    # Glowing violet apex resonance point
    cv.p(15, 3, C("white", 6))
    cv.p(16, 3, C("pink", 4))
    cv.p(15, 4, C("pink", 4))
    cv.p(16, 4, C("navy", 5))

    # 5. Pure Geometric Violet Shadow Resonance Lines on Shaft (100% geometric diamond/spine, ZERO letters/numbers!)
    # Central vertical resonance spine (`x=15..16, y=16..45`)
    for y in range(16, 46):
        cv.p(15, y, C("pink", 4 if y % 4 != 0 else 5))
        cv.p(16, y, C("navy", 5 if y % 4 != 0 else 4))

    # Upper Concentric Diamond Resonance Core (`cx=15.5, cy=21`)
    for dx, dy in ((-3, 0), (4, 0), (-2, -1), (3, -1), (-2, 1), (3, 1), (-1, -2), (2, -2), (-1, 2), (2, 2)):
        cv.p(15 + dx, 21 + dy, C("navy", 4))
    cv.rect(14, 20, 17, 22, C("pink", 4))
    cv.rect(15, 20, 16, 22, C("white", 6))

    # Mid & Lower Symmetrical Geometric Chevron Ribs (`y=29..31` and `y=38..40`, pure V-chevrons)
    for cy_rib in (29, 38):
        for off in range(1, 4):
            cv.p(15 - off, cy_rib - off + 2, C("pink", 3 if off < 3 else 2))
            cv.p(16 + off, cy_rib - off + 2, C("navy", 4 if off < 3 else 3))
        cv.rect(15, cy_rib + 1, 16, cy_rib + 2, C("white", 5))

    # 6. Four Hovering Dark-Mana Shards Orbiting the Obelisk (`x=2..6` & `x=25..29`)
    shards = [
        (4, 18, 2, 4),
        (27, 16, 2, 4),
        (3, 34, 2, 3),
        (28, 33, 2, 3),
    ]
    for scx, scy, srx, sry in shards:
        for dy in range(-sry, sry + 1):
            rw = max(0, srx - abs(dy) * srx // (sry + 1))
            for dx in range(-rw, rw + 1):
                xx, yy = scx + dx, scy + dy
                if abs(dx) == rw or abs(dy) == sry:
                    cv.p(xx, yy, C("navy", 3 if dy > 0 else 1))
                elif dy < 0:
                    cv.p(xx, yy, C("kawara", 4 if dx <= 0 else 2))
                else:
                    cv.p(xx, yy, C("pink", 4 if dy == sry - 1 else 3))
        cv.p(scx, scy, C("white", 6))

    return cv


# ==============================================================================
# Metadata & Verification Harness
# ==============================================================================
METADATA_V25 = [
    {
        "id": "hg-f18-dng-gold-mana-cluster",
        "name": "특급 황금 마정석 군락",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "hunter-gate",
            "dungeon",
            "mana-crystal",
            "gold",
            "s-rank",
            "mine",
            "cluster",
        ],
        "description": "어두운 동굴 점판암 암반을 뚫고 솟구친 3/4 육각 기둥형 황금·호박빛 S급 마정석 군락과 상단 정반사 결정면 및 발광 광맥 균열.",
    },
    {
        "id": "hg-f18-dng-emerald-mana-cluster",
        "name": "고순도 에메랄드 마정석 광맥",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "hunter-gate",
            "dungeon",
            "mana-crystal",
            "emerald",
            "teal",
            "ore-vein",
            "mine",
        ],
        "description": "동굴 광석 암반 위로 자라난 쌍둥이 주상절리 에메랄드·청록 마정석 결정 군락과 선명한 3/4 상단 결정 단면 및 하단 발광 이음매.",
    },
    {
        "id": "hg-f18-dng-minecart-track-h",
        "name": "채굴단 수평 광차 레일",
        "type": "ground_deco",
        "place": "ground",
        "w": 3,
        "h": 1,
        "tags": [
            "hunter-gate",
            "dungeon",
            "mine",
            "minecart-track",
            "rail",
            "horizontal",
            "ground",
        ],
        "description": "파쇄된 동굴 자갈 도상과 풍화된 침목 위로 강철 I형 광차 레일과 타이플레이트 볼트가 좌우 연속 타일링되도록 체결된 채굴단 수평 광차 레일.",
    },
    {
        "id": "hg-f18-dng-excavator-drill-rig",
        "name": "마정석 회전 굴착기",
        "type": "vehicle",
        "w": 3,
        "h": 3,
        "tags": [
            "hunter-gate",
            "dungeon",
            "mine",
            "vehicle",
            "excavator",
            "drill-rig",
            "machinery",
        ],
        "description": "고무 트레드 무한궤도와 롤케이지 루프 캡, 유압 실린더 암, 청록 마나 홈이 파인 사선 텅스텐 회전 오거 드릴 비트를 갖춘 3/4 헌터 마정석 회전 굴착기.",
    },
    {
        "id": "hg-f18-dng-silver-chest-arank",
        "name": "A급 은장 성유물 보물상자",
        "type": "low_furniture",
        "w": 2,
        "h": 2,
        "tags": [
            "hunter-gate",
            "dungeon",
            "loot",
            "chest",
            "treasure",
            "silver",
            "a-rank",
        ],
        "description": "선명한 3/4 아치형 로열 네이비·브러시드 실버 상판 뚜껑과 발광 시안 마석이 박힌 전면 방패형 잠금장식을 갖춘 A급 은장 성유물 보물상자.",
    },
    {
        "id": "hg-f18-dng-mimic-cursed-chest",
        "name": "저주받은 미믹 보물상자",
        "type": "low_furniture",
        "w": 2,
        "h": 2,
        "tags": [
            "hunter-gate",
            "dungeon",
            "loot",
            "mimic",
            "cursed-chest",
            "monster",
            "trap",
        ],
        "description": "살짝 벌어진 3/4 흑철 결속 고목 뚜껑 사이로 날카로운 상아 송곳니와 보랏빛 그림자 오라, 번뜩이는 호박색 괴수 눈동자가 드러나는 저주받은 미믹 보물상자.",
    },
    {
        "id": "hg-f18-dng-spike-floor-trap",
        "name": "고대 석판 강철 가시 함정",
        "type": "ground_deco",
        "place": "ground",
        "w": 2,
        "h": 2,
        "tags": [
            "hunter-gate",
            "dungeon",
            "trap",
            "spike-trap",
            "grate",
            "pressure-plate",
            "ground",
        ],
        "description": "청동 경고 테두리가 둘러진 오목한 고대 석판 감압 격자 구멍 위로 반쯤 솟아오른 3x3 강철 원뿔 가시가 번뜩이는 바닥 함정.",
    },
    {
        "id": "hg-f18-dng-rune-seal-pedestal",
        "name": "마력 봉인구 제어 석대",
        "type": "low_furniture",
        "w": 2,
        "h": 2,
        "tags": [
            "hunter-gate",
            "dungeon",
            "pedestal",
            "rune-seal",
            "mana-orb",
            "altar",
            "control",
        ],
        "description": "조각된 3/4 팔각 석조 제단 상판과 네 갈래 황금 발톱 프롱 위로 결정질 시안·바이올렛 마력 구체가 부유하는 마력 봉인구 제어 석대.",
    },
    {
        "id": "hg-f18-dng-frost-ice-spire",
        "name": "레드게이트 만년설 빙기둥",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "hunter-gate",
            "dungeon",
            "red-gate",
            "frost",
            "ice-spire",
            "glacier",
            "snow",
        ],
        "description": "만년설이 내려앉은 동토 암반 위로 솟구친 페일 시안·딥 블루 반투명 굴절 질감의 레드게이트 혹한 빙기둥 군락.",
    },
    {
        "id": "hg-f18-dng-ice-crystal-arch",
        "name": "혹한 동굴 얼음 결정 아치",
        "type": "structure",
        "w": 4,
        "h": 3,
        "doorway": {"dx": 1, "dy": 2},
        "tags": [
            "hunter-gate",
            "dungeon",
            "red-gate",
            "frost",
            "ice-arch",
            "doorway",
            "structure",
        ],
        "description": "서로 맞물린 푸른 빙하 결정 기둥과 고드름 종유석이 보행 가능한 중앙 통로(dx=1..2) 위로 3/4 설원 아치를 이루는 혹한 동굴 얼음 결정 아치.",
    },
    {
        "id": "hg-f18-dng-magma-vent-crater",
        "name": "화염 던전 마그마 분출구",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "dungeon",
            "lava",
            "magma",
            "crater",
            "volcanic",
            "fire",
        ],
        "description": "검게 그을린 다각형 현무암 균열 분화구와 3/4 내부 암벽 단면 아래로 주황·황금빛 용융 마그마 웅덩이가 끓어오르는 화염 던전 마그마 분출구.",
    },
    {
        "id": "hg-f18-dng-shadow-obelisk",
        "name": "그림자 군단 공명 오벨리스크",
        "type": "landmark",
        "w": 2,
        "h": 4,
        "tags": [
            "hunter-gate",
            "dungeon",
            "shadow",
            "obelisk",
            "monolith",
            "landmark",
            "violet-rune",
        ],
        "description": "선명한 3/4 피라미드 캡 상단면과 순수 기하학 보랏빛 그림자 공명 문양(무문자), 좌우 부유 암흑 마력 파편을 거느린 그림자 군단 흑석 오벨리스크.",
    },
]

BUILDERS: list[tuple[str, Callable[[], Canvas], tuple[int, int]]] = [
    ("hg-f18-dng-gold-mana-cluster.png", build_gold_mana_cluster, (32, 48)),
    ("hg-f18-dng-emerald-mana-cluster.png", build_emerald_mana_cluster, (32, 48)),
    ("hg-f18-dng-minecart-track-h.png", build_minecart_track_h, (48, 16)),
    ("hg-f18-dng-excavator-drill-rig.png", build_excavator_drill_rig, (48, 48)),
    ("hg-f18-dng-silver-chest-arank.png", build_silver_chest_arank, (32, 32)),
    ("hg-f18-dng-mimic-cursed-chest.png", build_mimic_cursed_chest, (32, 32)),
    ("hg-f18-dng-spike-floor-trap.png", build_spike_floor_trap, (32, 32)),
    ("hg-f18-dng-rune-seal-pedestal.png", build_rune_seal_pedestal, (32, 32)),
    ("hg-f18-dng-frost-ice-spire.png", build_frost_ice_spire, (32, 48)),
    ("hg-f18-dng-ice-crystal-arch.png", build_ice_crystal_arch, (64, 48)),
    ("hg-f18-dng-magma-vent-crater.png", build_magma_vent_crater, (48, 32)),
    ("hg-f18-dng-shadow-obelisk.png", build_shadow_obelisk, (32, 64)),
]


def _assert_structural_invariants(filename: str, cv: Canvas) -> None:
    if filename == "hg-f18-dng-ice-crystal-arch.png":
        # Central passable span dx=1..2, dy=2 (x=16..47, y=32..47) must be 100% transparent
        blocked = sum(
            1 for y in range(32, 48) for x in range(16, 48) if cv.get(x, y)[3] != 0
        )
        assert blocked == 0, f"{filename}: central doorway span has {blocked} opaque pixels"
        # Both pillars dx=0,dy=2 and dx=3,dy=2 must be solidly anchored
        left_p = sum(1 for y in range(32, 48) for x in range(0, 16) if cv.get(x, y)[3] == 255)
        right_p = sum(1 for y in range(32, 48) for x in range(48, 64) if cv.get(x, y)[3] == 255)
        assert left_p >= 80 and right_p >= 80, f"{filename}: weak arch pillar base ({left_p}, {right_p})"

    elif filename == "hg-f18-dng-minecart-track-h.png":
        # Verify horizontal rail continuity at x=0 and x=47
        for ry in (4, 5, 10, 11):
            assert cv.get(0, ry)[3] == 255 and cv.get(47, ry)[3] == 255, (
                f"{filename}: rail discontinuous at y={ry}"
            )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_v25.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    meta_out: Path = args.meta_out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out.parent.mkdir(parents=True, exist_ok=True)

    assert len(BUILDERS) == 12 and len(METADATA_V25) == 12

    # Stage on same filesystem as out_dir.parent so os.replace is strictly atomic
    with tempfile.TemporaryDirectory(
        prefix=".tmp_ogv2_v25_hunter_dng_", dir=str(out_dir.parent)
    ) as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            _assert_structural_invariants(filename, cv)
            stage_path = stage_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:38s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels} adj_dl={rep.adj_oklab_dl:.2f}"
            )
            if not rep.ok:
                all_ok = False
            else:
                staged_files.append(stage_path)

        if not all_ok:
            return 1

        meta_stage = stage_dir / "meta_v25.json"
        meta_stage.write_text(
            json.dumps(METADATA_V25, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        for stage_path in staged_files:
            dest = out_dir / stage_path.name
            os.replace(stage_path, dest)
            if args.preview_4x_dir is not None:
                pdir = args.preview_4x_dir.resolve()
                pdir.mkdir(parents=True, exist_ok=True)
                with Image.open(dest) as im:
                    im4 = im.resize(
                        (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                    )
                    im4.save(pdir / stage_path.name)

        os.replace(meta_stage, meta_out)
        print(f"[META] Atomically wrote {len(METADATA_V25)} entries -> {meta_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
