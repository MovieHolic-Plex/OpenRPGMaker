#!/usr/bin/env python3
"""
Wave 1 Ambient Pixel-Art Strip Generator (w1: 버들항 · 아틀라스 실내 — 19 assets).

Rules enforced:
  1. Frame 0 is 100% byte-identical to origPng.
  2. Frames 1..N-1 strictly use binary alpha (0 or 255) and introduce 0 pure-black (#000000) pixels.
  3. Semi-transparent cast shadows present in origPng are converted on frames 1..N-1 via static
     Bayer ordered dithering proportional to original alpha so shadow density stays steady & flicker-free.
  4. Each of the 19 sprites has a bespoke, physics-driven pixel-art cyclic motion (phase t = f / N)
     anchored directly to Frame 0's exact tonal distribution and silhouette weight so Frame 0 -> Frame 1
     and Frame N-1 -> Frame 0 loop seamlessly with zero pop or cheap flicker.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
MANIFEST_PATH = HERE / "wave1_manifest.json"


def hex_rgba(h: str, a: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def rgb_hex(px_val: tuple[int, int, int, int]) -> str:
    return f"#{px_val[0]:02x}{px_val[1]:02x}{px_val[2]:02x}"


BAYER2 = ((0, 2), (3, 1))
BAYER4 = (
    (0, 8, 2, 10),
    (12, 4, 14, 6),
    (3, 11, 1, 9),
    (15, 7, 13, 5),
)


def make_clean_base_frame(orig: Image.Image) -> Image.Image:
    """Copy orig and convert any 0 < alpha < 255 shadow pixels to clean static Bayer binary alpha."""
    w, h = orig.size
    fr = orig.copy()
    px = fr.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if 0 < a < 255:
                thresh = max(1, min(3, round(a * 4 / 255.0)))
                if BAYER2[y & 1][x & 1] < thresh:
                    if (r, g, b) == (0, 0, 0):
                        r, g, b = 12, 14, 20
                    px[x, y] = (r, g, b, 255)
                else:
                    px[x, y] = (0, 0, 0, 0)
    return fr


def ramp_pick(ramp: list[tuple[int, int, int, int]], v: float) -> tuple[int, int, int, int]:
    idx = int(round(max(0.0, min(1.0, v)) * (len(ramp) - 1)))
    return ramp[idx]


# ---------------------------------------------------------------------------
# 00. atlas_biome_interior__hand-interior_indoor_fountain (32x48, 12f)
#     Vertical falling water curtains anchored to origPng's column tones +
#     mid-blue basin with gentle expanding concentric ripples (no barber-pole slant!).
# ---------------------------------------------------------------------------
def anim_indoor_fountain(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    water_ranks = ["#234a66", "#366d93", "#4a90c0", "#81b5d5", "#b8daea", "#f0ffff"]
    water_set = set(water_ranks)
    ramp = [hex_rgba(c) for c in water_ranks]

    # 1) Vertical water curtains (x=11..13 left, x=18..20 right, y=6..24):
    #    Scroll orig's vertical water highlights downward along each column so f=0 matches naturally!
    for xs, ph in (((11, 12, 13), 0.0), ((18, 19, 20), 0.25)):
        for x in xs:
            col_orig = [opx[x, y] for y in range(6, 25)]
            L = len(col_orig)
            shift = int(round(t * 12))
            for i, y in enumerate(range(6, 25)):
                r0, g0, b0, a0 = col_orig[i]
                if x in (11, 20) and 8 <= y <= 18:
                    # Subtle 1px outer-edge droplet beading along vertical edge
                    bead = math.sin(2 * math.pi * (y / 6.0 - t * 2.0 + ph))
                    if bead < -0.68:
                        px[x, y] = (0, 0, 0, 0)
                    elif bead > 0.55:
                        px[x, y] = hex_rgba("#81b5d5")
                    else:
                        px[x, y] = hex_rgba("#4a90c0")
                elif a0 == 255 and rgb_hex((r0, g0, b0, a0)) in water_set:
                    # Sample shifted vertical streak from same column + smooth crest pulse
                    src_px = col_orig[(i - shift) % L]
                    sh = rgb_hex(src_px)
                    base_idx = water_ranks.index(sh) if sh in water_set else 3
                    pulse = math.sin(2 * math.pi * (y / 8.0 - t * 2.0 + ph))
                    delta = 1 if (pulse > 0.65 and base_idx < 5) else (-1 if (pulse < -0.65 and base_idx > 2) else 0)
                    px[x, y] = ramp[base_idx + delta]

    # 2) Basin water ripples anchored to origPng's bright #4a90c0/#81b5d5 palette balance (y=25..38)
    cx, cy = 15.5, 29.0
    for y in range(25, 39):
        for x in range(3, 29):
            r0, g0, b0, a0 = opx[x, y]
            h0 = rgb_hex((r0, g0, b0, a0))
            if a0 != 255 or h0 not in water_set:
                continue
            # Keep outer basin dark shadow border (#234a66, #366d93) steady!
            if h0 in ("#234a66", "#366d93"):
                continue
            dist = math.hypot((x - cx) / 1.45, y - cy)
            if dist < 2.2:
                # Splash foam at column base
                sp = math.sin(2 * math.pi * (t * 2.0 + x * 0.25 + y * 0.15))
                px[x, y] = ramp[5] if sp > 0.35 else (ramp[4] if sp > -0.35 else ramp[3])
            else:
                # Outward expanding concentric bright wave crests on #4a90c0 base
                wave = math.sin(2 * math.pi * (dist / 3.4 - t))
                wave2 = 0.35 * math.sin(2 * math.pi * (dist / 2.2 - t * 2.0 + 0.2))
                w = wave + wave2
                if w > 0.72 and dist < 6.2:
                    px[x, y] = ramp[4]  # #b8daea ripple crest
                elif w > 0.22:
                    px[x, y] = ramp[3]  # #81b5d5 light water
                else:
                    px[x, y] = ramp[2]  # #4a90c0 mid-blue pool base
    return fr


# ---------------------------------------------------------------------------
# 01. beodeul_city__bd-dgn-sunken-fountain (48x48, 12f)
#     12/12 unique frames, vertical streams (no barber-pole twist on center stream),
#     and subtle 3-source concentric interference ripples on #4a929a pool base.
# ---------------------------------------------------------------------------
def anim_sunken_fountain(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    stream_ramp = [hex_rgba(c) for c in ("#4a929a", "#84c3bc", "#c8ece0", "#f4f2ea")]
    pool_set = {"#1c4a55", "#296b6f", "#3d6a6d", "#4a929a", "#84c3bc", "#c8ece0"}

    # 1) Left (x=12) and right (x=35) vertical streams (y=14..27)
    for y in range(14, 28):
        for sx, ph in ((12, 0.0), (35, 0.37)):
            w = 0.65 * math.sin(2 * math.pi * (y / 5.0 - t * 2.0 + ph)) + 0.35 * math.cos(2 * math.pi * (y / 9.0 - t))
            px[sx, y] = ramp_pick(stream_ramp, 0.56 + 0.40 * w)

    # Center double-px stream (x=23..24, y=18..29): keep x=23 bright & x=24 pale like origPng!
    for y in range(18, 30):
        w = 0.65 * math.sin(2 * math.pi * (y / 5.0 - t * 2.0 + 0.15)) + 0.35 * math.sin(2 * math.pi * (y / 8.0 - t))
        px[23, y] = hex_rgba("#c8ece0") if w > 0.2 else hex_rgba("#84c3bc")
        px[24, y] = hex_rgba("#f4f2ea") if w > 0.45 else hex_rgba("#c8ece0")

    # 2) Pool water surface ripples (y=24..33, x=8..39)
    impacts = ((12.0, 27.5, 0.0, 1.0), (23.5, 29.5, 0.33, 1.0), (35.0, 27.5, 0.61, 1.0))
    for y in range(24, 34):
        for x in range(8, 40):
            if 21 <= x <= 26 and y <= 28:
                continue
            r0, g0, b0, a0 = opx[x, y]
            h0 = rgb_hex((r0, g0, b0, a0))
            if a0 != 255 or h0 not in pool_set:
                continue
            if h0 in ("#1c4a55", "#3d6a6d", "#296b6f") and (x <= 11 or x >= 36 or y <= 25):
                continue

            best_crest = -1.0
            min_d = 99.0
            for ix, iy, ph, _ in impacts:
                d = math.hypot((x - ix) / 1.35, y - iy)
                min_d = min(min_d, d)
                # Primary ring expands 0.5 -> 5.2 once per 12f; secondary harmonic twice per 12f
                r1 = ((t + ph) % 1.0) * 4.8 + 0.5
                r2 = ((t + ph + 0.5) % 1.0) * 4.8 + 0.5
                c1 = (1.0 - abs(d - r1) / 0.75) * max(0.0, 1.0 - d / 6.0)
                c2 = (1.0 - abs(d - r2) / 0.75) * max(0.0, 1.0 - d / 6.0)
                best_crest = max(best_crest, c1, c2)

            if min_d < 1.35:
                sp = math.sin(2 * math.pi * (t * 2.0 + x * 0.2))
                px[x, y] = hex_rgba("#c8ece0") if sp > -0.2 else hex_rgba("#84c3bc")
            elif best_crest > 0.45:
                px[x, y] = hex_rgba("#c8ece0")
            elif best_crest > 0.12:
                px[x, y] = hex_rgba("#84c3bc")
            else:
                px[x, y] = hex_rgba("#4a929a")
    return fr


# ---------------------------------------------------------------------------
# 02. beodeul_city__bd-obj-ruin-fountain (32x32, 12f)
# ---------------------------------------------------------------------------
def anim_ruin_fountain(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    c_bright = hex_rgba("#e6f0fa")
    c_light = hex_rgba("#a7d4db")
    c_mid = hex_rgba("#3fa2ae")
    c_damp = hex_rgba("#797a84")

    if f in (2, 3, 4):
        px[15, 4] = c_light if f == 3 else c_damp
    elif f in (8, 9):
        px[14, 4] = c_damp

    puddle_base = {
        (22, 16): c_light,
        (23, 16): c_light,
        (21, 17): c_mid,
        (22, 17): c_light,
    }
    for (qx, qy), col in puddle_base.items():
        px[qx, qy] = col

    if f == 1:
        px[22, 7] = c_mid
    elif f == 2:
        px[22, 7] = c_light
    elif f == 3:
        px[22, 7] = c_bright
        px[22, 8] = c_light
    elif f == 4:
        px[22, 9] = c_mid
        px[22, 10] = c_bright
    elif f == 5:
        px[22, 11] = c_light
        px[22, 12] = c_bright
    elif f == 6:
        px[22, 13] = c_light
        px[22, 14] = c_bright
    elif f == 7:
        px[22, 15] = c_bright
        px[22, 16] = c_bright
    elif f == 8:
        px[22, 16] = c_bright
        px[23, 16] = c_bright
        px[21, 15] = c_light
        px[24, 15] = c_light
        px[22, 17] = c_mid
    elif f == 9:
        px[21, 16] = c_bright
        px[24, 16] = c_bright
        px[22, 15] = c_light
        px[23, 17] = c_light
        px[22, 16] = c_mid
        px[23, 16] = c_mid
    elif f == 10:
        px[20, 16] = c_light
        px[25, 16] = c_light
        px[21, 17] = c_bright
        px[24, 17] = c_light
        px[22, 16] = c_light
        px[23, 16] = c_mid
    elif f == 11:
        px[22, 16] = c_bright
        px[23, 16] = c_light
        px[21, 17] = c_mid

    ivy_ranks = ["#143a27", "#366324", "#4b8232", "#6f9a43"]
    ivy_set = set(ivy_ranks)
    ivy_ramp = [hex_rgba(c) for c in ivy_ranks]
    for y in range(12, 26):
        for x in range(1, 6):
            r0, g0, b0, a0 = opx[x, y]
            h0 = rgb_hex((r0, g0, b0, a0))
            if a0 == 255 and h0 in ivy_set:
                idx0 = ivy_ranks.index(h0)
                w = math.sin(2 * math.pi * (t + y * 0.09 - x * 0.12))
                shift = 1 if (w > 0.68 and idx0 < 3) else (-1 if (w < -0.72 and idx0 > 0) else 0)
                px[x, y] = ivy_ramp[idx0 + shift]
    return fr


# ---------------------------------------------------------------------------
# 03. beodeul_city__bd-obj-tiered-fountain (48x48, 12f)
# ---------------------------------------------------------------------------
def anim_tiered_fountain(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    water_set = {"#21584e", "#3e84b8", "#3fa2ae", "#a7d4db", "#e6f0fa"}
    stream_ramp = [hex_rgba(c) for c in ("#3e84b8", "#3fa2ae", "#a7d4db", "#e6f0fa")]
    pool_ramp = [hex_rgba(c) for c in ("#21584e", "#3e84b8", "#3fa2ae", "#a7d4db", "#e6f0fa")]

    crest = math.sin(2 * math.pi * t * 2.0)
    if crest > 0.25:
        px[21, 2] = hex_rgba("#a7d4db")
        px[26, 2] = hex_rgba("#a7d4db")
        px[22, 1] = hex_rgba("#e6f0fa")
    else:
        px[22, 1] = hex_rgba("#a7d4db")
        px[25, 1] = hex_rgba("#e6f0fa")

    for y in (6, 7):
        for x in range(16, 32):
            r0, g0, b0, a0 = opx[x, y]
            if a0 == 255 and rgb_hex((r0, g0, b0, a0)) in water_set:
                d = abs(x - 23.5)
                w = math.sin(2 * math.pi * (d / 3.5 - t * 2.0))
                px[x, y] = ramp_pick(pool_ramp, 0.50 + 0.38 * w)

    streams = ((14, 9, 24, 0.0), (18, 12, 29, 0.25), (29, 12, 29, 0.55), (33, 9, 24, 0.80))
    for sx, y0, y1, ph in streams:
        for y in range(y0, y1):
            w = math.sin(2 * math.pi * (y / 4.0 - t * 2.0 + ph))
            px[sx, y] = ramp_pick(stream_ramp, 0.52 + 0.46 * w)

    centers = ((14.0, 25.0, 0.0), (18.0, 30.0, 0.25), (29.0, 30.0, 0.55), (33.0, 25.0, 0.80))
    for y in range(21, 36):
        for x in range(5, 43):
            if 20 <= x <= 27 and y <= 27:
                continue
            if (x in (14, 33) and y < 24) or (x in (18, 29) and y < 29):
                continue
            r0, g0, b0, a0 = opx[x, y]
            h0 = rgb_hex((r0, g0, b0, a0))
            if a0 != 255 or h0 not in water_set or h0 == "#21584e":
                continue

            best_ring = -1.0
            min_d = 99.0
            for cx, cy, ph in centers:
                d = math.hypot((x - cx) / 1.35, y - cy)
                min_d = min(min_d, d)
                # Phase-locked so at t->0/1 ring radius aligns near origPng's static ring r≈1.4!
                r_wave = ((t + ph) % 1.0) * 2.8 + 1.0
                ring_closeness = 1.0 - abs(d - r_wave) / 0.80
                if ring_closeness > best_ring and d < 4.0:
                    best_ring = ring_closeness

            if min_d < 0.75:
                v = 0.78 + 0.20 * math.sin(2 * math.pi * (t * 2.0 + x * 0.2))
            elif best_ring > 0.15:
                v = 0.34 + 0.62 * best_ring
            else:
                bg_wave = math.sin(2 * math.pi * ((x * 0.09 + y * 0.14) - t))
                v = 0.28 + 0.10 * bg_wave
            px[x, y] = ramp_pick(pool_ramp, max(0.25, min(0.98, v)))
    return fr


# ---------------------------------------------------------------------------
# 04. beodeul_city__bd-obj-signal-beacon (32x48, 12f)
# ---------------------------------------------------------------------------
def anim_signal_beacon(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    fire_ramp = [
        hex_rgba("#845c1f"),
        hex_rgba("#9b7708"),
        hex_rgba("#b77541"),
        hex_rgba("#cf9558"),
        hex_rgba("#bca860"),
        hex_rgba("#e8b672"),
        hex_rgba("#f6d498"),
    ]

    for y in range(0, 8):
        for x in range(10, 22):
            px[x, y] = (0, 0, 0, 0)

    for y in range(1, 8):
        u = (7.0 - y) / 6.2
        sway = 1.10 * math.sin(2 * math.pi * (t - u * 0.55)) + 0.40 * math.sin(4 * math.pi * (t - u * 0.3))
        cx = 15.5 + sway * (0.35 + 0.65 * u)
        half_w = max(0.0, 3.7 * (1.0 - 0.76 * (u ** 1.15)) + 0.50 * math.cos(2 * math.pi * (t * 2.0 - u)))
        for x in range(10, 22):
            dist = abs(x - cx)
            tongue = 0.42 * math.sin(2 * math.pi * (x * 0.33 + t * 2.0 - u * 0.8))
            eff_w = half_w + tongue * (1.0 - u * 0.5)
            if dist <= eff_w and not (y == 1 and dist > 0.9):
                core = 1.0 - (dist / max(0.8, eff_w))
                heat = core * (1.0 - 0.30 * u) + 0.12 * math.sin(2 * math.pi * (t * 2.0 + y * 0.2))
                px[x, y] = ramp_pick(fire_ramp, max(0.08, min(1.0, heat)))

    for sp_idx, (bx, ph) in enumerate(((14.0, 0.0), (17.0, 0.5))):
        age = (t + ph) % 1.0
        sy = int(round(4.0 - age * 4.2))
        sx = int(round(bx + math.sin(2 * math.pi * (age + sp_idx * 0.3)) * 1.3))
        if 0 <= sy <= 3 and 11 <= sx <= 20 and px[sx, sy][3] == 0:
            px[sx, sy] = hex_rgba("#f6d498") if age < 0.45 else hex_rgba("#cf9558")

    crib_fire_cols = {"#845c1f", "#9b7708", "#bca860", "#e8b672", "#f6d498", "#cf9558"}
    for y in list(range(12, 16)) + list(range(20, 24)) + list(range(28, 32)):
        for x in range(12, 20):
            r0, g0, b0, a0 = opx[x, y]
            if a0 == 255 and rgb_hex((r0, g0, b0, a0)) in crib_fire_cols:
                draft = math.sin(2 * math.pi * (y / 5.0 + t * 2.0 + x * 0.15))
                px[x, y] = ramp_pick(fire_ramp, 0.52 + 0.42 * draft)

    px[28, 19] = hex_rgba("#e8b672") if f % 2 == 0 else hex_rgba("#cf9558")
    px[29, 19] = hex_rgba("#bca860") if f % 3 != 0 else hex_rgba("#9b7708")
    if f % 4 in (1, 2):
        px[28 + (f % 2), 18] = hex_rgba("#f6d498")
    px[28, 22] = hex_rgba("#f6d498") if f % 3 == 0 else hex_rgba("#e8b672")
    return fr


# ---------------------------------------------------------------------------
# 05. beodeul_city__bd-pick-riverside-mill-waterwheel (48x64, 12f)
#     Preserves the dark 3D back-wheel rim depth AND scrolls origPng's exact
#     diagonal tailrace foam bands cleanly so Frame 0 -> Frame 1 has zero style jump!
# ---------------------------------------------------------------------------
def anim_mill_waterwheel(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    foam_set = {"#144a50", "#20706c", "#3c9888", "#6cbca0", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4", "#fcfaf4"}

    # 1) Top wooden aqueduct water current (x=2..27, y=2..3)
    for x in range(2, 28):
        src_x = 2 + ((x - 2 - f) % 5)  # orig repeats every 5px ('8aaa8')!
        px[x, 2] = opx[src_x, 2]
        px[x, 3] = opx[src_x, 3]

    # 2) Rotating waterwheel spokes & paddle rim around hub (cx=21.0, cy=28.0)
    cx, cy = 21.0, 28.0
    dtheta = (math.pi / 4.0) * t

    def is_foreground_mask(x: int, y: int) -> bool:
        if math.hypot(x - cx, y - cy) <= 3.7:
            return True
        if x >= 40 or (x >= 38 and 26 <= y <= 31):
            return True
        if y >= 43 or (x <= 6 and y >= 39):
            return True
        if y >= 30 and x <= 18 and 46 <= (x + y) <= 50:
            return True
        if y >= 29 and x >= 24:
            line_x = 24.0 + (y - 29.5) * 1.18
            if abs(x - line_x) <= 1.65:
                return True
        return False

    wood_hi = hex_rgba("#d2ac78")
    wood_lt = hex_rgba("#b88e5c")
    wood_md = hex_rgba("#7e5536")
    wood_dk = hex_rgba("#4a2e2c")
    wood_sh = hex_rgba("#331e22")
    wood_dp = hex_rgba("#22141c")
    wood_bk = hex_rgba("#140c14")

    for y in range(11, 44):
        for x in range(4, 39):
            if is_foreground_mask(x, y):
                continue
            # Offset back-wheel 3D depth (+2.5px right, +0.8px down) just like origPng!
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            r_back = math.hypot(x - (cx + 2.4), y - (cy + 0.6))
            if r < 3.7 or (r > 17.3 and r_back > 16.5):
                continue

            light = (-dx * 0.72 - dy * 0.69) / max(1.0, r)
            ang = math.atan2(dy, dx)
            rot_ang = ang - dtheta
            spoke_period = math.pi / 4.0
            spoke_phase = ((rot_ang + spoke_period * 0.5) % spoke_period) - spoke_period * 0.5
            perp_dist = abs(spoke_phase) * r

            on_outer_paddle = (16.0 <= r <= 17.2) and (abs(spoke_phase) < 0.14)
            on_rim = 12.6 <= r < 16.0
            on_inner_ring = 8.0 <= r <= 9.6
            on_spoke = (3.7 <= r < 13.0) and (perp_dist <= 0.88)

            # Back-wheel 3D rim & back spokes for rich depth matching origPng
            ang_b = math.atan2(y - (cy + 0.6), x - (cx + 2.4)) - dtheta
            sp_b = ((ang_b + spoke_period * 0.5) % spoke_period) - spoke_period * 0.5
            on_back_rim = 12.6 <= r_back <= 16.2
            on_back_spoke = (4.0 <= r_back < 13.0) and (abs(sp_b) * r_back <= 0.80)

            if on_outer_paddle:
                px[x, y] = wood_lt if light > 0.1 else wood_dp
            elif on_rim:
                bucket_pos = (rot_ang % spoke_period) / spoke_period
                is_divider = bucket_pos < 0.18 or bucket_pos > 0.86
                if r >= 15.1 or r <= 13.3:
                    px[x, y] = wood_dk if light > 0.1 else wood_bk
                elif is_divider:
                    px[x, y] = wood_sh if light > -0.1 else wood_bk
                else:
                    if light > 0.45:
                        px[x, y] = wood_hi if bucket_pos < 0.55 else wood_lt
                    elif light > 0.08:
                        px[x, y] = wood_lt if bucket_pos < 0.55 else wood_md
                    elif light > -0.28:
                        px[x, y] = wood_md if bucket_pos < 0.5 else wood_sh
                    else:
                        px[x, y] = wood_dp
            elif on_spoke:
                if light > 0.25:
                    px[x, y] = wood_lt if perp_dist < 0.45 else wood_md
                elif light > -0.25:
                    px[x, y] = wood_md if perp_dist < 0.45 else wood_dk
                else:
                    px[x, y] = wood_sh if perp_dist < 0.45 else wood_dp
            elif on_inner_ring:
                px[x, y] = wood_md if light > 0.05 else wood_sh
            elif on_back_rim or on_back_spoke:
                px[x, y] = wood_dp if x < 31 else wood_bk
            else:
                px[x, y] = (0, 0, 0, 0)

    # 3) Falling water jet from flume lip (27, 3) onto wheel & right-side droplets
    for step in range(18):
        u = step / 17.0
        wx = int(round(27.5 + 8.5 * u))
        wy = int(round(3.0 + 14.5 * (u ** 1.35)))
        if 0 <= wx < 40 and 0 <= wy < 44 and not is_foreground_mask(wx, wy):
            w = math.sin(2 * math.pi * (step / 4.5 - t * 3.0))
            px[wx, wy] = hex_rgba("#fcfaf4") if w > 0.05 else hex_rgba("#86b8c8")
            if w > 0.42 and wx + 1 < 40 and not is_foreground_mask(wx + 1, wy):
                px[wx + 1, wy] = hex_rgba("#c4e0e4")

    for k in range(6):
        prog = (t * 2.0 + k / 6.0) % 1.0
        ang = -0.45 + prog * 1.35
        sx = int(round(cx + 16.8 * math.cos(ang)))
        sy = int(round(cy + 16.8 * math.sin(ang)))
        if 34 <= sx <= 39 and 17 <= sy <= 42 and not is_foreground_mask(sx, sy):
            px[sx, sy] = hex_rgba("#fcfaf4") if prog < 0.5 else hex_rgba("#86b8c8")

    # 4) Tailrace foam (y=44..53, x=7..40): scroll origPng's 8px-periodic diagonal foam bands!
    #    Notice in origPng rows 46..51, the diagonal foam stripes ('8888aiii') have an ~8px horizontal period!
    shift_foam = int(round(t * 8.0))
    for y in range(44, 54):
        foam_xs = [x for x in range(7, 41) if opx[x, y][3] == 255 and rgb_hex(opx[x, y]) in foam_set]
        if len(foam_xs) >= 4:
            L = len(foam_xs)
            for idx_x, x in enumerate(foam_xs):
                # Scroll foam pattern leftwards (with wheel bottom motion!) along the exact foam silhouette
                src_x = foam_xs[(idx_x + shift_foam) % L]
                px[x, y] = opx[src_x, y]

    # Side water chutes (x=2..6 and x=41..45, y=46..60): scroll orig rows vertically downward!
    for sx0 in (2, 41):
        for x in range(sx0, sx0 + 5):
            for y in range(48, 61):
                src_y = 48 + ((y - 48 - f) % 4)
                if opx[x, y][3] == 255 and opx[x, src_y][3] == 255:
                    px[x, y] = opx[x, src_y]
    return fr


# ---------------------------------------------------------------------------
# 06. atlas_biome_interior__hand-interior_great_brazier_lit (32x48, 12f)
#     Solid roaring lower flame body matching Frame 0's volume + 3 lively asymmetric
#     flame tongues + rising sparks + organic ember bed.
# ---------------------------------------------------------------------------
def anim_great_brazier(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    fire_ranks = ["#a84d0a", "#e06a10", "#ea8e3f", "#f4b370", "#ffd8a0", "#fff0a0", "#fff8b0"]
    fire_set = set(fire_ranks)
    fire_ramp = [hex_rgba(c) for c in fire_ranks]

    for y in range(1, 25):
        for x in range(1, 31):
            r0, g0, b0, a0 = opx[x, y]
            if a0 == 0 or rgb_hex((r0, g0, b0, a0)) in fire_set:
                px[x, y] = (0, 0, 0, 0)

    tongues = (
        (5.5, 11.8, 4.2, 0.00),
        (12.8, 20.0, 5.8, 0.33),
        (21.8, 15.2, 5.2, 0.67),
    )
    for y in range(3, 25):
        dy = 24.5 - y
        for x in range(2, 29):
            r0, g0, b0, a0 = opx[x, y]
            if a0 == 255 and rgb_hex((r0, g0, b0, a0)) not in fire_set:
                continue
            heat = 0.0
            for bx, th, bw, ph in tongues:
                eff_h = th * (0.92 + 0.12 * math.sin(2 * math.pi * (t + ph)))
                u = dy / eff_h
                if u > 1.04:
                    continue
                sway = (1.25 * u) * math.sin(2 * math.pi * (t - u * 0.60 + ph))
                cx = bx + sway
                w_here = bw * max(0.0, 1.0 - 0.76 * (u ** 1.15))
                d = abs(x - cx)
                if d <= w_here + 0.6:
                    contrib = max(0.0, 1.0 - d / max(0.9, w_here + 0.35)) * (1.0 - 0.30 * max(0.0, u))
                    heat = max(heat, contrib)

            # Broad connected flame sheet across lower bowl (dy <= 6.5, y=18..24) matching Frame 0!
            if dy <= 6.8 and 2 <= x <= 28:
                edge_dist = max(0.0, abs(x - 15.2) / 13.2)
                sheet = (1.0 - dy / 7.2) * (1.0 - (edge_dist ** 2.2))
                sheet += 0.10 * math.sin(2 * math.pi * (t * 2.0 + x * 0.15))
                heat = max(heat, sheet * 1.05)

            if heat > 0.14:
                px[x, y] = ramp_pick(fire_ramp, min(1.0, (heat - 0.14) / 0.70))

    # Organic coal bed shimmer in y=25..27 anchored around origPng's exact coal pixels
    for y in range(25, 28):
        for x in range(3, 29):
            r0, g0, b0, a0 = opx[x, y]
            h0 = rgb_hex((r0, g0, b0, a0))
            if a0 == 255 and h0 in fire_set:
                idx0 = fire_ranks.index(h0)
                w = math.sin(2 * math.pi * (t * 2.0 + x * 0.27 - y * 0.4))
                delta = 1 if (w > 0.45 and idx0 < 6) else (-1 if (w < -0.45 and idx0 > 0) else 0)
                px[x, y] = fire_ramp[idx0 + delta]

    # Four rising ember sparks matching Frame 0's spark positions at t=0
    sparks = ((9.0, 6.0, 0.0), (20.0, 4.0, 0.25), (24.0, 9.0, 0.55), (14.0, 5.0, 0.80))
    for i, (sx0, sy0, ph) in enumerate(sparks):
        age = (t + ph) % 1.0
        sy = int(round(sy0 + 2.0 - age * 5.0))
        sx = int(round(sx0 + math.sin(2 * math.pi * (age + i * 0.2)) * 1.1))
        if 1 <= sy <= 12 and 2 <= sx <= 29 and px[sx, sy][3] == 0:
            px[sx, sy] = hex_rgba("#ea8e3f") if age > 0.35 else hex_rgba("#ffd8a0")

    gold_ranks = ["#5c4108", "#7e5c10", "#bfa045", "#dfc872", "#fff0a0"]
    gold_set = set(gold_ranks)
    gold_ramp = [hex_rgba(c) for c in gold_ranks]
    for y in (30, 31):
        for x in range(3, 29):
            r0, g0, b0, a0 = opx[x, y]
            h0 = rgb_hex((r0, g0, b0, a0))
            if a0 == 255 and h0 in gold_set:
                idx0 = gold_ranks.index(h0)
                flick = math.sin(2 * math.pi * (t * 2.0 + x * 0.12))
                delta = 1 if (flick > 0.6 and idx0 < 4) else (-1 if (flick < -0.65 and idx0 > 0) else 0)
                px[x, y] = gold_ramp[idx0 + delta]
    return fr


# ---------------------------------------------------------------------------
# 07. atlas_biome_interior__hand-interior_holy_water_font (16x16, 12f)
# ---------------------------------------------------------------------------
def anim_holy_water_font(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    water_set = {"#143664", "#1f538e", "#2a70b8", "#5998cf", "#88c0e7", "#fbfbff"}
    ramp = [hex_rgba(c) for c in ("#143664", "#1f538e", "#2a70b8", "#5998cf", "#88c0e7", "#fbfbff")]

    cx, cy = 7.5, 4.2
    for y in range(3, 6):
        for x in range(4, 12):
            r0, g0, b0, a0 = opx[x, y]
            if a0 == 255 and rgb_hex((r0, g0, b0, a0)) in water_set:
                d = math.hypot((x - cx) / 1.6, y - cy)
                w = math.sin(2 * math.pi * (d / 2.1 - t * 2.0))
                base_v = 0.22 + (y - 3) * 0.22
                px[x, y] = ramp_pick(ramp, max(0.05, min(0.98, base_v + 0.36 * w)))

    for x in range(6, 10):
        sh = math.sin(2 * math.pi * (t + (x - 6) * 0.22))
        px[x, 2] = hex_rgba("#fbfbff") if sh > -0.2 else hex_rgba("#dfdfe7")
    if f in (3, 4):
        px[7, 1] = hex_rgba("#fbfbff") if f == 3 else hex_rgba("#88c0e7")
    elif f in (9, 10):
        px[8, 1] = hex_rgba("#fbfbff") if f == 9 else hex_rgba("#88c0e7")
    return fr


# ---------------------------------------------------------------------------
# 08. atlas_biome_interior__hand-interior_lava_brazier (16x32, 12f)
# ---------------------------------------------------------------------------
def anim_lava_brazier(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    fire_set = {"#a84d0a", "#e06a10", "#ea8e3f", "#f4b370", "#ffd8a0", "#fff8b0"}
    fire_ramp = [hex_rgba(c) for c in ("#a84d0a", "#e06a10", "#ea8e3f", "#f4b370", "#ffd8a0", "#fff8b0")]

    for y in range(0, 16):
        for x in range(1, 15):
            px[x, y] = (0, 0, 0, 0)

    tongues = (
        (4.0, 6.8, 2.2, 0.45),
        (8.6, 15.2, 3.3, 0.00),
    )
    for y in range(0, 16):
        dy = 15.5 - y
        for x in range(1, 14):
            heat = 0.0
            for bx, th, bw, ph in tongues:
                eff_h = th * (0.91 + 0.13 * math.sin(2 * math.pi * (t + ph)))
                u = dy / eff_h
                if u > 1.04:
                    continue
                sway = (1.15 * u) * math.sin(2 * math.pi * (t * 2.0 - u * 0.7 + ph))
                cx = bx + sway
                w_here = bw * max(0.0, 1.0 - 0.78 * (u ** 1.12))
                d = abs(x - cx)
                if d <= w_here + 0.45:
                    contrib = max(0.0, 1.0 - d / max(0.8, w_here + 0.25)) * (1.0 - 0.35 * max(0.0, u))
                    heat = max(heat, contrib)
            if dy <= 2.8 and 4 <= x <= 12:
                heat = max(heat, (1.0 - dy / 3.4) * (1.0 - abs(x - 8.0) / 5.2) * 0.92)
            if heat > 0.16:
                px[x, y] = ramp_pick(fire_ramp, min(1.0, (heat - 0.16) / 0.72))

    age = (t * 2.0) % 1.0
    sy = int(round(7.0 - age * 6.5))
    sx = int(round(5.0 + math.sin(2 * math.pi * age) * 1.0))
    if 0 <= sy <= 8 and 1 <= sx <= 14 and px[sx, sy][3] == 0:
        px[sx, sy] = hex_rgba("#ffd8a0") if age < 0.45 else hex_rgba("#e06a10")

    for y in range(17, 21):
        for x in range(2, 14):
            r0, g0, b0, a0 = opx[x, y]
            if a0 == 255 and rgb_hex((r0, g0, b0, a0)) in fire_set:
                conv = math.sin(2 * math.pi * (x / 5.5 - t + (y - 17) * 0.22))
                pulse = 0.20 * math.cos(2 * math.pi * (t * 2.0 + x * 0.3))
                px[x, y] = ramp_pick(fire_ramp, max(0.05, min(1.0, 0.45 + 0.38 * conv + pulse)))
    return fr


# ---------------------------------------------------------------------------
# 09. beodeul_city__bd-obj-cauldron-hearth (32x32, 12f)
# ---------------------------------------------------------------------------
def anim_cauldron_hearth(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    for y in range(0, 7):
        for x in range(11, 20):
            px[x, y] = (0, 0, 0, 0)

    steam_cols = (hex_rgba("#ecd6c6"), hex_rgba("#d9d2be"), hex_rgba("#c8b8ae"), hex_rgba("#bcaaa0"))
    for y in range(0, 7):
        u = (6.0 - y) / 6.0
        puff = math.sin(2 * math.pi * (u * 1.35 - t))
        if puff < -0.45 and y <= 2:
            continue
        sx = 14.5 + 1.35 * math.sin(2 * math.pi * (u * 0.95 - t))
        ix = int(round(sx))
        col_main = steam_cols[0] if puff > 0.25 else (steam_cols[1] if u < 0.7 else steam_cols[2])
        if 11 <= ix <= 19:
            px[ix, y] = col_main
        if puff > -0.15 and 11 <= ix + 1 <= 19 and y >= 1:
            px[ix + 1, y] = steam_cols[2] if u > 0.5 else steam_cols[1]

    stew_base = hex_rgba("#885a26")
    stew_dark = hex_rgba("#633712")
    stew_mid = hex_rgba("#946a38")
    stew_lt = hex_rgba("#cf9558")
    stew_pop = hex_rgba("#ecd6c6")

    stew_interior = set()
    for y in range(9, 14):
        for x in range(9, 22):
            if y <= 11 and x >= 20:
                continue
            r0, g0, b0, a0 = opx[x, y]
            h0 = rgb_hex((r0, g0, b0, a0))
            if a0 == 255 and h0 in ("#885a26", "#946a38", "#cf9558"):
                stew_interior.add((x, y))
                px[x, y] = stew_mid if ((x + y + f // 3) % 5 == 0) else stew_base

    bubbles = ((12, 11, 0.0), (15, 10, 0.35), (18, 12, 0.68), (14, 12, 0.5))
    for bx, by, ph in bubbles:
        prog = (t * 2.0 + ph) % 1.0
        if prog < 0.28:
            if (bx, by) in stew_interior:
                px[bx, by] = stew_lt
        elif prog < 0.62:
            for dx, dy, col in ((0, 0, stew_pop), (1, 0, stew_lt), (0, 1, stew_lt), (1, 1, stew_dark)):
                if (bx + dx, by + dy) in stew_interior:
                    px[bx + dx, by + dy] = col
        elif prog < 0.82:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if (bx + dx, by + dy) in stew_interior:
                    px[bx + dx, by + dy] = stew_mid

    hearth_fire_set = {"#dd2912", "#f08a10", "#ec9900", "#fbc10d", "#452a17"}
    hearth_ramp = [hex_rgba(c) for c in ("#452a17", "#dd2912", "#f08a10", "#ec9900", "#fbc10d")]
    for y in range(23, 30):
        for x in range(5, 29):
            r0, g0, b0, a0 = opx[x, y]
            if a0 == 255 and rgb_hex((r0, g0, b0, a0)) in hearth_fire_set:
                slot_phase = x * 0.23
                u = (29.0 - y) / 6.0
                lick = math.sin(2 * math.pi * (y / 4.2 + t * 2.0 + slot_phase))
                px[x, y] = ramp_pick(hearth_ramp, max(0.08, min(1.0, 0.45 + 0.30 * u + 0.35 * lick)))
    return fr


# ---------------------------------------------------------------------------
# 10. beodeul_city__bd-obj-torch-post (16x32, 12f)
# ---------------------------------------------------------------------------
def anim_torch_post(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    t = f / n

    fire_ramp = [hex_rgba(c) for c in ("#dd2912", "#f08a10", "#fbc10d", "#fff0c0")]

    for y in range(0, 12):
        for x in range(2, 14):
            px[x, y] = (0, 0, 0, 0)

    for y in range(2, 12):
        u = (11.5 - y) / 9.5
        sway = (1.15 * u) * math.sin(2 * math.pi * (t - u * 0.55))
        cx = 7.6 + sway
        half_w = 3.5 * max(0.0, 1.0 - 0.80 * (u ** 1.15)) + 0.45 * math.sin(2 * math.pi * (t * 2.0 - u))
        for x in range(3, 13):
            d = abs(x - cx)
            lick = 0.45 * math.sin(2 * math.pi * (t * 2.0 + x * 0.3 - u))
            eff_w = half_w + (lick if 0.25 < u < 0.75 else 0.0)
            if d <= eff_w:
                core = 1.0 - d / max(0.85, eff_w)
                px[x, y] = ramp_pick(fire_ramp, max(0.0, min(1.0, core * (1.0 - 0.28 * u))))

    px[7, 12] = hex_rgba("#fbc10d") if f % 2 == 0 else hex_rgba("#f08a10")
    px[8, 12] = hex_rgba("#fff0c0") if f % 3 == 0 else hex_rgba("#fbc10d")

    for i, (bx, ph) in enumerate(((4.5, 0.0), (10.5, 0.5))):
        age = (t + ph) % 1.0
        sy = int(round(4.0 - age * 4.0))
        sx = int(round(bx + math.sin(2 * math.pi * (age + i * 0.4)) * 0.9))
        if 0 <= sy <= 4 and 2 <= sx <= 13 and px[sx, sy][3] == 0:
            px[sx, sy] = hex_rgba("#fbc10d") if age < 0.5 else hex_rgba("#f08a10")

    if f % 4 in (1, 2):
        px[6, 15] = hex_rgba("#cf9558")
        px[9, 15] = hex_rgba("#b77541")
    return fr


# ---------------------------------------------------------------------------
# 11. beodeul_city__bd-pick-fishing-port-lighthouse (64x144, 12f)
# ---------------------------------------------------------------------------
def anim_port_lighthouse(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    lantern_ramp = [
        hex_rgba("#431d00"),
        hex_rgba("#714210"),
        hex_rgba("#845c1f"),
        hex_rgba("#aa7a08"),
        hex_rgba("#cd7121"),
        hex_rgba("#ec9900"),
        hex_rgba("#fbc10d"),
        hex_rgba("#ecdb95"),
        hex_rgba("#f7fdff"),
    ]

    theta = -0.35 + 2.0 * math.pi * t
    sin_th = math.sin(theta)
    cos_th = math.cos(theta)
    beam_cx = 27.5 + 5.2 * sin_th

    for y in range(20, 36):
        for x in range(20, 35):
            r0, g0, b0, a0 = opx[x, y]
            if a0 != 255 or (r0 - b0) < 30:
                continue
            dx = abs(x - beam_cx)
            dy = abs(y - 27.5) / 1.6
            focal = max(0.0, 1.0 - math.hypot(dx, dy) / 6.2)
            front_boost = 0.28 * max(0.0, cos_th)
            ambient = 0.22 + 0.15 * (1.0 - (x - 20) / 14.0)
            px[x, y] = ramp_pick(lantern_ramp, max(0.05, min(1.0, ambient + focal * (0.62 + front_boost))))

    for b_ang, strength in ((theta, 1.0), (theta + math.pi, 0.55)):
        dir_x = math.sin(b_ang)
        dir_z = math.cos(b_ang)
        if abs(dir_x) < 0.22:
            continue
        reach = int(round(16.0 * abs(dir_x) * strength))
        if reach < 3:
            continue
        side = 1 if dir_x > 0 else -1
        start_x = 35 if side > 0 else 19
        for step in range(1, reach + 1):
            x = start_x + side * step
            if not (1 <= x < 63):
                continue
            u = step / float(reach + 1)
            half_h = 2.2 + step * 0.28
            center_y = 27.0 + step * 0.08 * dir_z
            intensity = (1.0 - u) * abs(dir_x) * strength
            bayer_lim = int(round(intensity * 13.5))
            for y in range(int(center_y - half_h - 1), int(center_y + half_h + 2)):
                if not (18 <= y <= 37):
                    continue
                vert_falloff = max(0.0, 1.0 - abs(y - center_y) / max(1.0, half_h))
                eff_lim = int(round(bayer_lim * vert_falloff))
                r0, g0, b0, a0 = opx[x, y]
                if a0 == 0 and eff_lim > BAYER4[y & 3][x & 3]:
                    px[x, y] = hex_rgba("#f7fdff") if (u < 0.28 and vert_falloff > 0.65) else hex_rgba("#fbc10d")
                elif a0 == 255 and vert_falloff > 0.55 and u < 0.45:
                    if rgb_hex((r0, g0, b0, a0)) in ("#797a84", "#5a5b62", "#929491", "#37383c"):
                        px[x, y] = hex_rgba("#ecdb95")

    win_glow = math.sin(2 * math.pi * t)
    if win_glow > 0.25:
        px[27, 69] = hex_rgba("#714210") if win_glow < 0.7 else hex_rgba("#aa7a08")
        px[27, 70] = hex_rgba("#431d00")
    return fr


# ---------------------------------------------------------------------------
# 12. beodeul_city__bd-pick-headland-lighthouse-lighthouse (224x304, 12f)
# ---------------------------------------------------------------------------
def anim_headland_lighthouse(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    glass_and_lamp = {
        "#fbc10d", "#aa7a08", "#a7d4db", "#3fa2ae",
        "#678387", "#27646b", "#212d42", "#141b28",
    }
    railing_highlightable = {"#6f4725", "#b77541", "#885a26", "#452a17", "#dee0dd"}

    theta = 0.08 + 2.0 * math.pi * t
    sin_th = math.sin(theta)
    cos_th = math.cos(theta)
    lamp_x = 47.5 + 10.5 * sin_th
    lamp_y = 60.0

    for y in range(51, 76):
        for x in range(33, 63):
            r0, g0, b0, a0 = opx[x, y]
            h0 = rgb_hex((r0, g0, b0, a0))
            if a0 != 255 or h0 not in glass_and_lamp:
                if a0 == 255 and h0 in railing_highlightable and cos_th > 0.2 and abs(x - lamp_x) < 4.0:
                    px[x, y] = hex_rgba("#fbc10d") if abs(x - lamp_x) < 2.0 else hex_rgba("#b77541")
                continue

            dx = (x - lamp_x) / 1.05
            dy = (y - lamp_y) / 1.35
            d = math.hypot(dx, dy)

            core_r = 4.8 if cos_th >= -0.2 else 3.4
            if d < core_r * 0.42 and cos_th > 0.15:
                px[x, y] = hex_rgba("#f7fdff")
            elif d < core_r * 0.78 and cos_th > -0.35:
                px[x, y] = hex_rgba("#fbc10d")
            elif d < core_r * 1.25:
                px[x, y] = hex_rgba("#aa7a08")
            else:
                day_bias = max(0.0, (55.0 - x) / 22.0)
                glow = max(0.0, 1.0 - d / 16.5) * (0.65 + 0.35 * cos_th)
                g_val = 0.48 * day_bias + 0.68 * glow
                if g_val > 0.68:
                    px[x, y] = hex_rgba("#a7d4db")
                elif g_val > 0.44:
                    px[x, y] = hex_rgba("#3fa2ae")
                elif g_val > 0.28:
                    px[x, y] = hex_rgba("#27646b")
                elif g_val > 0.14:
                    px[x, y] = hex_rgba("#212d42")
                else:
                    px[x, y] = hex_rgba("#141b28")

    for b_ang, strength in ((theta, 1.0), (theta + math.pi, 0.50)):
        dir_x = math.sin(b_ang)
        dir_z = math.cos(b_ang)
        if abs(dir_x) < 0.20:
            continue
        side = 1 if dir_x > 0 else -1
        max_reach = 52 if side > 0 else 28
        reach = int(round(max_reach * abs(dir_x) * strength))
        if reach < 5:
            continue
        start_x = 63 if side > 0 else 32
        for step in range(1, reach + 1):
            x = start_x + side * step
            if not (1 <= x < 223):
                continue
            u = step / float(reach + 1)
            half_h = 4.5 + step * 0.26
            center_y = 60.0 + step * 0.07 * dir_z
            intensity = ((1.0 - u) ** 1.15) * abs(dir_x) * strength
            bayer_lim = int(round(intensity * 14.0))
            for y in range(int(center_y - half_h - 1), int(center_y + half_h + 2)):
                if not (42 <= y <= 82):
                    continue
                vert_w = max(0.0, 1.0 - abs(y - center_y) / max(1.0, half_h))
                eff_lim = int(round(bayer_lim * vert_w))
                r0, g0, b0, a0 = opx[x, y]
                if a0 == 0 and eff_lim > BAYER4[y & 3][x & 3]:
                    if u < 0.24 and vert_w > 0.65:
                        px[x, y] = hex_rgba("#f7fdff")
                    # Note: beam pixels falling inside empty (-1) footprint cells are intentionally clipped
                    # to the retained tile footprint during bake_all.py so no new empty cells need baseTiles.
                    elif u < 0.62:
                        px[x, y] = hex_rgba("#fbc10d")
                    else:
                        px[x, y] = hex_rgba("#ecd6c6")

    if f in (2, 3, 4):
        px[47, 5] = hex_rgba("#f7fdff") if f == 3 else hex_rgba("#fbc10d")
    if f in (5, 6, 7):
        px[55, 9] = (0, 0, 0, 0)
        px[54, 8] = (0, 0, 0, 0)
        px[54, 10] = (0, 0, 0, 0)
        px[53, 9] = hex_rgba("#fbc10d")
    return fr


# ---------------------------------------------------------------------------
# 13. atlas_biome_interior__hand-interior_alchemy_table (32x32, 8f)
# ---------------------------------------------------------------------------
def anim_alchemy_table(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    c_flame_hi = hex_rgba("#f0ffff")
    c_flame_yl = hex_rgba("#efdd7d")
    c_flame_or = hex_rgba("#e06a10")
    c_green_hi = hex_rgba("#98ce76")
    c_green_md = hex_rgba("#69ac53")
    c_green_dk = hex_rgba("#3a8a30")
    c_green_dp = hex_rgba("#2a6a25")
    c_glass_hi = hex_rgba("#f0ffff")
    c_glass_lt = hex_rgba("#b8daea")

    for x in range(10, 16):
        px[x, 18] = opx[x, 18]
        px[x, 19] = opx[x, 19]
    if f % 4 == 0:
        px[12, 18], px[13, 18] = c_flame_hi, c_flame_yl
        px[11, 19], px[12, 19], px[13, 19], px[14, 19] = c_flame_or, c_flame_hi, c_flame_yl, c_flame_or
    elif f % 4 == 1:
        px[11, 18], px[12, 18], px[13, 18] = c_flame_or, c_flame_hi, c_flame_yl
        px[11, 19], px[12, 19], px[13, 19] = c_flame_yl, c_flame_hi, c_flame_or
    elif f % 4 == 2:
        px[12, 18], px[13, 18], px[14, 18] = c_flame_yl, c_flame_hi, c_flame_or
        px[12, 19], px[13, 19], px[14, 19] = c_flame_or, c_flame_hi, c_flame_yl
    else:
        px[12, 18], px[13, 18] = c_flame_yl, c_flame_or
        px[11, 19], px[12, 19], px[13, 19], px[14, 19] = c_flame_or, c_flame_yl, c_flame_hi, c_flame_or

    green_set = {"#98ce76", "#69ac53", "#3a8a30", "#2a6a25"}
    green_ramp = [c_green_dp, c_green_dk, c_green_md, c_green_hi]
    for y in range(14, 17):
        for x in range(10, 17):
            r0, g0, b0, a0 = opx[x, y]
            if a0 == 255 and rgb_hex((r0, g0, b0, a0)) in green_set:
                boil = math.sin(2 * math.pi * (x / 4.2 - t * 2.0 + (y - 14) * 0.3))
                grad = 1.0 - (x - 10) / 7.5
                px[x, y] = ramp_pick(green_ramp, max(0.05, min(1.0, 0.55 * grad + 0.38 * (0.5 + 0.5 * boil))))

    bubble_path = [(13, 15), (12, 14), (13, 13), (12, 12), (13, 11), (13, 9), (13, 8), (13, 7)]
    bx, by = bubble_path[f % 8]
    px[bx, by] = c_flame_yl if by >= 14 else c_glass_hi
    bx2, by2 = bubble_path[(f + 4) % 8]
    if by2 >= 11:
        px[bx2, by2] = c_green_hi if by2 >= 14 else c_glass_lt

    tube_path = [None, (16, 7), (19, 7), (21, 7), (22, 9), None, None, None]
    tp = tube_path[f % 8]
    if tp is not None:
        px[tp[0], tp[1]] = c_flame_yl

    if f == 5:
        px[23, 14] = c_green_hi
    elif f == 6:
        px[23, 15] = c_green_md
        px[23, 16] = c_green_hi
    elif f == 7:
        px[22, 17] = c_flame_yl
        px[23, 17] = c_green_hi
        px[24, 17] = c_green_hi
        px[23, 18] = c_green_md
    elif f in (1, 2):
        px[22 + (f & 1), 17] = c_green_hi
    return fr


# ---------------------------------------------------------------------------
# 14. atlas_biome_interior__hand-interior_hourglass (16x32, 8f)
# ---------------------------------------------------------------------------
def anim_hourglass(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()

    c_sand_hi = hex_rgba("#ead285")
    c_sand_md = hex_rgba("#d5b152")
    c_sand_dk = hex_rgba("#d59147")
    c_glass_md = hex_rgba("#76808a")
    c_glass_hi = hex_rgba("#b8daea")

    if f % 4 in (1, 2):
        px[7, 9] = c_glass_md if f % 4 == 2 else c_sand_dk
        px[8, 9] = c_sand_md
    px[6 + (f % 3), 10] = c_sand_hi
    px[7, 11] = c_sand_hi if (f % 2 == 0) else c_sand_md
    px[7, 12] = c_sand_md if (f % 2 == 0) else c_sand_hi

    for y in range(13, 22):
        phase = (y - f) % 3
        if y <= 18:
            px[7, y] = c_sand_hi if phase == 0 else (c_sand_md if phase == 1 else c_sand_dk)
        else:
            px[7, y] = c_sand_hi if phase == 0 else (c_sand_md if phase == 1 else c_glass_md)

    px[7, 22] = c_sand_hi if (f % 2 == 1) else c_sand_md
    if f in (1, 2, 3):
        gy = 21 + f
        gx = 7 - (f - 1)
        if (gx, gy) in ((7, 22), (6, 23), (5, 24)):
            px[gx, gy] = c_sand_hi
    elif f in (5, 6, 7):
        step = f - 5
        gy = 22 + step
        gx = 7 + step
        if (gx, gy) in ((7, 22), (8, 23), (9, 24)):
            px[gx, gy] = c_sand_hi

    if f in (3, 4):
        px[5, 20] = c_glass_hi
        px[6, 19] = c_glass_hi
    return fr


# ---------------------------------------------------------------------------
# 15. beodeul_city__bd-house-mill1 (64x128, 12f)
# ---------------------------------------------------------------------------
def anim_house_mill1(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    wood_lt = hex_rgba("#6f4725")
    wood_md = hex_rgba("#633712")
    wood_dk = hex_rgba("#452a17")
    wood_dp = hex_rgba("#312210")
    cap_glint = hex_rgba("#ecd6c6")

    yaw = math.sin(2 * math.pi * t)
    if yaw > 0.30:
        px[33, 13] = wood_lt
        px[33, 14] = wood_md
        if yaw > 0.75:
            px[34, 13] = wood_dk
    elif yaw < -0.30:
        px[30, 13] = wood_lt
        px[30, 14] = wood_md
        if yaw < -0.75:
            px[29, 13] = wood_lt
    if f in (2, 3, 8, 9):
        px[31, 12] = cap_glint

    for y in range(26, 36):
        for x in range(27, 37):
            dx = x - 31.5
            dy = y - 30.5
            r = math.hypot(dx, dy)
            if 1.2 <= r <= 4.1:
                ang = math.atan2(dy, dx) - 2.0 * math.pi * t
                spoke = math.cos(4.0 * ang)
                light = (-dx * 0.7 - dy * 0.7) / max(1.0, r)
                v = 0.50 + 0.28 * light + 0.26 * spoke
                if v > 0.72:
                    px[x, y] = wood_lt
                elif v > 0.48:
                    px[x, y] = wood_md
                elif v > 0.28:
                    px[x, y] = wood_dk
                else:
                    px[x, y] = wood_dp

    windows = (
        (30, 51, 33, 58, 0.00),
        (23, 65, 26, 71, 0.18),
        (37, 69, 40, 75, 0.42),
        (30, 91, 33, 98, 0.65),
    )
    glass_ramp = [
        hex_rgba("#1e150a"),
        hex_rgba("#212d42"),
        hex_rgba("#30465c"),
        hex_rgba("#797a84"),
        hex_rgba("#c4c6c3"),
    ]
    for x0, y0, x1, y1, ph in windows:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                r0, g0, b0, a0 = opx[x, y]
                if a0 != 255 or b0 <= r0 + 4:
                    continue
                diag = (x - x0) * 0.22 + (y - y0) * 0.14
                sweep = math.sin(2 * math.pi * (t * 2.0 - diag + ph))
                if sweep > 0.78 and (x == x0 + 1 and y <= y0 + 3):
                    px[x, y] = glass_ramp[4]
                elif sweep > 0.45:
                    px[x, y] = glass_ramp[3] if (x + y) % 2 == 0 else glass_ramp[2]
                elif sweep < -0.55:
                    px[x, y] = glass_ramp[1]
                else:
                    px[x, y] = glass_ramp[2] if x <= (x0 + 1) else glass_ramp[1]
    return fr


# ---------------------------------------------------------------------------
# 16. beodeul_city__bd-obj-weather-vane (16x32, 8f)
#     Guaranteed crisp 1px eye on every frame + smooth copper sheen yaw & tail flutter.
# ---------------------------------------------------------------------------
def anim_weather_vane(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    yaw = math.sin(2 * math.pi * t)
    flutter = math.sin(4 * math.pi * t - 0.8)

    scale_x = 0.92 + 0.08 * math.cos(2 * math.pi * t)
    shift_x = 0.55 * yaw

    c_hi = hex_rgba("#a7d4db")
    c_lt = hex_rgba("#3fa2ae")
    c_md = hex_rgba("#21584e")
    c_dk = hex_rgba("#1c4a44")
    c_eye = hex_rgba("#1c1c26")

    for y in range(0, 9):
        for x in range(0, 16):
            px[x, y] = (0, 0, 0, 0)

    for y in range(1, 9):
        for x in range(0, 16):
            tail_factor = max(0.0, (x - 8.5) / 6.0)
            dy_tail = round(0.48 * flutter * tail_factor)
            src_y = y - dy_tail
            src_x = int(round(7.5 + (x - 7.5 - shift_x) / scale_x))
            if 0 <= src_x < 16 and 1 <= src_y <= 8:
                r0, g0, b0, a0 = opx[src_x, src_y]
                if a0 == 255:
                    h0 = rgb_hex((r0, g0, b0, a0))
                    if h0 == "#1c1c26":
                        px[x, y] = c_lt  # Fill body first; crisp 1px eye placed explicitly below!
                    else:
                        ranks = ["#1c4a44", "#21584e", "#3fa2ae", "#a7d4db"]
                        idx0 = ranks.index(h0) if h0 in ranks else 2
                        if yaw > 0.55 and src_x <= 7 and idx0 < 3 and src_y <= 4:
                            idx0 += 1
                        elif yaw < -0.55 and src_x >= 9 and idx0 < 3:
                            idx0 += 1
                        elif yaw < -0.55 and src_x <= 5 and idx0 > 1:
                            idx0 -= 1
                        px[x, y] = [c_dk, c_md, c_lt, c_hi][idx0]

    # Always stamp crisp 1px fish eye at exact yawed snout coordinate!
    eye_x = int(round(7.5 + (3.0 - 7.5) * scale_x + shift_x))
    px[max(2, min(5, eye_x)), 5] = c_eye

    if px[7, 8][3] == 0 and px[8, 8][3] == 0:
        px[7, 8] = c_md
        px[8, 8] = c_dk

    if f in (2, 3):
        px[6, 12] = hex_rgba("#898a96")
        px[7, 12] = hex_rgba("#54566a")
    elif f in (5, 6):
        px[7, 12] = hex_rgba("#898a96")
        px[8, 12] = hex_rgba("#54566a")
    return fr


# ---------------------------------------------------------------------------
# 17. beodeul_city__bd-capital-banner-pole (16x48, 8f)
# ---------------------------------------------------------------------------
def anim_banner_pole(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    blue_ranks = ["#131a40", "#1f2b5e", "#2f4a8f", "#4470bd"]
    blue_rgba = [hex_rgba(c) for c in blue_ranks]
    gold_ranks = ["#694b05", "#aa7a08", "#ec9900", "#fbc10d", "#ecdb95"]
    gold_rgba = [hex_rgba(c) for c in gold_ranks]
    pole_cols = {
        26: (hex_rgba("#885a26"), hex_rgba("#633712")),
        27: (hex_rgba("#885a26"), hex_rgba("#633712")),
        28: (hex_rgba("#ec9900"), hex_rgba("#694b05")),
        29: (hex_rgba("#885a26"), hex_rgba("#633712")),
    }

    for y in range(7, 30):
        for x in range(1, 15):
            px[x, y] = (0, 0, 0, 0)
        if y in pole_cols:
            px[7, y], px[8, y] = pole_cols[y]

    for y in range(7, 30):
        amp = ((y - 6) / 23.0) ** 1.25
        wave = math.sin(2 * math.pi * ((y - 6) / 15.0 - t))
        crease = math.cos(2 * math.pi * ((y - 6) / 15.0 - t))
        dx = int(round(1.15 * amp * wave))

        for src_x in range(3, 13):
            if y >= 26 and src_x in (7, 8):
                continue
            r0, g0, b0, a0 = opx[src_x, y]
            if a0 != 255:
                continue
            dst_x = src_x + dx
            if not (1 <= dst_x <= 14):
                continue
            h0 = rgb_hex((r0, g0, b0, a0))

            shade_shift = 0
            if y >= 9:
                if crease > 0.52:
                    shade_shift = 1
                elif crease < -0.52:
                    shade_shift = -1

            if h0 in blue_ranks:
                idx = max(0, min(len(blue_ranks) - 1, blue_ranks.index(h0) + shade_shift))
                px[dst_x, y] = blue_rgba[idx]
            elif h0 in gold_ranks:
                idx = max(0, min(len(gold_ranks) - 1, gold_ranks.index(h0) + shade_shift))
                px[dst_x, y] = gold_rgba[idx]
            else:
                px[dst_x, y] = (r0, g0, b0, 255)

    if f in (2, 3):
        px[7, 1] = hex_rgba("#ecdb95")
    return fr


# ---------------------------------------------------------------------------
# 18. beodeul_city__bd-capital-canal-lock (96x32, 8f)
#     Preserves origPng's crisp vertical waterfall columns (scrolling vertically downward
#     with spray highlights) + multi-crest churning foam + V-wake canal outflow!
# ---------------------------------------------------------------------------
def anim_canal_lock(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    c_foam = hex_rgba("#f3f8fb")
    c_pale = hex_rgba("#a7d4db")
    c_slate = hex_rgba("#7d98a2")
    c_cyan = hex_rgba("#3fa2ae")
    c_deep = hex_rgba("#21584e")

    fall_ranks = ["#21584e", "#3fa2ae", "#7d98a2", "#a7d4db", "#f3f8fb"]
    fall_rgba = [hex_rgba(c) for c in fall_ranks]

    # 1) Sluice spill lip (y=15..16, x=19..76): subtle crest glints along the lip
    for x in range(19, 77):
        lip_w = math.sin(2 * math.pi * (x / 9.0 + t))
        px[x, 15] = c_foam if lip_w > 0.62 else c_pale
        px[x, 16] = c_pale if lip_w > 0.55 else c_slate

    # 2) Vertical waterfall curtain (y=17..22, x=19..76):
    #    Keep origPng's exact per-column dark/light vertical waterfall structure,
    #    scrolling each vertical column downward + cascading droplets!
    for x in range(19, 77):
        col = [opx[x, y] for y in range(17, 23)]
        L = len(col)  # 6 rows
        for i, y in enumerate(range(17, 23)):
            src_c = col[(i - f) % L]
            h0 = rgb_hex(src_c)
            idx = fall_ranks.index(h0) if h0 in fall_ranks else 1
            # Add vertical velocity streak modulation without breaking vertical columns
            streak = math.sin(2 * math.pi * ((y - 17) / 6.0 - t + (x % 7) * 0.14))
            if streak > 0.72 and idx < 4:
                idx += 1
            elif streak < -0.75 and idx > 0:
                idx -= 1
            px[x, y] = fall_rgba[idx]

    # 3) Boiling whitewater foam roller (y=23..27, x=19..76):
    #    Orig has 3px-periodic foam waves ('552552' / '225225'); scroll & undulate organically!
    for y in range(23, 28):
        dir_sign = 1 if (y % 2 == 0) else -1
        for x in range(19, 77):
            src_x = 19 + ((x - 19 + dir_sign * f) % 58)
            base_px = opx[src_x, y]
            boil = math.sin(2 * math.pi * (x / 7.5 - t + (y - 23) * 0.25))
            if boil > 0.68:
                px[x, y] = c_foam
            elif boil < -0.72 and y >= 26:
                px[x, y] = c_cyan
            else:
                px[x, y] = base_px

    # 4) Downstream canal current (y=28..31, x=19..76):
    #    Preserve origPng's exact deep center V-channel & scroll wakes outward from center x=47.5!
    for y in range(28, 32):
        # Scroll orig rows downward by (f // 2) and ripple the pale wake highlights outward
        src_y = 28 + ((y - 28 - (f // 2)) % 4)
        for x in range(19, 77):
            out_dir = -1 if x < 48 else 1
            sx = min(76, max(19, x - out_dir * (f % 3)))
            px[x, y] = opx[sx, src_y]

    # 5) Subtle iron sluice-gate stem glint on the 4 vertical rods (x=21..22, 37..38, 53..54, 69..70, y=10..13)
    glint_y = 10 + (f // 2) % 4
    for rx in (21, 37, 53, 69):
        px[rx, glint_y] = hex_rgba("#929491")
    return fr


# ---------------------------------------------------------------------------
# Dispatcher & Strip Builder
# ---------------------------------------------------------------------------
ANIMATORS = {
    "atlas_biome_interior__hand-interior_indoor_fountain": anim_indoor_fountain,
    "beodeul_city__bd-dgn-sunken-fountain": anim_sunken_fountain,
    "beodeul_city__bd-obj-ruin-fountain": anim_ruin_fountain,
    "beodeul_city__bd-obj-tiered-fountain": anim_tiered_fountain,
    "beodeul_city__bd-obj-signal-beacon": anim_signal_beacon,
    "beodeul_city__bd-pick-riverside-mill-waterwheel": anim_mill_waterwheel,
    "atlas_biome_interior__hand-interior_great_brazier_lit": anim_great_brazier,
    "atlas_biome_interior__hand-interior_holy_water_font": anim_holy_water_font,
    "atlas_biome_interior__hand-interior_lava_brazier": anim_lava_brazier,
    "beodeul_city__bd-obj-cauldron-hearth": anim_cauldron_hearth,
    "beodeul_city__bd-obj-torch-post": anim_torch_post,
    "beodeul_city__bd-pick-fishing-port-lighthouse": anim_port_lighthouse,
    "beodeul_city__bd-pick-headland-lighthouse-lighthouse": anim_headland_lighthouse,
    "atlas_biome_interior__hand-interior_alchemy_table": anim_alchemy_table,
    "atlas_biome_interior__hand-interior_hourglass": anim_hourglass,
    "beodeul_city__bd-house-mill1": anim_house_mill1,
    "beodeul_city__bd-obj-weather-vane": anim_weather_vane,
    "beodeul_city__bd-capital-banner-pole": anim_banner_pole,
    "beodeul_city__bd-capital-canal-lock": anim_canal_lock,
}


def sanitize_frame_strict(fr: Image.Image, orig_has_black: set[tuple[int, int]]) -> None:
    """Final safety pass on frames 1..N-1: binary alpha only (0 or 255) & zero new #000000."""
    w, h = fr.size
    px = fr.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 128:
                px[x, y] = (0, 0, 0, 0)
            else:
                if (r, g, b) == (0, 0, 0) and (x, y) not in orig_has_black:
                    r, g, b = 12, 14, 20
                px[x, y] = (r, g, b, 255)


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    items = manifest["items"]
    assert len(items) == 19, f"Expected 19 items, got {len(items)}"

    for idx, it in enumerate(items):
        slug = it["slug"]
        orig = Image.open(it["origPng"]).convert("RGBA")
        w, h = orig.size
        n = it["frames"]
        anim_fn = ANIMATORS[slug]

        opx = orig.load()
        orig_has_black = {
            (x, y)
            for y in range(h)
            for x in range(w)
            if opx[x, y][3] == 255 and opx[x, y][:3] == (0, 0, 0)
        }

        strip = Image.new("RGBA", (w * n, h), (0, 0, 0, 0))
        strip.paste(orig, (0, 0))

        for fi in range(1, n):
            fr = anim_fn(orig, fi, n)
            sanitize_frame_strict(fr, orig_has_black)
            strip.paste(fr, (fi * w, 0))

        out_path = Path(it["stripPng"])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        strip.save(out_path, format="PNG")
        print(f"[{idx + 1:02d}/19] Generated {slug} -> {out_path.name} ({w * n}x{h}, {n}f)")


if __name__ == "__main__":
    main()
