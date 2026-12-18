#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se03_b04.

World: sengoku_edo / Category: se03_shrine_temple_garden / Batch: se03_b04
Title: 일본 사계절 수목·벚나무·단풍·대나무·삼나무 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 3/4 top-down RPG pixel art, top-left lighting, organic irregular multi-lobed
clustered foliage/blossom puffs with layered highlight-midtone-shadow clusters, visible branch
gaps, and twisted trunks with grounded root shadows (zero smooth lollipop ovals).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (OBJGEN_ROOT / "src", OBJGEN_ROOT):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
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

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared Botanical Helpers: Gnarled Bark Limbs & Multi-Lobed Leaf/Blossom Puffs
# ---------------------------------------------------------------------------
def _hash2(x: int, y: int, seed: int) -> int:
    h = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) & 0xFF


def draw_dappled_shadow(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    col_core: RGBA,
    col_rim: RGBA,
    seed: int = 11,
) -> None:
    """Organic scalloped ground shadow (never a smooth geometric oval)."""
    x0 = max(0, int(cx - rx - 3))
    x1 = min(c.w - 1, int(cx + rx + 3))
    y0 = max(0, int(cy - ry - 2))
    y1 = min(c.h - 1, int(cy + ry + 2))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(rx, 1.0)
            dy = (y - cy) / max(ry, 1.0)
            ang = math.atan2(dy, dx)
            wob = 1.0 + 0.13 * math.sin(5.0 * ang + seed) + 0.08 * math.cos(7.0 * ang - seed * 0.5)
            d = math.hypot(dx, dy) / wob
            if d <= 0.78:
                c.px(x, y, col_core)
            elif d <= 1.0:
                if _hash2(x, y, seed) > 55:
                    c.px(x, y, col_rim)


def draw_gnarled_limb(
    c: Canvas,
    pts: list[tuple[float, float, float]],
    bark_cols: tuple[RGBA, RGBA, RGBA, RGBA],
    *,
    lenticels: RGBA | None = None,
    seed: int = 7,
) -> None:
    """Draw a tapered crooked trunk/branch path `(x, y, radius)` with 3/4 top-left bark lighting.

    bark_cols = (outline_dark, right_shadow, mid_bark, left_highlight)
    """
    c_out, c_sh, c_mid, c_hi = bark_cols
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        vx = x1 - x0
        vy = y1 - y0
        vlen = max(0.001, math.hypot(vx, vy))
        # Perpendicular normal pointing toward top-left light (-0.72, -0.69)
        nx, ny = -vy / vlen, vx / vlen
        if nx * (-0.72) + ny * (-0.69) < 0:
            nx, ny = -nx, -ny

        for s in range(steps + 1):
            t = s / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            rad = r0 + (r1 - r0) * t
            ir = int(math.ceil(rad + 1.0))
            for py in range(int(cy) - ir, int(cy) + ir + 1):
                for px in range(int(cx) - ir, int(cx) + ir + 1):
                    ddx = px - cx
                    ddy = py - cy
                    dist = math.hypot(ddx, ddy)
                    if dist <= rad:
                        # Project along light-facing normal
                        proj = (ddx * nx + ddy * ny) / max(rad, 0.6)
                        hval = _hash2(px, py, seed)
                        if dist >= rad - 0.85 and proj < -0.15:
                            col = c_out
                        elif dist >= rad - 0.65 and proj >= 0.45:
                            col = c_mid if rad < 1.6 else c_sh
                        elif proj >= 0.32:
                            col = c_hi if (hval > 70 or rad <= 1.5) else c_mid
                        elif proj >= -0.22:
                            col = c_mid if hval > 55 else c_sh
                        else:
                            col = c_sh if hval > 80 else c_out
                        if lenticels is not None and rad >= 2.2 and -0.2 <= proj <= 0.45:
                            if py % 3 == 0 and (px + py) % 4 == (seed % 4):
                                col = lenticels
                        c.px(px, py, col)


def draw_clustered_puff(
    c: Canvas,
    cx: int,
    cy: int,
    tufts: list[tuple[int, int, float, float]],
    cols: tuple[RGBA, RGBA, RGBA, RGBA, RGBA, RGBA],
    *,
    style: str = "leaf",
    seed: int = 1,
    carve_gaps: list[tuple[int, int, float, float]] | None = None,
) -> None:
    """Render an organic multi-lobed cluster composed of overlapping sub-tufts.

    Each tuft in `tufts` is `(dx, dy, rx, ry)` evaluated in back-to-front order so upper-front
    leaf tufts cast crisp 1px dark cluster crevices onto lower tufts — producing unmistakable
    multi-lobed layered highlight/midtone/shadow foliage clusters (NEVER smooth ovals).

    cols = (c_out, c_deep, c_sh, c_mid, c_lit, c_hi)
    style in {"leaf", "sakura", "maple", "pine", "cedar", "shrub"}
    """
    c_out, c_deep, c_sh, c_mid, c_lit, c_hi = cols

    for idx, (dx, dy, rx, ry) in enumerate(tufts):
        tcx = cx + dx
        tcy = cy + dy
        ph = seed * 1.37 + idx * 2.11
        x0 = max(0, int(tcx - rx - 3))
        x1 = min(c.w - 1, int(tcx + rx + 3))
        y0 = max(0, int(tcy - ry - 3))
        y1 = min(c.h - 1, int(tcy + ry + 3))

        # Local mask for clean outline & internal cluster shading
        mw = x1 - x0 + 1
        mh = y1 - y0 + 1
        if mw <= 0 or mh <= 0:
            continue
        mask = np.zeros((mh, mw), dtype=np.uint8)

        for py in range(y0, y1 + 1):
            for px in range(x0, x1 + 1):
                ux = (px - tcx) / max(rx, 0.8)
                uy = (py - tcy) / max(ry, 0.8)
                ang = math.atan2(uy, ux)
                if style == "maple":
                    # Spiky serrated palmate star-leaf lobes
                    mod = (
                        1.0
                        + 0.19 * math.cos(5.0 * ang + ph)
                        + 0.13 * math.sin(9.0 * ang - ph * 0.7)
                    )
                elif style == "pine":
                    # Flat-bottomed, spiky needle-fan upper dome
                    flat_bot = 0.76 if uy > 0.28 else 1.0
                    mod = flat_bot * (
                        1.0
                        + 0.15 * math.cos(7.0 * ang + ph)
                        + (0.12 * abs(math.sin(11.0 * ang + ph)) if uy < 0.15 else 0.0)
                    )
                elif style == "cedar":
                    # Feathery drooping bough scallops
                    droop = 1.12 if (uy > 0.1 and abs(ux) > 0.35) else 1.0
                    mod = droop * (
                        1.0
                        + 0.17 * math.sin(6.0 * ang + ph)
                        + 0.10 * math.cos(10.0 * ang + ph * 1.3)
                    )
                elif style == "sakura":
                    # Fluffy multi-petal scalloped cloud tufts
                    mod = (
                        1.0
                        + 0.16 * math.sin(5.0 * ang + ph)
                        + 0.09 * math.cos(8.0 * ang - ph)
                    )
                else:
                    # Crisp scalloped broadleaf shrub/tree tufts
                    mod = (
                        1.0
                        + 0.15 * math.sin(5.0 * ang + ph)
                        + 0.10 * math.cos(7.0 * ang + ph * 0.8)
                    )

                if math.hypot(ux, uy) <= mod:
                    mask[py - y0, px - x0] = 1

        # Remove any isolated 1-neighbor stray whiskers for ultra-crisp pixel edges
        for my in range(mh):
            for mx in range(mw):
                if mask[my, mx]:
                    nb = 0
                    for ndy, ndx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ny2, nx2 = my + ndy, mx + ndx
                        if 0 <= ny2 < mh and 0 <= nx2 < mw and mask[ny2, nx2]:
                            nb += 1
                    if nb <= 1 and (rx >= 2.8 and ry >= 2.8):
                        mask[my, mx] = 0

        # Render shaded pixels of this sub-tuft onto canvas
        for my in range(mh):
            for mx in range(mw):
                if not mask[my, mx]:
                    continue
                px = x0 + mx
                py = y0 + my

                # Check edge flags
                up_in = my > 0 and mask[my - 1, mx] == 1
                dn_in = my + 1 < mh and mask[my + 1, mx] == 1
                lf_in = mx > 0 and mask[my, mx - 1] == 1
                rt_in = mx + 1 < mw and mask[my, mx + 1] == 1
                is_border = not (up_in and dn_in and lf_in and rt_in)

                # Local + global top-left lighting (-0.68, -0.73)
                lux = (px - tcx) / max(rx, 1.0)
                luy = (py - tcy) / max(ry, 1.0)
                gux = (px - cx) / max(rx * 2.1, 3.0)
                guy = (py - cy) / max(ry * 2.1, 3.0)
                light = -(0.62 * lux + 0.78 * luy) * 0.68 + -(0.58 * gux + 0.81 * guy) * 0.32

                # Coherent 2x2 leaf-clump texture (avoids single-pixel noise dithering)
                clump = _hash2((px // 2) + idx * 3, (py // 2) - idx * 2, seed)
                fine = _hash2(px, py, seed + idx * 17)
                already_opaque = c.get_a(px, py) == 255

                if is_border:
                    if not dn_in or (not rt_in and luy > -0.1):
                        # Lower / lower-right silhouette or inter-lobe overlap shadow crease!
                        col = c_deep if already_opaque else c_out
                    elif not rt_in or (not lf_in and luy > 0.35):
                        col = c_sh if already_opaque else c_deep
                    else:
                        # Upper-left sunlit tuft rim
                        col = c_lit if light > 0.30 else (c_mid if already_opaque else c_sh)
                else:
                    if light >= 0.46 and clump > 75:
                        col = c_hi if (light >= 0.60 or fine > 135) else c_lit
                    elif light >= 0.16:
                        col = c_lit if clump > 85 else c_mid
                    elif light >= -0.18:
                        col = c_mid if clump > 80 else c_sh
                    elif light >= -0.46:
                        col = c_sh if clump > 70 else c_deep
                    else:
                        col = c_deep if fine > 65 else c_out

                c.px(px, py, col)

    # Optional explicit branch-window gaps carved cleanly with dark inner foliage rim
    if carve_gaps:
        for gx, gy, grx, gry in carve_gaps:
            for py in range(max(0, int(gy - gry - 2)), min(c.h, int(gy + gry + 3))):
                for px in range(max(0, int(gx - grx - 2)), min(c.w, int(gx + grx + 3))):
                    dd = math.hypot((px - gx) / max(grx, 0.8), (py - gy) / max(gry, 0.8))
                    if dd <= 0.92:
                        c.px(px, py, None)
                    elif dd <= 1.28 and c.get_a(px, py) == 255:
                        c.px(px, py, c_deep if py < gy else c_out)


# ---------------------------------------------------------------------------
# 1. se-w03-tre-saku (4x4 = 64x64, Class B)
# 만개한 연분홍 왕벚나무(클러스터 수관)
# Majestic blooming Japanese cherry tree with layered multi-lobed pink blossom clouds and dark bark.
# ---------------------------------------------------------------------------
def make_tre_saku() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    mos = R["moss"]
    pnk = R["pink"]
    red = R["red"]
    whi = R["white"]
    crm = R["cream"]

    # 1) Ground dappled shadow + fallen sakura petals around root flare
    draw_dappled_shadow(c, 32.0, 57.0, 21.0, 4.8, asp[0], asp[1], seed=101)

    # 2) Back-tier deep shadow sakura blossom puffs (behind crooked cherry limbs)
    back_cols = (pnk[0], red[0], pnk[1], pnk[2], pnk[3], pnk[4])
    draw_clustered_puff(
        c, 22, 23,
        [(-8, 4, 6.5, 5.2), (-2, -4, 7.0, 5.5), (6, 2, 6.5, 5.0)],
        back_cols, style="sakura", seed=12,
    )
    draw_clustered_puff(
        c, 42, 23,
        [(-5, -3, 6.8, 5.4), (4, -2, 6.8, 5.2), (8, 4, 6.2, 4.8)],
        back_cols, style="sakura", seed=19,
    )

    # 3) Gnarled Purplish-Dark Cherry Trunk, Flared Roots & Wide Forked Limbs
    bark_main = (dwd[0], dwd[1], dwd[3], wod[4])
    bark_branch = (dwd[0], dwd[1], dwd[2], wod[3])

    # Sprawling mossy root claws gripping ground (y=50..60)
    draw_gnarled_limb(c, [(29, 50, 3.6), (23, 55, 2.3), (17, 58, 1.3)], bark_main, seed=31)
    draw_gnarled_limb(c, [(31, 51, 3.4), (28, 57, 2.1), (25, 60, 1.2)], bark_main, seed=32)
    draw_gnarled_limb(c, [(34, 50, 3.6), (39, 55, 2.3), (45, 58, 1.3)], bark_main, seed=33)
    draw_gnarled_limb(c, [(33, 52, 2.8), (36, 58, 1.8)], bark_main, seed=34)

    # Thick slightly twisted trunk with horizontal cherry lenticel bark lines
    draw_gnarled_limb(
        c,
        [(31.5, 53.0, 5.2), (30.0, 46.0, 4.6), (31.0, 39.5, 4.3), (31.5, 35.0, 3.9)],
        bark_main,
        lenticels=ced[3],
        seed=35,
    )

    # Moss accents hugging root knuckles
    for mx, my, mc in (
        (23, 55, mos[2]), (24, 55, mos[3]), (22, 56, mos[1]),
        (30, 56, mos[2]), (31, 55, mos[3]), (38, 55, mos[2]), (39, 56, mos[1]),
    ):
        c.px(mx, my, mc)

    # Three major crooked boughs visible right through the canopy branch gaps!
    # Left sweeping cherry bough
    draw_gnarled_limb(
        c,
        [(30.0, 37.5, 3.1), (24.0, 32.5, 2.5), (17.0, 29.0, 2.0), (10.0, 27.0, 1.3)],
        bark_branch, lenticels=wod[4], seed=41,
    )
    draw_gnarled_limb(c, [(23.5, 32.0, 1.9), (20.0, 23.5, 1.5), (16.0, 17.0, 1.1)], bark_branch, seed=42)
    # Central-upper crooked bough
    draw_gnarled_limb(
        c,
        [(31.5, 35.5, 2.8), (29.5, 27.0, 2.2), (31.5, 19.0, 1.7), (30.0, 12.0, 1.2)],
        bark_branch, seed=43,
    )
    # Right sweeping cherry bough
    draw_gnarled_limb(
        c,
        [(33.0, 37.5, 3.0), (39.5, 32.0, 2.4), (47.0, 28.5, 1.9), (53.0, 27.0, 1.3)],
        bark_branch, lenticels=wod[4], seed=44,
    )
    draw_gnarled_limb(c, [(40.0, 31.5, 1.9), (43.0, 22.5, 1.5), (46.0, 16.0, 1.1)], bark_branch, seed=45)

    # 4) Mid-tier & Crown Multi-Lobed Sakura Blossom Clouds (leaving explicit branch windows!)
    mid_sakura = (pnk[0], pnk[1], pnk[2], pnk[3], pnk[4], pnk[5])
    lit_sakura = (pnk[1], pnk[2], pnk[3], pnk[4], pnk[5], whi[6])
    warm_sakura = (red[0], pnk[1], red[3], pnk[3], pnk[4], pnk[5])

    # Lower-left cascading blossom cloud (x=3..22, y=24..41)
    draw_clustered_puff(
        c, 12, 32,
        [(-5, 2, 4.8, 4.2), (2, 4, 5.2, 4.2), (-4, -4, 5.4, 4.4), (3, -3, 5.0, 4.2)],
        mid_sakura, style="sakura", seed=51,
    )
    # Lower-right cascading blossom cloud (x=42..60, y=23..40)
    draw_clustered_puff(
        c, 51, 31,
        [(4, 3, 4.8, 4.2), (-3, 4, 5.0, 4.0), (3, -4, 5.2, 4.4), (-4, -3, 4.8, 4.0)],
        warm_sakura, style="sakura", seed=52,
    )
    # Mid-left upper bough cloud (x=5..24, y=12..26) — leaves gap around (22..26, 28..33)!
    draw_clustered_puff(
        c, 15, 19,
        [(-6, 2, 5.2, 4.4), (1, 3, 5.0, 4.0), (-3, -4, 5.6, 4.6), (4, -3, 5.2, 4.3)],
        lit_sakura, style="sakura", seed=53,
    )
    # Mid-right upper bough cloud (x=40..58, y=12..25) — leaves gap around (37..42, 27..32)!
    draw_clustered_puff(
        c, 48, 18,
        [(5, 2, 5.0, 4.3), (-2, 3, 4.8, 4.0), (3, -4, 5.2, 4.3), (-4, -3, 5.0, 4.2)],
        mid_sakura, style="sakura", seed=54,
    )
    # Upper-left high crown cloud (x=13..32, y=5..18)
    draw_clustered_puff(
        c, 22, 11,
        [(-5, 2, 5.2, 4.2), (3, 2, 5.0, 4.2), (-2, -4, 5.5, 4.4), (4, -3, 4.8, 4.0)],
        lit_sakura, style="sakura", seed=55,
    )
    # Upper-right crown cloud (x=33..51, y=5..18)
    draw_clustered_puff(
        c, 41, 11,
        [(4, 2, 5.2, 4.2), (-3, 2, 4.8, 4.0), (2, -4, 5.2, 4.2), (-4, -3, 4.8, 4.0)],
        mid_sakura, style="sakura", seed=56,
    )
    # Apex sunlit royal cherry dome (x=23..41, y=2..14)
    draw_clustered_puff(
        c, 31, 8,
        [(-5, 1, 5.0, 4.0), (4, 1, 4.8, 4.0), (-1, -3, 5.4, 4.2), (1, 3, 5.0, 3.8)],
        lit_sakura, style="sakura", seed=57,
    )
    # Center-front overhanging blossom cluster above the main fork (x=23..39, y=17..28)
    # Leaves lower fork (28..35, 30..38) and lateral branch windows clearly open!
    draw_clustered_puff(
        c, 31, 22,
        [(-5, 2, 4.6, 3.8), (4, 2, 4.6, 3.8), (-2, -3, 5.0, 4.0), (3, -2, 4.5, 3.8)],
        lit_sakura, style="sakura", seed=58,
    )
    # Two smaller front flank blossom puffs framing the lower trunk fork without hiding it
    draw_clustered_puff(
        c, 21, 35,
        [(-3, 1, 3.8, 3.2), (2, 2, 3.6, 3.0), (0, -2, 4.0, 3.2)],
        warm_sakura, style="sakura", seed=59,
    )
    draw_clustered_puff(
        c, 42, 35,
        [(3, 1, 3.8, 3.2), (-2, 2, 3.6, 3.0), (0, -2, 4.0, 3.2)],
        warm_sakura, style="sakura", seed=60,
    )

    # 5) Crisp 4-petal sakura floret accents on sunlit puffs + drifting air/ground petals
    floret_centers = [
        (13, 16), (19, 9), (28, 6), (34, 8), (24, 14),
        (10, 29), (29, 20), (39, 10), (46, 15), (49, 28),
    ]
    for fx, fy in floret_centers:
        c.px(fx, fy, red[3])
        c.px(fx - 1, fy, whi[6])
        c.px(fx, fy - 1, whi[6])
        c.px(fx + 1, fy, pnk[5])
        c.px(fx, fy + 1, pnk[4])

    # Loose petals drifting in mid-air below boughs & resting on ground around roots
    air_petals = [
        (8, 43, pnk[5]), (9, 43, pnk[4]),
        (15, 46, whi[6]), (16, 47, pnk[4]),
        (48, 43, pnk[5]), (53, 47, pnk[4]), (54, 47, pnk[3]),
        (43, 48, pnk[5]),
    ]
    ground_petals = [
        (14, 56, pnk[4]), (15, 56, pnk[5]),
        (19, 59, whi[6]), (20, 59, pnk[4]),
        (26, 61, pnk[5]), (35, 60, pnk[4]), (36, 60, red[5]),
        (42, 59, pnk[5]), (47, 56, pnk[4]), (48, 57, whi[5]),
        (12, 58, crm[6]), (50, 58, pnk[3]),
    ]
    for px, py, pc in air_petals + ground_petals:
        c.px(px, py, pc)

    return c


# ---------------------------------------------------------------------------
# 2. se-w03-tre-mapl (4x4 = 64x64, Class B)
# 불타는 붉은 일본 단풍나무(모미지·클러스터)
# Graceful autumn Japanese maple crowned with vibrant multi-lobed crimson and scarlet leaf clusters.
# ---------------------------------------------------------------------------
def make_tre_mapl() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    asp = R["asphalt"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    stn = R["stone"]
    mos = R["moss"]
    mpl = R["maple"]
    red = R["red"]
    aka = R["aka"]
    org = R["orange"]

    # 1) Ground shadow + mossy garden rock beside maple roots + fallen crimson leaves
    draw_dappled_shadow(c, 31.0, 57.5, 20.0, 4.5, asp[0], asp[1], seed=202)

    # Mossy garden accent stone tucked at right root base (x=36..44, y=51..58)
    draw_clustered_puff(
        c, 40, 54,
        [(-2, 1, 3.2, 2.4), (2, 1, 3.0, 2.2), (0, -1, 3.0, 2.2)],
        (stn[0], stn[1], stn[2], stn[3], mos[3], mos[4]),
        style="shrub", seed=205,
    )

    # 2) Deep crimson back-canopy leaf shelves
    back_maple = (mpl[0], red[0], mpl[1], mpl[2], mpl[3], mpl[4])
    draw_clustered_puff(
        c, 22, 19,
        [(-6, 2, 6.2, 4.2), (2, -2, 6.5, 4.4), (5, 3, 5.5, 3.8)],
        back_maple, style="maple", seed=210,
    )
    draw_clustered_puff(
        c, 42, 21,
        [(-4, -2, 6.0, 4.0), (4, 2, 6.2, 4.2)],
        back_maple, style="maple", seed=211,
    )

    # 3) Graceful Twin S-Curved Smooth Grey-Brown Momiji Trunks & Slender Twig Forks
    maple_bark = (dwd[0], wod[1], ced[2], ced[4])
    maple_twig = (dwd[0], dwd[2], wod[2], ced[3])

    # Root flare
    draw_gnarled_limb(c, [(27, 52, 3.0), (21, 57, 1.8), (16, 59, 1.1)], maple_bark, seed=221)
    draw_gnarled_limb(c, [(31, 53, 2.8), (35, 58, 1.7), (39, 60, 1.0)], maple_bark, seed=222)
    draw_gnarled_limb(c, [(28, 54, 2.4), (27, 59, 1.4)], maple_bark, seed=223)

    # Primary graceful S-curved left-center trunk
    draw_gnarled_limb(
        c,
        [(28.0, 54.0, 3.6), (25.0, 46.0, 3.1), (27.5, 37.5, 2.7), (25.5, 29.0, 2.2), (26.5, 19.0, 1.6)],
        maple_bark, seed=224,
    )
    # Left cascading maple limb
    draw_gnarled_limb(
        c,
        [(25.8, 39.0, 2.2), (18.5, 33.5, 1.8), (11.5, 32.0, 1.3)],
        maple_twig, seed=225,
    )
    draw_gnarled_limb(
        c,
        [(26.0, 29.5, 1.9), (17.5, 23.0, 1.5), (11.0, 20.0, 1.1)],
        maple_twig, seed=226,
    )
    # Companion graceful right-leaning secondary trunk
    draw_gnarled_limb(
        c,
        [(30.5, 53.5, 2.7), (35.5, 45.0, 2.3), (41.5, 37.0, 1.9), (49.5, 33.0, 1.4)],
        maple_bark, seed=227,
    )
    draw_gnarled_limb(
        c,
        [(36.5, 43.0, 1.9), (39.5, 29.0, 1.6), (45.5, 19.5, 1.2)],
        maple_twig, seed=228,
    )

    # Moss touches on trunk base
    for mx, my, mc in ((25, 55, mos[2]), (26, 54, mos[3]), (29, 56, mos[2]), (33, 55, mos[1])):
        c.px(mx, my, mc)

    # 4) Layered Horizontal / Cascading Serrated Momiji Shelves (with airy branch gaps!)
    scarlet_lit = (mpl[0], mpl[2], mpl[3], mpl[4], mpl[5], org[4])
    amber_crown = (mpl[1], mpl[2], mpl[4], aka[5], org[4], org[5])
    crimson_mid = (mpl[0], red[0], mpl[2], mpl[3], mpl[4], mpl[5])
    deep_tier = (mpl[0], red[0], mpl[1], mpl[2], mpl[3], mpl[4])

    # Tier A: High sunlit autumn crown shelf (x=15..41, y=4..16)
    draw_clustered_puff(
        c, 27, 10,
        [(-8, 1, 5.6, 3.6), (-1, -3, 6.0, 3.8), (6, 0, 5.8, 3.6), (1, 3, 5.4, 3.3)],
        amber_crown, style="maple", seed=231,
    )
    # Tier B: Upper-left cascading scarlet shelf (x=4..24, y=14..25) — gap around (22..28, 23..28)!
    draw_clustered_puff(
        c, 13, 20,
        [(-5, 1, 5.2, 3.4), (2, -2, 5.6, 3.6), (4, 2, 4.8, 3.2), (-2, 3, 4.6, 3.0)],
        scarlet_lit, style="maple", seed=232,
    )
    # Tier C: Far-left lower drooping momiji spray (x=3..21, y=28..39)
    draw_clustered_puff(
        c, 11, 33,
        [(-5, 1, 4.8, 3.2), (2, -2, 5.2, 3.4), (4, 2, 4.6, 3.0)],
        crimson_mid, style="maple", seed=233,
    )
    # Tier D: Upper-right sweeping momiji shelf (x=36..58, y=11..23)
    draw_clustered_puff(
        c, 47, 17,
        [(-5, -1, 5.5, 3.5), (3, -2, 5.4, 3.5), (5, 2, 5.2, 3.3), (-2, 3, 4.8, 3.0)],
        scarlet_lit, style="maple", seed=234,
    )
    # Tier E: Central-front glowing momiji cascade (x=21..39, y=21..31)
    # Leaves lower twin trunks (24..39, 34..48) and upper fork windows clearly exposed!
    draw_clustered_puff(
        c, 30, 26,
        [(-5, 0, 4.8, 3.2), (3, -1, 5.0, 3.2), (0, 2, 4.6, 3.0)],
        amber_crown, style="maple", seed=235,
    )
    # Tier F: Lower-right companion trunk shelf (x=39..60, y=27..40)
    draw_clustered_puff(
        c, 50, 33,
        [(-5, -1, 5.2, 3.4), (3, -2, 5.0, 3.3), (5, 2, 4.8, 3.2), (-2, 3, 4.8, 3.0)],
        deep_tier, style="maple", seed=236,
    )
    # Tier G: Small delicate mid-left accent leaf tuft (x=17..26, y=36..43)
    draw_clustered_puff(
        c, 21, 39,
        [(-2, 0, 3.4, 2.4), (2, 1, 3.2, 2.3)],
        crimson_mid, style="maple", seed=237,
    )

    # 5) Crisp palmate star-tip leaf highlights & fallen autumn momiji leaves on ground
    star_tips = [
        (19, 6, org[5]), (25, 5, org[5]), (31, 7, org[4]),
        (8, 17, org[5]), (14, 16, org[4]), (25, 23, org[5]),
        (42, 13, org[4]), (48, 13, mpl[5]), (7, 30, mpl[5]),
    ]
    for sx, sy, sc in star_tips:
        c.px(sx, sy, sc)
        c.px(sx + 1, sy + 1, mpl[5])

    fallen_leaves = [
        (13, 56, mpl[4]), (14, 56, org[3]),
        (18, 59, mpl[3]), (19, 58, mpl[5]),
        (24, 60, org[4]), (31, 59, mpl[4]), (32, 59, mpl[3]),
        (43, 59, mpl[5]), (47, 57, org[3]), (48, 57, mpl[3]),
        (15, 44, mpl[4]), (45, 43, org[4]),  # 2 drifting leaves mid-fall
    ]
    for lx, ly, lc in fallen_leaves:
        c.px(lx, ly, lc)

    return c


# ---------------------------------------------------------------------------
# 3. se-w03-tre-pine (4x4 = 64x64, Class B)
# 굽은 일본 적송·흑송 명품 소나무(클러스터)
# Sculptural crooked Japanese pine with tiered horizontal multi-lobed needle pads and reddish bark.
# ---------------------------------------------------------------------------
def make_tre_pine() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    brk = R["brick"]
    aka = R["aka"]
    stn = R["stone"]
    mos = R["moss"]
    fol = R["foliage"]
    mid = R["midori"]
    grn = R["green"]

    # 1) Ground shadow + rugged mossy garden boulder gripped by twisted pine roots
    draw_dappled_shadow(c, 31.0, 57.5, 21.0, 4.6, asp[0], asp[1], seed=301)

    # Garden anchor stone at left root base (x=13..24, y=50..58)
    draw_clustered_puff(
        c, 18, 54,
        [(-3, 1, 3.6, 2.8), (2, 1, 3.5, 2.6), (0, -2, 3.4, 2.5)],
        (stn[0], stn[1], stn[2], stn[3], stn[4], mos[4]),
        style="shrub", seed=304,
    )

    # 2) Back-depth dark pine pad behind upper trunk
    back_pine = (fol[0], mid[0], fol[1], mid[2], fol[3], mid[4])
    draw_clustered_puff(
        c, 36, 19,
        [(-4, 0, 5.2, 3.2), (3, 0, 5.0, 3.0), (0, -2, 4.8, 2.8)],
        back_pine, style="pine", seed=310,
    )

    # 3) Sculptural Crooked Akamatsu/Kuromatsu Reddish-Bark Trunk & Horizontal Dragon Boughs
    lower_bark = (dwd[0], wod[1], brk[2], brk[4])
    upper_akamatsu = (dwd[0], brk[1], brk[3], aka[5])

    # Gnarled roots clawing over stone & earth
    draw_gnarled_limb(c, [(26, 51, 3.4), (20, 55, 2.2), (15, 58, 1.3)], lower_bark, seed=321)
    draw_gnarled_limb(c, [(29, 52, 3.4), (28, 58, 2.0), (26, 60, 1.2)], lower_bark, seed=322)
    draw_gnarled_limb(c, [(31, 51, 3.2), (37, 56, 2.1), (43, 59, 1.2)], lower_bark, seed=323)

    # Monumental S-curved trunk: leans strongly left (x=19, y=43), surges diagonally right (x=34, y=28), then rises
    draw_gnarled_limb(
        c,
        [
            (28.5, 52.5, 4.5),
            (22.0, 46.5, 4.0),
            (19.5, 41.0, 3.6),
            (24.5, 35.0, 3.2),
            (32.5, 29.5, 2.8),
        ],
        lower_bark,
        lenticels=dwd[1],
        seed=324,
    )
    draw_gnarled_limb(
        c,
        [(32.5, 29.5, 2.7), (34.0, 21.5, 2.2), (31.5, 13.0, 1.7)],
        upper_akamatsu,
        lenticels=brk[2],
        seed=325,
    )

    # Sweeping horizontal lower-right dragon bough (sashi-eda)
    draw_gnarled_limb(
        c,
        [(31.0, 31.5, 2.3), (39.5, 34.0, 1.9), (47.5, 33.0, 1.5), (53.0, 32.0, 1.2)],
        upper_akamatsu, seed=326,
    )
    # Left lower counter-bough
    draw_gnarled_limb(
        c,
        [(20.0, 40.0, 2.2), (14.5, 34.5, 1.7), (10.5, 32.0, 1.3)],
        upper_akamatsu, seed=327,
    )
    # Upper-left & upper-right boughs
    draw_gnarled_limb(c, [(27.0, 32.5, 1.9), (20.0, 23.0, 1.5), (15.0, 19.0, 1.2)], upper_akamatsu, seed=328)
    draw_gnarled_limb(c, [(33.5, 24.0, 1.8), (42.5, 19.0, 1.4), (48.5, 17.5, 1.1)], upper_akamatsu, seed=329)

    # Plated tortoiseshell bark crevices on lower bend
    for bx, by in ((21, 45), (20, 42), (23, 38), (28, 33), (27, 50)):
        c.px(bx, by, dwd[0])
        c.px(bx + 1, by, aka[4])

    # 4) 6 Sculpted Horizontal Cloud-Like Multi-Lobed Needle Pads (Matsu-ba)
    pine_crown = (fol[0], fol[1], fol[2], fol[3], fol[4], fol[5])
    pine_sun = (fol[0], fol[1], mid[2], fol[3], grn[3], fol[5])
    pine_mid = (fol[0], mid[1], fol[2], mid[3], fol[4], grn[4])

    def add_needle_fans(cx_p: int, cy_p: int, span_x: int) -> None:
        """Crisp radiating 2-3px upward pine-needle spikes along top of each horizontal cloud pad."""
        for ox in range(-span_x + 2, span_x - 1, 3):
            nx = cx_p + ox
            ny = cy_p - 2 + (abs(ox) // 4)
            if c.get_a(nx, ny + 2) == 255:
                c.px(nx, ny, fol[5] if ox <= 2 else fol[4])
                c.px(nx - 1, ny + 1, grn[4] if ox <= 0 else fol[3])
                c.px(nx + 1, ny + 1, fol[3])

    # Pad 1: Apex crown needle cloud (x=19..43, y=4..14)
    draw_clustered_puff(
        c, 31, 9,
        [(-7, 1, 5.2, 3.0), (0, -2, 5.8, 3.2), (7, 1, 5.2, 3.0), (-2, 2, 5.4, 2.6), (3, 2, 5.0, 2.5)],
        pine_sun, style="pine", seed=331,
    )
    add_needle_fans(31, 7, 10)

    # Pad 2: Upper-left needle cloud (x=5..25, y=14..23)
    draw_clustered_puff(
        c, 15, 18,
        [(-6, 1, 4.8, 2.8), (0, -1, 5.2, 3.0), (5, 1, 4.8, 2.8), (-1, 2, 5.0, 2.4)],
        pine_sun, style="pine", seed=332,
    )
    add_needle_fans(15, 16, 8)

    # Pad 3: Upper-right needle cloud (x=39..59, y=12..21)
    draw_clustered_puff(
        c, 49, 17,
        [(-5, 1, 4.8, 2.8), (0, -2, 5.2, 3.0), (5, 1, 4.8, 2.8), (1, 2, 4.8, 2.4)],
        pine_crown, style="pine", seed=333,
    )
    add_needle_fans(49, 15, 8)

    # Pad 4: Lower-left counter-bough needle pad (x=3..20, y=27..35)
    draw_clustered_puff(
        c, 11, 31,
        [(-5, 1, 4.5, 2.7), (0, -1, 4.8, 2.9), (5, 1, 4.4, 2.6)],
        pine_mid, style="pine", seed=334,
    )
    add_needle_fans(11, 29, 7)

    # Pad 5: Center-front accent needle pad (x=22..37, y=21..28)
    # Positioned carefully above the dramatic diagonal reddish trunk bend (y=30..48)!
    draw_clustered_puff(
        c, 29, 25,
        [(-4, 1, 4.2, 2.5), (0, -1, 4.6, 2.7), (4, 1, 4.2, 2.5)],
        pine_sun, style="pine", seed=335,
    )
    add_needle_fans(29, 23, 6)

    # Pad 6: Sweeping lower-right dragon-bough pad (x=40..61, y=27..37)
    draw_clustered_puff(
        c, 50, 32,
        [(-6, 1, 4.8, 2.8), (0, -2, 5.4, 3.0), (6, 1, 4.8, 2.8), (0, 2, 5.2, 2.5)],
        pine_crown, style="pine", seed=336,
    )
    add_needle_fans(50, 30, 9)

    return c


# ---------------------------------------------------------------------------
# 4. se-w03-tre-bamb (3x4 = 48x64, Class B)
# 청록색 모소 대나무숲 군락(다발 잎)
# Dense cluster of jointed emerald bamboo culms topped with airy multi-lobed leaf sprays.
# ---------------------------------------------------------------------------
def make_tre_bamb() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    asp = R["asphalt"]
    mos = R["moss"]
    sol = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]
    lwn = R["lawn"]
    cha = R["cha"]
    yel = R["yellow"]

    # 1) Mossy bamboo grove floor hummock + contact shadow (x=5..42, y=53..62)
    draw_dappled_shadow(c, 24.0, 58.0, 17.5, 4.0, asp[0], asp[1], seed=401)
    draw_clustered_puff(
        c, 24, 56,
        [(-9, 1, 5.5, 2.4), (-2, 0, 6.2, 2.6), (5, 0, 6.0, 2.6), (10, 1, 5.0, 2.3)],
        (mos[0], mos[1], mos[2], mos[3], fol[3], mos[4]),
        style="shrub", seed=402,
    )

    def draw_culm(x_base: float, top_y: int, bot_y: int, lean: float, width: int, is_front: bool) -> None:
        """Draw a jointed cylindrical Moso bamboo stalk with crisp nodal fushi rings."""
        for y in range(top_y, bot_y + 1):
            t = (bot_y - y) / max(1, bot_y - top_y)
            xc = int(round(x_base + lean * (t * t)))
            is_node = (y - bot_y) % 7 == 0 and top_y + 2 < y < bot_y - 1
            is_wax = (y - bot_y) % 7 == -1 or (y - bot_y) % 7 == 6
            if width == 2:
                # Back-tier slender culm
                if is_node:
                    c.px(xc, y, fol[0])
                    c.px(xc + 1, y, fol[0])
                elif is_wax and top_y + 3 < y < bot_y - 1:
                    c.px(xc, y, tel[4])
                    c.px(xc + 1, y, tel[2])
                else:
                    c.px(xc, y, tel[3] if is_front else tel[2])
                    c.px(xc + 1, y, fol[1])
            else:
                # Front-tier thick 3px Moso culm
                if is_node:
                    c.px(xc - 1, y, fol[1])
                    c.px(xc, y, fol[0])
                    c.px(xc + 1, y, fol[0])
                    # Slight nodal bulge on edges
                    if y > top_y + 6:
                        c.px(xc - 2, y, fol[2])
                elif is_wax and top_y + 3 < y < bot_y - 1:
                    c.px(xc - 1, y, fol[6])
                    c.px(xc, y, tel[5])
                    c.px(xc + 1, y, tel[3])
                else:
                    c.px(xc - 1, y, grn[4] if y < 34 else fol[4])
                    c.px(xc, y, tel[3] if y % 2 == 0 else fol[3])
                    c.px(xc + 1, y, fol[1])

    def draw_bamboo_spray(
        ox: int,
        oy: int,
        tier_cols: tuple[RGBA, RGBA, RGBA, RGBA],
        fan_dir: int = 0,
    ) -> None:
        """Draw a multi-blade fan of pointed drooping lanceolate bamboo leaves (5-7 blades)."""
        c_dk, c_mid, c_lit, c_tip = tier_cols
        # Blades specified as (dx_end, dy_end, thickness_bias)
        if fan_dir < 0:
            blades = [(-8, 1, 1), (-7, 4, 1), (-5, 7, 1), (-2, 6, 0), (-6, -2, 1), (2, 4, 0)]
        elif fan_dir > 0:
            blades = [(8, 1, 1), (7, 4, 1), (5, 7, 1), (2, 6, 0), (6, -2, 1), (-2, 4, 0)]
        else:
            blades = [(-7, 3, 1), (-4, 6, 1), (0, 7, 1), (4, 6, 1), (7, 3, 1), (-5, -2, 0), (5, -2, 0)]

        for b_idx, (bx, by, thick) in enumerate(blades):
            steps = max(3, int(math.hypot(bx, by)))
            for s in range(steps + 1):
                u = s / steps
                # Gentle downward bamboo leaf droop curve
                px = int(round(ox + bx * u))
                py = int(round(oy + by * (u * u * 0.45 + u * 0.55)))
                if u < 0.25:
                    col = c_dk
                elif u < 0.72:
                    col = c_lit if (bx <= 0 or b_idx % 2 == 0) else c_mid
                else:
                    col = c_tip if bx <= 1 else c_lit
                c.px(px, py, col)
                if thick and 0.22 <= u <= 0.68:
                    c.px(px, py + 1, c_dk if u > 0.45 else c_mid)

    # 2) Back foliage sprays + 4 Back-row bamboo culms
    back_spray = (fol[0], fol[1], tel[2], fol[3])
    for sx, sy, fdir in ((14, 10, -1), (24, 8, 0), (34, 10, 1), (11, 20, -1), (37, 21, 1)):
        draw_bamboo_spray(sx, sy, back_spray, fdir)

    draw_culm(12.0, 12, 56, -2.5, 2, False)
    draw_culm(20.0, 9, 56, -1.0, 2, False)
    draw_culm(29.0, 10, 56, 1.2, 2, False)
    draw_culm(36.0, 13, 56, 2.8, 2, False)

    # 3) 3 Prominent Front Jointed Emerald Moso Culms
    draw_culm(16.0, 11, 58, -2.0, 3, True)
    draw_culm(24.0, 8, 59, 0.0, 3, True)
    draw_culm(32.0, 11, 58, 2.2, 3, True)

    # 4) Two conical brown/golden Takenoko (young bamboo shoots) sprouting at the base!
    for tx, ty in ((10, 54), (37, 55)):
        # Conical layered shoot husks
        c.vline(tx, ty, ty + 4, cha[4])
        c.vline(tx + 1, ty + 1, ty + 4, cha[2])
        c.px(tx - 1, ty + 3, cha[3])
        c.px(tx - 1, ty + 4, cha[1])
        c.px(tx + 2, ty + 4, sol[1])
        c.px(tx, ty - 1, grn[4])      # fresh green shoot tip
        c.px(tx, ty + 2, yel[4])      # pale golden husk stripe

    # Fallen dry golden bamboo leaves on mossy mound
    for lx, ly in ((18, 59), (19, 59), (28, 60), (29, 59), (14, 58)):
        c.px(lx, ly, yel[3] if lx % 2 == 0 else cha[5])

    # 5) Layered Airy Crown & Mid-Culm Bamboo Leaf Sprays (culms stay clearly visible between tiers!)
    mid_spray = (fol[0], fol[2], grn[3], fol[4])
    sun_spray = (fol[1], grn[3], grn[4], fol[6])
    lwn_spray = (fol[1], lwn[2], lwn[4], grn[5])

    # Upper airy multi-lobed crown (y=2..23)
    draw_clustered_puff(
        c, 23, 10,
        [(-11, 3, 4.8, 3.2), (-4, -2, 5.4, 3.4), (4, -2, 5.2, 3.4), (11, 3, 4.8, 3.2)],
        (fol[0], fol[1], fol[2], grn[3], grn[4], fol[5]),
        style="maple", seed=415,
    )
    for sx, sy, cols_s, fdir in [
        (11, 13, sun_spray, -1),
        (17, 6, sun_spray, -1),
        (24, 4, lwn_spray, 0),
        (31, 6, mid_spray, 1),
        (37, 13, mid_spray, 1),
        (15, 17, lwn_spray, -1),
        (25, 14, sun_spray, 0),
        (33, 17, mid_spray, 1),
        # Mid-height nodal leaf sprays flanking the jointed emerald culms (y=25..41)
        (11, 26, sun_spray, -1),
        (37, 27, mid_spray, 1),
        (21, 25, lwn_spray, -1),
        (28, 31, mid_spray, 1),
        (12, 36, sun_spray, -1),
        (36, 37, mid_spray, 1),
    ]:
        draw_bamboo_spray(sx, sy, cols_s, fdir)

    return c


# ---------------------------------------------------------------------------
# 5. se-w03-tre-cedr (4x4 = 64x64, Class B)
# 신사 경내 시메나와 감긴 신목 삼나무(클러스터)
# Towering ancient sacred Japanese cedar tree wrapped in braided shimenawa straw rope and layered boughs.
# ---------------------------------------------------------------------------
def make_tre_cedr() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    brk = R["brick"]
    mos = R["moss"]
    fol = R["foliage"]
    mid = R["midori"]
    tel = R["teal"]
    yel = R["yellow"]
    cha = R["cha"]
    org = R["orange"]
    whi = R["white"]
    crm = R["cream"]

    # 1) Monumental ground shadow around ancient shrine Shinboku cedar roots
    draw_dappled_shadow(c, 32.0, 57.5, 22.0, 4.8, asp[0], asp[1], seed=501)

    # 2) Back-tier deep sacred forest cedar boughs
    cedar_back = (fol[0], mid[0], fol[1], mid[2], fol[2], mid[3])
    draw_clustered_puff(
        c, 32, 27,
        [(-16, 4, 7.5, 4.8), (16, 4, 7.5, 4.8), (-9, -5, 7.0, 4.5), (9, -5, 7.0, 4.5)],
        cedar_back, style="cedar", seed=505,
    )

    # 3) Massive Fluted Reddish-Brown Ancient Sugi Trunk & Sprawling Buttress Roots
    sugi_bark = (dwd[0], wod[1], brk[2], ced[3])
    sugi_flute = (dwd[0], dwd[2], wod[3], ced[4])

    # Giant fluted buttress roots (x=14..49, y=47..60)
    draw_gnarled_limb(c, [(25, 47, 4.2), (19, 54, 2.8), (14, 58, 1.5)], sugi_bark, seed=511)
    draw_gnarled_limb(c, [(29, 48, 4.4), (26, 56, 2.9), (23, 60, 1.5)], sugi_flute, seed=512)
    draw_gnarled_limb(c, [(33, 48, 4.4), (34, 56, 2.8), (35, 60, 1.5)], sugi_bark, seed=513)
    draw_gnarled_limb(c, [(38, 47, 4.2), (44, 54, 2.8), (49, 58, 1.5)], sugi_bark, seed=514)

    # Massive vertical fibrous trunk column rising all the way up into the bough gaps (x=23..40, y=13..53)
    for y in range(14, 54):
        t = (y - 14) / 40.0
        half_w = int(round(3.6 + t * 5.2))
        xl = 32 - half_w
        xr = 31 + half_w
        for x in range(xl, xr + 1):
            rel = (x - xl) / max(1, xr - xl)
            # Vertical fibrous cedar bark strips
            strip = (x * 3 + (y // 6)) % 5
            if x == xl or x == xr:
                col = dwd[0]
            elif rel < 0.24:
                col = ced[4] if strip != 0 else brk[3]
            elif rel < 0.52:
                col = wod[3] if strip in (1, 3) else (brk[2] if strip == 2 else ced[2])
            elif rel < 0.78:
                col = wod[2] if strip % 2 == 0 else dwd[2]
            else:
                col = dwd[1] if strip != 0 else dwd[0]
            c.px(x, y, col)

    # Heavy horizontal cedar limbs extending left & right into canopy gaps
    draw_gnarled_limb(c, [(25, 29, 2.4), (15, 31, 1.8), (8, 33, 1.3)], sugi_bark, seed=515)
    draw_gnarled_limb(c, [(38, 29, 2.4), (48, 31, 1.8), (55, 33, 1.3)], sugi_bark, seed=516)
    draw_gnarled_limb(c, [(27, 20, 2.0), (18, 22, 1.5)], sugi_bark, seed=517)
    draw_gnarled_limb(c, [(36, 20, 2.0), (45, 22, 1.5)], sugi_bark, seed=518)

    # Velvet shrine moss on root buttresses
    for mx, my, mc in (
        (19, 55, mos[3]), (20, 56, mos[2]), (25, 57, mos[4]), (26, 58, mos[2]),
        (33, 57, mos[3]), (34, 58, mos[2]), (42, 55, mos[2]), (43, 56, mos[1]),
        (24, 50, mos[3]), (38, 51, mos[2]),
    ):
        c.px(mx, my, mc)

    # 4) Sacred Braided Shimenawa Straw Rope & 4 White Zigzag Shide Paper Streamers (y=40..50)
    # Dark shadow directly under rope & streamers
    c.hline(23, 40, 44, dwd[0])
    # Thick twisted golden straw shimenawa (x=22..41, y=40..43)
    for x in range(22, 42):
        twist = (x - 22) % 4
        is_left = x < 34
        c.px(x, 40, dwd[0] if twist == 0 else (yel[4] if is_left else cha[6]))
        c.px(x, 41, yel[5] if (twist in (1, 2) and is_left) else (cha[7] if twist in (1, 2) else cha[5]))
        c.px(x, 42, cha[6] if twist in (2, 3) else org[3])
        c.px(x, 43, cha[3] if twist != 0 else dwd[0])
    # Thick knotted shimenawa end-tuft on left (x=21..23, y=41..45)
    c.rect(21, 41, 22, 44, cha[6])
    c.px(21, 41, yel[5])
    c.px(21, 45, cha[4])

    # 4 Crisp White Zigzag Paper Shide Streamers hanging at x=24, 29, 34, 38
    for sx in (24, 29, 34, 38):
        hi_w = whi[6] if sx < 35 else crm[6]
        sh_w = crm[4] if sx < 35 else crm[3]
        # Zigzag lightning folds (y=44..49)
        c.px(sx, 44, hi_w)
        c.px(sx + 1, 44, sh_w)
        c.px(sx + 1, 45, hi_w)
        c.px(sx + 2, 45, dwd[0])
        c.px(sx, 46, hi_w)
        c.px(sx + 1, 46, sh_w)
        c.px(sx - 1, 46, dwd[0])
        c.px(sx + 1, 47, hi_w)
        c.px(sx + 2, 47, sh_w)
        c.px(sx, 48, hi_w)
        c.px(sx + 1, 48, sh_w)
        c.px(sx, 49, sh_w)

    # 5) 4 Pyramidal Tiers of Feathery Multi-Lobed Sacred Cedar Boughs (with trunk/branch windows!)
    cedar_sun = (fol[0], mid[1], fol[2], mid[3], fol[4], mid[5])
    cedar_mid = (fol[0], fol[1], mid[2], fol[3], mid[4], fol[4])
    cedar_deep = (fol[0], mid[0], fol[1], mid[2], tel[3], mid[4])

    # Lower broad sweeping bough tier (y=26..38) — split into left, center-left, center-right, right lobes
    # with visible dark reddish trunk clefts at (29..33, 28..33)!
    draw_clustered_puff(
        c, 14, 32,
        [(-7, 2, 5.2, 3.8), (-1, -2, 5.8, 4.0), (5, 1, 5.4, 3.8), (1, 3, 5.0, 3.4)],
        cedar_sun, style="cedar", seed=521,
    )
    draw_clustered_puff(
        c, 50, 32,
        [(7, 2, 5.2, 3.8), (1, -2, 5.8, 4.0), (-5, 1, 5.4, 3.8), (-1, 3, 5.0, 3.4)],
        cedar_deep, style="cedar", seed=522,
    )
    draw_clustered_puff(
        c, 26, 33,
        [(-3, 0, 4.4, 3.2), (2, 1, 4.0, 3.0)],
        cedar_mid, style="cedar", seed=523,
    )
    draw_clustered_puff(
        c, 38, 33,
        [(-2, 1, 4.0, 3.0), (3, 0, 4.4, 3.2)],
        cedar_deep, style="cedar", seed=524,
    )

    # Mid-lower pyramidal bough tier (y=18..29, x=9..55) — gap around (31..35, 22..26) shows trunk!
    draw_clustered_puff(
        c, 20, 23,
        [(-7, 2, 5.2, 3.6), (-1, -2, 5.6, 3.8), (5, 1, 5.0, 3.5)],
        cedar_sun, style="cedar", seed=525,
    )
    draw_clustered_puff(
        c, 44, 23,
        [(6, 2, 5.2, 3.6), (1, -2, 5.6, 3.8), (-5, 1, 5.0, 3.5)],
        cedar_mid, style="cedar", seed=526,
    )

    # Upper-middle pyramidal tier (y=10..21, x=15..49)
    draw_clustered_puff(
        c, 32, 15,
        [(-10, 2, 5.4, 3.6), (-3, -2, 5.6, 3.8), (4, -1, 5.4, 3.6), (10, 2, 5.2, 3.5)],
        cedar_sun, style="cedar", seed=527,
    )

    # Towering sacred spire crown (y=1..12, x=22..42)
    draw_clustered_puff(
        c, 32, 7,
        [(-5, 2, 4.6, 3.4), (5, 2, 4.6, 3.4), (0, -3, 4.4, 3.8), (0, 1, 4.8, 3.2)],
        cedar_sun, style="cedar", seed=528,
    )
    # Pointed cedar spire tip at (31..32, 1..3)
    c.px(32, 1, fol[4])
    c.px(31, 2, mid[5])
    c.px(32, 2, fol[3])

    return c


# ---------------------------------------------------------------------------
# 6. se-w03-tre-wist (4x3 = 64x48, Class B)
# 보랏빛 등나무 꽃(후지) 늘어뜨린 나무 파고라
# Timber garden trellis draped with cascading clusters of luminous lavender wisteria blooms.
# ---------------------------------------------------------------------------
def make_tre_wist() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stn = R["stone"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    nav = R["navy"]
    pnk = R["pink"]
    lan = R["lane"]
    cwh = R["coolwhite"]
    whi = R["white"]

    # 1) Dappled pergola shadow + 4 mossy granite post plinths
    draw_dappled_shadow(c, 32.0, 42.5, 24.0, 3.2, asp[0], asp[1], seed=601)

    # Rear plinths: left (13..16, 36..38), right (47..50, 36..38)
    for px0 in (13, 47):
        c.rect(px0, 36, px0 + 3, 38, stn[1])
        c.hline(px0, px0 + 2, 36, stn[4])
        c.px(px0 + 1, 37, mos[2])

    # Rear vertical cedar posts (y=12..36)
    for px0 in (14, 48):
        c.vline(px0, 12, 36, wod[3])
        c.vline(px0 + 1, 12, 36, dwd[2])

    # 2) Rear Hanging Wisteria Racemes (darker violet-indigo depth behind front curtain)
    def draw_wisteria_raceme(rx: int, ry_top: int, length: int, is_front: bool, seed_r: int) -> None:
        """Draw a tapered pendulous grape-like cluster of lavender-violet Fuji wisteria blooms."""
        for dy in range(length):
            t = dy / max(1, length - 1)
            # Tapered width: broad 5px near top, narrowing to 3px, ending in 1-2px bud tip
            if t < 0.35:
                hw = 2
            elif t < 0.78:
                hw = 1
            else:
                hw = 0
            sway = 1 if (dy > length * 0.6 and seed_r % 2 == 0) else 0
            cx_r = rx + sway
            y = ry_top + dy
            for ox in range(-hw, hw + 1):
                x = cx_r + ox
                h = _hash2(x, y, seed_r)
                if not is_front:
                    # Shaded rear racemes under arbor
                    if ox == hw or dy == 0:
                        col = nav[1]
                    elif ox == -hw and h > 90:
                        col = nav[4] if dy % 2 == 0 else pnk[3]
                    else:
                        col = nav[2] if h > 110 else pnk[1]
                else:
                    # Luminous front cascading lavender-violet & rosy-lilac blossoms
                    if ox == hw and hw >= 1:
                        col = nav[2] if t < 0.6 else nav[3]
                    elif dy <= 1:
                        col = nav[2] if ox >= 0 else nav[4]
                    elif t >= 0.84:
                        # Pale silvery-lavender delicate bud tip!
                        col = whi[6] if ox <= 0 else cwh[4]
                    elif ox < 0:
                        col = cwh[5] if (dy % 3 == 1 and h > 85) else (pnk[5] if dy % 2 == 0 else nav[5])
                    elif ox == 0:
                        col = pnk[4] if h > 125 else (nav[5] if dy % 2 == 1 else lan[5])
                    else:
                        col = nav[4] if h > 110 else pnk[3]
                c.px(x, y, col)

    rear_racemes = [
        (18, 15, 15), (23, 14, 18), (28, 15, 16), (33, 14, 19),
        (38, 15, 15), (43, 14, 17), (46, 15, 13),
    ]
    for idx, (rx, ryt, rlen) in enumerate(rear_racemes):
        draw_wisteria_raceme(rx, ryt, rlen, False, 610 + idx)

    # 3) 3/4 Top Timber Pergola Lattice Frame (Fuji-dana, x=3..60, y=6..19)
    # Rear cross-beam (x=10..53, y=7..8)
    c.hline(10, 53, 7, ced[4])
    c.hline(10, 53, 8, dwd[2])
    # Mid cross-purlin (x=7..56, y=12..13)
    c.hline(7, 56, 12, ced[3])
    c.hline(7, 56, 13, dwd[2])

    # 8 Perspective longitudinal rafters running from rear (y=6) forward-outward to front overhang (y=19)
    rafters = [
        (11, 5), (17, 13), (23, 21), (29, 28),
        (34, 35), (40, 42), (46, 50), (52, 58),
    ]
    for rx_back, rx_front in rafters:
        c.line(rx_back, 6, rx_front, 19, ced[4])
        c.line(rx_back + 1, 6, rx_front + 1, 19, dwd[1])
        # Projecting front rafter end-cap (kibana)
        c.px(rx_front, 19, ced[5])
        c.px(rx_front, 20, wod[2])

    # Heavy front main tie-beam (x=4..59, y=16..18)
    c.hline(4, 59, 16, ced[5])
    c.hline(4, 59, 17, wod[3])
    c.hline(4, 59, 18, dwd[1])

    # 4) Front Timber Corner Posts, Mossy Plinths & Coiled Gnarled Wisteria Vine Trunk
    for px0 in (7, 54):
        # Mossy granite plinth (y=41..44)
        c.rect(px0 - 1, 41, px0 + 3, 44, stn[1])
        c.hline(px0 - 1, px0 + 2, 41, stn[4])
        c.px(px0, 42, mos[3])
        c.px(px0 + 1, 43, mos[2])
        # Stout 3px front cedar post (y=18..41)
        c.vline(px0, 18, 41, ced[4] if px0 == 7 else wod[4])
        c.vline(px0 + 1, 18, 41, wod[3])
        c.vline(px0 + 2, 18, 41, dwd[1])

    # Thick twisting wisteria vine trunk coiling up front-left post & spreading across top lattice!
    vine_bark = (dwd[0], dwd[2], wod[3], ced[4])
    draw_gnarled_limb(
        c,
        [(11.5, 43.0, 2.0), (6.5, 36.0, 1.8), (10.5, 29.0, 1.7), (7.0, 22.0, 1.6), (12.0, 15.0, 1.5)],
        vine_bark, seed=625,
    )
    draw_gnarled_limb(c, [(12.0, 14.0, 1.4), (24.0, 11.0, 1.2), (38.0, 12.0, 1.1)], vine_bark, seed=626)

    # 5) Multi-Lobed Green Wisteria Foliage Clusters on Top Lattice (leaving rafter tips visible!)
    wist_leaf = (fol[0], fol[1], mid[2], grn[3], grn[4], fol[5])
    for lcx, lcy, lseed in ((16, 11, 631), (27, 9, 632), (38, 10, 633), (47, 12, 634), (23, 15, 635), (35, 15, 636)):
        draw_clustered_puff(
            c, lcx, lcy,
            [(-4, 1, 4.0, 2.5), (0, -1, 4.4, 2.6), (4, 1, 3.8, 2.4)],
            wist_leaf, style="leaf", seed=lseed,
        )

    # 6) Luminous Front Curtain of Cascading Lavender-Violet Wisteria Racemes (y=15..38)
    front_racemes = [
        (12, 17, 16), (16, 16, 21), (20, 17, 18), (25, 16, 23),
        (29, 17, 17), (32, 16, 22), (36, 17, 19), (41, 16, 21),
        (45, 17, 17), (49, 16, 19), (52, 17, 14),
    ]
    for idx, (rx, ryt, rlen) in enumerate(front_racemes):
        draw_wisteria_raceme(rx, ryt, rlen, True, 640 + idx)

    # Fallen lavender petals around left vine base
    for fx, fy, fc in ((12, 44, pnk[4]), (15, 45, nav[5]), (22, 44, cwh[5]), (39, 44, pnk[4])):
        c.px(fx, fy, fc)

    return c


# ---------------------------------------------------------------------------
# 7. se-w03-tre-came (3x2 = 48x32, Class B)
# 붉은 동백꽃 핀 상록 동백나무 관목 군락
# Glossy dark-green camellia shrub dotted with bright crimson winter blossoms.
# ---------------------------------------------------------------------------
def make_tre_came() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    org = R["orange"]

    # 1) Ground contact shadow & short woody camellia stems peeking beneath shrub
    draw_dappled_shadow(c, 24.0, 27.5, 19.5, 3.2, asp[0], asp[1], seed=701)

    stem_bark = (dwd[0], dwd[1], wod[2], wod[4])
    draw_gnarled_limb(c, [(17, 27, 1.8), (15, 21, 1.4), (11, 16, 1.1)], stem_bark, seed=705)
    draw_gnarled_limb(c, [(25, 27, 1.9), (26, 19, 1.5), (24, 13, 1.1)], stem_bark, seed=706)
    draw_gnarled_limb(c, [(33, 27, 1.7), (36, 21, 1.3)], stem_bark, seed=707)

    for mx, my in ((15, 28), (16, 28), (24, 28), (32, 28)):
        c.px(mx, my, mos[2])

    # 2) Glossy Dark-Evergreen Multi-Lobed Camellia Shrub Clusters (with branch cleft at x=25..27!)
    came_deep = (fol[0], tel[0], fol[1], fol[2], fol[3], fol[4])
    came_gloss = (fol[0], fol[1], fol[2], grn[2], fol[4], fol[6])
    came_mid = (fol[0], fol[1], tel[2], fol[3], grn[3], fol[5])

    # Back-center dark evergreen lobe
    draw_clustered_puff(
        c, 24, 13,
        [(-5, 0, 5.0, 4.0), (4, 1, 5.0, 4.0)],
        came_deep, style="shrub", seed=710,
    )
    # Main taller left-center evergreen mound (x=3..26, y=3..26)
    draw_clustered_puff(
        c, 15, 15,
        [
            (-7, 4, 5.2, 4.4),
            (2, 5, 5.4, 4.2),
            (-6, -3, 5.4, 4.4),
            (2, -5, 5.6, 4.5),
            (-1, 0, 5.0, 4.2),
        ],
        came_gloss,
        style="shrub",
        seed=711,
    )
    # Secondary right evergreen mound (x=26..44, y=7..26), leaving natural cleft around (25..27, 15..20)
    draw_clustered_puff(
        c, 35, 17,
        [
            (-4, 3, 4.8, 4.0),
            (4, 3, 5.0, 4.0),
            (-3, -4, 5.0, 4.2),
            (4, -3, 4.8, 4.0),
        ],
        came_mid,
        style="shrub",
        seed=712,
        carve_gaps=[(26, 18, 1.3, 1.8)],
    )
    # Re-expose dark twig inside the shrub cleft
    c.vline(26, 17, 20, dwd[1])
    c.px(25, 18, wod[3])

    # Extra waxy glossy broad-leaf specular pairs on upper-left evergreen faces
    for gx, gy in ((9, 10), (16, 7), (12, 16), (31, 11), (37, 13)):
        c.px(gx, gy, fol[6])
        c.px(gx + 1, gy, fol[4])

    # 3) Bright Crimson Winter Yabu-Tsubaki Blossoms (5-petal cups + golden stamen centers)
    def draw_camellia_bloom(bx: int, by: int, size: str = "full") -> None:
        if size == "bud":
            c.px(bx, by, red[4])
            c.px(bx + 1, by, red[2])
            c.px(bx, by + 1, mpl[1])
            return
        # Dark calyx rim + plump rounded crimson petals
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                if dx == 0 and dy == 0:
                    col = yel[5]  # bright golden stamen crown
                elif (dx == -1 and dy == 0) or (dx == 0 and dy == -1):
                    col = org[4] if size == "full" else red[4]
                elif dx + dy <= -1:
                    col = red[4] if (dx + dy) < -1 else red[3]
                elif dx + dy >= 2:
                    col = mpl[1]
                else:
                    col = red[2] if dx > 0 else red[3]
                c.px(bx + dx, by + dy, col)
        if size == "small":
            c.px(bx, by, yel[5])

    blooms = [
        (11, 13, "full"),
        (18, 10, "full"),
        (15, 20, "full"),
        (7, 19, "small"),
        (22, 16, "small"),
        (32, 14, "full"),
        (39, 17, "full"),
        (34, 22, "small"),
        (21, 9, "bud"),
        (29, 19, "bud"),
        (41, 12, "bud"),
    ]
    for bx, by, bsz in blooms:
        draw_camellia_bloom(bx, by, bsz)

    # Iconic fallen whole winter camellia flower resting intact on mossy ground!
    c.rect(9, 27, 11, 28, red[2])
    c.px(9, 27, red[4])
    c.px(10, 27, yel[5])
    c.rect(38, 28, 39, 29, red[3])
    c.px(38, 28, yel[4])

    return c


# ---------------------------------------------------------------------------
# 8. se-w03-tre-hydr (3x2 = 48x32, Class B)
# 비 온 뒤 파랑·보라 수국(아지사이) 꽃덤불
# Lush garden bush bursting with spherical clustered sky-blue and violet hydrangea blooms.
# ---------------------------------------------------------------------------
def make_tre_hydr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    asp = R["asphalt"]
    stn = R["stone"]
    mos = R["moss"]
    dwd = R["darkwood"]
    wod = R["wood"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mid = R["midori"]
    blu = R["blue"]
    gls = R["glass"]
    nav = R["navy"]
    pnk = R["pink"]
    cwh = R["coolwhite"]

    # 1) Ground contact shadow & damp mossy garden stones at lower corners
    draw_dappled_shadow(c, 24.0, 27.5, 20.0, 3.2, asp[0], asp[1], seed=801)

    for sx0, sy0 in ((5, 25), (38, 25)):
        c.rect(sx0, sy0, sx0 + 4, sy0 + 3, stn[1])
        c.hline(sx0, sx0 + 3, sy0, mos[3])
        c.px(sx0 + 1, sy0 + 1, stn[3])

    # Woody stems peeking at bottom clefts
    c.vline(19, 24, 27, dwd[1])
    c.vline(20, 24, 27, wod[3])
    c.vline(29, 24, 27, dwd[1])

    # 2) Lush Multi-Lobed Broad Serrated Hydrangea Leaf Bush (x=2..45, y=4..27)
    hydr_leaf = (fol[0], grn[0], grn[1], grn[2], lwn[4], grn[4])
    hydr_deep = (fol[0], fol[1], grn[1], fol[2], grn[3], mid[5])

    draw_clustered_puff(
        c, 15, 16,
        [(-8, 3, 5.2, 4.2), (-1, 4, 5.4, 4.2), (-6, -4, 5.4, 4.2), (2, -5, 5.5, 4.4)],
        hydr_leaf, style="maple", seed=811,
    )
    draw_clustered_puff(
        c, 32, 16,
        [(-3, 4, 5.4, 4.2), (6, 3, 5.2, 4.2), (-3, -5, 5.4, 4.4), (5, -4, 5.2, 4.2)],
        hydr_deep, style="maple", seed=812,
    )

    # 3) 9 Bumpy Multi-Floret Spherical Sky-Blue & Violet Hydrangea Panicles (Ajisai)
    def draw_hydrangea_globe(hx: int, hy: int, rx: float, ry: float, tone: str, seed_h: int) -> None:
        """Draw a bumpy cluster of tiny 4-petal cross florets (sky-blue, azure-cyan, or violet-lilac)."""
        if tone == "sky":
            cols_h = (blu[0], blu[1], blu[2], blu[4], blu[5], cwh[5])
        elif tone == "azure":
            cols_h = (gls[1], blu[2], gls[4], blu[4], gls[6], cwh[5])
        else:
            # Rain-kissed violet-periwinkle & lilac ajisai
            cols_h = (nav[0], nav[1], nav[3], pnk[3], nav[5], pnk[5])

        c_o, c_d, c_s, c_m, c_l, c_hi = cols_h
        # Base bumpy hydrangea dome made of 4 tight overlapping mini-lobes
        draw_clustered_puff(
            c, hx, hy,
            [(-1, 0, rx * 0.72, ry * 0.75), (2, 0, rx * 0.70, ry * 0.72), (0, -1, rx * 0.75, ry * 0.72)],
            cols_h, style="sakura", seed=seed_h,
        )
        # Crisp 4-petal cross florets stamped inside the panicle so it reads as tiny hydrangea sepals!
        for fy in range(hy - int(ry) + 1, hy + int(ry), 2):
            for fx in range(hx - int(rx) + 1, hx + int(rx), 2):
                if math.hypot((fx - hx) / rx, (fy - hy) / ry) <= 0.78:
                    lit = (fx <= hx and fy <= hy)
                    c.px(fx, fy, c_s if lit else c_d)  # tiny floret eye
                    if lit:
                        c.px(fx - 1, fy, c_hi)
                        c.px(fx, fy - 1, c_l)
                    else:
                        c.px(fx + 1, fy, c_m)
                        c.px(fx, fy + 1, c_s)

    panicles = [
        (11, 13, 4.4, 3.8, "sky", 821),
        (21, 9, 4.6, 3.8, "violet", 822),
        (31, 10, 4.5, 3.8, "azure", 823),
        (40, 14, 4.3, 3.6, "violet", 824),
        (7, 21, 3.8, 3.3, "violet", 825),
        (17, 20, 4.5, 3.8, "azure", 826),
        (27, 18, 4.4, 3.7, "sky", 827),
        (36, 21, 4.2, 3.5, "sky", 828),
        (24, 24, 3.5, 2.8, "violet", 829),
    ]
    for hx, hy, rx, ry, tone, sh in panicles:
        # Frame bottom-right of each flower head with dark green leaf pocket so heads pop separately!
        c.px(hx, hy + int(ry) + 1, fol[0])
        draw_hydrangea_globe(hx, hy, rx, ry, tone, sh)

    return c


# ---------------------------------------------------------------------------
# 9. se-w03-tre-moss (2x2 = 32x32, Class B)
# 이끼 낀 고목 그루터기·고사리·야생 버섯
# Weathered mossy forest stump surrounded by delicate ferns and tiny forest toadstools.
# ---------------------------------------------------------------------------
def make_tre_moss() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    cha = R["cha"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    red = R["red"]
    org = R["orange"]
    crm = R["cream"]
    whi = R["white"]

    # 1) Forest floor contact shadow (x=3..28, y=25..30)
    draw_dappled_shadow(c, 16.0, 27.0, 12.0, 2.8, asp[0], asp[1], seed=901)

    # 2) Rear-Left Unfurling Delicate Forest Fern Fronds (behind stump left shoulder)
    def draw_fern_frond(ox: int, oy: int, dx: int, dy: int, bright: bool) -> None:
        steps = max(4, int(math.hypot(dx, dy)))
        for s in range(steps + 1):
            t = s / steps
            fx = int(round(ox + dx * t))
            fy = int(round(oy + dy * t + 1.4 * (t * t)))
            spine_c = grn[4] if bright else fol[3]
            pinna_c = lwn[5] if (bright and t > 0.35) else (grn[3] if bright else fol[2])
            c.px(fx, fy, spine_c)
            if 1 <= s <= steps - 1 and s % 2 == 1:
                if abs(dx) >= abs(dy):
                    c.px(fx, fy - 1, pinna_c)
                    c.px(fx, fy + 1, fol[1])
                else:
                    c.px(fx - 1, fy, pinna_c)
                    c.px(fx + 1, fy, fol[1])

    draw_fern_frond(9, 17, -7, -5, True)
    draw_fern_frond(8, 19, -7, -1, True)
    draw_fern_frond(9, 21, -6, 3, False)

    # 3) Weathered Ancient Stump Body, Furrowed Bark & Sprawling Roots (x=5..26, y=7..28)
    bark_cols = (dwd[0], dwd[1], wod[2], wod[4])
    # Four sprawling root claws
    draw_gnarled_limb(c, [(11, 20, 2.6), (7, 25, 1.8), (4, 27, 1.1)], bark_cols, seed=911)
    draw_gnarled_limb(c, [(14, 21, 2.5), (13, 27, 1.6), (12, 29, 1.0)], bark_cols, seed=912)
    draw_gnarled_limb(c, [(18, 21, 2.5), (19, 27, 1.6), (20, 29, 1.0)], bark_cols, seed=913)
    draw_gnarled_limb(c, [(21, 20, 2.6), (25, 24, 1.8), (27, 26, 1.1)], bark_cols, seed=914)

    # Furrowed vertical stump cylinder (x=8..23, y=10..24)
    for y in range(10, 25):
        flare = max(0, (y - 17) // 3)
        xl = 8 - flare
        xr = 23 + flare
        for x in range(xl, xr + 1):
            furrow = (x * 2 + (y // 5)) % 4
            if x == xl or x == xr:
                col = dwd[0]
            elif x < 13:
                col = wod[4] if furrow != 0 else dwd[2]
            elif x < 19:
                col = wod[2] if furrow % 2 == 0 else dwd[2]
            else:
                col = dwd[1] if furrow != 1 else dwd[0]
            c.px(x, y, col)

    # 3/4 Top Cut Heartwood Cross-Section with Concentric Annual Rings & Split Notch (x=8..23, y=7..14)
    for y in range(7, 15):
        for x in range(8, 24):
            ux = (x - 15.5) / 7.6
            uy = (y - 10.6) / 3.9
            ang = math.atan2(uy, ux)
            wob = 1.0 + 0.08 * math.sin(4.0 * ang + 1.2)
            r = math.hypot(ux, uy) / wob
            # Carved age split V-notch on right rim (x>=20, y=10..11)
            if x >= 21 and 10 <= y <= 11:
                if x == 21:
                    c.px(x, y, dwd[0])
                continue
            if r <= 1.0:
                if r >= 0.86:
                    # Bark rim around cut top
                    c.px(x, y, wod[3] if (x + y) < 25 else dwd[1])
                elif r <= 0.18:
                    # Dark heartwood pith
                    c.px(x, y, dwd[2])
                else:
                    # Concentric tree growth rings
                    ring = int(r * 6.5) % 2
                    lit = (x <= 16 and y <= 11)
                    if ring == 0:
                        c.px(x, y, ced[5] if lit else fwd[4])
                    else:
                        c.px(x, y, cha[5] if lit else fwd[2])
    # Radial heartwood age crack from center toward right split notch
    c.hline(16, 20, 11, dwd[2])

    # 4) Velvet Green Forest Moss Blankets draping over upper-left rim & creeping up roots
    moss_cols = (fol[0], mos[1], mos[2], grn[2], mos[4], lwn[5])
    draw_clustered_puff(
        c, 11, 8,
        [(-2, 1, 2.6, 1.8), (1, -1, 2.8, 1.8)],
        moss_cols, style="shrub", seed=920,
    )
    draw_clustered_puff(
        c, 15, 22,
        [(-3, 1, 2.8, 2.0), (1, 0, 2.6, 1.8)],
        moss_cols, style="shrub", seed=921,
    )
    for mx, my, mc in (
        (9, 15, mos[3]), (10, 16, mos[4]), (9, 17, grn[3]),
        (19, 14, mos[3]), (20, 15, mos[2]), (22, 22, mos[3]), (23, 23, mos[2]),
    ):
        c.px(mx, my, mc)

    # 5) Front-Right Delicate Fern Fronds + Shelf Bracket Fungi & Tiny Forest Toadstools!
    draw_fern_frond(22, 22, 7, -4, True)
    draw_fern_frond(23, 24, 7, 0, True)
    draw_fern_frond(21, 25, 6, 3, False)

    # Bracket shelf fungi (sarunokoshikake) jutting from right bark flank (x=22..25, y=15..18)
    c.hline(22, 24, 15, org[5])
    c.hline(22, 25, 16, org[3])
    c.hline(23, 25, 17, crm[5])
    c.hline(21, 23, 18, org[4])
    c.px(22, 19, crm[4])

    # Tiny spotted red/amber forest toadstools nestled at mossy front-left root pocket (x=6..11, y=22..28)
    # Taller red toadstool at x=7..10, y=22..27
    c.vline(8, 25, 27, whi[6])
    c.vline(9, 25, 27, crm[4])
    c.hline(7, 10, 23, red[3])
    c.hline(6, 11, 24, red[2])
    c.px(8, 22, red[4])
    c.px(9, 22, red[3])
    c.px(7, 23, whi[6])   # tiny white toadstool cap spot
    c.px(10, 24, crm[6])  # tiny cap spot

    # Baby companion amber toadstool at x=5..6, y=26..28
    c.px(5, 28, crm[5])
    c.px(5, 26, org[5])
    c.px(6, 26, org[3])
    c.px(5, 27, org[4])
    c.px(6, 27, red[2])

    # Tiny right root mushroom at x=19..21, y=25..28
    c.px(20, 27, whi[5])
    c.px(20, 28, crm[4])
    c.hline(19, 21, 26, org[4])
    c.px(20, 25, org[5])

    return c


# ---------------------------------------------------------------------------
# 10. se-w03-tre-petl (3x2 = 48x32, Class C, decal: true)
# 바닥에 흩날린 분홍 벚꽃잎·단풍잎(바닥)
# Walkable pale stone-and-earth patch scattered with drifting pink sakura petals.
# ---------------------------------------------------------------------------
def make_tre_petl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ear = R["earth"]
    sol = R["soil"]
    stn = R["stone"]
    flg = R["flagstone"]
    kin = R["kinari"]
    mos = R["moss"]
    pnk = R["pink"]
    red = R["red"]
    whi = R["white"]
    mpl = R["maple"]
    org = R["orange"]

    # 1) Organic irregular walkable earth-and-moss garden patch (no rectangular box border!)
    earth_patches = [
        (13, 12, 9.5, 6.2),
        (25, 19, 11.0, 6.8),
        (36, 12, 8.8, 5.8),
        (22, 13, 8.0, 5.2),
    ]
    for y in range(2, 30):
        for x in range(2, 46):
            best = 99.0
            for ecx, ecy, erx, ery in earth_patches:
                ux = (x - ecx) / erx
                uy = (y - ecy) / ery
                ang = math.atan2(uy, ux)
                wob = 1.0 + 0.12 * math.sin(5.0 * ang + ecx * 0.3) + 0.08 * math.cos(7.0 * ang)
                d = math.hypot(ux, uy) / wob
                if d < best:
                    best = d
            if best <= 1.0:
                h = _hash2(x // 2, y // 2, 1001)
                hf = _hash2(x, y, 1002)
                if best > 0.88:
                    # Feathered natural earthy/mossy rim
                    if hf > 95:
                        c.px(x, y, mos[2] if h > 150 else ear[1])
                else:
                    if h > 195:
                        col = mos[3] if hf > 120 else mos[2]
                    elif h > 130:
                        col = ear[3] if hf > 100 else ear[2]
                    elif h > 65:
                        col = ear[2] if hf > 90 else sol[3]
                    else:
                        col = ear[1]
                    c.px(x, y, col)

    # 2) Three Flat Pale-Granite Walkable Garden Stepping Stones (Tobi-ishi)
    stones = [
        (12.5, 11.5, 5.8, 3.8, 1011),
        (25.0, 19.5, 6.6, 4.1, 1012),
        (36.5, 11.0, 5.2, 3.5, 1013),
    ]
    for scx, scy, srx, sry, sseed in stones:
        for y in range(int(scy - sry - 2), int(scy + sry + 3)):
            for x in range(int(scx - srx - 2), int(scx + srx + 3)):
                ux = (x - scx) / srx
                uy = (y - scy) / sry
                ang = math.atan2(uy, ux)
                wob = 1.0 + 0.10 * math.sin(4.0 * ang + sseed) + 0.06 * math.cos(6.0 * ang)
                r = math.hypot(ux, uy) / wob
                if r <= 1.0:
                    h = _hash2(x, y, sseed)
                    if r >= 0.84:
                        # Calm recessed flat stone bevel in soil/moss
                        col = flg[2] if uy > 0.1 else stn[4]
                    elif ux + uy < -0.35:
                        col = kin[4] if h > 90 else stn[5]
                    elif ux + uy > 0.45:
                        col = stn[3] if h > 85 else flg[3]
                    else:
                        col = stn[4] if h > 80 else kin[3]
                    c.px(x, y, col)

    # 3) Wind-Swept Drift of Pink Sakura Petals & Small Fallen Autumn Momiji Leaves
    # 2-pixel notched sakura petals scattered across stones, earth crevices, and transparent outer fringe
    sakura_petals = [
        (4, 7, whi[6], pnk[4]),
        (8, 9, pnk[5], pnk[3]),
        (11, 13, whi[6], pnk[4]),
        (15, 10, pnk[5], red[5]),
        (17, 16, pnk[4], pnk[3]),
        (10, 19, pnk[5], pnk[4]),
        (14, 24, whi[5], pnk[4]),
        (20, 12, pnk[5], pnk[3]),
        (22, 18, whi[6], pnk[5]),
        (26, 16, pnk[4], red[4]),
        (24, 22, pnk[5], pnk[3]),
        (29, 20, whi[6], pnk[4]),
        (28, 25, pnk[4], pnk[2]),
        (33, 14, pnk[5], pnk[4]),
        (36, 9, whi[6], pnk[4]),
        (39, 12, pnk[5], pnk[3]),
        (42, 16, pnk[4], pnk[3]),
        (35, 22, pnk[5], red[5]),
        (41, 23, whi[5], pnk[4]),
        (44, 19, pnk[4], pnk[3]),
    ]
    for px, py, c1, c2 in sakura_petals:
        c.px(px, py, c1)
        c.px(px + 1, py, c2)

    # Single tiny drifting petals for delicate scale variety
    for sx, sy, sc in (
        (6, 14, pnk[5]), (19, 8, pnk[4]), (31, 9, pnk[5]),
        (16, 21, whi[6]), (32, 18, pnk[4]), (38, 26, pnk[5]), (5, 22, pnk[4]),
    ):
        c.px(sx, sy, sc)

    # 6 Small fallen crimson & amber-orange autumn momiji leaves caught beside the stepping stones
    maple_leaves = [
        (16, 13, mpl[4], mpl[3], org[4]),
        (19, 22, mpl[3], mpl[2], mpl[5]),
        (30, 16, org[4], mpl[4], org[5]),
        (34, 12, mpl[4], mpl[2], mpl[5]),
        (26, 10, mpl[3], red[2], org[4]),
        (39, 20, mpl[4], mpl[3], org[3]),
    ]
    for mx, my, mc1, mc2, mc3 in maple_leaves:
        c.px(mx, my, mc1)
        c.px(mx + 1, my, mc2)
        c.px(mx, my + 1, mc3)

    return c


# ---------------------------------------------------------------------------
# Batch Registry & 5x2 QA Contact Sheet Builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w03-tre-saku", 4, 4, "Class B", make_tre_saku),
    ("se-w03-tre-mapl", 4, 4, "Class B", make_tre_mapl),
    ("se-w03-tre-pine", 4, 4, "Class B", make_tre_pine),
    ("se-w03-tre-bamb", 3, 4, "Class B", make_tre_bamb),
    ("se-w03-tre-cedr", 4, 4, "Class B", make_tre_cedr),
    ("se-w03-tre-wist", 4, 3, "Class B", make_tre_wist),
    ("se-w03-tre-came", 3, 2, "Class B", make_tre_came),
    ("se-w03-tre-hydr", 3, 2, "Class B", make_tre_hydr),
    ("se-w03-tre-moss", 2, 2, "Class B", make_tre_moss),
    ("se-w03-tre-petl", 3, 2, "Class C (decal)", make_tre_petl),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 316, 336
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se03_shrine_temple_garden - Batch se03_b04 Four-Seasons Japanese Trees & Flora (4x QA + 1x | sengoku-edo.json)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 28, 38, 255),
            outline=(76, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 54, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(108, 96, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 40, 54, 255),
            outline=(104, 94, 118, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
