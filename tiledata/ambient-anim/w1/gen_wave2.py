#!/usr/bin/env python3
"""
Wave 2 Ambient Pixel-Art Strip Generator (w1: 버들항 · 아틀라스 실내 — 19 assets).

Rules enforced:
  1. Frame 0 is 100% byte-identical to origPng.
  2. Frames 1..N-1 strictly use binary alpha (0 or 255) and introduce 0 pure-black (#000000) pixels.
  3. Multi-tile `-1` empty cells are strictly preserved as 100% transparent (0 alpha).
  4. Semi-transparent cast shadows present in origPng are converted on frames 1..N-1 via static
     Bayer ordered dithering proportional to original alpha so shadow density stays steady & flicker-free.
  5. Each of the 19 sprites has a bespoke, physics-driven pixel-art cyclic motion (phase t = f / N)
     anchored directly to Frame 0's exact tonal distribution and silhouette weight so Frame 0 -> Frame 1
     and Frame N-1 -> Frame 0 loop seamlessly with zero pop or cheap flicker.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
MANIFEST_PATH = HERE / "wave2_manifest.json"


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


def make_clean_base_frame(orig: Image.Image, shadow_fallback: tuple[int, int, int] = (30, 30, 36)) -> Image.Image:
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
                        r, g, b = shadow_fallback
                    px[x, y] = (r, g, b, 255)
                else:
                    px[x, y] = (0, 0, 0, 0)
    return fr


def ramp_pick(ramp: list[tuple[int, int, int, int]], v: float) -> tuple[int, int, int, int]:
    idx = int(round(max(0.0, min(1.0, v)) * (len(ramp) - 1)))
    return ramp[idx]


# ---------------------------------------------------------------------------
# 00. beodeul_city__bd-capital-watergate-n (64x64, 8f @8fps, mechanical_kinetic)
#     Twin canal sluice arches: southward canal outflow current & V-wakes,
#     sluice sill trickle + portcullis drips, and hoist chain / iron bar glints.
# ---------------------------------------------------------------------------
def anim_capital_watergate_n(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    water_ranks = [
        "#143c36",
        "#173f38",
        "#1a4640",
        "#1c4a44",
        "#21584e",
        "#2a6a60",
        "#45716f",
        "#2b7173",
        "#5b7d81",
        "#5c8184",
        "#a7d4db",
    ]
    water_set = set(water_ranks)
    water_rgba = [hex_rgba(c) for c in water_ranks]

    # 1) Hoist chain & bracket glint (x=14..15, x=47..48, y=14..16) + iron portcullis bar sheen
    chain_bright = hex_rgba("#e5e7e4")
    chain_mid = hex_rgba("#c4c6c3")
    chain_sh = hex_rgba("#929491")
    for base_x, ph in ((14, 0), (47, 4)):
        cy_glint = 14 + ((f + ph) % 3)
        for y in range(14, 17):
            if y == cy_glint:
                px[base_x, y] = chain_bright
                px[base_x + 1, y] = chain_mid
            else:
                px[base_x, y] = chain_mid
                px[base_x + 1, y] = chain_sh

    # Subtle traveling specular along the vertical iron portcullis bars (y=21..29)
    bar_xs = (9, 13, 17, 21, 25, 41, 45, 49, 53, 57)
    glint_row = 21 + f  # f=1..7 -> y=22..28
    for bx in bar_xs:
        if 21 <= glint_row <= 29 and glint_row != 27:
            r0, g0, b0, a0 = opx[bx, glint_row]
            if a0 == 255 and rgb_hex((r0, g0, b0, a0)) == "#5b6667":
                px[bx, glint_row] = hex_rgba("#80817f")

    # 2) Sluice sill water lip (y=38..40, x=11..19 & x=43..51) + falling drops from gate spikes (y=31..43)
    for x0, x1, ph in ((11, 19, 0.0), (43, 51, 0.35)):
        for y in range(38, 41):
            for x in range(x0, x1 + 1):
                if rgb_hex(opx[x, y]) == "#45716f":
                    w = math.sin(2 * math.pi * ((x - x0) / 4.5 + (y - 38) * 0.33 - t * 2.0 + ph))
                    if w > 0.58:
                        px[x, y] = hex_rgba("#5c8184")
                    elif w < -0.58:
                        px[x, y] = hex_rgba("#2a6a60")
                    else:
                        px[x, y] = hex_rgba("#45716f")

    drip_cols = ((13, 0), (21, 3), (45, 2), (53, 5))
    for dx, ph_f in drip_cols:
        step = (f + ph_f) % 8
        dy = 31 + int(step * 1.5)
        if 31 <= dy <= 43:
            h0 = rgb_hex(opx[dx, dy])
            if h0 in ("#3e403d", "#595b58", "#757675", "#45716f", "#143c36"):
                px[dx, dy] = hex_rgba("#a7d4db") if step < 3 else hex_rgba("#5c8184")

    # 3) Deep arch water & canal outflow current (y=45..63)
    #    Strictly stay on pixels whose Frame 0 color is in water_set (never touch stone piers or moss!)
    for y in range(45, 64):
        # Scroll orig rows gently downward inside matching channel spans + traveling wave crests
        for x in range(0, 64):
            h0 = rgb_hex(opx[x, y])
            if h0 not in water_set:
                continue
            idx0 = water_ranks.index(h0)
            arch_cx = 15.5 if x < 32 else 47.5
            dx = abs(x - arch_cx)

            if y <= 49:
                # Deep shadowy arch water: slow emerging swell
                swell = math.sin(2 * math.pi * ((y - 45) / 5.0 - t + dx * 0.06))
                delta = 1 if (swell > 0.62 and idx0 < 5) else (-1 if (swell < -0.68 and idx0 > 1) else 0)
                px[x, y] = water_rgba[idx0 + delta]
            elif y <= 55:
                # Mid-channel current: V-wake crests scrolling southward (t = f / 8)
                wake = math.sin(2 * math.pi * ((y - 50) / 4.0 - t + dx * 0.08))
                harmonic = 0.45 * math.cos(2 * math.pi * (x / 7.0 - t * 2.0))
                val = wake + harmonic
                # Sample shifted horizontal neighbor along same row water segment for organic texture
                sx = x - (1 if x < arch_cx else -1) * (f // 3)
                sh = rgb_hex(opx[sx, y]) if (0 <= sx < 64 and rgb_hex(opx[sx, y]) in water_set) else h0
                base_i = water_ranks.index(sh)
                if val > 0.78:
                    px[x, y] = water_rgba[min(8, max(base_i, 7))]
                elif val < -0.68:
                    px[x, y] = water_rgba[max(2, base_i - 1)]
                else:
                    px[x, y] = water_rgba[base_i]
            else:
                # Bright sunlit outflow (y=56..63): lively foam & cyan ripples moving southward and outward
                src_y = 56 + ((y - 56 - (f // 2)) % 8)
                sh = rgb_hex(opx[x, src_y])
                base_i = water_ranks.index(sh) if sh in water_set else idx0
                crest = math.sin(2 * math.pi * ((y - 55) / 4.5 - t + dx * 0.09))
                sparkle = math.sin(2 * math.pi * (x / 6.0 + t * 2.0 - y * 0.2))
                if crest > 0.65 and sparkle > 0.15:
                    px[x, y] = hex_rgba("#a7d4db")
                elif crest > 0.30:
                    px[x, y] = water_rgba[min(10, max(base_i, 8))]
                elif crest < -0.60:
                    px[x, y] = water_rgba[max(4, min(base_i, 5))]
                else:
                    px[x, y] = water_rgba[base_i]
    return fr


# ---------------------------------------------------------------------------
# 01. atlas_biome_interior__hand-interior_alembic (16x16, 8f @8fps, landmark_misc)
#     Spirit-burner flame, boiling green potion, rising neck bubble, brass coil
#     condensation pulse, and distillate droplet into receiving flask.
# ---------------------------------------------------------------------------
def anim_alembic(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    c_or = hex_rgba("#e06a10")
    c_md = hex_rgba("#ea8e3f")
    c_lt = hex_rgba("#f4b370")
    c_yl = hex_rgba("#efdd7d")
    c_hi = hex_rgba("#f0ffff")

    # 1) Spirit-lamp flame under retort (y=10..12)
    #    Keep glass retort bottom outline at y=10 (x=2,3,5,6,7 = #234a66) intact except (4,10) heat spot!
    px[4, 10] = c_yl if f in (1, 2, 5, 6) else c_lt
    for x in range(2, 8):
        px[x, 11] = (0, 0, 0, 0)
        px[x, 12] = (0, 0, 0, 0)

    if f % 4 == 0:
        px[3, 11], px[4, 11], px[5, 11], px[6, 11] = c_or, c_lt, c_lt, c_or
        px[2, 12], px[3, 12], px[4, 12], px[5, 12], px[6, 12], px[7, 12] = c_or, c_md, c_yl, c_yl, c_md, c_or
    elif f % 4 == 1:
        px[3, 11], px[4, 11], px[5, 11] = c_or, c_yl, c_lt
        px[2, 12], px[3, 12], px[4, 12], px[5, 12], px[6, 12] = c_or, c_lt, c_hi, c_yl, c_or
    elif f % 4 == 2:
        px[4, 11], px[5, 11], px[6, 11] = c_lt, c_yl, c_or
        px[3, 12], px[4, 12], px[5, 12], px[6, 12], px[7, 12] = c_or, c_yl, c_hi, c_lt, c_or
    else:
        px[3, 11], px[4, 11], px[5, 11], px[6, 11] = c_or, c_md, c_yl, c_or
        px[2, 12], px[3, 12], px[4, 12], px[5, 12], px[6, 12], px[7, 12] = c_or, c_md, c_lt, c_yl, c_md, c_or

    # 2) Boiling green potion in left retort (y=8..9, x=1..8)
    g_ramp = [hex_rgba(c) for c in ("#2a6a25", "#3a8a30", "#69ac53", "#98ce76")]
    g_set = {"#2a6a25", "#3a8a30", "#69ac53", "#98ce76"}
    for y in (8, 9):
        for x in range(1, 9):
            if rgb_hex(opx[x, y]) in g_set:
                boil = math.sin(2 * math.pi * (x / 4.0 - t * 2.0 + (y - 8) * 0.35))
                grad = 1.0 - (x - 1) / 8.0
                px[x, y] = ramp_pick(g_ramp, max(0.05, min(1.0, 0.48 * grad + 0.45 * (0.5 + 0.5 * boil))))

    # 3) Vapor bubble rising up retort dome & neck (f=1..7)
    vapor_path = [(4, 7), (5, 6), (4, 5), (5, 3), (4, 2), (5, 1), None, None]
    vp = vapor_path[(f - 1) % 8]
    if vp is not None:
        px[vp[0], vp[1]] = hex_rgba("#f0ffff") if vp[1] <= 5 else hex_rgba("#98ce76")

    # 4) Brass condenser tube pulse (top horizontal y=1..2, x=7..13 & vertical x=12..13, y=2..9)
    coil_path = [None, (8, 1), (10, 1), (12, 1), (12, 3), (12, 5), (12, 7), (12, 9)]
    cp = coil_path[f % 8]
    if cp is not None:
        px[cp[0], cp[1]] = hex_rgba("#efdd7d")
        if cp[0] == 12 and cp[1] >= 3:
            px[13, cp[1]] = hex_rgba("#bfa045")

    # 5) Distillate drop into right receiving flask (x=11..14, y=10..14)
    if f == 1:
        px[12, 11] = hex_rgba("#98ce76")
    elif f == 2:
        px[12, 12] = hex_rgba("#98ce76")
    elif f == 3:
        px[12, 13] = hex_rgba("#f0ffff")
        px[11, 13] = hex_rgba("#98ce76")
        px[13, 13] = hex_rgba("#69ac53")
    elif f == 4:
        px[11, 13] = hex_rgba("#98ce76")
        px[12, 13] = hex_rgba("#69ac53")
        px[13, 13] = hex_rgba("#98ce76")
        px[12, 14] = hex_rgba("#98ce76")
    elif f in (5, 6):
        px[11, 13] = hex_rgba("#69ac53")
        px[14, 13] = hex_rgba("#3a8a30")
    return fr


# ---------------------------------------------------------------------------
# 02. beodeul_city__bd-in_lighthouse_lamp (32x48, 12f @6fps, lighthouse_beacon)
#     360-degree revolving interior lantern focal core sweeping smoothly across
#     all 3 glass pane columns (behind the red iron mullions) + brass crank motion.
# ---------------------------------------------------------------------------
def anim_in_lighthouse_lamp(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig, shadow_fallback=(26, 16, 34))
    px = fr.load()
    opx = orig.load()
    t = f / n

    # Glass + lamp colors inside the 3 cylindrical windows (y=8..28)
    # Note red frame (#dd2912, #7a351e, #572520) is strictly excluded except the 4px center mullion glare!
    glass_set = {
        "#f7fdff",
        "#cbc6e5",
        "#3fa2ae",
        "#524cb1",
        "#2e2b66",
        "#f08a10",
        "#fbc10d",
        "#f4ddcc",
    }

    theta = 2.0 * math.pi * t  # At t=0, sin=0, cos=1 -> front-center at x=15.0!
    sin_th = math.sin(theta)
    cos_th = math.cos(theta)
    lamp_x = 15.0 + 8.2 * sin_th
    lamp_y = 16.5

    for y in range(8, 29):
        for x in range(3, 29):
            h0 = rgb_hex(opx[x, y])
            # Center horizontal red mullions (y=15, 19) have warm glare in origPng when front-center;
            # restore crisp #dd2912 red bar when lamp rotates away, or light up left/right bar when passing!
            if y in (15, 19) and 4 <= x <= 27 and h0 in ("#dd2912", "#f08a10", "#fbc10d"):
                d_bar = abs(x - lamp_x)
                if cos_th > 0.25 and d_bar < 2.3:
                    px[x, y] = hex_rgba("#fbc10d") if d_bar < 1.1 else hex_rgba("#f08a10")
                else:
                    px[x, y] = hex_rgba("#dd2912")
                continue

            if h0 not in glass_set:
                continue

            # Cylindrical glass base shading (left specular highlight at x=4..6, right indigo shadow x=24..27)
            dx = (x - lamp_x) / 1.05
            dy = (y - lamp_y) / 1.35
            d = math.hypot(dx, dy)

            if cos_th >= -0.15:
                # Front pass: brilliant warm white -> gold -> orange core
                core_scale = 0.78 + 0.26 * max(0.0, cos_th)
                if d <= 1.75 * core_scale:
                    px[x, y] = hex_rgba("#f4ddcc") if d > 0.9 else hex_rgba("#f7fdff")
                    continue
                elif d <= 3.15 * core_scale:
                    px[x, y] = hex_rgba("#fbc10d")
                    continue
                elif d <= 4.75 * core_scale:
                    px[x, y] = hex_rgba("#f08a10")
                    continue
            else:
                # Back pass (behind cylinder): smaller muted warm glow seen through cyan glass
                if d <= 2.0:
                    px[x, y] = hex_rgba("#fbc10d") if d < 1.0 else hex_rgba("#f08a10")
                    continue
                elif d <= 3.3:
                    px[x, y] = hex_rgba("#cbc6e5")
                    continue

            # Unlit glass region: preserve crisp cylindrical glass specular on left & indigo shadow on right
            if x <= 5 and (y % 4 in (0, 1)):
                px[x, y] = hex_rgba("#f7fdff") if (x == 4 and y % 4 == 0) else hex_rgba("#cbc6e5")
            elif x <= 7 and (y % 4 in (0, 1, 2)):
                px[x, y] = hex_rgba("#cbc6e5") if (x <= 6 and y % 4 <= 1) else hex_rgba("#3fa2ae")
            elif x >= 26 or (x >= 25 and y % 4 == 2) or y == 28 and x >= 22:
                px[x, y] = hex_rgba("#2e2b66") if (x >= 27 and y % 4 == 2) else hex_rgba("#524cb1")
            elif x >= 18 and y % 4 == 2:
                px[x, y] = hex_rgba("#524cb1")
            else:
                # Subtle cyan sheen near the lamp halo
                px[x, y] = hex_rgba("#cbc6e5") if (d < 6.4 and cos_th > -0.3) else hex_rgba("#3fa2ae")

    # Subtle side beam flare outside glass cage when beam points right (f=2..4) or left (f=8..10)
    for b_ang, strength in ((theta, 1.0), (theta + math.pi, 0.45)):
        dir_x = math.sin(b_ang)
        if abs(dir_x) < 0.55:
            continue
        side = 1 if dir_x > 0 else -1
        start_x = 29 if side > 0 else 2
        reach = 2
        for step in range(reach):
            bx = start_x + side * step
            if 0 <= bx < 32:
                for by in range(14, 20):
                    if opx[bx, by][3] == 0 and ((bx + by) & 1 == 0):
                        px[bx, by] = hex_rgba("#fbc10d") if step == 0 else hex_rgba("#f08a10")

    # Brass hand-crank on pedestal right side (x=27..28, y=38..40) slowly turning!
    for y in (38, 39, 40):
        for x in (27, 28):
            if rgb_hex(opx[x, y]) in ("#c69250", "#572520"):
                px[x, y] = (0, 0, 0, 0)
    px[27, 39] = hex_rgba("#aaaba9")  # axle tip
    crank_pos = (f // 3) % 4
    if crank_pos == 0:
        px[27, 38], px[28, 38] = hex_rgba("#c69250"), hex_rgba("#c69250")
        px[27, 39], px[28, 39] = hex_rgba("#c69250"), hex_rgba("#c69250")
        px[27, 40], px[28, 40] = hex_rgba("#c69250"), hex_rgba("#572520")
    elif crank_pos == 1:
        px[27, 39], px[28, 39] = hex_rgba("#c69250"), hex_rgba("#fbc10d")
        px[28, 40] = hex_rgba("#572520")
    elif crank_pos == 2:
        px[27, 39], px[28, 39] = hex_rgba("#c69250"), hex_rgba("#c69250")
        px[27, 40], px[28, 40] = hex_rgba("#572520"), hex_rgba("#c69250")
        px[27, 41] = hex_rgba("#572520")
    else:
        px[27, 38], px[28, 38] = hex_rgba("#fbc10d"), hex_rgba("#c69250")
        px[27, 39], px[28, 39] = hex_rgba("#c69250"), hex_rgba("#572520")
    return fr


# ---------------------------------------------------------------------------
# 03. beodeul_city__bd-pick-headland-lighthouse-lamp-lens (48x64, 12f @6fps)
#     Revolving 4-panel brass & crystal Fresnel bull's-eye drum + side beam glints
#     + rotary pedestal rollers. Never touches tile (2,0) = x[32..47], y[0..15]!
# ---------------------------------------------------------------------------
def anim_headland_lamp_lens(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n  # 12 frames = 1 quarter-turn (90 deg) of 4-sided symmetric Fresnel drum!

    c_white = hex_rgba("#fffde6")
    c_gold = hex_rgba("#fbc10d")
    c_amber = hex_rgba("#aa7a08")
    c_ochre = hex_rgba("#9b7708")
    c_bronze = hex_rgba("#845c1f")
    c_rib = hex_rgba("#714210")
    c_dark = hex_rgba("#513915")

    lens_modifiable = {
        "#fffde6",
        "#fbc10d",
        "#aa7a08",
        "#9b7708",
        "#845c1f",
        "#714210",
    }

    cx = 20.0
    R = 13.0
    # Quarter-turn angle offset so at t=0 -> 0, at t=1 -> rib_period (identical rib layout to t=0!)
    rib_period = 0.52  # sin(0.52)*13.0 ≈ 6.5px -> ribs at x=13.5, 20.0, 26.5 matching origPng!
    dphi = rib_period * t

    # Revolving bull's-eye focal beam sweeping across the glowing golden drum
    theta_beam = 2.0 * math.pi * t
    focal_x = cx + 8.5 * math.sin(theta_beam)
    focal_front = math.cos(theta_beam)  # +1 at t=0 (front), -1 at t=0.5 (back)

    for y in range(21, 49):
        for x in range(7, 34):
            h0 = rgb_hex(opx[x, y])
            if h0 not in lens_modifiable:
                continue
            # Keep outer vertical frame columns x=7 and x=33 and outer bevel rows y>=46 steady
            if x in (7, 33):
                continue

            nx = max(-0.97, min(0.97, (x - cx) / R))
            phi = math.asin(nx) - dphi  # Rotating drum surface angle

            rib_phase = ((phi + rib_period * 0.5) % rib_period) - rib_period * 0.5
            rib_dist_px = abs(rib_phase) * R * math.cos(math.asin(nx))

            # Preserve origPng's horizontal brass rings at y=21, 23, 37 (with rotating prism notches)
            if y in (23, 37) and abs(x - cx) < 12.0:
                px[x, y] = c_bronze if (x - int(round(t * 6)) < 15 and y in (23, 37)) else c_rib
                continue
            if y == 21 and 12 <= x <= 27:
                px[x, y] = c_rib
                continue

            # Rotating vertical brass ribs across y=22..48
            if rib_dist_px < 0.54 and y >= 22:
                px[x, y] = c_rib
                continue

            # Base golden cylinder shading matching Frame 0's bright #fbc10d core & #aa7a08 bevel!
            edge_u = abs(nx) + max(0.0, (y - 34.0) / 28.0) * 0.55
            # Bull's-eye focal highlight in upper drum (y=22..30) sweeping smoothly with focal_x
            d_focal = math.hypot((x - focal_x) / 1.15, (y - 25.2) / 1.10)
            focal_boost = max(0.0, 1.0 - d_focal / 5.8) * (0.68 + 0.32 * focal_front)

            # Secondary opposite bull's-eye passing across when primary goes behind
            opp_x = cx - 8.5 * math.sin(theta_beam)
            d_opp = math.hypot((x - opp_x) / 1.25, (y - 25.5) / 1.15)
            opp_boost = max(0.0, 1.0 - d_opp / 4.8) * (0.55 - 0.35 * focal_front)
            top_glow = max(focal_boost, opp_boost)

            if y <= 29 and top_glow > 0.42 and abs(nx) < 0.72:
                px[x, y] = c_white
            elif edge_u < 0.62 or top_glow > 0.18:
                px[x, y] = c_gold
            elif edge_u < 0.96:
                px[x, y] = c_amber
            elif edge_u < 1.15:
                px[x, y] = c_bronze
            else:
                px[x, y] = c_rib

    # Sweeping side light rays at y=23..33 (safe: y >= 23, completely outside tile (2,0) y=0..15!)
    beam_pulse = max(0.0, math.sin(math.pi * t))  # Peaks smoothly mid-rotation (f=4..8)
    reach = int(round(6.0 * beam_pulse))
    if reach >= 2:
        for side, sx0 in ((-1, 5), (1, 35)):
            for step in range(reach):
                bx = sx0 + side * step
                if 0 <= bx < 48:
                    u = step / float(reach)
                    lim = int(round((1.0 - u) * beam_pulse * 12.0))
                    for by in range(23, 32):
                        v_w = 1.0 - abs(by - 27.0) / 5.0
                        if opx[bx, by][3] == 0 and int(lim * v_w) > BAYER4[by & 3][bx & 3]:
                            px[bx, by] = c_white if step <= 1 else c_gold

    # Subtle rotary roller / gear tooth travel along pedestal ring y=50..51 (x=10..30)
    for x in range(10, 31):
        tooth = (x - f) % 5
        if tooth == 0:
            px[x, 50] = hex_rgba("#929491")
        elif tooth == 2:
            px[x, 50] = hex_rgba("#3e403d")

    # Top brass finial gleam (y=4..5, x=19..20)
    if f in (3, 4, 5):
        px[19, 4] = c_white
    elif f in (8, 9):
        px[20, 4] = c_white
    return fr


# ---------------------------------------------------------------------------
# 04. beodeul_city__bd-pick-headland-lighthouse-spiral-stair-down (64x64, 12f @6fps)
#     Revolving overhead lighthouse lantern beam sweeping warm highlight & shadow
#     360 degrees around the stone stairwell and descending wooden spiral steps.
#     Strictly modifies ONLY existing opaque pixels -> 0 pixels in `-1` tiles!
# ---------------------------------------------------------------------------
def anim_spiral_stair_down(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    stone_ranks = ["#1c2626", "#2b3934", "#3e403d", "#595b58", "#929491", "#c4c6c3", "#dee0dd"]
    stone_set = set(stone_ranks) - {"#1c2626"}  # Keep outermost #1c2626 outline crisp!
    stone_rgba = [hex_rgba(c) for c in stone_ranks]

    wood_ranks = ["#23180b", "#312210", "#4f331a", "#61401b", "#6f4725", "#83542e", "#885a26", "#b77541"]
    wood_set = set(wood_ranks)
    wood_rgba = [hex_rgba(c) for c in wood_ranks]

    cx, cy = 26.0, 46.0
    # At t=0, beam points upper-left (-2.55 rad) where origPng's brightest #b77541 steps sit!
    beam_ang = -2.55 + 2.0 * math.pi * t
    bx_dir = math.cos(beam_ang)
    by_dir = math.sin(beam_ang)

    for y in range(31, 62):
        for x in range(1, 53):
            r0, g0, b0, a0 = opx[x, y]
            if a0 != 255:
                continue
            h0 = rgb_hex((r0, g0, b0, a0))

            # Central stone newel column (x=21..29, y=36..46): rotate lit side smoothly around cylinder!
            if 21 <= x <= 29 and 36 <= y <= 46 and h0 in stone_set:
                if y <= 38 and h0 == "#dee0dd":
                    # Top cap glints subtly with beam
                    cap_dx = (x - 25.0) * bx_dir + (y - 37.0) * by_dir
                    px[x, y] = hex_rgba("#dee0dd") if cap_dx >= -0.6 else hex_rgba("#c4c6c3")
                    continue
                nx = (x - 25.0) / 4.2
                # Blend delta from t=0 (-2.55 rad) so f=1 / f=11 smoothly transition from origPng!
                lit_now = nx * bx_dir + 0.35 * by_dir
                lit_zero = nx * math.cos(-2.55) + 0.35 * math.sin(-2.55)
                delta = int(round((lit_now - lit_zero) * 1.65))
                idx0 = stone_ranks.index(h0)
                px[x, y] = stone_rgba[max(1, min(6, idx0 + delta))]
                continue

            ang = math.atan2((y - cy) * 1.35, x - cx)
            diff_now = math.cos(ang - beam_ang)
            diff_zero = math.cos(ang - (-2.55))
            d_beam = diff_now - diff_zero

            if h0 in wood_set:
                idx0 = wood_ranks.index(h0)
                # Preserve dark step-riser lines (#23180b, #312210) so step geometry stays razor-sharp
                if idx0 <= 1:
                    shift = 1 if diff_now > 0.78 else 0
                else:
                    shift = int(round(d_beam * 1.55))
                new_idx = max(0, min(len(wood_ranks) - 1, idx0 + shift))
                px[x, y] = wood_rgba[new_idx]
            elif h0 in stone_set:
                idx0 = stone_ranks.index(h0)
                dist = math.hypot(x - cx, (y - cy) * 1.35)
                # Inner stone stairwell wall (35..54) catches stronger rotary lantern sweep than outer curb
                amp = 1.25 if dist < 19.5 else 0.65
                shift = int(round(d_beam * amp))
                new_idx = max(1, min(6, idx0 + shift))
                px[x, y] = stone_rgba[new_idx]
    return fr


# ---------------------------------------------------------------------------
# 05. beodeul_city__bd-pick-headland-lighthouse-spiral-stair-up (64x64, 12f @6fps)
#     Revolving overhead lighthouse lantern beam sweeping 360 degrees around the
#     central stone column & ascending wooden spiral steps. Zero `-1` tile pixels!
# ---------------------------------------------------------------------------
def anim_spiral_stair_up(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    stone_ranks = ["#1c2626", "#2b3934", "#3e403d", "#595b58", "#929491", "#c4c6c3", "#dee0dd"]
    stone_set = set(stone_ranks) - {"#1c2626"}
    stone_rgba = [hex_rgba(c) for c in stone_ranks]

    # Extend intermediate warm wood shades harmonized with origPng's #312210 -> #885a26 -> #b77541
    wood_ranks = ["#312210", "#5c3b1c", "#885a26", "#b77541", "#cfa06b"]
    orig_wood_map = {"#312210": 0, "#885a26": 2, "#b77541": 3}
    wood_rgba = [hex_rgba(c) for c in wood_ranks]

    cx, cy = 25.5, 36.0
    # At t=0, origPng is lit from upper-right (-0.55 rad) on steps x=29..46, y=22..34!
    theta0 = -0.55
    beam_ang = theta0 + 2.0 * math.pi * t
    bx_dir = math.cos(beam_ang)
    by_dir = math.sin(beam_ang)

    for y in range(17, 64):
        for x in range(1, 51):
            r0, g0, b0, a0 = opx[x, y]
            if a0 != 255:
                continue
            h0 = rgb_hex((r0, g0, b0, a0))

            # Central stone pillar (x=21..29, y=18..47)
            if 21 <= x <= 29 and 18 <= y <= 47 and h0 in stone_set:
                if y <= 21 and h0 == "#dee0dd":
                    cap_dot = (x - 25.0) * bx_dir + (y - 20.0) * by_dir
                    px[x, y] = hex_rgba("#dee0dd") if cap_dot >= -0.8 else hex_rgba("#c4c6c3")
                    continue
                nx = (x - 25.0) / 4.0
                # Cylindrical light normal sweep relative to theta0
                lit_now = nx * bx_dir
                lit_zero = nx * math.cos(theta0)
                shift = int(round((lit_now - lit_zero) * 1.55))
                idx0 = stone_ranks.index(h0)
                px[x, y] = stone_rgba[max(1, min(6, idx0 + shift))]
                continue

            ang = math.atan2((y - cy) * 1.15, x - cx)
            diff_now = math.cos(ang - beam_ang)
            diff_zero = math.cos(ang - theta0)
            d_beam = diff_now - diff_zero

            if h0 in orig_wood_map:
                idx0 = orig_wood_map[h0]
                if idx0 == 0:
                    # Dark step shadow lines stay crisp; warm slightly only under direct beam crest
                    shift = 1 if diff_now > 0.76 else 0
                else:
                    shift = int(round(d_beam * 1.15))
                px[x, y] = wood_rgba[max(0, min(4, idx0 + shift))]
            elif h0 in stone_set:
                idx0 = stone_ranks.index(h0)
                shift = int(round(d_beam * 0.95))
                px[x, y] = stone_rgba[max(1, min(5, idx0 + shift))]
    return fr


# ---------------------------------------------------------------------------
# 06. beodeul_city__bd-pick-headland-lighthouse-telescope (32x48, 12f @6fps)
#     Brass telescope barrel specular sweep from revolving beacon + glass objective
#     refraction & starlight glint. Tile (0,0) = x[0..15], y[0..15] untouched!
# ---------------------------------------------------------------------------
def anim_headland_telescope(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    brass_ranks = ["#46280a", "#513915", "#714210", "#845c1f", "#9b7708", "#aa7a08", "#fbc10d", "#f7fdff"]
    brass_set = {"#46280a", "#513915", "#714210", "#845c1f", "#9b7708", "#aa7a08", "#fbc10d"}
    brass_rgba = [hex_rgba(c) for c in brass_ranks]

    # 1) Traveling beacon reflection wave along the diagonal brass spyglass barrel (y=13..33, x=4..29)
    #    Axis coordinate u along barrel from eyepiece (4,30) -> objective (28,15)
    for y in range(13, 34):
        for x in range(4, 30):
            if x < 16 and y < 16:
                continue  # Strictly respect -1 tile (0,0)!
            h0 = rgb_hex(opx[x, y])
            if h0 not in brass_set:
                continue
            idx0 = brass_ranks.index(h0)
            # Keep dark underside shadow (#46280a, #513915) anchored for 3D cylindrical form
            if idx0 <= 1:
                continue
            u = ((x - 4) * 0.85 + (30 - y) * 0.52) / 28.0  # 0 at eyepiece -> 1 at objective bell
            # Smooth specular band sweeping up and back along the polished brass barrel
            band_pos = 0.5 + 0.48 * math.cos(2.0 * math.pi * t)
            glint = math.exp(-((u - band_pos) ** 2) / 0.045)
            # Subtract t=0 contribution at band_pos=0.98 (objective bell, where #fbc10d already sits!)
            glint0 = math.exp(-((u - 0.98) ** 2) / 0.045)
            delta = int(round((glint - glint0 * 0.55) * 1.85))
            new_idx = max(2, min(7 if (idx0 >= 5 and glint > 0.78) else 6, idx0 + delta))
            px[x, y] = brass_rgba[new_idx]

    # 2) Silver mount collar glint (x=14..17, y=24..28, #595b58)
    if f in (5, 6, 7):
        px[15, 24] = hex_rgba("#999cad")
        px[16, 25] = hex_rgba("#999cad")

    # 3) Objective glass lens face refraction & starlight twinkle (x=26..30, y=13..18)
    c_star = hex_rgba("#f7fdff")
    c_lens = hex_rgba("#999cad")
    c_gold = hex_rgba("#fbc10d")
    if f in (1, 2):
        px[28, 16] = c_star
        px[28, 17] = c_lens
        px[29, 17] = c_star
    elif f in (3, 4):
        px[28, 15] = c_star
        px[29, 16] = c_star
        px[28, 17] = c_gold
        px[29, 17] = c_lens
        if f == 3:
            px[30, 16] = c_star  # Crisp 1px lens starlight glint!
            px[29, 13] = c_gold
    elif f in (5, 6):
        px[27, 16] = c_star
        px[28, 17] = c_lens
        px[29, 17] = c_lens
    elif f in (8, 9):
        px[28, 17] = c_lens
        px[29, 16] = c_star
        # Eyepiece tiny reflection at lower-left (4, 28)
        px[4, 28] = c_gold
    elif f in (10, 11):
        px[28, 17] = c_star
        px[29, 17] = c_star if f == 10 else c_lens
    return fr


# ---------------------------------------------------------------------------
# 07. beodeul_city__bd-pick-mountain-pass-brazier (16x32, 12f @6fps, lighthouse_beacon)
#     Wind-swept golden mountain-pass signal flame, drifting smoke wisp & embers,
#     and warm rim reflection on the stone/iron bowl lip.
# ---------------------------------------------------------------------------
def anim_mountain_pass_brazier(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig, shadow_fallback=(26, 35, 35))
    px = fr.load()
    t = f / n

    fire_ramp = [
        hex_rgba("#694b05"),
        hex_rgba("#9b7708"),
        hex_rgba("#c89614"),
        hex_rgba("#fbc10d"),
        hex_rgba("#ecdb95"),
        hex_rgba("#fff8d6"),
    ]
    c_smoke = hex_rgba("#928765")
    c_smoke_lt = hex_rgba("#898a96")

    # Clear upper flame space (y=0..10)
    for y in range(0, 11):
        for x in range(2, 14):
            px[x, y] = (0, 0, 0, 0)

    # Wind-swept mountain beacon flame anchored at (cx=8.0, base y=9.5, height ~5.5px matching orig y=4..9)
    for y in range(4, 10):
        u = (9.5 - y) / 5.5  # 0 at base y=9 -> 1 at tip y=4
        sway = (0.85 * u) * math.sin(2 * math.pi * (t - u * 0.45)) + 0.15 * u
        cx = 7.9 + sway
        half_w = 2.05 * max(0.0, 1.0 - 0.80 * (u ** 1.15)) + 0.25 * math.cos(2 * math.pi * (t * 2.0 - u))
        for x in range(4, 12):
            d = abs(x - cx)
            if d <= half_w + 0.12:
                core = 1.0 - d / max(0.75, half_w + 0.25)
                heat = core * (1.0 - 0.62 * (u ** 1.25)) + 0.10 * math.sin(2 * math.pi * (t * 2.0 + y * 0.3))
                px[x, y] = ramp_pick(fire_ramp, max(0.0, min(0.92, heat)))

    # Subtle glowing coal bridge at y=10 (just above bowl rim y=11) on bright frames
    if f % 3 != 0:
        px[7 + (f % 2), 10] = hex_rgba("#9b7708") if f % 2 == 0 else hex_rgba("#694b05")

    # Mountain-wind smoke wisp & golden spark drifting upward (y=1..4)
    age = t
    sy = int(round(4.0 - age * 3.2))
    sx = int(round(8.2 + age * 1.6 + 0.5 * math.sin(2 * math.pi * t * 2.0)))
    if 1 <= sy <= 4 and 4 <= sx <= 13 and px[sx, sy][3] == 0:
        px[sx, sy] = hex_rgba("#ecdb95") if age < 0.35 else (c_smoke if age < 0.75 else c_smoke_lt)

    age2 = (t + 0.5) % 1.0
    sy2 = int(round(4.2 - age2 * 3.0))
    sx2 = int(round(7.6 + age2 * 1.2 - 0.5 * math.sin(2 * math.pi * t)))
    if 1 <= sy2 <= 4 and 4 <= sx2 <= 13 and px[sx2, sy2][3] == 0:
        px[sx2, sy2] = hex_rgba("#fbc10d") if age2 < 0.30 else c_smoke

    # Warm flickering rim reflection on top lip of brazier bowl (y=11, x=6..9)
    flick = math.sin(2 * math.pi * t * 2.0)
    if flick > 0.25:
        px[7, 11] = c_smoke
        px[8, 11] = c_smoke if flick > 0.65 else hex_rgba("#797a84")
    return fr


# ---------------------------------------------------------------------------
# 08. atlas_biome_interior__hand-interior_galley_stove (32x48, 12f @8fps, fire_flame)
#     Ship's cast-iron galley stove: firebox flames behind vertical grate bars,
#     pulsing hotplate glow, warm brass rail glint, and rising kettle steam puff.
# ---------------------------------------------------------------------------
def anim_galley_stove(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig, shadow_fallback=(28, 20, 24))
    px = fr.load()
    opx = orig.load()
    t = f / n

    # 1) Firebox flames & coals behind vertical grate slots (x=5..12, y=30..37)
    #    Notice origPng rows 32..33 alternate dark/bright red on even/odd x ('bcbcbcbc'),
    #    and rows 34..37 have glowing yellow-peach coals ('98898898').
    grate_ramp = [
        hex_rgba("#0e1216"),
        hex_rgba("#7a101c"),
        hex_rgba("#c30014"),
        hex_rgba("#d73a42"),
        hex_rgba("#e06a10"),
        hex_rgba("#f4b370"),
        hex_rgba("#ffd8a0"),
    ]
    for y in range(30, 38):
        u = (37.0 - y) / 7.0  # 0 at bottom coal bed y=37 -> 1 at top of firebox y=30
        for x in range(5, 13):
            is_bar_col = (x % 2 == 1)  # Odd columns have subtle grate bar attenuation at top
            lick = 0.60 * math.sin(2 * math.pi * (t * 2.0 + x * 0.29 - u * 0.85))
            lick += 0.35 * math.cos(2 * math.pi * (t - x * 0.18 + u * 0.5))
            if y >= 34:
                # Glowing lower coal bed: stays bright peach/gold (#f4b370 / #ffd8a0 / #e06a10)
                v = 0.82 + 0.16 * lick - (0.06 if is_bar_col and y == 34 else 0.0)
                px[x, y] = ramp_pick(grate_ramp, max(0.66, min(1.0, v)))
            elif y >= 32:
                # Mid-firebox red/orange flame tongues
                bar_atten = 0.16 if is_bar_col else 0.0
                v = 0.46 + 0.24 * lick - bar_atten
                px[x, y] = ramp_pick(grate_ramp, max(0.22, min(0.86, v)))
            else:
                # Upper firebox (y=30..31): flame tips licking into dark chamber (#0e1216)
                tip_h = 31.8 - 1.45 * max(0.0, lick + (0.25 if not is_bar_col else -0.15))
                if y >= tip_h:
                    px[x, y] = hex_rgba("#d73a42") if y == 31 and lick > 0.45 else hex_rgba("#c30014")
                else:
                    px[x, y] = hex_rgba("#0e1216")

    # 2) Center cast-iron hotplate burner glow (center x=16, y=21) & brass rail glint (y=25)
    hp_pulse = 0.5 + 0.5 * math.cos(2 * math.pi * t)
    px[16, 21] = hex_rgba("#ffd8a0") if hp_pulse > 0.72 else (hex_rgba("#f4b370") if hp_pulse > 0.25 else hex_rgba("#d73a42"))
    if hp_pulse > 0.68:
        px[15, 21] = hex_rgba("#d73a42")
        px[17, 21] = hex_rgba("#d73a42")

    # Subtle firelight reflection traveling on left half of brass rail (y=25, x=2..14)
    glint_x = 5 + int(round(3.5 + 3.5 * math.sin(2 * math.pi * t)))
    if 2 <= glint_x <= 14:
        px[glint_x, 25] = hex_rgba("#ffd8a0")

    # 3) Rising steam puff from left stove vent (x=5..10, y=8..16)
    c_st_hi = hex_rgba("#dadae2")
    c_st_md = hex_rgba("#a3acb5")
    c_st_dk = hex_rgba("#5a5a66")

    # Clear transparent steam area above stove top (y=8..14, x=5..10)
    for y in range(8, 15):
        for x in range(5, 11):
            if opx[x, y][3] == 0 or rgb_hex(opx[x, y]) in ("#5a5a66", "#dadae2"):
                px[x, y] = (0, 0, 0, 0)

    # Vent mouth at y=15..16 (preserve stove border #0e1216 and #363e47 around it)
    px[7, 16] = c_st_hi if f % 2 == 0 else c_st_md
    for x in (5, 6, 7, 8):
        px[x, 15] = c_st_dk
    px[7 + (1 if f in (3, 4, 5) else 0), 15] = c_st_hi

    # Two phased steam puffs rising smoothly from y=14 up to y=9
    for puff_ph in (0.0, 0.5):
        age = (t + puff_ph) % 1.0  # 0 at vent -> 1 dissipated high
        cy = 14.2 - age * 5.2
        cx = 7.2 + 0.85 * math.sin(2 * math.pi * (age * 1.1 + puff_ph))
        iy = int(round(cy))
        ix = int(round(cx))
        if 9 <= iy <= 14 and 5 <= ix <= 10:
            if age < 0.38:
                px[ix, iy] = c_st_hi
                if ix - 1 >= 5:
                    px[ix - 1, iy] = c_st_dk
                if ix + 1 <= 10:
                    px[ix + 1, iy] = c_st_dk
                if iy - 1 >= 9:
                    px[ix, iy - 1] = c_st_dk
            elif age < 0.72:
                px[ix, iy] = c_st_md
                if ix + 1 <= 10 and iy >= 10:
                    px[ix + 1, iy] = c_st_dk
            elif age < 0.90:
                px[ix, iy] = c_st_dk
    return fr


# ---------------------------------------------------------------------------
# 09. atlas_biome_interior__hand-interior_great_brazier (32x32, 12f @8fps, fire_flame)
#     Smoldering 2x2 iron/gold brazier: breathing sub-surface red-orange embers
#     in the charcoal bed, delicate ash-smoke wisps & pinpoint sparks, gold glint.
# ---------------------------------------------------------------------------
def anim_great_brazier_unlit(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig, shadow_fallback=(28, 20, 24))
    px = fr.load()
    opx = orig.load()
    t = f / n

    coal_modifiable = {"#131317", "#1e1e24", "#2a2a32", "#49505d", "#606878", "#828a95", "#713005", "#a84d0a"}
    ember_ramp = [
        hex_rgba("#1e1e24"),
        hex_rgba("#2a2a32"),
        hex_rgba("#713005"),
        hex_rgba("#a84d0a"),
        hex_rgba("#e06a10"),
        hex_rgba("#dfc872"),
    ]

    # 1) Breathing smoldering ember pockets inside coal bed (y=7..11, x=5..26)
    pockets = (
        (15.0, 9.0, 0.00),   # Matches origPng's (15,9)=#a84d0a
        (20.0, 10.0, 0.28),  # Matches origPng's (20,10)=#713005
        (10.5, 9.0, 0.58),
        (22.5, 8.5, 0.80),
    )
    for y in range(7, 12):
        for x in range(5, 27):
            h0 = rgb_hex(opx[x, y])
            if h0 not in coal_modifiable:
                continue
            best_heat = 0.0
            for px0, py0, ph in pockets:
                d = math.hypot((x - px0) / 1.35, y - py0)
                pulse = 0.55 + 0.45 * math.cos(2 * math.pi * (t + ph))
                heat = max(0.0, 1.0 - d / 2.6) * pulse
                if heat > best_heat:
                    best_heat = heat
            if best_heat > 0.36:
                px[x, y] = ramp_pick(ember_ramp, min(1.0, 0.32 + (best_heat - 0.36) * 1.15))
            elif h0 in ("#713005", "#a84d0a") and best_heat <= 0.36:
                px[x, y] = hex_rgba("#713005") if best_heat > 0.20 else hex_rgba("#2a2a32")

    # 2) Slender rising smoke wisps & tiny pinpoint spark above coal bed (y=0..6, x=9..23)
    c_sm_dk = hex_rgba("#49505d")
    c_sm_lt = hex_rgba("#828a95")
    for w_idx, (wx0, ph) in enumerate(((14.5, 0.0), (20.0, 0.5))):
        age = (t + ph) % 1.0
        if age < 0.08:
            continue  # Clean transition from Frame 0
        sy = int(round(6.0 - age * 5.5))
        sx = int(round(wx0 + 1.1 * math.sin(2 * math.pi * (age + w_idx * 0.35))))
        if 0 <= sy <= 5 and 8 <= sx <= 24 and opx[sx, sy][3] == 0:
            px[sx, sy] = c_sm_lt if 0.25 < age < 0.65 else c_sm_dk
            if 0.30 < age < 0.70 and sy + 1 <= 5 and opx[sx, sy + 1][3] == 0:
                px[sx, sy + 1] = c_sm_dk

    # Occasional tiny glowing spark popping from coal pocket
    if f in (2, 3, 4):
        sp_y = 7 - (f - 1)
        sp_x = 15 + (f - 2)
        if 0 <= sp_y <= 6 and opx[sp_x, sp_y][3] == 0:
            px[sp_x, sp_y] = hex_rgba("#dfc872") if f == 2 else hex_rgba("#a84d0a")
    elif f in (8, 9):
        sp_y = 6 - (f - 8)
        sp_x = 20
        if 0 <= sp_y <= 6 and opx[sp_x, sp_y][3] == 0:
            px[sp_x, sp_y] = hex_rgba("#a84d0a")

    # 3) Subtle gold band shimmer (y=14..15)
    gold_ranks = ["#5c4108", "#7e5c10", "#bfa045", "#dfc872", "#fff0a0"]
    gold_set = set(gold_ranks)
    gold_rgba = [hex_rgba(c) for c in gold_ranks]
    for y in (14, 15):
        for x in range(3, 29):
            h0 = rgb_hex(opx[x, y])
            if h0 in gold_set:
                idx0 = gold_ranks.index(h0)
                sh = math.sin(2 * math.pi * (t + x * 0.08))
                delta = 1 if (sh > 0.72 and idx0 < 4) else (-1 if (sh < -0.75 and idx0 > 0) else 0)
                px[x, y] = gold_rgba[idx0 + delta]
    return fr


# ---------------------------------------------------------------------------
# 10. atlas_biome_interior__hand-interior_great_stone_brazier (32x32, 12f @8fps)
#     Smoldering 2x2 Beodeul-stone brazier: glowing charcoal draft wave across
#     bowl interior + curling warm ash-smoke wisps & tiny spark. Zero #000000!
# ---------------------------------------------------------------------------
def anim_great_stone_brazier_unlit(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig, shadow_fallback=(30, 30, 36))
    px = fr.load()
    opx = orig.load()
    t = f / n

    coal_set = {"#1a0e06", "#63310b", "#744e2c", "#9a5435", "#645c54", "#8e8378", "#b9ab9d", "#d0c4b6"}
    ember_ramp = [
        hex_rgba("#1a0e06"),
        hex_rgba("#63310b"),
        hex_rgba("#9a5435"),
        hex_rgba("#e06a10"),
        hex_rgba("#f4b370"),
    ]
    ash_ramp = [
        hex_rgba("#1a0e06"),
        hex_rgba("#645c54"),
        hex_rgba("#8e8378"),
        hex_rgba("#b9ab9d"),
        hex_rgba("#d0c4b6"),
    ]

    # 1) Draft wave breathing across the glowing charcoal clusters (y=5..11, x=4..27)
    for y in range(5, 12):
        for x in range(4, 28):
            h0 = rgb_hex(opx[x, y])
            if h0 not in coal_set:
                continue
            draft = math.sin(2 * math.pi * (x / 9.5 - t + (y - 5) * 0.14))
            pulse = 0.45 * math.cos(2 * math.pi * (t * 2.0 - x * 0.11))
            w = 0.65 * draft + 0.35 * pulse

            if h0 in ("#63310b", "#744e2c", "#9a5435"):
                base_v = 0.52 if h0 == "#9a5435" else 0.32
                px[x, y] = ramp_pick(ember_ramp, max(0.08, min(1.0, base_v + 0.42 * w)))
            elif h0 == "#1a0e06":
                if w > 0.58:
                    px[x, y] = hex_rgba("#63310b")
            else:
                # Warm ash highlights (#645c54, #8e8378, #b9ab9d, #d0c4b6)
                idx0 = ["#1a0e06", "#645c54", "#8e8378", "#b9ab9d", "#d0c4b6"].index(h0)
                delta = 1 if (w > 0.55 and idx0 < 4) else (-1 if (w < -0.55 and idx0 > 1) else 0)
                px[x, y] = ash_ramp[idx0 + delta]

    # 2) Rising smoke wisps & spark above stone bowl rim (y=0..4, x=8..23)
    for w_idx, (wx0, ph) in enumerate(((12.0, 0.0), (19.5, 0.5))):
        age = (t + ph) % 1.0
        if age < 0.08:
            continue
        sy = int(round(3.8 - age * 3.8))
        sx = int(round(wx0 + 1.0 * math.sin(2 * math.pi * (age + w_idx * 0.4))))
        if 0 <= sy <= 3 and 7 <= sx <= 24 and opx[sx, sy][3] == 0:
            px[sx, sy] = hex_rgba("#b9ab9d") if 0.2 < age < 0.6 else hex_rgba("#645c54")

    if f in (3, 4, 5):
        sy = 5 - (f - 2)
        sx = 16 + (f - 3)
        if 0 <= sy <= 3 and opx[sx, sy][3] == 0:
            px[sx, sy] = hex_rgba("#f4b370") if f == 3 else hex_rgba("#9a5435")
    return fr


# ---------------------------------------------------------------------------
# 11. atlas_biome_interior__hand-interior_great_stone_brazier_lit (32x48, 12f @8fps)
#     Roaring 3-tongue bonfire matching Frame 0's silhouette & volume + broad
#     white-hot lower flame sheet + organic coal bed shimmer + 4 rising sparks.
# ---------------------------------------------------------------------------
def anim_great_stone_brazier_lit(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig, shadow_fallback=(30, 30, 36))
    px = fr.load()
    opx = orig.load()
    t = f / n

    fire_ranks = ["#a84d0a", "#e06a10", "#ea8e3f", "#f4b370", "#efdd7d", "#ffd8a0", "#fff8b0"]
    fire_set = set(fire_ranks)
    fire_ramp = [hex_rgba(c) for c in fire_ranks]

    # Clear open flame region (y=1..23), leaving stone rim flanks untouched!
    for y in range(1, 24):
        for x in range(1, 31):
            r0, g0, b0, a0 = opx[x, y]
            if a0 == 0 or rgb_hex((r0, g0, b0, a0)) in fire_set:
                px[x, y] = (0, 0, 0, 0)

    tongues = (
        (6.0, 11.2, 4.0, 0.00),
        (12.6, 19.8, 5.6, 0.33),
        (21.6, 14.8, 5.0, 0.67),
    )
    for y in range(3, 24):
        dy = 23.5 - y
        for x in range(2, 29):
            r0, g0, b0, a0 = opx[x, y]
            if a0 == 255 and rgb_hex((r0, g0, b0, a0)) not in fire_set:
                continue  # Never overwrite stone bowl rim!
            heat = 0.0
            for bx, th, bw, ph in tongues:
                eff_h = th * (0.92 + 0.12 * math.sin(2 * math.pi * (t + ph)))
                u = dy / eff_h
                if u > 1.04:
                    continue
                sway = (1.20 * u) * math.sin(2 * math.pi * (t - u * 0.58 + ph))
                cx = bx + sway
                w_here = bw * max(0.0, 1.0 - 0.76 * (u ** 1.15))
                d = abs(x - cx)
                if d <= w_here + 0.55:
                    contrib = max(0.0, 1.0 - d / max(0.9, w_here + 0.35)) * (1.0 - 0.30 * max(0.0, u))
                    heat = max(heat, contrib)

            # Broad connected white-hot flame sheet across lower bowl (y=18..23) matching Frame 0
            if dy <= 6.2 and 3 <= x <= 27:
                edge_dist = max(0.0, abs(x - 15.2) / 12.6)
                sheet = (1.0 - dy / 6.8) * (1.0 - (edge_dist ** 2.2))
                sheet += 0.10 * math.sin(2 * math.pi * (t * 2.0 + x * 0.16))
                heat = max(heat, sheet * 1.06)

            if heat > 0.14:
                px[x, y] = ramp_pick(fire_ramp, min(1.0, (heat - 0.14) / 0.70))

    # Glowing coal bed shimmer in y=24..27 anchored around Frame 0's exact coal pixels
    for y in range(24, 28):
        for x in range(4, 28):
            h0 = rgb_hex(opx[x, y])
            if h0 in fire_set:
                idx0 = fire_ranks.index(h0)
                w = math.sin(2 * math.pi * (t * 2.0 + x * 0.25 - y * 0.35))
                delta = 1 if (w > 0.45 and idx0 < 6) else (-1 if (w < -0.45 and idx0 > 0) else 0)
                px[x, y] = fire_ramp[idx0 + delta]

    # Four rising ember sparks anchored to Frame 0's sparks ((20,3), (9,5), (24,8))
    sparks = ((20.0, 3.5, 0.0), (9.0, 5.5, 0.25), (24.0, 8.5, 0.55), (14.0, 4.5, 0.80))
    for i, (sx0, sy0, ph) in enumerate(sparks):
        age = (t + ph) % 1.0
        sy = int(round(sy0 + 1.8 - age * 4.8))
        sx = int(round(sx0 + math.sin(2 * math.pi * (age + i * 0.22)) * 1.1))
        if 1 <= sy <= 11 and 2 <= sx <= 29 and px[sx, sy][3] == 0:
            px[sx, sy] = hex_rgba("#ea8e3f") if age > 0.38 else hex_rgba("#ffd8a0")
    return fr


# ---------------------------------------------------------------------------
# 12. atlas_biome_interior__hand-interior_stone_brazier (16x32, 12f @8fps, fire_flame)
#     1x2 smoldering stone brazier: glowing charcoal pulse + gentle curling smoke
#     wisp & tiny ember spark.
# ---------------------------------------------------------------------------
def anim_stone_brazier_unlit(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig, shadow_fallback=(30, 30, 36))
    px = fr.load()
    opx = orig.load()
    t = f / n

    coal_set = {"#1a0e06", "#3a3530", "#63310b", "#6d3b15", "#9a5435", "#8e8378", "#b9ab9d", "#d0c4b6"}
    ember_ramp = [
        hex_rgba("#1a0e06"),
        hex_rgba("#63310b"),
        hex_rgba("#9a5435"),
        hex_rgba("#e06a10"),
        hex_rgba("#d0c4b6"),
    ]

    for y in range(6, 12):
        for x in range(3, 13):
            h0 = rgb_hex(opx[x, y])
            if h0 not in coal_set:
                continue
            # Keep top coal outline (y=6, #1a0e06) steady except 1 breathing vent pixel
            if y == 6 and x != 8:
                continue
            w = 0.65 * math.sin(2 * math.pi * (x / 5.5 - t + (y - 7) * 0.25))
            w += 0.35 * math.cos(2 * math.pi * (t * 2.0 + x * 0.2))
            if h0 in ("#63310b", "#6d3b15", "#9a5435"):
                base_v = 0.55 if h0 == "#9a5435" else 0.34
                px[x, y] = ramp_pick(ember_ramp, max(0.08, min(1.0, base_v + 0.40 * w)))
            elif h0 in ("#8e8378", "#b9ab9d", "#d0c4b6"):
                px[x, y] = hex_rgba("#d0c4b6") if w > 0.25 else (hex_rgba("#b9ab9d") if w > -0.35 else hex_rgba("#8e8378"))
            elif h0 == "#1a0e06" and w > 0.62:
                px[x, y] = hex_rgba("#63310b")

    # Curling smoke wisp & ember pop above coal mound (y=1..5, x=5..11)
    age = t
    if age >= 0.08:
        sy = int(round(5.2 - age * 4.2))
        sx = int(round(7.8 + 0.9 * math.sin(2 * math.pi * age)))
        if 1 <= sy <= 5 and 5 <= sx <= 11 and opx[sx, sy][3] == 0:
            px[sx, sy] = hex_rgba("#b9ab9d") if age < 0.45 else hex_rgba("#596470")
    if f in (4, 5, 6):
        sy2 = 6 - (f - 3)
        sx2 = 7 + ((f - 4) & 1)
        if 1 <= sy2 <= 5 and opx[sx2, sy2][3] == 0:
            px[sx2, sy2] = hex_rgba("#e06a10") if f == 4 else hex_rgba("#9a5435")
    return fr


# ---------------------------------------------------------------------------
# 13. atlas_biome_interior__hand-interior_stone_brazier_lit (16x48, 12f @8fps)
#     1x3 burning stone brazier: 2 asymmetric dancing flame tongues matching
#     Frame 0's tall silhouette (y=8..24) + rising sparks + glowing bowl coals.
# ---------------------------------------------------------------------------
def anim_stone_brazier_lit(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig, shadow_fallback=(30, 30, 36))
    px = fr.load()
    opx = orig.load()
    t = f / n

    fire_ranks = ["#a84d0a", "#e06a10", "#ea8e3f", "#dfc24a", "#efdd7d", "#fff8b0"]
    fire_set = set(fire_ranks)
    fire_ramp = [hex_rgba(c) for c in fire_ranks]

    # Clear flame space above stone bowl (y=0..24)
    for y in range(0, 25):
        for x in range(1, 15):
            px[x, y] = (0, 0, 0, 0)

    # Calibrated to Frame 0: main tongue at x≈7.2 reaching y=8, right tongue at x≈11.5 reaching y=13
    tongues = (
        (7.2, 16.5, 4.1, 0.00),
        (11.4, 11.5, 2.5, 0.42),
    )
    for y in range(7, 25):
        dy = 24.5 - y
        for x in range(2, 15):
            heat = 0.0
            for bx, th, bw, ph in tongues:
                eff_h = th * (0.93 + 0.11 * math.cos(2 * math.pi * (t + ph)))
                u = dy / eff_h
                if u > 1.04:
                    continue
                sway = (1.05 * u) * math.sin(2 * math.pi * (t - u * 0.65 + ph))
                cx = bx + sway
                w_here = bw * max(0.0, 1.0 - 0.78 * (u ** 1.15))
                d = abs(x - cx)
                if d <= w_here + 0.40:
                    contrib = max(0.0, 1.0 - d / max(0.85, w_here + 0.28)) * (1.0 - 0.34 * max(0.0, u))
                    heat = max(heat, contrib)

            # Luminous core boost at y=17..21 around x=6..9 matching origPng's #fff8b0 heart
            if 3.2 <= dy <= 8.0:
                core_d = math.hypot((x - (7.4 + 0.35 * math.sin(2 * math.pi * t))) / 2.6, (dy - 5.2) / 2.8)
                if core_d < 1.0:
                    heat = max(heat, 0.88 + 0.12 * (1.0 - core_d))

            if heat > 0.15:
                px[x, y] = ramp_pick(fire_ramp, min(1.0, (heat - 0.15) / 0.72))

    # Rising sparks (y=3..11)
    for sp_i, (bx0, sy0, ph) in enumerate(((7.0, 7.5, 0.0), (11.5, 12.0, 0.5))):
        age = (t + ph) % 1.0
        sy = int(round(sy0 - age * 4.5))
        sx = int(round(bx0 + 0.9 * math.sin(2 * math.pi * (age + sp_i * 0.3))))
        if 2 <= sy <= 11 and 2 <= sx <= 14 and px[sx, sy][3] == 0:
            px[sx, sy] = hex_rgba("#efdd7d") if age < 0.45 else hex_rgba("#e06a10")

    # Coal bed pulse inside bowl (y=25..28, x=3..12)
    for y in range(25, 29):
        for x in range(3, 13):
            h0 = rgb_hex(opx[x, y])
            if h0 in fire_set:
                idx0 = fire_ranks.index(h0)
                w = math.sin(2 * math.pi * (t * 2.0 + x * 0.28 - y * 0.35))
                delta = 1 if (w > 0.45 and idx0 < 5) else (-1 if (w < -0.45 and idx0 > 0) else 0)
                px[x, y] = fire_ramp[idx0 + delta]
    return fr


# ---------------------------------------------------------------------------
# 14. atlas_biome_interior__hand-interior_stove (16x32, 12f @8fps, fire_flame)
#     1x2 forge/hearth stove: preserves the tilted copper boiler dome on top-left
#     (with subtle warm specular heat-gleam), churns roaring fire behind the 2
#     vertical iron grate bars (x=7, 10 at y=21..25), pulses warm glow on the
#     brick hearth apron (y=28..30), and puffs heat/smoke wisps at chimney lip!
# ---------------------------------------------------------------------------
def anim_interior_stove(orig: Image.Image, f: int, n: int) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    stove_fire_ranks = [
        "#2e1830",
        "#4a2236",
        "#6b2c2b",
        "#893437",
        "#ac5640",
        "#d07a2c",
        "#e8a448",
        "#ecd060",
        "#f6cc7c",
        "#f8eca0",
        "#faf3dc",
    ]
    stove_fire_rgba = [hex_rgba(c) for c in stove_fire_ranks]

    # 1) Copper boiler dome on top-left (x=1..8, y=5..11): keep exact silhouette & outline,
    #    add gentle warm fire-reflected sheen ripple across the polished copper highlight!
    copper_inner = {
        "#6b2c2b",
        "#893437",
        "#ac5640",
        "#d07a2c",
        "#e8a448",
        "#ecd060",
        "#f6cc7c",
        "#f8eca0",
        "#faf3dc",
    }
    for y in range(5, 12):
        for x in range(1, 9):
            h0 = rgb_hex(opx[x, y])
            if h0 in copper_inner:
                idx0 = stove_fire_ranks.index(h0)
                sheen = math.sin(2 * math.pi * (t - (x * 0.14 + y * 0.12)))
                delta = 1 if (sheen > 0.62 and idx0 < 10) else (-1 if (sheen < -0.68 and idx0 > 3) else 0)
                px[x, y] = stove_fire_rgba[idx0 + delta]

    # 2) Subtle heat/smoke shimmer above/at right chimney lip (x=9..14, y=0..2) & steam wisp left of pipe (x=8..9, y=1..4)
    for w_idx, (wx0, ph) in enumerate(((8.5, 0.0), (8.0, 0.5))):
        age = (t + ph) % 1.0
        if age < 0.10:
            continue
        sy = int(round(4.2 - age * 3.8))
        sx = int(round(wx0 - 0.8 * math.sin(2 * math.pi * (age + w_idx * 0.3))))
        if 0 <= sy <= 4 and 6 <= sx <= 9 and opx[sx, sy][3] == 0:
            px[sx, sy] = hex_rgba("#848a92") if age < 0.45 else hex_rgba("#484a58")

    # 3) Lower arched firebox behind the 2 vertical iron bars (x=5..13, y=20..26)
    lower_fire_set = set(stove_fire_ranks) | {"#641a30", "#8e2a30", "#a85420", "#aa8024", "#d4ac38"}
    for y in range(20, 27):
        u = (26.0 - y) / 6.0  # 0 at hearth sill y=26 -> 1 at arch top y=20
        for x in range(5, 14):
            h0 = rgb_hex(opx[x, y])
            # Keep the vertical iron grate bars (#14121f, #1c1c2c at x=7, 10) and stone arch untouched!
            if h0 not in lower_fire_set:
                continue
            lick = 0.58 * math.sin(2 * math.pi * (t * 2.0 + x * 0.33 - u * 0.85))
            lick += 0.32 * math.cos(2 * math.pi * (t - x * 0.22 + u * 0.4))
            radial = 1.0 - abs(x - 8.5) / 5.0
            v = radial * (1.0 - 0.38 * abs(u - 0.30)) + 0.30 * lick
            px[x, y] = ramp_pick(stove_fire_rgba, max(0.14, min(1.0, v)))

    # 4) Warm hearth floor glow on brick apron (y=28..30, x=1..14)
    apron_ranks = ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#d07a2c", "#e8a448"]
    apron_set = set(apron_ranks)
    apron_rgba = [hex_rgba(c) for c in apron_ranks]
    for y in range(28, 31):
        for x in range(1, 15):
            h0 = rgb_hex(opx[x, y])
            if h0 in apron_set:
                idx0 = apron_ranks.index(h0)
                dist_c = abs(x - 8.0) / 7.0
                glow_pulse = math.sin(2 * math.pi * (t * 2.0 - dist_c * 0.35))
                delta = 1 if (glow_pulse > 0.42 and idx0 < 7 and dist_c < 0.75) else (-1 if (glow_pulse < -0.52 and idx0 > 1) else 0)
                px[x, y] = apron_rgba[idx0 + delta]
    return fr


# ---------------------------------------------------------------------------
# 15 & 16. Dungeon Bronze Brazier (red-gold & blue wisp) (16x32, 12f @8fps)
#          Note: wisp variant has tiles=[52785, -1], so y=16..31 stays 100% empty!
# ---------------------------------------------------------------------------
def _anim_dgn_brazier_common(
    orig: Image.Image,
    f: int,
    n: int,
    fire_hexes: tuple[str, str, str, str, str],
    rim_glint_hex: str,
    is_wisp: bool = False,
) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    opx = orig.load()
    t = f / n

    fire_set = set(fire_hexes)
    fire_ramp = [hex_rgba(c) for c in fire_hexes]  # dark -> mid -> bright -> light -> core

    # Clear upper flame region (y=0..12), plus flame pixels in y=13..15 (leaving bronze rim intact!)
    for y in range(0, 16):
        for x in range(0, 16):
            r0, g0, b0, a0 = opx[x, y]
            if y <= 12:
                px[x, y] = (0, 0, 0, 0)
            elif a0 == 255 and rgb_hex((r0, g0, b0, a0)) in fire_set:
                px[x, y] = fire_ramp[1]

    # Calibrated to Frame 0's twin tongues: left tongue x≈5.6 (up to y=5), right tongue x≈9.4 (up to y=6)
    tongues = (
        (5.7, 9.2, 2.7, 0.00),
        (9.4, 8.2, 2.4, 0.45),
    )
    sway_freq = 2.0 if is_wisp else 1.0
    for y in range(4, 16):
        dy = 14.5 - y
        for x in range(2, 14):
            r0, g0, b0, a0 = opx[x, y]
            # Never overwrite the bronze bowl rim at y=13..15!
            if y >= 13 and a0 == 255 and rgb_hex((r0, g0, b0, a0)) not in fire_set:
                continue
            if y >= 14 and a0 == 0:
                continue

            heat = 0.0
            for bx, th, bw, ph in tongues:
                eff_h = th * (0.92 + 0.13 * math.cos(2 * math.pi * (t + ph)))
                u = max(0.0, dy / eff_h)
                if u > 1.05:
                    continue
                sway = (0.95 * u) * math.sin(2 * math.pi * (t * sway_freq - u * 0.65 + ph))
                cx = bx + sway
                w_here = bw * max(0.0, 1.0 - 0.76 * (u ** 1.15))
                d = abs(x - cx)
                if d <= w_here + 0.35:
                    contrib = max(0.0, 1.0 - d / max(0.85, w_here + 0.25)) * (1.0 - 0.32 * max(0.0, u))
                    heat = max(heat, contrib)

            # White/cyan hot core in lower cradle (y=11..13, x=6..9) matching Frame 0
            if 1.0 <= dy <= 3.8:
                cd = math.hypot((x - (7.5 + 0.35 * math.sin(2 * math.pi * t))) / 2.2, (dy - 2.3) / 1.8)
                if cd < 1.0:
                    heat = max(heat, 0.86 + 0.14 * (1.0 - cd))

            if heat > 0.16:
                # Map onto upper 4 ramp steps [1..4] above rim, full [0..4] at rim shadow
                idx_min = 0 if y >= 14 else 1
                sub_ramp = fire_ramp[idx_min:]
                px[x, y] = ramp_pick(sub_ramp, min(1.0, (heat - 0.16) / 0.72))

    # Detached rising sparks / soul-motes matching Frame 0's (8,4) spark!
    sparks = ((8.0, 4.2, 0.0), (5.5, 5.2, 0.5))
    for i, (sx0, sy0, ph) in enumerate(sparks):
        age = (t + ph) % 1.0
        sy = int(round(sy0 - age * 3.5))
        sx = int(round(sx0 + math.sin(2 * math.pi * (age + i * 0.35)) * 0.9))
        if 1 <= sy <= 6 and 3 <= sx <= 12 and px[sx, sy][3] == 0:
            px[sx, sy] = fire_ramp[3] if age < 0.40 else fire_ramp[2]

    # Subtle bronze rim reflection at y=13 (x=3..4 and x=11..12)
    if f % 4 in (1, 2):
        px[3, 13] = hex_rgba(rim_glint_hex)
    elif f % 4 == 3:
        px[11, 13] = hex_rgba(rim_glint_hex)
    return fr


def anim_dgn_brazier(orig: Image.Image, f: int, n: int) -> Image.Image:
    return _anim_dgn_brazier_common(
        orig,
        f,
        n,
        fire_hexes=("#a40100", "#dd2912", "#f08a10", "#fbc10d", "#fff0c0"),
        rim_glint_hex="#f0df97",
        is_wisp=False,
    )


def anim_dgn_brazier_wisp(orig: Image.Image, f: int, n: int) -> Image.Image:
    return _anim_dgn_brazier_common(
        orig,
        f,
        n,
        fire_hexes=("#0065a3", "#008cd9", "#5dbaf7", "#80dfff", "#deffff"),
        rim_glint_hex="#80dfff",
        is_wisp=True,
    )


# ---------------------------------------------------------------------------
# 17 & 18. Dungeon Wall Torch (red-gold & blue wisp) (16x32, 12f @8fps)
#          Upward-drafting wall-torch flame anchored to Frame 0's slight
#          rightward draft lean + detached sparks + basket coal pulse + bracket glint.
# ---------------------------------------------------------------------------
def _anim_dgn_torch_wall_common(
    orig: Image.Image,
    f: int,
    n: int,
    fire_hexes: tuple[str, str, str, str, str],
    bracket_glint_hex: str,
    is_wisp: bool = False,
) -> Image.Image:
    fr = make_clean_base_frame(orig)
    px = fr.load()
    t = f / n

    fire_ramp = [hex_rgba(c) for c in fire_hexes]  # [0]=coal, [1]=outer, [2]=mid, [3]=inner, [4]=core

    # Clear upper flame area (y=0..14)
    for y in range(0, 15):
        for x in range(1, 15):
            px[x, y] = (0, 0, 0, 0)

    # Flame body y=4..14: base centered at x=8.0 (width ~7px at y=14), gently drafting toward x=8.6 near tip y=4
    sway_mult = 1.20 if is_wisp else 1.00
    for y in range(4, 15):
        u = (14.2 - y) / 10.2  # 0 at basket lip y=14 -> 1 at tip y=4
        sway = (1.05 * sway_mult * u) * math.sin(2 * math.pi * (t - u * 0.58))
        if is_wisp:
            sway += (0.35 * u) * math.sin(4 * math.pi * (t - u * 0.35))
        cx = 8.0 + 0.65 * u + sway
        half_w = 4.35 * max(0.0, 1.0 - 0.78 * (u ** 1.12)) + 0.35 * math.cos(2 * math.pi * (t * 2.0 - u))

        for x in range(3, 14):
            d = abs(x - cx)
            lick = 0.32 * math.sin(2 * math.pi * (t * 2.0 + x * 0.32 - u * 0.9))
            eff_w = half_w + (lick if 0.15 < u < 0.80 else 0.0)
            if d <= eff_w:
                if y == 14:
                    # Solid base lip matching origPng's row 14 ('0000000' = mid flame color)
                    px[x, y] = fire_ramp[2] if d > 1.2 else fire_ramp[3]
                else:
                    core = 1.0 - d / max(0.9, eff_w)
                    heat = core * (1.0 - 0.34 * u)
                    px[x, y] = ramp_pick(fire_ramp[1:], max(0.0, min(1.0, heat)))

    # Detached rising sparks / wisp motes matching Frame 0's (8,0), (6,2), (9,3), (12,8)!
    sparks = (
        (8.2, 3.2, 3.2, 0.00),
        (6.4, 4.0, 2.8, 0.33),
        (11.6, 8.8, 2.6, 0.67),
    )
    for i, (sx0, sy0, travel, ph) in enumerate(sparks):
        age = (t + ph) % 1.0
        sy = int(round(sy0 - age * travel))
        sx = int(round(sx0 + math.sin(2 * math.pi * (age + i * 0.3)) * 0.8))
        if 0 <= sy <= 9 and 3 <= sx <= 14 and px[sx, sy][3] == 0:
            px[sx, sy] = fire_ramp[2] if age < 0.48 else fire_ramp[1]

    # Glowing embers inside torch basket slots (y=15..16: (6,15), (10,15), (7,16), (10,16))
    ember_slots = ((6, 15, 0.0), (10, 15, 0.5), (7, 16, 0.25), (10, 16, 0.75))
    for ex, ey, ph in ember_slots:
        ep = math.sin(2 * math.pi * (t + ph))
        px[ex, ey] = fire_ramp[2] if ep > 0.55 else (fire_ramp[1] if ep > 0.05 else fire_ramp[0])

    # Subtle flicker highlight on top rim of iron wall bracket (y=20 x=7..8, y=23 x=6..8)
    flick = math.sin(2 * math.pi * t * 2.0)
    if flick > 0.45:
        px[7, 20] = hex_rgba(bracket_glint_hex)
        px[6, 23] = hex_rgba(bracket_glint_hex)
    return fr


def anim_dgn_torch_wall(orig: Image.Image, f: int, n: int) -> Image.Image:
    return _anim_dgn_torch_wall_common(
        orig,
        f,
        n,
        fire_hexes=("#a40100", "#dd2912", "#f08a10", "#fbc10d", "#fff0c0"),
        bracket_glint_hex="#c4c6c3",
        is_wisp=False,
    )


def anim_dgn_torch_wall_wisp(orig: Image.Image, f: int, n: int) -> Image.Image:
    return _anim_dgn_torch_wall_common(
        orig,
        f,
        n,
        fire_hexes=("#0065a3", "#008cd9", "#5dbaf7", "#80dfff", "#deffff"),
        bracket_glint_hex="#80dfff",
        is_wisp=True,
    )


# ---------------------------------------------------------------------------
# Dispatcher & Strip Builder
# ---------------------------------------------------------------------------
ANIMATORS = {
    "beodeul_city__bd-capital-watergate-n": anim_capital_watergate_n,
    "atlas_biome_interior__hand-interior_alembic": anim_alembic,
    "beodeul_city__bd-in_lighthouse_lamp": anim_in_lighthouse_lamp,
    "beodeul_city__bd-pick-headland-lighthouse-lamp-lens": anim_headland_lamp_lens,
    "beodeul_city__bd-pick-headland-lighthouse-spiral-stair-down": anim_spiral_stair_down,
    "beodeul_city__bd-pick-headland-lighthouse-spiral-stair-up": anim_spiral_stair_up,
    "beodeul_city__bd-pick-headland-lighthouse-telescope": anim_headland_telescope,
    "beodeul_city__bd-pick-mountain-pass-brazier": anim_mountain_pass_brazier,
    "atlas_biome_interior__hand-interior_galley_stove": anim_galley_stove,
    "atlas_biome_interior__hand-interior_great_brazier": anim_great_brazier_unlit,
    "atlas_biome_interior__hand-interior_great_stone_brazier": anim_great_stone_brazier_unlit,
    "atlas_biome_interior__hand-interior_great_stone_brazier_lit": anim_great_stone_brazier_lit,
    "atlas_biome_interior__hand-interior_stone_brazier": anim_stone_brazier_unlit,
    "atlas_biome_interior__hand-interior_stone_brazier_lit": anim_stone_brazier_lit,
    "atlas_biome_interior__hand-interior_stove": anim_interior_stove,
    "beodeul_city__bd-dgn-brazier": anim_dgn_brazier,
    "beodeul_city__bd-dgn-brazier-wisp": anim_dgn_brazier_wisp,
    "beodeul_city__bd-dgn-torch-wall": anim_dgn_torch_wall,
    "beodeul_city__bd-dgn-torch-wall-wisp": anim_dgn_torch_wall_wisp,
}


def sanitize_frame_strict(
    fr: Image.Image,
    orig_has_black: set[tuple[int, int]],
    tiles: list[int],
    w_tiles: int,
    h_tiles: int,
    tile_size: int,
) -> None:
    """Final safety pass on frames 1..N-1:
       - Clear any multi-tile `-1` empty cells to (0, 0, 0, 0)
       - Binary alpha only (0 or 255)
       - Zero newly introduced pure-black (#000000) pixels
    """
    w, h = fr.size
    px = fr.load()

    # Enforce `-1` empty tile cells
    for idx_t, tid in enumerate(tiles):
        if tid == -1:
            tx = (idx_t % w_tiles) * tile_size
            ty = (idx_t // w_tiles) * tile_size
            for y in range(ty, min(h, ty + tile_size)):
                for x in range(tx, min(w, tx + tile_size)):
                    px[x, y] = (0, 0, 0, 0)

    # Enforce binary alpha & zero new pure black (#000000)
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 128:
                px[x, y] = (0, 0, 0, 0)
            else:
                if (r, g, b) == (0, 0, 0) and (x, y) not in orig_has_black:
                    r, g, b = 30, 30, 36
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
            sanitize_frame_strict(
                fr,
                orig_has_black,
                it["tiles"],
                it["w"],
                it["h"],
                it["tileSize"],
            )
            strip.paste(fr, (fi * w, 0))

        out_path = Path(it["stripPng"])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        strip.save(out_path, format="PNG")
        print(f"[{idx + 1:02d}/19] Generated {slug} -> {out_path.name} ({w * n}x{h}, {n}f)")


if __name__ == "__main__":
    main()
