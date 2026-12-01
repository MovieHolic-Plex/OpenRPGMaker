#!/usr/bin/env python3
"""
Wave 1 Ambient Pixel-Art Strip Generator for Worker W7
(Steampunk City · Wizarding World · Sky Island — 20 assets)

Rules enforced:
- Frame 0 is 100% byte-identical to origPng.
- Binary alpha only (0 or 255).
- Zero newly introduced pure black (#000000) pixels.
- Sub-part physical cyclical animation (t = f / N) using original sprite palettes.
"""

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
MANIFEST_PATH = HERE / "wave1_manifest.json"


def hex_rgba(hx: str) -> tuple[int, int, int, int]:
    hx = hx.lstrip("#")
    r = int(hx[0:2], 16)
    g = int(hx[2:4], 16)
    b = int(hx[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        r, g, b = 16, 16, 24
    return (r, g, b, 255)


def rgb_hex(px_val: tuple[int, int, int, int]) -> str:
    return f"#{px_val[0]:02x}{px_val[1]:02x}{px_val[2]:02x}"


def set_px(px, W: int, H: int, x: int, y: int, col: tuple[int, int, int, int]):
    if 0 <= x < W and 0 <= y < H:
        if col[3] == 255 and col[0] == 0 and col[1] == 0 and col[2] == 0:
            col = (16, 16, 24, 255)
        px[x, y] = col


def draw_line_px(px, W: int, H: int, x0: float, y0: float, x1: float, y1: float, col: tuple[int, int, int, int]):
    steps = max(1, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
    for i in range(steps + 1):
        u = i / steps
        xi = int(round(x0 + (x1 - x0) * u))
        yi = int(round(y0 + (y1 - y0) * u))
        set_px(px, W, H, xi, yi, col)


# ---------------------------------------------------------------------------
# [00] sky_island__si-ogv2-floating-crystal-fountain (48x48, 12f)
# ---------------------------------------------------------------------------
def anim_si_crystal_fountain(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()
    c_white = hex_rgba("#fcfaf4")
    c_ice = hex_rgba("#c4e0e4")
    c_lt = hex_rgba("#86b8c8")
    c_mid = hex_rgba("#5490a8")
    c_dk = hex_rgba("#346a86")
    c_blue = hex_rgba("#6c98cc")
    c_royalblue = hex_rgba("#4470b0")
    c_gold_hi = hex_rgba("#f8eca0")
    c_gold_mid = hex_rgba("#ecd060")
    c_gold_dk = hex_rgba("#d4ac38")
    c_teal = hex_rgba("#6cbca0")

    # Separate floating crystal + golden halo ring (y=1..17) from waterfall tendrils
    crystal_pixels = {}
    for y in range(1, 18):
        for x in range(16, 32):
            val = opx[x, y]
            if val[3] == 0:
                continue
            # Exclude waterfall outer tendrils at y>=14
            if y >= 14 and (x <= 19 or x >= 28):
                continue
            crystal_pixels[(x, y)] = val

    # Smooth 12f levitation curve (returns smoothly through 0)
    bob_dy = [0, 0, -1, -1, -1, -1, 0, 0, 1, 1, 0, 0]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        dy = bob_dy[f]

        # Clear original crystal region
        for (x, y) in crystal_pixels:
            px[x, y] = (0, 0, 0, 0)

        # Redraw shifted crystal + traveling facet sheen & golden ring glint
        sheen_band = (f * 2) % 16 + 2
        ring_angle = 2 * math.pi * f / N
        ring_gx = 23.5 + 6.5 * math.cos(ring_angle)
        for (x, y), val in crystal_pixels.items():
            hx = rgb_hex(val)
            ny = y + dy
            ncol = val
            # Facet shimmer inside crystal (not outline #162a4a)
            if hx in ("#86b8c8", "#5490a8", "#c4e0e4") and abs((y + (x - 23) // 2) - sheen_band) <= 1:
                if hx == "#5490a8":
                    ncol = c_lt
                elif hx == "#86b8c8":
                    ncol = c_ice
                elif hx == "#c4e0e4":
                    ncol = c_white
            elif hx == "#6cbca0" and f in (3, 4, 9, 10):
                ncol = c_ice
            # Golden halo ring glint (y=9..13)
            if hx in ("#aa8024", "#ecd060", "#f8eca0", "#7a5420") and 9 <= y <= 13:
                if abs(x - ring_gx) <= 1.6 and hx != "#7a5420":
                    ncol = c_white if abs(x - ring_gx) < 0.8 else c_gold_hi
                elif hx == "#f8eca0" and abs(x - ring_gx) > 4.0:
                    ncol = c_gold_mid
            set_px(px, W, H, x, ny, ncol)

        # Connect upper twin waterfall streams smoothly under crystal (y=13..21)
        for y in range(14, 21):
            for x in (18, 19, 20, 28, 29, 30):
                val = opx[x, y]
                if val[3] > 0 and (x, y) not in crystal_pixels:
                    phase = (y - f) % 4
                    if phase == 0:
                        px[x, y] = c_white
                    elif phase == 1:
                        px[x, y] = c_ice
                    else:
                        px[x, y] = c_lt

        # Upper basin water shimmer (y=21..24, x=17..30)
        for y in range(21, 25):
            for x in range(17, 31):
                hx = rgb_hex(opx[x, y])
                if hx in ("#c4e0e4", "#5490a8", "#86b8c8"):
                    r_top = abs(x - 23.5) + (y - 22.5) * 1.5
                    w_ph = (r_top - f * 0.8) % 4.0
                    if w_ph < 1.0:
                        px[x, y] = c_white
                    elif w_ph < 2.5:
                        px[x, y] = c_ice
                    else:
                        px[x, y] = c_lt if hx != "#5490a8" else c_mid

        # 4 vertical waterfall pillars (y=25..35)
        pillar_cols = (17, 18, 22, 23, 26, 27, 30, 31)
        for y in range(25, 36):
            for x in pillar_cols:
                hx = rgb_hex(opx[x, y])
                if hx in ("#6c98cc", "#86b8c8", "#fcfaf4", "#5490a8", "#c4e0e4"):
                    p_off = 0 if x in (17, 18, 30, 31) else 2
                    ph = (y + p_off - f) % 4
                    if ph == 0:
                        px[x, y] = c_white
                    elif ph == 1:
                        px[x, y] = c_ice
                    elif ph == 2:
                        px[x, y] = c_lt
                    else:
                        px[x, y] = c_blue

        # Lower star-pool concentric ripples (y=31..39, x=12..35)
        water_set = {"#5490a8", "#86b8c8", "#c4e0e4", "#fcfaf4", "#346a86", "#4470b0"}
        for y in range(31, 40):
            for x in range(12, 36):
                if x in pillar_cols and y <= 35:
                    continue
                hx = rgb_hex(opx[x, y])
                if hx in water_set:
                    dist = math.hypot((x - 23.5) * 0.85, (y - 35.5) * 1.65)
                    # Blend smoothly back to orig at f=0/12 using cyclic wave
                    wave = math.sin(2 * math.pi * (f / N) - dist * 0.95)
                    base_wave = math.sin(-dist * 0.95)
                    delta = wave - base_wave
                    if delta > 0.65:
                        px[x, y] = c_white if hx in ("#c4e0e4", "#fcfaf4", "#86b8c8") else c_lt
                    elif delta > 0.25:
                        px[x, y] = c_ice if hx in ("#86b8c8", "#c4e0e4") else c_mid
                    elif delta < -0.55:
                        px[x, y] = c_dk if hx in ("#5490a8", "#346a86", "#4470b0") else c_mid

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [01] steampunk_city__sp-fountain (48x32, 12f)
# ---------------------------------------------------------------------------
def anim_sp_fountain(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()
    c_spray_hi = hex_rgba("#e8d393")
    c_spray = hex_rgba("#b0a59e")
    c_spray_mid = hex_rgba("#8e847d")
    c_water = hex_rgba("#414b59")
    c_water_dk = hex_rgba("#2a3440")
    c_stone_dk = hex_rgba("#342c26")
    c_brass_hi = hex_rgba("#e8d393")
    c_brass = hex_rgba("#d0a75c")

    frames = [orig.copy()]
    # Rhythmic pressurized fountain jet + expanding concentric basin ripples
    # Jet top y per frame (f=0 has top at y=1)
    jet_tops = [1, 0, 0, 0, 1, 1, 2, 2, 1, 1, 1, 1]

    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # 1. Animate central steam-water spout (y=0..7, x=21..26)
        # Restore y=1..3 background (transparent) and y=4 rim (#342c26)
        for y in range(0, 4):
            for x in range(20, 28):
                px[x, y] = (0, 0, 0, 0)
        for x in range(21, 26):
            px[x, 4] = c_stone_dk

        jtop = jet_tops[f]
        # Main central column x=23..24
        for y in range(jtop, 8):
            ph = (y + f) % 3
            if y == jtop:
                set_px(px, W, H, 23 if f % 2 == 0 else 24, y, c_spray_hi if f in (1, 2, 3) else c_spray)
            else:
                c1 = c_spray_hi if ph == 0 else c_spray
                c2 = c_spray if ph != 2 else c_spray_mid
                set_px(px, W, H, 23, y, c1)
                set_px(px, W, H, 24, y, c2)

        # Crown spray droplets arcing out from jet tip on surge frames
        if f in (1, 2, 3, 4):
            spread = f
            dy_drop = 1 + (f // 2)
            set_px(px, W, H, 23 - spread, jtop + dy_drop, c_spray)
            set_px(px, W, H, 24 + spread, jtop + dy_drop, c_spray)
        if f in (3, 4, 5, 6):
            # Overflow trickle off brass saucer rim (x=19, 28, y=11..14)
            ty = 10 + (f - 2)
            set_px(px, W, H, 19, ty, c_spray_mid if f == 6 else c_spray)
            set_px(px, W, H, 28, ty, c_spray_mid if f == 6 else c_spray)

        # Brass nozzle sheen pulse
        if f in (1, 2, 3):
            set_px(px, W, H, 21, 6, c_brass_hi)
            set_px(px, W, H, 26, 6, c_brass_hi)
        elif f in (7, 8):
            set_px(px, W, H, 25, 6, c_brass)

        # 2. Concentric elliptical ripples in dark water basin (#414b59 / #2a3440)
        # Pulse-born wave that emerges gently through #2a3440 at f=1 and fades out through #2a3440 at f=10..11
        env = math.sin(math.pi * f / N)  # 0 at f=0 and f=N; 0.258 at f=1,11; 0.5 at f=2,10; 1.0 at f=6
        r_front1 = 3.2 + (f / N) * 14.8
        r_front2 = 3.2 + max(0.0, (f - 4) / N) * 13.5

        for y in range(8, 23):
            for x in range(5, 43):
                # Skip central pedestal & brass nozzle
                if 19 <= x <= 28 and 5 <= y <= 16:
                    continue
                hx = rgb_hex(opx[x, y])
                if hx not in ("#414b59", "#2a3440"):
                    continue
                dist = math.hypot((x - 23.5) * 0.85, (y - 14.5) * 1.55)
                d1 = abs(dist - r_front1)
                d2 = abs(dist - r_front2) if 5 <= f <= 10 else 99.0
                if d1 < 0.72 and env > 0.42:
                    px[x, y] = c_spray if (env > 0.72 and (x + y + f) % 2 == 0) else c_spray_mid
                elif d1 < 1.35 and env > 0.18:
                    px[x, y] = c_water_dk
                elif d2 < 0.68 and 6 <= f <= 9:
                    px[x, y] = c_spray_mid
                elif d2 < 1.30 and 5 <= f <= 10:
                    px[x, y] = c_water_dk

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [02] steampunk_city__sp-v2-prop-gear-fountain (64x64, 12f)
# ---------------------------------------------------------------------------
def anim_sp_gear_fountain(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_outline = hex_rgba("#16191f")
    c_steel_hi = hex_rgba("#cfd4e0")
    c_steel_lt = hex_rgba("#abb1bf")
    c_steel_mid = hex_rgba("#898f9c")
    c_steel_sh = hex_rgba("#626e80")
    c_steel_dk = hex_rgba("#454d5c")

    c_white = hex_rgba("#fcfaf4")
    c_ice = hex_rgba("#c4e0e4")
    c_w_lt = hex_rgba("#86b8c8")
    c_w_mid = hex_rgba("#5490a8")
    c_w_dk = hex_rgba("#346a86")

    # Gear center inside upper ring: cx=31.5, cy=15.5
    cx, cy = 31.5, 15.5
    # Extract inner gear region r <= 8.3 (outer ring sits at r >= 9.2)
    gear_mask = set()
    for y in range(7, 25):
        for x in range(23, 41):
            r = math.hypot(x - cx, y - cy)
            if r <= 8.4 and opx[x, y][3] > 0:
                gear_mask.add((x, y))

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # 1. Rotate 8-tooth inner gear smoothly: 1 tooth (45 deg) per 6 frames = 90 deg over 12f!
        theta = (math.pi / 2.0) * (f / N)
        cos_t = math.cos(-theta)
        sin_t = math.sin(-theta)

        # Clear inner gear pixels (keep crossbars at r > 8.4 untouched)
        for (gx, gy) in gear_mask:
            px[gx, gy] = (0, 0, 0, 0)

        # Procedural + inverse-sampled crisp 8-tooth gear matching orig geometry
        for y in range(7, 25):
            for x in range(23, 41):
                dx = x - cx
                dy = y - cy
                r = math.hypot(dx, dy)
                if r > 8.4:
                    continue
                # Inverse rotate back to f=0 gear space
                sx = int(round(cx + dx * cos_t - dy * sin_t))
                sy = int(round(cy + dx * sin_t + dy * cos_t))
                if (sx, sy) in gear_mask:
                    orig_col = opx[sx, sy]
                    hx = rgb_hex(orig_col)
                    if hx == "#16191f":
                        px[x, y] = c_outline
                    elif r < 1.8:
                        px[x, y] = c_steel_hi if (dx + dy < 0) else c_steel_mid
                    else:
                        # Preserve top-left directional lighting!
                        lit = (-dx * 0.7 - dy * 0.7) / max(1.0, r)
                        if lit > 0.25:
                            px[x, y] = c_steel_lt
                        elif lit > -0.2:
                            px[x, y] = c_steel_mid if r < 4.5 else c_steel_lt
                        elif lit > -0.55:
                            px[x, y] = c_steel_sh
                        else:
                            px[x, y] = c_steel_dk if r < 5.0 else c_steel_sh

        # Top finial water spout bubble (x=31..33, y=2..4)
        if f % 4 in (1, 2):
            set_px(px, W, H, 32, 1, c_white if f % 4 == 1 else c_steel_hi)
            set_px(px, W, H, 31, 2, c_white)
        elif f % 4 == 3:
            set_px(px, W, H, 32, 2, c_white)

        # 2. Diagonal twin water jets (left x=14..25, right x=38..49, y=29..42)
        # Plus concentric basin ripples (y=32..51) cycling 1 full wavelength over 12f
        water_cols = {"#fcfaf4", "#c4e0e4", "#86b8c8", "#5490a8", "#346a86"}
        for y in range(29, 52):
            for x in range(10, 54):
                # Skip central stone pillar x=26..37, y=28..42
                if 26 <= x <= 37 and y <= 42:
                    continue
                hx = rgb_hex(opx[x, y])
                if hx not in water_cols:
                    continue

                # Check if pixel is on left or right diagonal jet
                on_left_jet = (29 <= y <= 41) and abs((x + y) - 55) <= 1.5 and x <= 25
                on_right_jet = (29 <= y <= 41) and abs((x - y) - 8) <= 1.5 and x >= 38

                if on_left_jet or on_right_jet:
                    ph = (y - f) % 4
                    if ph == 0:
                        px[x, y] = c_white
                    elif ph == 1:
                        px[x, y] = c_ice
                    elif ph == 2:
                        px[x, y] = c_w_lt
                    else:
                        px[x, y] = c_white if y >= 40 else c_ice
                elif y == 43 and 23 <= x <= 40:
                    # Foam collar around pillar base
                    if (x + f) % 3 == 0:
                        px[x, y] = c_white
                    elif (x + f) % 3 == 1:
                        px[x, y] = c_ice
                    else:
                        px[x, y] = c_w_lt
                else:
                    # Basin concentric wave rings around (31.5, 40.0)
                    dist = math.hypot((x - 31.5) * 0.78, (y - 40.0) * 1.38)
                    # Shift radial phase by 2*pi * f / N so f=N matches f=0
                    wave = math.sin(dist * 1.45 - 2 * math.pi * f / N)
                    base = math.sin(dist * 1.45)
                    diff = wave - base
                    ramp = [c_w_dk, c_w_mid, c_w_lt, c_ice, c_white]
                    idx_map = {"#346a86": 0, "#5490a8": 1, "#86b8c8": 2, "#c4e0e4": 3, "#fcfaf4": 4}
                    bi = idx_map[hx]
                    step = 1 if diff > 0.55 else (-1 if diff < -0.55 else 0)
                    ni = max(0, min(3 if dist > 6 else 4, bi + step))
                    px[x, y] = ramp[ni]

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [03] wizarding_world__wz-v2-prop-courtyard-fountain (64x64, 12f)
# ---------------------------------------------------------------------------
def anim_wz_courtyard_fountain(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_foam = hex_rgba("#dde2e8")
    c_pale = hex_rgba("#c4cad6")
    c_lt = hex_rgba("#92a8b8")
    c_mid = hex_rgba("#7088a0")
    c_slate = hex_rgba("#546a88")
    c_deep = hex_rgba("#3e5070")
    c_abyss = hex_rgba("#2c3858")
    c_gold_hi = hex_rgba("#ecd060")
    c_gold_dk = hex_rgba("#d4ac38")

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # Subtle finial glint (y=3, x=31..32)
        if f in (3, 4):
            px[31, 3] = c_foam
        elif f in (9, 10):
            px[32, 3] = c_gold_dk
            px[31, 3] = c_gold_hi

        # 1. Upper basin water shimmer (y=19..22, x=23..40)
        for y in range(19, 23):
            for x in range(23, 41):
                hx = rgb_hex(opx[x, y])
                if hx in ("#546a88", "#7088a0"):
                    dist = abs(x - 31.5)
                    w = math.sin(dist * 1.2 - 2 * math.pi * f / N)
                    if w > 0.65:
                        px[x, y] = c_lt
                    elif w > 0.0:
                        px[x, y] = c_mid
                    else:
                        px[x, y] = c_slate

        # 2. Center vertical waterfall spout (x=31..32, y=33..41)
        for y in range(33, 42):
            for x in (31, 32):
                hx = rgb_hex(opx[x, y])
                if hx in ("#dcd4c4", "#c4cad6", "#92a8b8", "#dde2e8", "#7088a0"):
                    ph = (y - f) % 4
                    if ph == 0:
                        px[x, y] = c_foam
                    elif ph == 1:
                        px[x, y] = c_pale
                    elif ph == 2:
                        px[x, y] = c_lt
                    else:
                        px[x, y] = c_mid

        # 3. Left & Right gargoyle arching streams + octagonal pool ripples (y=29..44)
        pool_cols = {
            "#2a2c4a", "#2c3858", "#3e5070", "#546a88",
            "#7088a0", "#92a8b8", "#c4cad6", "#dde2e8",
        }
        ramp = [c_abyss, c_deep, c_slate, c_mid, c_lt, c_pale, c_foam]
        idx_map = {
            "#2a2c4a": 0, "#2c3858": 0, "#3e5070": 1, "#546a88": 2,
            "#7088a0": 3, "#92a8b8": 4, "#c4cad6": 5, "#dde2e8": 6,
        }

        for y in range(29, 45):
            for x in range(11, 53):
                if 25 <= x <= 38 and y <= 38:
                    continue
                if x in (31, 32) and 33 <= y <= 41:
                    continue
                hx = rgb_hex(opx[x, y])
                if hx not in pool_cols:
                    continue

                # Left stream arc from (23,29) to (18,36) and Right from (40,29) to (45,36)
                on_left_arc = (29 <= y <= 36) and (17 <= x <= 23) and hx in ("#92a8b8", "#c4cad6", "#7088a0")
                on_right_arc = (29 <= y <= 36) and (40 <= x <= 46) and hx in ("#92a8b8", "#c4cad6", "#7088a0")

                if on_left_arc or on_right_arc:
                    ph = (y - f) % 4
                    px[x, y] = c_foam if ph == 0 else (c_pale if ph == 1 else (c_lt if ph == 2 else c_mid))
                else:
                    # Multi-source ripples from left splash (18,36.5), right splash (45,36.5), center (31.5,40)
                    dl = math.hypot(x - 18.0, (y - 36.5) * 1.4)
                    dr = math.hypot(x - 45.0, (y - 36.5) * 1.4)
                    dc = math.hypot(x - 31.5, (y - 40.0) * 1.4)
                    dmin = min(dl, dr, dc)
                    w_now = math.sin(dmin * 1.5 - 2 * math.pi * f / N)
                    w_0 = math.sin(dmin * 1.5)
                    delta = w_now - w_0
                    bi = idx_map[hx]
                    step = 1 if delta > 0.55 else (-1 if delta < -0.55 else 0)
                    ni = max(0, min(6 if dmin < 5.0 else 4, bi + step))
                    px[x, y] = ramp[ni]

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [04] sky_island__si-wind-turbine (32x80, 12f)
# ---------------------------------------------------------------------------
def anim_si_wind_turbine(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_white = hex_rgba("#fffaee")
    c_cream = hex_rgba("#f3ead5")
    c_beige = hex_rgba("#e2d6bd")
    c_tan = hex_rgba("#cbbba3")
    c_brown = hex_rgba("#ad9a88")
    c_hub_hi = hex_rgba("#7ddbe3")
    c_hub_dk = hex_rgba("#2b88ab")

    # Build clean background plate with the 3 blades removed
    bg = orig.copy()
    bpx = bg.load()
    # Remove top blade above nacelle (y=7..9, x=15..16)
    for y in range(7, 10):
        for x in (15, 16):
            bpx[x, y] = (0, 0, 0, 0)
    # Restore nacelle face under vertical blade (x=15..16, y=10..18)
    bpx[15, 10] = c_beige
    bpx[16, 10] = c_beige
    for y in range(11, 16):
        bpx[15, y] = c_white
        bpx[16, y] = c_white
    bpx[15, 16] = c_tan
    bpx[16, 16] = c_tan
    for y in (17, 18):
        bpx[15, y] = c_beige
        bpx[16, y] = c_beige
    # Remove lower-left and lower-right blades (y=22..29, outside tower x=13..18, y>=26)
    for y in range(21, 30):
        for x in range(0, W):
            if 14 <= x <= 17 and 19 <= y <= 22:
                continue  # keep cyan hub
            if 13 <= x <= 18 and y >= 26:
                continue  # keep tower shaft
            bpx[x, y] = (0, 0, 0, 0)

    # Hub center is (15.5, 20.5). 3-fold symmetry -> rotate 120 deg over 12 frames (10 deg/frame)!
    cx, cy = 15.5, 20.5
    base_angles = [-math.pi / 2.0, math.radians(30.0), math.radians(150.0)]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = bg.copy()
        px = fr.load()
        rot = math.radians(120.0 * f / N)

        for ba in base_angles:
            ang = ba + rot
            ux = math.cos(ang)
            uy = math.sin(ang)
            # Perpendicular normal for 2px blade thickness
            nx = -uy
            ny = ux
            # Blade runs from r=2.0 to r=14.2
            steps = 30
            for s in range(steps + 1):
                r = 2.0 + (12.2 * s) / steps
                bx = cx + ux * r
                by = cy + uy * r * 0.94  # slight 3/4 vertical foreshortening
                # Leading sunlit edge vs trailing shaded edge
                if s < 24:
                    x_lead = int(round(bx - nx * 0.45))
                    y_lead = int(round(by - ny * 0.45))
                    x_trail = int(round(bx + nx * 0.45))
                    y_trail = int(round(by + ny * 0.45))
                    # Top-left sun direction
                    lead_lit = (-nx - ny) >= 0
                    c_a = c_white if lead_lit else c_brown
                    c_b = c_brown if lead_lit else c_cream
                    set_px(px, W, H, x_lead, y_lead, c_a)
                    set_px(px, W, H, x_trail, y_trail, c_b)
                else:
                    set_px(px, W, H, int(round(bx)), int(round(by)), c_beige if s < 28 else c_brown)

        # Redraw cyan crystal hub (x=14..17, y=19..22) on top with rotating glint
        for y in range(19, 23):
            for x in range(14, 18):
                if opx[x, y][3] > 0 and rgb_hex(opx[x, y]) in ("#7ddbe3", "#2b88ab"):
                    px[x, y] = opx[x, y]
        # Rotating specular pixel on the 4-corner hub face
        glint_pts = [(14, 19), (15, 19), (16, 19), (16, 20), (16, 21), (15, 21), (14, 21), (14, 20)]
        gx, gy = glint_pts[f % len(glint_pts)]
        px[gx, gy] = c_white if f % 3 == 0 else c_hub_hi
        opp_x, opp_y = glint_pts[(f + 4) % len(glint_pts)]
        if px[opp_x, opp_y][3] > 0:
            px[opp_x, opp_y] = c_hub_dk

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [05] steampunk_city__sp-v2-in-steam-turbine-dynamo (64x48, 12f)
# ---------------------------------------------------------------------------
def anim_sp_steam_turbine_dynamo(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_gold_hi = hex_rgba("#ecd060")
    c_gold_mid = hex_rgba("#d4ac38")
    c_gold_dk = hex_rgba("#aa8024")
    c_cop_lt = hex_rgba("#f6cc7c")
    c_cop_hi = hex_rgba("#e8a448")
    c_cop_mid = hex_rgba("#d07a2c")
    c_cop_dk = hex_rgba("#a85420")
    c_steam_w = hex_rgba("#fcfaf4")
    c_steam_lt = hex_rgba("#cdd2d0")
    c_steam_cy = hex_rgba("#86b8c8")
    c_dial = hex_rgba("#faf3dc")
    c_red = hex_rgba("#b84434")
    c_red_dk = hex_rgba("#8e2a30")

    # Build clean interior of flywheel (center (33.0, 20.0)) without spokes
    wheel_cx, wheel_cy = 33.0, 20.0
    spoke_Zone = set()
    for y in range(12, 29):
        for x in range(29, 38):
            # Exclude central steel hub x=32..34, y=18..22 and lower frame y>=27
            if 32 <= x <= 34 and 18 <= y <= 22:
                continue
            hx = rgb_hex(opx[x, y])
            if hx == "#aa8024" or opx[x, y][3] == 0:
                if y < 27:
                    spoke_Zone.add((x, y))

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # 1. Rotate 4-spoke brass flywheel by 90 deg over 12 frames (4-fold symmetry!)
        for (sx, sy) in spoke_Zone:
            px[sx, sy] = (0, 0, 0, 0)

        phi0 = (math.pi / 2.0) * (f / N)
        for k in range(4):
            ang = phi0 + k * (math.pi / 2.0)
            x1 = wheel_cx + 4.3 * math.cos(ang)
            y1 = wheel_cy + 8.3 * math.sin(ang)
            # Draw spoke from hub edge to rim
            steps = 16
            for s in range(3, steps + 1):
                u = s / steps
                xi = int(round(wheel_cx + (x1 - wheel_cx) * u))
                yi = int(round(wheel_cy + (y1 - wheel_cy) * u))
                if (xi, yi) in spoke_Zone:
                    px[xi, yi] = c_gold_mid if (math.sin(ang) < -0.2 and s < 12) else c_gold_dk

        # Traveling specular sheen around outer brass flywheel rim
        for y in range(9, 30):
            for x in range(27, 40):
                hx = rgb_hex(opx[x, y])
                if hx in ("#ecd060", "#a85420"):
                    ang = math.atan2((y - wheel_cy) / 10.0, (x - wheel_cx) / 5.0)
                    glint = math.cos(ang - 2 * math.pi * f / N)
                    if glint > 0.75:
                        px[x, y] = c_cop_lt if hx == "#ecd060" else c_cop_hi

        # 2. Spin right copper dynamo coil drum (x=41..55, y=13..16 & y=20..28)
        # Winding columns are odd x: 41, 43, 45, 47, 49, 51, 53, 55 (even x are #d4ac38 separators)
        for y in range(20, 29):
            for idx_c, x in enumerate((41, 43, 45, 47, 49, 51, 53)):
                if idx_c == 0:
                    continue  # keep left highlight column x=41
                groove = ((y - 20) - idx_c + f) % 6
                if groove == 0:
                    px[x, y] = c_cop_dk
                elif groove == 3:
                    px[x, y] = c_cop_hi
                else:
                    px[x, y] = c_cop_mid
        for y in range(13, 17):
            for idx_c, x in enumerate((43, 45, 47, 49, 51, 53)):
                groove = ((y - 13) + idx_c - f) % 6
                px[x, y] = c_cop_mid if groove == 0 else (c_cop_lt if groove == 3 else c_cop_hi)

        # 3. Steam exhaust vent puffs rising from nozzle (x=47..50, y=7..10) into y=1..6
        # Valve glint inside nozzle (48, 8)
        px[48, 8] = c_steam_w if f % 2 == 0 else c_steam_cy
        px[49, 8] = c_steam_w if f % 2 == 1 else c_steam_cy
        # Rising cyclic steam puffs (clear around f=0/11 transition -> use 2 puffs over f=1..10)
        for puff_start in (1, 6):
            age = f - puff_start
            if 0 <= age <= 4:
                py = 6 - age
                px_c = 48 + (age % 2)
                if age == 0:
                    set_px(px, W, H, 48, 6, c_steam_w)
                    set_px(px, W, H, 49, 6, c_steam_cy)
                elif age == 1:
                    set_px(px, W, H, 47, 5, c_steam_cy)
                    set_px(px, W, H, 48, 5, c_steam_w)
                    set_px(px, W, H, 49, 5, c_steam_lt)
                elif age == 2:
                    set_px(px, W, H, 47, 4, c_steam_lt)
                    set_px(px, W, H, 49, 4, c_steam_cy)
                    set_px(px, W, H, 48, 3, c_steam_w)
                elif age == 3:
                    set_px(px, W, H, 46, 3, c_steam_cy)
                    set_px(px, W, H, 49, 2, c_steam_lt)
                elif age == 4:
                    set_px(px, W, H, px_c, py, c_steam_cy)

        # 4. Left pressure gauge needle quiver (dial x=16..18, y=21..23)
        if f in (2, 3, 4, 8, 9):
            px[16, 21] = c_dial
            px[17, 21] = c_dial
            px[18, 21] = c_dial
            px[17, 22] = c_red
            if f in (3, 9):
                px[17, 21] = c_red_dk  # needle straight up
            else:
                px[18, 22] = c_red_dk  # needle tilted right

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [06] steampunk_city__sp-v2-in-boiler-furnace-core (48x48, 12f)
# ---------------------------------------------------------------------------
def anim_sp_boiler_furnace(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_white = hex_rgba("#faf3dc")
    c_pale = hex_rgba("#f8eca0")
    c_yel = hex_rgba("#ecd060")
    c_amb = hex_rgba("#e8a448")
    c_org = hex_rgba("#d07a2c")
    c_redorg = hex_rgba("#d86a44")
    c_red = hex_rgba("#b84434")
    c_crimson = hex_rgba("#8e2a30")
    c_dark = hex_rgba("#1c1a2c")
    c_steam_lt = hex_rgba("#a8aeb0")
    c_steam_mid = hex_rgba("#848a92")
    c_brick_lt = hex_rgba("#893437")
    c_brick_mid = hex_rgba("#6b2c2b")

    fire_ramp = [c_dark, c_crimson, c_red, c_org, c_amb, c_yel, c_pale, c_white]

    # 5 vertical grate fire slots: x_cols and phases
    slots = [
        ([17], 0.0),
        ([19, 20], 0.9),
        ([22, 23], 2.1),
        ([25, 26], 3.4),
        ([28, 29], 4.6),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        t = 2 * math.pi * f / N

        # 1. Roaring furnace flames behind vertical iron grate bars (y=33..41)
        for s_idx, (x_list, ph) in enumerate(slots):
            # Smooth cyclic wave peaking differently per slot, zeroed delta at f=0
            w_now = 0.65 * math.sin(t + ph) + 0.35 * math.sin(2 * t - ph * 0.7)
            w_0 = 0.65 * math.sin(ph) + 0.35 * math.sin(-ph * 0.7)
            d_h = (w_now - w_0) * 1.9  # vertical flame tongue shift in pixels

            for x in x_list:
                for y in range(33, 42):
                    # Base heat increases downward from y=33 (top) to y=39 (core), slightly cooler at y=41
                    eff_y = y - d_h
                    if x == 17 or (x == 29 and y in (33, 34, 41)):
                        heat = (eff_y - 32.5) * 0.65
                    else:
                        heat = (eff_y - 32.2) * 0.92
                    if y >= 40:
                        heat -= (y - 39.5) * 0.8
                    idx = max(1, min(7, int(round(heat))))
                    px[x, y] = fire_ramp[idx]

        # Subtle warm ember pulse on surrounding furnace brick panels (f in 3..5, 9..10)
        if f in (3, 4, 5):
            for y in range(35, 40):
                if rgb_hex(opx[14, y]) == "#6b2c2b":
                    px[14, y] = c_brick_lt
                if rgb_hex(opx[33, y]) == "#6b2c2b":
                    px[33, y] = c_brick_lt

        # 2. Central brass pressure gauge needle oscillation (dial x=22..25, y=15..18)
        if f in (2, 3, 4, 5, 8, 9, 10):
            # Restore clean white dial face around needle tip
            px[24, 16] = c_white
            px[25, 16] = hex_rgba("#7a5420")
            if f in (3, 4, 9):
                # High pressure: needle points up-right / top
                px[23, 15] = c_red
                px[24, 15] = c_crimson
            else:
                # Mid-high: needle points lower-right
                px[24, 17] = c_red
                px[25, 17] = c_crimson

        # 3. Red valve handwheels subtle turn glint ((14,18) & (34,18))
        if f % 4 in (1, 2):
            px[13, 17] = c_redorg
            px[15, 19] = c_crimson
            px[33, 17] = c_redorg
            px[35, 19] = c_crimson

        # 4. Pressurized steam wisps venting from top pipe joints (f=2..6 and f=7..10)
        if 2 <= f <= 6:
            age = f - 2
            sx = 13 - (age // 2)
            sy = max(0, 4 - age)
            set_px(px, W, H, sx, sy, c_white if age <= 1 else (c_steam_lt if age == 2 else c_steam_mid))
            if age in (1, 2):
                set_px(px, W, H, sx - 1, sy + 1, c_steam_lt)
        if 6 <= f <= 10:
            age = f - 6
            sx = 33 + (age // 2)
            sy = max(0, 4 - age)
            set_px(px, W, H, sx, sy, c_white if age <= 1 else (c_steam_lt if age == 2 else c_steam_mid))
            if age in (1, 2):
                set_px(px, W, H, sx + 1, sy + 1, c_steam_lt)

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [07] wizarding_world__wz-ogv2-floating-candelabra-hearth (48x48, 12f)
# ---------------------------------------------------------------------------
def anim_wz_candelabra_hearth(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_bg_dk = hex_rgba("#1a1226")
    c_bg_soot = hex_rgba("#201e30")
    c_floo_dk = hex_rgba("#20706c")
    c_floo_mid = hex_rgba("#3c9858")
    c_floo_cy = hex_rgba("#3c9888")
    c_floo_lt = hex_rgba("#6cbca0")
    c_floo_hi = hex_rgba("#a0dca0")
    c_gold_hi = hex_rgba("#f8eca0")
    c_gold_amb = hex_rgba("#e8a448")
    c_gold_mid = hex_rgba("#ecd060")
    c_wax = hex_rgba("#e4d6a8")

    floo_ramp = [c_bg_dk, c_bg_soot, c_floo_dk, c_floo_mid, c_floo_cy, c_floo_lt, c_floo_hi]

    # Measure original flame top height per column x=17..30 in y=26..34
    col_base_top = {}
    for x in range(17, 31):
        top_y = 35
        for y in range(26, 35):
            if rgb_hex(opx[x, y]) in ("#20706c", "#3c9858", "#6cbca0", "#a0dca0"):
                top_y = y
                break
        col_base_top[x] = top_y

    # 6 candelabra candle tip columns: (x, flame_top_y_in_orig)
    candles = [(3, 25), (6, 24), (9, 25), (38, 25), (41, 24), (44, 25)]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        t = 2 * math.pi * f / N

        # 1. Magical Floo emerald fire tongues (x=17..30, y=26..35)
        for x in range(17, 31):
            ph = (x - 17) * 0.75
            sway = 0.85 * math.sin(t + ph) + 0.55 * math.sin(2 * t - ph * 1.1)
            sway0 = 0.85 * math.sin(ph) + 0.55 * math.sin(-ph * 1.1)
            top_y = col_base_top[x] - (sway - sway0) * 1.45
            top_y = max(26.2, min(34.5, top_y))

            for y in range(26, 35):
                # Keep outer stone arch corners untouched
                if y == 26 and (x <= 17 or x >= 30):
                    continue
                depth = y - top_y
                if depth < -0.6:
                    px[x, y] = c_bg_soot if (x + y + f) % 5 == 0 else c_bg_dk
                elif depth < 0.5:
                    px[x, y] = c_floo_dk
                elif depth < 1.8:
                    px[x, y] = c_floo_mid
                elif depth < 3.4:
                    px[x, y] = c_floo_cy if (x + f) % 3 == 0 else c_floo_lt
                else:
                    px[x, y] = c_floo_hi if (depth > 4.6 and (x + f) % 2 == 0) else c_floo_lt

        # Rising emerald Floo sparks inside dark hearth (f=2..5 and f=7..10)
        if 2 <= f <= 5:
            sy = 29 - (f - 2)
            sx = 22 + ((f - 2) % 2)
            px[sx, sy] = c_floo_hi if f <= 3 else c_floo_dk
        if 7 <= f <= 10:
            sy = 29 - (f - 7)
            sx = 26 - ((f - 7) % 2)
            px[sx, sy] = c_floo_lt if f <= 8 else c_floo_dk

        # 2. Glowing golden coals/logs behind iron grate (y=35, 36, 38, 41)
        for x in range(19, 29):
            if rgb_hex(opx[x, 35]) == "#e8a448":
                px[x, 35] = c_gold_hi if (x + f) % 3 == 0 else c_gold_amb
            for gy in (36, 38):
                if rgb_hex(opx[x, gy]) == "#f8eca0":
                    px[x, gy] = c_gold_amb if (x + gy + f) % 4 == 0 else c_gold_hi
        for x in range(18, 30):
            hx41 = rgb_hex(opx[x, 41])
            if hx41 in ("#e8a448", "#6cbca0"):
                px[x, 41] = c_floo_lt if (x + f) % 2 == 1 else c_gold_amb

        # 3. 6 Candelabra candle flames gentle dance
        for c_idx, (cx, cy_top) in enumerate(candles):
            c_ph = (f + c_idx * 2) % 6
            # Only outer 4 candles stand against transparent background; x=6 and x=41 sit on stone edge
            on_stone = cx in (6, 41)
            if c_ph == 1 and not on_stone:
                # Stretch 1px higher
                set_px(px, W, H, cx, cy_top - 1, c_gold_amb)
                px[cx, cy_top] = c_gold_hi
            elif c_ph == 2:
                px[cx, cy_top] = c_gold_hi
                px[cx, cy_top + 1] = c_gold_hi
            elif c_ph == 4:
                px[cx, cy_top] = c_gold_mid
                px[cx, cy_top + 1] = c_wax if cy_top == 25 else c_gold_hi

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [08] sky_island__si-lighthouse (48x128, 12f)
# ---------------------------------------------------------------------------
def anim_si_lighthouse(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_core = hex_rgba("#fff2b0")
    c_pale = hex_rgba("#f8e7a0")
    c_bright = hex_rgba("#ffd664")
    c_amber = hex_rgba("#eeaa30")
    c_gold_sh = hex_rgba("#cba23d")
    c_bronze = hex_rgba("#a87c2a")
    c_win_hi = hex_rgba("#c4f5f2")
    c_win_mid = hex_rgba("#7ddbe3")

    # Lantern glass interior pixels (excluding vertical mullions x=15,18,24,29,32 & roof overhang)
    glass_pixels = []
    for y in range(29, 45):
        for x in range(16, 32):
            if x in (18, 24, 29):
                continue
            hx = rgb_hex(opx[x, y])
            if hx in ("#eeaa30", "#ffd664", "#fff2b0"):
                glass_pixels.append((x, y))

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # 360-degree Fresnel lens rotation: theta=0 faces front (cx=24.0, cy=35.0)
        theta = 2 * math.pi * f / N
        lens_x = 24.0 + 7.2 * math.sin(theta)
        lens_y = 35.0
        cos_th = math.cos(theta)  # +1 front, 0 side, -1 back

        for (x, y) in glass_pixels:
            dist = math.hypot((x - lens_x) * 0.95, (y - lens_y) * 0.85)
            if cos_th >= -0.15:
                # Lens on front/side half: bright hotspot tracks lens_x
                boost = 0.55 + 0.45 * max(0.0, cos_th)
                eff_r = dist / max(0.55, boost)
                if eff_r < 2.8:
                    px[x, y] = c_core
                elif eff_r < 5.4:
                    px[x, y] = c_bright
                elif eff_r < 9.0:
                    px[x, y] = c_amber
                else:
                    px[x, y] = c_gold_sh
            else:
                # Lens sweeping behind back half of lantern: warm dimmed glass reflection
                back_glow = math.hypot((x - (48.0 - lens_x)) * 0.9, (y - lens_y) * 0.85)
                if back_glow < 3.8:
                    px[x, y] = c_amber
                elif back_glow < 7.5:
                    px[x, y] = c_gold_sh
                else:
                    px[x, y] = c_bronze

        # Crisp sweeping searchlight cone when lens points Right (f=2,3,4) or Left (f=8,9,10)
        if f in (2, 3, 4):
            reach = 13 if f == 3 else 8
            for dx in range(1, reach + 1):
                bx = 32 + dx
                half_h = 1 + dx // 4
                for by in range(35 - half_h, 36 + half_h):
                    if 0 <= bx < W and 29 <= by <= 41 and opx[bx, by][3] == 0:
                        if dx <= 3 and abs(by - 35) <= 1:
                            px[bx, by] = c_core if f == 3 else c_bright
                        elif dx <= 7 and (bx + by + f) % 2 == 0:
                            px[bx, by] = c_bright
                        elif (bx + by) % 2 == 0:
                            px[bx, by] = c_amber
        elif f in (8, 9, 10):
            reach = 13 if f == 9 else 8
            for dx in range(1, reach + 1):
                bx = 15 - dx
                half_h = 1 + dx // 4
                for by in range(35 - half_h, 36 + half_h):
                    if 0 <= bx < W and 29 <= by <= 41 and opx[bx, by][3] == 0:
                        if dx <= 3 and abs(by - 35) <= 1:
                            px[bx, by] = c_core if f == 9 else c_bright
                        elif dx <= 7 and (bx + by + f) % 2 == 0:
                            px[bx, by] = c_bright
                        elif (bx + by) % 2 == 0:
                            px[bx, by] = c_amber

        # Lightning finial tip glint (24, 2) + cozy tower window shimmer (y=84..89)
        if f in (1, 2, 11):
            px[24, 1] = c_core
            px[24, 2] = c_core
        elif f in (5, 6, 7):
            px[24, 2] = c_amber

        if f in (4, 5, 6):
            px[22, 85] = c_win_hi
            px[25, 88] = c_win_hi
        elif f in (9, 10):
            px[21, 84] = c_win_mid

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [09] steampunk_city__sp-alarm (16x32, 8f)
# ---------------------------------------------------------------------------
def anim_sp_alarm(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_hi = hex_rgba("#fdeca6")
    c_pale = hex_rgba("#e8d393")
    c_red_lt = hex_rgba("#b24037")
    c_red_mid = hex_rgba("#814534")
    c_red_dk = hex_rgba("#662c1c")
    c_red_out = hex_rgba("#4e1606")
    c_brass_hi = hex_rgba("#eeae31")
    c_brass_mid = hex_rgba("#b1792b")

    # Dome interior coordinates: y=2..4, x=6..9
    dome_coords = [(x, y) for y in range(2, 5) for x in range(6, 10)]

    # Bell body rows y=14..18 (swinging skirt pivoted under y=12..13)
    bell_rows = {}
    for y in range(14, 19):
        bell_rows[y] = [opx[x, y] for x in range(W)]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # 1. Rotating emergency red beacon dome (x=6..9, y=2..4)
        ang = 2 * math.pi * f / N
        spot_x = 7.5 + 1.6 * math.sin(ang)
        spot_y = 2.8 - 0.5 * math.cos(ang)
        front = math.cos(ang)

        for (x, y) in dome_coords:
            d = math.hypot(x - spot_x, y - spot_y)
            if front >= -0.2:
                if d < 1.0:
                    px[x, y] = c_hi
                elif d < 1.8:
                    px[x, y] = c_pale if front > 0.2 else c_red_lt
                elif d < 2.7:
                    px[x, y] = c_red_lt
                else:
                    px[x, y] = c_red_mid
            else:
                # Sweeping behind back of glass dome
                px[x, y] = c_red_mid if d < 1.8 else c_red_dk

        # Red flash glint on top dome rim when facing front/sides
        if f in (1, 7):
            px[7, 1] = c_red_lt
            px[8, 1] = c_red_lt
        else:
            px[7, 1] = c_red_out
            px[8, 1] = c_red_out

        # 2. Ringing brass alarm bell rapid vibration (y=14..18) + clapper/sound glints
        swing = -1 if f in (1, 5) else (1 if f in (3, 7) else 0)
        if swing != 0:
            for y in range(15, 19):
                for x in range(W):
                    px[x, y] = (0, 0, 0, 0)
                for x in range(W):
                    val = bell_rows[y][x]
                    if val[3] > 0:
                        set_px(px, W, H, x + swing, y, val)
            # Acoustic glint pixel beside bell rim
            if swing == -1:
                set_px(px, W, H, 1, 15, c_hi if f == 1 else c_brass_hi)
            else:
                set_px(px, W, H, 14, 15, c_hi if f == 3 else c_brass_hi)
        else:
            # Even frames f=2,4,6: brass specular highlight pulse on bell + lower indicator dot (8,25)
            px[6, 15] = c_hi if f in (2, 6) else c_pale
            px[8, 25] = c_hi if f in (2, 6) else c_brass_mid

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [10] steampunk_city__sp-rail-signal (16x48, 8f)
# ---------------------------------------------------------------------------
def anim_sp_rail_signal(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_hi = hex_rgba("#fdeca6")
    c_pale = hex_rgba("#e8d393")
    c_gold = hex_rgba("#d0a75c")
    c_red_lt = hex_rgba("#b24037")
    c_red_dk = hex_rgba("#830d0d")
    c_amb_dk = hex_rgba("#5c2b08")
    c_grn_lt = hex_rgba("#3c6a43")
    c_grn_dk = hex_rgba("#14431e")
    c_white_arm = hex_rgba("#b0a59e")

    # Base plate with left semaphore flag (x=0..6, y=18..20) removed so we can tilt it cleanly
    bg = orig.copy()
    bpx = bg.load()
    for y in range(18, 21):
        for x in range(0, 7):
            if x == 6:
                bpx[x, y] = opx[6, 17]  # mast left edge (#5c6775)
            else:
                bpx[x, y] = (0, 0, 0, 0)

    # Counterweight block x=10..14, y=35..38
    cw_pixels = {}
    for y in range(35, 39):
        for x in range(10, 15):
            if opx[x, y][3] > 0:
                cw_pixels[(x, y)] = opx[x, y]

    frames = [orig.copy()]
    # Aspect curve over 8f:
    # f=0: Red ON, Green OFF, arm horizontal (0 tilt)
    # f=1: Red dimming, arm rising (+1)
    # f=2: Transition, Green waking, arm raised (+2)
    # f=3,4,5: Green CLEAR ON, Red dark, arm raised (+3)
    # f=6: Green dimming, arm lowering (+2)
    # f=7: Red warming, arm lowering (+1) -> f=0 Red ON!
    arm_lift = [0, 1, 2, 3, 3, 3, 2, 1]

    for f in range(1, N):
        fr = bg.copy()
        px = fr.load()

        # 1. Upper Red Lamp (x=6..9, y=6..9) & Lower Green Lamp (x=6..9, y=11..14)
        # Keep corner housing pixels intact: (6,6),(9,6),(6,9),(9,9) are #19222e
        red_lens = [(7, 6), (8, 6), (6, 7), (7, 7), (8, 7), (9, 7), (6, 8), (7, 8), (8, 8), (9, 8), (7, 9), (8, 9)]
        grn_lens = [(7, 11), (8, 11), (6, 12), (7, 12), (8, 12), (9, 12), (6, 13), (7, 13), (8, 13), (9, 13), (7, 14), (8, 14)]

        if f == 1:
            for (lx, ly) in red_lens:
                px[lx, ly] = c_pale if (lx, ly) in ((7, 7), (8, 7)) else (c_red_lt if ly <= 7 else c_red_dk)
        elif f == 2:
            # Red fading out, Green igniting
            for (lx, ly) in red_lens:
                px[lx, ly] = c_red_lt if (lx, ly) == (7, 7) else (c_red_dk if ly <= 7 else c_amb_dk)
            for (lx, ly) in grn_lens:
                px[lx, ly] = c_pale if (lx, ly) == (7, 12) else (c_grn_lt if ly <= 12 else c_grn_dk)
        elif f in (3, 4, 5):
            # Red unlit, Green CLEAR brightly lit with subtle shimmer across f=3,4,5!
            for (lx, ly) in red_lens:
                px[lx, ly] = c_red_dk if (lx + ly + f) % 3 == 0 else c_amb_dk
            for (lx, ly) in grn_lens:
                if f == 3 and (lx, ly) in ((7, 12), (8, 12), (7, 13)):
                    px[lx, ly] = c_hi
                elif f == 4 and (lx, ly) in ((7, 12), (8, 12), (7, 13), (8, 13)):
                    px[lx, ly] = c_hi
                elif f == 5 and (lx, ly) in ((7, 12), (7, 13)):
                    px[lx, ly] = c_hi
                elif f == 5 and (lx, ly) == (8, 12):
                    px[lx, ly] = c_pale
                else:
                    px[lx, ly] = c_grn_lt
        elif f == 6:
            # Green cooling, Red filament warming
            for (lx, ly) in red_lens:
                px[lx, ly] = c_gold if (lx, ly) == (7, 7) else c_red_dk
            for (lx, ly) in grn_lens:
                px[lx, ly] = c_grn_lt if ly <= 12 else c_grn_dk
        elif f == 7:
            # Red waking back to full
            for (lx, ly) in red_lens:
                px[lx, ly] = c_hi if (lx, ly) == (7, 7) else (c_red_lt if ly <= 8 else c_red_dk)
            for (lx, ly) in grn_lens:
                px[lx, ly] = c_grn_lt if (lx + ly) <= 19 else c_grn_dk

        # 2. Semaphore left blade (x=0..6) tilting upward by arm_lift[f]
        lift = arm_lift[f]
        for x in range(0, 7):
            dist_from_pivot = 7 - x  # 1..7
            dy_up = int(round((dist_from_pivot / 7.0) * lift))
            is_stripe = x in (2, 3)
            top_col = c_white_arm if is_stripe else c_red_lt
            mid_col = c_white_arm if is_stripe else c_red_lt
            bot_col = hex_rgba("#716760") if is_stripe else c_red_dk
            set_px(px, W, H, x, 18 - dy_up, top_col)
            set_px(px, W, H, x, 19 - dy_up, mid_col)
            set_px(px, W, H, x, 20 - dy_up, bot_col)

        # 3. Lower brass counterweight shifts down 1px when arm lifts high (f in 3,4,5)
        if lift >= 3:
            for (cx_w, cy_w) in cw_pixels:
                if cy_w == 35:
                    px[cx_w, cy_w] = (0, 0, 0, 0)
            for (cx_w, cy_w), val in cw_pixels.items():
                set_px(px, W, H, cx_w, cy_w + 1, val)

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [11] steampunk_city__sp-v2-in-departure-flap-board (48x32, 8f)
# ---------------------------------------------------------------------------
def anim_sp_departure_flap_board(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_bg = hex_rgba("#1c1a2c")
    c_flap_hinge = hex_rgba("#2a2838")
    c_flap_edge = hex_rgba("#484a58")
    c_cream_hi = hex_rgba("#faf3dc")
    c_cream = hex_rgba("#f2e8c4")
    c_time_yel = hex_rgba("#f8eca0")
    c_brass_mid = hex_rgba("#d4ac38")
    c_brass_dk = hex_rgba("#aa8024")
    c_grn = hex_rgba("#68bc74")
    c_amb = hex_rgba("#e8a448")
    c_coral = hex_rgba("#d86a44")
    c_red = hex_rgba("#b84434")
    c_red_dk = hex_rgba("#8e2a30")

    # Station clock dial (x=23..25, y=4..6), center (24,5)
    # Perimeter 8 positions starting at (25,4) so f=0 matches origPng!
    clock_ring = [(25, 4), (25, 5), (25, 6), (24, 6), (23, 6), (23, 5), (23, 4), (24, 4)]

    # Split-flap cell columns: 7 destination cells + 2 time cells
    cell_cols = [(8, 9), (11, 12), (14, 15), (17, 18), (20, 21), (23, 24), (26, 27), (30, 31), (33, 34)]
    row_ys = [11, 14, 17, 20]  # each flap is y (glyph) and y+1 (lower dark half)

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # 1. Tick central brass station clock hand smoothly 360 deg over 8 frames
        for cy in range(4, 7):
            for cx in range(23, 26):
                px[cx, cy] = c_cream_hi
        px[24, 5] = c_red
        hx_pos, hy_pos = clock_ring[f % 8]
        px[hx_pos, hy_pos] = c_red_dk

        # 2. Cascading Solari split-flap wave across departure rows 0 (y=11) and 2 (y=17)
        # Wave sweeps left-to-right across f=1..6 and finishes settling cleanly on f=7
        for r_idx, ry in enumerate((11, 17)):
            for c_idx, (x0, x1) in enumerate(cell_cols):
                is_time = c_idx >= 7
                base_col = c_time_yel if is_time else c_cream
                trigger_f = 1 + (c_idx + r_idx) // 2  # 1..6
                dt = f - trigger_f
                if dt == 0:
                    # Flap folding halfway down: top dark hinge, bottom brass/edge fold
                    px[x0, ry] = c_flap_edge
                    px[x1, ry] = c_flap_hinge
                    px[x0, ry + 1] = c_brass_mid
                    px[x1, ry + 1] = c_brass_dk
                elif dt == 1:
                    # Freshly snapped bright flap!
                    px[x0, ry] = c_cream_hi
                    px[x1, ry] = c_cream_hi
                    px[x0, ry + 1] = c_flap_edge
                    px[x1, ry + 1] = c_bg
                elif dt == 2 and f < 7:
                    # Slight shimmer before resting
                    px[x0, ry] = c_cream_hi
                    px[x1, ry] = base_col

        # Also subtle time-digit flip on Row 1 (y=14) at f=3,4 and Row 3 (y=20) at f=5,6
        if f in (3, 4):
            px[33, 14] = c_flap_edge if f == 3 else c_cream_hi
            px[34, 14] = c_flap_hinge if f == 3 else c_cream_hi
            px[33, 15] = c_brass_mid if f == 3 else c_bg
        if f in (5, 6):
            px[33, 20] = c_flap_edge if f == 5 else c_cream_hi
            px[34, 20] = c_flap_hinge if f == 5 else c_cream_hi
            px[33, 21] = c_brass_mid if f == 5 else c_bg

        # 3. Rightmost status badges (x=37..39): urgent boarding pulse on Row 3 (y=20..21) & Row 2 (y=17..18)
        if f in (2, 3, 6):
            for sx in range(37, 40):
                px[sx, 20] = c_red if f == 3 else c_time_yel
                px[sx, 21] = c_red_dk if f == 3 else c_coral
        if f in (4, 5):
            for sx in range(37, 40):
                px[sx, 17] = c_time_yel if f == 4 else c_amb
                px[sx, 11] = c_cream_hi if (f == 5 and sx == 38) else c_grn

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [12] steampunk_city__sp-v4-rail-semaphore (32x48, 8f)
# ---------------------------------------------------------------------------
def anim_sp_v4_rail_semaphore(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_outline = hex_rgba("#181a21")
    c_hub_dk = hex_rgba("#1f222b")
    c_pin = hex_rgba("#fee07a")
    c_red_hi = hex_rgba("#f26881")
    c_red_dk = hex_rgba("#b73350")
    c_wht_hi = hex_rgba("#f4f0e8")
    c_wht_sh = hex_rgba("#d6d2cd")
    c_cy_hi = hex_rgba("#a6f3ff")
    c_cy_mid = hex_rgba("#84eaff")
    c_yel_hi = hex_rgba("#fff6bd")
    c_yel_mid = hex_rgba("#ffec9c")
    c_yel_dk = hex_rgba("#f6cd5f")
    c_lamp_y = hex_rgba("#fff5be")

    # Reconstruct clean static mast + ladder + lanterns without the two semaphore wings
    bg = orig.copy()
    bpx = bg.load()
    # Erase right wing (x=18..27, y=7..16) and left wing (x=4..10, y=15..23)
    for y in range(7, 17):
        for x in range(18, 28):
            bpx[x, y] = (0, 0, 0, 0)
    for y in range(15, 24):
        for x in range(4, 11):
            bpx[x, y] = (0, 0, 0, 0)
    # Restore mast columns x=13..17 at y=11..16 using clean mast row y=9 (45674) and ladder x=11 (3)
    mast_template = [opx[x, 9] for x in range(11, 18)]
    for y in range(11, 16):
        for idx_m, x in enumerate(range(11, 18)):
            bpx[x, y] = mast_template[idx_m]

    # Pivot hub center is (15.0, 16.0). In origPng, blade is tilted at -28 deg (up-right / down-left).
    # Rotate smoothly toward horizontal (0 deg) for STOP aspect on f=3..5, then back to -28 deg!
    angles_deg = [-28.0, -17.0, -6.0, 0.0, 2.0, -2.5, -12.0, -22.0]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = bg.copy()
        px = fr.load()

        ang = math.radians(angles_deg[f])
        ux = math.cos(ang)
        uy = math.sin(ang)
        nx = -uy
        ny = ux
        cx, cy = 15.0, 16.0

        # Draw semaphore blade from s = -12.0 (left red wing) to s = +13.0 (right white+red wing)
        # Skip central hub s in (-2.2 .. +2.2) so hub & lanterns stay crisp on top
        for si in range(-26, 29):
            s = si * 0.5
            if abs(s) < 2.0:
                continue
            for wi in (-4, -3, -2, -1, 0, 1, 2, 3, 4):
                w_off = wi * 0.5
                xi = int(round(cx + ux * s + nx * w_off))
                yi = int(round(cy + uy * s + ny * w_off))
                if not (0 <= xi < W and 0 <= yi < H):
                    continue
                # Keep cyan lantern (x=18..21, y=17..20) and left yellow box (x=12..15, y=19..22) in front
                if (18 <= xi <= 21 and 17 <= yi <= 20) or (12 <= xi <= 16 and 18 <= yi <= 22):
                    continue

                is_border = abs(w_off) >= 1.8 or s <= -11.5 or s >= 12.5
                if is_border:
                    px[xi, yi] = c_outline
                else:
                    # Right wing white stripe for 3.5 <= s <= 8.0, red elsewhere
                    if 3.5 <= s <= 8.0:
                        px[xi, yi] = c_wht_hi if w_off < 0 else c_wht_sh
                    else:
                        px[xi, yi] = c_red_hi if w_off < 0 else c_red_dk

        # Redraw central hub disk around (15, 16)
        for hy in range(14, 19):
            for hx in range(13, 18):
                if math.hypot(hx - 15.0, hy - 16.0) <= 2.2:
                    px[hx, hy] = c_hub_dk
        px[15, 16] = c_pin

        # Lantern & top beacon signal aspect sync
        if f in (3, 4, 5):
            # Horizontal STOP: top golden beacon flares bright, cyan dims slightly, left lamp brightens
            px[15, 1] = c_yel_hi
            px[14, 2] = c_yel_hi
            px[16, 2] = c_yel_hi
            px[19, 18] = c_cy_mid
            px[13, 19] = c_yel_hi
            px[14, 20] = c_yel_hi
        elif f in (1, 2, 6, 7):
            px[15, 2] = c_yel_mid if f in (2, 6) else c_yel_hi
            px[19, 18] = c_yel_hi if f == 7 else c_cy_hi
            if f in (2, 6):
                px[14, 5] = c_yel_mid
                px[16, 5] = c_yel_dk

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [13] sky_island__si-crystal-pylon (16x32, 8f)
# ---------------------------------------------------------------------------
def anim_si_crystal_pylon(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_ice_hi = hex_rgba("#c4f5f2")
    c_cy_lt = hex_rgba("#7ddbe3")
    c_cy_mid = hex_rgba("#2b88ab")
    c_cy_dk = hex_rgba("#1f5f86")
    c_spark_hi = hex_rgba("#fff2b0")
    c_spark_gd = hex_rgba("#ffd664")

    # Separate crystal body (y=2..18, excluding the 4 #fff2b0 sparkles)
    crystal_body = {}
    sparkles_orig = [(12, 3), (2, 6), (14, 9), (3, 15)]
    for y in range(2, 19):
        for x in range(0, W):
            val = opx[x, y]
            if val[3] > 0 and (x, y) not in sparkles_orig:
                crystal_body[(x, y)] = val

    # Smooth 8f sine levitation: [-1, -2, -1, 0, +1, +1, 0] around f=0 (0)
    bob_dy = [0, -1, -2, -1, 0, 1, 1, 0]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # Clear upper sky area y=0..20
        for y in range(0, 21):
            for x in range(W):
                px[x, y] = (0, 0, 0, 0)

        dy = bob_dy[f]
        sheen_diag = (f * 3) % 18 + 6
        for (x, y), val in crystal_body.items():
            hx = rgb_hex(val)
            ncol = val
            # Diagonal light sheen sweeping across crystal facets
            d_val = x + y
            if abs(d_val - sheen_diag) <= 1:
                if hx == "#7ddbe3":
                    ncol = c_ice_hi
                elif hx == "#2b88ab":
                    ncol = c_cy_lt
                elif hx == "#c4f5f2" and d_val == sheen_diag:
                    ncol = c_spark_hi
            elif hx == "#c4f5f2" and f in (4, 5) and x == 4:
                ncol = c_cy_lt
            set_px(px, W, H, x, y + dy, ncol)

        # Animate 4 golden energy motes drifting & twinkling asynchronously
        mote_offsets = [
            (0, -((f + 0) % 4) // 2, (f + 0) % 4),
            (0, -((f + 2) % 4) // 2, (f + 2) % 4),
            (0, -((f + 1) % 4) // 2, (f + 1) % 4),
            (0, -((f + 3) % 4) // 2, (f + 3) % 4),
        ]
        for (sx, sy), (mdx, mdy, mph) in zip(sparkles_orig, mote_offsets):
            if mph == 2:
                set_px(px, W, H, sx + mdx, sy + mdy, c_spark_gd)
            elif mph == 1:
                set_px(px, W, H, sx + mdx, sy + mdy, c_spark_hi)
                # Tiny cross-twinkle on peak frame if space is empty
                if sy + mdy - 1 >= 0 and px[sx, sy + mdy - 1][3] == 0:
                    set_px(px, W, H, sx, sy + mdy - 1, c_ice_hi)
            else:
                set_px(px, W, H, sx + mdx, sy + mdy, c_spark_hi)

        # Pedestal golden rune bar (x=5..10, y=23..24) resonates when crystal dips closest (f=5,6)
        if f in (5, 6):
            for rx in range(6, 10):
                px[rx, 23] = c_spark_hi
        elif f in (2, 3):
            px[7, 23] = c_spark_hi
            px[8, 23] = c_spark_hi

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [14] sky_island__si-ogv2-aether-waystone (48x48, 12f)
# ---------------------------------------------------------------------------
def anim_si_aether_waystone(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_white = hex_rgba("#fcfaf4")
    c_ice = hex_rgba("#c4e0e4")
    c_mint = hex_rgba("#a4dcc0")
    c_teal = hex_rgba("#6cbca0")
    c_dk_teal = hex_rgba("#3c9888")
    c_sky = hex_rgba("#86b8c8")
    c_gold_hi = hex_rgba("#f8eca0")
    c_gold_mid = hex_rgba("#ecd060")

    # Partition upper sky objects (y=0..27):
    # 1) Star sparkle: x=14..16, y=7..9
    # 2) Left runestone: x=5..10, y=14..21
    # 3) Upper-right runestone: x=37..42, y=9..16
    # 4) Lower-right runestone: x=36..41, y=20..27
    # 5) Central giant crystal: x=14..32, y=3..27 (excluding star sparkle & bottom motes y=27)
    star_px = {}
    stone_L, stone_UR, stone_LR, center_crys = {}, {}, {}, {}

    for y in range(0, 28):
        for x in range(W):
            val = opx[x, y]
            if val[3] == 0:
                continue
            if 14 <= x <= 16 and 7 <= y <= 9:
                star_px[(x, y)] = val
            elif 5 <= x <= 10 and 14 <= y <= 21:
                stone_L[(x, y)] = val
            elif 37 <= x <= 42 and 9 <= y <= 16:
                stone_UR[(x, y)] = val
            elif 36 <= x <= 41 and 20 <= y <= 27:
                stone_LR[(x, y)] = val
            elif y == 27 and x in (24, 27):
                continue  # aether motes above pedestal
            else:
                center_crys[(x, y)] = val

    # Smooth 12f bob curves (all 0 at f=0, smooth wrap f=11->f=0)
    bob_center = [0, 0, -1, -1, -2, -2, -1, 0, 1, 1, 0, 0]
    bob_L = [0, 1, 1, 1, 0, -1, -1, -1, -1, 0, 0, 0]
    bob_UR = [0, -1, -1, -1, 0, 1, 1, 1, 1, 0, 0, 0]
    bob_LR = [0, 0, 1, 1, 1, 0, 0, -1, -1, -1, 0, 0]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        t = 2 * math.pi * f / N

        # Clear sky zone y=0..27
        for y in range(0, 28):
            for x in range(W):
                px[x, y] = (0, 0, 0, 0)

        # Draw 3 orbiting runestones with glowing inner turquoise rune pulse
        for stone_dict, dy_arr, ph_off in (
            (stone_L, bob_L, 0.0),
            (stone_UR, bob_UR, 2.1),
            (stone_LR, bob_LR, 4.2),
        ):
            dy = dy_arr[f]
            glow = math.sin(t + ph_off)
            for (x, y), val in stone_dict.items():
                hx = rgb_hex(val)
                ncol = val
                if hx in ("#c4e0e4", "#6cbca0") and glow > 0.35:
                    ncol = c_white if hx == "#c4e0e4" else c_mint
                elif hx == "#ecd060" and glow > 0.5:
                    ncol = c_gold_hi
                set_px(px, W, H, x, y + dy, ncol)

        # Draw central floating crystal + breathing radiant core
        cdy = bob_center[f]
        core_pulse = math.sin(t)
        for (x, y), val in center_crys.items():
            hx = rgb_hex(val)
            ncol = val
            if hx == "#c4e0e4" and core_pulse > 0.45 and 11 <= y <= 18:
                ncol = c_white
            elif hx == "#a4dcc0" and core_pulse > 0.55 and 10 <= y <= 19:
                ncol = c_ice
            elif hx == "#6cbca0" and core_pulse < -0.55:
                ncol = c_dk_teal
            set_px(px, W, H, x, y + cdy, ncol)

        # Star sparkle (15, 8) pulsing & twinkling
        if f in (2, 3, 8, 9):
            set_px(px, W, H, 15, 8 + cdy, c_white)
            for dx, dy_s in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                set_px(px, W, H, 15 + dx, 8 + cdy + dy_s, c_white if f in (3, 9) else c_ice)
        elif f in (5, 11):
            set_px(px, W, H, 15, 8 + cdy, c_ice)
        else:
            for (sx, sy), val in star_px.items():
                set_px(px, W, H, sx, sy + cdy, val)

        # Rising aether motes between pedestal (y=28) and crystal bottom
        mote1_y = 27 - (f % 4) // 2
        mote2_y = 27 - ((f + 2) % 4) // 2
        if px[24, mote1_y][3] == 0:
            px[24, mote1_y] = c_white if f % 3 == 0 else c_mint
        if px[27, mote2_y][3] == 0:
            px[27, mote2_y] = c_ice if f % 2 == 0 else c_sky

        # Altar glowing energy strip (y=30, x=15..32) & vertical rune slots (y=34..35, x=16,19,25,29)
        for x in range(15, 33):
            hx30 = rgb_hex(opx[x, 30])
            if hx30 in ("#6cbca0", "#c4e0e4", "#fcfaf4"):
                d_c = abs(x - 23.5)
                w30 = math.cos(d_c * 0.45 - t)
                px[x, 30] = c_white if w30 > 0.45 else (c_ice if w30 > -0.2 else c_teal)
        for slot_i, sx in enumerate((16, 19, 25, 29)):
            if (f + slot_i * 3) % 6 < 3:
                px[sx, 34] = c_ice
                px[sx, 35] = c_white
        # Lower emblem gem (23..24, 41)
        if f in (3, 4, 5, 9, 10):
            px[23, 41] = c_white
            px[24, 41] = c_mint

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [15] sky_island__si-ogv2-sunstone-astrolabe (48x48, 12f)
# ---------------------------------------------------------------------------
def anim_si_sunstone_astrolabe(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_white = hex_rgba("#fcfaf4")
    c_ice = hex_rgba("#c4e0e4")
    c_sky = hex_rgba("#86b8c8")
    c_cyan = hex_rgba("#5490a8")
    c_deep = hex_rgba("#144a50")
    c_gold_hi = hex_rgba("#f8eca0")
    c_gold_mid = hex_rgba("#ecd060")
    c_gold_sh = hex_rgba("#d4ac38")
    c_cop_hi = hex_rgba("#e8a448")
    c_cop_mid = hex_rgba("#d07a2c")

    # Separate upper floating astrolabe sphere (y=1..28) from marble base (y=29..47)
    astro_pixels = {}
    sunstone_mask = set()
    cx, cy = 23.5, 14.5
    sun_cols = {"#fcfaf4", "#c4e0e4", "#86b8c8", "#5490a8", "#144a50"}

    for y in range(1, 29):
        for x in range(W):
            val = opx[x, y]
            if val[3] > 0:
                astro_pixels[(x, y)] = val
                if math.hypot(x - cx, y - cy) <= 5.6 and rgb_hex(val) in sun_cols:
                    sunstone_mask.add((x, y))

    # Gentle 12f hover above magnetic cushion
    hover_dy = [0, 0, -1, -1, -1, -1, -1, 0, 0, 0, 0, 0]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        t = 2 * math.pi * f / N
        dy = hover_dy[f]

        # Clear upper astrolabe zone y=0..28
        for y in range(0, 29):
            for x in range(W):
                px[x, y] = (0, 0, 0, 0)

        # Rotate central 4-pointed sunstone star by 90 deg over 12f (4-fold symmetry!)
        rot_s = (math.pi / 2.0) * (f / N)
        cos_s = math.cos(-rot_s)
        sin_s = math.sin(-rot_s)

        # Orbiting solar glint angles along outer & inner tilted celestial rings
        orb1 = t
        orb2 = -t + 1.2

        ring_warm = {"#ecd060", "#f8eca0", "#d4ac38", "#e8a448", "#d07a2c", "#aa8024", "#a85420"}

        for (x, y), val in astro_pixels.items():
            if (x, y) in sunstone_mask:
                continue  # drawn rotated below
            hx = rgb_hex(val)
            ncol = val
            if hx in ring_warm:
                ang = math.atan2(y - cy, x - cx)
                r = math.hypot(x - cx, y - cy)
                if r >= 10.2:
                    # Outer meridian ring orbital sheen
                    g = math.cos(ang - orb1)
                    if g > 0.82:
                        ncol = c_white
                    elif g > 0.55:
                        ncol = c_gold_hi
                else:
                    # Inner crossed armillary rings counter-orbiting solar bead
                    g2 = math.cos(2 * ang - orb2)
                    if g2 > 0.80:
                        ncol = c_white if g2 > 0.92 else c_gold_hi
                    elif g2 < -0.75 and hx in ("#f8eca0", "#ecd060"):
                        ncol = c_cop_hi if hx == "#ecd060" else c_gold_mid
            set_px(px, W, H, x, y + dy, ncol)

        # Draw rotated & pulsing central Sunstone Core
        for (x, y) in sunstone_mask:
            dx = x - cx
            dy_c = y - cy
            sx = int(round(cx + dx * cos_s - dy_c * sin_s))
            sy = int(round(cy + dx * sin_s + dy_c * cos_s))
            if (sx, sy) in sunstone_mask:
                scol = astro_pixels[(sx, sy)]
            else:
                scol = astro_pixels[(x, y)]
            shx = rgb_hex(scol)
            # Subtle breathing core brilliance
            if shx == "#c4e0e4" and f in (3, 4, 5) and math.hypot(dx, dy_c) < 2.6:
                scol = c_white
            elif shx == "#5490a8" and f in (2, 3, 4, 8, 9):
                scol = c_sky
            set_px(px, W, H, x, y + dy, scol)

        # Top crown gem at (22, 2 + dy)
        set_px(px, W, H, 22, 2 + dy, c_white if f % 3 == 0 else c_ice)

        # Levitation cushion (y=30..32, x=20..27) glowing wave
        for y in range(30, 33):
            for x in range(20, 28):
                hx_b = rgb_hex(opx[x, y])
                if hx_b in ("#5490a8", "#c4e0e4"):
                    w_b = math.cos((x - 23.5) * 0.6 - t)
                    px[x, y] = c_white if w_b > 0.65 else (c_ice if w_b > 0.1 else c_cyan)

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [16] steampunk_city__sp-v2-in-alchemical-glass-distiller (48x32, 8f)
# ---------------------------------------------------------------------------
def anim_sp_alchemical_distiller(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_foam = hex_rgba("#c4e0e4")
    c_glass_lt = hex_rgba("#86b8c8")
    c_glass_mid = hex_rgba("#5490a8")
    c_teal = hex_rgba("#6cbca0")
    c_amber = hex_rgba("#e8a448")
    c_gold = hex_rgba("#d4ac38")

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # 1. Boiling round-bottom retort flask (x=9..15, y=6..12) + burner glow
        # Meniscus slosh at y=8..9 and rising bubbles in amber liquid y=9..11
        for x in range(9, 16):
            if rgb_hex(opx[x, 9]) == "#e8a448":
                wave = math.sin((x - 9) * 0.9 + 2 * math.pi * f / N)
                if wave > 0.55 and rgb_hex(opx[x, 8]) == "#c4e0e4":
                    px[x, 8] = c_amber
                elif wave < -0.55 and 10 <= x <= 14:
                    px[x, 9] = c_foam

        # Rising boiling bubbles inside amber liquid (x=10..14, y=9..11)
        b1_x = 11 + (f % 3)
        b1_y = 11 - (f % 3)
        b2_x = 13 - ((f + 1) % 3)
        b2_y = 11 - ((f + 2) % 3)
        set_px(px, W, H, b1_x, b1_y, c_gold if b1_y >= 10 else c_foam)
        set_px(px, W, H, b2_x, b2_y, c_foam if b2_y == 9 else c_gold)

        # Spirit burner under flask (y=13..14, x=11..13) warm flame pulse
        if f in (1, 2, 5, 6):
            px[12, 13] = c_amber
            px[11, 14] = c_amber
            px[13, 14] = c_amber

        # 2. Vapor & green condensate flowing along top tube (x=13..31, y=4) & down 3 cooling coils
        for x in range(13, 32):
            ph_h = (x - f * 2) % 8
            if ph_h in (0, 1):
                px[x, 4] = c_foam
            else:
                px[x, 4] = c_glass_lt

        # 3 vertical cooling tubes: (19,20), (23,24), (27,28) at y=5..13
        for t_idx, (gx, tx) in enumerate(((19, 20), (23, 24), (27, 28))):
            for y in range(5, 14):
                ph_v = (y + t_idx * 2 - f) % 4
                if ph_v == 0:
                    px[tx, y] = c_foam
                    px[gx, y] = c_foam
                elif ph_v == 1:
                    px[tx, y] = c_teal
                    px[gx, y] = c_glass_lt
                else:
                    px[tx, y] = c_teal
                    px[gx, y] = c_glass_mid if ph_v == 3 else c_glass_lt

        # 3. Falling distillate droplet in right collection beaker (x=33..37, y=5..14)
        # Headspace is x=35..37, y=5..7 (currently transparent in orig!)
        if f == 1:
            px[36, 5] = c_teal
        elif f == 2:
            px[36, 6] = c_foam
        elif f == 3:
            px[36, 7] = c_teal
        elif f == 4:
            # Splash on emerald meniscus y=8!
            px[35, 8] = c_foam
            px[36, 7] = c_foam
            px[37, 8] = c_foam
        elif f == 5:
            px[33, 8] = c_foam
            px[36, 8] = c_glass_lt
            px[37, 8] = c_foam
            px[36, 10] = c_foam  # tiny submerged bubble
        elif f == 6:
            px[33, 8] = c_glass_lt
            px[35, 8] = c_foam
            px[36, 9] = c_foam
        elif f == 7:
            px[35, 8] = c_glass_lt

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [17] steampunk_city__sp-v2-in-voltaic-coil-rack (32x48, 8f)
# ---------------------------------------------------------------------------
def anim_sp_voltaic_coil_rack(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_arc_w = hex_rgba("#fcfaf4")
    c_arc_cy = hex_rgba("#86b8c8")
    c_sph_hi = hex_rgba("#f8eca0")
    c_sph_mid = hex_rgba("#ecd060")
    c_sph_dk = hex_rgba("#d4ac38")
    c_cop_hi = hex_rgba("#e8a448")
    c_cop_mid = hex_rgba("#d07a2c")
    c_cop_dk = hex_rgba("#a85420")
    c_dial = hex_rgba("#faf3dc")
    c_red = hex_rgba("#b84434")
    c_red_dk = hex_rgba("#8e2a30")

    # 7 distinct hand-authored plasma arc paths for f=1..7 across x=13..18, y=3..10
    # (Jacob's ladder arc rises, branches, snaps at top, and re-strikes low -> smooth into f=0!)
    arc_defs = {
        1: ([(13, 6), (14, 5), (15, 6), (16, 6), (17, 5), (18, 6)],
            [(13, 7), (14, 6), (15, 5), (16, 7), (17, 6), (18, 7)]),
        2: ([(13, 5), (14, 4), (15, 5), (16, 4), (17, 5), (18, 5)],
            [(13, 6), (14, 5), (15, 4), (16, 5), (17, 4), (18, 6), (15, 7)]),
        3: ([(12, 5), (13, 4), (14, 3), (15, 3), (16, 4), (17, 3), (18, 4), (19, 5)],
            [(13, 5), (14, 4), (15, 4), (16, 3), (17, 4), (18, 5), (15, 2)]),
        4: ([(13, 4), (14, 3), (16, 3), (18, 4), (14, 8), (15, 7), (16, 8), (17, 7)],
            [(13, 3), (15, 2), (17, 3), (13, 8), (15, 8), (16, 7), (18, 8)]),
        5: ([(13, 8), (14, 7), (15, 8), (16, 7), (17, 8), (18, 7)],
            [(13, 7), (14, 8), (15, 9), (16, 8), (17, 7), (18, 8)]),
        6: ([(13, 7), (14, 6), (15, 7), (16, 7), (17, 6), (18, 7)],
            [(13, 8), (14, 7), (15, 6), (16, 8), (17, 7), (18, 6), (16, 9)]),
        7: ([(13, 7), (14, 6), (15, 7), (16, 8), (17, 6), (18, 7)],
            [(13, 6), (14, 7), (15, 8), (16, 7), (17, 7), (18, 8), (16, 9)]),
    }

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # 1. Clear original arc region (x=13..18, y=2..10) and draw new plasma arc
        for y in range(2, 11):
            for x in range(13, 19):
                px[x, y] = (0, 0, 0, 0)

        white_pts, cyan_pts = arc_defs[f]
        for (cx_p, cy_p) in cyan_pts:
            if opx[cx_p, cy_p][3] == 0:
                set_px(px, W, H, cx_p, cy_p, c_arc_cy)
        for (wx_p, wy_p) in white_pts:
            set_px(px, W, H, wx_p, wy_p, c_arc_w)

        # Corona glow on inner cheeks of brass spheres
        if f in (2, 3, 4):
            px[12, 6] = c_arc_w
            px[19, 6] = c_arc_w
            px[8, 5] = c_arc_w
            px[21, 5] = c_arc_w
        elif f in (1, 6):
            px[12, 7] = c_sph_hi
            px[19, 7] = c_sph_hi

        # 2. Electromagnetic induction pulse surging UP the fixed 3px-spaced copper windings (y=27 -> 11)
        surge_y = 28 - f * 2.3  # climbs smoothly from y=25.7 (f=1) up to y=11.9 (f=7) into spheres!
        for y in range(11, 29):
            dist_s = abs(y - surge_y)
            is_bright_ring = (y % 3 == 0)  # y=12, 15, 18, 21, 24, 27 in origPng!
            for coil_x0 in (7, 20):
                if dist_s <= 1.2:
                    # Bright electromagnetic charge wave passing over the copper winding!
                    px[coil_x0, y] = c_sph_mid
                    px[coil_x0 + 1, y] = c_arc_w if dist_s < 0.6 else c_sph_hi
                    px[coil_x0 + 2, y] = c_sph_hi
                    px[coil_x0 + 3, y] = c_sph_mid
                    px[coil_x0 + 4, y] = c_cop_hi
                elif dist_s <= 2.4 and is_bright_ring:
                    px[coil_x0, y] = c_sph_mid
                    px[coil_x0 + 1, y] = c_sph_hi
                    px[coil_x0 + 2, y] = c_sph_mid
                    px[coil_x0 + 3, y] = c_sph_mid
                    px[coil_x0 + 4, y] = c_cop_hi

        # 3. Twin analog ammeter needles (left dial x=9..11, y=36..38; right dial x=19..21, y=36..38)
        if f in (2, 3, 4, 6):
            for dx0 in (9, 19):
                px[dx0 + 1, 36] = c_dial
                px[dx0 + 2, 36] = c_dial
                px[dx0 + 1, 37] = c_red
                if f in (3, 4):
                    px[dx0 + 1, 36] = c_red_dk  # peak current spike straight up!
                else:
                    px[dx0 + 2, 37] = c_red_dk

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [18] wizarding_world__wz-ogv2-house-hourglass-pedestal (48x48, 12f)
# ---------------------------------------------------------------------------
def anim_wz_house_hourglass(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_glass_glint = hex_rgba("#eef2f2")
    c_neck = hex_rgba("#dde2e8")
    c_bg_bulb = hex_rgba("#162a4a")

    # 4 Houses: (x_left_interior, start_frame, hi_col, mid_col, dk_col)
    # Interior spans x0..x0+3 (width 4), neck at x0+1..x0+2 (y=23..24),
    # upper sand y=19..22, throat y=25..26, mound apex y=27, lower pile y=28..32, plaque y=36..37.
    # Drop flight takes 5 frames (start_f .. start_f+4), all within f=1..11 so f=0 is 100% seamless!
    houses = [
        (9, 1, hex_rgba("#c47452"), hex_rgba("#d86a44"), hex_rgba("#b84434"), hex_rgba("#f8eca0")),
        (18, 3, hex_rgba("#a4dcc0"), hex_rgba("#68bc74"), hex_rgba("#3c9858"), hex_rgba("#eef2f2")),
        (26, 5, hex_rgba("#86b8c8"), hex_rgba("#6c98cc"), hex_rgba("#4470b0"), hex_rgba("#eef2f2")),
        (34, 7, hex_rgba("#f8eca0"), hex_rgba("#e8a448"), hex_rgba("#d07a2c"), hex_rgba("#eef2f2")),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        for h_idx, (x0, sf, c_hi, c_mid, c_dk, c_spark) in enumerate(houses):
            df = f - sf
            # Secondary gentle gem shimmer in upper & lower piles across all frames
            if (f + h_idx * 3) % 4 == 0:
                px[x0 + 1, 20] = c_hi
            elif (f + h_idx * 3) % 4 == 2:
                px[x0 + 2, 29] = c_hi

            # Active 5-frame gem sand packet cascade through the hourglass!
            if df == 0:
                # Upper funnel dimples & gem enters upper neck y=23
                px[x0 + 1, 19] = c_bg_bulb
                px[x0 + 1, 22] = c_hi
                px[x0 + 1, 23] = c_mid
            elif df == 1:
                # Gem squeezes through lower neck y=24
                px[x0 + 1, 23] = c_neck
                px[x0 + 1, 24] = c_hi
                px[x0 + 2, 24] = c_dk
            elif df == 2:
                # Gem falls through upper throat y=25 + trailing grain at y=24
                px[x0 + 1, 24] = c_mid
                px[x0 + 1, 25] = c_hi
            elif df == 3:
                # Gem falls through lower throat y=26 -> about to hit mound apex y=27
                px[x0 + 1, 25] = c_mid
                px[x0 + 1, 26] = c_spark
                px[x0 + 2, 26] = c_mid
            elif df == 4:
                # Gem impacts mound apex y=27 with sparkling facet + rolls down y=28..29 + plaque gleam!
                px[x0 + 1, 27] = c_spark
                px[x0 + 2, 27] = c_hi
                px[x0, 28] = c_hi
                px[x0 + 3, 28] = c_mid
                # House score plaque below (y=36, x0..x0+3) glints!
                px[x0 + 1, 36] = c_hi
                px[x0 + 2, 36] = c_hi

            # Glass tube vertical highlight subtle travel
            gy = 16 + ((f + h_idx * 2) % 6)
            if gy <= 21:
                px[x0 - 1, gy] = c_glass_glint

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [19] wizarding_world__wz-pot-cauldron-bench-violet (32x32, 8f)
# ---------------------------------------------------------------------------
def anim_wz_cauldron_violet(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_throat = hex_rgba("#171923")
    c_pot_dk = hex_rgba("#513c67")
    c_pot_mid = hex_rgba("#8773a0")
    c_pot_lt = hex_rgba("#c9b2da")
    c_white = hex_rgba("#f2f2e8")
    c_fire_hi = hex_rgba("#ffe0a0")
    c_fire_org = hex_rgba("#e99d52")
    c_coal = hex_rgba("#ae5a69")
    c_hearth = hex_rgba("#73344b")

    # Potion surface pixels inside cauldron (y=4..9)
    potion_pixels = []
    for y in range(4, 10):
        for x in range(8, 24):
            if rgb_hex(opx[x, y]) in ("#513c67", "#8773a0", "#c9b2da"):
                potion_pixels.append((x, y))

    # 3 bubbling sites inside the brew: (bx, by, phase_start)
    bubbles = [(12, 6, 1), (17, 5, 3), (15, 8, 5)]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        t = 2 * math.pi * f / N

        # 1. Preserve original rim shading (#513c67) & mid brew (#8773a0), animate swirling lavender foam (#c9b2da)
        for (x, y) in potion_pixels:
            hx_orig = rgb_hex(opx[x, y])
            if hx_orig == "#513c67":
                px[x, y] = c_pot_dk
            elif y == 6 and (x <= 10 or x >= 22):
                px[x, y] = c_pot_lt  # preserve bright meniscus rim edges from orig
            else:
                # Reset interior highlights so swirl moves smoothly around center (15.5, 6.2)
                dx = x - 15.5
                dy = (y - 6.2) * 1.5
                ang = math.atan2(dy, dx)
                r = math.hypot(dx, dy)
                swirl = math.cos(2 * ang - t + r * 0.45)
                if 1.4 <= r <= 4.8 and swirl > 0.72:
                    px[x, y] = c_pot_lt
                else:
                    px[x, y] = c_pot_mid

        # 2. Swelling & popping potion bubbles + rising vapor wisps inside dark cauldron mouth (y=2..4)
        for (bx, by, b_start) in bubbles:
            age = (f - b_start) % N
            if age == 0:
                px[bx, by] = c_pot_lt
            elif age == 1:
                # Swollen bubble dome
                px[bx, by] = c_white
                set_px(px, W, H, bx + 1, by, c_pot_lt)
                set_px(px, W, H, bx, by - 1, c_pot_lt)
            elif age == 2:
                # Bubble pops -> tiny ring + vapor wisp rises into dark throat y=3!
                px[bx - 1, by] = c_pot_lt
                px[bx + 1, by] = c_pot_lt
                px[bx, by] = c_pot_dk
                wy = max(2, by - 3)
                if rgb_hex(opx[bx, wy]) == "#171923":
                    px[bx, wy] = c_pot_mid
            elif age == 3:
                wy = max(2, by - 4)
                if rgb_hex(opx[bx + 1, wy]) == "#171923":
                    px[bx + 1, wy] = c_pot_dk

        # 3. Lower firebox flame dance (x=11..20, y=24..28) + side vent glow ((6,9), (25,9))
        # Reset firebox interior y=24..27 to base crimson/coals before drawing frame flame
        for y in range(24, 28):
            for x in range(11, 21):
                px[x, y] = c_coal if y == 27 else c_hearth

        flame_shapes = {
            1: ([(14, 27), (15, 27), (15, 26)], [(13, 26), (14, 26), (16, 26), (17, 26), (14, 25)], [(15, 25), (16, 26)]),
            2: ([(15, 27), (16, 27)], [(13, 26), (14, 26), (15, 26), (16, 26), (15, 24)], [(15, 25), (16, 25)]),
            3: ([(15, 27), (15, 26)], [(14, 26), (16, 26), (17, 26), (18, 26), (16, 24)], [(16, 25), (14, 25)]),
            4: ([(15, 27), (16, 27)], [(13, 26), (14, 26), (15, 26), (17, 26), (15, 25)], [(16, 26), (14, 25)]),
            5: ([(14, 27), (15, 27)], [(12, 26), (13, 26), (15, 26), (16, 26), (13, 25)], [(14, 26), (15, 25)]),
            6: ([(15, 27), (14, 26)], [(13, 26), (15, 26), (16, 26), (17, 26), (14, 24)], [(14, 25), (16, 25)]),
            7: ([(15, 27)], [(13, 26), (14, 26), (15, 26), (16, 26)], [(14, 25), (17, 26)]),
        }
        whites, oranges, yellows = flame_shapes[f]
        for (fx, fy) in oranges:
            px[fx, fy] = c_fire_org
        for (fx, fy) in yellows:
            px[fx, fy] = c_fire_hi
        for (fx, fy) in whites:
            px[fx, fy] = c_white

        # Side vent embers
        if f in (2, 3, 6):
            px[6, 9] = c_fire_hi
            px[25, 9] = c_fire_hi

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# Dispatcher & Strip Builder
# ---------------------------------------------------------------------------
HANDLERS = {
    "sky_island__si-ogv2-floating-crystal-fountain": anim_si_crystal_fountain,
    "steampunk_city__sp-fountain": anim_sp_fountain,
    "steampunk_city__sp-v2-prop-gear-fountain": anim_sp_gear_fountain,
    "wizarding_world__wz-v2-prop-courtyard-fountain": anim_wz_courtyard_fountain,
    "sky_island__si-wind-turbine": anim_si_wind_turbine,
    "steampunk_city__sp-v2-in-steam-turbine-dynamo": anim_sp_steam_turbine_dynamo,
    "steampunk_city__sp-v2-in-boiler-furnace-core": anim_sp_boiler_furnace,
    "wizarding_world__wz-ogv2-floating-candelabra-hearth": anim_wz_candelabra_hearth,
    "sky_island__si-lighthouse": anim_si_lighthouse,
    "steampunk_city__sp-alarm": anim_sp_alarm,
    "steampunk_city__sp-rail-signal": anim_sp_rail_signal,
    "steampunk_city__sp-v2-in-departure-flap-board": anim_sp_departure_flap_board,
    "steampunk_city__sp-v4-rail-semaphore": anim_sp_v4_rail_semaphore,
    "sky_island__si-crystal-pylon": anim_si_crystal_pylon,
    "sky_island__si-ogv2-aether-waystone": anim_si_aether_waystone,
    "sky_island__si-ogv2-sunstone-astrolabe": anim_si_sunstone_astrolabe,
    "steampunk_city__sp-v2-in-alchemical-glass-distiller": anim_sp_alchemical_distiller,
    "steampunk_city__sp-v2-in-voltaic-coil-rack": anim_sp_voltaic_coil_rack,
    "wizarding_world__wz-ogv2-house-hourglass-pedestal": anim_wz_house_hourglass,
    "wizarding_world__wz-pot-cauldron-bench-violet": anim_wz_cauldron_violet,
}


def sanitize_frame(fr: Image.Image, orig: Image.Image) -> Image.Image:
    """Enforce binary alpha (0 or 255) and zero newly introduced #000000 pixels."""
    W, H = orig.size
    opx = orig.load()
    px = fr.load()
    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            if a < 128:
                px[x, y] = (0, 0, 0, 0)
            else:
                if (r, g, b) == (0, 0, 0):
                    orig_rgba = opx[x, y]
                    if orig_rgba == (0, 0, 0, 255):
                        px[x, y] = (0, 0, 0, 255)
                    else:
                        px[x, y] = (20, 18, 31, 255)
                else:
                    px[x, y] = (r, g, b, 255)
    return fr


def main():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    items = manifest["items"]
    print(f"Generating {len(items)} strips for {manifest['worker']} wave {manifest['wave']}...")

    for idx, it in enumerate(items):
        slug = it["slug"]
        N = it["frames"]
        orig = Image.open(it["origPng"]).convert("RGBA")
        W, H = orig.size

        if slug not in HANDLERS:
            raise KeyError(f"Missing animation handler for {slug}")

        frames = HANDLERS[slug](orig, N)
        assert len(frames) == N, f"{slug}: expected {N} frames, got {len(frames)}"

        # Guarantee Frame 0 is 100% byte-identical to origPng
        frames[0] = orig.copy()
        for fi in range(1, N):
            frames[fi] = sanitize_frame(frames[fi], orig)

        strip = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
        for fi, fr in enumerate(frames):
            strip.paste(fr, (fi * W, 0))

        out_path = Path(it["stripPng"])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        strip.save(out_path, "PNG")
        print(f"  [{idx + 1:02d}/{len(items):02d}] {slug} -> {W * N}x{H} ({N}f)")

    print("Done generating all Wave 1 strips.")


if __name__ == "__main__":
    main()
