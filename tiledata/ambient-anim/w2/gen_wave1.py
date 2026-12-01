#!/usr/bin/env python3
"""
Wave 1 Ambient Pixel-Art Strip Animator for Worker W2 (Joseon · Desert · Snow — 19 assets).

Rules enforced:
  - Frame 0 is 100% byte-identical to origPng.
  - Binary alpha only (0 or 255).
  - Zero newly introduced pure black (#000000) pixels.
  - Physically grounded, sub-part specific cyclic motion (t = f / N) using native palette ramps:
      * Water fountains: pulsing central jet, cascading column foam, concentric elliptical ripples.
      * Waterwheels & mills: sector-seamless spoke/rim rotation, pouring water, flowing flume/race,
        Didilbanga lever kinematics with mortar occlusion & hull-dust puff.
      * Fire / torches / braziers: phase-lagged S-curve flame tongues, rolling ember veins, rising sparks.
      * Magic / cauldron / runestone: smooth levitation + facet refraction, simmering broth + campfire + steam,
        aurora rune wave propagation + shrine candle glow + drifting snow motes.
      * Hot spring / spring / shard: mineral water ripples, bobbing sake tray, S-wave rising steam ribbons,
        heart-crystal core pulse & luminous mist.
      * Aurora banners: 8px-period woven aurora scroll + vertically phase-lagged swallowtail wind billow.
      * Snow mill landmark: cozy 3-window hearth flicker, puffing chimney smoke cycle, frozen chute ice glints & drip.
"""

from __future__ import annotations
import json
import math
from pathlib import Path
from PIL import Image


def hex_to_rgba(h: str, a: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def rgb_hex(px: tuple[int, int, int, int]) -> str:
    return f"#{px[0]:02x}{px[1]:02x}{px[2]:02x}"


def set_px(im_px, W: int, H: int, x: int, y: int, col: tuple[int, int, int, int]):
    if 0 <= x < W and 0 <= y < H:
        if col[3] == 0:
            im_px[x, y] = (0, 0, 0, 0)
        else:
            r, g, b = col[0], col[1], col[2]
            if r == 0 and g == 0 and b == 0:
                r, g, b = 3, 4, 4
            im_px[x, y] = (r, g, b, 255)


# ==============================================================================
# 1. desert_east__de-fountain (48x48, 12f) — 청록 타일 팔각 분수
# ==============================================================================
def anim_de_fountain(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_OUT = hex_to_rgba("#12445a")
    C_DEEP = hex_to_rgba("#1a6478")
    C_MID = hex_to_rgba("#2a8a96")
    C_LITE = hex_to_rgba("#4cb0b0")
    C_AQUA = hex_to_rgba("#52c4b0")
    C_FOAM = hex_to_rgba("#8ad8cc")
    C_WHT = hex_to_rgba("#f2eff0")
    C_MIST = hex_to_rgba("#ddd9dc")
    C_COLLAR = hex_to_rgba("#c0bcc2")

    water_ramp = [C_DEEP, C_MID, C_LITE, C_AQUA, C_FOAM, C_WHT]
    water_hex_idx = {
        "#1a6478": 0,
        "#2a8a96": 1,
        "#4cb0b0": 2,
        "#52c4b0": 3,
        "#8ad8cc": 4,
    }

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Concentric elliptical ripples across the octagonal basin water (y=14..33)
        for y in range(14, 34):
            for x in range(5, 43):
                # Exclude central nozzle column & foam collar
                if 20 <= x <= 27 and 12 <= y <= 25:
                    continue
                if y >= 30 and (x < 9 or x > 38):
                    continue
                hx = rgb_hex(opx[x, y])
                if hx not in water_hex_idx or opx[x, y][3] == 0:
                    continue
                # Normalize pre-baked static glints in f>0 so wave travels cleanly
                base_idx = 0 if y <= 20 else (1 if y <= 27 else 2)
                rx = (x - 23.5) / 1.55
                ry = (y - 22.5) / 0.82
                r_ell = math.hypot(rx, ry)
                # Two smooth outward rings per 12-frame loop (wavelength = 5.2)
                wave = math.sin(2.0 * math.pi * (r_ell / 5.2 - 2.0 * t))
                shimmer = math.sin(2.0 * math.pi * (t + (x * 0.07 - y * 0.09)))
                delta = 0
                if wave > 0.62:
                    delta = 1
                    if wave > 0.88 and shimmer > 0.15:
                        delta = 2
                elif wave < -0.72 and base_idx > 0:
                    delta = -1
                ni = max(0, min(len(water_ramp) - 1, base_idx + delta))
                px[x, y] = water_ramp[ni]

        # B. Caustic water reflection shimmer on inner white marble wall (y=12..19)
        for y in range(12, 19):
            for x in range(8, 40):
                if 21 <= x <= 26:
                    continue
                if rgb_hex(opx[x, y]) == "#f2eff0":
                    # Check if directly bordering deep water below
                    if y + 1 < H and rgb_hex(opx[x, y + 1]) == "#1a6478":
                        c_val = math.sin(2.0 * math.pi * (t * 2.0 + x * 0.18))
                        if c_val > 0.55:
                            px[x, y] = C_FOAM
                        elif c_val < -0.55:
                            px[x, y] = C_MIST

        # C. Cascading water sheet down central spire (x=21..26, y=11..22)
        for y in range(11, 23):
            phase_y = (y - f) % 4
            # Left falling water stream (x=22..24)
            if y >= 13:
                px[23, y] = C_WHT if phase_y in (0, 1) else C_FOAM
                px[24, y] = C_FOAM if phase_y == 0 else C_MIST
            if y >= 20:
                # Lower flared curtain (x=19..28)
                for sx in range(19, 29):
                    if sx == 25:
                        continue
                    if opx[sx, y][3] > 0 and rgb_hex(opx[sx, y]) in ("#f2eff0", "#ddd9dc", "#1a6478", "#2a8a96"):
                        p2 = (sx + y - f) % 3
                        px[sx, y] = C_WHT if p2 == 0 else (C_FOAM if p2 == 1 else C_MIST)

        # D. Churning splash collar around central base (x=18..29, y=23..25)
        for y in range(23, 26):
            for x in range(18, 30):
                if rgb_hex(opx[x, y]) in ("#c0bcc2", "#8ad8cc", "#4cb0b0"):
                    sp = math.sin(2.0 * math.pi * (t * 2.0 + (x - 18) * 0.23 + y * 0.31))
                    if sp > 0.45:
                        px[x, y] = C_WHT
                    elif sp > 0.0:
                        px[x, y] = C_FOAM
                    else:
                        px[x, y] = C_COLLAR

        # E. Top fountain jet crest & arcing droplets (x=19..29, y=5..11)
        # Clear dynamic crest tips in sky (y=5..8) before redrawing
        for y in range(5, 9):
            for x in range(19, 30):
                px[x, y] = (0, 0, 0, 0)
        jet_bob = round(math.sin(2.0 * math.pi * t * 2.0))  # +/- 1px twice per 12f
        top_y = 6 - max(0, jet_bob)
        set_px(px, W, H, 24, top_y, C_OUT)
        set_px(px, W, H, 24, top_y + 1, C_WHT if f % 2 == 1 else C_OUT)
        set_px(px, W, H, 23, top_y + 1, C_OUT)
        set_px(px, W, H, 25, top_y + 1, C_OUT)
        set_px(px, W, H, 24, 8, C_WHT)
        set_px(px, W, H, 24, 9, C_WHT if f % 3 != 0 else C_FOAM)

        # Symmetrical arcing droplets left & right (cycle period 6 frames)
        sub = f % 6
        arc_l = [(22, 7), (21, 8), (20, 9), (19, 10), (18, 12), (18, 14)]
        arc_r = [(26, 7), (27, 8), (28, 9), (29, 10), (30, 12), (30, 14)]
        lx, ly = arc_l[sub]
        rx, ry = arc_r[(sub + 3) % 6]
        set_px(px, W, H, lx, ly, C_FOAM if sub < 4 else C_WHT)
        if ly <= 9:
            set_px(px, W, H, lx, ly - 1, C_OUT)
        set_px(px, W, H, rx, ry, C_FOAM if ((sub + 3) % 6) < 4 else C_WHT)
        if ry <= 9:
            set_px(px, W, H, rx, ry - 1, C_OUT)

        frames.append(fr)
    return frames


# ==============================================================================
# 2. desert_east__de-fountain-indoor (32x32, 12f) — 대리석 실내 분수
# ==============================================================================
def anim_de_fountain_indoor(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_OUT = hex_to_rgba("#12445a")
    C_DEEP = hex_to_rgba("#1a6478")
    C_MID = hex_to_rgba("#2a8a96")
    C_LITE = hex_to_rgba("#4cb0b0")
    C_WHT = hex_to_rgba("#f2eff0")
    C_MIST = hex_to_rgba("#ddd9dc")

    water_ramp = [C_DEEP, C_MID, C_LITE, C_WHT]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Lower marble basin concentric ripples (y=9..18, x=5..26)
        for y in range(9, 19):
            for x in range(5, 27):
                # Skip central pedestal & left waterfall curtain
                if 9 <= x <= 17 and 9 <= y <= 13:
                    continue
                hx = rgb_hex(opx[x, y])
                if hx not in ("#1a6478", "#2a8a96", "#4cb0b0"):
                    continue
                r_ell = math.hypot((x - 15.5) / 1.35, (y - 14.0) / 0.72)
                wave = math.sin(2.0 * math.pi * (r_ell / 3.8 - 2.0 * t))
                idx = 0
                if wave > 0.45:
                    idx = 1
                if wave > 0.82:
                    idx = 2
                if y == 14 and 13 <= x <= 18:
                    # Splash impact line under spillover
                    idx = 2 if (x + f) % 2 == 0 else 3
                px[x, y] = water_ramp[idx]

        # B. Upper bowl water ripple (y=5..8, x=11..20)
        for y in range(5, 9):
            for x in range(11, 21):
                if rgb_hex(opx[x, y]) == "#2a8a96":
                    w2 = math.sin(2.0 * math.pi * (t * 2.0 + (x - 15.5) * 0.25 + y * 0.3))
                    px[x, y] = C_LITE if w2 > 0.45 else (C_WHT if w2 > 0.8 else C_MID)

        # C. Spillover waterfall curtain (x=9..14, y=10..13) + right trickle (x=18..20, y=10..13)
        for y in range(10, 14):
            for x in range(9, 15):
                if rgb_hex(opx[x, y]) in ("#4cb0b0", "#f2eff0"):
                    p = (y - f + (x % 2)) % 3
                    px[x, y] = C_WHT if p == 0 else (C_LITE if p == 1 else C_MID)
            # Subtle right-side cascade droplets
            if (y - f) % 4 == 0 and rgb_hex(opx[18, y]) in ("#1a6478", "#2a8a96"):
                px[18, y] = C_LITE

        # D. Top spire water plume (x=13..18, y=1..4)
        for y in range(1, 4):
            for x in range(14, 18):
                px[x, y] = (0, 0, 0, 0)
        bob = 0 if f % 6 in (0, 3) else (1 if f % 6 in (1, 2) else -1)
        if bob >= 0:
            set_px(px, W, H, 16, 1, C_OUT)
            set_px(px, W, H, 15, 1 if bob > 0 else 2, C_OUT)
            set_px(px, W, H, 15, 2, C_WHT if bob > 0 else C_OUT)
            set_px(px, W, H, 16, 2, C_LITE)
            set_px(px, W, H, 15, 3, C_WHT)
            set_px(px, W, H, 16, 3, C_WHT if f % 2 == 0 else C_LITE)
            if f % 3 == 1:
                set_px(px, W, H, 14, 3, C_OUT)
            elif f % 3 == 2:
                set_px(px, W, H, 17, 3, C_OUT)
        else:
            set_px(px, W, H, 15, 2, C_OUT)
            set_px(px, W, H, 16, 2, C_OUT)
            set_px(px, W, H, 15, 3, C_LITE)
            set_px(px, W, H, 16, 3, C_WHT)
        # Shimmer on top nozzle row y=4
        px[14, 4] = C_WHT if f % 2 == 0 else C_MIST
        px[15, 4] = C_LITE if f % 2 == 0 else C_WHT

        frames.append(fr)
    return frames


# ==============================================================================
# 3. desert_east__de-ogv2-oasis-noria-wheel (48x48, 12f) — 오아시스 항아리 수차 노리아
# ==============================================================================
def anim_oasis_noria(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_SPOKE_DARK = hex_to_rgba("#331e22")
    C_SPOKE_MID = hex_to_rgba("#4a2e2c")
    C_SPOKE_LIT = hex_to_rgba("#633f2e")
    C_RIM_RED = hex_to_rgba("#893437")
    C_RIM_SHD = hex_to_rgba("#4a2236")
    C_RIM_OUT = hex_to_rgba("#140c14")
    C_TEAL_DEEP = hex_to_rgba("#20706c")
    C_TEAL = hex_to_rgba("#3c9888")
    C_BLUE = hex_to_rgba("#5490a8")
    C_SKY = hex_to_rgba("#86b8c8")
    C_AQUA = hex_to_rgba("#6cbca0")
    C_MINT = hex_to_rgba("#a4dcc0")
    C_WHT = hex_to_rgba("#fcfaf4")

    cx, cy = 16.5, 20.0
    rx_scale, ry_scale = 12.2, 14.2

    # Identify static mask so foreground support post, hub, and sandstone aqueduct never break
    def is_foreground_static(x: int, y: int) -> bool:
        # Central golden hub
        if 14 <= x <= 19 and 18 <= y <= 21:
            return True
        # Vertical wooden support post in front of lower wheel
        if 15 <= x <= 18 and 22 <= y <= 39:
            return True
        # Right sandstone aqueduct & arch
        if x >= 25 and y >= 15:
            return True
        # Lower basin masonry walls
        if y >= 39 or (y >= 29 and x <= 5):
            return True
        return False

    spoke_clear_hex = {"#331e22", "#4a2e2c", "#633f2e", "#1e1420"}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        # Clockwise rotation of 1 spoke sector (45 deg = pi/4) across 12 frames
        dtheta = t * (math.pi / 4.0)
        fr = orig.copy()
        px = fr.load()

        # A. Rotate interior 8 spokes cleanly in elliptical coordinates
        for y in range(7, 34):
            for x in range(6, 26):
                if is_foreground_static(x, y):
                    continue
                if y >= 32 and opx[x, y][3] > 0 and rgb_hex(opx[x, y]) in ("#20706c", "#3c9888", "#5490a8", "#a4dcc0", "#fcfaf4"):
                    continue
                dx = (x - cx) / rx_scale
                dy = (y - cy) / ry_scale
                r = math.hypot(dx, dy)
                if 0.24 <= r <= 0.76:
                    hx = rgb_hex(opx[x, y])
                    if hx in spoke_clear_hex:
                        px[x, y] = (0, 0, 0, 0)

        # Draw 8 rotated spokes inside wheel cavity (0.23 <= r <= 0.77)
        for k in range(8):
            ang = k * (math.pi / 4.0) + dtheta
            ca, sa = math.cos(ang), math.sin(ang)
            for step in range(6, 24):
                rn = step / 30.0
                sx = round(cx + ca * rx_scale * rn)
                sy = round(cy + sa * ry_scale * rn)
                if is_foreground_static(sx, sy):
                    continue
                if sy >= 32:
                    continue
                # Shade spoke naturally: upper-left lit, lower-right dark
                col = C_SPOKE_LIT if (ca < 0.2 and sa < 0.3) else C_SPOKE_MID
                set_px(px, W, H, sx, sy, col)
                # 1px thickness companion pixel for sturdy timber look
                tx = sx + (1 if abs(sa) >= abs(ca) else 0)
                ty = sy + (1 if abs(ca) > abs(sa) else 0)
                if not is_foreground_static(tx, ty) and ty < 32:
                    dx2 = (tx - cx) / rx_scale
                    dy2 = (ty - cy) / ry_scale
                    if 0.24 <= math.hypot(dx2, dy2) <= 0.77 and px[tx, ty][3] == 0:
                        set_px(px, W, H, tx, ty, C_SPOKE_DARK)

        # B. Rotate wooden rim notches / bucket ties along rim (0.78 <= r <= 0.98)
        for k in range(16):
            ang = k * (math.pi / 8.0) + dtheta
            rx_p = round(cx + math.cos(ang) * (rx_scale * 0.87))
            ry_p = round(cy + math.sin(ang) * (ry_scale * 0.87))
            if not is_foreground_static(rx_p, ry_p) and ry_p < 32:
                if px[rx_p, ry_p][3] > 0 and rgb_hex(px[rx_p, ry_p]) in ("#893437", "#4a2236", "#4a2e2c", "#331e22"):
                    px[rx_p, ry_p] = C_RIM_RED if k % 2 == 0 else C_RIM_SHD

        # C. Rising water brims & dripping droplets on left-side pots + pouring water at top-right into aqueduct
        # Left rising pot mouths (x=5..7, y=21), (x=6..8, y=10), top pot (x=13..15, y=4)
        brim_spots = [(6, 21), (7, 10), (14, 4)]
        for bi, (bx, by) in enumerate(brim_spots):
            p = (f + bi * 4) % 6
            px[bx, by] = C_WHT if p in (0, 1) else (C_AQUA if p in (2, 3) else C_SKY)
            px[bx - 1, by] = C_AQUA if p % 2 == 0 else C_WHT

        # Pouring water streams from top-right pots (x=21..27, y=7..15) into aqueduct mouth (x=26..29, y=16..19)
        pour_tracks = [
            [(21, 7), (22, 8), (22, 9), (23, 10), (24, 11)],
            [(25, 12), (25, 13), (25, 14), (26, 15)],
        ]
        for ti, trk in enumerate(pour_tracks):
            for si, (qx, qy) in enumerate(trk):
                ph = (si - f + ti * 2) % 4
                col = C_WHT if ph == 0 else (C_SKY if ph == 1 else (C_AQUA if ph == 2 else C_TEAL))
                set_px(px, W, H, qx, qy, col)

        # D. Flowing turquoise water along upper sandstone aqueduct (x=26..45, y=17..21)
        for x in range(26, 46):
            # Row 18: crisp scrolling white/sky-blue surface foam waves (period 6px,向右 flow)
            ph18 = (x - f) % 6
            if x == 26:
                px[x, 18] = C_TEAL
            else:
                px[x, 18] = C_WHT if ph18 in (0, 1) else (C_SKY if ph18 in (2, 3) else C_TEAL)
            # Row 19: bright aqua sub-current
            ph19 = (x - f + 2) % 6
            px[x, 19] = C_AQUA if ph19 < 4 else C_TEAL
            # Row 20: deep teal with occasional aqua ripple
            if (x - f) % 8 == 0:
                px[x, 20] = C_AQUA
            else:
                px[x, 20] = C_TEAL

        # E. Churning lower basin water & splash around wheel bottom (x=6..26, y=33..38)
        for y in range(33, 39):
            for x in range(6, 27):
                if is_foreground_static(x, y):
                    continue
                hx = rgb_hex(opx[x, y])
                if hx not in ("#20706c", "#3c9888", "#5490a8", "#a4dcc0", "#fcfaf4"):
                    continue
                # Water flows toward left wheel intake with churning foam around x=11..22
                w = math.sin(2.0 * math.pi * (t * 2.0 + x * 0.16 + y * 0.25))
                if 35 <= y <= 37 and 10 <= x <= 25:
                    if w > 0.55:
                        px[x, y] = C_WHT
                    elif w > 0.10:
                        px[x, y] = C_MINT
                    else:
                        px[x, y] = C_BLUE
                else:
                    px[x, y] = C_BLUE if w > 0.35 else (C_TEAL if w > -0.35 else C_TEAL_DEEP)

        frames.append(fr)
    return frames


# ==============================================================================
# 4. joseon_baram__jb-dilbang (64x32, 12f) — 조선 디딜방아 4×2
# ==============================================================================
def anim_jb_dilbang(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_SHADOW = hex_to_rgba("#030404")
    C_STONE_WHT = hex_to_rgba("#dee0dd")
    C_STONE_LIT = hex_to_rgba("#c4c6c3")
    C_STONE_MID = hex_to_rgba("#7a7e7e")
    C_GRAIN = hex_to_rgba("#df9050")
    C_HULL = hex_to_rgba("#c6875e")

    # Extract movable wooden seesaw beam + pestle vs static world (fulcrum posts, stone mortar, ground shadow)
    beam_pixels: list[tuple[int, int, tuple[int, int, int, int]]] = []
    bg = orig.copy()
    bg_px = bg.load()

    for y in range(10, 22):
        for x in range(4, 53):
            if opx[x, y][3] == 0:
                continue
            # Fulcrum vertical posts stay static (y>=20, x=28..37)
            if y >= 20 and 28 <= x <= 37:
                continue
            # Stone mortar stays static (x>=46, y>=15), EXCEPT pestle & beam tip at x=46..51, y=15
            if x >= 46 and y >= 15:
                if not (x <= 51 and y == 15):
                    continue
            beam_pixels.append((x, y, opx[x, y]))
            bg_px[x, y] = (0, 0, 0, 0)

    # Restore occluded stone mortar back-rim behind pestle at (50..51, 15) when beam tilts down
    bg_px[50, 15] = C_STONE_MID
    bg_px[51, 15] = C_STONE_WHT

    # Realistic seesaw lever tilt slope k (fulcrum at x=33.0):
    # f=0: raised poised | f=1..3: accelerating drop | f=4..5: mortar impact | f=6..11: smooth heavy lift
    k_curve = [0.0, 0.05, 0.12, 0.19, 0.24, 0.22, 0.18, 0.14, 0.10, 0.07, 0.04, 0.015]

    frames = [orig.copy()]
    for f in range(1, N):
        k = k_curve[f]
        fr = bg.copy()
        px = fr.load()

        # Render tilted beam + pestle via column-preserving vertical shear around fulcrum x=33.0
        for bx, by, col in beam_pixels:
            dy = round(k * (bx - 33.0))
            ny = by + dy
            # Mortar front lip occlusion: at x>=48, mortar front wall y>=20 occludes the plunging pestle!
            if bx >= 48 and ny >= 20:
                continue
            set_px(px, W, H, bx, ny, col)

        # Subtle ground shadow response under left treadles (x=7..24, y=28..29)
        treadle_lift = round(k * 20.0)  # 0..5px lift on left
        if treadle_lift >= 2:
            for sx in range(7, 7 + min(6, treadle_lift + 1)):
                if px[sx, 28] == C_SHADOW:
                    px[sx, 28] = (0, 0, 0, 0)
                if px[sx, 29] == C_SHADOW and treadle_lift >= 4:
                    px[sx, 29] = (0, 0, 0, 0)

        # Mortar grain bounce & hull-dust puff on impact frames (f=4..7)
        if f == 4:
            # Impact burst: golden grain & white rice-flour puff popping at mortar rim
            set_px(px, W, H, 49, 16, C_GRAIN)
            set_px(px, W, H, 53, 16, C_STONE_WHT)
            set_px(px, W, H, 54, 17, C_GRAIN)
            set_px(px, W, H, 56, 17, C_HULL)
        elif f == 5:
            set_px(px, W, H, 48, 15, C_STONE_WHT)
            set_px(px, W, H, 53, 15, C_GRAIN)
            set_px(px, W, H, 55, 16, C_STONE_WHT)
            set_px(px, W, H, 57, 16, C_GRAIN)
        elif f == 6:
            set_px(px, W, H, 48, 14, C_STONE_LIT)
            set_px(px, W, H, 54, 14, C_STONE_WHT)
            set_px(px, W, H, 56, 15, C_HULL)
        elif f == 7:
            set_px(px, W, H, 55, 14, C_STONE_LIT)

        frames.append(fr)
    return frames


# ==============================================================================
# 5. joseon_baram__jb-waterwheel (48x64, 12f) — 조선 물레방아 3×4
# ==============================================================================
def anim_jb_waterwheel(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_SPOKE_UP = hex_to_rgba("#452a17")
    C_SPOKE_DN = hex_to_rgba("#653819")
    C_WOOD_LIT = hex_to_rgba("#c6875e")
    C_WOOD_MID = hex_to_rgba("#a9683e")
    C_WOOD_BRN = hex_to_rgba("#874c29")
    C_WOOD_DRK = hex_to_rgba("#41210f")
    C_W_DEEP = hex_to_rgba("#133120")
    C_W_TEAL = hex_to_rgba("#21584e")
    C_W_CYAN = hex_to_rgba("#3fa2ae")
    C_W_FOAM = hex_to_rgba("#dee0dd")

    cx, cy = 23.5, 36.0

    def is_frame_static(x: int, y: int) -> bool:
        if y <= 17 or y >= 58:
            return True
        if x <= 4 or x >= 43:
            return True
        # Horizontal axle beam at y=36 & central iron hub
        if y == 36 and 6 <= x <= 42:
            return True
        if 20 <= x <= 27 and 32 <= y <= 39:
            return True
        return False

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        # Clockwise rotation of 1 spoke sector (45 deg) over 12 frames
        dtheta = t * (math.pi / 4.0)
        fr = orig.copy()
        px = fr.load()

        # A. Clear & redraw 8 interior wooden spokes (4.6 <= r <= 13.0)
        for y in range(22, 51):
            for x in range(10, 38):
                if is_frame_static(x, y):
                    continue
                r = math.hypot(x - cx, y - cy)
                if 4.6 <= r <= 12.8:
                    px[x, y] = (0, 0, 0, 0)

        for k in range(8):
            ang = -math.pi / 2.0 + k * (math.pi / 4.0) + dtheta
            ca, sa = math.cos(ang), math.sin(ang)
            for step in range(9, 26):
                r = step * 0.5
                sx = round(cx + ca * r)
                sy = round(cy + sa * r)
                if is_frame_static(sx, sy):
                    continue
                if 4.5 <= math.hypot(sx - cx, sy - cy) <= 13.0:
                    col = C_SPOKE_UP if sy <= 36 else C_SPOKE_DN
                    set_px(px, W, H, sx, sy, col)

        # B. Rotate paddle joints along wooden wheel rim (13.3 <= r <= 18.2)
        for k in range(16):
            ang = k * (math.pi / 8.0) + dtheta
            ca, sa = math.cos(ang), math.sin(ang)
            for rr in (14.8, 16.2):
                rx = round(cx + ca * rr)
                ry = round(cy + sa * rr)
                if is_frame_static(rx, ry):
                    continue
                if px[rx, ry][3] > 0:
                    if k % 2 == 0:
                        px[rx, ry] = C_WOOD_LIT if ry < 36 else C_WOOD_BRN
                    else:
                        px[rx, ry] = C_WOOD_DRK

        # C. Overshot water spilling from top flume (x=23..27, y=17) down right rim & dripping at bottom
        # Top flume spill gleam
        px[23 + (f % 3), 17] = C_W_CYAN
        px[25 + ((f + 1) % 3), 18] = C_W_TEAL

        # Water droplets riding down the right overshot wheel rim (-70 deg to +75 deg)
        for m in range(5):
            ang_w = math.radians(-68 + m * 30) + dtheta * 0.8
            wx = round(cx + math.cos(ang_w) * 18.2)
            wy = round(cy + math.sin(ang_w) * 18.5)
            if 18 <= wy <= 54 and 5 <= wx <= 42 and not is_frame_static(wx, wy):
                col_w = C_W_FOAM if (m + f) % 3 == 0 else (C_W_CYAN if (m + f) % 2 == 0 else C_W_TEAL)
                set_px(px, W, H, wx, wy, col_w)

        # Falling tail-water droplets under wheel bottom (y=55..57, x=21..26) — land into stream by f=11
        drop_slots = [(22, 55 + (f % 3)), (25, 55 + ((f + 2) % 3))]
        for dx, dy in drop_slots:
            if dy <= 57:
                set_px(px, W, H, dx, dy, C_W_CYAN if dy == 56 else C_W_TEAL)

        # D. Flowing tail-race stream at bottom (y=58..59, x=8..39)
        for x in range(8, 40):
            # Row 58: alternating spray crests scrolling rightward
            if (x - f) % 2 == 0:
                px[x, 58] = C_W_TEAL if (x - f) % 6 == 0 else C_W_DEEP
            else:
                px[x, 58] = (0, 0, 0, 0)
            # Row 59: cyan/teal current + white splash foam directly under wheel (x=20..27)
            ph = (x - f) % 4
            if 20 <= x <= 27 and ph == 0:
                px[x, 59] = C_W_FOAM
            elif ph in (0, 1):
                px[x, 59] = C_W_CYAN
            else:
                px[x, 59] = C_W_TEAL

        frames.append(fr)
    return frames


# ==============================================================================
# 6. desert_east__de-torch-stand (16x32, 12f) — 돌 화톳대
# ==============================================================================
def anim_de_torch_stand(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_WHT = hex_to_rgba("#fff4c0")
    C_YEL = hex_to_rgba("#fcd060")
    C_ORG = hex_to_rgba("#f09028")
    C_RED = hex_to_rgba("#c45210")
    C_TIP = hex_to_rgba("#7a2a08")
    C_COAL = hex_to_rgba("#3e2a20")
    C_DARK = hex_to_rgba("#2a1a14")
    C_STONE = hex_to_rgba("#6e4430")
    C_RIM_HI = hex_to_rgba("#f2d3a0")
    C_RIM_MID = hex_to_rgba("#cf9a62")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # Clear only above-rim flame tips (y=0..3) and flame center on y=4..5 (preserving #6e4430 stone back rim!)
        for y in range(0, 4):
            for x in range(0, W):
                px[x, y] = (0, 0, 0, 0)
        # Restore clean stone back-rim on y=4..5 before drawing dynamic flame
        for x in range(0, W):
            px[x, 4] = C_STONE if 4 <= x <= 11 else (0, 0, 0, 0)
            px[x, 5] = C_STONE if 2 <= x <= 13 else (0, 0, 0, 0)

        # Organic ember breathing inside coal bed (y=7..10, x=3..12) preserving orig coal layout
        for y in range(7, 11):
            for x in range(3, 13):
                hx = rgb_hex(opx[x, y])
                p = math.sin(2.0 * math.pi * (t + (x * 0.37 + y * 0.53) % 1.0))
                if hx in ("#f09028", "#fcd060"):
                    px[x, y] = C_YEL if p > 0.25 else (C_ORG if p > -0.45 else C_RED)
                elif hx == "#3e2a20" and p > 0.68:
                    px[x, y] = C_ORG
                elif hx == "#2a1a14" and p > 0.80:
                    px[x, y] = C_COAL

        # Warm firelight pulse on stone bowl lip (y=6..10, outer edges)
        flick = math.sin(2.0 * math.pi * t * 2.0)
        for y in range(6, 11):
            for x in (1, 2, 13, 14):
                if rgb_hex(opx[x, y]) in ("#f2d3a0", "#fcd060"):
                    px[x, y] = C_YEL if flick > 0.45 else (C_RIM_HI if flick > -0.35 else C_RIM_MID)

        # Multi-layered S-wave central flame tongue (anchored at y=5..6, x=5..9)
        sway_mid = round(math.sin(2.0 * math.pi * t))
        sway_tip = round(math.sin(2.0 * math.pi * (t - 0.22)))
        tall = 1 if f in (2, 3, 7, 8, 11) else 0

        # Row 6 core base (x=4..10)
        for bx in range(5, 10):
            px[bx, 6] = C_WHT if 6 <= bx <= 8 else C_YEL
        px[4, 6] = C_ORG if sway_mid < 0 else C_COAL
        px[10, 6] = C_ORG if sway_mid > 0 else C_COAL

        # Row 5 lower tongue sitting in front of stone back-rim (x=5..9)
        c5 = 7 + (1 if sway_mid > 0 else 0)
        set_px(px, W, H, c5 - 2, 5, C_WHT if sway_mid <= 0 else C_ORG)
        set_px(px, W, H, c5 - 1, 5, C_ORG if f % 3 == 0 else C_WHT)
        set_px(px, W, H, c5, 5, C_WHT)
        set_px(px, W, H, c5 + 1, 5, C_WHT if sway_mid >= 0 else C_YEL)
        set_px(px, W, H, c5 + 2, 5, C_YEL)

        # Row 4 mid tongue (x=6..9 + sway_mid)
        c4 = 7 + sway_mid
        set_px(px, W, H, c4 - 1, 4, C_RED)
        set_px(px, W, H, c4, 4, C_WHT)
        set_px(px, W, H, c4 + 1, 4, C_YEL if tall else C_TIP)
        set_px(px, W, H, c4 + 2, 4, C_TIP)

        # Row 3 & Row 2 flame tip + rising ember spark
        c3 = 7 + sway_tip
        set_px(px, W, H, c3 - 1, 3, C_TIP)
        set_px(px, W, H, c3, 3, C_ORG if tall else C_TIP)
        set_px(px, W, H, c3, 2, C_TIP)
        if tall:
            set_px(px, W, H, c3 + (1 if f < 6 else 0), 1, C_TIP)
        if f in (4, 5, 9):
            set_px(px, W, H, 6 + sway_tip, 1 if f != 4 else 2, C_ORG if f == 4 else C_TIP)

        frames.append(fr)
    return frames


# ==============================================================================
# 7 & 8. joseon_baram__jb-cav_torch_a & b (16x32, 12f) — 조선 동굴 횃불 A/B
# ==============================================================================
def anim_jb_cav_torch(orig: Image.Image, N: int, phase_shift: float = 0.0, wide_bowl: bool = False) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_SMOKE = hex_to_rgba("#947c5c")
    C_CORE = hex_to_rgba("#f0c070")
    C_GOLD = hex_to_rgba("#e39a3b")
    C_ORG = hex_to_rgba("#c8741a")
    C_WARM = hex_to_rgba("#a9683e")
    C_BRN = hex_to_rgba("#974f22")
    C_RUST = hex_to_rgba("#7d3711")
    C_RED_HI = hex_to_rgba("#d4443a")
    C_RED = hex_to_rgba("#b82a22")
    C_CRIM = hex_to_rgba("#9e1e1a")
    C_DARK_R = hex_to_rgba("#5c130a")

    frames = [orig.copy()]
    for f in range(1, N):
        t = (f / N + phase_shift) % 1.0
        fr = orig.copy()
        px = fr.load()

        # Clear flame zone y=1..9
        for y in range(1, 10):
            for x in range(3, 13):
                px[x, y] = (0, 0, 0, 0)

        sway1 = round(math.sin(2.0 * math.pi * t))
        sway2 = round(math.sin(2.0 * math.pi * (t - 0.25)))
        stretch = 1 if math.sin(2.0 * math.pi * t * 2.0) > 0.25 else 0

        # Row 9: anchored flame root on torch head (x=7..9)
        set_px(px, W, H, 7, 9, C_DARK_R)
        set_px(px, W, H, 8, 9, C_RED if f % 2 == 1 else C_CRIM)
        set_px(px, W, H, 9, 9, C_DARK_R if not wide_bowl else C_RUST)

        # Row 8: crimson-red lower belly (x=6..10)
        set_px(px, W, H, 6, 8, C_RUST)
        set_px(px, W, H, 7, 8, C_RED_HI if f % 3 != 0 else C_RED)
        set_px(px, W, H, 8, 8, C_ORG if stretch else C_RED_HI)
        set_px(px, W, H, 9, 8, C_RED if f % 4 != 0 else C_CRIM)
        set_px(px, W, H, 10, 8, C_DARK_R)

        # Row 7: orange-scarlet mid flame
        c7 = 8 + (1 if sway1 > 0 else (-1 if f in (8, 9) else 0))
        set_px(px, W, H, c7 - 2, 7, C_BRN)
        set_px(px, W, H, c7 - 1, 7, C_GOLD if stretch else C_ORG)
        set_px(px, W, H, c7, 7, C_CORE if (f % 3 == 1) else C_RED_HI)
        set_px(px, W, H, c7 + 1, 7, C_RED_HI)
        set_px(px, W, H, c7 + 2, 7, C_DARK_R)

        # Row 6: bright amber-gold core
        c6 = 8 + sway1
        set_px(px, W, H, c6 - 2, 6, C_WARM)
        set_px(px, W, H, c6 - 1, 6, C_GOLD)
        set_px(px, W, H, c6, 6, C_CORE if f % 2 == 0 else C_GOLD)
        set_px(px, W, H, c6 + 1, 6, C_GOLD if f % 3 != 2 else C_ORG)
        set_px(px, W, H, c6 + 2, 6, C_RUST)

        # Row 5: upper bright tongue
        c5 = 8 + sway2
        set_px(px, W, H, c5 - 1, 5, C_WARM)
        set_px(px, W, H, c5, 5, C_CORE)
        set_px(px, W, H, c5 + 1, 5, C_BRN)

        # Row 4 & tip Row 3 (or 2 when stretched)
        top_y = 3 - stretch if not wide_bowl else 4 - stretch
        for ty in range(top_y + 1, 5):
            set_px(px, W, H, c5 - 1, ty, C_SMOKE)
            set_px(px, W, H, c5, ty, C_GOLD if ty == 4 else C_WARM)
            set_px(px, W, H, c5 + 1, ty, C_WARM)
        set_px(px, W, H, c5, top_y, C_SMOKE)

        # Rising tiny ember/smoke mote mid-loop
        spark_f = (f + (5 if wide_bowl else 0)) % N
        if spark_f in (3, 4, 5, 9):
            sy = 1 if spark_f in (5, 9) else 2
            sx = 8 + sway2 + (1 if spark_f == 9 else 0)
            if sy < top_y:
                set_px(px, W, H, sx, sy, C_GOLD if spark_f == 3 else C_SMOKE)

        # Torch dish / collar warm firelight pulse on row 10
        glow = math.sin(2.0 * math.pi * t * 2.0)
        if wide_bowl:
            for bx in range(5, 11):
                if rgb_hex(opx[bx, 10]) in ("#7d3711", "#c8741a"):
                    px[bx, 10] = C_GOLD if (glow > 0.45 and 7 <= bx <= 9) else (C_ORG if glow > -0.2 else C_RUST)
        else:
            px[8, 10] = C_GOLD if f in (2, 7) else (C_ORG if glow > 0.0 else C_RUST)

        frames.append(fr)
    return frames


# ==============================================================================
# 9. desert_east__de-save-crystal (16x32, 8f) — 세이브 수정
# ==============================================================================
def anim_de_save_crystal(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_MINT = hex_to_rgba("#96e2cf")
    C_AQUA = hex_to_rgba("#52c4b0")
    C_TEAL = hex_to_rgba("#2aa296")
    C_DEEP = hex_to_rgba("#1b7e7a")
    C_DARK = hex_to_rgba("#135a5c")
    C_SHAD = hex_to_rgba("#0e3a3e")
    C_SAND_HI = hex_to_rgba("#f2d3a0")
    C_SAND_MID = hex_to_rgba("#e3b77e")

    # Extract main crystal body (y=1..15, x=3..12) excluding the 3 detached sparkles at (2,2), (13,6), (2,12)
    crystal_px: list[tuple[int, int, str]] = []
    for y in range(1, 16):
        for x in range(3, 13):
            if opx[x, y][3] > 0:
                crystal_px.append((x, y, rgb_hex(opx[x, y])))

    crystal_ramp = [C_SHAD, C_DARK, C_DEEP, C_TEAL, C_AQUA, C_MINT]
    hex_to_idx = {
        "#0e3a3e": 0,
        "#135a5c": 1,
        "#1b7e7a": 2,
        "#2aa296": 3,
        "#52c4b0": 4,
        "#96e2cf": 5,
    }

    # Smooth 8-frame vertical hover curve (2px peak-to-peak, seamless return to 0)
    bob_curve = [0, -1, -1, -1, 0, 1, 1, 0]

    # 3 orbiting/drifting cyan motes returning cleanly to (2,2), (13,6), (2,12) at f=0
    mote1 = [(2, 2), (2, 1), (3, 1), (3, 2), (2, 3), (1, 3), (1, 2), (2, 2)]
    mote2 = [(13, 6), (13, 5), (14, 5), (14, 6), (13, 7), (12, 7), (13, 6), (13, 6)]
    mote3 = [(2, 12), (2, 11), (1, 11), (1, 12), (2, 13), (3, 13), (3, 12), (2, 12)]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        dy = bob_curve[f]
        fr = orig.copy()
        px = fr.load()

        # Clear upper air space y=0..17
        for y in range(0, 18):
            for x in range(0, W):
                px[x, y] = (0, 0, 0, 0)

        # Render levitating crystal with diagonal facet light sweep
        for cx, cy, hx in crystal_px:
            bi = hex_to_idx[hx]
            # Keep outer silhouette dark edge (bi <= 1) crisp while sweeping inner facets
            if bi >= 2:
                sweep = math.sin(2.0 * math.pi * (t - (cx * 0.11 + cy * 0.06)))
                if sweep > 0.55:
                    bi = min(5, bi + 1)
                elif sweep < -0.65:
                    bi = max(2, bi - 1)
            set_px(px, W, H, cx, cy + dy, crystal_ramp[bi])

        # Draw 3 twinkling magic motes
        for mi, mpath in enumerate((mote1, mote2, mote3)):
            mx, my = mpath[f]
            tw = (f + mi * 3) % 4
            col = C_MINT if tw in (0, 1) else (C_AQUA if tw == 2 else C_TEAL)
            set_px(px, W, H, mx, my, col)

        # Pulse inlaid cyan runes on the sandstone altar (y=21, x=6..9 and y=27, x=7..8)
        pulse = math.sin(2.0 * math.pi * t)
        if pulse > 0.35:
            px[6, 21] = C_TEAL
            px[7, 21] = C_MINT
            px[8, 21] = C_MINT
            px[9, 21] = C_TEAL
            px[7, 27] = C_MINT
            px[8, 27] = C_AQUA
        elif pulse > -0.35:
            px[6, 21] = C_TEAL
            px[7, 21] = C_AQUA
            px[8, 21] = C_AQUA
            px[9, 21] = C_DEEP
            px[7, 27] = C_AQUA
            px[8, 27] = C_TEAL

        # Subtle altar top illumination when crystal hovers closest (dy > 0)
        if dy > 0:
            for ax in range(5, 11):
                if rgb_hex(opx[ax, 20]) == "#e3b77e":
                    px[ax, 20] = C_SAND_HI
        elif dy < 0:
            px[4, 20] = C_SAND_MID
            px[11, 20] = C_SAND_MID

        frames.append(fr)
    return frames


# ==============================================================================
# 10. snow_north__sn-cauldron (16x32, 8f) — 삼발이 가마솥
# ==============================================================================
def anim_sn_cauldron(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_STEAM_WHT = hex_to_rgba("#bccade")
    C_STEAM_MID = hex_to_rgba("#7888a0")
    C_SOUP_HI = hex_to_rgba("#bca58a")
    C_SOUP_MID = hex_to_rgba("#957e68")
    C_SOUP_DRK = hex_to_rgba("#6e5a4a")
    C_FIRE_YEL = hex_to_rgba("#fbcf6a")
    C_FIRE_ORG = hex_to_rgba("#e8922e")
    C_FIRE_RED = hex_to_rgba("#b5561c")
    C_LOG = hex_to_rgba("#3a2418")

    # Build clean background without the 5 detached steam pixels in y=8..12
    bg = orig.copy()
    bg_px = bg.load()
    for y in range(6, 13):
        for x in (6, 9, 10):
            if rgb_hex(opx[x, y]) == "#bccade":
                bg_px[x, y] = (0, 0, 0, 0)

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = bg.copy()
        px = fr.load()

        # A. Rising S-curve white steam wisps between tripod poles (x=6, 9, 10, y=5..13)
        for wy in range(5, 13):
            # S-wave horizontal position weaving around central iron chain (x=7..8)
            s_val = math.sin(2.0 * math.pi * (t + (12 - wy) / 6.0))
            wx = 6 if s_val < -0.15 else (9 if s_val > 0.15 else (6 if wy % 2 == 0 else 9))
            if px[wx, wy][3] == 0:
                # Density pulse traveling upward
                dens = math.sin(2.0 * math.pi * (t - wy / 4.0))
                if dens > -0.1:
                    px[wx, wy] = C_STEAM_WHT if dens > 0.35 else C_STEAM_MID

        # B. Simmering broth & popping bubbles on cauldron top (y=15..18, x=4..11)
        for y in range(15, 19):
            for x in range(4, 12):
                hx = rgb_hex(opx[x, y])
                if hx in ("#bca58a", "#957e68", "#6e5a4a", "#bccade"):
                    bub = math.sin(2.0 * math.pi * (t + x * 0.29 + y * 0.37))
                    if bub > 0.78 and y <= 16:
                        px[x, y] = C_STEAM_WHT  # hot steam bubble pop
                    elif bub > 0.35:
                        px[x, y] = C_SOUP_HI
                    elif bub > -0.35:
                        px[x, y] = C_SOUP_MID
                    else:
                        px[x, y] = C_SOUP_DRK

        # C. Crackling campfire under the cauldron (y=28..30, x=4..11)
        # Clear dynamic flame tips on row 28
        for x in range(4, 12):
            px[x, 28] = (0, 0, 0, 0)
        lick_l = 5 + (f % 2)
        lick_c = 8 + (-1 if f in (2, 3, 4) else 0)
        lick_r = 10 - (1 if f in (5, 6) else 0)
        set_px(px, W, H, lick_l, 28, C_FIRE_RED if f % 2 == 0 else C_FIRE_ORG)
        set_px(px, W, H, lick_c, 28, C_FIRE_YEL if f in (1, 4, 7) else C_FIRE_ORG)
        set_px(px, W, H, lick_r, 28, C_FIRE_RED if f % 3 != 0 else C_FIRE_ORG)

        # Dance inner fire cores on rows 29..30
        for x in range(5, 11):
            if rgb_hex(opx[x, 29]) in ("#fbcf6a", "#e8922e", "#b5561c"):
                w29 = math.sin(2.0 * math.pi * (t * 2.0 + x * 0.35))
                px[x, 29] = C_FIRE_YEL if w29 > 0.35 else (C_FIRE_ORG if w29 > -0.35 else C_FIRE_RED)
            if rgb_hex(opx[x, 30]) in ("#fbcf6a", "#e8922e", "#b5561c"):
                w30 = math.sin(2.0 * math.pi * (t * 2.0 - x * 0.3 + 0.4))
                px[x, 30] = C_FIRE_YEL if w30 > 0.2 else (C_FIRE_ORG if w30 > -0.4 else C_LOG)

        frames.append(fr)
    return frames


# ==============================================================================
# 11. snow_north__sn-ogv2-aurora-runestone-shrine (48x48, 12f) — 오로라 룬석비
# ==============================================================================
def anim_aurora_runestone(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_R_DEEP = hex_to_rgba("#20706c")
    C_R_MID = hex_to_rgba("#6cbca0")
    C_R_MINT = hex_to_rgba("#a4dcc0")
    C_R_GRN = hex_to_rgba("#a0dca0")
    C_R_ICE = hex_to_rgba("#c4e0e4")
    C_R_WHT = hex_to_rgba("#fcfaf4")
    C_STONE_GLOW = hex_to_rgba("#5c6480")

    C_CANDLE_HI = hex_to_rgba("#f8eca0")
    C_CANDLE_MID = hex_to_rgba("#ecd060")
    C_CANDLE_WARM = hex_to_rgba("#e8a448")

    rune_ramp = [C_R_DEEP, C_R_MID, C_R_GRN, C_R_MINT, C_R_ICE, C_R_WHT]
    rune_hex_idx = {
        "#20706c": 0,
        "#6cbca0": 1,
        "#a0dca0": 2,
        "#a4dcc0": 3,
        "#c4e0e4": 4,
    }

    # Snow/aurora motes with finite in-loop trajectories (spawn off snow cap -> land on snow boughs before f=0)
    mote_tracks = [
        # f=1..8: left snow/aurora mote drifting down from left cap to left shrine snow
        (1, [(14, 11), (13, 13), (13, 16), (12, 19), (12, 22), (11, 25), (11, 28), (10, 30)]),
        # f=4..11: right aurora mote drifting down from right cap to right shrine snow
        (4, [(33, 12), (34, 15), (34, 18), (35, 21), (35, 24), (36, 26), (36, 28), (36, 30)]),
        # f=2..9: rising tiny aurora wisp near monolith top
        (2, [(16, 20), (15, 18), (15, 16), (15, 14), (16, 12), (16, 10), (17, 9), (17, 8)]),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Upward-flowing Aurora Energy Wave across carved monolith runes (x=18..29, y=11..31)
        for y in range(11, 32):
            for x in range(18, 30):
                hx = rgb_hex(opx[x, y])
                if hx in rune_hex_idx:
                    bi = rune_hex_idx[hx]
                    wave = math.sin(2.0 * math.pi * (t - (31 - y) / 14.0))
                    delta = 0
                    if wave > 0.35:
                        delta = 1
                    if wave > 0.78:
                        delta = 2
                    if wave < -0.55:
                        delta = -1
                    ni = max(0, min(len(rune_ramp) - 1, bi + delta))
                    px[x, y] = rune_ramp[ni]
                elif hx in ("#5f5f70", "#464558") and 20 <= x <= 27:
                    # Subtle stone groove illumination next to pulsing bright runes
                    wave = math.sin(2.0 * math.pi * (t - (31 - y) / 14.0))
                    if wave > 0.84:
                        # Check if adjacent to a rune pixel
                        adj_rune = any(
                            rgb_hex(opx[nx, ny]) in rune_hex_idx
                            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                        )
                        if adj_rune:
                            px[x, y] = C_STONE_GLOW

        # B. Warm Shrine Offering / Candle Flicker at base (y=32..35)
        c_flick1 = math.sin(2.0 * math.pi * (t * 2.0))
        c_flick2 = math.sin(2.0 * math.pi * (t * 2.0 + 0.37))
        # Left candle (14, 33), Right candle (35, 33), Center lantern (23, 35)
        px[14, 33] = C_CANDLE_HI if c_flick1 > -0.2 else C_CANDLE_MID
        px[13, 32] = C_CANDLE_MID if c_flick1 > 0.4 else C_CANDLE_WARM
        px[35, 33] = C_CANDLE_HI if c_flick2 > -0.2 else C_CANDLE_MID
        px[36, 32] = C_CANDLE_MID if c_flick2 > 0.4 else C_CANDLE_WARM
        px[23, 35] = C_CANDLE_HI if c_flick1 > 0.25 else C_CANDLE_MID

        # C. Delicate drifting snow & aurora motes around monolith
        for start_f, pts in mote_tracks:
            idx = f - start_f
            if 0 <= idx < len(pts):
                mx, my = pts[idx]
                if px[mx, my][3] == 0:
                    col = C_R_ICE if idx % 2 == 0 else C_R_MINT
                    set_px(px, W, H, mx, my, col)

        frames.append(fr)
    return frames


# ==============================================================================
# 12. desert_east__de-brazier (16x16, 12f) — 놋 화로
# ==============================================================================
def anim_de_brazier(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_WHT = hex_to_rgba("#fff4c0")
    C_YEL = hex_to_rgba("#fcd060")
    C_ORG = hex_to_rgba("#f09028")
    C_RED = hex_to_rgba("#c45210")
    C_COAL = hex_to_rgba("#3e2a20")
    C_RIM = hex_to_rgba("#7a4e14")
    C_BRASS_HI = hex_to_rgba("#fbeea6")
    C_BRASS_MID = hex_to_rgba("#ecd062")
    C_BRASS_DRK = hex_to_rgba("#d1a52e")

    fire_ramp = [C_COAL, C_RED, C_ORG, C_YEL, C_WHT]
    fire_hex = {
        "#3e2a20": 0,
        "#c45210": 1,
        "#f09028": 2,
        "#fcd060": 3,
        "#fff4c0": 4,
    }

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Preserve organic coal-bed clusters of orig while breathing localized ember glow (y=3..7, x=2..13)
        for y in range(3, 8):
            for x in range(2, 14):
                hx = rgb_hex(opx[x, y])
                if hx in fire_hex:
                    bi = fire_hex[hx]
                    # Radial + organic phase around coal bed center (7.5, 4.5)
                    ph = math.sin(2.0 * math.pi * (t * 2.0 - math.hypot(x - 7.5, y - 4.5) * 0.28 + (x * 0.13)))
                    delta = 1 if ph > 0.52 else (-1 if ph < -0.58 else 0)
                    ni = max(0, min(4, bi + delta))
                    if ni == 4 and not (4 <= x <= 11 and y <= 5):
                        ni = 3
                    px[x, y] = fire_ramp[ni]

        # B. Three staggered flame tongues licking cleanly at y=0..2 (preserving #7a4e14 back rim!)
        for x in range(4, 12):
            px[x, 1] = C_RIM
        for x in range(2, 14):
            px[x, 2] = C_RIM

        tongues = [(5, 0.0), (8, 0.34), (10, 0.68)]
        for tx, ph in tongues:
            val = math.sin(2.0 * math.pi * (t + ph))
            sway = 1 if math.cos(2.0 * math.pi * (t + ph)) > 0.45 else 0
            cx = tx + sway
            if val > 0.0:
                px[cx, 2] = C_WHT if val > 0.65 else C_YEL
                if val > 0.35:
                    px[cx, 1] = C_YEL if val > 0.72 else C_ORG
                if val > 0.72:
                    set_px(px, W, H, cx, 0, C_RED)

        # C. Brass rim specular shimmer on y=8
        for x in range(3, 13):
            if rgb_hex(opx[x, 8]) in ("#fbeea6", "#ecd062"):
                s = math.sin(2.0 * math.pi * (t + x * 0.12))
                px[x, 8] = C_BRASS_HI if s > -0.15 else (C_BRASS_MID if s > -0.65 else C_BRASS_DRK)

        frames.append(fr)
    return frames


# ==============================================================================
# 13. snow_north__sn-ogv2-hot-spring-snow-tub (64x48, 8f) — 노천온천 욕조
# ==============================================================================
def anim_hot_spring_tub(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_W_BLUE = hex_to_rgba("#86b8c8")
    C_W_TEAL = hex_to_rgba("#6cbca0")
    C_W_MINT = hex_to_rgba("#a4dcc0")
    C_W_FOAM = hex_to_rgba("#c4e0e4")
    C_STM_WHT = hex_to_rgba("#fcfaf4")
    C_STM_CRM = hex_to_rgba("#f2eeea")
    C_STM_BLU = hex_to_rgba("#dde2e8")

    # Extract clean background without top detached steam wisp at (28..29, 4..5)
    bg = orig.copy()
    bg_px = bg.load()
    for y in (4, 5):
        for x in (28, 29):
            bg_px[x, y] = (0, 0, 0, 0)

    water_ramp = [C_W_BLUE, C_W_TEAL, C_W_MINT, C_W_FOAM, C_STM_WHT]
    water_hex = {"#86b8c8": 0, "#6cbca0": 1, "#a4dcc0": 2, "#c4e0e4": 3}

    # Floating wooden sake tray pixels (x=35..43, y=23..25)
    tray_px: list[tuple[int, int, tuple[int, int, int, int]]] = []
    for y in range(23, 26):
        for x in range(35, 44):
            if rgb_hex(opx[x, y]) in ("#e6c898", "#b88e5c", "#4a2e2c"):
                tray_px.append((x, y, opx[x, y]))

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = bg.copy()
        px = fr.load()

        # A. Warm mineral water ripples across the cedar tub (x=18..45, y=19..29)
        for y in range(19, 30):
            for x in range(18, 46):
                hx = rgb_hex(opx[x, y])
                if hx not in water_hex:
                    continue
                bi = water_hex[hx]
                r_ell = math.hypot((x - 31.0) / 1.8, (y - 24.5) / 0.85)
                wave = math.sin(2.0 * math.pi * (r_ell / 4.2 - t))
                delta = 1 if wave > 0.5 else (-1 if wave < -0.6 else 0)
                ni = max(0, min(len(water_ramp) - 1, bi + delta))
                px[x, y] = water_ramp[ni]

        # B. Gentle 1px bob of the floating wooden sake tray (f=3,4,5 dip +1px with mint ripple)
        if f in (3, 4, 5):
            for tx, ty, _ in tray_px:
                px[tx, ty] = C_W_MINT if ty == 23 else C_W_BLUE
            for tx, ty, col in tray_px:
                if ty + 1 <= 26:
                    px[tx, ty + 1] = col

        # C. Three S-curve rising white steam plumes (seamlessly connecting to (28..29, 4..5) at f=0!)
        # Plume 1 (center-left): reaches (28..29, 4..5) at f=0 -> rises & fades at y=2..3 on f=1..2, while next puff rises from y=12->5 on f=1..7!
        if f == 1:
            set_px(px, W, H, 29, 3, C_STM_CRM)
            set_px(px, W, H, 30, 4, C_STM_BLU)
        elif f == 2:
            set_px(px, W, H, 30, 2, C_STM_BLU)

        # Next center-left puff rising from above back rocks (y=11 down to y=5 across f=1..7 -> lands on (28..29,4..5) at f=8≡0!)
        ny = 12 - f  # f=1->11, ..., f=7->5
        nx = 28 + round(math.sin(2.0 * math.pi * (f / 8.0)))
        if px[nx, ny][3] == 0:
            set_px(px, W, H, nx, ny, C_STM_CRM)
        if px[nx + 1, ny + 1][3] == 0:
            set_px(px, W, H, nx + 1, ny + 1, C_STM_BLU)

        # Plume 2 (left tub surface steam curl around x=22..25, y=15..22)
        sy2 = 22 - f  # rises from water (21) up to (15)
        sx2 = 23 + (1 if f in (2, 3, 4) else 0)
        set_px(px, W, H, sx2, sy2, C_STM_WHT if sy2 >= 18 else C_STM_BLU)
        if sy2 + 1 <= 22:
            set_px(px, W, H, sx2 - 1, sy2 + 1, C_W_FOAM if sy2 >= 19 else C_STM_CRM)

        # Plume 3 (right-center water steam curl around x=33..36, y=14..21, active f=1..6)
        if f <= 6:
            sy3 = 21 - f
            sx3 = 34 + (-1 if f in (3, 4) else 0)
            set_px(px, W, H, sx3, sy3, C_STM_WHT if f <= 3 else C_STM_BLU)

        frames.append(fr)
    return frames


# ==============================================================================
# 14. snow_north__sn-spring (32x32, 8f) — 얼지 않는 샘
# ==============================================================================
def anim_sn_spring(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_STM_HI = hex_to_rgba("#f6f9fd")
    C_STM_MID = hex_to_rgba("#dce5f1")
    C_STM_SHD = hex_to_rgba("#bccade")
    C_STM_SLATE = hex_to_rgba("#7888a0")

    C_W_BLK = hex_to_rgba("#071528")
    C_W_DEEP = hex_to_rgba("#14292a")
    C_W_NAVY = hex_to_rgba("#2a3042")
    C_W_SLATE = hex_to_rgba("#414a60")
    C_W_CYAN = hex_to_rgba("#68aac0")
    C_W_ICE = hex_to_rgba("#98cfdc")

    # Build clean background on rows y=0..3 (transparent sky) & restore snow/outline behind steam on y=4..9
    bg = orig.copy()
    bg_px = bg.load()
    for y in range(0, 4):
        for x in range(0, W):
            bg_px[x, y] = (0, 0, 0, 0)
    # Row 4 stone/snow outline under the two steam crossings at x=13..14 and x=21
    bg_px[13, 4] = C_W_BLK
    bg_px[14, 4] = C_W_BLK
    bg_px[21, 4] = C_W_BLK
    # Rows 5..8 snow rim behind steam grey (#7888a0) trails
    for y in range(5, 9):
        for x in range(10, 24):
            if rgb_hex(opx[x, y]) == "#7888a0":
                bg_px[x, y] = C_STM_HI if y <= 7 else C_STM_SHD

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = bg.copy()
        px = fr.load()

        # A. Two continuous upward-snaking S-curve steam ribbons (y=0..12)
        # Left ribbon centered at x=12.3, Right ribbon centered at x=20.2
        for y in range(0, 13):
            # Upward traveling wave phase (1 full wavelength over 8px)
            ph_l = 2.0 * math.pi * (y / 8.0 + t)
            ph_r = 2.0 * math.pi * (y / 8.0 + t + 0.35)
            lx = round(12.2 + 1.15 * math.sin(ph_l))
            rx = round(20.2 + 1.05 * math.cos(ph_r))

            for bx, ph in ((lx, ph_l), (rx, ph_r)):
                if y <= 3:
                    # Against dark sky: crisp 1-2px white/ice-blue steam ribbon
                    c1 = C_STM_MID if math.sin(ph * 1.5) > -0.3 else C_STM_SHD
                    set_px(px, W, H, bx, y, c1)
                    if y in (1, 2):
                        set_px(px, W, H, bx + 1, y, C_STM_SHD)
                elif y == 4:
                    # Crossing top outline
                    set_px(px, W, H, bx, y, C_STM_MID)
                    if bx + 1 < 23:
                        set_px(px, W, H, bx + 1, y, C_STM_SHD)
                elif 5 <= y <= 8:
                    # Over white snow bank: soft slate contrast shadow + bright puff core
                    set_px(px, W, H, bx, y, C_STM_SLATE)
                else:
                    # Rising out of dark water (y=9..12)
                    if (y + f) % 3 != 0:
                        set_px(px, W, H, bx, y, C_STM_MID if y >= 11 else C_STM_SHD)

        # B. Unfrozen spring water concentric ripples & welling bubbles (x=7..24, y=11..19)
        for y in range(11, 20):
            for x in range(7, 25):
                hx = rgb_hex(opx[x, y])
                if hx not in ("#071528", "#14292a", "#2a3042", "#414a60"):
                    continue
                # Keep outer border #071528 if outside water pool
                if x <= 7 or x >= 24:
                    continue
                r_ell = math.hypot((x - 15.5) / 1.3, (y - 14.8) / 0.8)
                if r_ell > 6.2:
                    continue
                wave = math.sin(2.0 * math.pi * (r_ell / 3.2 - t))
                if wave > 0.72:
                    px[x, y] = C_W_CYAN if r_ell > 4.2 else C_W_SLATE
                elif wave > 0.25:
                    px[x, y] = C_W_NAVY
                elif wave > -0.35:
                    px[x, y] = C_W_DEEP
                else:
                    px[x, y] = C_W_BLK

        # Shimmer on icy cyan water edge (y=10..19)
        for y in range(10, 20):
            for x in range(6, 26):
                if rgb_hex(opx[x, y]) == "#68aac0":
                    if (x + y + f) % 4 == 0:
                        px[x, y] = C_W_ICE

        frames.append(fr)
    return frames


# ==============================================================================
# 15 & 16. snow_north__sn-banner-aurora & -b (16x32, 8f) — 벽걸이 오로라 깃발 A/B
# ==============================================================================
def anim_aurora_banner(orig: Image.Image, N: int, reverse_dir: bool = False) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_OUT = hex_to_rgba("#071528")
    C_AURORA = hex_to_rgba("#3fae8c")
    C_SNOW_GLINT = hex_to_rgba("#dce5f1")

    # Detect main & shadow cloth colors directly from row 6 of orig
    # Row 6 pattern in orig is: .BFFGHFFGHFFGHB. -> x=2 is F (main), x=5 is H (shadow)
    C_MAIN = opx[2, 6]
    C_SHAD = opx[5, 6]

    # Vertically phase-lagged wind billow (pinned at top rod y=6..12, whipping at swallowtail y=26..31)
    # Every adjacent frame step (including f=7 -> f=0) changes by at most 1px!
    zone_mid = [0, 1, 1, 0, -1, -1, 0, 0]       # y=13..19
    zone_low = [0, 0, 1, 1, 0, -1, -1, 0]       # y=20..25
    zone_tip = [0, 0, 1, 1, 1, 0, -1, -1]       # y=26..31

    def row_pattern_color(x_local: int, y_eff: int) -> tuple[int, int, int, int]:
        # Reproduces exact 8-row vertical aurora weave of orig:
        # y_mod 0,1: FFGH... | 2,3: HFFG... | 4,5: FFGH... | 6,7: FGHF...
        ym = (y_eff - 6) % 8
        shift_map = [0, 0, -1, -1, 0, 0, 1, 1]
        idx = (x_local + shift_map[ym]) % 4
        if idx in (0, 1):
            return C_MAIN
        elif idx == 2:
            return C_AURORA
        else:
            return C_SHAD

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # Clear cloth region y=6..31 (keep snow-topped crossbar y=0..5 100% stationary!)
        for y in range(6, H):
            for x in range(0, W):
                px[x, y] = (0, 0, 0, 0)

        flow = -f if not reverse_dir else f

        for y in range(6, H):
            if y <= 12:
                dx = 0
            elif y <= 19:
                dx = zone_mid[f]
            elif y <= 25:
                dx = zone_low[f]
            else:
                dx = zone_tip[f]
            if reverse_dir:
                dx = -dx

            # Reconstruct row silhouette from orig row y shifted by dx
            for x in range(0, W):
                if opx[x, y][3] == 0:
                    continue
                nx = x + dx
                if rgb_hex(opx[x, y]) == "#071528":
                    set_px(px, W, H, nx, y, C_OUT)
                else:
                    col = row_pattern_color(x - 2, y + flow)
                    # Subtle aurora specular shimmer on wind-billow crest
                    if dx != 0 and col == C_AURORA and (y + f) % 7 == 0:
                        col = C_SNOW_GLINT
                    set_px(px, W, H, nx, y, col)

        frames.append(fr)
    return frames


# ==============================================================================
# 17. snow_north__sn-mill (80x80, 8f) — 설원 물방앗간
# ==============================================================================
def anim_sn_mill(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_WIN_HI = hex_to_rgba("#fbcf6a")
    C_WIN_MID = hex_to_rgba("#e8922e")
    C_WIN_DEEP = hex_to_rgba("#b5561c")

    C_SMK_DRK = hex_to_rgba("#5a6680")
    C_SMK_MID = hex_to_rgba("#7888a0")
    C_SMK_LIT = hex_to_rgba("#97a8c6")
    C_SNOW_WHT = hex_to_rgba("#f6f9fd")
    C_SNOW_ICE = hex_to_rgba("#dce5f1")

    C_ICE_HI = hex_to_rgba("#d2eef4")
    C_ICE_MID = hex_to_rgba("#98cfdc")
    C_ICE_BLU = hex_to_rgba("#68aac0")
    C_ICE_DEEP = hex_to_rgba("#4486a2")

    # Puffing chimney smoke cycle above flue (x=22..25, y=7..8):
    # Starts emerging from flue at f=1, curls up-right across f=2..6, thins into snow tones at f=7 -> clear at f=0!
    smoke_frames: dict[int, list[tuple[int, int, tuple[int, int, int, int]]]] = {
        1: [(23, 7, C_SMK_DRK), (24, 7, C_SMK_MID), (23, 6, C_SMK_MID)],
        2: [(23, 6, C_SMK_MID), (24, 6, C_SMK_LIT), (24, 5, C_SMK_MID), (25, 5, C_SMK_LIT)],
        3: [(24, 6, C_SMK_DRK), (24, 5, C_SMK_LIT), (25, 5, C_SNOW_WHT), (25, 4, C_SMK_MID), (26, 4, C_SMK_LIT)],
        4: [(25, 5, C_SMK_MID), (25, 4, C_SNOW_WHT), (26, 4, C_SMK_LIT), (26, 3, C_SMK_MID), (27, 3, C_SMK_LIT)],
        5: [(26, 4, C_SMK_MID), (26, 3, C_SNOW_WHT), (27, 3, C_SMK_LIT), (28, 2, C_SMK_MID), (29, 2, C_SMK_LIT)],
        6: [(27, 3, C_SMK_LIT), (28, 2, C_SNOW_WHT), (29, 2, C_SMK_LIT), (30, 1, C_SMK_MID)],
        7: [(29, 2, C_SMK_LIT), (30, 1, C_SNOW_WHT)],
    }

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Chimney hearth smoke puffing gently from flue (x=22..31, y=1..7)
        for sx, sy, scol in smoke_frames.get(f, []):
            set_px(px, W, H, sx, sy, scol)

        # B. Cozy flickering warm hearth glow inside the 3 cabin windows (y=56..64)
        win_ranges = [(7, 15, 0.0), (34, 42, 0.33), (50, 58, 0.66)]
        for wx0, wx1, wph in win_ranges:
            glow = math.sin(2.0 * math.pi * (t + wph))
            for y in range(56, 65):
                for x in range(wx0, wx1 + 1):
                    hx = rgb_hex(opx[x, y])
                    if hx not in ("#fbcf6a", "#e8922e", "#b5561c"):
                        continue
                    # Upper-left panes brighter, shifting smoothly with hearth glow
                    dist = (x - wx0) * 0.4 + (y - 56) * 0.55 - glow * 1.4
                    if dist < 1.6:
                        px[x, y] = C_WIN_HI
                    elif dist < 4.2:
                        px[x, y] = C_WIN_MID
                    else:
                        px[x, y] = C_WIN_DEEP
            # Subtle warm reflection on snowy window sill (y=65) when window brightens
            if glow > 0.45:
                for sx in range(wx0 + 1, wx1):
                    if rgb_hex(opx[sx, 65]) == "#dce5f1":
                        px[sx, 65] = C_SNOW_WHT

        # C. Crystalline ice specular glints sweeping across eaves icicles (y=46..47) & frozen chute (x=64..75, y=50..79)
        for y in range(46, 80):
            for x in range(3, 76):
                hx = rgb_hex(opx[x, y])
                if hx in ("#d2eef4", "#98cfdc", "#68aac0", "#4486a2"):
                    band = (x + y - f * 5) % 20
                    if band == 0:
                        px[x, y] = C_SNOW_WHT if hx in ("#d2eef4", "#98cfdc") else C_ICE_HI
                    elif band == 1 and hx == "#4486a2":
                        px[x, y] = C_ICE_BLU

        # D. Slow melt-water droplet forming & dripping down frozen wheel cover icicle (x=69, y=65..74)
        drip_y = 65 + f  # f=1..7 -> y=66..72, merges into ice column at y=73!
        if drip_y <= 72:
            set_px(px, W, H, 69, drip_y, C_ICE_HI if f < 5 else C_ICE_MID)

        frames.append(fr)
    return frames


# ==============================================================================
# 18. desert_east__de-shard (16x16, 8f) — 빛나는 파편·샘의 심장 조각
# ==============================================================================
def anim_de_shard(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_CORE = hex_to_rgba("#fff4c0")
    C_MINT = hex_to_rgba("#96e2cf")
    C_AQUA = hex_to_rgba("#52c4b0")
    C_TEAL = hex_to_rgba("#2aa296")
    C_DEEP = hex_to_rgba("#1b7e7a")
    C_SAND_HI = hex_to_rgba("#ebca88")

    shard_ramp = [C_DEEP, C_TEAL, C_AQUA, C_MINT, C_CORE]
    hex_idx = {
        "#1b7e7a": 0,
        "#2aa296": 1,
        "#52c4b0": 2,
        "#96e2cf": 3,
        "#fff4c0": 4,
    }

    # Rising luminous mist motes around crystal shoulders (f=1..7)
    mist_l = {1: (3, 7), 2: (2, 6), 3: (2, 5), 4: (3, 4), 5: (3, 3), 6: (4, 2)}
    mist_r = {2: (12, 8), 3: (13, 7), 4: (13, 6), 5: (12, 5), 6: (12, 4), 7: (11, 3)}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Heart-core breath & upward refractive wave through all 3 crystal shards
        pulse = math.sin(2.0 * math.pi * t)
        for y in range(1, 13):
            for x in range(1, 15):
                hx = rgb_hex(opx[x, y])
                if hx not in hex_idx:
                    continue
                bi = hex_idx[hx]
                wave = math.sin(2.0 * math.pi * (t - (12 - y) / 9.0 - x * 0.04))
                delta = 0
                if bi == 4:
                    # Golden-white heart core breathes gently
                    delta = 0 if pulse >= -0.35 else -1
                else:
                    if wave > 0.48:
                        delta = 1
                    elif wave < -0.62:
                        delta = -1
                ni = max(0, min(4, bi + delta))
                # Keep #fff4c0 core localized near center (x=6..9, y=4..9)
                if ni == 4 and not (6 <= x <= 9 and 4 <= y <= 9):
                    ni = 3
                px[x, y] = shard_ramp[ni]

        # B. Rising luminous mist motes in air next to crystal
        if f in mist_l:
            mx, my = mist_l[f]
            if px[mx, my][3] == 0:
                set_px(px, W, H, mx, my, C_MINT if f <= 3 else C_AQUA)
        if f in mist_r:
            mx, my = mist_r[f]
            if px[mx, my][3] == 0:
                set_px(px, W, H, mx, my, C_MINT if f <= 4 else C_TEAL)

        # C. Warm golden reflection glint on sand grains touching crystal base (y=10..12)
        if pulse > 0.4:
            px[4, 10] = C_CORE
            px[11, 11] = C_SAND_HI

        frames.append(fr)
    return frames


# ==============================================================================
# 19. desert_east__de-brazier-stand (16x32, 12f) — 놋 화로대
# ==============================================================================
def anim_de_brazier_stand(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_TIP = hex_to_rgba("#7a2a08")
    C_RIM = hex_to_rgba("#7a4e14")
    C_YEL = hex_to_rgba("#fcd060")
    C_WHT = hex_to_rgba("#fff4c0")
    C_ORG = hex_to_rgba("#f09028")
    C_COAL = hex_to_rgba("#3e2a20")
    C_DARK = hex_to_rgba("#2a1a14")
    C_BRASS_HI = hex_to_rgba("#fbeea6")
    C_BRASS_MID = hex_to_rgba("#d1a52e")

    fire_ramp = [C_DARK, C_COAL, C_TIP, C_ORG, C_YEL, C_WHT]
    fire_hex = {
        "#2a1a14": 0,
        "#3e2a20": 1,
        "#7a2a08": 2,
        "#f09028": 3,
        "#fcd060": 4,
        "#fff4c0": 5,
    }

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # Clear only above-bowl flame tips (y=0..5) and inner flame row y=6 (preserving #7a4e14 brass rim!)
        for y in range(0, 6):
            for x in range(0, W):
                px[x, y] = (0, 0, 0, 0)
        for x in range(0, W):
            px[x, 6] = C_RIM if x in (4, 6) else (0, 0, 0, 0)

        # A. Organic coal & inner flame breathing inside bowl (y=7..11, x=2..13) preserving brass rim (#7a4e14)
        for y in range(7, 12):
            for x in range(2, 14):
                hx = rgb_hex(opx[x, y])
                if hx in fire_hex and not (y >= 11 and hx == "#2a1a14"):
                    bi = fire_hex[hx]
                    ph = math.sin(2.0 * math.pi * (t * 2.0 - math.hypot(x - 7.5, y - 7.5) * 0.30 + x * 0.11))
                    delta = 1 if ph > 0.48 else (-1 if ph < -0.55 else 0)
                    ni = max(1 if y <= 10 else 0, min(5, bi + delta))
                    if ni == 5 and not (5 <= x <= 10 and y <= 8):
                        ni = 4
                    px[x, y] = fire_ramp[ni]

        # B. Twin dancing flame tongues on y=2..6 (main tongue at x=7..8, secondary tongue at x=10..11)
        sway_a = round(math.sin(2.0 * math.pi * t))
        sway_b = round(math.cos(2.0 * math.pi * t))
        tall_a = 1 if f in (1, 2, 3, 7, 8) else 0
        tall_b = 1 if f in (4, 5, 6, 10, 11) else 0

        # Row 6 flame base crown (x=4..11)
        set_px(px, W, H, 4, 6, C_RIM)
        set_px(px, W, H, 5, 6, C_TIP if sway_a > 0 else C_ORG)
        set_px(px, W, H, 6, 6, C_RIM if sway_a > 0 else C_YEL)
        set_px(px, W, H, 7, 6, C_YEL if f % 3 == 0 else C_WHT)
        set_px(px, W, H, 8, 6, C_WHT)
        set_px(px, W, H, 9, 6, C_YEL if tall_b else C_TIP)
        set_px(px, W, H, 10, 6, C_ORG if tall_b else C_TIP)
        set_px(px, W, H, 11, 6, C_TIP)

        # Main tongue (around x=7 + sway_a, y=3..5)
        ca = 7 + sway_a
        set_px(px, W, H, ca, 5, C_YEL if tall_a else C_TIP)
        set_px(px, W, H, ca + 1, 5, C_TIP)
        set_px(px, W, H, ca, 4, C_ORG if tall_a else C_TIP)
        if tall_a:
            set_px(px, W, H, ca, 3, C_TIP)

        # Secondary right tongue (around x=10..11, y=4..5)
        cb = 10 + (1 if sway_b >= 0 else 0)
        set_px(px, W, H, cb, 5, C_ORG if tall_b else C_TIP)
        if tall_b:
            set_px(px, W, H, cb, 4, C_TIP)

        # Rising tiny ember spark mid-loop (f=2..4 and f=9)
        if f in (2, 3, 4):
            sy = 3 - (f - 2)
            set_px(px, W, H, 7 + sway_a, sy, C_YEL if f == 2 else C_TIP)
        elif f == 9:
            set_px(px, W, H, 10, 3, C_TIP)

        # C. Subtle warm brass reflection on bowl lip (y=12..13) & collar (y=19)
        glow = math.sin(2.0 * math.pi * t * 2.0)
        if glow > 0.35:
            px[3, 12] = C_BRASS_HI
            px[12, 12] = C_BRASS_HI
            px[7, 19] = C_WHT
        elif glow < -0.35:
            px[2, 12] = C_BRASS_MID

        frames.append(fr)
    return frames


# ==============================================================================
# Dispatcher & Strip Builder
# ==============================================================================
DISPATCH = {
    "desert_east__de-fountain": anim_de_fountain,
    "desert_east__de-fountain-indoor": anim_de_fountain_indoor,
    "desert_east__de-ogv2-oasis-noria-wheel": anim_oasis_noria,
    "joseon_baram__jb-dilbang": anim_jb_dilbang,
    "joseon_baram__jb-waterwheel": anim_jb_waterwheel,
    "desert_east__de-torch-stand": anim_de_torch_stand,
    "joseon_baram__jb-cav_torch_a": lambda im, n: anim_jb_cav_torch(im, n, phase_shift=0.0, wide_bowl=False),
    "joseon_baram__jb-cav_torch_b": lambda im, n: anim_jb_cav_torch(im, n, phase_shift=0.42, wide_bowl=True),
    "desert_east__de-save-crystal": anim_de_save_crystal,
    "snow_north__sn-cauldron": anim_sn_cauldron,
    "snow_north__sn-ogv2-aurora-runestone-shrine": anim_aurora_runestone,
    "desert_east__de-brazier": anim_de_brazier,
    "snow_north__sn-ogv2-hot-spring-snow-tub": anim_hot_spring_tub,
    "snow_north__sn-spring": anim_sn_spring,
    "snow_north__sn-banner-aurora": lambda im, n: anim_aurora_banner(im, n, reverse_dir=False),
    "snow_north__sn-banner-aurora-b": lambda im, n: anim_aurora_banner(im, n, reverse_dir=True),
    "snow_north__sn-mill": anim_sn_mill,
    "desert_east__de-shard": anim_de_shard,
    "desert_east__de-brazier-stand": anim_de_brazier_stand,
}


def main():
    here = Path(__file__).resolve().parent
    manifest_path = here / "wave1_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    for it in manifest["items"]:
        slug = it["slug"]
        orig = Image.open(it["origPng"]).convert("RGBA")
        W, H = orig.size
        N = it["frames"]

        if slug not in DISPATCH:
            raise KeyError(f"Missing animator for {slug}")

        frames = DISPATCH[slug](orig, N)
        assert len(frames) == N, f"{slug}: expected {N} frames, got {len(frames)}"
        assert frames[0].tobytes() == orig.tobytes(), f"{slug}: frame 0 mismatch"

        strip = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
        strip.paste(orig, (0, 0))

        # Safety sanitize frames 1..N-1 (binary alpha + zero new #000000)
        opx = orig.load()
        orig_black = {
            (x, y)
            for y in range(H)
            for x in range(W)
            if opx[x, y][3] == 255 and opx[x, y][:3] == (0, 0, 0)
        }
        for fi in range(1, N):
            fr = frames[fi]
            fpx = fr.load()
            for y in range(H):
                for x in range(W):
                    r, g, b, a = fpx[x, y]
                    if a < 128:
                        fpx[x, y] = (0, 0, 0, 0)
                    else:
                        if (r, g, b) == (0, 0, 0) and (x, y) not in orig_black:
                            r, g, b = 3, 4, 4
                        fpx[x, y] = (r, g, b, 255)
            strip.paste(fr, (fi * W, 0))

        out_path = Path(it["stripPng"])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        strip.save(out_path, "PNG")
        uniq = len({frames[i].tobytes() for i in range(N)})
        print(f"[OK] {slug:45s} -> {W*N:4d}x{H:<3d} ({uniq}/{N} unique frames)")


if __name__ == "__main__":
    main()
