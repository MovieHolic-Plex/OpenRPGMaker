#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH02 batch ph02_b01.

Slug: ph02_jurassic_flora_jungle / Batch: ph02_b01
Title: 아라우카리아·메타세쿼이아·은행 고대 침엽수군 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down with clustered multi-lobed organic foliage
(overlapping layered leaf puffs, tiered boughs, serrated conifer needles, textured bark trunks).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "ph02_b01"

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
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to prehistoric.json RGBA tuples."""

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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Botanical Pixel-Art Helpers: Jagged Ground Shadows, Flared Bark Trunks,
# and Multi-Lobed Serrated Leaf Clusters (NEVER smooth oval blobs!)
# ---------------------------------------------------------------------------
def draw_scalloped_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Two-tone scalloped pixel-art ground shadow like mc-c-city-tree-keyaki.png."""
    asp = R["asphalt"]
    ink = R["ink"]
    x_min = max(0, int(cx - rx - 3))
    x_max = min(c.w - 1, int(cx + rx + 3))
    y_min = max(0, int(cy - ry - 2))
    y_max = min(c.h - 1, int(cy + ry + 2))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if c.buf[y, x, 3] != 0:
                continue
            ang = math.atan2((y - cy) / max(0.5, ry), (x - cx) / max(0.5, rx))
            jag = 0.08 * math.sin(ang * 14.0) + 0.05 * math.cos(ang * 9.0)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.78 + jag:
                c.px(x, y, ink[0])
            elif dist <= 1.0 + jag:
                c.px(x, y, asp[1])


def draw_flared_bark_trunk(
    c: Canvas,
    cx_top: float,
    cx_bot: float,
    y_top: int,
    y_bot: int,
    w_top: float,
    w_mid: float,
    w_root: float,
    bark_cols: list[RGBA],
    style: str = "fluted",
    seed: int = 1,
) -> None:
    """Draw a textured prehistoric tree trunk with flared 3/4 buttress roots.

    bark_cols: [outline_dark, deep_shadow, mid_shadow, mid_lit, highlight]
    """
    c_out, c_shd, c_mid, c_lit, c_hi = bark_cols
    h = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / h
        # S-curve or lean interpolation
        cx = cx_top + (cx_bot - cx_top) * (0.5 - 0.5 * math.cos(t * math.pi))
        if t < 0.72:
            hw = w_top + (w_mid - w_top) * (t / 0.72)
        else:
            rt = (t - 0.72) / 0.28
            hw = w_mid + (w_root - w_mid) * (rt * rt)

        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            # Buttress root notches along very bottom rows (t > 0.88)
            if t > 0.89 and span >= 8:
                rel_c = (x - cx) / max(1.0, hw)
                if 0.18 < abs(rel_c) < 0.42 and t > 0.93:
                    continue
            if x == x0 or x == x1:
                c.px(x, y, c_out)
                continue
            u = (x - x0) / span  # 0.0 left .. 1.0 right
            hval = ((x * 37 + y * 17 + seed * 13) % 19) / 19.0
            if style == "scaly":
                # Araucaria horizontal/diamond bark armor rings
                ring = (y + (x % 2)) % 3 == 0
                if ring:
                    col = c_shd if u > 0.45 else c_mid
                elif u < 0.32:
                    col = c_hi if hval > 0.4 else c_lit
                elif u < 0.68:
                    col = c_lit if hval > 0.55 else c_mid
                else:
                    col = c_shd
            elif style == "bubbly":
                # Wollemi bubbly chocolate-nodule bark
                nod = ((x * 7 + y * 11 + seed) % 5) == 0
                if nod:
                    col = c_hi if u < 0.5 else c_mid
                elif u < 0.35:
                    col = c_lit
                elif u < 0.72:
                    col = c_mid
                else:
                    col = c_shd
            else:
                # Fluted vertical redwood / cypress / ginkgo bark ridges
                flute = ((x + (y // 5) + seed) % 3) == 0
                if u < 0.26:
                    col = c_hi if not flute else c_lit
                elif u < 0.58:
                    col = c_lit if not flute else c_mid
                elif u < 0.82:
                    col = c_mid if not flute else c_shd
                else:
                    col = c_shd
            c.px(x, y, col)


def draw_thick_branch(c: Canvas, x0: int, y0: int, x1: int, y1: int, dark: RGBA, lit: RGBA) -> None:
    """Draw a 2-3px woody branch visible between foliage bough tiers."""
    c.line(x0, y0 + 1, x1, y1 + 1, dark)
    c.line(x0, y0, x1, y1, lit)
    c.line(x0, y0 - 1, x1, y1 - 1, dark)


def draw_serrated_puff(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    cols: list[RGBA],
    seed: int = 1,
    spikiness: float = 0.24,
    flat_bottom: float = 0.0,
    light_bias: tuple[float, float] = (-0.32, -0.36),
) -> None:
    """Draw ONE multi-tufted, serrated pixel-art foliage lobe/puff.

    cols = [c0_outline, c1_deep_crevice, c2_dark_mid, c3_mid, c4_bright, c5_sun_tip]
    Uses multi-harmonic angular serration + interior 2-3px leaf-clump dithering so it
    NEVER forms a smooth oval or flat circle!
    """
    c0, c1, c2, c3, c4, c5 = cols
    pad = int(max(rx, ry) * 0.4) + 3
    x_min = max(0, int(cx - rx - pad))
    x_max = min(c.w - 1, int(cx + rx + pad))
    y_min = max(0, int(cy - ry - pad))
    y_max = min(c.h - 1, int(cy + ry + pad))

    p1 = (seed * 1.73) % 6.28
    p2 = (seed * 2.91) % 6.28
    p3 = (seed * 4.17) % 6.28

    mask: set[tuple[int, int]] = set()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            if flat_bottom > 0.0 and dy > 0.0:
                dy = dy * (1.0 + flat_bottom)
            ang = math.atan2(dy, dx)
            # Multi-lobed + needle-tooth boundary perturbation
            tooth = (
                spikiness * 0.55 * math.sin(ang * 7.0 + p1)
                + spikiness * 0.35 * math.cos(ang * 13.0 + p2)
                + spikiness * 0.22 * math.sin(ang * 19.0 + p3)
            )
            r_lim = 1.0 + tooth
            dist = math.hypot(dx, dy)
            if dist <= r_lim:
                mask.add((x, y))

    # Render interior leaf micro-clusters & serrated dark silhouette border
    lx_b, ly_b = light_bias
    for x, y in mask:
        is_edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if is_edge:
            # Top-left sunlit leaf tips use c1/c2 instead of solid heavy black box; bottom/right uses c0
            if dx + dy < -0.55 and ((x + y + seed) % 3 != 0):
                c.px(x, y, c2)
            elif dx + dy < 0.15:
                c.px(x, y, c1)
            else:
                c.px(x, y, c0)
            continue

        # 2x2 / 3x2 pixel leaf-tuft micro-clustering inside the lobe
        gx = (x + seed) // 2
        gy = (y + (x // 3) + seed) // 2
        tuft = ((gx * 31 + gy * 17 + seed * 7) % 17) / 17.0 - 0.5  # -0.5..+0.5
        # Micro-crevice notch inside puff so leaves break into sub-clusters
        notch = ((x * 13 + y * 29 + seed * 5) % 11 == 0) and (dy > -0.1)

        # Directional illumination from top-left
        illum = -(dx * 0.52 + dy * 0.68) + tuft * 0.38
        dist_light = math.hypot(dx - lx_b, dy - ly_b)
        illum += max(0.0, 0.45 - dist_light * 0.42)

        if notch and illum < 0.25:
            col = c1
        elif illum > 0.66:
            col = c5
        elif illum > 0.36:
            col = c4
        elif illum > 0.06:
            col = c3
        elif illum > -0.26:
            col = c2
        else:
            col = c1
        c.px(x, y, col)

    # Extra crisp spiky conifer needle / leaf tips jutting 1px out around perimeter!
    for i in range(14):
        ang = (2.0 * math.pi * i / 14.0) + p1 * 0.3
        tx = int(round(cx + (rx + 0.7) * math.cos(ang)))
        ty = int(round(cy + (ry * (0.75 if (flat_bottom > 0 and math.sin(ang) > 0) else 1.0) + 0.6) * math.sin(ang)))
        if (tx, ty) not in mask:
            # Only attach if touching mask
            if any((tx + ox, ty + oy) in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                tip_col = c4 if (math.cos(ang) + math.sin(ang) < -0.3) else (c2 if math.sin(ang) < 0.3 else c0)
                c.px(tx, ty, tip_col)


def draw_conifer_whorl_bough(
    c: Canvas,
    cx: float,
    cy: float,
    half_w: float,
    droop: float,
    thickness: float,
    cols: list[RGBA],
    seed: int = 1,
) -> None:
    """Draw a wide, serrated prehistoric conifer bough tier (for Sequoia, Wollemi, Cypress, Araucaria).

    Creates sweeping scalloped needle sprays left-to-right with jagged hanging needle teeth
    along the bottom and bright clustered needle puffs along the top ridge!
    """
    c0, c1, c2, c3, c4, c5 = cols
    x0 = max(1, int(round(cx - half_w)))
    x1 = min(c.w - 2, int(round(cx + half_w)))
    for x in range(x0, x1 + 1):
        u = (x - cx) / max(1.0, half_w)  # -1 .. +1
        au = abs(u)
        # Crown arch + scalloped sub-lobes across bough width
        lobe_wave = 1.4 * math.sin(u * 9.5 + seed) + 0.8 * math.cos(u * 17.0 + seed * 2)
        y_center = cy + droop * (u * u) - 0.6 * math.cos(u * math.pi)
        local_h = max(1.6, thickness * (1.0 - 0.58 * (au ** 1.4)) + lobe_wave * 0.45)
        yt = int(round(y_center - local_h * 0.55 + lobe_wave * 0.3))
        # Serrated hanging needle teeth on bottom edge
        tooth_bot = ((x * 7 + seed * 3) % 3)
        yb = int(round(y_center + local_h * 0.55 + (1 if tooth_bot == 0 else 0)))

        for y in range(yt, yb + 1):
            if y == yb or x == x0 or x == x1:
                c.px(x, y, c0 if (u > -0.2 or y == yb) else c1)
                continue
            if y == yt:
                c.px(x, y, c4 if u < 0.15 else c2)
                continue
            v = (y - yt) / max(1, yb - yt)  # 0 top .. 1 bottom
            clump = ((x // 2) * 19 + (y // 2) * 11 + seed * 5) % 9 / 9.0 - 0.45
            illum = (0.55 - v * 0.95) - u * 0.32 + clump * 0.35
            # Deep vertical needle-spray crevices dividing sub-boughs
            if int(round(u * 6)) != int(round((u - 0.08) * 6)) and v > 0.35 and ((x + y) % 2 == 0):
                col = c1
            elif illum > 0.48:
                col = c5
            elif illum > 0.22:
                col = c4
            elif illum > -0.05:
                col = c3
            elif illum > -0.32:
                col = c2
            else:
                col = c1
            c.px(x, y, col)


# ---------------------------------------------------------------------------
# 1. ph-w02-tre-ara (4x5 = 64x80, Class A)
# Towering ancient araucaria pine with tiered umbrella-like clustered multi-lobed foliage crowns and scaly bark.
# ---------------------------------------------------------------------------
def make_tre_ara() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]

    draw_scalloped_shadow(c, 32.0, 73.0, 22.0, 4.8)

    # Armored scaly Araucaria trunk rising high into the umbrella crown (y=18..74)
    bark = [dw[0], dw[2], wod[3], ced[3], ced[5]]
    draw_flared_bark_trunk(c, 31.5, 32.0, 18, 74, 2.2, 3.8, 8.5, bark, style="scaly", seed=3)

    # Exposed sweeping upturned candelabra branches supporting umbrella pads!
    branches = [
        (31, 46, 12, 40), (32, 46, 51, 41),   # lower lateral candelabra boughs
        (31, 34, 9, 27),  (32, 34, 54, 28),   # mid wide umbrella arms
        (31, 24, 15, 16), (32, 24, 48, 17),   # upper umbrella arms
    ]
    for x0, y0, x1, y1 in branches:
        draw_thick_branch(c, x0, y0, x1, y1, dw[0], wod[4])

    ara_cols = [fol[0], fol[1], fol[2], fol[3], fol[5], fol[6]]
    ara_shd = [fol[0], fol[1], grn[1], fol[2], fol[4], grn[4]]

    # Lower Lateral Spiky Monkey-Puzzle Bough Pads (left & right with sky gap around trunk!)
    draw_serrated_puff(c, 12.5, 39.5, 8.5, 4.2, ara_cols, seed=11, spikiness=0.28, flat_bottom=0.55)
    draw_serrated_puff(c, 50.5, 40.5, 8.5, 4.2, ara_shd, seed=12, spikiness=0.28, flat_bottom=0.55)
    draw_serrated_puff(c, 29.5, 43.0, 6.8, 3.6, ara_cols, seed=13, spikiness=0.26, flat_bottom=0.45)

    # Mid-Tier Wide Candelabra Pads (left, back-center, right, front-center)
    draw_serrated_puff(c, 31.5, 25.0, 11.0, 4.8, ara_shd, seed=14, spikiness=0.25, flat_bottom=0.5)
    draw_serrated_puff(c, 10.0, 26.5, 8.8, 4.5, ara_cols, seed=15, spikiness=0.30, flat_bottom=0.55)
    draw_serrated_puff(c, 53.0, 27.5, 8.8, 4.5, ara_shd, seed=16, spikiness=0.30, flat_bottom=0.55)
    draw_serrated_puff(c, 22.5, 29.5, 8.2, 4.2, ara_cols, seed=17, spikiness=0.28, flat_bottom=0.5)
    draw_serrated_puff(c, 40.5, 30.0, 8.0, 4.2, ara_shd, seed=18, spikiness=0.28, flat_bottom=0.5)

    # Grand Top Umbrella Crown (5 overlapping multi-lobed spiky tufts forming broad Jurassic dome y=3..21)
    draw_serrated_puff(c, 16.0, 15.5, 9.5, 5.0, ara_cols, seed=21, spikiness=0.28, flat_bottom=0.5)
    draw_serrated_puff(c, 47.0, 16.5, 9.5, 5.0, ara_shd, seed=22, spikiness=0.28, flat_bottom=0.5)
    draw_serrated_puff(c, 24.5, 10.5, 9.5, 5.2, ara_cols, seed=23, spikiness=0.27, flat_bottom=0.4)
    draw_serrated_puff(c, 38.5, 11.5, 9.5, 5.2, ara_cols, seed=24, spikiness=0.27, flat_bottom=0.4)
    draw_serrated_puff(c, 31.5, 8.5, 9.0, 4.8, ara_cols, seed=25, spikiness=0.28, flat_bottom=0.35)
    # Front central umbrella puff
    draw_serrated_puff(c, 31.5, 16.5, 9.8, 4.5, ara_cols, seed=26, spikiness=0.26, flat_bottom=0.55)

    # Moss tufts & small prehistoric fern sprout at root base
    c.ellipse(27.0, 73.0, 2.5, 1.3, mos[2])
    c.px(26, 72, mos[4])
    c.ellipse(37.5, 73.5, 2.2, 1.2, fol[2])
    c.px(37, 73, grn[4])

    return c


# ---------------------------------------------------------------------------
# 2. ph-w02-tre-seq (4x6 = 64x96, Class A)
# Massive fluted reddish-bark dawn redwood rising into layered emerald needle clusters.
# ---------------------------------------------------------------------------
def make_tre_seq() -> Canvas:
    c = Canvas(4, 6)  # 64x96
    dw = R["darkwood"]
    aka = R["aka"]
    rof = R["rooftile"]
    fol = R["foliage"]
    lwn = R["lawn"]
    grn = R["green"]

    draw_scalloped_shadow(c, 32.0, 88.5, 24.5, 5.2)

    # Massive Fluted Reddish-Cinnamon Dawn Redwood Trunk & Cathedral Buttress Roots (y=16..90)
    red_bark = [dw[0], aka[1], aka[3], rof[4], aka[6]]
    draw_flared_bark_trunk(c, 31.5, 32.0, 16, 90, 2.8, 5.8, 12.5, red_bark, style="fluted", seed=7)
    # Deep cathedral root-flute crevices at base
    for fx, fy0, fy1 in ((28, 76, 89), (32, 74, 90), (36, 77, 89)):
        c.vline(fx, fy0, fy1, aka[1])
        c.vline(fx - 1, fy0 + 2, fy1 - 1, rof[4])

    seq_cols = [fol[0], fol[1], lwn[1], lwn[3], fol[5], fol[6]]
    seq_deep = [fol[0], grn[0], fol[2], lwn[2], lwn[5], grn[5]]

    # 6 Ascending Pyramidal Tiers of Layered Serrated Emerald Dawn-Redwood Boughs (y=3..71)
    # Draw from bottom tier up to apex so upper sunlit needle sprays overlap lower tiers naturally,
    # while leaving glimpses of reddish trunk/branches in inter-tier gaps!
    tiers = [
        # (cy, half_w, thickness, droop, seed)
        (64.0, 26.5, 9.5, 3.2, 31),
        (53.0, 24.0, 9.0, 2.8, 32),
        (42.0, 21.0, 8.6, 2.5, 33),
        (31.5, 17.5, 8.2, 2.2, 34),
        (21.5, 13.5, 7.6, 1.8, 35),
        (12.5, 9.2,  6.8, 1.4, 36),
    ]
    for idx_t, (cy, hw, thk, drp, sd) in enumerate(tiers):
        # Exposed reddish branch glimpse just under tier gap
        draw_thick_branch(c, 31, int(cy - 1), int(31 - hw * 0.55), int(cy + 2), dw[0], aka[4])
        draw_thick_branch(c, 32, int(cy - 1), int(32 + hw * 0.55), int(cy + 2), dw[0], aka[2])
        # Main sweeping serrated conifer tier
        draw_conifer_whorl_bough(c, 32.0, cy, hw, drp, thk, seq_deep if idx_t % 2 == 1 else seq_cols, seed=sd)
        # Overlapping sunlit front-left & front-right multi-lobed needle puffs on top of the tier!
        draw_serrated_puff(c, 32.0 - hw * 0.52, cy - 1.0, hw * 0.36, thk * 0.52, seq_cols, seed=sd + 10, spikiness=0.26)
        draw_serrated_puff(c, 32.0 + hw * 0.48, cy + 0.5, hw * 0.34, thk * 0.50, seq_deep, seed=sd + 20, spikiness=0.26)
        draw_serrated_puff(c, 31.5, cy + 1.2, hw * 0.38, thk * 0.48, seq_cols, seed=sd + 30, spikiness=0.25)

    # Conical Spire Crown at Apex (y=2..11)
    draw_serrated_puff(c, 31.5, 6.5, 5.2, 4.5, seq_cols, seed=99, spikiness=0.30)

    return c


# ---------------------------------------------------------------------------
# 3. ph-w02-tre-gnk (4x5 = 64x80, Class A)
# Broad primordial ginkgo tree with gnarled trunk and glowing golden-yellow lobed leaf clusters.
# ---------------------------------------------------------------------------
def make_tre_gnk() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    org = R["orange"]
    rof = R["rooftile"]
    cha = R["cha"]

    draw_scalloped_shadow(c, 32.0, 73.0, 24.0, 5.0)
    # Scattered fallen golden ginkgo fan-leaves on the ground around roots!
    for lx, ly, lcol in ((14, 73, org[5]), (19, 75, yel[4]), (25, 76, org[4]), (39, 75, yel[5]), (46, 73, org[4])):
        c.hline(lx, lx + 1, ly, lcol)

    # Thick Gnarled Pale-Ashy Cedar/Ginkgo Trunk Forking Wide into Crown (y=36..74)
    gnk_bark = [dw[0], wod[2], ced[2], ced[4], ced[6]]
    draw_flared_bark_trunk(c, 30.5, 32.0, 38, 74, 4.2, 5.2, 10.2, gnk_bark, style="fluted", seed=19)
    # Gnarled wide-forking main limbs visible inside canopy!
    limbs = [
        (29, 44, 13, 31), (30, 42, 19, 20),
        (33, 44, 50, 32), (32, 41, 44, 20),
        (31, 39, 31, 17),
    ]
    for x0, y0, x1, y1 in limbs:
        draw_thick_branch(c, x0, y0, x1, y1, dw[0], ced[4])
        c.line(x0, y0 + 2, x1, y1 + 2, dw[0])

    # Golden-Yellow & Warm-Amber Fan-Leaf Ramps
    gnk_sun = [cha[1], org[1], cha[5], org[4], org[5], yel[5]]
    gnk_gold = [yel[0], cha[2], yel[2], rof[5], rof[6], yel[5]]
    gnk_shd = [dw[0], cha[1], org[2], cha[5], org[4], rof[6]]

    # Back Shadow Leaf Clusters (creating deep dark internal canopy pockets)
    draw_serrated_puff(c, 22.0, 28.0, 11.0, 8.5, gnk_shd, seed=41, spikiness=0.22)
    draw_serrated_puff(c, 42.0, 29.0, 11.0, 8.5, gnk_shd, seed=42, spikiness=0.22)
    draw_serrated_puff(c, 32.0, 19.0, 12.0, 8.0, gnk_shd, seed=43, spikiness=0.22)

    # 8 Billowing Multi-Lobed Golden Ginkgo Fan-Leaf Clouds (with visible branch gaps!)
    puffs = [
        (12.5, 33.5, 9.2, 6.8, gnk_sun, 51),
        (51.0, 34.5, 9.2, 6.8, gnk_shd, 52),
        (17.5, 20.5, 10.2, 7.2, gnk_sun, 53),
        (46.0, 21.5, 10.0, 7.2, gnk_gold, 54),
        (31.0, 10.5, 11.0, 7.2, gnk_sun, 55),
        (23.5, 15.5, 8.8, 6.2, gnk_gold, 56),
        (38.5, 28.5, 9.5, 6.6, gnk_gold, 57),
        (24.5, 36.5, 9.2, 6.2, gnk_sun, 58),
        (32.5, 23.5, 9.0, 6.4, gnk_gold, 59),
    ]
    for px_c, py_c, rx_p, ry_p, p_cols, sd in puffs:
        draw_serrated_puff(c, px_c, py_c, rx_p, ry_p, p_cols, seed=sd, spikiness=0.24)

    return c


# ---------------------------------------------------------------------------
# 4. ph-w02-tre-wol (3x5 = 48x80, Class A)
# Tall slender prehistoric wollemi pine with bubbly dark trunk and tiered fern-like needle sprays.
# ---------------------------------------------------------------------------
def make_tre_wol() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    dw = R["darkwood"]
    wod = R["wood"]
    grn = R["green"]
    fol = R["foliage"]
    cha = R["cha"]

    draw_scalloped_shadow(c, 24.0, 73.5, 16.5, 4.2)

    # Chocolate-brown "bubbly" nodular Wollemi bark trunk + basal coppice sprout (y=12..74)
    wol_bark = [dw[0], dw[1], dw[3], wod[3], wod[5]]
    draw_flared_bark_trunk(c, 23.5, 24.0, 12, 74, 1.8, 3.2, 6.2, wol_bark, style="bubbly", seed=5)

    wol_cols = [grn[0], fol[1], grn[1], grn[2], grn[4], grn[5]]
    wol_alt = [fol[0], grn[0], fol[2], grn[3], fol[5], grn[5]]

    # 7 Slender Rhythmic Tiers of Fern-Like 2-Ranked Horizontal/Drooping Needle Sprays (y=4..65)
    wol_tiers = [
        (61.0, 17.5, 6.2, 3.4, 61),
        (51.5, 18.5, 6.4, 3.2, 62),
        (42.0, 17.0, 6.2, 2.8, 63),
        (33.0, 15.2, 6.0, 2.5, 64),
        (24.5, 13.0, 5.6, 2.2, 65),
        (16.5, 10.2, 5.2, 1.8, 66),
        (9.5,  6.8,  4.8, 1.2, 67),
    ]
    for idx_w, (cy, hw, thk, drp, sd) in enumerate(wol_tiers):
        cols_use = wol_cols if idx_w % 2 == 0 else wol_alt
        draw_conifer_whorl_bough(c, 24.0, cy, hw, drp, thk, cols_use, seed=sd)
        # Central overlapping rosette tuft & terminal woody Jurassic seed-cones at branch tips!
        draw_serrated_puff(c, 23.5, cy - 0.5, hw * 0.42, thk * 0.52, wol_cols, seed=sd + 10, spikiness=0.28)
        if idx_w in (1, 3, 4):
            # Round brown-gold Wollemi terminal cones at outer branch tips!
            lx_tip = max(2, int(round(24.0 - hw)))
            rx_tip = min(45, int(round(24.0 + hw)))
            c.ellipse(lx_tip + 0.5, cy + 2.0, 1.8, 2.0, dw[0])
            c.px(lx_tip, int(cy + 2), cha[6])
            c.ellipse(rx_tip - 0.5, cy + 2.5, 1.8, 2.0, dw[0])
            c.px(rx_tip - 1, int(cy + 2), cha[5])

    # Basal Wollemi coppice shoots flanking root collar (signature botanical trait of Wollemia!)
    draw_serrated_puff(c, 16.5, 71.0, 4.5, 3.0, wol_cols, seed=71, spikiness=0.30)
    draw_serrated_puff(c, 31.0, 71.5, 4.2, 2.8, wol_alt, seed=72, spikiness=0.30)
    # Apical crown tuft
    draw_serrated_puff(c, 24.0, 5.0, 4.0, 3.5, wol_cols, seed=73, spikiness=0.30)

    return c


# ---------------------------------------------------------------------------
# 5. ph-w02-tre-pod (4x5 = 64x80, Class A)
# Twisted mossy podocarp conifer with hanging pale lichen tendrils and rich deep-green canopy.
# ---------------------------------------------------------------------------
def make_tre_pod() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fol = R["foliage"]
    mid = R["midori"]
    mos = R["moss"]

    draw_scalloped_shadow(c, 32.0, 73.0, 23.5, 4.8)

    # Dramatic S-Curved Twisted Mossy Podocarp Trunk (leaning left then sweeping right, y=28..74)
    for y in range(28, 75):
        t = (y - 28) / 46.0
        cx = 32.0 - 5.5 * math.sin(t * math.pi * 1.25)
        hw = 2.6 + 2.4 * t + (4.5 * ((t - 0.72) / 0.28) ** 2 if t > 0.72 else 0.0)
        x0, x1 = int(round(cx - hw)), int(round(cx + hw))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.px(x, y, dw[0])
            else:
                u = (x - x0) / max(1, x1 - x0)
                # Cushion moss patches growing down sunlit left bark side!
                if u < 0.42 and ((y // 3 + x) % 3 != 0):
                    c.px(x, y, mos[3] if u < 0.22 else mos[2])
                elif u < 0.65:
                    c.px(x, y, wod[4] if (x + y) % 3 != 0 else ced[3])
                else:
                    c.px(x, y, dw[2])

    # Exposed Gnarled Horizontal Bonsai-Cloud Limbs
    draw_thick_branch(c, 28, 46, 11, 41, dw[0], mos[3])
    draw_thick_branch(c, 30, 42, 51, 37, dw[0], wod[4])
    draw_thick_branch(c, 27, 32, 14, 23, dw[0], mos[3])
    draw_thick_branch(c, 29, 30, 48, 22, dw[0], wod[4])

    pod_cols = [fol[0], mid[1], fol[2], fol[3], mos[4], mos[5]]
    pod_deep = [fol[0], fol[1], mid[2], mid[3], fol[4], mos[4]]

    # Asymmetric Cloud-Layered Deep-Jade Podocarp Foliage Pads + Hanging Pale Beard-Lichen Tendrils!
    clouds = [
        # (cx, cy, rx, ry, cols, seed, lichen_count)
        (12.5, 39.5, 9.8, 5.2, pod_cols, 81, 5),
        (50.0, 36.5, 10.2, 5.4, pod_deep, 82, 5),
        (15.5, 23.0, 11.2, 6.0, pod_cols, 83, 6),
        (46.5, 22.0, 11.0, 6.0, pod_deep, 84, 6),
        (31.0, 27.5, 11.5, 6.2, pod_deep, 85, 5),
        (24.5, 12.5, 10.5, 5.8, pod_cols, 86, 4),
        (39.0, 13.0, 10.2, 5.6, pod_cols, 87, 4),
        (31.5, 8.5,  9.2,  5.0, pod_cols, 88, 0),
    ]
    # First draw hanging pale Usnea beard-lichen curtains under lower/mid cloud pads, then pads on top,
    # and extend delicate pale tendrils below the pad rims!
    for px_c, py_c, rx_p, ry_p, p_cols, sd, _lc in clouds:
        draw_serrated_puff(c, px_c, py_c, rx_p, ry_p, p_cols, seed=sd, spikiness=0.25, flat_bottom=0.35)

    # Trailing Pale Sage-Cream Lichen Tendrils Draping from Bough Undersides!
    lichen_anchors = [
        (7, 43, 6), (11, 44, 8), (16, 43, 5),
        (45, 40, 7), (50, 41, 9), (55, 40, 5),
        (9, 27, 7), (14, 28, 6), (28, 32, 8), (34, 32, 6),
        (43, 27, 7), (52, 26, 6),
    ]
    for lx, ly0, llen in lichen_anchors:
        for dy in range(llen):
            sway = (1 if (dy >= 3 and lx % 2 == 0) else 0)
            col_l = mid[7] if dy == llen - 1 else (mos[5] if dy % 2 == 0 else mos[3])
            c.px(lx + sway, ly0 + dy, col_l)

    return c


# ---------------------------------------------------------------------------
# 6. ph-w02-tre-cyp (4x5 = 64x80, Class A)
# Buttress-rooted prehistoric bald cypress with knobby knees and feathery emerald foliage tiers.
# ---------------------------------------------------------------------------
def make_tre_cyp() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    mid = R["midori"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]

    draw_scalloped_shadow(c, 32.0, 73.5, 25.5, 5.2)

    # Wide Pleated Cathedral-Buttress Swamp Cypress Trunk (y=22..74, flaring wide to 26px at base!)
    cyp_bark = [dw[0], wod[1], ced[2], ced[4], ced[5]]
    draw_flared_bark_trunk(c, 31.5, 32.0, 22, 74, 3.0, 5.5, 13.5, cyp_bark, style="fluted", seed=29)
    # Pleated swamp buttress ribs & mossy waterline skirt
    for rx_f in (23, 27, 32, 37, 41):
        c.line(rx_f, 74, 32 + (rx_f - 32) // 2, 58, dw[1])
        c.line(rx_f - 1, 73, 31 + (rx_f - 32) // 2, 59, ced[4] if rx_f <= 32 else wod[3])
    for mx in range(21, 43, 2):
        c.px(mx, 73, mos[2] if mx % 4 == 0 else mos[3])

    # Knobby Conical Wooden Cypress "Knees" (Pneumatophores) Emerging Around Swamp Root Base!
    knees = [(11, 73, 6), (15, 75, 5), (48, 74, 7), (53, 72, 5), (18, 71, 4)]
    for kx, ky_bot, kh in knees:
        c.polygon([(kx - 2, ky_bot), (kx, ky_bot - kh), (kx + 2, ky_bot)], dw[0])
        c.vline(kx, ky_bot - kh + 1, ky_bot - 1, ced[4])
        c.vline(kx - 1, ky_bot - kh + 2, ky_bot - 1, ced[5])
        c.px(kx, ky_bot - 1, mos[2])

    # Exposed horizontal swamp limbs
    draw_thick_branch(c, 30, 44, 9, 43, dw[0], ced[4])
    draw_thick_branch(c, 33, 42, 54, 41, dw[0], wod[3])
    draw_thick_branch(c, 30, 29, 12, 27, dw[0], ced[4])
    draw_thick_branch(c, 33, 29, 51, 28, dw[0], wod[3])

    cyp_cols = [mid[0], fol[1], mid[2], grn[3], grn[4], mid[6]]
    cyp_shd = [fol[0], mid[1], fol[2], mid[4], grn[4], grn[5]]

    # Wide Feathery Horizontal Bald-Cypress Canopy Tiers (flat-spreading airy swamp crown y=5..50)
    boughs = [
        (32.0, 45.0, 25.5, 6.2, 1.2, cyp_shd, 91),
        (13.5, 42.5, 10.5, 4.8, 0.8, cyp_cols, 92),
        (50.5, 43.0, 10.5, 4.8, 0.8, cyp_shd, 93),
        (32.0, 33.5, 24.5, 6.5, 1.0, cyp_cols, 94),
        (15.0, 27.5, 11.5, 5.2, 0.8, cyp_cols, 95),
        (48.5, 28.0, 11.5, 5.2, 0.8, cyp_shd, 96),
        (31.5, 21.0, 20.5, 6.2, 0.8, cyp_cols, 97),
        (31.5, 12.5, 15.0, 5.8, 0.6, cyp_cols, 98),
    ]
    for bx, by, hw, thk, drp, b_cols, sd in boughs:
        draw_conifer_whorl_bough(c, bx, by, hw, drp, thk, b_cols, seed=sd)
    # Feathery top multi-lobed crown puffs
    draw_serrated_puff(c, 24.0, 11.5, 8.5, 4.6, cyp_cols, seed=101, spikiness=0.28, flat_bottom=0.4)
    draw_serrated_puff(c, 39.0, 12.5, 8.5, 4.6, cyp_shd, seed=102, spikiness=0.28, flat_bottom=0.4)
    draw_serrated_puff(c, 31.5, 8.0, 7.8, 4.2, cyp_cols, seed=103, spikiness=0.28, flat_bottom=0.35)

    return c


# ---------------------------------------------------------------------------
# 7. ph-w02-tre-yng (2x3 = 32x48, Class A)
# Young conical prehistoric conifer sapling with bright emerald clustered whorls.
# ---------------------------------------------------------------------------
def make_tre_yng() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]

    draw_scalloped_shadow(c, 16.0, 43.0, 10.5, 3.2)

    # Slender Scaly Sapling Trunk & Mossy Soil Root Clump (y=12..43)
    sap_bark = [dw[0], dw[2], wod[3], ced[4], ced[5]]
    draw_flared_bark_trunk(c, 15.5, 16.0, 12, 43, 1.2, 1.8, 3.8, sap_bark, style="scaly", seed=11)
    c.ellipse(16.0, 43.0, 4.2, 1.5, mos[2])
    c.hline(14, 17, 42, mos[4])

    yng_cols = [fol[0], fol[1], fol[3], grn[3], fol[5], grn[5]]
    yng_alt = [fol[0], grn[1], fol[2], fol[4], grn[4], fol[6]]

    # 4 Crisp Star-Like Radiating Spiky Emerald Sapling Whorls + Fresh Leader Shoot (y=3..37)
    whorls = [
        (33.5, 11.8, 5.2, 2.0, yng_alt, 111),
        (25.5, 9.8,  4.8, 1.7, yng_cols, 112),
        (18.0, 7.5,  4.4, 1.4, yng_alt, 113),
        (11.5, 5.0,  3.8, 1.0, yng_cols, 114),
    ]
    for cy, hw, thk, drp, w_cols, sd in whorls:
        draw_conifer_whorl_bough(c, 16.0, cy, hw, drp, thk, w_cols, seed=sd)
        draw_serrated_puff(c, 15.8, cy - 0.3, hw * 0.48, thk * 0.55, yng_cols, seed=sd + 5, spikiness=0.30)

    # Fresh bright-lime terminal leader shoot at apex (x=14..17, y=3..9)
    c.polygon([(14, 9), (16, 3), (18, 9)], fol[0])
    c.vline(15, 5, 8, grn[5])
    c.vline(16, 4, 8, fol[5])
    c.px(16, 3, grn[5])

    return c


# ---------------------------------------------------------------------------
# 8. ph-w02-tre-twg (4x5 = 64x80, Class A)
# Twin-trunked ancient conifer sharing dense overlapping emerald needle clouds.
# ---------------------------------------------------------------------------
def make_tre_twg() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fol = R["foliage"]
    tel = R["teal"]
    grn = R["green"]
    mos = R["moss"]

    draw_scalloped_shadow(c, 32.0, 73.0, 24.5, 5.0)

    # Twin Diverging Textured Conifer Trunks Splitting from a Shared Mossy Root Collar!
    tw_bark = [dw[0], dw[2], wod[3], ced[3], ced[5]]
    # Left taller trunk (leans from root x=29 out to crown x=21, y=18..74)
    draw_flared_bark_trunk(c, 21.0, 29.0, 18, 74, 2.2, 3.6, 7.5, tw_bark, style="fluted", seed=41)
    # Right companion trunk (leans from root x=34 out to crown x=43, y=24..74)
    draw_flared_bark_trunk(c, 43.0, 34.5, 24, 74, 2.0, 3.4, 7.2, tw_bark, style="fluted", seed=42)
    # Shared mossy crotch saddle where twin trunks fork (x=29..34, y=64..73)
    c.ellipse(31.8, 69.5, 3.5, 3.5, mos[2])
    c.ellipse(31.5, 68.8, 2.2, 2.0, mos[4])

    # Exposed lateral limbs on both trunks
    draw_thick_branch(c, 23, 44, 9, 39, dw[0], ced[4])
    draw_thick_branch(c, 41, 47, 54, 43, dw[0], wod[3])

    em_cols = [fol[0], fol[1], fol[2], fol[4], fol[5], fol[6]]
    tl_cols = [tel[0], fol[1], tel[2], tel[3], tel[4], tel[5]]
    dk_cols = [fol[0], tel[0], fol[1], fol[3], grn[4], fol[5]]

    # Interlocking Twin-Crown Multi-Lobed Emerald & Blue-Teal Conifer Clouds
    # Rear bridge puff behind both trunks
    draw_serrated_puff(c, 31.5, 25.5, 12.0, 7.5, dk_cols, seed=121, spikiness=0.25)

    # Left Crown Tiered Lobes (taller crown peaking at y=4)
    draw_conifer_whorl_bough(c, 19.5, 40.5, 16.5, 2.2, 7.2, em_cols, seed=122)
    draw_serrated_puff(c, 11.5, 30.5, 9.5, 6.2, em_cols, seed=123, spikiness=0.27)
    draw_serrated_puff(c, 24.5, 31.5, 9.2, 6.0, dk_cols, seed=124, spikiness=0.26)
    draw_serrated_puff(c, 16.5, 19.5, 10.2, 6.5, em_cols, seed=125, spikiness=0.27)
    draw_serrated_puff(c, 22.0, 10.5, 9.0, 5.8, em_cols, seed=126, spikiness=0.28)

    # Right Companion Crown Tiered Lobes (blue-spruce / teal-emerald tint peaking at y=10)
    draw_conifer_whorl_bough(c, 44.5, 44.5, 16.0, 2.2, 7.0, tl_cols, seed=127)
    draw_serrated_puff(c, 51.5, 34.5, 9.5, 6.0, tl_cols, seed=128, spikiness=0.27)
    draw_serrated_puff(c, 38.5, 35.0, 9.0, 5.8, dk_cols, seed=129, spikiness=0.26)
    draw_serrated_puff(c, 45.5, 24.0, 10.2, 6.4, tl_cols, seed=130, spikiness=0.27)
    draw_serrated_puff(c, 41.5, 15.5, 8.8, 5.5, tl_cols, seed=131, spikiness=0.28)

    # Shared Overlapping Central Canopy Bridge Puff
    draw_serrated_puff(c, 31.0, 19.5, 8.5, 5.5, em_cols, seed=132, spikiness=0.26)

    return c


# ---------------------------------------------------------------------------
# 9. ph-w02-tre-ded (3x4 = 48x64, Class A)
# Bleached splintered prehistoric deadwood snag wrapped in creeping emerald moss and vines.
# ---------------------------------------------------------------------------
def make_tre_ded() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    kur = R["kuro"]
    crm = R["cream"]
    strw = R["straw"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    org = R["orange"]

    draw_scalloped_shadow(c, 24.5, 58.5, 17.5, 4.2)

    # Bleached Bone-Pale Splintered Prehistoric Deadwood Trunk (y=12..59)
    dead_bark = [dw[0], strw[1], strw[3], crm[4], crm[6]]
    draw_flared_bark_trunk(c, 23.0, 24.5, 14, 59, 3.8, 5.4, 10.5, dead_bark, style="fluted", seed=55)

    # Jagged Lightning-Shattered Split Crown Spires at Top (y=4..18)
    # Left tall jagged bleached wood spike
    c.polygon([(18, 17), (16, 7), (19, 4), (22, 13)], dw[0])
    c.polygon([(19, 16), (17, 8), (19, 5), (21, 13)], crm[5])
    c.vline(18, 6, 14, crm[6])
    # Right shorter snapped splintered prong
    c.polygon([(25, 17), (27, 9), (30, 12), (28, 18)], dw[0])
    c.polygon([(26, 16), (27, 10), (29, 13), (27, 17)], strw[4])

    # Charred Blackened Lightning Fissure Scar & Hollow Heartwood Cavity down Trunk Center!
    c.polygon([(22, 13), (25, 15), (26, 36), (24, 48), (22, 37), (21, 21)], kur[0])
    c.vline(23, 15, 44, kur[1])
    c.vline(24, 18, 42, dw[0])

    # Crooked Skeletal Bleached Dead Branches Jutting Left & Right
    # Left crooked dead bough
    c.polygon([(19, 31), (8, 25), (5, 20), (7, 20), (10, 24), (20, 28)], dw[0])
    c.line(19, 29, 9, 24, crm[5])
    c.line(9, 24, 6, 20, crm[6])
    c.line(12, 26, 8, 29, strw[4])  # dead sub-twig
    # Right crooked dead bough
    c.polygon([(27, 25), (38, 19), (42, 15), (43, 17), (39, 21), (28, 28)], dw[0])
    c.line(28, 26, 38, 20, crm[4])
    c.line(38, 20, 42, 16, strw[4])
    c.line(35, 22, 40, 25, strw[3])

    # --- Creeping Emerald Jungle Vines, Moss Pads & Golden Bracket Fungi Wrapping the Snag ---
    vine_cols = [fol[0], fol[1], fol[2], grn[3], fol[5], grn[5]]
    # Diagonal spiral liana vine climbing up trunk (from base x=18,y=57 -> x=28,y=43 -> x=19,y=29 -> x=27,y=19)
    vine_segments = [(18, 57, 29, 44), (28, 44, 19, 31), (20, 31, 28, 21)]
    for vx0, vy0, vx1, vy1 in vine_segments:
        c.line(vx0, vy0 + 1, vx1, vy1 + 1, fol[0])
        c.line(vx0, vy0, vx1, vy1, fol[3])
        c.line(vx0, vy0 - 1, vx1, vy1 - 1, grn[4])
    # Leafy vine & cushion-moss clusters clinging to dead branches & root buttresses
    draw_serrated_puff(c, 13.0, 26.5, 4.5, 3.0, vine_cols, seed=141, spikiness=0.30)
    draw_serrated_puff(c, 35.0, 21.5, 4.2, 2.8, vine_cols, seed=142, spikiness=0.30)
    draw_serrated_puff(c, 17.5, 55.5, 5.2, 3.0, vine_cols, seed=143, spikiness=0.28)
    draw_serrated_puff(c, 31.0, 56.5, 4.8, 2.8, vine_cols, seed=144, spikiness=0.28)
    # Trailing hanging vine tendrils from left & right dead arms
    for hx, hy0, hlen in ((9, 27, 7), (14, 29, 6), (36, 24, 7)):
        for dy in range(hlen):
            c.px(hx, hy0 + dy, fol[4] if dy % 2 == 0 else grn[2])
    # Golden-orange shelf bracket mushrooms on lower right trunk (x=28..32, y=46..51)
    for my in (47, 50):
        c.ellipse(29.5, my, 2.5, 1.3, dw[0])
        c.hline(28, 31, my, org[4])
        c.px(29, my - 1, org[5])

    return c


# ---------------------------------------------------------------------------
# 10. ph-w02-tre-aut (4x5 = 64x80, Class A)
# Rust-orange and amber autumn prehistoric redwood with richly textured multi-lobed canopy.
# ---------------------------------------------------------------------------
def make_tre_aut() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    dw = R["darkwood"]
    wod = R["wood"]
    brk = R["brick"]
    mpl = R["maple"]
    red = R["red"]
    org = R["orange"]
    rof = R["rooftile"]
    yel = R["yellow"]

    draw_scalloped_shadow(c, 32.0, 73.0, 23.5, 4.8)
    # Scattered fallen rust-orange & crimson conifer needles around base
    for nx, ny, ncol in ((15, 73, red[4]), (21, 75, org[4]), (27, 76, mpl[4]), (38, 75, org[5]), (45, 73, red[3])):
        c.hline(nx, nx + 1, ny, ncol)

    # Thick Fluted Dark-Umber & Mahogany Redwood Trunk (y=18..74)
    aut_bark = [dw[0], brk[0], wod[2], wod[4], R["cedar"][4]]
    draw_flared_bark_trunk(c, 31.5, 32.0, 18, 74, 2.6, 5.2, 11.2, aut_bark, style="fluted", seed=63)

    # Autumn Rust-Crimson, Copper-Orange & Amber-Gold Conifer Ramps
    aut_copper = [mpl[0], mpl[2], red[2], org[3], org[4], org[5]]
    aut_crimson = [mpl[0], mpl[1], mpl[3], red[3], red[4], org[5]]
    aut_amber = [mpl[1], org[1], rof[3], org[4], rof[5], yel[5]]

    # 5 Layered Serrated Autumn Dawn-Redwood Bough Tiers + Multi-Lobed Overlapping Leaf Clusters (y=4..59)
    aut_tiers = [
        (54.0, 25.0, 8.8, 2.8, aut_crimson, 151),
        (43.0, 22.5, 8.4, 2.5, aut_copper, 152),
        (32.0, 19.5, 8.0, 2.2, aut_crimson, 153),
        (21.5, 15.5, 7.4, 1.8, aut_copper, 154),
        (12.5, 10.5, 6.6, 1.4, aut_amber, 155),
    ]
    for cy, hw, thk, drp, t_cols, sd in aut_tiers:
        draw_thick_branch(c, 31, int(cy - 1), int(31 - hw * 0.5), int(cy + 2), dw[0], wod[4])
        draw_thick_branch(c, 32, int(cy - 1), int(32 + hw * 0.5), int(cy + 2), dw[0], wod[3])
        draw_conifer_whorl_bough(c, 32.0, cy, hw, drp, thk, t_cols, seed=sd)
        # Sunlit amber-copper left lobe, deep rust-crimson right lobe, and bright copper center puff!
        draw_serrated_puff(c, 32.0 - hw * 0.50, cy - 1.0, hw * 0.38, thk * 0.54, aut_amber, seed=sd + 10, spikiness=0.27)
        draw_serrated_puff(c, 32.0 + hw * 0.48, cy + 0.6, hw * 0.36, thk * 0.52, aut_crimson, seed=sd + 20, spikiness=0.27)
        draw_serrated_puff(c, 31.5, cy + 1.0, hw * 0.40, thk * 0.50, aut_copper, seed=sd + 30, spikiness=0.25)

    # Sun-kissed amber apex crown spire (y=3..11)
    draw_serrated_puff(c, 31.5, 6.8, 5.5, 4.4, aut_amber, seed=199, spikiness=0.30)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w02-tre-ara", 4, 5, "Class A", make_tre_ara),
    ("ph-w02-tre-seq", 4, 6, "Class A", make_tre_seq),
    ("ph-w02-tre-gnk", 4, 5, "Class A", make_tre_gnk),
    ("ph-w02-tre-wol", 3, 5, "Class A", make_tre_wol),
    ("ph-w02-tre-pod", 4, 5, "Class A", make_tre_pod),
    ("ph-w02-tre-cyp", 4, 5, "Class A", make_tre_cyp),
    ("ph-w02-tre-yng", 2, 3, "Class A", make_tre_yng),
    ("ph-w02-tre-twg", 4, 5, "Class A", make_tre_twg),
    ("ph-w02-tre-ded", 3, 4, "Class A", make_tre_ded),
    ("ph-w02-tre-aut", 4, 5, "Class A", make_tre_aut),
]


def verify_buffer_strict(
    name: str,
    buf: np.ndarray,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> None:
    if buf.shape != (expected_h, expected_w, 4):
        raise ValueError(f"{name}: wrong buffer shape {buf.shape}, expected {(expected_h, expected_w, 4)}")
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha values {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite (0 opaque pixels)")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel found")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_spec = cat["batches"][BATCH_KEY]["items"]
    if len(generated) != len(batch_spec):
        raise ValueError(f"Item count mismatch: generated {len(generated)} vs catalog {len(batch_spec)}")
    spec_map = {it["id"]: it for it in batch_spec}
    for item_id, wt, ht, _fcls, png_path in generated:
        if item_id not in spec_map:
            raise ValueError(f"{item_id} missing from catalog {BATCH_KEY}")
        it = spec_map[item_id]
        if wt != it["w"] or ht != it["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {it['w']}x{it['h']}")
        with Image.open(png_path) as im:
            if im.size != (wt * 16, ht * 16):
                raise ValueError(f"{item_id}: PNG size {im.size} != {(wt * 16, ht * 16)}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    max_sp4_w = max(wt * 64 for _, wt, _, _, _ in generated)
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)

    stage_top_pad = 14
    stage_h = max(200, max_sp4_h + 16)
    footer_h = max(62, max_sp_h + 18)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 22, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH02 Jurassic Flora & Jungle - Batch ph02_b01 Ancient Conifers: Araucaria, Dawn Redwood, Ginkgo & Cypress (4x QA)",
        fill=(235, 238, 230, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 33, 41, 255),
            outline=(62, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(53, 58, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 74, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 74, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(90, 98, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2 - 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 46, 56, 255),
            outline=(92, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w02-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(238, 242, 246, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        verify_buffer_strict(item_id, canvas.buf, wt * 16, ht * 16, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        disk_buf = np.array(Image.open(out_path).convert("RGBA"), dtype=np.uint8)
        verify_buffer_strict(item_id, disk_buf, wt * 16, ht * 16, allowed_rgbs)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    verify_against_catalog(generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
