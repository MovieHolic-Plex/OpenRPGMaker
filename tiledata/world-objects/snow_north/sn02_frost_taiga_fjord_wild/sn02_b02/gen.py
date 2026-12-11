#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN02 batch sn02_b02.

Slug: sn02_frost_taiga_fjord_wild / Batch: sn02_b02
Title: 상고대 은자작나무·설원 버들·고산 관목·겨울 열매나무 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down with scalloped frosted silver-birch crowns,
clustered multi-lobed organic foliage, winter berries, weeping ice tendrils, and snow caps.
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "sn02_b02"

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
    """Crisp pixel-art canvas strictly locked to snow-north.json RGBA tuples."""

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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Boreal Deciduous, Hoarfrost Birch & Berry Shrub Helpers
# ---------------------------------------------------------------------------
def draw_snow_ground_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    ink = R["ink"]
    wht = R["white"]
    cw = R["coolwhite"]
    x_min = max(0, int(cx - rx - 3))
    x_max = min(c.w - 1, int(cx + rx + 3))
    y_min = max(0, int(cy - ry - 2))
    y_max = min(c.h - 1, int(cy + ry + 2))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if c.get_a(x, y) != 0:
                continue
            ang = math.atan2((y - cy) / max(0.5, ry), (x - cx) / max(0.5, rx))
            jag = 0.09 * math.sin(ang * 11.0 + seed) + 0.06 * math.cos(ang * 17.0 + seed * 2)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.72 + jag:
                c.px(x, y, ink[1])
            elif dist <= 0.96 + jag:
                c.px(x, y, cw[0] if (x + y) % 2 == 0 else wht[0])


def draw_base_snowdrift(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    wht = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]
    lobes = [
        (cx - rx * 0.45, cy + 0.4, rx * 0.52, ry * 0.82),
        (cx + rx * 0.42, cy + 0.7, rx * 0.50, ry * 0.78),
        (cx - rx * 0.04, cy - 0.5, rx * 0.65, ry * 0.92),
    ]
    mask: set[tuple[int, int]] = set()
    x_min = max(0, int(cx - rx - 3))
    x_max = min(c.w - 1, int(cx + rx + 3))
    y_min = max(0, int(cy - ry - 3))
    y_max = min(c.h - 1, int(cy + ry + 3))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            for idx, (lx, ly, lrx, lry) in enumerate(lobes):
                dx = (x - lx) / max(1.0, lrx)
                dy = (y - ly) / max(1.0, lry)
                ang = math.atan2(dy, dx)
                bump = 0.08 * math.sin(ang * 7.0 + seed + idx)
                if math.hypot(dx, dy) <= 1.0 + bump:
                    mask.add((x, y))
                    break
    for x, y in mask:
        edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if edge:
            if dy > 0.25:
                c.px(x, y, ink[1])
            elif dx > 0.35:
                c.px(x, y, cw[0])
            else:
                c.px(x, y, wht[1])
            continue
        illum = -dx * 0.38 - dy * 0.65
        if illum > 0.32:
            c.px(x, y, wht[6])
        elif illum > 0.08:
            c.px(x, y, wht[5])
        elif illum > -0.18:
            c.px(x, y, wht[4])
        elif illum > -0.42:
            c.px(x, y, cw[2])
        else:
            c.px(x, y, wht[1])


def draw_birch_trunk(
    c: Canvas,
    cx_top: float,
    cx_bot: float,
    y_top: int,
    y_bot: int,
    w_top: float,
    w_mid: float,
    w_root: float,
    style: str = "birch",
    seed: int = 1,
    curve_x: float = 0.0,
) -> None:
    """Slender silver-birch / pale-aspen / dark-alder trunk with authentic bark lenticels."""
    kin = R["kinari"]
    wht = R["white"]
    dw = R["darkwood"]
    stn = R["stone"]
    wd = R["wood"]
    cha = R["cha"]
    mid = R["midori"]

    h = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / h
        cx = cx_top + (cx_bot - cx_top) * t + curve_x * math.sin(t * math.pi)
        if t < 0.72:
            hw = w_top + (w_mid - w_top) * (t / 0.72)
        else:
            rt = (t - 0.72) / 0.28
            hw = w_mid + (w_root - w_mid) * (rt * rt)
        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if t > 0.90 and span >= 6:
                rel = (x - cx) / max(1.0, hw)
                if 0.2 < abs(rel) < 0.45 and t > 0.93:
                    continue
            u = (x - x0) / span
            if style == "birch":
                if x == x0:
                    c.px(x, y, stn[1])
                    continue
                if x == x1:
                    c.px(x, y, dw[1])
                    continue
                # Dark craggy root collar at bottom 15% + horizontal black birch lenticel dashes
                if t > 0.85 and ((x + y + seed) % 2 == 0 or u > 0.55):
                    col = dw[1] if u > 0.5 else stn[1]
                elif ((y + seed * 3) % 5 == 0) and (0.18 <= u <= 0.68):
                    col = dw[1] if u > 0.4 else stn[1]
                elif ((y + seed) % 8 == 3) and (0.35 <= u <= 0.85):
                    col = dw[2]
                elif u < 0.34:
                    col = wht[6]
                elif u < 0.68:
                    col = kin[4]
                else:
                    col = kin[1]
            elif style == "aspen":
                if x == x0 or x == x1:
                    c.px(x, y, stn[1] if x == x0 else dw[1])
                    continue
                if t > 0.83:
                    col = stn[1] if u > 0.4 else stn[2]
                elif ((y + seed * 2) % 6 == 0) and (0.25 <= u <= 0.65):
                    col = stn[1]
                elif u < 0.35:
                    col = mid[7]
                elif u < 0.70:
                    col = kin[3]
                else:
                    col = stn[2]
            else:
                # Dark rowan / alder / willow bark
                if x == x0 or x == x1:
                    c.px(x, y, dw[0])
                    continue
                flute = ((x + y // 3 + seed) % 3) == 0
                if u < 0.30:
                    col = wd[5] if not flute else cha[3]
                elif u < 0.65:
                    col = wd[3] if not flute else dw[3]
                else:
                    col = dw[1]
            c.px(x, y, col)


def draw_branch(c: Canvas, x0: int, y0: int, x1: int, y1: int, col_dark: RGBA, col_lit: RGBA, thick: bool = False) -> None:
    if thick:
        c.line(x0, y0 + 1, x1, y1 + 1, col_dark)
        c.line(x0 + 1, y0, x1 + 1, y1, col_dark)
    c.line(x0, y0, x1, y1, col_lit)


def draw_clustered_foliage_puff(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    cols: list[RGBA],
    seed: int = 1,
    snow_cap: float = 0.0,
    spikiness: float = 0.27,
) -> None:
    """Multi-lobed scalloped foliage/hoarfrost puff — NEVER a smooth circle or oval!

    cols = [c0_outline, c1_deep_crevice, c2_shadow, c3_mid, c4_bright, c5_sparkle]
    snow_cap: 0.0 (pure foliage/hoarfrost ramp) .. 0.55 (distinct snow pillow cap on upper crest).
    """
    c0, c1, c2, c3, c4, c5 = cols
    wht = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    pad = int(max(rx, ry) * 0.42) + 3
    x_min = max(0, int(cx - rx - pad))
    x_max = min(c.w - 1, int(cx + rx + pad))
    y_min = max(0, int(cy - ry - pad))
    y_max = min(c.h - 1, int(cy + ry + pad))

    p1 = (seed * 1.79) % 6.28
    p2 = (seed * 3.07) % 6.28
    p3 = (seed * 4.43) % 6.28

    mask: set[tuple[int, int]] = set()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang = math.atan2(dy, dx)
            # Multi-lobed scalloped crown boundary
            lobe = (
                spikiness * 0.52 * math.sin(ang * 6.0 + p1)
                + spikiness * 0.34 * math.cos(ang * 11.0 + p2)
                + spikiness * 0.20 * math.sin(ang * 17.0 + p3)
            )
            if math.hypot(dx, dy) <= 1.0 + lobe:
                mask.add((x, y))

    if not mask:
        return

    col_top: dict[int, int] = {}
    col_bot: dict[int, int] = {}
    for x, y in mask:
        if x not in col_top or y < col_top[x]:
            col_top[x] = y
        if x not in col_bot or y > col_bot[x]:
            col_bot[x] = y

    snow_mask: set[tuple[int, int]] = set()
    if snow_cap > 0.02:
        for x, y in mask:
            yt = col_top[x]
            yb = col_bot[x]
            span = max(1, yb - yt + 1)
            u = (x - cx) / max(1.0, rx)
            drip = 0.12 * math.sin(x * 1.05 + p2) + 0.08 * math.cos(x * 1.9 + p1) - 0.08 * u
            frac = max(0.0, min(0.75, snow_cap + drip))
            sy_end = yt + int(round(span * frac))
            if sy_end >= yt + 1 and y <= sy_end:
                snow_mask.add((x, y))

    for x, y in mask:
        if (x, y) in snow_mask:
            continue
        edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        under_snow = (x, y - 1) in snow_mask
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if edge:
            if dx + dy < -0.48:
                c.px(x, y, c2)
            elif dy < 0.15 and dx < 0.25:
                c.px(x, y, c1)
            else:
                c.px(x, y, c0)
            continue
        if under_snow:
            c.px(x, y, c1)
            continue

        gx = (x + seed) // 2
        gy = (y + (x // 3) + seed) // 2
        tuft = ((gx * 29 + gy * 19 + seed * 7) % 17) / 17.0 - 0.5
        crevice = ((x * 13 + y * 23 + seed * 5) % 10 == 0) and dy > -0.05
        illum = -dx * 0.50 - dy * 0.65 + tuft * 0.42
        if crevice and illum < 0.20:
            col = c1
        elif illum > 0.54:
            col = c5
        elif illum > 0.26:
            col = c4
        elif illum > -0.02:
            col = c3
        elif illum > -0.30:
            col = c2
        else:
            col = c1
        c.px(x, y, col)

    for x, y in snow_mask:
        outer_edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        lower_hem = (x, y + 1) not in snow_mask and (x, y + 1) in mask
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if outer_edge:
            if dy < -0.20 and dx < 0.30:
                c.px(x, y, cw[1])
            elif dx < -0.20:
                c.px(x, y, wht[1])
            else:
                c.px(x, y, ink[2])
            continue
        if lower_hem:
            c.px(x, y, cw[2] if dx < 0.1 else cw[1])
            continue
        illum = -dx * 0.46 - dy * 0.70
        if illum > 0.42:
            c.px(x, y, wht[6])
        elif illum > 0.16:
            c.px(x, y, wht[5])
        elif illum > -0.08:
            c.px(x, y, wht[4])
        else:
            c.px(x, y, cw[2])

    # Delicate stray twig/leaf tips jutting 1px out around perimeter for crisp organic silhouette
    for i in range(12):
        ang = (2.0 * math.pi * i / 12.0) + p1 * 0.35
        tx = int(round(cx + (rx + 0.6) * math.cos(ang)))
        ty = int(round(cy + (ry + 0.6) * math.sin(ang)))
        if (tx, ty) not in mask:
            if any((tx + ox, ty + oy) in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                tcol = c5 if (math.cos(ang) + math.sin(ang) < -0.35) else (c2 if math.sin(ang) < 0.25 else c0)
                c.px(tx, ty, tcol)


def draw_berry_cluster(c: Canvas, cx: int, cy: int, frosty: bool = True) -> None:
    """Vivid cluster of scarlet/ruby winter berries (drawn AFTER foliage & outlines)."""
    red = R["red"]
    mpl = R["maple"]
    wht = R["white"]
    # 4-5 berry bunch with dark ruby shadow and bright scarlet highlight
    c.px(cx, cy + 1, mpl[1])
    c.px(cx + 1, cy + 1, red[2])
    c.px(cx - 1, cy, red[3])
    c.px(cx, cy, red[4])
    c.px(cx + 1, cy, red[3])
    if frosty:
        c.px(cx, cy - 1, wht[6])


# ---------------------------------------------------------------------------
# Color Ramps for SN02_B02 Deciduous / Hoarfrost / Shrubs
# ---------------------------------------------------------------------------
HOARFROST_CROWN = [
    R["tile"][1],        # c0 cold frost-slate outline
    R["tile"][2],        # c1 deep frosty blue crevice
    R["coolwhite"][1],   # c2 frosted branch shadow
    R["coolwhite"][3],   # c3 mid rime-ice crystal
    R["white"][5],       # c4 sunlit hoarfrost
    R["white"][6],       # c5 pure sparkling frost tip
]

ICE_CRYSTAL_CROWN = [
    R["glass"][1],       # c0 deep ice-blue outline
    R["glass"][2],       # c1 cyan-indigo crevice
    R["glass"][4],       # c2 translucent ice-blue
    R["glass"][5],       # c3 bright frost cyan
    R["glass"][6],       # c4 pale ice crystal
    R["white"][6],       # c5 pure white glint
]

WINTER_ROWAN_TWIGS = [
    R["darkwood"][0],    # c0 dark twig outline
    R["wood"][1],        # c1 deep twig shadow
    R["moss"][1],        # c2 dark winter olive-brown
    R["wood"][3],        # c3 frosty bronze twig
    R["moss"][3],        # c4 frosted sage-grey
    R["coolwhite"][4],   # c5 rime-tipped twig
]

WILLOW_FROST_CROWN = [
    R["ink"][0],         # c0 deep outline
    R["moss"][0],        # c1 deep willow shadow
    R["moss"][2],        # c2 muted winter willow green
    R["glass"][4],       # c3 icy cyan-green
    R["glass"][6],       # c4 pale frost cyan
    R["white"][6],       # c5 snow tip
]

HOLLY_EVERGREEN = [
    R["ink"][0],         # c0 deep outline
    R["green"][0],       # c1 deep holly crevice
    R["green"][1],       # c2 dark glossy holly green
    R["green"][2],       # c3 rich holly green
    R["green"][3],       # c4 lit holly leaf
    R["green"][4],       # c5 bright spiny tip
]

ALDER_WINTER_CROWN = [
    R["darkwood"][0],    # c0 dark bark outline
    R["cha"][1],         # c1 deep warm-brown crevice
    R["wood"][2],        # c2 dark alder twig
    R["cha"][3],         # c3 coppery winter alder
    R["midori"][3],      # c4 hardy winter bud green
    R["cha"][5],         # c5 sunlit copper twig
]

TUNDRA_HEATHER = [
    R["maple"][0],       # c0 dark heather outline
    R["pink"][0],        # c1 deep plum heather shadow
    R["pink"][1],        # c2 muted tundra purple-russet
    R["moss"][2],        # c3 arctic willow scrub green
    R["coolwhite"][3],   # c4 rime-frosted scrub
    R["white"][6],       # c5 sparkling rime tip
]

ASPEN_GOLD_CROWN = [
    R["yellow"][0],      # c0 dark golden-brown outline
    R["orange"][1],      # c1 deep amber crevice
    R["yellow"][2],      # c2 shaded ochre leaf
    R["orange"][4],      # c3 shimmering golden aspen
    R["yellow"][4],      # c4 bright pale gold
    R["yellow"][5],      # c5 sunlit frost-gold leaf
]


# ---------------------------------------------------------------------------
# 10 Generators for sn02_b02
# ---------------------------------------------------------------------------
def make_brc_slv() -> Canvas:
    """1. sn-w02-brc-slv (3x5 = 48x80): Peeling white-barked northern birch with hoarfrost crown."""
    c = Canvas(3, 5)
    draw_snow_ground_shadow(c, 25.0, 73.0, 16.5, 4.4, seed=11)
    draw_base_snowdrift(c, 23.5, 71.5, 11.0, 3.8, seed=12)

    # Graceful slightly S-curved silver birch trunk with peeling white bark & black lenticels
    draw_birch_trunk(c, 24.5, 23.0, 26, 72, 1.5, 2.8, 5.2, style="birch", seed=13, curve_x=-1.6)
    # Visible silver-white & dark birch limbs forking into the frosted crown
    draw_branch(c, 23, 45, 12, 35, R["darkwood"][1], R["kinari"][4], thick=True)
    draw_branch(c, 25, 41, 36, 32, R["darkwood"][1], R["kinari"][4], thick=True)
    draw_branch(c, 24, 31, 16, 20, R["darkwood"][1], R["kinari"][5], thick=True)
    draw_branch(c, 25, 29, 33, 19, R["darkwood"][1], R["kinari"][5], thick=True)

    # Multi-lobed scalloped hoarfrost & rime-crystal crown clusters (airy gaps showing birch limbs!)
    lobes = [
        (12.5, 34.0, 8.2, 5.6, HOARFROST_CROWN, 0.0, 101),
        (36.0, 31.5, 8.5, 5.6, HOARFROST_CROWN, 0.0, 102),
        (16.0, 22.0, 9.2, 6.2, ICE_CRYSTAL_CROWN, 0.28, 103),
        (32.5, 21.5, 9.2, 6.0, HOARFROST_CROWN, 0.25, 104),
        (24.0, 26.5, 8.5, 5.8, HOARFROST_CROWN, 0.22, 105),
        (19.5, 13.0, 8.5, 5.6, HOARFROST_CROWN, 0.34, 106),
        (29.5, 13.5, 8.2, 5.4, ICE_CRYSTAL_CROWN, 0.30, 107),
        (24.0, 8.5, 7.6, 5.0, HOARFROST_CROWN, 0.40, 108),
    ]
    for lx, ly, rx, ry, cols, sc, sd in lobes:
        draw_clustered_foliage_puff(c, lx, ly, rx, ry, cols, seed=sd, snow_cap=sc, spikiness=0.29)

    # Delicate hanging frosted birch catkins / crystal droplets below lower lobes
    for hx, hy in ((8, 39), (14, 40), (33, 37), (39, 36), (19, 32), (29, 31)):
        c.vline(hx, hy, hy + 2, R["glass"][5])
        c.px(hx, hy, R["white"][6])
    return c


def make_brc_row() -> Canvas:
    """2. sn-w02-brc-row (3x4 = 48x64): Northern rowan tree dotted with frost-rimmed crimson berries."""
    c = Canvas(3, 4)
    draw_snow_ground_shadow(c, 25.0, 57.5, 17.0, 4.2, seed=21)
    draw_base_snowdrift(c, 24.0, 56.0, 11.0, 3.6, seed=22)

    draw_birch_trunk(c, 24.0, 24.0, 26, 57, 1.8, 3.0, 5.2, style="dark", seed=23, curve_x=0.8)
    draw_branch(c, 23, 38, 13, 30, R["darkwood"][0], R["wood"][4], thick=True)
    draw_branch(c, 25, 36, 35, 28, R["darkwood"][0], R["wood"][4], thick=True)

    lobes = [
        (13.0, 29.0, 8.8, 5.8, WINTER_ROWAN_TWIGS, 0.38, 201),
        (35.0, 28.0, 8.8, 5.8, WINTER_ROWAN_TWIGS, 0.36, 202),
        (17.5, 19.0, 9.2, 6.0, WINTER_ROWAN_TWIGS, 0.44, 203),
        (31.0, 19.5, 9.0, 5.8, WINTER_ROWAN_TWIGS, 0.42, 204),
        (24.0, 25.5, 9.5, 6.0, WINTER_ROWAN_TWIGS, 0.35, 205),
        (24.0, 12.5, 9.6, 6.0, WINTER_ROWAN_TWIGS, 0.48, 206),
    ]
    for lx, ly, rx, ry, cols, sc, sd in lobes:
        draw_clustered_foliage_puff(c, lx, ly, rx, ry, cols, seed=sd, snow_cap=sc, spikiness=0.28)

    # Vivid clusters of frost-rimmed crimson winter rowan berries!
    berries = [
        (10, 31), (16, 32), (22, 29), (28, 28), (35, 30), (39, 28),
        (15, 22), (21, 21), (27, 22), (33, 21), (20, 15), (27, 15),
    ]
    for bx, by in berries:
        draw_berry_cluster(c, bx, by, frosty=True)
    # Two fallen scarlet berries on the snowdrift below
    c.px(19, 56, R["red"][3])
    c.px(29, 57, R["red"][4])
    return c


def make_brc_twg() -> Canvas:
    """3. sn-w02-brc-twg (4x5 = 64x80): Paired slender pale birch trunks arching under frosted crowns."""
    c = Canvas(4, 5)
    draw_snow_ground_shadow(c, 33.0, 73.0, 24.0, 5.0, seed=31)
    draw_base_snowdrift(c, 31.5, 71.5, 15.5, 4.2, seed=32)

    # Twin arching white birch trunks diverging gracefully from shared root collar
    draw_birch_trunk(c, 19.5, 29.0, 24, 72, 1.4, 2.5, 4.4, style="birch", seed=33, curve_x=-2.8)
    draw_birch_trunk(c, 44.5, 34.0, 28, 72, 1.3, 2.3, 4.2, style="birch", seed=34, curve_x=2.6)

    draw_branch(c, 20, 38, 11, 30, R["darkwood"][1], R["kinari"][4], thick=True)
    draw_branch(c, 21, 32, 29, 23, R["darkwood"][1], R["kinari"][5], thick=True)
    draw_branch(c, 44, 41, 53, 33, R["darkwood"][1], R["kinari"][4], thick=True)
    draw_branch(c, 43, 34, 36, 26, R["darkwood"][1], R["kinari"][5], thick=True)

    # Left taller silver birch hoarfrost crown
    left_lobes = [
        (11.5, 29.5, 8.2, 5.5, HOARFROST_CROWN, 0.22, 301),
        (27.5, 25.0, 8.5, 5.6, ICE_CRYSTAL_CROWN, 0.25, 302),
        (15.5, 19.5, 9.0, 5.8, HOARFROST_CROWN, 0.30, 303),
        (24.5, 16.5, 8.8, 5.6, HOARFROST_CROWN, 0.34, 304),
        (19.5, 10.0, 8.4, 5.4, HOARFROST_CROWN, 0.42, 305),
    ]
    for lx, ly, rx, ry, cols, sc, sd in left_lobes:
        draw_clustered_foliage_puff(c, lx, ly, rx, ry, cols, seed=sd, snow_cap=sc, spikiness=0.29)

    # Right slightly lower arching birch crystal-frost crown
    right_lobes = [
        (37.5, 31.0, 8.2, 5.4, ICE_CRYSTAL_CROWN, 0.22, 311),
        (52.5, 32.0, 8.4, 5.4, HOARFROST_CROWN, 0.26, 312),
        (41.5, 22.5, 8.8, 5.8, HOARFROST_CROWN, 0.32, 313),
        (50.0, 23.0, 8.5, 5.6, ICE_CRYSTAL_CROWN, 0.30, 314),
        (45.5, 15.5, 8.4, 5.2, HOARFROST_CROWN, 0.40, 315),
    ]
    for lx, ly, rx, ry, cols, sc, sd in right_lobes:
        draw_clustered_foliage_puff(c, lx, ly, rx, ry, cols, seed=sd, snow_cap=sc, spikiness=0.29)

    for hx, hy in ((9, 35), (17, 34), (38, 36), (48, 37), (55, 37)):
        c.vline(hx, hy, hy + 2, R["glass"][5])
        c.px(hx, hy, R["white"][6])
    return c


def make_brc_wil() -> Canvas:
    """4. sn-w02-brc-wil (4x5 = 64x80): Weeping streamside winter willow with icy pale-cyan tendrils."""
    c = Canvas(4, 5)
    draw_snow_ground_shadow(c, 33.0, 73.0, 24.5, 5.2, seed=41)
    draw_base_snowdrift(c, 31.0, 71.5, 15.0, 4.2, seed=42)

    # Gnarled wide leaning winter willow trunk & thick overarching limbs
    draw_birch_trunk(c, 32.5, 29.5, 26, 72, 3.0, 4.8, 8.2, style="dark", seed=43, curve_x=-2.5)
    draw_branch(c, 30, 36, 15, 28, R["darkwood"][0], R["wood"][4], thick=True)
    draw_branch(c, 34, 35, 49, 28, R["darkwood"][0], R["wood"][4], thick=True)

    # Back weeping icy tendrils behind trunk
    gl = R["glass"]
    ms = R["moss"]
    wht = R["white"]
    for tx in range(9, 56, 3):
        if 26 <= tx <= 35:
            continue
        top_y = 26 + int(3 * abs((tx - 32) / 24.0))
        bot_y = 54 + ((tx * 7) % 10)
        for y in range(top_y, bot_y + 1):
            t = (y - top_y) / max(1, bot_y - top_y)
            col = ms[1] if t < 0.35 else (gl[3] if t < 0.75 else gl[5])
            c.px(tx, y, col)

    # Multi-lobed snowy & frosted willow crown domes
    lobes = [
        (13.5, 26.5, 9.5, 6.2, WILLOW_FROST_CROWN, 0.42, 401),
        (50.5, 27.0, 9.5, 6.2, WILLOW_FROST_CROWN, 0.40, 402),
        (22.0, 18.5, 10.5, 6.6, WILLOW_FROST_CROWN, 0.46, 403),
        (42.0, 19.0, 10.5, 6.6, WILLOW_FROST_CROWN, 0.44, 404),
        (32.0, 22.0, 10.5, 6.4, WILLOW_FROST_CROWN, 0.38, 405),
        (32.0, 12.5, 11.5, 6.6, WILLOW_FROST_CROWN, 0.52, 406),
    ]
    for lx, ly, rx, ry, cols, sc, sd in lobes:
        draw_clustered_foliage_puff(c, lx, ly, rx, ry, cols, seed=sd, snow_cap=sc, spikiness=0.26)

    # Foreground cascading icy pale-cyan & snow-tufted weeping willow strands (varied lengths!)
    front_strands = [
        (7, 29, 57), (10, 28, 62), (14, 29, 59), (18, 27, 63), (22, 26, 56),
        (41, 26, 58), (45, 27, 63), (49, 28, 60), (53, 29, 62), (56, 30, 56),
        (26, 27, 48), (37, 27, 50),
    ]
    for sx, sy0, sy1 in front_strands:
        for y in range(sy0, sy1 + 1):
            sway = 1 if ((y // 5 + sx) % 3 == 0 and y > sy0 + 6) else 0
            px_x = sx + sway
            if (y - sy0) % 5 == 0:
                c.px(px_x, y, wht[6])
            elif (y - sy0) % 3 == 0:
                c.px(px_x, y, gl[6])
            elif y > sy1 - 4:
                c.px(px_x, y, gl[5])
            else:
                c.px(px_x, y, ms[3] if sx % 2 == 0 else gl[4])
    return c


def make_brc_hly() -> Canvas:
    """5. sn-w02-brc-hly (2x2 = 32x32): Clustered dark-green holly bush with scarlet berries & snow caps."""
    c = Canvas(2, 2)
    draw_snow_ground_shadow(c, 16.5, 27.0, 12.0, 3.2, seed=51)
    draw_base_snowdrift(c, 16.0, 26.0, 10.5, 2.8, seed=52)

    lobes = [
        (10.5, 18.5, 6.8, 5.2, HOLLY_EVERGREEN, 0.36, 501),
        (21.5, 19.0, 6.8, 5.2, HOLLY_EVERGREEN, 0.34, 502),
        (16.0, 12.5, 7.6, 5.6, HOLLY_EVERGREEN, 0.48, 503),
        (13.0, 20.5, 6.2, 4.6, HOLLY_EVERGREEN, 0.28, 504),
        (19.5, 20.5, 6.2, 4.6, HOLLY_EVERGREEN, 0.26, 505),
    ]
    for lx, ly, rx, ry, cols, sc, sd in lobes:
        draw_clustered_foliage_puff(c, lx, ly, rx, ry, cols, seed=sd, snow_cap=sc, spikiness=0.31)

    for bx, by in ((9, 20), (14, 22), (18, 18), (22, 21), (13, 15)):
        draw_berry_cluster(c, bx, by, frosty=True)
    return c


def make_brc_ald() -> Canvas:
    """6. sn-w02-brc-ald (3x4 = 48x64): Hardy northern alder tree with dark bark, catkins & snow canopy."""
    c = Canvas(3, 4)
    draw_snow_ground_shadow(c, 25.0, 57.5, 17.5, 4.2, seed=61)
    draw_base_snowdrift(c, 24.0, 56.0, 11.5, 3.6, seed=62)

    # Multi-stemmed hardy streamside alder trunks
    draw_birch_trunk(c, 21.5, 23.0, 26, 57, 1.5, 2.6, 4.5, style="dark", seed=63, curve_x=-1.2)
    draw_birch_trunk(c, 27.5, 25.5, 30, 57, 1.3, 2.2, 3.8, style="dark", seed=64, curve_x=1.4)
    draw_branch(c, 21, 37, 11, 29, R["darkwood"][0], R["cha"][3], thick=True)
    draw_branch(c, 28, 38, 37, 30, R["darkwood"][0], R["cha"][3], thick=True)

    lobes = [
        (12.0, 28.5, 8.4, 5.5, ALDER_WINTER_CROWN, 0.36, 601),
        (36.5, 29.5, 8.4, 5.5, ALDER_WINTER_CROWN, 0.34, 602),
        (17.5, 19.5, 9.0, 5.8, ALDER_WINTER_CROWN, 0.42, 603),
        (31.5, 20.5, 8.8, 5.6, ALDER_WINTER_CROWN, 0.40, 604),
        (24.0, 24.5, 8.8, 5.6, ALDER_WINTER_CROWN, 0.32, 605),
        (23.5, 12.5, 9.5, 5.8, ALDER_WINTER_CROWN, 0.48, 606),
    ]
    for lx, ly, rx, ry, cols, sc, sd in lobes:
        draw_clustered_foliage_puff(c, lx, ly, rx, ry, cols, seed=sd, snow_cap=sc, spikiness=0.28)

    # Dangling golden-copper alder catkins & tiny dark woody alder cones
    catkins = [(9, 32), (15, 33), (21, 29), (28, 30), (34, 33), (39, 32), (18, 22), (31, 23)]
    for kx, ky in catkins:
        c.px(kx, ky, R["cha"][2])
        c.px(kx, ky + 1, R["orange"][3])
        c.px(kx, ky + 2, R["yellow"][4])
        c.px(kx + 1, ky, R["darkwood"][0])  # tiny dark alder cone beside catkin
    return c


def make_brc_shb() -> Canvas:
    """7. sn-w02-brc-shb (3x2 = 48x32): Wind-sheared low Arctic willow & heather scrub with rime frost."""
    c = Canvas(3, 2)
    draw_snow_ground_shadow(c, 24.5, 27.0, 19.5, 3.6, seed=71)
    draw_base_snowdrift(c, 24.0, 26.0, 17.5, 3.2, seed=72)

    # Gnarled wind-bent dwarf arctic willow stems
    draw_branch(c, 16, 25, 10, 19, R["darkwood"][0], R["wood"][4], thick=True)
    draw_branch(c, 25, 25, 36, 18, R["darkwood"][0], R["wood"][4], thick=True)

    # Asymmetric wind-sheared tundra cushions (heather plum + frosted arctic willow)
    lobes = [
        (11.5, 19.5, 8.0, 4.8, TUNDRA_HEATHER, 0.34, 701),
        (36.5, 19.0, 8.2, 4.8, WILLOW_FROST_CROWN, 0.32, 702),
        (22.0, 15.5, 9.5, 5.4, TUNDRA_HEATHER, 0.42, 703),
        (30.0, 16.5, 8.8, 5.2, WILLOW_FROST_CROWN, 0.38, 704),
        (18.0, 21.0, 7.8, 4.5, WILLOW_FROST_CROWN, 0.30, 705),
        (29.0, 21.5, 8.0, 4.5, TUNDRA_HEATHER, 0.28, 706),
    ]
    for lx, ly, rx, ry, cols, sc, sd in lobes:
        draw_clustered_foliage_puff(c, lx, ly, rx, ry, cols, seed=sd, snow_cap=sc, spikiness=0.30)

    # Glistening windward rime-ice needles jutting left/up-left
    for rx_p, ry_p in ((5, 18), (8, 15), (14, 12), (21, 10), (31, 12)):
        c.hline(rx_p, rx_p + 1, ry_p, R["glass"][6])
        c.px(rx_p, ry_p, R["white"][6])
    return c


def make_brc_brr() -> Canvas:
    """8. sn-w02-brc-brr (2x2 = 32x32): Low evergreen winter cranberry/lingonberry bush on snow."""
    c = Canvas(2, 2)
    draw_snow_ground_shadow(c, 16.5, 27.0, 12.0, 3.2, seed=81)
    draw_base_snowdrift(c, 16.0, 25.5, 11.5, 3.2, seed=82)

    cranberry_green = [
        R["ink"][0],
        R["midori"][1],
        R["green"][1],
        R["green"][2],
        R["midori"][4],
        R["midori"][6],
    ]
    lobes = [
        (10.5, 19.5, 6.6, 4.8, cranberry_green, 0.34, 801),
        (21.5, 19.5, 6.6, 4.8, cranberry_green, 0.32, 802),
        (16.0, 14.5, 7.8, 5.2, cranberry_green, 0.44, 803),
        (16.0, 21.0, 7.4, 4.6, cranberry_green, 0.25, 804),
    ]
    for lx, ly, rx, ry, cols, sc, sd in lobes:
        draw_clustered_foliage_puff(c, lx, ly, rx, ry, cols, seed=sd, snow_cap=sc, spikiness=0.28)

    # Rich frosty ruby cranberries / lingonberries across bush + 2 spilled onto snow
    for bx, by in ((8, 20), (13, 18), (17, 22), (21, 19), (15, 15), (11, 22), (23, 21)):
        c.px(bx, by, R["maple"][2])
        c.px(bx + 1, by, R["red"][4])
        c.px(bx, by - 1, R["pink"][5])
    c.px(10, 26, R["red"][3])
    c.px(21, 26, R["maple"][3])
    return c


def make_brc_asp() -> Canvas:
    """9. sn-w02-brc-asp (3x5 = 48x80): Pale-barked boreal aspen retaining golden leaves dusted with frost."""
    c = Canvas(3, 5)
    draw_snow_ground_shadow(c, 25.0, 73.0, 16.5, 4.4, seed=91)
    draw_base_snowdrift(c, 24.0, 71.5, 11.5, 3.8, seed=92)

    # Fallen golden aspen leaves scattered on base snowdrift
    for lx, ly in ((16, 72), (20, 73), (28, 72), (31, 73)):
        c.px(lx, ly, R["orange"][4])
        c.px(lx + 1, ly, R["yellow"][4])

    # Tall pale sage-white aspen trunk with dark eye scars
    draw_birch_trunk(c, 24.0, 24.0, 22, 72, 1.6, 3.0, 5.4, style="aspen", seed=93, curve_x=1.0)
    draw_branch(c, 23, 44, 14, 36, R["stone"][1], R["midori"][6], thick=True)
    draw_branch(c, 25, 39, 34, 31, R["stone"][1], R["midori"][6], thick=True)
    draw_branch(c, 23, 29, 15, 21, R["stone"][1], R["midori"][7], thick=True)

    # Columnar-tiered multi-lobed golden aspen foliage dusted with frost & snow caps
    lobes = [
        (13.5, 35.5, 8.4, 5.8, ASPEN_GOLD_CROWN, 0.28, 901),
        (34.5, 33.0, 8.6, 5.8, ASPEN_GOLD_CROWN, 0.26, 902),
        (24.0, 38.0, 8.5, 5.6, ASPEN_GOLD_CROWN, 0.22, 903),
        (15.5, 24.0, 9.2, 6.2, ASPEN_GOLD_CROWN, 0.32, 904),
        (33.0, 23.5, 9.0, 6.0, ASPEN_GOLD_CROWN, 0.30, 905),
        (24.0, 26.5, 8.8, 5.8, ASPEN_GOLD_CROWN, 0.26, 906),
        (18.5, 14.5, 8.6, 5.8, ASPEN_GOLD_CROWN, 0.38, 907),
        (29.5, 15.0, 8.4, 5.6, ASPEN_GOLD_CROWN, 0.36, 908),
        (24.0, 8.5, 7.8, 5.4, ASPEN_GOLD_CROWN, 0.46, 909),
    ]
    for lx, ly, rx, ry, cols, sc, sd in lobes:
        draw_clustered_foliage_puff(c, lx, ly, rx, ry, cols, seed=sd, snow_cap=sc, spikiness=0.28)
    return c


def make_brc_hed() -> Canvas:
    """10. sn-w02-brc-hed (4x2 = 64x32): Trimmed evergreen northern hedge block under fresh snow cushion."""
    c = Canvas(4, 2)
    draw_snow_ground_shadow(c, 32.5, 27.5, 27.5, 3.2, seed=101)

    wht = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]
    fol = R["foliage"]
    grn = R["green"]

    # 3/4 Orthographic evergreen hedge body (x=5..58, y=7..26): textured multi-tufted front + side elevation
    x0, x1 = 5, 58
    for y in range(9, 27):
        for x in range(x0, x1 + 1):
            # Rounded corner taper at top & bottom corners
            if (x in (x0, x1)) and (y <= 10 or y >= 25):
                continue
            # Scalloped leafy bottom edge resting on snow
            bot_lim = 26 - (1 if ((x // 3) % 2 == 0 and x not in (x0 + 1, x1 - 1)) else 0)
            if y > bot_lim:
                continue
            if x == x0 or x == x1 or y == bot_lim:
                c.px(x, y, ink[0])
                continue
            # Right 6px acts as slightly darker 3/4 side plane of the trimmed hedge block
            is_right_side = x >= x1 - 6
            gx = x // 2
            gy = y // 2
            tuft = ((gx * 23 + gy * 17) % 11) / 11.0
            notch = (x * 7 + y * 13) % 9 == 0
            if is_right_side:
                col = ink[0] if notch else (fol[0] if tuft < 0.55 else fol[1])
            else:
                if notch:
                    col = fol[0]
                elif tuft > 0.72:
                    col = grn[3]
                elif tuft > 0.40:
                    col = fol[2]
                else:
                    col = fol[1]
            c.px(x, y, col)

    # Thick plump 3/4 top snow cushion overhanging the evergreen hedge front (y=6..16)
    for x in range(x0 - 1, x1 + 2):
        u = (x - 31.5) / 27.5
        # Soft multi-pillow top contour & scalloped overhanging snow lip
        y_top = 6 + (1 if abs(u) > 0.88 else 0) + (1 if int(abs(x - 18)) % 15 == 0 else 0)
        drip = int(round(1.6 * math.sin(x * 0.45) + 0.9 * math.cos(x * 0.95)))
        y_hem = 15 + max(-1, min(2, drip)) - (1 if x >= x1 - 4 else 0)
        for y in range(y_top, y_hem + 1):
            if x in (x0 - 1, x1 + 1) and (y == y_top or y == y_hem):
                continue
            if y == y_top:
                c.px(x, y, cw[1] if x < 46 else ink[2])
            elif x == x0 - 1:
                c.px(x, y, wht[1])
            elif x == x1 + 1:
                c.px(x, y, ink[2])
            elif y == y_hem:
                c.px(x, y, cw[1] if x > 40 else cw[2])
            elif y == y_hem - 1:
                c.px(x, y, cw[3] if x < 48 else cw[2])
            elif y <= y_top + 3 and x < 50:
                c.px(x, y, wht[6])
            else:
                c.px(x, y, wht[5] if x < 51 else cw[3])
        # Crisp cast shadow under overhanging snow lip on the hedge leaves
        if x0 < x < x1 and y_hem + 1 <= 24:
            c.px(x, y_hem + 1, ink[0])
            if (x % 2 == 0) and y_hem + 2 <= 24:
                c.px(x, y_hem + 2, fol[0])

    # Two small playful evergreen leaf sprigs poking slightly into the snow hem
    for sx, sy in ((18, 14), (41, 15)):
        c.px(sx, sy, grn[2])
        c.px(sx + 1, sy, grn[3])
        c.px(sx, sy + 1, fol[1])

    # Low discontinuous snow drift cushions banked along the base of the hedge
    for bx, brx in ((14.0, 8.5), (33.0, 9.5), (50.0, 7.5)):
        draw_base_snowdrift(c, bx, 26.5, brx, 2.2, seed=int(bx))
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w02-brc-slv", 3, 5, "Class A", make_brc_slv),
    ("sn-w02-brc-row", 3, 4, "Class A", make_brc_row),
    ("sn-w02-brc-twg", 4, 5, "Class A", make_brc_twg),
    ("sn-w02-brc-wil", 4, 5, "Class A", make_brc_wil),
    ("sn-w02-brc-hly", 2, 2, "Class B", make_brc_hly),
    ("sn-w02-brc-ald", 3, 4, "Class A", make_brc_ald),
    ("sn-w02-brc-shb", 3, 2, "Class B", make_brc_shb),
    ("sn-w02-brc-brr", 2, 2, "Class B", make_brc_brr),
    ("sn-w02-brc-asp", 3, 5, "Class A", make_brc_asp),
    ("sn-w02-brc-hed", 4, 2, "Class B", make_brc_hed),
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
        "SN02 Frost Taiga & Fjord Wild - Batch sn02_b02 Hoarfrost Silver Birch, Rowan, Winter Willow, Aspen & Berry Shrubs (4x QA)",
        fill=(235, 240, 248, 255),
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

        short_id = item_id.replace("sn-w02-", "")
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
