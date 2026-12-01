#!/usr/bin/env python3
"""
Carbon Pixel-Art Animator — Worker W5, Wave 2 (jp_city, 19 assets)
Generates horizontal N-frame RGBA PNG strips in tiledata/ambient-anim/w5/strips/.

Rules strictly enforced:
  - Frame 0 is 100% byte-identical to origPng.
  - Binary alpha only (0 or 255).
  - Zero newly introduced pure black (#000000) pixels.
  - Multi-tile -1 empty cells remain 100% transparent (untouched).
  - Localized, physically grounded cyclic motion (t = f / N) with seamless loop continuity.
"""
import json
import math
from pathlib import Path
from PIL import Image

TWO_PI = 2.0 * math.pi


def hex_rgba(hx: str, alpha: int = 255):
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), alpha)


def rgb_hex(px) -> str:
    return f"#{px[0]:02x}{px[1]:02x}{px[2]:02x}"


def clamp_int(v: int, lo: int, hi: int) -> int:
    return lo if v < lo else (hi if v > hi else v)


def periodic_wave_delta(phi: float, t: float) -> float:
    """
    1-periodic unidirectional traveling wave perturbation that is identically 0 at t=0
    and continuous across t = (N-1)/N -> 0 -> 1/N.
    """
    return math.sin(TWO_PI * (phi - t)) - math.sin(TWO_PI * phi)


def lerp_rgb(c1, c2, u: float):
    u = 0.0 if u < 0.0 else (1.0 if u > 1.0 else u)
    return (
        int(round(c1[0] + (c2[0] - c1[0]) * u)),
        int(round(c1[1] + (c2[1] - c1[1]) * u)),
        int(round(c1[2] + (c2[2] - c1[2]) * u)),
        255,
    )


# ---------------------------------------------------------------------------
# 1. jp_city__jp-st-fountain--alley (16x32, 12f, 8fps, water_fountain)
# ---------------------------------------------------------------------------
def anim_st_fountain_alley(orig: Image.Image, N: int):
    """
    Street stone drinking fountain (x=1..9, y=15..28, nozzle at x=4..6, y=15)
    next to green water sign post (x=11..14, y=11..28).
    Smooth parabolic drinking-water arc rising from nozzle (5,15) and splashing
    into recessed basin (x=2..8, y=17..18) with rippling silver-blue water.
    """
    opx = orig.load()
    W_FOAM = hex_rgba("#dde2e8")
    W_CREST = hex_rgba("#cdd2d0")
    W_MIST = hex_rgba("#96b4c8")
    W_STREAM = hex_rgba("#7092ad")
    W_DEEP = hex_rgba("#526b82")

    BASIN_RAMP = [
        hex_rgba("#484a58"),
        hex_rgba("#58687c"),
        hex_rgba("#708ca4"),
        hex_rgba("#94aebf"),
        hex_rgba("#cdd2d0"),
        hex_rgba("#dde2e8"),
    ]

    # Parabolic drinking stream coordinates from nozzle (5,14) -> basin (7,16)
    FULL_ARC = [(5, 14), (5, 13), (6, 12), (7, 13), (7, 14), (7, 15), (7, 16)]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Nozzle specular gleam (x=4..6, y=15)
        if f in (1, 2, 11):
            px[5, 15] = W_FOAM
        elif 3 <= f <= 9:
            px[4, 15] = W_FOAM if (f % 2 == 1) else W_CREST
            px[5, 15] = W_CREST

        # (B) Parabolic drinking jet progression (swells out, sustains bead flow, tapers back to f=0)
        if f == 1:
            active_pts = [(5, 14)]
        elif f == 2:
            active_pts = FULL_ARC[:4]
        elif 3 <= f <= 8:
            active_pts = FULL_ARC
        elif f == 9:
            active_pts = FULL_ARC[2:]
        elif f == 10:
            active_pts = FULL_ARC[4:]
        else:  # f == 11: final droplet landing at basin rim before f=0
            active_pts = [(7, 16)]

        for idx, (ax, ay) in enumerate(active_pts):
            # Traveling bright water beads along the parabolic arc
            bead = (idx - f) % 3
            if bead == 0:
                col = W_FOAM
            elif bead == 1:
                col = W_MIST
            else:
                col = W_STREAM
            px[ax, ay] = col

        # Tiny apex mist droplet at peak pressure (f=4..7)
        if f in (4, 6):
            px[6, 11] = W_CREST
        elif f in (5, 7):
            px[7, 12] = W_FOAM

        # (C) Basin water surface ripple (x=3..7, y=17..18) spreading left from impact point x=7
        for y in (17, 18):
            for x in range(3, 8):
                hx = rgb_hex(opx[x, y])
                base_i = 3 if hx == "#a8aeb0" else (2 if hx == "#848a92" else 1)
                phi = (7.5 - x) / 4.5 + (y - 17) * 0.2
                delta = periodic_wave_delta(phi, t)
                # Stronger ripple while stream impacts basin (f=3..11)
                amp = 1.45 if 3 <= f <= 10 else 0.9
                ni = clamp_int(base_i + int(round(amp * delta)), 0, len(BASIN_RAMP) - 1)
                px[x, y] = BASIN_RAMP[ni]

        # Impact splash foam in basin at (7, 17) & (6, 17)
        if 3 <= f <= 10:
            px[7, 17] = W_FOAM if (f % 2 == 1) else W_CREST
            if f % 3 == 0:
                px[6, 17] = W_FOAM
        elif f == 11:
            px[6, 17] = W_CREST
            px[7, 18] = W_DEEP

        # (D) Subtle sunlit sheen across the green water-sign cup icon (x=12..13, y=13..14)
        if f in (5, 6):
            px[12, 13] = hex_rgba("#fcfaf4")
            px[13, 14] = W_CREST
        elif f == 7:
            px[13, 13] = hex_rgba("#fcfaf4")

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 2. jp_city__jp-inaka-waterwheel-mill (64x64, 12f, 8fps, waterwheel_mill)
# ---------------------------------------------------------------------------
def anim_waterwheel_mill(orig: Image.Image, N: int):
    """
    Countryside thatched waterwheel mill (64x64, 12f):
      1. Overhead wooden kakei flume (x=52..55, y=9..25) has an exact 12-row foam period
         in origPng — shifts smoothly downward at 1.0 px/frame!
      2. Pouring waterfall stream onto wheel top-right (x=53..55, y=28..32) + rim splash droplets.
      3. 8-spoke wooden waterwheel interior (center 49.5, 39.5) rotates clockwise by 2 spoke
         steps over 12 frames, interpolating exact origPng spoke angles for zero seam jump.
      4. Stone catch-basin water surface (x=38..60, y=51..53) ripples outward from wheel base.
    """
    opx = orig.load()
    BG_WHEEL = hex_rgba("#464452")
    SPOKE_LIT = hex_rgba("#87735e")
    SPOKE_SHADE = hex_rgba("#705c4a")
    RIM_DARK = hex_rgba("#54392e")
    RIM_MID = hex_rgba("#6b4c3c")

    WATER_BLUE = hex_rgba("#627e9c")
    WATER_MID = hex_rgba("#7d98b5")
    WATER_FOAM = hex_rgba("#f6f1fc")
    WATER_MIST = hex_rgba("#e6e2f0")
    OUTLINE = hex_rgba("#1a1226")

    # Extract exact 12-row kakei flume water pattern from origPng (y=9..20, x=52..55)
    flume_rows = [[opx[x, 9 + k] for x in range(52, 56)] for k in range(12)]

    # Precompute wheel interior editable mask (only interior #464452 + spoke pixels)
    cx, cy = 49.5, 39.5
    wheel_mask = set()
    for y in range(32, 48):
        for x in range(42, 58):
            # Preserve central 3x4 hub (x=48..50, y=38..41)
            if 48 <= x <= 50 and 38 <= y <= 41:
                continue
            d = math.hypot(x - cx, y - cy)
            if d <= 7.55 and rgb_hex(opx[x, y]) in ("#464452", "#87735e", "#705c4a"):
                wheel_mask.add((x, y))

    # Exact 8 spoke angles (radians, clockwise increasing in screen coords) measured from origPng
    BASE_DEG = [-90.0, -40.0, 12.0, 63.0, 102.0, 142.0, 192.0, 235.0]

    def interp_spoke_deg(k: int, u: float) -> float:
        # Advance 2 spoke positions clockwise over u in [0, 1] via midpoint at u=0.5
        if u <= 0.5:
            s = u * 2.0
            a0 = BASE_DEG[k]
            a1 = BASE_DEG[(k + 1) % 8]
        else:
            s = (u - 0.5) * 2.0
            a0 = BASE_DEG[(k + 1) % 8]
            a1 = BASE_DEG[(k + 2) % 8]
        if a1 < a0:
            a1 += 360.0
        return a0 + (a1 - a0) * s

    TROUGH_RAMP = [
        hex_rgba("#4b6480"),
        hex_rgba("#627e9c"),
        hex_rgba("#829cb8"),
        hex_rgba("#e6e2f0"),
        hex_rgba("#f6f1fc"),
    ]
    TROUGH_IDX = {"#627e9c": 1, "#e6e2f0": 3, "#f6f1fc": 4}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Kakei overhead flume scrolling downward 1px/frame (y=9..25, x=52..55)
        for y in range(9, 26):
            row_cols = flume_rows[(y - 9 - f) % 12]
            for i, x in enumerate(range(52, 56)):
                px[x, y] = row_cols[i]

        # (B) Waterfall pouring from flume mouth onto wheel top-right (y=28..32, x=53..55)
        fall_pts = [
            [(53, 28), (54, 28), (55, 28)],
            [(53, 29), (54, 29), (55, 29)],
            [(53, 30), (54, 30), (55, 30)],
            [(54, 31), (55, 31)],
            [(55, 32)],
        ]
        for ry, rpts in enumerate(fall_pts):
            for rx_i, (wx, wy) in enumerate(rpts):
                phase = (ry + rx_i - f) % 3
                px[wx, wy] = WATER_FOAM if phase == 0 else (WATER_MID if phase == 1 else WATER_BLUE)

        # Splash droplets kicking off right side of turning wheel (3 cycles of 4 frames)
        # Clear orig splash droplets at (58,32..34), (59,35), (59,37) and redraw cyclically
        for dy in range(32, 39):
            for dx in range(57, 61):
                if (dx, dy) in ((58, 32), (57, 33), (58, 33), (59, 33), (58, 34), (59, 35), (59, 37)):
                    if opx[dx, dy][3] == 255 and dx >= 58:
                        px[dx, dy] = (0, 0, 0, 0)

        sp = f % 4
        if sp == 0:
            # Matches f=0 droplet positions closely for smooth seam
            px[58, 32] = OUTLINE
            px[58, 33] = WATER_FOAM
            px[59, 33] = OUTLINE
            px[58, 34] = OUTLINE
            px[59, 35] = OUTLINE
            px[59, 37] = OUTLINE
        elif sp == 1:
            px[58, 33] = OUTLINE
            px[58, 34] = WATER_FOAM
            px[59, 34] = OUTLINE
            px[58, 35] = OUTLINE
            px[59, 36] = WATER_MIST
            px[60, 36] = OUTLINE
            px[59, 38] = OUTLINE
        elif sp == 2:
            px[57, 32] = WATER_FOAM
            px[58, 32] = OUTLINE
            px[59, 34] = WATER_MIST
            px[59, 35] = OUTLINE
            px[59, 37] = WATER_BLUE
            px[60, 37] = OUTLINE
        else:  # sp == 3
            px[58, 32] = WATER_MIST
            px[59, 32] = OUTLINE
            px[58, 33] = WATER_FOAM
            px[59, 33] = OUTLINE
            px[59, 36] = OUTLINE

        # (C) Clockwise rotating 8 wooden spokes inside wheel mask
        for (wx, wy) in wheel_mask:
            px[wx, wy] = BG_WHEEL

        for k in range(8):
            ang = math.radians(interp_spoke_deg(k, t))
            ca, sa = math.cos(ang), math.sin(ang)
            # Sample densely from hub edge (r=2.2) to inner rim (r=7.5)
            for step_i in range(4, 16):
                r = step_i * 0.5
                sx = int(round(cx + ca * r))
                sy = int(round(cy + sa * r))
                if (sx, sy) in wheel_mask:
                    # Upper-left lit (#87735e), lower-right shaded (#705c4a), matching origPng lighting
                    px[sx, sy] = SPOKE_LIT if (sx + sy <= 89) else SPOKE_SHADE

        # Subtle clockwise wood-grain shimmer along circular rim (#54392e pixels)
        for y in range(31, 49):
            for x in range(41, 58):
                if rgb_hex(opx[x, y]) == "#54392e":
                    ang_u = (math.atan2(y - cy, x - cx) / TWO_PI) % 1.0
                    d_rim = math.sin(TWO_PI * (4.0 * ang_u - 2.0 * t)) - math.sin(TWO_PI * (4.0 * ang_u))
                    if d_rim > 1.15:
                        px[x, y] = SPOKE_LIT if (x + y <= 88) else RIM_MID

        # (D) Stone basin trough outward water ripples (y=51..53, x=38..60)
        for y in range(51, 54):
            for x in range(38, 61):
                hx = rgb_hex(opx[x, y])
                if hx in TROUGH_IDX:
                    idx0 = TROUGH_IDX[hx]
                    phi = abs(x - 49.5) / 5.5 + (y - 51) * 0.18
                    delta = periodic_wave_delta(phi, t)
                    ni = clamp_int(idx0 + int(round(1.3 * delta)), 0, len(TROUGH_RAMP) - 1)
                    px[x, y] = TROUGH_RAMP[ni]

        # Churning white water foam right under bottom of wheel (x=47..53, y=50..52)
        if f % 3 == 1:
            px[49, 51] = WATER_FOAM
            px[51, 51] = WATER_MIST
        elif f % 3 == 2:
            px[48, 51] = WATER_MIST
            px[50, 51] = WATER_FOAM
            px[52, 52] = WATER_FOAM

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 3. jp_city__jp-in-fd-noodle-boiler (16x32, 12f, 8fps, fire_flame)
# ---------------------------------------------------------------------------
def anim_noodle_boiler(orig: Image.Image, N: int):
    """
    Ramen noodle boiler:
      - Twin rising steam S-plumes above left (x=3..6) & right (x=9..12) noodle baskets (y=0..6).
      - Rolling boiling water & foam bubbles in hot vat (x=3..12, y=20..21).
      - Simmering red heater indicator LED at (9, 26) & green power LED at (7, 26).
    """
    opx = orig.load()
    STEAM_BRIGHT = hex_rgba("#f6f1fc")
    STEAM_LIGHT = hex_rgba("#e6e2f0")
    STEAM_MID = hex_rgba("#cac7d6")
    STEAM_FADE = hex_rgba("#b4b2c7")

    VAT_RAMP = [
        hex_rgba("#1e648a"),
        hex_rgba("#287ea8"),
        hex_rgba("#52a2c8"),
        hex_rgba("#e6e2f0"),
        hex_rgba("#f6f1fc"),
    ]
    VAT_IDX = {"#287ea8": 1, "#e6e2f0": 3, "#f6f1fc": 4}

    RED_LEDS = [
        hex_rgba("#b22430"),
        hex_rgba("#c9343e"),
        hex_rgba("#db4d4a"),
        hex_rgba("#f2796b"),
        hex_rgba("#ffe28a"),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Twin rising steam wisps in y=0..6
        # In origPng:
        #   Left plume puffs are at y=6(x=4), y=4(x=5), y=2(x=4), y=0(x=3) -> 4-row S-wave!
        #   Right plume puffs are at y=5(x=10), y=3(x=11), y=1(x=10) -> 4-row S-wave!
        # Advance upward by 4.0 rows over 12 frames (or 8.0 rows = 2 full S-cycles over 12f -> 0.67 px/f)
        for y in range(0, 7):
            for x in range(0, 16):
                px[x, y] = (0, 0, 0, 0)

        shift = 8.0 * t  # 2 exact 4-row S-cycles across 12 frames; integer 4 at f=6, 0/8 at f=0!
        # Left plume base anchors extended beyond max upward shift (8px) so rows 0-6 stay covered through frame 11
        for y_base in (-2, 0, 2, 4, 6, 8, 10, 12, 14):
            yf = y_base - shift
            yi = int(round(yf))
            if 0 <= yi <= 6:
                # Match origPng exact x-positions when shift is multiple of 4:
                # yi=6 -> x=4; yi=4 -> x=5; yi=2 -> x=4; yi=0 -> x=3
                sway = math.sin(math.pi * (6.0 - yf) / 2.0)
                if yf < 1.0:
                    lx = 3 + int(round(0.4 * max(0.0, sway)))
                else:
                    lx = 4 + int(round(0.65 * max(0.0, sway)))
                c_left = STEAM_BRIGHT if yi >= 5 else STEAM_LIGHT
                c_right = STEAM_MID if yi >= 2 else STEAM_FADE
                px[lx, yi] = c_left
                px[lx + 1, yi] = c_right

        # Right plume base anchors extended beyond max upward shift (8px) so rows 0-6 stay covered through frame 11
        for y_base in (-1, 1, 3, 5, 7, 9, 11, 13, 15):
            yf = y_base - shift
            yi = int(round(yf))
            if 0 <= yi <= 6:
                # Match origPng exact x-positions: yi=5 -> 10, yi=3 -> 11, yi=1 -> 10
                sway = math.sin(math.pi * (5.0 - yf) / 2.0)
                rx = 10 + int(round(0.65 * max(0.0, sway)))
                c_left = STEAM_BRIGHT if yi >= 5 else STEAM_LIGHT
                c_right = STEAM_MID if yi >= 2 else STEAM_FADE
                px[rx, yi] = c_left
                px[rx + 1, yi] = c_right

        # (B) Rolling boil bubbles in water bath (x=3..12, y=20..21)
        for y in (20, 21):
            for x in range(3, 13):
                hx = rgb_hex(opx[x, y])
                idx0 = VAT_IDX.get(hx, 1)
                phi = (x * 0.23) + (21 - y) * 0.35
                delta = periodic_wave_delta(phi, 2.0 * t)  # brisk rolling boil (2 cycles/12f)
                ni = clamp_int(idx0 + int(round(1.6 * delta)), 0, len(VAT_RAMP) - 1)
                px[x, y] = VAT_RAMP[ni]

        # Rising boil bubble pops directly beneath the two baskets (x=4..5 & x=10..11)
        b_phase = f % 4
        if b_phase == 1:
            px[4, 21] = STEAM_BRIGHT
            px[10, 20] = STEAM_BRIGHT
        elif b_phase == 2:
            px[5, 20] = STEAM_BRIGHT
            px[11, 21] = STEAM_BRIGHT
        elif b_phase == 3:
            px[4, 20] = STEAM_LIGHT
            px[10, 21] = STEAM_LIGHT

        # (C) Heater & Power LEDs at y=26
        pulse = 0.5 * (1.0 - math.cos(TWO_PI * t))  # 0 at f=0, peaks at f=6, smooth return
        r_idx = clamp_int(int(round(pulse * (len(RED_LEDS) - 1))), 0, len(RED_LEDS) - 1)
        px[9, 26] = RED_LEDS[r_idx]
        if f in (5, 6, 7):
            px[7, 26] = hex_rgba("#53c776")

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 4. jp_city__jp-in-hp-boiler (32x48, 12f, 8fps, fire_flame)
# ---------------------------------------------------------------------------
def anim_hp_boiler(orig: Image.Image, N: int):
    """
    Industrial/hospital heavy boiler (32x48, 12f):
      - Internal burner flames & hot embers flickering behind the lower firebox
        sight-glass (x=19..21, y=33) and damper slots (x=16..20, y=34..35).
      - Pressure gauge needle micro-oscillation on dial (x=8..10, y=23..25).
      - Subtle thermal pulse on top exhaust flue collar (x=12..17, y=2..3) & rising heat wisp.
    """
    FIRE_RAMP = [
        hex_rgba("#2b2a33"),  # 0 dark furnace
        hex_rgba("#572c02"),  # 1 deep ember
        hex_rgba("#801223"),  # 2 dark crimson
        hex_rgba("#b22430"),  # 3 bright red
        hex_rgba("#d95b2b"),  # 4 flame orange
        hex_rgba("#f29d38"),  # 5 bright amber
        hex_rgba("#fae29f"),  # 6 white-gold core
    ]

    DIAL_BG = hex_rgba("#a3a0ad")
    NEEDLE_DARK = hex_rgba("#801223")
    NEEDLE_BRIGHT = hex_rgba("#b22430")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # Smooth 2-harmonic burner breath (0 at t=0, active across f=1..11)
        breath = 0.5 * (1.0 - math.cos(TWO_PI * t)) + 0.22 * math.sin(TWO_PI * 2.0 * t)
        breath = max(0.08, min(1.0, breath))

        # (A) Lower firebox sight-glass (x=18..21, y=33) & interior glow (x=16..21, y=32..35)
        tongue_x = 18 + (f % 4)
        for x in range(18, 22):
            wave = 0.5 + 0.5 * math.sin(TWO_PI * (x * 0.25 - t))
            lvl = clamp_int(int(round(2 + 4.0 * breath * (0.55 + 0.45 * wave))), 2, 6)
            if x == tongue_x:
                lvl = clamp_int(lvl + 1, 3, 6)
            px[x, 33] = FIRE_RAMP[lvl]

        # Upper reflection inside furnace door (y=32, x=18..21)
        for x in range(18, 22):
            if breath > 0.35:
                px[x, 32] = FIRE_RAMP[1 if x in (18, 21) else 2]

        # Lower damper vent slots (y=35, x=16..20) glowing with ember bed
        for x in (16, 18, 19):
            e_wave = 0.5 + 0.5 * math.cos(TWO_PI * (x * 0.3 + t))
            e_lvl = clamp_int(int(round(1 + 3.5 * breath * e_wave)), 1, 4)
            px[x, 35] = FIRE_RAMP[e_lvl]

        # Warm floor reflection right beneath firebox door (y=36, x=17..20) on peak burn
        if 4 <= f <= 8:
            px[19, 34] = FIRE_RAMP[4 if f in (5, 6) else 3]
            px[20, 34] = FIRE_RAMP[3]

        # (B) Round pressure gauge needle tremor (dial interior x=8..10, y=23..25)
        # In f=0: needle is at (10,23), (10,24), (9,25)
        if 3 <= f <= 9:
            # Reset dial interior pixels that needle touches
            px[10, 23] = DIAL_BG
            px[10, 24] = DIAL_BG
            px[9, 25] = DIAL_BG
            if f in (4, 5, 6, 7):
                # High-pressure clockwise deflection
                px[9, 24] = NEEDLE_DARK
                px[10, 24] = NEEDLE_BRIGHT
                px[10, 25] = NEEDLE_DARK
            else:
                # Intermediate tick
                px[10, 23] = NEEDLE_BRIGHT
                px[9, 24] = NEEDLE_DARK
                px[9, 25] = NEEDLE_DARK

        # (C) Top exhaust flue collar heat shimmer (x=12..17, y=2..3)
        if 3 <= f <= 8:
            px[14, 2] = FIRE_RAMP[4] if f in (5, 6) else NEEDLE_BRIGHT
            px[15, 2] = NEEDLE_BRIGHT
            px[14, 3] = NEEDLE_BRIGHT

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 5. jp_city__jp-in-ox-water-boiler (16x32, 12f, 8fps, fire_flame)
# ---------------------------------------------------------------------------
def anim_ox_water_boiler(orig: Image.Image, N: int):
    """
    Wall-mounted electric/gas water heater (給湯器, 16x32, 12f):
      - Sight-glass combustion & heated water convection wave (x=4..6, y=9..15):
        crisp blue-cyan gas pilot flame flickering at base (y=14..15) with rising
        warm/aqua thermal bands up the window.
      - Red heating LED (9,9) & green status LED (9,11) smooth operational cycle.
      - Top digital temp readout shimmer (x=9..11, y=4).
    """
    opx = orig.load()
    WIN_RAMP = [
        hex_rgba("#293952"),
        hex_rgba("#39536b"),
        hex_rgba("#4a7387"),
        hex_rgba("#627ca3"),
        hex_rgba("#7eb0d4"),
        hex_rgba("#b8e6ff"),
        hex_rgba("#f6f1fc"),
    ]
    WIN_IDX = {"#293952": 0, "#39536b": 1, "#627ca3": 3}

    FLAME_ORANGE = hex_rgba("#eb8e4f")
    FLAME_GOLD = hex_rgba("#ffe28a")
    LED_RED_DIM = hex_rgba("#b22430")
    LED_RED_ON = hex_rgba("#db4d4a")
    LED_RED_HOT = hex_rgba("#ff8e80")
    LED_GRN_DIM = hex_rgba("#4eb868")
    LED_GRN_ON = hex_rgba("#81f093")
    LED_GRN_HOT = hex_rgba("#c8ffd4")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Rising thermal convection & blue gas burner flame in sight window (x=4..6, y=9..15)
        for y in range(9, 16):
            for x in range(4, 7):
                idx0 = WIN_IDX.get(rgb_hex(opx[x, y]), 1)
                # Upward wave (y decreases as t increases -> phi = (15 - y)/5.0)
                phi = (15 - y) / 4.5 + (x - 4) * 0.15
                delta = periodic_wave_delta(phi, 2.0 * t)
                ni = clamp_int(idx0 + int(round(1.5 * delta)), 0, 5)
                px[x, y] = WIN_RAMP[ni]

        # Crisp gas pilot / burner flame tongues at bottom of window (y=14..15, x=4..6)
        flame_col = 4 + (f % 3)
        px[flame_col, 15] = FLAME_GOLD if (2 <= f <= 9) else WIN_RAMP[5]
        px[4 + ((f + 1) % 3), 15] = FLAME_ORANGE if (3 <= f <= 8) else WIN_RAMP[4]
        if 2 <= f <= 9:
            px[flame_col, 14] = WIN_RAMP[6]  # hot white-cyan flame tip

        # (B) Red combustion LED (9, 9) & Green ready LED (9, 11)
        if 2 <= f <= 7:
            px[9, 9] = LED_RED_HOT if f in (4, 5) else LED_RED_ON
            if f in (4, 5):
                px[8, 9] = hex_rgba("#dfc4cc")
                px[10, 9] = hex_rgba("#dfc4cc")
            px[9, 11] = LED_GRN_DIM if f in (4, 5) else LED_GRN_ON
        else:
            px[9, 9] = LED_RED_DIM if f in (9, 10) else LED_RED_ON
            px[9, 11] = LED_GRN_HOT if f in (9, 10) else LED_GRN_ON

        # (C) Digital temperature LCD subtle indicator tick at (9..11, 4)
        dig_x = 9 + (f % 3)
        px[dig_x, 4] = hex_rgba("#39536b") if f % 2 == 0 else hex_rgba("#4a7387")

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# Shared helpers for Shopping Arcade Gates & Roofs (Assets 6..11)
# ---------------------------------------------------------------------------
LANTERN_RAMP = [
    hex_rgba("#862c22"),  # 0 deep crimson shadow
    hex_rgba("#a9432f"),  # 1 mid red
    hex_rgba("#bf6446"),  # 2 warm terracotta
    hex_rgba("#de8264"),  # 3 bright coral-orange
    hex_rgba("#f2ae84"),  # 4 warm candle highlight
    hex_rgba("#fae0b8"),  # 5 hot paper lantern core
]
LANTERN_IDX = {"#862c22": 0, "#a9432f": 1, "#bf6446": 2, "#de8264": 3}

BANNER_RAMP = [
    hex_rgba("#233352"),
    hex_rgba("#31486b"),
    hex_rgba("#456184"),
    hex_rgba("#627e9c"),
    hex_rgba("#7d8ebf"),
]
BANNER_IDX = {"#31486b": 1, "#456184": 2, "#627e9c": 3}

SKYLIGHT_RAMP = [
    hex_rgba("#395a70"),
    hex_rgba("#4a7387"),
    hex_rgba("#627ca3"),
    hex_rgba("#7d8ebf"),
    hex_rgba("#9eb0e0"),
    hex_rgba("#c2d0f2"),
]
SKYLIGHT_IDX = {"#4a7387": 1, "#627ca3": 2, "#7d8ebf": 3, "#9eb0e0": 4}


def _pulse_arcade_lantern(px, opx, x0, x1, y0, y1, t: float):
    """Warm breathing candle/bulb glow inside a hanging red chochin lantern."""
    cx = 0.5 * (x0 + x1)
    cy = 0.5 * (y0 + y1)
    # Smooth 1-periodic warm breath (0 at t=0, peaks at t=0.5)
    breath = 0.5 * (1.0 - math.cos(TWO_PI * t))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            hx = rgb_hex(opx[x, y])
            if hx in LANTERN_IDX:
                idx0 = LANTERN_IDX[hx]
                dist = math.hypot((x - cx) / 3.5, (y - cy) / 4.2)
                radial = max(0.25, 1.15 - 0.65 * dist)
                wave = 0.18 * periodic_wave_delta((y - y0) / 6.0, t)
                boost = int(round(1.75 * breath * radial + wave))
                px[x, y] = LANTERN_RAMP[clamp_int(idx0 + boost, 0, len(LANTERN_RAMP) - 1)]


def _ripple_arcade_banner(px, opx, x0, x1, y0, y1, t: float, phase_shift: float = 0.0):
    """Vertical breeze cloth-fold shading ripple along hanging blue arcade banners."""
    for y in range(y0, y1 + 1):
        phi = (y - y0) / 7.0 + phase_shift
        delta = periodic_wave_delta(phi, t)
        step = int(round(1.15 * delta))
        for x in range(x0, x1 + 1):
            hx = rgb_hex(opx[x, y])
            if hx in BANNER_IDX:
                px[x, y] = BANNER_RAMP[clamp_int(BANNER_IDX[hx] + step, 0, len(BANNER_RAMP) - 1)]
            elif hx == "#f6f1fc" and delta < -0.85:
                px[x, y] = hex_rgba("#cdc9de")


# ---------------------------------------------------------------------------
# 6 & 7. jp_city__jp-arcade-gate-4 (64x48, 8f) & gate-5 (80x48, 8f)
# ---------------------------------------------------------------------------
def _anim_arcade_gate(orig: Image.Image, N: int, is_5wide: bool):
    W, H = orig.size
    opx = orig.load()

    lx0, lx1 = (36, 43) if is_5wide else (28, 35)
    # Banner x ranges (for gate-5, restrict y>=32 to x>=16 and x<=63 so -1 cells stay untouched!)
    b_left = (15, 20)
    b_right = (59, 64) if is_5wide else (43, 48)

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Top red marquee neon bulb chaser (y=3..4, x=4..W-5, exact 8px period -> 1px/frame)
        for x in range(4, W - 4):
            ch_pos = (x - f) % 8
            if ch_pos == 0:
                px[x, 3] = hex_rgba("#f2ae84")
                px[x, 4] = hex_rgba("#de8264")
            elif ch_pos in (1, 7):
                px[x, 3] = hex_rgba("#de8264")
                px[x, 4] = hex_rgba("#a9432f")
            elif ch_pos == 4:
                px[x, 3] = hex_rgba("#862c22")

        # Bottom fluorescent tube sheen (y=17, x=4..W-5) & top purple neon trim (y=1)
        for x in range(4, W - 4):
            ch_b = (x + f) % 8
            if ch_b in (0, 1):
                px[x, 17] = hex_rgba("#f6f1fc")
            elif ch_b == 2:
                px[x, 17] = hex_rgba("#cdc9de")
        for x in range(1, W - 1):
            if (x - 2 * f) % 16 in (0, 1, 2):
                px[x, 1] = hex_rgba("#7d8ebf")

        # (B) Backlit 「商店街」 signboard diagonal glow wave (y=5..16, x=4..W-5)
        for y in range(5, 17):
            for x in range(4, W - 4):
                hx = rgb_hex(opx[x, y])
                phi = (x + y * 0.8) / 24.0
                delta = periodic_wave_delta(phi, t)
                if hx == "#304080":
                    # Kanji stroke gleam when internal light crest passes behind
                    if delta > 0.72:
                        px[x, y] = hex_rgba("#6352a8")
                    elif delta > 0.32:
                        px[x, y] = hex_rgba("#456184")
                    elif delta < -0.75:
                        px[x, y] = hex_rgba("#1f295c")
                elif hx == "#f6f1fc" and delta < -0.95:
                    px[x, y] = hex_rgba("#e6e2f0")

        # (C) Skylight arch vault shimmer (y=22..26, only existing skylight pixels)
        for y in range(22, 27):
            for x in range(14, W - 14):
                hx = rgb_hex(opx[x, y])
                if hx in SKYLIGHT_IDX:
                    phi = (x - W * 0.5) / 28.0 + y / 16.0
                    step = int(round(1.1 * periodic_wave_delta(phi, t)))
                    px[x, y] = SKYLIGHT_RAMP[clamp_int(SKYLIGHT_IDX[hx] + step, 0, len(SKYLIGHT_RAMP) - 1)]

        # (D) Central red chochin lantern warm glow (y=24..33)
        _pulse_arcade_lantern(px, opx, lx0, lx1, 24, 33, t)

        # (E) Left & right hanging street banners cloth wave (y=27..40)
        for y in range(27, 41):
            lx_min = max(b_left[0], 16 if (is_5wide and y >= 32) else 0)
            rx_max = min(b_right[1], 63 if (is_5wide and y >= 32) else W - 1)
            _ripple_arcade_banner(px, opx, lx_min, b_left[1], y, y, t, phase_shift=(y - 27) / 7.0)
            _ripple_arcade_banner(px, opx, b_right[0], rx_max, y, y, t, phase_shift=(y - 27) / 7.0 + 0.35)

        frames.append(im)
    return frames


def anim_arcade_gate_4(orig: Image.Image, N: int):
    return _anim_arcade_gate(orig, N, is_5wide=False)


def anim_arcade_gate_5(orig: Image.Image, N: int):
    return _anim_arcade_gate(orig, N, is_5wide=True)


# ---------------------------------------------------------------------------
# 8, 9, 10, 11. Arcade Skylight Roof Segments (64x16 & 80x16, 8f, 8fps)
# ---------------------------------------------------------------------------
def _anim_arcade_roof(orig: Image.Image, N: int, valid_x0: int, valid_x1: int, lantern_x=None, banners_x=()):
    """
    Translucent arched skylight roof segments:
      - Preserves 100% of transparent dither dots on odd rows so map underneath shows through!
      - Smooth y/16-periodic neon/daylight reflection wave across skylight panels so adjacent
        roof rows tile seamlessly on the map.
      - Rib variants also pulse the central hanging chochin lantern and ripple the side banners.
    """
    W, H = orig.size
    opx = orig.load()
    x_mid = 0.5 * (valid_x0 + valid_x1)

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Seamless y/16-periodic skylight sheen across opaque polycarbonate vault pixels
        for y in range(2, H):
            for x in range(valid_x0, valid_x1 + 1):
                if opx[x, y][3] == 0:
                    continue
                hx = rgb_hex(opx[x, y])
                if hx in SKYLIGHT_IDX:
                    idx0 = SKYLIGHT_IDX[hx]
                    # Phase is 1-periodic in 16px vertical span for seamless row tiling!
                    phi = (x - x_mid) / 24.0 + (y / 16.0)
                    delta = periodic_wave_delta(phi, t)
                    step = int(round(1.3 * delta))
                    px[x, y] = SKYLIGHT_RAMP[clamp_int(idx0 + step, 0, len(SKYLIGHT_RAMP) - 1)]

        # Subtle metallic arch girder highlight glide on y=0..1 or rib beam y=5
        beam_y = 5 if lantern_x is not None else 0
        for x in range(valid_x0 + 2, valid_x1 - 1):
            hx = rgb_hex(opx[x, beam_y])
            if hx in ("#817c8c", "#9f97a8", "#646473"):
                if (x - 2 * f) % 16 in (0, 1):
                    px[x, beam_y] = hex_rgba("#cdc9de") if hx == "#9f97a8" else hex_rgba("#9f97a8")

        # (B) Hanging red chochin lantern on rib segments (y=8..14)
        if lantern_x is not None:
            _pulse_arcade_lantern(px, opx, lantern_x[0], lantern_x[1], 8, 14, t)

        # (C) Hanging blue street banners on rib segments (y=7..15)
        for b_idx, (bx0, bx1) in enumerate(banners_x):
            _ripple_arcade_banner(px, opx, bx0, bx1, 7, 15, t, phase_shift=0.35 * b_idx)

        frames.append(im)
    return frames


def anim_arcade_roof_4(orig: Image.Image, N: int):
    return _anim_arcade_roof(orig, N, valid_x0=0, valid_x1=63)


def anim_arcade_roof_4_rib(orig: Image.Image, N: int):
    return _anim_arcade_roof(
        orig, N, valid_x0=0, valid_x1=63, lantern_x=(28, 36), banners_x=[(9, 15), (49, 55)]
    )


def anim_arcade_roof_5(orig: Image.Image, N: int):
    # tiles = [-1, 15876, 15877, 15878, -1] -> strict valid range x=16..63
    return _anim_arcade_roof(orig, N, valid_x0=16, valid_x1=63)


def anim_arcade_roof_5_rib(orig: Image.Image, N: int):
    # tiles = [-1, 15881, 15882, 15883, 15884] -> strict valid range x=16..79
    return _anim_arcade_roof(
        orig, N, valid_x0=16, valid_x1=79, lantern_x=(36, 44), banners_x=[(65, 71)]
    )


# ---------------------------------------------------------------------------
# 12. jp_city__jp-c-in-am-arcade-back (16x32, 8f, 8fps, neon_holo_signal)
# ---------------------------------------------------------------------------
def anim_c_arcade_back(orig: Image.Image, N: int):
    """
    Modern candy arcade cabinet rear view (16x32, 8f):
      - Dual-side pink (x=3, y=4..6) & cyan-mint (x=12, y=4..6) LED marquee accent chase
        + backlit white marquee top glow (x=4..11, y=3..5).
      - Subtle CRT/PCB combat flash peeking through rear cooling vents (x=4..6 & 9..11, y=11,13).
      - PSU diagnostic green LED heartbeat at (8, 25) & cooling fan grille rotation at (9..11, 24..25).
    """
    PINK_RAMP = [hex_rgba("#9a4a66"), hex_rgba("#c47088"), hex_rgba("#e09aa8"), hex_rgba("#fce0e8")]
    CYAN_RAMP = [hex_rgba("#266e68"), hex_rgba("#3c9888"), hex_rgba("#6cbca0"), hex_rgba("#c6f6e4")]
    VENT_GLOW = [hex_rgba("#30303f"), hex_rgba("#38425e"), hex_rgba("#465c80"), hex_rgba("#3b6b78")]
    LED_GRN = [hex_rgba("#3c9858"), hex_rgba("#68bc74"), hex_rgba("#a4e8b0")]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Dual side marquee LED strips (x=3 pink, x=12 cyan) upward chase
        for y in range(4, 7):
            base_i = 2 if y == 4 else 1
            d_l = periodic_wave_delta((6 - y) / 3.0, t)
            d_r = periodic_wave_delta((6 - y) / 3.0 + 0.5, t)
            px[3, y] = PINK_RAMP[clamp_int(base_i + int(round(1.35 * d_l)), 0, 3)]
            px[12, y] = CYAN_RAMP[clamp_int(base_i + int(round(1.35 * d_r)), 0, 3)]

        # Top backlit header sheen sweep (x=4..11, y=4..5)
        gleam_x = 4 + f  # sweeps x=5..11 across f=1..7
        if 4 <= gleam_x <= 11:
            px[gleam_x, 4] = hex_rgba("#fcfaf4")
            px[gleam_x, 5] = hex_rgba("#fcfaf4")
            if gleam_x - 1 >= 4:
                px[gleam_x - 1, 5] = hex_rgba("#f2eeea")

        # (B) Rear louver vents (y=11, 13 at x=4..6 and x=9..11) subtle internal glow
        v_idx = [0, 1, 2, 3, 2, 1, 2, 1][f]
        for vy in (11, 13):
            for vx in (4, 5, 6, 9, 10, 11):
                if (vx + vy + f) % 3 != 0:
                    px[vx, vy] = VENT_GLOW[v_idx]

        # (C) PSU green LED (8, 25) & rear fan grille (x=9..11, y=24..25)
        px[8, 25] = LED_GRN[2 if f in (3, 4) else (0 if f in (1, 7) else 1)]
        fan_pts = [(9, 24), (10, 24), (10, 25), (9, 25)]
        px[fan_pts[f % 4][0], fan_pts[f % 4][1]] = hex_rgba("#30303f")
        px[fan_pts[(f + 2) % 4][0], fan_pts[(f + 2) % 4][1]] = hex_rgba("#484a58")

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 13. jp_city__jp-c-subway-vending (32x48, 8f, 8fps, neon_holo_signal)
# ---------------------------------------------------------------------------
def anim_c_subway_vending(orig: Image.Image, N: int):
    """
    Modern subway platform drink vending machine (32x48, 8f):
      - Smooth diagonal LED showcase reflection sweeping across the 3 drink shelves (x=6..20, y=12..27).
      - Sequential attract-mode button chase across cold (y=17, 23) & hot (y=29) selection rails.
      - Right-side Suica/IC card touch screen (x=23..24, y=16..19) contactless wave & status LEDs.
      - Bottom pickup bin blue welcome light pulse (x=7..19, y=37).
    """
    opx = orig.load()
    BTN_GROUPS_X = [(6, 7), (9, 10), (12, 13), (15, 16), (18, 19)]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Diagonal LED glass sheen across drink display window (x=6..20, y=12..27)
        band = 2 + int(round(f * 3.4))  # sweeps diag 5..26 across f=1..7
        for y in range(12, 28):
            if y in (17, 23):
                continue  # button rails handled below
            for x in range(6, 21):
                diag = (x - 6) + (y - 12)
                dist = abs(diag - band)
                hx = rgb_hex(opx[x, y])
                if dist == 0:
                    if hx in ("#faf3dc", "#f2e8c4", "#e4d6a8"):
                        px[x, y] = hex_rgba("#fcfaf4")
                    elif hx in ("#6c98cc", "#5490a8", "#86b8c8"):
                        px[x, y] = hex_rgba("#eef2f2")
                    elif hx in ("#d86a44", "#e8a448", "#ecd060"):
                        px[x, y] = hex_rgba("#f8eca0")
                    elif hx in ("#68bc74", "#3c9858"):
                        px[x, y] = hex_rgba("#a0dca0")
                elif dist == 1 and hx in ("#f2e8c4", "#e4d6a8"):
                    px[x, y] = hex_rgba("#faf3dc")

        # (B) Attract-mode selection button wave along y=17 (cold), y=23 (cold), y=29 (hot+cold)
        active_col = f % 5
        active_col_2 = (f + 2) % 5
        for c_i, (bx0, bx1) in enumerate(BTN_GROUPS_X):
            if c_i == active_col:
                px[bx0, 17] = hex_rgba("#eef2f2")
                px[bx1, 17] = hex_rgba("#86b8c8")
                px[bx0, 29] = hex_rgba("#fcfaf4") if c_i < 4 else hex_rgba("#eef2f2")
                px[bx1, 29] = hex_rgba("#f8eca0") if c_i < 4 else hex_rgba("#86b8c8")
            if c_i == active_col_2:
                px[bx0, 23] = hex_rgba("#eef2f2")
                px[bx1, 23] = hex_rgba("#86b8c8")

        # (C) IC card / LCD touch reader wave (x=23..24, y=16..19) & status LEDs (23..24, 13) & (23, 22)
        ic_scan_y = 16 + (f % 4)
        for y in range(16, 20):
            for x in (23, 24):
                if y == ic_scan_y:
                    px[x, y] = hex_rgba("#fcfaf4") if x == 24 else hex_rgba("#a0dca0")
                elif y == 16 + ((f + 1) % 4):
                    px[x, y] = hex_rgba("#a0dca0")
                else:
                    px[x, y] = hex_rgba("#6cbca0") if (x + y + f) % 2 == 0 else hex_rgba("#3c9858")

        # Status LEDs at (23, 13) green, (24, 13) yellow, (23, 22) coin ready
        if f % 2 == 1:
            px[23, 13] = hex_rgba("#a0dca0")
            px[24, 13] = hex_rgba("#f8eca0")
        else:
            px[23, 22] = hex_rgba("#a0dca0")

        # (D) Bottom pickup slot LED bar (y=37, x=7..19) center-outward pulse
        for x in range(7, 20):
            phi = abs(x - 13.0) / 7.0
            d = periodic_wave_delta(phi, t)
            if d > 0.55:
                px[x, 37] = hex_rgba("#86b8c8")
            elif d < -0.65:
                px[x, 37] = hex_rgba("#4470b0")

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 14. jp_city__jp-c-tram-ped-signal (16x48, 8f, 8fps, neon_holo_signal)
# ---------------------------------------------------------------------------
def anim_c_tram_ped_signal(orig: Image.Image, N: int):
    """
    Modern pedestrian crossing signal with yellow push-button box (16x48, 8f):
      - Upper Red box (x=4..9, y=5..10) & Lower Mint-Green box (x=4..9, y=14..20)
        plus wait-button LED at (6, 33).
      - Cycles cleanly from f=0 dual-lit transition -> Red STOP (f=1..2) -> Green WALK
        with alternating leg stride (f=3..5) -> Green clearance blink (f=6) -> pre-transition (f=7).
    """
    RED_DARK_BG = hex_rgba("#2c1024")
    RED_DIM_STENCIL = hex_rgba("#4e1828")
    RED_RIM = hex_rgba("#701c2c")
    RED_MID = hex_rgba("#b84434")
    RED_BRIGHT = hex_rgba("#d86a44")
    RED_SOFT = hex_rgba("#ee9a6a")
    RED_CORE = hex_rgba("#f8eca0")

    GRN_DARK_BG = hex_rgba("#0c2a34")
    GRN_DIM_BG = hex_rgba("#144a50")
    GRN_DIM_STENCIL = hex_rgba("#1d5e63")
    GRN_MID = hex_rgba("#3c9888")
    GRN_BRIGHT = hex_rgba("#6cbca0")
    GRN_CORE = hex_rgba("#a4dcc0")
    GRN_HOT = hex_rgba("#eef2f2")

    RED_MAN_PTS = [
        (6, 6), (7, 6),
        (5, 7), (6, 7), (7, 7), (8, 7),
        (5, 8), (6, 8), (7, 8), (8, 8),
        (6, 9), (7, 9),
        (6, 10), (7, 10),
    ]

    WALK_STRIDE_A = [
        (6, 14), (7, 14),
        (6, 15), (7, 15),
        (5, 16), (6, 16), (7, 16), (8, 16),
        (4, 17), (6, 17), (7, 17), (8, 17),
        (5, 18), (7, 18), (8, 18),
        (5, 19), (8, 19),
        (4, 20), (9, 20),
    ]
    WALK_STRIDE_B = [
        (6, 14), (7, 14),
        (6, 15), (7, 15),
        (6, 16), (7, 16),
        (5, 17), (6, 17), (7, 17),
        (6, 18), (7, 18),
        (6, 19), (7, 19),
        (5, 20), (8, 20),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()

        if f in (1, 2):
            # STOP phase: Red standing figure glowing brightly, Green figure unlit, Wait LED lit
            for y in range(5, 11):
                for x in range(4, 10):
                    px[x, y] = RED_RIM
            for (rx, ry) in RED_MAN_PTS:
                if ry == 7 and rx in (6, 7):
                    px[rx, ry] = RED_CORE if f == 1 else RED_SOFT
                elif ry in (6, 8):
                    px[rx, ry] = RED_SOFT if f == 1 else RED_BRIGHT
                else:
                    px[rx, ry] = RED_BRIGHT if ry == 9 else RED_MID
            px[4, 5] = RED_BRIGHT if f == 1 else RED_CORE

            for y in range(14, 21):
                for x in range(4, 10):
                    px[x, y] = GRN_DARK_BG
            for (gx, gy) in WALK_STRIDE_A:
                px[gx, gy] = GRN_DIM_STENCIL

            # Push-button "WAIT" LED glowing
            px[6, 33] = RED_CORE if f == 1 else RED_SOFT

        elif f in (3, 4, 5):
            # WALK phase: Red unlit, Green animated walking stride!
            for y in range(5, 11):
                for x in range(4, 10):
                    px[x, y] = RED_DARK_BG
            for (rx, ry) in RED_MAN_PTS:
                px[rx, ry] = RED_DIM_STENCIL

            for y in range(14, 21):
                for x in range(4, 10):
                    px[x, y] = GRN_DIM_BG
            pose = WALK_STRIDE_A if f in (3, 5) else WALK_STRIDE_B
            for (gx, gy) in pose:
                if gy in (14, 15):
                    px[gx, gy] = GRN_HOT if f == 3 else GRN_CORE
                elif gy in (16, 17):
                    px[gx, gy] = GRN_CORE
                else:
                    px[gx, gy] = GRN_BRIGHT
            # Button wait LED off during walk
            px[6, 33] = hex_rgba("#201e30")

        elif f == 6:
            # WALK clearance blink (dimmer teal stride B) + wait button waking
            for y in range(5, 11):
                for x in range(4, 10):
                    px[x, y] = RED_DARK_BG
            for (rx, ry) in RED_MAN_PTS:
                px[rx, ry] = RED_DIM_STENCIL

            for y in range(14, 21):
                for x in range(4, 10):
                    px[x, y] = GRN_DARK_BG
            for (gx, gy) in WALK_STRIDE_B:
                px[gx, gy] = GRN_MID if gy <= 17 else GRN_DIM_BG
            px[6, 33] = hex_rgba("#8e2a30")

        else:  # f == 7: pre-transition warming into f=0
            for y in range(5, 11):
                for x in range(4, 10):
                    px[x, y] = RED_RIM
            for (rx, ry) in RED_MAN_PTS:
                px[rx, ry] = RED_BRIGHT if ry <= 8 else RED_MID
            for y in range(14, 21):
                for x in range(4, 10):
                    px[x, y] = GRN_DIM_BG
            for (gx, gy) in WALK_STRIDE_A:
                px[gx, gy] = GRN_BRIGHT if gy <= 17 else GRN_MID
            px[6, 33] = RED_MID

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 15. jp_city__jp-in-am-arcade-back (16x32, 8f, 8fps, neon_holo_signal)
# ---------------------------------------------------------------------------
def anim_in_arcade_back(orig: Image.Image, N: int):
    """
    Classic Astro-style arcade cabinet rear view (16x32, 8f):
      - Smooth cyan neon marquee wave along y=12 (x=1..14) with synchronized
        fluorescent reflection on top lightbox (y=9..11) and bevel (y=13).
      - Internal CRT battle-flash glow pulsing softly inside rear louver vents (x=5..10, y=18, 20).
    """
    CYAN_RAMP = [
        hex_rgba("#249aa8"),
        hex_rgba("#43d1e0"),
        hex_rgba("#89f3ff"),
        hex_rgba("#f6f1fc"),
    ]
    VENT_RAMP = [
        hex_rgba("#464452"),
        hex_rgba("#42546e"),
        hex_rgba("#486e8c"),
        hex_rgba("#5a5078"),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Traveling cyan neon tube wave on y=12 (x=1..14, exact 7px half-span -> 2 crests)
        for x in range(1, 15):
            phi = (x - 1) / 7.0
            delta = periodic_wave_delta(phi, t)
            c_idx = clamp_int(1 + int(round(1.35 * delta)), 0, 3)
            px[x, 12] = CYAN_RAMP[c_idx]
            if c_idx == 3:
                px[x, 10] = hex_rgba("#f6f1fc")
                px[x, 13] = hex_rgba("#cdc9de")
            elif c_idx == 0:
                px[x, 11] = hex_rgba("#e6e2f0")

        # (B) Rear CRT/PCB glow peeking through cooling vents (x=5..10, y=18, 20)
        for vy in (18, 20):
            for vx in range(5, 11):
                wave = periodic_wave_delta((vx - 5) / 6.0 + (0.25 if vy == 20 else 0.0), t)
                if wave > 0.45:
                    px[vx, vy] = VENT_RAMP[2]
                elif wave > 0.05:
                    px[vx, vy] = VENT_RAMP[1]
                elif wave < -0.55:
                    px[vx, vy] = VENT_RAMP[3]

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 16. jp_city__jp-in-am-arcade-n (16x32, 8f, 8fps, neon_holo_signal)
# ---------------------------------------------------------------------------
def anim_in_arcade_n(orig: Image.Image, N: int):
    """
    Classic arcade cabinet front/screen view (16x32, 8f):
      - Live 8-frame mini fighting game exchange on the CRT screen (x=2..13, y=16..21):
        1P (white/blue gi) & 2P (red/coral gi) trade a fireball, hit-spark, HP bar flash,
        dash counter, and neutral footsies, looping cleanly back to f=0!
      - Top cyan/blue marquee glow wave (y=12..13, x=1..14).
      - Control-panel button inputs (y=24) & coin-door slot LEDs (y=28).
    """
    SKY = hex_rgba("#4f80d6")
    HORIZON = hex_rgba("#6352a8")
    P1_WHITE = hex_rgba("#f6f1fc")
    P1_BLUE = hex_rgba("#7b9cf7")
    P2_LIGHT = hex_rgba("#f78175")
    P2_RED = hex_rgba("#db4d4a")
    HP_YEL = hex_rgba("#ffe26e")
    SPARK_C = hex_rgba("#89f3ff")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Top marquee neon shimmer (y=12..13, x=1..14)
        for x in range(1, 15):
            d = periodic_wave_delta((x - 1) / 7.0, t)
            if d > 0.65:
                px[x, 12] = SPARK_C
                if 3 <= x <= 12:
                    px[x, 13] = P1_WHITE
            elif d < -0.65:
                px[x, 12] = SKY
                if 3 <= x <= 12:
                    px[x, 13] = P1_BLUE

        # (B) Reset dynamic CRT battle stage zone (x=2..13, y=16..19; floor y=20..21 stays green)
        for x in range(2, 14):
            px[x, 16] = SKY
            px[x, 17] = SKY
            px[x, 18] = SKY
            px[x, 19] = HORIZON
        # Default HP bars on y=16: 1P (x=3..6 yellow), 2P (x=9..12 coral)
        for x in range(3, 7):
            px[x, 16] = HP_YEL
        for x in range(9, 13):
            px[x, 16] = P2_LIGHT

        if f == 1:
            # 1P lunges & fires cyan-white fireball across mid-screen
            px[4, 17], px[4, 18] = P1_WHITE, P1_BLUE
            px[3, 19], px[5, 19] = P1_BLUE, P1_BLUE
            px[7, 18], px[8, 18] = SPARK_C, P1_WHITE
            px[10, 17], px[11, 17] = P2_LIGHT, P2_RED
            px[10, 18], px[11, 18] = P2_RED, P2_RED
            px[10, 19], px[11, 19] = P2_RED, P2_RED
        elif f == 2:
            # Fireball impacts 2P with bright hit-spark! 2P recoils right, HP bar flashes
            px[4, 18], px[5, 18] = P1_WHITE, P1_BLUE
            px[4, 19], px[5, 19] = P1_BLUE, P1_BLUE
            px[9, 17], px[10, 17], px[9, 18] = HP_YEL, P1_WHITE, SPARK_C
            px[11, 17], px[11, 18], px[12, 18] = P2_LIGHT, P2_RED, P2_RED
            px[11, 19], px[12, 19] = P2_RED, P2_RED
            px[12, 16] = P1_WHITE  # HP bar hit flash
        elif f == 3:
            # 2P recovers & charges red counter; 1P in guard stance
            px[3, 18], px[4, 18] = P1_WHITE, P1_BLUE
            px[3, 19], px[4, 19] = P1_BLUE, P1_BLUE
            px[10, 17], px[11, 17] = P2_LIGHT, P2_RED
            px[9, 18], px[10, 18], px[11, 18] = HP_YEL, P2_RED, P2_RED
            px[10, 19], px[11, 19] = P2_RED, P2_RED
            px[12, 16] = P2_RED
        elif f == 4:
            # 2P dashes in (x=8..9) with flaming punch!
            px[3, 17], px[3, 18], px[4, 18] = P1_WHITE, P1_BLUE, P1_WHITE
            px[3, 19], px[4, 19] = P1_BLUE, P1_BLUE
            px[6, 17], px[7, 17] = HP_YEL, P2_LIGHT
            px[8, 17], px[9, 17] = P2_LIGHT, P2_RED
            px[8, 18], px[9, 18] = P2_RED, P2_RED
            px[8, 19], px[10, 19] = P2_RED, P2_RED
            px[12, 16] = P2_RED
        elif f == 5:
            # Center clash spark at x=6..7!
            px[4, 17], px[4, 18], px[5, 18] = P1_WHITE, P1_BLUE, SPARK_C
            px[4, 19], px[5, 19] = P1_BLUE, P1_BLUE
            px[6, 17], px[7, 18], px[7, 17] = P1_WHITE, HP_YEL, SPARK_C
            px[9, 17], px[10, 17] = P2_LIGHT, P2_RED
            px[9, 18], px[10, 18] = P2_RED, P2_RED
            px[9, 19], px[10, 19] = P2_RED, P2_RED
            px[6, 16] = P1_WHITE  # 1P HP flash
        elif f == 6:
            # Fighters reset spacing; 1P charges ki at (5..6, 18)
            px[3, 18], px[4, 18] = P1_WHITE, P1_BLUE
            px[3, 19], px[4, 19] = P1_BLUE, P1_BLUE
            px[5, 18], px[6, 18] = SPARK_C, P1_WHITE
            px[10, 17], px[11, 17] = P2_LIGHT, P2_RED
            px[10, 18], px[11, 18] = P2_RED, P2_RED
            px[10, 19], px[11, 19] = P2_RED, P2_RED
        else:  # f == 7: leads directly into f=0 positions
            px[4, 18], px[5, 18] = P1_WHITE, P1_BLUE
            px[4, 19], px[5, 19] = P1_BLUE, P1_BLUE
            px[6, 18], px[7, 17] = HP_YEL, SPARK_C
            px[10, 17], px[11, 17] = P2_LIGHT, P2_RED
            px[10, 18], px[11, 18] = P2_RED, P2_RED
            px[10, 19], px[11, 19] = P2_RED, P2_RED

        # (C) Control panel arcade buttons twinkle (y=24: x=8, 10, 12) & joystick shift (x=3..4, y=23)
        btn_xs = (8, 10, 12)
        px[btn_xs[f % 3], 24] = P1_WHITE
        if f in (2, 4, 6):
            px[3, 23], px[4, 23] = P2_RED, P2_LIGHT
        if f == 4:
            px[6, 28] = P1_WHITE

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 17. jp_city__jp-in-am-neon-sign (16x32, 8f, 8fps, neon_holo_signal)
# ---------------------------------------------------------------------------
def anim_in_neon_sign(orig: Image.Image, N: int):
    """
    Wall neon sign with pink star (y=3..15) & cyan lightning bolt (y=16..27) + 4 yellow sparkles:
      - Zero crude on/off blinking!
      - Smooth rotational plasma wave orbiting around the 5 points of the pink neon star.
      - High-speed downward electric surge racing from top to bottom of the cyan lightning bolt.
      - Staggered 4-phase golden star-twinkle across the 4 accent dots.
    """
    opx = orig.load()
    STAR_RAMP = [
        hex_rgba("#751654"),
        hex_rgba("#9e2070"),
        hex_rgba("#cf4ca0"),
        hex_rgba("#ff89d4"),
        hex_rgba("#ffc4ec"),
        hex_rgba("#f6f1fc"),
    ]
    BOLT_RAMP = [
        hex_rgba("#166873"),
        hex_rgba("#20919e"),
        hex_rgba("#4ad0de"),
        hex_rgba("#89f3ff"),
        hex_rgba("#dcffff"),
        hex_rgba("#f6f1fc"),
    ]
    SPARK_RAMP = [
        hex_rgba("#8c7338"),
        hex_rgba("#c9a84e"),
        hex_rgba("#ffe26e"),
        hex_rgba("#fff6c4"),
    ]
    SPARKLES = [(3, 4), (13, 15), (3, 24), (12, 27)]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Pink neon star (y=3..15, x=2..13) orbital plasma current around center (7.5, 9.2)
        for y in range(3, 16):
            for x in range(2, 14):
                hx = rgb_hex(opx[x, y])
                if hx in ("#9e2070", "#ff89d4"):
                    idx0 = 1 if hx == "#9e2070" else 3
                    ang_u = (math.atan2(y - 9.2, x - 7.5) / TWO_PI) % 1.0
                    delta = periodic_wave_delta(ang_u, t)
                    ni = clamp_int(idx0 + int(round(1.45 * delta)), 0, 5 if hx == "#ff89d4" else 3)
                    px[x, y] = STAR_RAMP[ni]

        # (B) Cyan neon lightning bolt (y=16..27, x=5..11) downward electric surge
        for y in range(16, 28):
            phi = (y - 16) / 7.5
            delta = periodic_wave_delta(phi, t)
            for x in range(5, 12):
                hx = rgb_hex(opx[x, y])
                if hx in ("#20919e", "#89f3ff"):
                    idx0 = 1 if hx == "#20919e" else 3
                    ni = clamp_int(idx0 + int(round(1.55 * delta)), 0, 5 if hx == "#89f3ff" else 3)
                    px[x, y] = BOLT_RAMP[ni]

        # (C) Staggered 4-point golden sparkles
        for s_i, (sx, sy) in enumerate(SPARKLES):
            ph = (f + 2 * s_i) % N
            if ph == 1:
                px[sx, sy] = SPARK_RAMP[3]
                # Delicate 1px warm cross-glint on dark plaque bg #1a1226
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if rgb_hex(opx[sx + dx, sy + dy]) == "#1a1226":
                        px[sx + dx, sy + dy] = hex_rgba("#52402c")
            elif ph in (0, 2):
                px[sx, sy] = SPARK_RAMP[2]
            elif ph in (3, 7):
                px[sx, sy] = SPARK_RAMP[1]
            else:
                px[sx, sy] = SPARK_RAMP[0]

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 18. jp_city__jp-in-fd-ticket-machine (16x32, 8f, 8fps, neon_holo_signal)
# ---------------------------------------------------------------------------
def anim_ticket_machine(orig: Image.Image, N: int):
    """
    Ramen shop meal-ticket vending machine (食券機, 16x32, 8f):
      - Smooth diagonal attract-mode LED luminance wave gliding across all 24 meal buttons
        (6 rows y=6,8,10,12,14,16 x 4 cols x=4,6,8,10).
      - Bill insertion slot ready-guide LED sweep (x=5..10, y=21).
      - Illuminated top header sheen (y=3) & ticket-dispense bay overhead light (y=26..28).
    """
    opx = orig.load()
    WHITE_HOT = hex_rgba("#f6f1fc")
    DARK_DIM = hex_rgba("#2c2538")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Top fluorescent header sheen (y=3, x=2..13)
        for x in range(2, 14):
            d = periodic_wave_delta((x - 2) / 12.0, t)
            if d > 0.55:
                px[x, 3] = WHITE_HOT
            elif d < -0.65:
                px[x, 3] = hex_rgba("#cdc9de")

        # (B) Smooth diagonal LED wave across 4x6 meal-ticket button matrix
        for r_i, by in enumerate((6, 8, 10, 12, 14, 16)):
            for c_i, bx in enumerate((4, 6, 8, 10)):
                orig_c = opx[bx, by]
                phi = (c_i * 0.19 + r_i * 0.14)
                delta = periodic_wave_delta(phi, t)
                if delta > 0.45:
                    px[bx, by] = lerp_rgb(orig_c, WHITE_HOT, min(0.75, (delta - 0.3) * 0.65))
                elif delta < -0.45:
                    px[bx, by] = lerp_rgb(orig_c, DARK_DIM, min(0.35, (-delta - 0.3) * 0.3))

        # (C) Bill-slot emerald guide LED sweeping across x=5..10, y=21
        if 1 <= f <= 6:
            gx = 4 + f  # x=5..10
            px[gx, 21] = hex_rgba("#53c776")
            if gx - 1 >= 5:
                px[gx - 1, 21] = hex_rgba("#285240")
        else:  # f == 7: gentle fade at right end before f=0
            px[10, 21] = hex_rgba("#285240")

        # (D) Ticket dispense chute LED illumination on white ticket (x=6..9, y=27..28)
        if f in (3, 4, 5):
            for x in range(6, 10):
                px[x, 26] = hex_rgba("#666775") if f == 4 else hex_rgba("#504f5c")
                px[x, 28] = WHITE_HOT if f == 4 else hex_rgba("#e6e2f0")

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 19. jp_city__jp-in-hp-monitor-cart (16x32, 8f, 8fps, neon_holo_signal)
# ---------------------------------------------------------------------------
def anim_monitor_cart(orig: Image.Image, N: int):
    """
    Hospital patient vital-signs monitor cart (16x32, 8f):
      - Crisp green phosphor ECG / QRS heartbeat trace sweeping left-to-right across the
        screen (x=3..12, y=5..8) with phosphor persistence trail, returning cleanly to
        the resting baseline at f=0!
      - Synchronized cyan-blue SpO2/pulse indicator blip at (9..10, 4) & bezel LED glint.
    """
    opx = orig.load()
    HEAD = hex_rgba("#9ef7ad")      # bright phosphor cursor head
    TRAIL_1 = hex_rgba("#53c776")   # bright emerald trail
    TRAIL_2 = hex_rgba("#2e9963")   # mid green persistence
    TRAIL_3 = hex_rgba("#286b52")   # fading phosphor

    # ECG waveform y-coordinate across x=3..12:
    # Flat at x=3..4 (y=7), P-wave/R-peak at x=5(y=6), x=6(y=4), S-dip at x=7(y=8),
    # baseline x=8(y=7), T-wave at x=9(y=6), flat x=10..12(y=7).
    ECG_Y = {
        3: 7,
        4: 7,
        5: 6,
        6: 5,
        7: 8,
        8: 7,
        9: 6,
        10: 7,
        11: 7,
        12: 7,
    }
    # Cursor x position for frames f=1..7 (sweeps across 10px screen and exits cleanly into f=0)
    CURSOR_X = [None, 4, 6, 7, 9, 11, 12, 14]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()

        cx = CURSOR_X[f]
        for x in range(3, 13):
            dist = cx - x
            wy = ECG_Y[x]
            if dist == 0:
                px[x, wy] = HEAD
                # Connect steep R->S vertical segment between x=6(y=5) and x=7(y=8)
                if x == 7:
                    px[7, 6] = TRAIL_1
                    px[7, 7] = TRAIL_1
            elif dist == 1:
                px[x, wy] = TRAIL_1
                if x == 7:
                    px[7, 6] = TRAIL_2
                    px[7, 7] = TRAIL_2
            elif dist in (2, 3):
                px[x, wy] = TRAIL_2
                if x == 7 and dist == 2:
                    px[7, 6] = TRAIL_3
            elif dist == 4:
                px[x, wy] = TRAIL_3

            # Dim resting baseline slightly right ahead of sweep bar (classic medical monitor erase bar)
            if -2 <= dist <= -1 and rgb_hex(opx[x, 7]) == "#344f46":
                px[x, 7] = hex_rgba("#2b2a33")

        # SpO2 / heart-rate cyan indicator blip at (9, 4) synced with QRS peak (f=2..4)
        if f == 2:
            px[9, 4] = hex_rgba("#89f3ff")
            px[10, 4] = hex_rgba("#4a7387")
        elif f == 3:
            px[9, 4] = hex_rgba("#62a8bd")
        elif f in (5, 6):
            px[9, 4] = hex_rgba("#39536b")

        # Subtle power LED on lower right monitor bezel (12, 11)
        if f in (2, 3, 4):
            px[12, 11] = hex_rgba("#53c776") if f == 3 else hex_rgba("#344f46")

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# Dispatch & Sanitization (Binary Alpha, Zero New #000000, Strict -1 Tile Guard)
# ---------------------------------------------------------------------------
DISPATCH = {
    "jp_city__jp-st-fountain--alley": anim_st_fountain_alley,
    "jp_city__jp-inaka-waterwheel-mill": anim_waterwheel_mill,
    "jp_city__jp-in-fd-noodle-boiler": anim_noodle_boiler,
    "jp_city__jp-in-hp-boiler": anim_hp_boiler,
    "jp_city__jp-in-ox-water-boiler": anim_ox_water_boiler,
    "jp_city__jp-arcade-gate-4": anim_arcade_gate_4,
    "jp_city__jp-arcade-gate-5": anim_arcade_gate_5,
    "jp_city__jp-arcade-roof-4": anim_arcade_roof_4,
    "jp_city__jp-arcade-roof-4-rib": anim_arcade_roof_4_rib,
    "jp_city__jp-arcade-roof-5": anim_arcade_roof_5,
    "jp_city__jp-arcade-roof-5-rib": anim_arcade_roof_5_rib,
    "jp_city__jp-c-in-am-arcade-back": anim_c_arcade_back,
    "jp_city__jp-c-subway-vending": anim_c_subway_vending,
    "jp_city__jp-c-tram-ped-signal": anim_c_tram_ped_signal,
    "jp_city__jp-in-am-arcade-back": anim_in_arcade_back,
    "jp_city__jp-in-am-arcade-n": anim_in_arcade_n,
    "jp_city__jp-in-am-neon-sign": anim_in_neon_sign,
    "jp_city__jp-in-fd-ticket-machine": anim_ticket_machine,
    "jp_city__jp-in-hp-monitor-cart": anim_monitor_cart,
}


def sanitize_frame(fr: Image.Image, orig: Image.Image, item: dict) -> Image.Image:
    """
    Enforce:
      1. Multi-tile -1 empty cells remain strictly (0, 0, 0, 0).
      2. Binary alpha only (0 or 255).
      3. Zero newly introduced #000000 pixels.
    """
    W, H = fr.size
    px = fr.load()
    opx = orig.load()
    ts = item.get("tileSize", 16)
    tw = item["w"]
    th = item["h"]
    tiles = item.get("tiles", [])

    # Clear any -1 empty tile cells unconditionally
    for idx, tid in enumerate(tiles):
        if tid == -1:
            tx = (idx % tw) * ts
            ty = (idx // tw) * ts
            for y in range(ty, min(H, ty + ts)):
                for x in range(tx, min(W, tx + ts)):
                    px[x, y] = (0, 0, 0, 0)

    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            if a < 128:
                px[x, y] = (0, 0, 0, 0)
            else:
                if r == 0 and g == 0 and b == 0:
                    or_, og, ob, oa = opx[x, y]
                    if not (oa == 255 and or_ == 0 and og == 0 and ob == 0):
                        r, g, b = 16, 10, 26  # #100a1a safe deep outline
                px[x, y] = (r, g, b, 255)
    return fr


def main():
    here = Path(__file__).resolve().parent
    manifest_path = here / "wave2_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    generated = 0
    for item in manifest["items"]:
        slug = item["slug"]
        N = item["frames"]
        orig = Image.open(item["origPng"]).convert("RGBA")
        W, H = orig.size

        if slug not in DISPATCH:
            raise KeyError(f"Missing animator for {slug}")

        frames = DISPATCH[slug](orig, N)
        assert len(frames) == N, f"{slug}: expected {N} frames, got {len(frames)}"

        # Frame 0 must be byte-for-byte identical to origPng
        frames[0] = orig.copy()
        for fi in range(1, N):
            sanitize_frame(frames[fi], orig, item)

        strip = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
        strip.paste(frames[0], (0, 0))
        for fi in range(1, N):
            strip.paste(frames[fi], (fi * W, 0))

        out_path = Path(item["stripPng"])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        strip.save(out_path, format="PNG")
        generated += 1
        print(f"[{generated:02d}/{len(manifest['items'])}] {slug} -> {out_path.name} ({W * N}x{H}, {N}f)")


if __name__ == "__main__":
    main()
