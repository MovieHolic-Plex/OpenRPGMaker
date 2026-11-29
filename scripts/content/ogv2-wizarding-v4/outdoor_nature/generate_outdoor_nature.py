#!/usr/bin/env python3
"""Deterministic Beodeul-standard outdoor nature sprite generator for Wizarding World v4 (Wave 3A).

Generates all 8 sprites in `tiledata/wizarding-ogv2-v4/outdoor_nature/`:
  1. wz-v2-nat-forbidden-pine.png    (48x64, 3x4)
  2. wz-v2-nat-whomping-willow.png   (64x64, 4x4)
  3. wz-v2-nat-pumpkin-patch.png     (48x32, 3x2)
  4. wz-v4-nat-snow-pine.png         (48x64, 3x4)
  5. wz-v4-nat-snow-pine-small.png   (32x48, 2x3)
  6. wz-v4-nat-highland-oak.png      (64x64, 4x4)
  7. wz-v4-nat-courtyard-hedge.png   (48x32, 3x2)
  8. wz-v4-nat-lake-reeds-rock.png   (32x32, 2x2)

Strict constraints:
  - 100% locked palette colors from `harness/object-gen-v2/palettes/fable-city.json` (pv=0)
  - Strict binary alpha (0 or 255 only, av=0)
  - Zero pure black (#000000)
  - Zero oval pancake base shadows; natural horizontal Beodeul root flare, mossy tufts, or snowdrift mounds.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/wizarding-ogv2-v4/outdoor_nature"


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in ramp {name}"
            cols.append((*rgb, 255))
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps()


# ---------------------------------------------------------------------------
# Deterministic Noise & Pixel Helpers
# ---------------------------------------------------------------------------

def h2d(x: int, y: int, seed: int = 0) -> float:
    """Deterministic hash in [0, 1) with zero external state."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return (n & 0xFFFFFF) / float(0x1000000)


def clump_noise(x: int, y: int, seed: int = 0) -> float:
    """2-3px clustered Beodeul-style leaf clumping value in [-0.5, 0.5]."""
    gx, gy = x // 2, y // 2
    fx, fy = (x % 2) * 0.5, (y % 2) * 0.5
    v00 = h2d(gx, gy, seed)
    v10 = h2d(gx + 1, gy, seed)
    v01 = h2d(gx, gy + 1, seed)
    v11 = h2d(gx + 1, gy + 1, seed)
    v0 = v00 * (1.0 - fx) + v10 * fx
    v1 = v01 * (1.0 - fx) + v11 * fx
    coarse = v0 * (1.0 - fy) + v1 * fy
    hx = h2d(x // 3, y, seed + 71)
    return (0.65 * coarse + 0.35 * hx) - 0.5


def new_canvas(w: int, h: int) -> np.ndarray:
    return np.zeros((h, w, 4), dtype=np.uint8)


def put_px(buf: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    h, w = buf.shape[:2]
    if 0 <= x < w and 0 <= y < h:
        buf[y, x] = col


def draw_seg(
    buf: np.ndarray,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    r0: float,
    r1: float,
    ramp: Sequence[tuple[int, int, int, int]],
    seed: int = 1,
    light_bias: float = 0.0,
) -> None:
    """Draw an organic tapered wooden branch/trunk segment with 3D cylindrical bark shading."""
    h, w = buf.shape[:2]
    steps = max(int(math.hypot(x1 - x0, y1 - y0) * 3.0), 4)
    dx, dy = x1 - x0, y1 - y0
    length = max(math.hypot(dx, dy), 1e-5)
    nx, ny = -dy / length, dx / length
    if nx * (-0.75) + ny * (-0.65) < 0:
        nx, ny = -nx, -ny

    n_cols = len(ramp)
    for i in range(steps + 1):
        t = i / steps
        cx = x0 + dx * t
        cy = y0 + dy * t
        rad = r0 * (1.0 - t) + r1 * t
        ix0 = max(0, int(math.floor(cx - rad - 1)))
        ix1 = min(w - 1, int(math.ceil(cx + rad + 1)))
        iy0 = max(0, int(math.floor(cy - rad - 1)))
        iy1 = min(h - 1, int(math.ceil(cy + rad + 1)))
        for py in range(iy0, iy1 + 1):
            for px in range(ix0, ix1 + 1):
                ox, oy = px + 0.5 - cx, py + 0.5 - cy
                dist = math.hypot(ox, oy)
                if dist <= rad:
                    across = (ox * nx + oy * ny) / max(rad, 0.75)
                    furrow = (h2d(int(px + py * 0.2), py // 3, seed) - 0.5) * 0.30
                    val = 0.48 + 0.40 * across + furrow + light_bias
                    if dist > rad - 0.85 and across < -0.20:
                        idx = 0
                    else:
                        idx = int(round(np.clip(val, 0.06, 0.96) * (n_cols - 1)))
                    buf[py, px] = ramp[idx]


def draw_beodeul_trunk_base(
    buf: np.ndarray,
    cx: float,
    top_y: int,
    base_y: int,
    half_w_top: float,
    half_w_flare: float,
    bark: Sequence[tuple[int, int, int, int]],
    seed: int = 1,
    sway_x: float = 0.0,
) -> None:
    """Authentic Beodeul Port trunk & horizontal root flare (`bd-tree-b1d104` / `bd-tree-1a786c` style).

    Instead of spider-leg 45-degree prongs, the trunk descends solidly with vertical bark furrows
    and flares smoothly outward into low, flat-spreading surface root toes in the bottom 3-4 rows!
    """
    nb = len(bark)
    height = max(1, base_y - top_y)
    for py in range(top_y, base_y + 1):
        t = (py - top_y) / height  # 0 at top under canopy, 1 at ground line
        mid_x = cx + sway_x * math.sin(t * math.pi)
        # Smooth exponential root flare concentrated in bottom 30% of trunk!
        flare = (max(0.0, (t - 0.58) / 0.42) ** 2.1) * (half_w_flare - half_w_top)
        hw = half_w_top + flare
        x0 = int(math.floor(mid_x - hw))
        x1 = int(math.ceil(mid_x + hw))
        for px in range(x0, x1 + 1):
            u = (px - mid_x) / max(hw, 1.0)
            if abs(u) > 1.02:
                continue
            # Carve 2 shallow natural root arches on the very bottom 2 rows so roots grip the turf organically
            if py >= base_y - 1 and abs(u) < 0.72:
                arch = math.sin(u * 3.2 * math.pi + seed)
                if py == base_y and arch < 0.15:
                    continue
                if py == base_y - 1 and arch < -0.55:
                    continue
            furrow = (h2d(px, py // 3, seed + 17) - 0.5) * 0.28
            # Under-canopy cast shadow at top of trunk
            canopy_ao = -0.32 * max(0.0, 1.0 - t * 3.2)
            val = 0.52 - 0.36 * u + furrow + canopy_ao
            if u > 0.72:
                ci = 0 if u > 0.86 else 1
            else:
                ci = int(round(np.clip(val, 0.05, 0.95) * (nb - 1)))
            put_px(buf, px, py, bark[ci])

    # Delicate horizontal root-tip toes extending 2-4px along base_y and base_y-1 (like bd-tree-b1d104!)
    lx = int(math.floor(cx - half_w_flare))
    rx = int(math.ceil(cx + half_w_flare))
    for dx, dy, ci in [(-3, 0, 3), (-2, 0, 4), (-1, 0, 4), (-2, -1, 3), (-1, -1, 4)]:
        put_px(buf, lx + dx + 1, base_y + dy, bark[min(ci, nb - 1)])
    for dx, dy, ci in [(1, 0, 2), (2, 0, 1), (3, 0, 1), (1, -1, 2), (2, -1, 1)]:
        put_px(buf, rx + dx - 1, base_y + dy, bark[min(ci, nb - 1)])
    # Tiny green grass flecks right beside root toes so tree sits IN the turf
    put_px(buf, lx - 3, base_y, R["moss"][3])
    put_px(buf, rx + 3, base_y, R["foliage"][3])


def paint_canopy_domes(
    buf: np.ndarray,
    domes: Sequence[tuple[float, float, float, float, float]],
    ramp: Sequence[tuple[int, int, int, int]],
    seed: int = 10,
    weeping: bool = False,
) -> np.ndarray:
    """Sculpt overlapping 3/4 Beodeul multi-lobe leaf domes calibrated to Beodeul Port's exact tonal balance.

    In Beodeul Port (`bd-tree-1a786c`, `bd-tree-b1d104`):
      - ~20% warm sunlit olive/chartreuse highlight tufts on upper-left crests
      - ~45% rich saturated mid-forest & leaf greens (`#4b8c3c`, `#2f6a36`, `#768644`)
      - ~35% deep cool emerald/pine shadows & inter-lobe crevices (`#204c2c`, `#163428`, `#0e2024`)
    """
    h, w = buf.shape[:2]
    canopy_mask = np.zeros((h, w), dtype=bool)
    n_cols = len(ramp)
    lx, ly, lz = -0.58, -0.64, 0.50

    for d_idx, (cx, cy, rx, ry, boff) in enumerate(domes):
        s_dome = seed + d_idx * 37
        lobe_mask = np.zeros((h, w), dtype=bool)
        lobe_val = np.zeros((h, w), dtype=float)

        for py in range(max(0, int(cy - ry - 4)), min(h, int(cy + ry + (10 if weeping else 4)))):
            for px in range(max(0, int(cx - rx - 4)), min(w, int(cx + rx + 4))):
                nx = (px + 0.5 - cx) / rx
                ny = (py + 0.5 - cy) / ry
                ang = math.atan2(ny, nx)
                ruffle = (
                    0.13 * math.sin(ang * 5.0 + d_idx * 1.7)
                    + 0.09 * math.cos(ang * 9.0 - d_idx * 2.3)
                    + 0.08 * clump_noise(px, py, s_dome)
                )
                ny_adj = ny * 1.08 if ny > 0.25 else ny
                r2 = nx * nx + ny_adj * ny_adj
                thresh = (1.0 + ruffle) ** 2
                if r2 <= thresh:
                    nz = math.sqrt(max(0.02, 1.0 - min(0.98, r2 / max(thresh, 0.1))))
                    lam = nx * lx + ny * ly + nz * lz  # [-1, +1]
                    # 4x3 leaf-cluster micro-cups (creates Beodeul's crisp 2-4px foliage tufts instead of flat blobs!)
                    tuft_x = ((px + d_idx * 2) % 4) / 3.0 - 0.5
                    tuft_y = ((py + d_idx) % 3) / 2.0 - 0.5
                    tuft_lit = (-0.11 * tuft_x - 0.16 * tuft_y) + 0.26 * clump_noise(px, py, s_dome + 13)
                    # Calibrated curve centered in rich mid-greens (0.43 base + steeper contrast)
                    v = 0.42 + 0.50 * lam + tuft_lit + boff
                    lobe_mask[py, px] = True
                    lobe_val[py, px] = v

        # Cascading weeping willow curtains (snapshot dome bottoms BEFORE writing fronds so sway never cascades!)
        if weeping:
            x_start = max(1, int(cx - rx + 1))
            x_end = min(w - 2, int(cx + rx - 1))
            base_bottoms: dict[int, int] = {}
            for fx in range(x_start, x_end + 1):
                col_ys = np.nonzero(lobe_mask[:, fx])[0]
                if len(col_ys) > 0:
                    base_bottoms[fx] = int(col_ys[-1])
            for fx, by in base_bottoms.items():
                if (fx + d_idx) % 3 == 2 and h2d(fx, d_idx, s_dome + 99) < 0.72:
                    continue
                droop_len = 3 + int(h2d(fx // 2, d_idx, s_dome + 55) * 5.5)
                sway = -1 if fx < cx - 5 else (1 if fx > cx + 5 else 0)
                for dy_i in range(1, droop_len + 1):
                    py = by + dy_i
                    px = fx + (sway if dy_i >= 4 else 0)
                    if 0 <= px < w and 0 <= py < h:
                        rel_x = (px - cx) / max(rx, 1.0)
                        tip_fade = 1.0 - (dy_i / (droop_len + 1.0)) * 0.30
                        v = (0.42 - 0.22 * rel_x + boff) * tip_fade + 0.14 * clump_noise(px, py, s_dome + 21)
                        lobe_mask[py, px] = True
                        lobe_val[py, px] = v

        # Cast 2px dark inter-lobe AO pocket onto background domes underneath & down-right
        if canopy_mask.any():
            for py in range(h):
                for px in range(w):
                    if not lobe_mask[py, px] and canopy_mask[py, px]:
                        overhang = False
                        for oy, ox in ((-1, 0), (-2, 0), (-1, -1), (0, -1), (-2, -1)):
                            sy, sx = py + oy, px + ox
                            if 0 <= sy < h and 0 <= sx < w and lobe_mask[sy, sx]:
                                overhang = True
                                break
                        if overhang:
                            cur_rgb = tuple(int(c) for c in buf[py, px, :3])
                            cur_i = next((k for k, rc in enumerate(ramp) if rc[:3] == cur_rgb), 2)
                            buf[py, px] = ramp[max(0, min(1, cur_i - 2))]

        # Commit lobe pixels with Beodeul shaded underside & sunlit top-left rim
        for py in range(h):
            for px in range(w):
                if not lobe_mask[py, px]:
                    continue
                bot_out = (py + 1 >= h or not lobe_mask[py + 1, px])
                right_out = (px + 1 >= w or not lobe_mask[py, px + 1])
                top_out = (py - 1 < 0 or not lobe_mask[py - 1, px])
                left_out = (px - 1 < 0 or not lobe_mask[py, px - 1])
                v = lobe_val[py, px]
                if (bot_out or right_out) and v < 0.54:
                    idx = 0 if (bot_out and v < 0.40) else 1
                elif (top_out and left_out) and v > 0.66:
                    idx = min(n_cols - 1, int(round(np.clip(v + 0.08, 0.0, 0.99) * (n_cols - 1))))
                else:
                    idx = int(round(np.clip(v, 0.06, 0.95) * (n_cols - 1)))
                buf[py, px] = ramp[idx]
                canopy_mask[py, px] = True

    return canopy_mask


def paint_conifer_bough_fan(
    buf: np.ndarray,
    cx: float,
    top_y: float,
    half_w: float,
    tier_h: float,
    droop: float,
    green_ramp: Sequence[tuple[int, int, int, int]],
    seed: int = 1,
    snow_ramp: Sequence[tuple[int, int, int, int]] | None = None,
    snow_depth: float = 0.0,
) -> None:
    """Paint one irregular, asymmetric 3/4 evergreen bough tier made of drooping serrated needle clusters."""
    h, w = buf.shape[:2]
    mask = np.zeros((h, w), dtype=bool)
    u_coord = np.zeros((h, w), dtype=float)
    v_rel = np.zeros((h, w), dtype=float)

    n_sub = 5 if half_w >= 12 else (4 if half_w >= 8 else 3)
    sub_centers = np.linspace(-0.78, 0.78, n_sub)

    y_min = max(0, int(top_y - 2))
    y_max = min(h - 1, int(top_y + tier_h + droop + 5))
    x_min = max(0, int(cx - half_w - 4))
    x_max = min(w - 1, int(cx + half_w + 4))

    for py in range(y_min, y_max + 1):
        for px in range(x_min, x_max + 1):
            dy = py - top_y
            if dy < -1.0:
                continue
            t_y = max(0.0, dy / max(tier_h, 1.0))
            asym = (h2d(seed, 3, 19) - 0.5) * 2.4
            cur_hw = 1.6 + (half_w - 1.2) * (t_y ** 0.78)
            dx = px - (cx + asym * t_y * 0.5)
            u = dx / max(cur_hw, 1.0)
            if abs(u) > 1.08:
                continue

            base_bot = tier_h + droop * (u * u)
            lobe_scallop = 0.0
            for si, sc in enumerate(sub_centers):
                dist_u = abs(u - sc) * (n_sub * 0.58)
                if dist_u < 1.15:
                    jit = (h2d(si, seed, 41) - 0.5) * 1.9
                    lobe_scallop = max(lobe_scallop, (1.15 - dist_u * dist_u) * (2.3 + jit))
            needle_jag = (h2d(px, seed + int(abs(dx)) // 2, 83) - 0.45) * 2.1
            bot_y = base_bot + lobe_scallop + needle_jag

            top_curve = abs(u) * (tier_h * 0.42) + (h2d(px // 2, seed, 61) - 0.5) * 1.2
            if top_curve <= dy <= bot_y:
                mask[py, px] = True
                u_coord[py, px] = u
                v_rel[py, px] = (dy - top_curve) / max(1.0, bot_y - top_curve)

    # Dark AO cast onto lower tier immediately beneath this tier's bottom fringe
    for py in range(y_min, min(h - 1, y_max + 2)):
        for px in range(x_min, x_max + 1):
            if not mask[py, px] and buf[py, px, 3] > 0:
                if (py - 1 >= 0 and mask[py - 1, px]) or (py - 2 >= 0 and mask[py - 2, px]):
                    # Don't turn base snowdrift black! Only darken evergreen/bark pixels
                    cur_rgb = tuple(int(c) for c in buf[py, px, :3])
                    if snow_ramp is None or cur_rgb not in {c[:3] for c in snow_ramp}:
                        buf[py, px] = green_ramp[0] if py - 1 >= 0 and mask[py - 1, px] else green_ramp[1]

    ng = len(green_ramp)
    ns = len(snow_ramp) if snow_ramp else 0

    for py in range(y_min, y_max + 1):
        for px in range(x_min, x_max + 1):
            if not mask[py, px]:
                continue
            u = u_coord[py, px]
            vr = v_rel[py, px]

            col_top = py
            while col_top > 0 and mask[col_top - 1, px]:
                col_top -= 1
            col_bot = py
            while col_bot + 1 < h and mask[col_bot + 1, px]:
                col_bot += 1
            col_h = max(1, col_bot - col_top + 1)
            depth_px = py - col_top

            is_snow = False
            if snow_ramp is not None and snow_depth > 0:
                # Organic asymmetric snow cushion: deeper pillowy puffs on sub-lobes, thinner in needle clefts
                cleft_wave = 1.65 * math.sin(px * 0.52 + seed * 1.3) + (h2d(px // 2, seed, 107) - 0.5) * 1.4
                sun_bonus = 1.0 if u < 0.12 else -0.45
                target_snow_px = snow_depth + sun_bonus + cleft_wave
                # Leave rich 2.5-3.5px evergreen needle fringe exposed below snow cushions!
                max_allowed = max(0.0, col_h - (2.6 if col_h >= 5 else 1.2))
                if target_snow_px >= 0.8 and depth_px < min(target_snow_px, max_allowed):
                    is_snow = True

            if is_snow and snow_ramp is not None:
                eff_cap = min(snow_depth + 1.0, max(1.0, col_h - 2.4))
                snow_bottom = depth_px + 1 >= eff_cap
                s_val = 0.74 - 0.24 * u - 0.25 * (depth_px / max(snow_depth + 1.0, 2.0)) + 0.08 * clump_noise(px, py, seed + 5)
                if depth_px == 0 and u < 0.15:
                    s_idx = ns - 1 if u < -0.20 else ns - 2
                elif snow_bottom:
                    s_idx = 1 if u > 0.18 else 2
                else:
                    s_idx = int(round(np.clip(s_val, 0.25, 0.92) * (ns - 1)))
                buf[py, px] = snow_ramp[s_idx]
            else:
                needle_tex = 0.24 * clump_noise(px, py, seed + 31) + (0.09 if (px + py) % 3 == 0 else -0.04)
                g_val = 0.65 - 0.30 * u - 0.32 * vr + needle_tex
                if snow_ramp is not None and snow_depth > 0 and depth_px <= snow_depth + 1.2:
                    g_val -= 0.12
                is_bot = py == col_bot
                if is_bot and (u > -0.05 or vr > 0.78):
                    g_idx = 0 if u > 0.30 else 1
                else:
                    g_idx = int(round(np.clip(g_val, 0.08, 0.96) * (ng - 1)))
                buf[py, px] = green_ramp[g_idx]


# ---------------------------------------------------------------------------
# Small Undergrowth & Detail Helpers
# ---------------------------------------------------------------------------

def draw_fern(buf: np.ndarray, cx: int, by: int, green_ramp: Sequence[tuple[int, int, int, int]]) -> None:
    fronds = [
        (-4, -3, 3), (-3, -2, 4), (-2, -1, 3),
        (-2, -4, 4), (-1, -3, 5), (0, -2, 3),
        (1, -4, 4), (2, -3, 3), (1, -2, 2),
        (3, -2, 3), (4, -1, 2), (2, -1, 1),
        (-1, -1, 2), (0, -1, 1), (1, 0, 1), (-2, 0, 1),
    ]
    for dx, dy, ci in fronds:
        put_px(buf, cx + dx, by + dy, green_ramp[min(ci, len(green_ramp) - 1)])


def draw_toadstools(buf: np.ndarray, cx: int, by: int) -> None:
    stem_hi = R["cream"][5]
    stem_sh = R["cream"][2]
    cap_hi = R["red"][4]
    cap_mid = R["red"][3]
    cap_sh = R["red"][1]
    spot = R["cream"][6]

    put_px(buf, cx - 1, by - 1, stem_hi)
    put_px(buf, cx, by - 1, stem_sh)
    put_px(buf, cx - 1, by, stem_sh)
    for dx in range(-2, 2):
        put_px(buf, cx + dx, by - 2, cap_mid if dx < 1 else cap_sh)
    put_px(buf, cx - 1, by - 3, cap_hi)
    put_px(buf, cx, by - 3, cap_mid)
    put_px(buf, cx - 2, by - 2, spot)
    put_px(buf, cx, by - 3, spot)

    put_px(buf, cx + 3, by, stem_hi)
    put_px(buf, cx + 2, by - 1, cap_hi)
    put_px(buf, cx + 3, by - 1, spot)
    put_px(buf, cx + 4, by - 1, cap_sh)


def draw_grass_tuft(buf: np.ndarray, cx: int, by: int, cols: Sequence[tuple[int, int, int, int]]) -> None:
    pts = [
        (-2, -1, 2), (-1, -2, 3), (-1, -1, 1),
        (0, -3, 3), (0, -2, 2), (0, -1, 0),
        (1, -2, 2), (2, -1, 1), (1, -1, 0),
    ]
    for dx, dy, ci in pts:
        put_px(buf, cx + dx, by + dy, cols[min(ci, len(cols) - 1)])


# ---------------------------------------------------------------------------
# 1. wz-v2-nat-forbidden-pine.png (48x64, 3x4)
# ---------------------------------------------------------------------------

def gen_forbidden_pine() -> np.ndarray:
    buf = new_canvas(48, 64)
    bark = [
        R["darkwood"][1],  # #22141c
        R["darkwood"][2],  # #331e22
        R["darkwood"][4],  # #5c3a30
        R["wood"][3],      # #633f2e
        R["wood"][4],      # #7e5536
        R["cedar"][3],     # #9a7048
    ]
    pine_green = [
        R["foliage"][0],   # #0e2024 deep crevice
        R["foliage"][1],   # #163428 dark fir shadow
        R["midori"][2],    # #2a4e48 cold pine shade
        R["foliage"][3],   # #2f6a36 rich forest body
        R["lawn"][3],      # #4b8c3c sunlit pine green
        R["moss"][3],      # #768644 warm olive needle highlight
        R["moss"][4],      # #98a85e bright top-left needle tip
    ]

    # Upper trunk spine + authentic horizontal-flaring Beodeul trunk base (y=46..61)
    draw_seg(buf, 23.5, 10, 24.0, 48, 1.3, 2.8, bark, seed=11)
    draw_beodeul_trunk_base(buf, 24.0, 47, 61, half_w_top=2.8, half_w_flare=7.5, bark=bark, seed=12)

    # Forest fern on left root toe + tiny red-cap toadstools on right root toe
    draw_fern(buf, 13, 61, [R["foliage"][1], R["foliage"][2], R["foliage"][3], R["lawn"][4], R["moss"][4]])
    draw_toadstools(buf, 33, 61)
    draw_grass_tuft(buf, 22, 62, [R["foliage"][1], R["foliage"][3], R["moss"][3], R["moss"][4]])

    tiers = [
        (24.0, 39.0, 19.5, 10.5, 3.2, 101),
        (23.2, 30.5, 16.5, 9.5,  2.8, 102),
        (24.3, 22.5, 13.8, 8.5,  2.5, 103),
        (23.0, 15.0, 10.8, 7.8,  2.0, 104),
        (23.8, 8.5,  7.6,  6.5,  1.6, 105),
        (23.2, 2.0,  4.2,  6.5,  1.2, 106),
    ]
    for cx, ty, hw, th, dr, sd in tiers:
        paint_conifer_bough_fan(buf, cx, ty, hw, th, dr, pine_green, seed=sd)

    # Glimpses of sturdy ancient bark peeking through natural bough gaps
    branch_glimpses = [
        (22, 30, bark[4]), (23, 30, bark[3]), (24, 31, bark[1]), (21, 31, bark[4]),
        (24, 21, bark[3]), (25, 21, bark[1]), (23, 22, bark[2]),
        (22, 41, bark[4]), (23, 41, bark[2]), (24, 42, bark[1]), (25, 42, bark[1]),
    ]
    for gx, gy, gc in branch_glimpses:
        put_px(buf, gx, gy, gc)
        if buf[gy - 1, gx, 3] > 0:
            buf[gy - 1, gx] = pine_green[0]

    put_px(buf, 23, 1, pine_green[5])
    put_px(buf, 23, 2, pine_green[6])
    put_px(buf, 24, 2, pine_green[3])
    return buf


# ---------------------------------------------------------------------------
# 2. wz-v2-nat-whomping-willow.png (64x64, 4x4)
# ---------------------------------------------------------------------------

def gen_whomping_willow() -> np.ndarray:
    buf = new_canvas(64, 64)
    bark = [
        R["darkwood"][0],  # #140c14 deep hollow / crevice
        R["darkwood"][2],  # #331e22 shaded bark
        R["wood"][2],      # #4a2e2c gnarl shadow
        R["wood"][3],      # #633f2e muscular mid bark
        R["earth"][1],     # #7e5c44 weathered willow bark
        R["cedar"][3],     # #9a7048 sunlit gnarled ridge
        R["cedar"][4],     # #b88e5c bright knot highlight
    ]
    # Rich Beodeul-calibrated willow ramp: deep emerald crevices -> lush willow greens -> warm olive sunlit crests
    willow_green = [
        R["foliage"][0],   # 0: #0e2024 deep weeping crevice
        R["foliage"][1],   # 1: #163428 under-curtain dark green
        R["foliage"][2],   # 2: #204c2c deep willow shade
        R["foliage"][3],   # 3: #2f6a36 rich mid-dark willow
        R["lawn"][3],      # 4: #4b8c3c lush willow body
        R["moss"][3],      # 5: #768644 warm sunlit olive-green
        R["moss"][4],      # 6: #98a85e sunlit crown tuft
        R["moss"][5],      # 7: #bcc884 sparse top-left specular tuft
    ]

    # Muscular twisted ancient trunk with horizontal-flaring Beodeul buttress roots (y=36..61)
    draw_beodeul_trunk_base(buf, 31.5, 42, 61, half_w_top=5.2, half_w_flare=12.5, bark=bark, seed=21, sway_x=-1.6)
    draw_seg(buf, 30.2, 44.0, 32.5, 33.0, 5.0, 4.2, bark, seed=22)
    draw_seg(buf, 32.5, 33.0, 31.0, 24.0, 4.2, 3.0, bark, seed=23)

    # Extra low-lying horizontal root gnarls on left & right (flat against turf, NEVER spider legs!)
    draw_seg(buf, 22.0, 58.5, 13.5, 61.0, 2.0, 0.8, bark, seed=24, light_bias=0.06)
    draw_seg(buf, 41.0, 58.5, 49.5, 61.0, 2.0, 0.8, bark, seed=27, light_bias=-0.08)

    # Dark gnarled hollow at trunk base (secret tunnel entrance!) + muscular bark knot above
    for hy in range(51, 58):
        for hx in range(29, 35):
            dx, dy = (hx - 31.5) / 2.4, (hy - 54.5) / 3.2
            if dx * dx + dy * dy <= 1.0:
                put_px(buf, hx, hy, bark[0] if dy < 0.4 else bark[1])
            elif dx * dx + dy * dy <= 1.55:
                put_px(buf, hx, hy, bark[5] if dx < 0 and dy < 0 else bark[2])
    # Muscular bark knot on upper trunk
    put_px(buf, 29, 43, bark[6])
    put_px(buf, 30, 43, bark[5])
    put_px(buf, 30, 44, bark[1])
    put_px(buf, 29, 44, bark[2])

    # Sweeping asymmetric heavy gnarled limbs with knobby clubbed ends
    draw_seg(buf, 30.0, 34.0, 16.5, 29.5, 3.0, 2.1, bark, seed=28, light_bias=0.06)
    draw_seg(buf, 16.5, 29.5, 8.5,  35.5, 2.2, 2.6, bark, seed=29, light_bias=0.04)
    draw_seg(buf, 30.5, 29.0, 19.5, 18.0, 2.6, 1.6, bark, seed=30, light_bias=0.06)
    draw_seg(buf, 32.5, 29.0, 44.5, 19.0, 2.6, 1.6, bark, seed=31, light_bias=-0.05)
    draw_seg(buf, 33.5, 35.0, 47.0, 31.0, 3.0, 2.1, bark, seed=32, light_bias=-0.06)
    draw_seg(buf, 47.0, 31.0, 55.5, 37.5, 2.1, 2.6, bark, seed=33, light_bias=-0.08)

    # Lush 3/4 billowy weeping foliage clusters (rich mid-greens + cascading willow curtains)
    domes = [
        (31.5, 13.5, 16.5, 9.5, +0.02),
        (17.5, 19.5, 12.8, 8.2, +0.06),
        (46.5, 21.0, 12.8, 8.2, -0.08),
        (11.5, 27.5, 9.2,  6.4, +0.02),
        (51.5, 28.5, 9.5,  6.5, -0.12),
        (24.5, 24.5, 13.2, 8.0, +0.04),
        (39.0, 25.5, 12.8, 7.8, -0.06),
    ]
    paint_canopy_domes(buf, domes, willow_green, seed=210, weeping=True)

    # Re-expose knobby clubbed willow branch fists & trunk forks peeking through weeping curtains
    draw_seg(buf, 12.5, 32.0, 8.5,  35.5, 1.8, 2.4, bark, seed=29, light_bias=0.04)
    draw_seg(buf, 51.0, 34.0, 55.5, 37.5, 1.8, 2.4, bark, seed=33, light_bias=-0.08)
    for bx, by, bc in [
        (28, 34, bark[5]), (29, 34, bark[3]), (30, 35, bark[2]),
        (34, 34, bark[3]), (35, 35, bark[1]),
    ]:
        put_px(buf, bx, by, bc)

    # Mossy root tufts + scattered golden/ochre fallen willow leaves
    moss_cols = [R["foliage"][1], R["foliage"][3], R["moss"][3], R["moss"][4]]
    draw_grass_tuft(buf, 18, 61, moss_cols)
    draw_grass_tuft(buf, 45, 61, moss_cols)
    fallen_leaves = [
        (11, 61, R["straw"][4]), (12, 61, R["straw"][2]),
        (16, 62, R["orange"][3]), (23, 62, R["straw"][3]),
        (38, 62, R["moss"][4]), (42, 62, R["straw"][4]),
        (51, 61, R["orange"][3]), (52, 61, R["straw"][2]),
    ]
    for lx_p, ly_p, lc in fallen_leaves:
        put_px(buf, lx_p, ly_p, lc)

    return buf


# ---------------------------------------------------------------------------
# 3. wz-v2-nat-pumpkin-patch.png (48x32, 3x2)
# ---------------------------------------------------------------------------

def draw_broad_leaf(
    buf: np.ndarray,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    angle: float,
    leaf_cols: Sequence[tuple[int, int, int, int]],
) -> None:
    ca, sa = math.cos(angle), math.sin(angle)
    for py in range(max(0, int(cy - ry - 3)), min(buf.shape[0], int(cy + ry + 3))):
        for px in range(max(0, int(cx - rx - 3)), min(buf.shape[1], int(cx + rx + 3))):
            dx, dy = px - cx, py - cy
            ux = (dx * ca + dy * sa) / rx
            uy = (-dx * sa + dy * ca) / ry
            ang = math.atan2(uy, ux)
            crinkle = 0.14 * math.cos(ang * 5.0)
            r2 = ux * ux + uy * uy
            if r2 <= (1.0 + crinkle) ** 2:
                if abs(uy) < 0.22 and -0.5 < ux < 0.75:
                    ci = len(leaf_cols) - 1
                else:
                    lit = 0.54 - 0.25 * (dx / max(rx, 1.0)) - 0.28 * (dy / max(ry, 1.0))
                    if r2 > (0.82 + crinkle) ** 2 and dy > 0:
                        ci = 0
                    else:
                        ci = int(round(np.clip(lit, 0.12, 0.86) * (len(leaf_cols) - 1)))
                buf[py, px] = leaf_cols[ci]


def draw_ribbed_pumpkin(
    buf: np.ndarray,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    gourd_ramp: Sequence[tuple[int, int, int, int]],
    stem_lean: int = 1,
) -> None:
    h, w = buf.shape[:2]
    n_c = len(gourd_ramp)
    mask = np.zeros((h, w), dtype=bool)
    vals = np.zeros((h, w), dtype=float)

    for py in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 2))):
        for px in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 2))):
            nx = (px + 0.5 - cx) / rx
            ny = (py + 0.5 - cy) / ry
            rib_phase = nx * 2.55 * math.pi
            rib_bulge = 0.08 * math.cos(rib_phase)
            crown_dip = 0.12 * math.exp(-(nx * nx) / 0.12) if ny < -0.2 else 0.0
            eff_ry = 1.0 + rib_bulge - crown_dip
            r2 = nx * nx + (ny / max(eff_ry, 0.5)) ** 2
            if r2 <= 1.0:
                nz = math.sqrt(max(0.04, 1.0 - r2))
                rib_nx = -0.28 * math.sin(rib_phase)
                rib_crease = -0.18 if math.cos(rib_phase) < -0.68 else 0.06 * math.cos(rib_phase)
                lam = (nx + rib_nx) * (-0.55) + ny * (-0.62) + nz * 0.56
                v = 0.50 + 0.52 * lam + rib_crease
                if abs(nx) < 0.28 and -0.78 < ny < -0.36:
                    v -= 0.24
                mask[py, px] = True
                vals[py, px] = v

    for py in range(h):
        for px in range(w):
            if not mask[py, px] and buf[py, px, 3] > 0:
                if py - 1 >= 0 and mask[py - 1, px]:
                    buf[py, px] = R["soil"][0]

    for py in range(h):
        for px in range(w):
            if not mask[py, px]:
                continue
            bot_edge = (py + 1 >= h or not mask[py + 1, px])
            right_edge = (px + 1 >= w or not mask[py, px + 1])
            v = vals[py, px]
            if bot_edge and v < 0.58:
                ci = 0
            elif right_edge and v < 0.45:
                ci = 0 if v < 0.28 else 1
            else:
                ci = int(round(np.clip(v, 0.08, 0.98) * (n_c - 1)))
            buf[py, px] = gourd_ramp[ci]

    sx = int(round(cx))
    sy = int(round(cy - ry * 0.62))
    stem_dark = R["moss"][1]
    stem_mid = R["moss"][2]
    stem_hi = R["moss"][4]
    put_px(buf, sx - 1, sy + 1, stem_mid)
    put_px(buf, sx, sy + 1, stem_dark)
    put_px(buf, sx, sy, stem_hi)
    put_px(buf, sx + stem_lean, sy, stem_mid)
    put_px(buf, sx + stem_lean, sy - 1, stem_hi)
    put_px(buf, sx + stem_lean * 2, sy - 2, stem_mid)
    put_px(buf, sx + stem_lean * 2 + (1 if stem_lean > 0 else -1), sy - 1, R["wood"][4])


def gen_pumpkin_patch() -> np.ndarray:
    buf = new_canvas(48, 32)

    loam_cols = [R["soil"][1], R["soil"][2], R["earth"][0], R["earth"][1]]
    for py in range(15, 29):
        for px in range(7, 41):
            nx = (px - 24.0) / 16.5
            ny = (py - 22.0) / 6.2
            ruff = (h2d(px // 2, py // 2, 301) - 0.5) * 0.35
            if nx * nx + ny * ny <= (0.86 + ruff) ** 2:
                ci = int(np.clip((h2d(px, py, 302) * 3.2), 0, 3))
                buf[py, px] = loam_cols[ci]

    leaf_cols_a = [R["foliage"][0], R["foliage"][1], R["foliage"][2], R["foliage"][3], R["lawn"][4], R["moss"][4]]
    leaf_cols_b = [R["foliage"][0], R["foliage"][1], R["moss"][2], R["lawn"][3], R["moss"][3], R["moss"][4]]

    leaves = [
        (8.5,  21.0, 5.2, 3.8, -0.4, leaf_cols_a),
        (13.0, 25.5, 5.5, 3.6,  0.3, leaf_cols_b),
        (23.5, 11.5, 5.5, 3.8, -0.2, leaf_cols_a),
        (26.0, 14.0, 5.0, 3.5,  0.5, leaf_cols_b),
        (39.5, 21.5, 5.5, 3.8,  0.4, leaf_cols_a),
        (34.5, 26.0, 5.2, 3.5, -0.3, leaf_cols_b),
        (21.0, 26.8, 4.8, 3.2,  0.1, leaf_cols_a),
        (9.5,  15.5, 4.5, 3.2, -0.6, leaf_cols_b),
        (38.5, 15.0, 4.5, 3.2,  0.6, leaf_cols_a),
    ]
    for lx_p, ly_p, rx, ry, ang, lcols in leaves:
        draw_broad_leaf(buf, lx_p, ly_p, rx, ry, ang, lcols)

    tendrils = [
        [(5, 22), (4, 23), (3, 23), (2, 22), (3, 21)],
        [(41, 23), (43, 24), (44, 24), (45, 23), (44, 22)],
        [(16, 27), (15, 28), (14, 29), (13, 28)],
        [(28, 27), (29, 28), (30, 29), (31, 29), (32, 28)],
        [(21, 9), (20, 8), (21, 7)],
    ]
    for pts in tendrils:
        for i, (tx, ty) in enumerate(pts):
            put_px(buf, tx, ty, R["moss"][4] if i >= len(pts) - 2 else R["foliage"][3])

    ochre_gourd = [
        R["orange"][0],
        R["orange"][1],
        R["orange"][2],
        R["orange"][3],
        R["orange"][4],
        R["orange"][5],
    ]
    terracotta_gourd = [
        R["brick"][1],
        R["brick"][3],
        R["red"][3],
        R["aka"][5],
        R["red"][4],
        R["aka"][6],
    ]
    golden_gourd = [
        R["orange"][1],
        R["rooftile"][3],
        R["rooftile"][4],
        R["orange"][4],
        R["yellow"][4],
        R["yellow"][5],
    ]

    draw_ribbed_pumpkin(buf, 15.5, 16.0, 8.2, 6.8, ochre_gourd, stem_lean=1)
    draw_ribbed_pumpkin(buf, 33.5, 17.5, 7.0, 5.8, terracotta_gourd, stem_lean=-1)
    draw_broad_leaf(buf, 25.0, 26.5, 4.2, 2.6, 0.15, leaf_cols_b)
    draw_ribbed_pumpkin(buf, 24.5, 21.8, 5.2, 4.4, golden_gourd, stem_lean=1)

    put_px(buf, 39, 24, R["yellow"][4])
    put_px(buf, 40, 24, R["yellow"][5])
    put_px(buf, 39, 25, R["orange"][3])
    return buf


# ---------------------------------------------------------------------------
# 4. wz-v4-nat-snow-pine.png (48x64, 3x4) & 5. wz-v4-nat-snow-pine-small.png (32x48, 2x3)
# ---------------------------------------------------------------------------

def draw_snowdrift_mound(
    buf: np.ndarray,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    snow_ramp: Sequence[tuple[int, int, int, int]],
    seed: int = 400,
) -> None:
    h, w = buf.shape[:2]
    ns = len(snow_ramp)
    for py in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 2))):
        for px in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 2))):
            nx = (px + 0.5 - cx) / rx
            ny = (py + 0.5 - cy) / ry
            wave = 0.10 * math.sin(nx * 4.0 + seed) + 0.08 * clump_noise(px, py, seed)
            ny_adj = ny * 1.25 if ny > 0.1 else ny
            r2 = nx * nx + ny_adj * ny_adj
            if r2 <= (1.0 + wave) ** 2:
                lit = 0.68 - 0.22 * nx - 0.30 * ny + 0.06 * clump_noise(px, py, seed + 7)
                ci = int(round(np.clip(lit, 0.30, 0.94) * (ns - 1)))
                buf[py, px] = snow_ramp[ci]


def gen_snow_pine() -> np.ndarray:
    buf = new_canvas(48, 64)
    bark = [
        R["darkwood"][1],  # #22141c
        R["darkwood"][2],  # #331e22
        R["wood"][2],      # #4a2e2c
        R["wood"][3],      # #633f2e
        R["wood"][4],      # #7e5536
    ]
    # Rich evergreen spruce greens (NOT near-black silhouettes — real cold Scottish spruce needles!)
    spruce_green = [
        R["foliage"][0],   # 0: #0e2024 deep bough crevice
        R["foliage"][1],   # 1: #163428 dark evergreen shade
        R["green"][1],     # 2: #164838 cold deep spruce
        R["foliage"][2],   # 3: #204c2c rich pine green
        R["midori"][3],    # 4: #3d6a5a frosted sage-spruce mid
        R["midori"][4],    # 5: #588868 sunlit spruce needle tip
    ]
    snow_ramp = [
        R["coolwhite"][1],  # #8088a0 cool snow shadow
        R["coolwhite"][2],  # #a4acbe soft blue-grey snow lip
        R["coolwhite"][3],  # #c4cad6 shaded snow slope
        R["coolwhite"][4],  # #dde2e8 main snow cushion (seamless on #d8dce4!)
        R["coolwhite"][5],  # #eef2f2 sunlit snow pillow
        R["white"][6],      # #fcfaf4 crisp sunlit crest
    ]

    # Soft snowdrift mound + sturdy visible bark trunk + wavy snow collar lapping trunk base!
    draw_snowdrift_mound(buf, 24.0, 58.5, 14.5, 4.0, snow_ramp, seed=401)
    draw_seg(buf, 23.8, 14.0, 24.0, 58.0, 1.3, 3.3, bark, seed=402)
    for py in range(51, 58):
        for px in range(21, 27):
            if px == 21:
                buf[py, px] = bark[4]
            elif px <= 23:
                buf[py, px] = bark[3] if py > 53 else bark[1]
            elif px <= 25:
                buf[py, px] = bark[2] if py > 53 else bark[0]
            else:
                buf[py, px] = bark[1]
    draw_snowdrift_mound(buf, 17.2, 60.0, 7.0, 2.7, snow_ramp, seed=403)
    draw_snowdrift_mound(buf, 30.5, 60.2, 6.8, 2.6, snow_ramp, seed=404)
    draw_snowdrift_mound(buf, 24.0, 60.2, 6.8, 2.5, snow_ramp, seed=405)

    tiers = [
        (24.0, 39.5, 19.0, 10.2, 3.0, 3.8, 411),
        (23.4, 30.8, 16.0, 9.2,  2.6, 3.6, 412),
        (24.2, 22.5, 13.2, 8.4,  2.3, 3.4, 413),
        (23.3, 15.0, 10.2, 7.5,  1.9, 3.1, 414),
        (23.9, 8.8,  7.2,  6.3,  1.5, 2.8, 415),
        (23.5, 2.5,  3.9,  6.0,  1.1, 2.6, 416),
    ]
    for cx, ty, hw, th, dr, sdepth, sd in tiers:
        paint_conifer_bough_fan(
            buf, cx, ty, hw, th, dr, spruce_green, seed=sd, snow_ramp=snow_ramp, snow_depth=sdepth
        )

    put_px(buf, 23, 1, snow_ramp[5])
    put_px(buf, 23, 2, snow_ramp[5])
    put_px(buf, 24, 2, snow_ramp[4])
    put_px(buf, 22, 3, snow_ramp[5])
    put_px(buf, 23, 3, snow_ramp[4])
    put_px(buf, 24, 3, snow_ramp[3])
    return buf


def gen_snow_pine_small() -> np.ndarray:
    buf = new_canvas(32, 48)
    bark = [
        R["darkwood"][1],
        R["darkwood"][2],
        R["wood"][2],
        R["wood"][3],
        R["wood"][4],
    ]
    spruce_green = [
        R["foliage"][0],
        R["foliage"][1],
        R["green"][1],
        R["foliage"][2],
        R["midori"][3],
        R["midori"][4],
    ]
    snow_ramp = [
        R["coolwhite"][1],
        R["coolwhite"][2],
        R["coolwhite"][3],
        R["coolwhite"][4],
        R["coolwhite"][5],
        R["white"][6],
    ]

    draw_snowdrift_mound(buf, 16.0, 43.2, 10.2, 3.0, snow_ramp, seed=501)
    draw_seg(buf, 15.8, 12.0, 16.0, 43.0, 1.1, 2.4, bark, seed=502)
    for py in range(38, 44):
        put_px(buf, 14, py, bark[4] if py > 39 else bark[2])
        put_px(buf, 15, py, bark[3] if py > 39 else bark[1])
        put_px(buf, 16, py, bark[2] if py > 39 else bark[0])
        put_px(buf, 17, py, bark[1])
    draw_snowdrift_mound(buf, 11.6, 44.4, 5.0, 2.1, snow_ramp, seed=503)
    draw_snowdrift_mound(buf, 20.4, 44.5, 4.8, 2.0, snow_ramp, seed=504)
    draw_snowdrift_mound(buf, 16.0, 44.6, 5.2, 2.0, snow_ramp, seed=505)

    tiers = [
        (16.0, 27.5, 12.5, 8.6, 2.3, 3.3, 511),
        (15.5, 19.2, 10.0, 7.6, 1.9, 3.1, 512),
        (16.2, 11.2, 7.3,  6.6, 1.5, 2.8, 513),
        (15.8, 3.5,  4.0,  6.0, 1.1, 2.5, 514),
    ]
    for cx, ty, hw, th, dr, sdepth, sd in tiers:
        paint_conifer_bough_fan(
            buf, cx, ty, hw, th, dr, spruce_green, seed=sd, snow_ramp=snow_ramp, snow_depth=sdepth
        )

    put_px(buf, 15, 2, snow_ramp[5])
    put_px(buf, 15, 3, snow_ramp[5])
    put_px(buf, 16, 3, snow_ramp[4])
    return buf


# ---------------------------------------------------------------------------
# 6. wz-v4-nat-highland-oak.png (64x64, 4x4)
# ---------------------------------------------------------------------------

def gen_highland_oak() -> np.ndarray:
    buf = new_canvas(64, 64)
    bark = [
        R["darkwood"][1],  # #22141c
        R["darkwood"][2],  # #331e22
        R["darkwood"][4],  # #5c3a30
        R["wood"][3],      # #633f2e
        R["wood"][4],      # #7e5536
        R["wood"][5],      # #9b6f44
    ]
    # Calibrated directly to Beodeul's `bd-tree-5844f6` & `bd-tree-b1d104`:
    # Deep cool emerald shadows -> vibrant forest/lawn mid-greens -> warm olive sunlit crests!
    oak_green = [
        R["foliage"][0],   # 0: #0e2024 deep inter-lobe crevice
        R["foliage"][1],   # 1: #163428 under-dome shade
        R["foliage"][2],   # 2: #204c2c deep leaf shadow
        R["foliage"][3],   # 3: #2f6a36 rich highland leaf mid-dark
        R["lawn"][3],      # 4: #4b8c3c lush oak mid-green
        R["lawn"][4],      # 5: #5c9c3d sunlit Highland green
        R["moss"][4],      # 6: #98a85e warm Beodeul sunlit tuft (#94b353 match!)
        R["foliage"][6],   # 7: #a4d468 crisp top-left sunlit leaf crest
    ]

    # Authentic Beodeul horizontal-flaring oak trunk (y=42..61) + upper forked limbs
    draw_beodeul_trunk_base(buf, 31.5, 43, 61, half_w_top=3.8, half_w_flare=10.5, bark=bark, seed=601)
    draw_seg(buf, 30.5, 43.0, 19.0, 26.0, 2.8, 1.5, bark, seed=602, light_bias=0.06)
    draw_seg(buf, 31.0, 41.0, 28.0, 20.0, 2.5, 1.4, bark, seed=603, light_bias=0.03)
    draw_seg(buf, 32.5, 43.0, 45.0, 27.0, 2.8, 1.5, bark, seed=604, light_bias=-0.07)

    # 7 overlapping asymmetric 3/4 sunlit leaf domes (rich mid-greens + deep inter-dome pockets)
    domes = [
        (29.5, 13.5, 15.0, 10.0, +0.04),  # high sunlit north-west crown
        (45.5, 19.5, 13.0, 9.5,  -0.08),  # upper-east dome
        (16.0, 22.0, 13.0, 9.5,  +0.07),  # sunlit west dome
        (48.0, 32.5, 12.5, 9.0,  -0.14),  # shaded lower-east bough dome
        (18.5, 34.0, 12.5, 8.8,  +0.02),  # lower-west billowing bough
        (32.5, 28.5, 15.5, 10.5, +0.01),  # lush central hero dome
        (35.0, 38.5, 13.5, 7.8,  -0.09),  # lower-front skirt bough overhanging trunk top
    ]
    paint_canopy_domes(buf, domes, oak_green, seed=620, weeping=False)

    # Signature Beodeul branch glimpses peeking through deep inter-dome pockets!
    branch_peeks = [
        (22, 29, bark[5]), (23, 29, bark[3]), (23, 30, bark[2]), (24, 30, bark[1]),
        (29, 21, bark[4]), (30, 21, bark[2]), (30, 22, bark[1]),
        (41, 30, bark[3]), (42, 30, bark[1]), (41, 31, bark[2]),
    ]
    for bx, by, bc in branch_peeks:
        put_px(buf, bx, by, bc)
        if buf[by - 1, bx, 3] > 0:
            buf[by - 1, bx] = oak_green[0]

    # Mossy tufts nestled beside horizontal root flare
    moss_cols = [R["foliage"][1], R["foliage"][3], R["moss"][3], R["moss"][4]]
    draw_grass_tuft(buf, 24, 62, moss_cols)
    draw_grass_tuft(buf, 38, 62, moss_cols)

    return buf


# ---------------------------------------------------------------------------
# 7. wz-v4-nat-courtyard-hedge.png (48x32, 3x2)
# ---------------------------------------------------------------------------

def gen_courtyard_hedge() -> np.ndarray:
    buf = new_canvas(48, 32)
    # Matched directly to Beodeul's `bd-prop-hedge` (#94b353 top, #497f3c/#296535 mid, #104c2f/#063328/#071d1b front)!
    hedge_cols = [
        R["foliage"][0],   # 0: #0e2024 deep undercut / leaf pocket
        R["foliage"][1],   # 1: #163428 shaded front face dark
        R["foliage"][2],   # 2: #204c2c shaded front face mid
        R["foliage"][3],   # 3: #2f6a36 front upper / top dimple
        R["lawn"][3],      # 4: #4b8c3c lush boxwood green (#497f3c match)
        R["lawn"][4],      # 5: #5c9c3d sunlit boxwood top mid
        R["moss"][3],      # 6: #768644 warm olive top plane
        R["moss"][4],      # 7: #98a85e crisp sunlit top-left boxwood (#94b353 match!)
    ]

    curb_hi = R["stone"][6]       # #dcd4c4
    curb_top = R["stone"][5]      # #c4b8ac
    curb_face_hi = R["stone"][4]  # #aa9a94
    curb_face_mid = R["lane"][4]  # #969199
    curb_face_low = R["lane"][2]  # #85808d
    curb_mortar = R["lane"][0]    # #6f6a7c
    curb_dark = R["stone"][1]     # #4a3a52

    for py in range(20, 23):
        for px in range(2, 46):
            if py == 20 and (px == 2 or px == 45):
                continue
            if py == 20:
                buf[py, px] = curb_hi if px < 38 else curb_top
            elif py == 21:
                if 4 <= px <= 43:
                    buf[py, px] = R["soil"][1] if (px + py) % 3 else R["soil"][2]
                else:
                    buf[py, px] = curb_hi if px < 4 else curb_face_mid
            else:
                buf[py, px] = curb_hi if px < 32 else curb_top

    joints = {13, 24, 35}
    for py in range(23, 29):
        for px in range(2, 46):
            if py == 28 and (px == 2 or px == 45):
                continue
            if py == 28:
                buf[py, px] = curb_dark
            elif px == 2:
                buf[py, px] = curb_face_hi if py < 26 else curb_face_low
            elif px == 45:
                buf[py, px] = curb_dark
            elif py == 23:
                buf[py, px] = curb_mortar if px in joints else curb_face_low
            elif px in joints:
                buf[py, px] = curb_mortar
            else:
                grain = h2d(px // 2, py, 701)
                if py <= 25:
                    buf[py, px] = curb_face_hi if (px < 34 and grain > 0.35) else curb_face_mid
                else:
                    buf[py, px] = curb_face_mid if (px < 26 and grain > 0.55) else curb_face_low

    put_px(buf, 13, 26, R["moss"][2])
    put_px(buf, 13, 27, R["moss"][1])
    put_px(buf, 35, 27, R["moss"][2])
    put_px(buf, 5, 28, R["moss"][2])
    put_px(buf, 6, 27, R["moss"][3])
    put_px(buf, 41, 28, R["foliage"][2])

    for py in range(4, 22):
        for px in range(4, 44):
            top_ruff = 1 if h2d(px // 2, 0, 710) > 0.74 else 0
            side_ruff_l = 1 if h2d(0, py // 2, 711) > 0.76 else 0
            side_ruff_r = 1 if h2d(1, py // 2, 712) > 0.76 else 0

            if py == 4 and (px <= 5 + side_ruff_l or px >= 42 - side_ruff_r or top_ruff):
                continue
            if px < 4 + (side_ruff_l if py < 19 else 0) or px > 43 - (side_ruff_r if py < 19 else 0):
                continue

            cl = clump_noise(px, py, 720)
            if py <= 12:
                if py <= 5 or (px <= 5 and py <= 10):
                    ci = 7 if (px < 34 and cl > -0.15) else 6
                elif py == 12:
                    ci = 7 if (px + cl * 4 < 30 and px % 5 != 0) else 6
                else:
                    if (px // 3 + py // 2) % 4 == 0 and cl < -0.06:
                        ci = 4 if cl > -0.22 else 3
                    elif cl > 0.14:
                        ci = 7 if px < 28 else 6
                    else:
                        ci = 6 if px < 32 else 5
                buf[py, px] = hedge_cols[ci]
            else:
                rel_y = (py - 13) / 8.0
                arch_x = math.sin((px - 4) / 39.0 * 4.0 * math.pi)
                if py == 21:
                    ci = 0 if h2d(px, py, 730) > 0.25 else 1
                elif py == 13:
                    ci = 4 if (cl > 0.12 and px < 32) else (3 if cl > -0.15 else 2)
                else:
                    v = 0.42 - 0.26 * rel_y + 0.10 * arch_x + 0.22 * cl - (0.08 if px > 38 else 0.0)
                    if px >= 42:
                        ci = 0 if py > 16 else 1
                    else:
                        ci = int(round(np.clip(v, 0.02, 0.52) * 6))
                buf[py, px] = hedge_cols[ci]

    return buf


# ---------------------------------------------------------------------------
# 8. wz-v4-nat-lake-reeds-rock.png (32x32, 2x2)
# ---------------------------------------------------------------------------

def draw_reed_blade(
    buf: np.ndarray,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    bend_x: float,
    cols: Sequence[tuple[int, int, int, int]],
    thick_base: bool = True,
) -> None:
    steps = max(int(abs(y1 - y0) * 2.5), 8)
    mx = 0.5 * (x0 + x1) + bend_x
    my = 0.5 * (y0 + y1)
    for i in range(steps + 1):
        t = i / steps
        px = int(round((1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t ** 2 * x1))
        py = int(round((1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t ** 2 * y1))
        ci = min(len(cols) - 1, int(t * (len(cols) - 0.05)))
        put_px(buf, px, py, cols[ci])
        if thick_base and t < 0.42:
            put_px(buf, px + 1, py, cols[max(0, ci - 1)])


def draw_cattail_spike(buf: np.ndarray, bx: int, top_y: int, bot_y: int, lean: int = 0) -> None:
    for y in range(bot_y + 1, min(30, bot_y + 15)):
        sx = bx + (lean if y < bot_y + 5 else 0)
        put_px(buf, sx, y, R["foliage"][2] if y > bot_y + 6 else R["lawn"][3])
    put_px(buf, bx + lean, top_y - 2, R["straw"][5])
    put_px(buf, bx + lean, top_y - 1, R["straw"][3])
    for y in range(top_y, bot_y + 1):
        sx = bx + lean
        if y == top_y:
            put_px(buf, sx, y, R["earth"][3])
            put_px(buf, sx + 1, y, R["wood"][3])
        elif y == bot_y:
            put_px(buf, sx, y, R["wood"][2])
            put_px(buf, sx + 1, y, R["darkwood"][2])
        else:
            put_px(buf, sx, y, R["wood"][4] if y < (top_y + bot_y) // 2 else R["wood"][3])
            put_px(buf, sx + 1, y, R["wood"][2] if y < (top_y + bot_y) // 2 else R["darkwood"][2])


def gen_lake_reeds_rock() -> np.ndarray:
    buf = new_canvas(32, 32)

    # Vivid Highland sedge ramp with dark base & bright sunlit blades so reeds stand out crisply on #4c723e grass!
    reed_green = [
        R["foliage"][0],   # #0e2024 base shadow
        R["foliage"][1],   # #163428 dark lower stalk
        R["foliage"][3],   # #2f6a36 mid stalk
        R["lawn"][4],      # #5c9c3d sunlit sedge
        R["moss"][4],      # #98a85e bright reed blade
        R["straw"][4],     # #cabe7c golden sun-tipped reed apex
    ]

    back_reeds = [
        (16, 27, 14, 5,  -1.2, True),
        (18, 27, 19, 2,   0.8, True),
        (20, 27, 24, 4,   1.5, True),
        (22, 28, 28, 7,   1.8, True),
        (24, 28, 30, 12,  1.6, True),
        (25, 28, 30, 17,  1.4, False),
        (14, 26, 10, 8,  -1.4, False),
        (6,  25, 2,  10, -1.2, True),
        (8,  25, 5,  7,  -0.8, True),
    ]
    for x0, y0, x1, y1, bend, tb in back_reeds:
        draw_reed_blade(buf, x0, y0, x1, y1, bend, reed_green, thick_base=tb)

    draw_cattail_spike(buf, 20, 5, 10, lean=1)
    draw_cattail_spike(buf, 25, 9, 14, lean=1)

    slate = [
        R["kuro"][1],      # 0: #201e30 deep fracture / base crevice
        R["tarmac"][0],    # 1: #2a2838 dark slate shadow
        R["tarmac"][1],    # 2: #3a3848 shaded lower-right facet
        R["tarmac"][3],    # 3: #4c4a5a mid-dark slate plane
        R["tarmac"][5],    # 4: #615f6e mid slate facet
        R["lane"][1],      # 5: #7c7786 upper-mid cool slate
        R["kuro"][6],      # 6: #949aa2 sunlit slate facet
        R["lane"][5],      # 7: #a09ba1 crisp sunlit facet ridge
    ]

    # Substantial 3/4 faceted Highland Grey-Slate Boulder (`x=2..22, y=11..29`)
    boulder_mask = np.zeros((32, 32), dtype=bool)
    for py in range(11, 30):
        for px in range(2, 23):
            nx = (px - 12.0) / 10.2
            ny = (py - 21.2) / 9.2
            ny_adj = ny * 1.34 if ny > 0.22 else ny
            ang = math.atan2(ny_adj, nx)
            facet_cut = 0.08 * math.cos(ang * 3.0 - 0.6) - 0.06 * abs(math.sin(ang * 2.0 + 0.4))
            if nx * nx + ny_adj * ny_adj <= (0.96 + facet_cut) ** 2:
                boulder_mask[py, px] = True

    for py in range(11, 30):
        for px in range(2, 23):
            if not boulder_mask[py, px]:
                continue
            is_bot = (py + 1 >= 32) or not boulder_mask[py + 1, px]
            is_right = (px + 1 >= 32) or not boulder_mask[py, px + 1]
            is_top = (py - 1 < 0) or not boulder_mask[py - 1, px]

            ridge_top = abs((py - 17.5) - 0.28 * (px - 10.5)) < 0.75 and 4 <= px <= 18
            ridge_mid = abs((px - 14.0) - 0.35 * (py - 18.0)) < 0.65 and py >= 17
            crack = (px - py == -5) and 15 <= px <= 20

            tex = (h2d(px // 2, py // 2, 810) - 0.5) * 0.6
            if is_bot:
                ci = 0 if px > 8 else 1
            elif is_right and py > 17:
                ci = 1
            elif crack:
                ci = 0
            elif ridge_top and px <= 16:
                ci = 7
            elif ridge_mid and py <= 24:
                ci = 6
            elif py < 17.5 + 0.28 * (px - 10.5) and px < 17:
                ci = 7 if (is_top and px < 13) else (6 if tex > -0.1 else 5)
            elif px < 14.0 + 0.35 * (py - 18.0):
                ci = 5 if (py < 21 and tex > 0.0) else (4 if py < 26 else 3)
            else:
                ci = 3 if (py < 20 and tex > 0.05) else (2 if py < 26 else 1)
            buf[py, px] = slate[ci]

    # Lush Highland Moss Cushion draped across the boulder's upper-left crown (like bd-pick-dungeon-theme-mossy-boulder!)
    moss_cap = [R["foliage"][0], R["foliage"][2], R["lawn"][3], R["moss"][3], R["moss"][4], R["foliage"][6]]
    for py in range(10, 18):
        for px in range(4, 17):
            nx = (px - 10.2) / 6.0
            ny = (py - 13.8) / 3.3
            ruff = 0.18 * math.sin(px * 1.1) + 0.12 * clump_noise(px, py, 820)
            if nx * nx + ny * ny <= (0.95 + ruff) ** 2 and (boulder_mask[min(31, py + 1), px] or boulder_mask[py, px]):
                lit = 0.64 - 0.24 * nx - 0.30 * ny + 0.15 * clump_noise(px, py, 821)
                if py >= 16 and ny > 0.30:
                    ci = 0 if px > 11 else 1
                else:
                    ci = int(round(np.clip(lit, 0.22, 0.94) * (len(moss_cap) - 1)))
                buf[py, px] = moss_cap[ci]

    # Secondary smaller lakeside cobble tucked at bottom-right (`x=19..28, y=23..29`)
    for py in range(23, 30):
        for px in range(19, 28):
            nx = (px - 23.2) / 4.3
            ny = (py - 26.5) / 3.1
            if nx * nx + ny * ny <= 1.0:
                if py == 29 or px == 27:
                    ci = 0
                elif py <= 24 and px <= 23:
                    ci = 6
                elif px <= 23:
                    ci = 4
                else:
                    ci = 2
                buf[py, px] = slate[ci]

    draw_reed_blade(buf, 17, 29, 19, 20, 0.5, reed_green[:5], thick_base=False)
    draw_reed_blade(buf, 27, 29, 30, 21, 0.8, reed_green[:5], thick_base=False)
    draw_grass_tuft(buf, 8,  30, [R["foliage"][0], R["foliage"][2], R["lawn"][4], R["moss"][4]])
    draw_grass_tuft(buf, 18, 30, [R["foliage"][0], R["foliage"][2], R["lawn"][4], R["moss"][4]])

    return buf


# ---------------------------------------------------------------------------
# Verification & Preview Sheet Builder
# ---------------------------------------------------------------------------

TARGETS = [
    ("wz-v2-nat-forbidden-pine.png",  (48, 64), "grass", gen_forbidden_pine),
    ("wz-v2-nat-whomping-willow.png", (64, 64), "grass", gen_whomping_willow),
    ("wz-v2-nat-pumpkin-patch.png",   (48, 32), "grass", gen_pumpkin_patch),
    ("wz-v4-nat-snow-pine.png",       (48, 64), "snow",  gen_snow_pine),
    ("wz-v4-nat-snow-pine-small.png", (32, 48), "snow",  gen_snow_pine_small),
    ("wz-v4-nat-highland-oak.png",    (64, 64), "grass", gen_highland_oak),
    ("wz-v4-nat-courtyard-hedge.png", (48, 32), "grass", gen_courtyard_hedge),
    ("wz-v4-nat-lake-reeds-rock.png", (32, 32), "grass", gen_lake_reeds_rock),
]


def assert_clean_sprite(name: str, buf: np.ndarray, expected_wh: tuple[int, int]) -> None:
    h, w, c = buf.shape
    assert c == 4, f"{name}: expected RGBA"
    assert (w, h) == expected_wh, f"{name}: expected {expected_wh}, got {(w, h)}"
    alphas = set(int(a) for a in np.unique(buf[..., 3]))
    assert alphas.issubset({0, 255}), f"{name}: binary alpha violation: {alphas}"
    opaque = buf[buf[..., 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite"
    uniq_rgb = {tuple(int(v) for v in row) for row in np.unique(opaque, axis=0)}
    assert (0, 0, 0) not in uniq_rgb, f"{name}: pure #000000 pixel found!"
    bad = uniq_rgb - ALLOWED_RGB
    assert not bad, f"{name}: palette violations: {bad}"


def render_preview_sheet(out_path: Path) -> None:
    """Render 2x preview sheet `_sheet.png`: green nature on #4c723e grass, snow pines on #d8dce4 snow."""
    grass_bg = (0x4C, 0x72, 0x3E, 255)
    snow_bg = (0xD8, 0xDC, 0xE4, 255)

    sheet_w, sheet_h = 680, 360
    sheet = Image.new("RGBA", (sheet_w, sheet_h), grass_bg)
    snow_panel_x = 460
    sheet.paste(Image.new("RGBA", (sheet_w - snow_panel_x, sheet_h), snow_bg), (snow_panel_x, 0))

    draw = ImageDraw.Draw(sheet)
    draw.line([(snow_panel_x, 0), (snow_panel_x, sheet_h)], fill=(42, 40, 56, 255), width=2)

    layout = [
        ("wz-v2-nat-forbidden-pine.png",  24,  28, False),
        ("wz-v2-nat-whomping-willow.png", 156, 28, False),
        ("wz-v4-nat-highland-oak.png",    308, 28, False),
        ("wz-v2-nat-pumpkin-patch.png",   24,  214, False),
        ("wz-v4-nat-courtyard-hedge.png", 164, 214, False),
        ("wz-v4-nat-lake-reeds-rock.png", 320, 214, False),
        ("wz-v4-nat-snow-pine.png",       518, 28,  True),
        ("wz-v4-nat-snow-pine-small.png", 534, 210, True),
    ]

    font = ImageFont.load_default()
    draw.text((16, 6), "Highland Grass (#4c723e) - 2x Nearest", fill=(246, 234, 216, 255), font=font)
    draw.text((snow_panel_x + 14, 6), "Hogsmeade Snow (#d8dce4) - 2x", fill=(42, 40, 56, 255), font=font)

    for fname, sx, sy, is_snow in layout:
        im = Image.open(OUT_DIR / fname).convert("RGBA")
        im2 = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        sheet.alpha_composite(im2, (sx, sy))
        lbl = fname.replace(".png", "").replace("wz-v2-nat-", "").replace("wz-v4-nat-", "")
        tcol = (42, 40, 56, 255) if is_snow else (246, 234, 216, 255)
        draw.text((sx, sy + im2.height + 4), f"{lbl} ({im.width}x{im.height})", fill=tcol, font=font)

    sheet.save(out_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Wave 3A outdoor nature sprites")
    parser.add_argument("--sheet", action="store_true", help="Also render 2x _sheet.png preview")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for fname, wh, _bg, fn in TARGETS:
        buf = fn()
        assert_clean_sprite(fname, buf, wh)
        out_file = OUT_DIR / fname
        Image.fromarray(buf, mode="RGBA").save(out_file)
        print(f"Generated {fname:34s} {wh[0]:2d}x{wh[1]:<2d}")

    if args.sheet:
        sheet_path = OUT_DIR / "_sheet.png"
        render_preview_sheet(sheet_path)
        print(f"Rendered 2x preview sheet -> {sheet_path}")


if __name__ == "__main__":
    main()
