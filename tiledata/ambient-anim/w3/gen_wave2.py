#!/usr/bin/env python3
"""
Carbon Pixel-Art Animator — Worker W3 Wave 2 (20 assets)
Themes: Pirate Isles · Sengoku/Edo · Murim Wuxia · Gothic Manor · Prehistoric

Rules enforced:
  - Frame 0 is 100% byte-identical to origPng.
  - Binary alpha only (0 or 255).
  - Zero newly introduced pure black (#000000) pixels.
  - Multi-tile `-1` empty cells are strictly preserved as 100% transparent.
  - Localized, physically grounded looping animations parameterized by t = f / N (8f / 12f).
  - Palette-locked / palette-harmonious color ramps per sprite.
"""

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
MANIFEST_PATH = HERE / "wave2_manifest.json"

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        r, g, b = 12, 12, 18
    return (r, g, b, 255)


def safe_set(px, W: int, H: int, x: int, y: int, c: tuple[int, int, int, int]):
    if 0 <= x < W and 0 <= y < H:
        if c[3] == 0:
            px[x, y] = TRANSPARENT
        else:
            r, g, b = c[0], c[1], c[2]
            if r == 0 and g == 0 and b == 0:
                r, g, b = 12, 12, 18
            px[x, y] = (r, g, b, 255)


def pick_ramp(ramp: list[tuple[int, int, int, int]], v: float) -> tuple[int, int, int, int]:
    v = max(0.0, min(0.9999, v))
    return ramp[int(v * len(ramp))]


# =============================================================================
# 00. sengoku_edo__se-in-lantern-hang (16x32, 8f) — Pendulum sway & inner candle
# =============================================================================
def anim_se_lantern_hang(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    RIB = hex_to_rgba("#992918")
    RED_DEEP = hex_to_rgba("#c03b1f")
    RED_MID = hex_to_rgba("#db5930")
    PEACH = hex_to_rgba("#ec8252")
    WARM_CORE = hex_to_rgba("#f6aa68")
    CAP_WOOD = hex_to_rgba("#4b3131")
    BASE_WOOD = hex_to_rgba("#362325")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        swing = math.sin(ph)  # + right, - left
        candle = 0.5 + 0.5 * math.sin(ph * 2.0 - 0.6)

        fr = orig.copy()
        px = fr.load()

        # Clear hanging lantern region below the bracket hook (y=7..27, keeping post x<=6 at y=7..8)
        for y in range(7, 28):
            x_start = 7 if y <= 8 else 2
            for x in range(x_start, W):
                safe_set(px, W, H, x, y, TRANSPARENT)

        # Hook link at (10, 6) tilts slightly on strong swing
        for y in range(7, 25):
            lever = (y - 6.0) / 18.0
            # Max right shift is +1 (since orig max x is 14 -> 15 <= W-1), max left shift is -2 (at bottom)
            raw_dx = swing * lever * (1.35 if swing >= 0 else 1.85)
            dx = int(round(raw_dx))
            if swing > 0:
                dx = min(1, dx)

            for x in range(5, 15):
                if y <= 8 and x <= 6:
                    continue
                c = opx[x, y]
                if c[3] == 0:
                    continue
                nx = x + dx

                # Modulate internal candle warmth on paper bands (not ribs or wood caps)
                out_c = c
                if c in (PEACH, RED_MID, RED_DEEP) and 10 <= y <= 22:
                    # Inner flame core dances around center-left of lantern
                    flame_cx = 8.6 + 0.6 * math.sin(ph + 0.5)
                    flame_cy = 15.8 - 0.8 * candle
                    dist = math.hypot((x - flame_cx) * 0.9, (y - flame_cy) * 0.55)
                    if dist < 2.1 and candle > 0.52:
                        out_c = WARM_CORE
                    elif dist < 3.4:
                        out_c = PEACH
                    elif dist < 5.1:
                        out_c = RED_MID
                    else:
                        out_c = RED_DEEP

                safe_set(px, W, H, nx, y, out_c)

        # Secondary follow-through tassel cord below bottom cap (y=25..26)
        base_dx = int(round(swing * (1.35 if swing >= 0 else 1.85)))
        if swing > 0:
            base_dx = min(1, base_dx)
        lag_swing = math.sin(ph - 0.85)
        tassel_x = 9 + base_dx + int(round(lag_swing * 0.9))
        tassel_x = max(5, min(14, tassel_x))
        if f in (1, 2, 3, 5, 6, 7):
            safe_set(px, W, H, tassel_x, 25, RIB if f % 2 == 1 else BASE_WOOD)
            if abs(lag_swing) > 0.65:
                safe_set(px, W, H, tassel_x, 26, BASE_WOOD)

        frames.append(fr)
    return frames


# =============================================================================
# 01. sengoku_edo__se-ogv2-nobori-banner-row (48x48, 8f) — Three-banner gust wave
# =============================================================================
def anim_se_nobori_banner_row(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Color ramps for cloth drape shading (dark -> bright)
    RED_RAMP = [
        hex_to_rgba("#3a1030"),
        hex_to_rgba("#641a30"),
        hex_to_rgba("#8e2a30"),
        hex_to_rgba("#b84434"),
        hex_to_rgba("#d86a44"),
        hex_to_rgba("#ee9a6a"),
    ]
    BLUE_RAMP = [
        hex_to_rgba("#0e1030"),
        hex_to_rgba("#181c4c"),
        hex_to_rgba("#262e6c"),
        hex_to_rgba("#3a468c"),
        hex_to_rgba("#5a68a8"),
        hex_to_rgba("#8690c4"),
    ]
    GOLD_RAMP = [
        hex_to_rgba("#7a5420"),
        hex_to_rgba("#aa8024"),
        hex_to_rgba("#d4ac38"),
        hex_to_rgba("#ecd060"),
        hex_to_rgba("#f8eca0"),
    ]
    WHITE_RAMP = [
        hex_to_rgba("#b4b0be"),
        hex_to_rgba("#d0ccd4"),
        hex_to_rgba("#e4e0e2"),
        hex_to_rgba("#f2eeea"),
        hex_to_rgba("#fcfaf4"),
    ]

    all_ramps = [RED_RAMP, BLUE_RAMP, GOLD_RAMP, WHITE_RAMP]
    shade_lookup: dict[tuple[int, int, int, int], tuple[list, int]] = {}
    for rmp in all_ramps:
        for idx, col in enumerate(rmp):
            if col not in shade_lookup:
                shade_lookup[col] = (rmp, idx)

    def shift_shade(c: tuple[int, int, int, int], step: int) -> tuple[int, int, int, int]:
        if step == 0 or c not in shade_lookup:
            return c
        rmp, idx = shade_lookup[c]
        ni = max(0, min(len(rmp) - 1, idx + step))
        return rmp[ni]

    # Banner definitions: (cloth_x_min, cloth_x_max_clear, cloth_y_min, cloth_y_max, phase_offset)
    # Poles are at x=7..8, x=20..21, x=33..34; top crossbars at y=6..7 (L/R) and y=4..5 (M)
    banners = [
        (9, 19, 8, 33, 0.0),     # Left crimson banner (never touches x=20 pole)
        (22, 32, 6, 31, -0.85),  # Middle indigo banner (never touches x=33 pole)
        (35, 46, 8, 33, -1.70),  # Right gold banner (stays within x<=46)
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        for (xmin, xmax_clear, ymin, ymax, poff) in banners:
            # Clear free cloth zone
            for y in range(ymin, ymax + 1):
                for x in range(xmin, xmax_clear + 1):
                    safe_set(px, W, H, x, y, TRANSPARENT)

            for y in range(ymin, ymax + 1):
                vy = (y - ymin) / max(1.0, (ymax - ymin))
                # Traveling wave moving down the banner & toward the fly edge
                row_wave = math.sin(ph + poff - (y - ymin) * 0.30)

                # Horizontal flutter on the trailing half of the cloth (anchored near pole at xmin..xmin+1)
                fly_shift = 0
                if vy > 0.14:
                    if row_wave > 0.48:
                        fly_shift = 1
                    elif row_wave < -0.58:
                        fly_shift = -1

                # Subtle bottom-hem lift on strong upward billow
                src_y = y
                if vy > 0.78 and row_wave > 0.62 and y + 1 <= ymax:
                    src_y = y + 1

                # Copy row from orig with continuous cloth connection (no gap at pole)
                row_pixels = [opx[x, src_y] for x in range(xmin, xmax_clear + 1)]
                last_solid = -1
                for i, c in enumerate(row_pixels):
                    if c[3] > 0:
                        last_solid = i
                if last_solid < 0:
                    continue

                for i in range(last_solid + 1):
                    c = row_pixels[i]
                    if c[3] == 0:
                        continue
                    x = xmin + i
                    local_w = math.sin(ph + poff - (y - ymin) * 0.28 - i * 0.34)
                    step = 1 if local_w > 0.56 else (-1 if local_w < -0.58 else 0)
                    sc = shift_shade(c, step)

                    if fly_shift == 0 or i < 2:
                        tx = x
                    else:
                        tx = min(xmax_clear, max(xmin + 1, x + fly_shift))
                    safe_set(px, W, H, tx, y, sc)

                # Fill any 1px stretch gap at xmin+2 when fly_shift == +1 so cloth never tears
                if fly_shift == 1 and last_solid >= 3 and row_pixels[1][3] > 0:
                    if px[xmin + 2, y][3] == 0:
                        safe_set(px, W, H, xmin + 2, y, shift_shade(row_pixels[2], 0))

        frames.append(fr)
    return frames


# =============================================================================
# 02. gothic_manor__gm-clock (16x48, 8f) — Swinging brass pendulum & glass glint
# =============================================================================
def anim_gm_clock(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    GLASS_BG = hex_to_rgba("#141c2e")
    GLASS_GLINT = hex_to_rgba("#46597c")
    ROD_BRASS = hex_to_rgba("#957436")
    BOB_GOLD = hex_to_rgba("#bf9b4d")
    BOB_BRIGHT = hex_to_rgba("#d6d0d0")
    HUB_RED = hex_to_rgba("#722331")

    # 8-frame harmonic pendulum offset inside cabinet x=4..11, y=21..39
    # f=0: center (bob x=6..9, y=33..36, rod x=8)
    # f=1: mid-right, f=2: apex-right, f=3: mid-right returning,
    # f=4: center-leftward, f=5: mid-left, f=6: apex-left, f=7: mid-left returning
    bob_states = [
        (6, 33, 8, 8),   # f=0 (unused, orig)
        (7, 33, 8, 9),   # f=1 right
        (8, 32, 8, 10),  # f=2 right apex (lifts 1px on arc!)
        (7, 33, 8, 9),   # f=3 returning right
        (6, 33, 8, 7),   # f=4 passing center leftward
        (5, 33, 7, 6),   # f=5 left
        (4, 32, 7, 5),   # f=6 left apex (lifts 1px on arc!)
        (5, 33, 7, 6),   # f=7 returning left
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # Clear interior glass cabinet (x=4..11, y=21..39)
        for y in range(21, 40):
            for x in range(4, 12):
                safe_set(px, W, H, x, y, GLASS_BG)

        bx0, by0, rod_top_x, rod_bot_x = bob_states[f]

        # Draw angled pendulum rod from y=21 down to by0-1
        rod_h = max(1, (by0 - 1) - 21)
        for y in range(21, by0):
            u = (y - 21) / rod_h
            rx = int(round(rod_top_x + (rod_bot_x - rod_top_x) * u))
            rx = max(4, min(11, rx))
            safe_set(px, W, H, rx, y, ROD_BRASS)

        # Draw 4x4 brass pendulum bob with directional specular gleam
        for dy in range(4):
            for dx in range(4):
                x = bx0 + dx
                y = by0 + dy
                col = BOB_GOLD
                # Rim shading & moving highlight across the polished convex bob
                if dy == 3 or (f in (1, 2, 3) and dx == 0) or (f in (5, 6, 7) and dx == 3):
                    col = ROD_BRASS
                elif dy == 1 and dx == (2 if f in (1, 2) else (1 if f in (3, 4, 7) else 1)):
                    col = BOB_BRIGHT if f in (2, 4, 6) else BOB_GOLD
                safe_set(px, W, H, x, y, col)

        # Preserve & subtly shimmer upper glass glint around (5,22)-(6,24)
        safe_set(px, W, H, 5, 22, GLASS_GLINT)
        if f in (3, 4, 5):
            safe_set(px, W, H, 6, 23, GLASS_GLINT)
        if f == 4:
            safe_set(px, W, H, 5, 24, GLASS_GLINT)

        # Escapement jewel subtle tick glint at center hub (8, 12) on apexes (hands remain stopped!)
        if f in (2, 6):
            safe_set(px, W, H, 8, 12, ROD_BRASS)
        else:
            safe_set(px, W, H, 8, 12, HUB_RED)

        frames.append(fr)
    return frames


# =============================================================================
# 03. sengoku_edo__se-onsen (96x80, 8f) — Bathhouse doorway steam & two-color noren
# =============================================================================
def anim_se_onsen(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    DOOR_DARK = hex_to_rgba("#25181a")
    WARM_SHADOW = hex_to_rgba("#362325")
    WARM_MIST0 = hex_to_rgba("#634141")
    MIST_COOL = hex_to_rgba("#95a0af")
    MIST_TAN = hex_to_rgba("#a69f90")
    MIST_SAND = hex_to_rgba("#c0b9a8")
    STEAM_BEIGE = hex_to_rgba("#d6cfbc")
    STEAM_CREAM = hex_to_rgba("#e8e1ce")
    STEAM_WHITE = hex_to_rgba("#f5f0e1")

    BLUE_LIGHT = hex_to_rgba("#405788")
    BLUE_MAIN = hex_to_rgba("#2b3d6a")
    BLUE_DARK = hex_to_rgba("#1d2a4d")

    RED_LIGHT = hex_to_rgba("#db5930")
    RED_MAIN = hex_to_rgba("#c03b1f")
    RED_DARK = hex_to_rgba("#992918")

    SLAT_DARK = hex_to_rgba("#231d28")

    steam_ramp = [WARM_MIST0, MIST_TAN, MIST_SAND, STEAM_BEIGE, STEAM_CREAM, STEAM_WHITE]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        # Smooth bell envelope 0 at f=0, peaks at f=4, tapers at f=7 -> 0 so loop has zero pop!
        env = 0.5 - 0.5 * math.cos(ph)

        fr = orig.copy()
        px = fr.load()

        # 1) Gentle warm draft rippling the lower half of both two-color noren curtains (y=55..61)
        # Left noren (blue): panels (34..36), (39..42), (44..47)
        # Right noren (red): panels (50..52), (55..58), (60..63)
        noren_panels = [
            (34, 36, BLUE_LIGHT, BLUE_MAIN, BLUE_DARK, 0.0),
            (39, 42, BLUE_LIGHT, BLUE_MAIN, BLUE_DARK, 0.7),
            (44, 47, BLUE_LIGHT, BLUE_MAIN, BLUE_DARK, 1.4),
            (50, 52, RED_LIGHT, RED_MAIN, RED_DARK, 0.4),
            (55, 58, RED_LIGHT, RED_MAIN, RED_DARK, 1.1),
            (60, 63, RED_LIGHT, RED_MAIN, RED_DARK, 1.8),
        ]
        for (x0, x1, c_hi, c_mid, c_lo, p_off) in noren_panels:
            w = math.sin(ph + p_off)
            hem_y = 60 if (w > 0.55 and env > 0.45) else 61
            # Clear bottom row when panel lifts 1px on warm updraft
            if hem_y == 60:
                for x in range(x0, x1 + 1):
                    safe_set(px, W, H, x, 61, DOOR_DARK)
            for y in range(55, hem_y + 1):
                fold = math.sin(ph + p_off - (y - 54) * 0.45)
                for x in range(x0, x1 + 1):
                    if y == hem_y:
                        safe_set(px, W, H, x, y, c_lo)
                    elif x == x0 and x1 - x0 >= 3:
                        safe_set(px, W, H, x, y, c_hi)
                    elif fold > 0.55 and x == x0 + 1:
                        safe_set(px, W, H, x, y, c_hi)
                    elif fold < -0.60 and x == x1:
                        safe_set(px, W, H, x, y, c_lo)
                    else:
                        safe_set(px, W, H, x, y, c_mid)

        # 2) Rising bathhouse steam wisps billowing from both open doorways (y=68 -> y=47)
        # Progress u = f / N (from 1/8 to 7/8): wisps emerge in doorway, curl up past noren, fade at f=7
        steam_streams = [
            (38.0, 67.0, -1.2, 0.0),   # Left doorway inner slit
            (43.5, 68.5, 1.1, 0.15),   # Left doorway right slit
            (54.0, 67.5, -1.0, 0.08),  # Right doorway inner slit
            (59.5, 68.0, 1.3, 0.22),   # Right doorway right slit
        ]
        for (sx, sy, sway_amp, delay) in steam_streams:
            u = t
            cy = sy - u * 18.0
            cx = sx + sway_amp * math.sin(u * math.pi * 2.2 + delay * 6.0)
            strength = math.sin(u * math.pi)  # 0 at f=0 & f=8, max at f=4
            radius = 0.9 + 1.45 * strength

            iy_min = max(48, int(cy - radius - 1))
            iy_max = min(70, int(cy + radius + 1))
            ix_min = max(33, int(cx - radius - 1))
            ix_max = min(64, int(cx + radius + 1))

            for y in range(iy_min, iy_max + 1):
                for x in range(ix_min, ix_max + 1):
                    # Keep central wooden pillar x=48..49 untouched
                    if x in (48, 49):
                        continue
                    dist = math.hypot((x - cx) * 0.95, (y - cy) * 0.72)
                    if dist <= radius:
                        density = (1.0 - dist / (radius + 0.25)) * strength
                        if density > 0.22:
                            # Dither outer veil for airy pixel-art steam look
                            if density < 0.45 and (x + y + f) % 2 != 0:
                                continue
                            safe_set(px, W, H, x, y, pick_ramp(steam_ramp, min(0.99, density * 1.15)))

        # 3) Warm bath vapor breathing behind the four slatted windows (y=40..44)
        window_slits = [(6, 9), (22, 25), (72, 75), (88, 91)]
        for wi, (sx1, sx2) in enumerate(window_slits):
            w_pulse = 0.5 - 0.5 * math.cos(ph - wi * 0.55)
            for sx in (sx1, sx2):
                for y in range(40, 45):
                    v = w_pulse * (1.0 - abs(y - 42) * 0.22)
                    if v > 0.58:
                        safe_set(px, W, H, sx, y, MIST_SAND if v > 0.78 else MIST_TAN)
                    elif v > 0.30:
                        safe_set(px, W, H, sx, y, WARM_SHADOW)
                    else:
                        safe_set(px, W, H, sx, y, SLAT_DARK)

            # Tiny exterior vapor wisp rising just above window lintel (y=36..38) at mid-cycle
            if 2 <= f <= 6:
                wy = 39 - (f - 1) // 2
                wx = sx1 + (1 if f % 2 == 0 else 2)
                if f in (3, 4, 5):
                    safe_set(px, W, H, wx, wy, STEAM_CREAM if f == 4 else MIST_COOL)

        frames.append(fr)
    return frames


# =============================================================================
# 04. gothic_manor__gm-dead-tree-crows (48x64, 8f) — Three perched crows flapping
#     NOTE: Tile index 8 (x=32..47, y=32..47) is `-1` and MUST remain transparent!
# =============================================================================
def anim_gm_dead_tree_crows(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_BODY = hex_to_rgba("#17141f")
    C_DARK = hex_to_rgba("#0c0a12")
    C_HEAD = hex_to_rgba("#221e2c")
    C_SHEEN = hex_to_rgba("#3d4256")
    C_BEAK = hex_to_rgba("#bf9b4d")
    C_BEAK_SH = hex_to_rgba("#46321a")
    B_OUT = hex_to_rgba("#231b17")
    B_MID = hex_to_rgba("#453629")
    B_HI = hex_to_rgba("#6f5a45")

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # ---------------------------------------------------------------------
        # Crow #3 (Left branch, x=5..12, y=8..16): Expressive wing-flap & caw!
        # In orig: head at (7,11..12), beak (5..6,12), body (6..11,12..15), tail (11,16)
        # ---------------------------------------------------------------------
        if f in (1, 2, 3, 4, 5):
            # Clear Crow #3 upper body/beak/tail while preserving branch pixels below (x=6..9, y=15..16)
            crow3_orig = [
                (7, 11),
                (5, 12), (6, 12), (7, 12), (8, 12), (9, 12), (10, 12),
                (6, 13), (7, 13), (8, 13), (9, 13), (10, 13), (11, 13),
                (6, 14), (7, 14), (8, 14), (9, 14), (10, 14), (11, 14),
                (8, 15), (9, 15), (10, 15), (11, 15), (12, 15),
                (11, 16),
            ]
            for (cx, cy) in crow3_orig:
                safe_set(px, W, H, cx, cy, TRANSPARENT)
            # Restore branch knot where crow feet grip at (7,11) -> bark
            safe_set(px, W, H, 7, 11, B_MID)

            if f == 1:  # Crouch & cock head up-left before flap
                safe_set(px, W, H, 4, 11, C_BEAK_SH)
                safe_set(px, W, H, 5, 11, C_BEAK)
                safe_set(px, W, H, 6, 11, C_HEAD)
                safe_set(px, W, H, 7, 11, C_HEAD)
                for bx in range(6, 11):
                    safe_set(px, W, H, bx, 12, C_BODY)
                    safe_set(px, W, H, bx, 13, C_BODY)
                safe_set(px, W, H, 8, 12, C_SHEEN)
                safe_set(px, W, H, 9, 11, C_SHEEN)
                for bx in range(7, 12):
                    safe_set(px, W, H, bx, 14, C_DARK)
                safe_set(px, W, H, 11, 15, C_DARK)
                safe_set(px, W, H, 12, 14, C_DARK)

            elif f in (2, 4):  # High UP-STROKE wings spread above back!
                # Open cawing beak
                safe_set(px, W, H, 4, 11, C_BEAK)
                safe_set(px, W, H, 5, 11, C_BEAK)
                safe_set(px, W, H, 5, 12, C_BEAK_SH)
                safe_set(px, W, H, 6, 11, C_HEAD)
                safe_set(px, W, H, 6, 12, C_HEAD)
                # Raised wings reaching y=8..11
                wing_pts = [
                    (8, 8, C_DARK), (9, 8, C_DARK), (11, 8 if f == 2 else 9, C_DARK),
                    (7, 9, C_DARK), (8, 9, C_SHEEN), (9, 9, C_BODY), (10, 9, C_SHEEN), (11, 9, C_DARK),
                    (7, 10, C_BODY), (8, 10, C_SHEEN), (9, 10, C_BODY), (10, 10, C_BODY),
                    (7, 11, C_BODY), (8, 11, C_BODY), (9, 11, C_BODY), (10, 11, C_DARK),
                ]
                for (wx, wy, wc) in wing_pts:
                    safe_set(px, W, H, wx, wy, wc)
                # Torso & fanned tail
                for bx in range(6, 11):
                    safe_set(px, W, H, bx, 12, C_BODY)
                    safe_set(px, W, H, bx, 13, C_BODY)
                for bx in range(7, 12):
                    safe_set(px, W, H, bx, 14, C_DARK)
                safe_set(px, W, H, 11, 15, C_DARK)
                safe_set(px, W, H, 12, 15, C_DARK)
                safe_set(px, W, H, 12, 16, C_DARK)

            elif f == 3:  # Mid DOWN-STROKE wings swept forward/out
                safe_set(px, W, H, 4, 11, C_BEAK)
                safe_set(px, W, H, 5, 11, C_HEAD)
                safe_set(px, W, H, 6, 11, C_HEAD)
                for bx in range(5, 11):
                    safe_set(px, W, H, bx, 12, C_BODY)
                    safe_set(px, W, H, bx, 13, C_BODY)
                # Forward-swept wing ridge & sheen
                safe_set(px, W, H, 4, 13, C_DARK)
                safe_set(px, W, H, 5, 14, C_DARK)
                safe_set(px, W, H, 6, 14, C_SHEEN)
                safe_set(px, W, H, 7, 13, C_SHEEN)
                safe_set(px, W, H, 8, 14, C_BODY)
                safe_set(px, W, H, 9, 14, C_BODY)
                safe_set(px, W, H, 10, 14, C_DARK)
                safe_set(px, W, H, 11, 14, C_DARK)
                safe_set(px, W, H, 12, 14, C_DARK)
                safe_set(px, W, H, 11, 15, C_DARK)

            elif f == 5:  # Folding wings & settling tail
                safe_set(px, W, H, 5, 12, C_BEAK_SH)
                safe_set(px, W, H, 6, 12, C_BEAK)
                safe_set(px, W, H, 7, 11, C_HEAD)
                safe_set(px, W, H, 7, 12, C_HEAD)
                safe_set(px, W, H, 8, 11, C_SHEEN)
                safe_set(px, W, H, 9, 11, C_DARK)
                for bx in range(8, 11):
                    safe_set(px, W, H, bx, 12, C_BODY)
                for bx in range(6, 12):
                    safe_set(px, W, H, bx, 13, C_SHEEN if bx in (8, 9) else C_BODY)
                    safe_set(px, W, H, bx, 14, C_BODY if 7 <= bx <= 10 else C_DARK)
                for bx in range(8, 13):
                    safe_set(px, W, H, bx, 15, C_DARK)

        # ---------------------------------------------------------------------
        # Crow #1 (Top-center branch, x=19..25, y=2..7): Cawing head-tilt & tail flick
        # ---------------------------------------------------------------------
        if f in (3, 4, 5, 6):
            if f in (4, 5):
                # Lift beak 1px to caw upward
                safe_set(px, W, H, 19, 3, C_BEAK)
                safe_set(px, W, H, 20, 3, C_HEAD)
                safe_set(px, W, H, 19, 4, C_BEAK_SH)
                safe_set(px, W, H, 22, 5, C_SHEEN)
                # Flick tail up 1px
                safe_set(px, W, H, 25, 7, TRANSPARENT)
                safe_set(px, W, H, 25, 6, C_DARK)
            else:
                # Subtle wing-ruffle & beak glint
                safe_set(px, W, H, 21, 4, C_SHEEN)
                safe_set(px, W, H, 24, 6, C_DARK)

        # ---------------------------------------------------------------------
        # Crow #2 (Upper-right branch, x=29..36, y=6..12): Staggered wing-stretch (f=5,6,7,1)
        # ---------------------------------------------------------------------
        if f in (5, 6, 7, 1):
            if f in (6, 7):
                # Raise dark wing-arch above back (x=32..35, y=6..8)
                safe_set(px, W, H, 33, 6, C_DARK)
                safe_set(px, W, H, 34, 6, C_DARK)
                safe_set(px, W, H, 33, 7, C_SHEEN)
                safe_set(px, W, H, 34, 7, C_BODY)
                safe_set(px, W, H, 29, 7, C_BEAK if f == 6 else TRANSPARENT)
                if f == 6:
                    safe_set(px, W, H, 30, 7, C_HEAD)
                # Tail bob
                safe_set(px, W, H, 35, 12, TRANSPARENT)
                safe_set(px, W, H, 36, 10, C_DARK)
            else:
                # Wing sheen shift & tail twitch
                safe_set(px, W, H, 32, 9, C_SHEEN)
                safe_set(px, W, H, 36, 11, C_DARK)

        frames.append(fr)
    return frames


# =============================================================================
# 05. murim_wuxia__mu-terrain-lotus-water (48x48, 8f) — Jade pond ripples & lotus
# =============================================================================
def anim_mu_lotus_water(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    W_DEEP0 = hex_to_rgba("#0c2a34")
    W_DEEP1 = hex_to_rgba("#162a4a")
    W_BLUE = hex_to_rgba("#224868")
    W_TEAL0 = hex_to_rgba("#144a50")
    W_TEAL1 = hex_to_rgba("#20706c")
    W_JADE = hex_to_rgba("#3c9888")
    W_AQUA = hex_to_rgba("#6cbca0")
    W_SKY = hex_to_rgba("#86b8c8")
    W_MIST = hex_to_rgba("#5490a8")

    DEW_PALE = hex_to_rgba("#c4e0e4")
    DEW_SAGE = hex_to_rgba("#a8c49a")
    WHITE = hex_to_rgba("#fcfaf4")
    GOLD_HI = hex_to_rgba("#f8eca0")
    GOLD_MID = hex_to_rgba("#ecd060")
    GOLD_LO = hex_to_rgba("#d4ac38")
    PAD_MID = hex_to_rgba("#4b8c3c")

    water_ramp = [W_DEEP0, W_DEEP1, W_BLUE, W_TEAL0, W_TEAL1, W_JADE, W_AQUA, W_SKY]
    water_set = set(water_ramp) | {W_MIST}
    ramp_idx = {c: i for i, c in enumerate(water_ramp)}
    ramp_idx[W_MIST] = 6

    # Collect interior pond water pixels (strictly inside stone rim x=4..43, y=9..42)
    water_pixels = []
    for y in range(9, 43):
        for x in range(4, 44):
            if opx[x, y] in water_set:
                water_pixels.append((x, y, ramp_idx[opx[x, y]]))

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Concentric ripples from lotus flower (31,18) & pads (19,26), (33,33)
        #    Evaluated as difference (wave(t) - wave(0)) so f=0 is exact equilibrium!
        for (x, y, base_i) in water_pixels:
            # Keep outermost dark shadow rim mostly anchored
            if y in (9, 42) or x in (4, 43):
                continue

            d_lotus = math.hypot((x - 31.0) / 1.5, (y - 18.0))
            d_pad1 = math.hypot((x - 19.0) / 1.6, (y - 26.0))
            d_pad2 = math.hypot((x - 33.0) / 1.6, (y - 33.0))

            w_t = (
                0.48 * math.sin(d_lotus * 0.95 - ph)
                + 0.34 * math.sin(d_pad1 * 0.90 - ph + 1.1)
                + 0.32 * math.sin(d_pad2 * 0.90 - ph + 2.4)
            )
            w_0 = (
                0.48 * math.sin(d_lotus * 0.95)
                + 0.34 * math.sin(d_pad1 * 0.90 + 1.1)
                + 0.32 * math.sin(d_pad2 * 0.90 + 2.4)
            )
            delta = w_t - w_0

            # Existing bright ripple streaks glide horizontally across pond
            if base_i >= 6:
                glide = math.sin(ph + y * 0.55)
                ni = base_i + (0 if glide > -0.25 else -1)
                safe_set(px, W, H, x, y, water_ramp[max(2, min(7, ni))])
                # Neighbor pixel catches traveling glint crest
                gx = x + (1 if glide > 0.35 else (-1 if glide < -0.35 else 0))
                if 5 <= gx <= 42 and opx[gx, y] in water_set and gx != x:
                    safe_set(px, W, H, gx, y, W_AQUA if base_i == 6 else W_SKY)
            else:
                step = 0
                if delta > 0.62:
                    step = 1
                elif delta < -0.68 and base_i > 0:
                    step = -1
                if step != 0:
                    ni = max(0, min(6, base_i + step))
                    safe_set(px, W, H, x, y, water_ramp[ni])

        # 2) Pearlescent dewdrop rolling/sparkling on upper-left pad (18,25)-(19,26) & lower-right pad (33,33)
        if f in (2, 3, 4):
            safe_set(px, W, H, 18, 25, DEW_SAGE)
            safe_set(px, W, H, 19, 25, WHITE if f == 3 else DEW_PALE)
        elif f in (6, 7):
            safe_set(px, W, H, 18, 25, WHITE if f == 6 else DEW_PALE)

        if f in (1, 2):
            safe_set(px, W, H, 33, 33, DEW_PALE)
        elif f in (4, 5, 6):
            safe_set(px, W, H, 33, 33, PAD_MID)
            safe_set(px, W, H, 34, 33, WHITE if f == 5 else DEW_PALE)

        # 3) Golden lotus stamens gentle sunlit glow (x=29..31, y=16..17)
        stamen_cycle = [GOLD_HI, WHITE, GOLD_HI, GOLD_MID, GOLD_LO, GOLD_MID, GOLD_HI, GOLD_HI][f]
        safe_set(px, W, H, 29, 16, stamen_cycle)
        safe_set(px, W, H, 30, 17, WHITE if f in (2, 3) else GOLD_HI)
        safe_set(px, W, H, 31, 17, GOLD_HI if f in (1, 2, 3) else GOLD_MID)

        frames.append(fr)
    return frames


# =============================================================================
# 06. pirate_isles__pi-bamboo-raft (32x16, 8f) — Swelling seafoam & paddle rock
# =============================================================================
def anim_pi_bamboo_raft(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    FOAM_WHITE = hex_to_rgba("#ffffff")
    FOAM_AQUA = hex_to_rgba("#dcf8f2")
    SEA_MIST = hex_to_rgba("#b6e8e2")
    SEA_TEAL = hex_to_rgba("#349690")
    HULL_DARK = hex_to_rgba("#3e2a10")
    BAMBOO_WET = hex_to_rgba("#5e4218")
    BAMBOO_HI = hex_to_rgba("#f0d888")
    PADDLE_WOOD = hex_to_rgba("#ae7838")
    PADDLE_BLADE = hex_to_rgba("#8c5a2c")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t

        fr = orig.copy()
        px = fr.load()

        # Clear orig foam pixels at y=13..15 and outer x=0..1, 30..31 so wave animates cleanly
        for y in range(11, 16):
            for x in range(W):
                if opx[x, y] in (FOAM_WHITE, FOAM_AQUA):
                    safe_set(px, W, H, x, y, TRANSPARENT)

        # 1) Traveling ocean swell & lapping seafoam along bottom waterline (y=12..15)
        for x in range(2, 30):
            w = math.sin(ph - x * 0.42) + 0.40 * math.cos(ph * 2.0 + x * 0.27)
            # Wet shadow / splash creeping 1px onto bottom bamboo pole at y=12..13 on high crest
            if w > 0.72 and 3 <= x <= 28:
                safe_set(px, W, H, x, 13, FOAM_AQUA if x in (6, 16, 25) else HULL_DARK)
                if x in (6, 16, 25):
                    safe_set(px, W, H, x, 12, SEA_TEAL)
            if w > 0.48:
                safe_set(px, W, H, x, 14, FOAM_WHITE if (x + f) % 3 == 0 else HULL_DARK)
                safe_set(px, W, H, x, 15, FOAM_WHITE)
            elif w > -0.08:
                safe_set(px, W, H, x, 15, FOAM_AQUA)
            elif w > -0.55:
                safe_set(px, W, H, x, 15, SEA_MIST if (x + f) % 2 == 0 else SEA_TEAL)

        # 2) Bow & stern lapping foam rings around x=0..2 and x=29..31 (y=6..15)
        left_swell = math.sin(ph + 0.8)
        right_swell = math.sin(ph - 0.8)

        # Left end foam
        safe_set(px, W, H, 1, 13, FOAM_WHITE if left_swell > 0.3 else FOAM_AQUA)
        safe_set(px, W, H, 0, 14, FOAM_AQUA if left_swell > -0.2 else SEA_MIST)
        if left_swell > 0.25:
            safe_set(px, W, H, 1, 11, FOAM_AQUA)
            safe_set(px, W, H, 1, 12, FOAM_WHITE if left_swell > 0.65 else SEA_MIST)
            safe_set(px, W, H, 0, 12, SEA_TEAL)
        if left_swell > 0.60:
            safe_set(px, W, H, 1, 9, SEA_MIST)
            safe_set(px, W, H, 1, 10, FOAM_AQUA)

        # Right end foam
        safe_set(px, W, H, 30, 13, FOAM_WHITE if right_swell > 0.3 else FOAM_AQUA)
        safe_set(px, W, H, 31, 14, FOAM_AQUA if right_swell > -0.2 else SEA_MIST)
        if right_swell > 0.25:
            safe_set(px, W, H, 30, 11, FOAM_AQUA)
            safe_set(px, W, H, 30, 12, FOAM_WHITE if right_swell > 0.65 else SEA_MIST)
            safe_set(px, W, H, 31, 12, SEA_TEAL)
        if right_swell > 0.60:
            safe_set(px, W, H, 30, 9, SEA_MIST)
            safe_set(px, W, H, 30, 10, FOAM_AQUA)

        # 3) Subtle sunlit wet sheen on bamboo tips & gentle roll on the resting wooden paddle
        if f in (2, 3, 4):
            # Paddle blade (x=11..14, y=9..10) rocks 1px & catches wet highlight
            safe_set(px, W, H, 15, 9, PADDLE_BLADE)
            safe_set(px, W, H, 12, 9, PADDLE_WOOD)
            safe_set(px, W, H, 3, 5, BAMBOO_HI)
            safe_set(px, W, H, 3, 9, BAMBOO_HI)
        elif f in (6, 7):
            safe_set(px, W, H, 6, 6, BAMBOO_HI)
            safe_set(px, W, H, 13, 10, BAMBOO_WET)

        frames.append(fr)
    return frames


# =============================================================================
# 07. pirate_isles__pi-fishing-boat (48x32, 8f) — Prow wake, sail & rigging sway
# =============================================================================
def anim_pi_fishing_boat(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    FOAM_W = hex_to_rgba("#ffffff")
    FOAM_A = hex_to_rgba("#dcf8f2")
    FOAM_B = hex_to_rgba("#b6e8e2")
    TEAL_HI = hex_to_rgba("#349690")
    TEAL_MID = hex_to_rgba("#247a76")
    TEAL_LO = hex_to_rgba("#1a5e5e")

    SAIL_HI = hex_to_rgba("#eee6cc")
    SAIL_MID = hex_to_rgba("#dcd2b4")
    SAIL_SH = hex_to_rgba("#c2b696")
    OUTLINE = hex_to_rgba("#2e1a0e")
    ROPE_DARK = hex_to_rgba("#3e2a10")
    ROPE_LIGHT = hex_to_rgba("#805c20")

    foam_orig_set = {FOAM_W, FOAM_A, FOAM_B}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t

        fr = orig.copy()
        px = fr.load()

        # Clear orig foam pixels so wake ripples smoothly around intact wooden hull
        for y in range(20, H):
            for x in range(W):
                if opx[x, y] in foam_orig_set:
                    safe_set(px, W, H, x, y, TRANSPARENT)

        # 1) Furled sail cloth breeze ripple & loose fold billow (x=13..24, y=3..15)
        gust = math.sin(ph)
        for y in range(4, 15):
            for x in range(14, 24):
                c = opx[x, y]
                if c in (SAIL_HI, SAIL_MID, SAIL_SH):
                    w = math.sin(ph - y * 0.55 + x * 0.35)
                    if w > 0.48:
                        safe_set(px, W, H, x, y, SAIL_HI)
                    elif w < -0.48:
                        safe_set(px, W, H, x, y, SAIL_SH)
                    else:
                        safe_set(px, W, H, x, y, SAIL_MID)

        # Loose sail fold puffs 1px upper-left into open air (y=5..9) on breeze crest
        if gust > 0.35:
            for sy, sx in [(5, 20), (6, 18), (7, 16), (8, 15)]:
                if opx[sx, sy][3] == 0:
                    safe_set(px, W, H, sx, sy, OUTLINE)
                    safe_set(px, W, H, sx + 1, sy, SAIL_HI)

        # 2) Diagonal stay-rope gentle catenary sway (x=28..36, y=2..10)
        if f in (2, 3):
            safe_set(px, W, H, 32, 5, ROPE_LIGHT)
            safe_set(px, W, H, 33, 6, ROPE_DARK)
        elif f in (6, 7):
            safe_set(px, W, H, 31, 6, ROPE_LIGHT)
            safe_set(px, W, H, 32, 7, ROPE_DARK)

        # Wet sheen glinting on the pile of teal fishing nets inside hull (x=15..23, y=17..22)
        for y in range(17, 23):
            for x in range(15, 24):
                c = opx[x, y]
                if c in (TEAL_LO, TEAL_MID, TEAL_HI):
                    nw = math.sin(ph + x * 0.6 - y * 0.7)
                    if nw > 0.58:
                        safe_set(px, W, H, x, y, TEAL_HI)
                    elif nw < -0.58:
                        safe_set(px, W, H, x, y, TEAL_LO)

        # 3) Breaking bow-wave foam along curved right prow (x=41..47, y=22..31) & bottom/stern wake
        prow_pts = [
            (47, 22), (47, 23), (47, 24), (46, 25), (46, 26),
            (45, 27), (44, 28), (43, 29), (42, 30), (41, 31), (40, 31),
        ]
        for idx, (wx, wy) in enumerate(prow_pts):
            if px[wx, wy][3] != 0:
                continue
            w = math.sin(ph - idx * 0.55)
            if w > 0.48:
                safe_set(px, W, H, wx, wy, FOAM_W if w > 0.78 else FOAM_A)
                if wx + 1 < W and px[wx + 1, wy][3] == 0 and w > 0.72:
                    safe_set(px, W, H, wx + 1, wy, FOAM_B)
            elif w > 0.05:
                safe_set(px, W, H, wx, wy, FOAM_B if idx % 2 == 0 else TEAL_HI)

        # Stern wake & keel waterline ripples (x=0..3, y=28..31 and bottom edge)
        stern_pts = [(0, 28), (0, 29), (0, 30), (0, 31), (1, 31), (42, 31), (43, 30)]
        for idx, (sx, sy) in enumerate(stern_pts):
            if px[sx, sy][3] == 0:
                sw = math.sin(ph + idx * 0.75)
                if sw > 0.35:
                    safe_set(px, W, H, sx, sy, FOAM_W if sw > 0.72 else FOAM_A)
                elif sw > -0.15:
                    safe_set(px, W, H, sx, sy, FOAM_B)

        frames.append(fr)
    return frames


# =============================================================================
# 08. prehistoric__ph-ogv2-dino-egg-nest (48x32, 8f) — Hatching egg wobble & ferns
# =============================================================================
def anim_ph_dino_egg_nest(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    NEST_DARK = hex_to_rgba("#1e1420")
    NEST_SHADOW = hex_to_rgba("#33202a")
    SHELL_GLINT = hex_to_rgba("#fcfaf4")

    # Cohesive elliptical masks for Front-Left Egg & Back-Right Egg (captures 100% of interior spots!)
    egg1_pixels = [
        (x, y, opx[x, y])
        for y in range(11, 20)
        for x in range(17, 25)
        if opx[x, y][3] > 0 and ((x - 20.5) / 3.9) ** 2 + ((y - 15.2) / 4.6) ** 2 <= 1.0
    ]
    egg2_pixels = [
        (x, y, opx[x, y])
        for y in range(5, 11)
        for x in range(26, 34)
        if opx[x, y][3] > 0 and ((x - 29.5) / 3.9) ** 2 + ((y - 8.2) / 3.5) ** 2 <= 1.0
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Staggered lateral hatching wobble on Front-Left Egg (f=1,2,3 — cohesive oval, zero seam!)
        if f in (1, 2, 3):
            egg1_dx = -1 if f in (1, 3) else 1
            for (x, y, _) in egg1_pixels:
                safe_set(px, W, H, x, y, NEST_SHADOW if y >= 15 else NEST_DARK)
            for (x, y, c) in egg1_pixels:
                safe_set(px, W, H, x + egg1_dx, y, c)
            if f == 2:
                safe_set(px, W, H, 21, 12, SHELL_GLINT)
                safe_set(px, W, H, 21, 13, SHELL_GLINT)

        # 2) Staggered lateral hatching rock on Back-Right Egg (f=5,6,7 — cohesive oval, zero seam!)
        if f in (5, 6, 7):
            egg2_dx = 1 if f == 5 else (-1 if f == 6 else 0)
            if egg2_dx != 0:
                for (x, y, _) in egg2_pixels:
                    safe_set(px, W, H, x, y, TRANSPARENT if y <= 7 else NEST_DARK)
                for (x, y, c) in egg2_pixels:
                    safe_set(px, W, H, x + egg2_dx, y, c)
            else:
                safe_set(px, W, H, 29, 7, SHELL_GLINT)
                safe_set(px, W, H, 30, 7, SHELL_GLINT)

        # 3) Warm jungle breeze swaying outer fern fronds (continuous across all 8 frames!)
        top_sway = 1 if math.sin(ph) > 0.35 else (-1 if math.sin(ph) < -0.45 else 0)
        if top_sway != 0:
            for (fx0, fx1) in [(13, 19), (29, 35)]:
                sub = {(x, y): opx[x, y] for y in range(2, 5) for x in range(fx0, fx1 + 1)}
                for (x, y) in sub:
                    safe_set(px, W, H, x, y, TRANSPARENT)
                for (x, y), c in sub.items():
                    if c[3] > 0:
                        dx = top_sway if y <= 3 else 0
                        safe_set(px, W, H, x + dx, y, c)

        side_dy = -1 if math.sin(ph - 1.1) > 0.45 else (1 if math.sin(ph - 1.1) < -0.55 else 0)
        if side_dy != 0:
            for (fx0, fx1, fy0, fy1) in [(2, 7, 6, 9), (40, 45, 6, 9), (2, 5, 14, 16), (42, 46, 14, 16)]:
                sub = {(x, y): opx[x, y] for y in range(fy0, fy1 + 1) for x in range(fx0, fx1 + 1)}
                for (x, y) in sub:
                    safe_set(px, W, H, x, y, TRANSPARENT)
                for (x, y), c in sub.items():
                    if c[3] > 0:
                        safe_set(px, W, H, x, y + side_dy, c)

        frames.append(fr)
    return frames


# =============================================================================
# 09. sengoku_edo__se-chozuya (32x48, 12f) — Three bamboo spouts & basin ripples
# =============================================================================
def anim_se_chozuya(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    W_DEEP = hex_to_rgba("#1f466c")
    W_MID = hex_to_rgba("#3e7a9f")
    W_AQUA = hex_to_rgba("#85b8ce")
    W_FOAM = hex_to_rgba("#cfe8f3")
    STONE_RIM = hex_to_rgba("#b9b9bc")

    # Basin water interior: x=8..23, y=31..34
    # Three bamboo spouts (FFF at y=29): centers x=10, x=15, x=20
    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Traveling ripple field inside stone basin (x=8..23, y=31..34)
        # At f=0, highlight bar HHHHHH sits at x=9..14, y=33.
        for y in range(31, 35):
            for x in range(8, 24):
                d1 = math.hypot((x - 10.5) / 1.4, (y - 32.8))
                d2 = math.hypot((x - 15.5) / 1.4, (y - 32.8))
                d3 = math.hypot((x - 20.5) / 1.4, (y - 32.8))

                val = (
                    0.45 * math.cos(d1 * 1.5 - ph)
                    + 0.35 * math.cos(d2 * 1.5 - ph + 2.1)
                    + 0.35 * math.cos(d3 * 1.5 - ph + 4.2)
                )

                if y == 31:
                    safe_set(px, W, H, x, y, W_MID if val > 0.62 else W_DEEP)
                else:
                    if val > 0.68:
                        safe_set(px, W, H, x, y, W_FOAM if val > 0.92 else W_AQUA)
                    elif val < -0.58 and y == 32:
                        safe_set(px, W, H, x, y, W_DEEP)
                    else:
                        safe_set(px, W, H, x, y, W_MID)

        # 2) Staggered water droplets pouring from the 3 bamboo spouts (x=10, 15, 20)
        #    Spout 1: f=1..3, Spout 2: f=5..7, Spout 3: f=9..11 (at f=0,4,8 droplets just merged!)
        spout_events = [(10, 1), (15, 5), (20, 9)]
        for (sx, f_start) in spout_events:
            step = f - f_start
            if step == 0:
                # Droplet beads and falls across stone rim y=30
                safe_set(px, W, H, sx, 30, W_AQUA)
            elif step == 1:
                # Stream stretches across y=30..31 into water
                safe_set(px, W, H, sx, 30, W_FOAM)
                safe_set(px, W, H, sx, 31, W_AQUA)
            elif step == 2:
                # Splash crown at y=31..32!
                safe_set(px, W, H, sx, 30, STONE_RIM)
                safe_set(px, W, H, sx, 32, W_FOAM)
                safe_set(px, W, H, sx - 1, 31, W_AQUA)
                safe_set(px, W, H, sx + 1, 31, W_AQUA)
                safe_set(px, W, H, sx - 1, 32, W_AQUA)
                safe_set(px, W, H, sx + 1, 32, W_AQUA)
            elif step == 3:
                # Expanding splash ring
                safe_set(px, W, H, max(8, sx - 2), 32, W_AQUA)
                safe_set(px, W, H, min(23, sx + 2), 32, W_AQUA)
                safe_set(px, W, H, sx, 33, W_AQUA)

        frames.append(fr)
    return frames


# =============================================================================
# 10. gothic_manor__gm-stove (32x32, 12f) — Cast-iron firebox & kettle steam
# =============================================================================
def anim_gm_stove(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    SOOT = hex_to_rgba("#17141f")
    EMBER_DEEP = hex_to_rgba("#6e2918")
    FIRE_RED = hex_to_rgba("#a84820")
    FIRE_ORANGE = hex_to_rgba("#d8862e")
    FIRE_GOLD = hex_to_rgba("#ebb654")
    FIRE_YELLOW = hex_to_rgba("#fbe08a")

    STEAM_LO = hex_to_rgba("#555b72")
    STEAM_MID = hex_to_rgba("#747b92")
    STEAM_HI = hex_to_rgba("#9da4bc")
    KNOB_GOLD = hex_to_rgba("#bf9b4d")

    fire_ramp = [SOOT, EMBER_DEEP, FIRE_RED, FIRE_ORANGE, FIRE_GOLD, FIRE_YELLOW]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Multi-tongue stove firebox flames (x=5..12, y=20..24)
        for x in range(5, 13):
            u = (x - 8.5) / 4.0
            wave = 0.65 * math.sin(ph * 2.0 - x * 0.95) + 0.45 * math.cos(ph + x * 0.75)
            crest_y = 20.65 - 0.55 * wave + 0.25 * (u * u)

            for y in range(20, 25):
                if y < crest_y - 0.45:
                    safe_set(px, W, H, x, y, SOOT)
                elif y < crest_y + 0.35:
                    # Bright licking crest (matches orig's bright top flame band at y=21!)
                    safe_set(px, W, H, x, y, FIRE_YELLOW if wave > -0.2 else FIRE_GOLD)
                else:
                    # Glowing lower coal/flame body with subtle churning ember veins
                    swirl = math.sin(ph + x * 0.8 + y * 1.1)
                    if y == 24 and swirl < -0.45:
                        safe_set(px, W, H, x, y, FIRE_RED)
                    elif swirl > 0.58 and y <= 22:
                        safe_set(px, W, H, x, y, FIRE_GOLD)
                    else:
                        safe_set(px, W, H, x, y, FIRE_ORANGE)

        # Brass oven knob at (26, 22) catches warm firelight glint
        safe_set(px, W, H, 26, 22, FIRE_YELLOW if f in (3, 4, 9) else KNOB_GOLD)

        # 2) Whistling steam puff from kettle spout (28, 7) rising through y=6..1 (open air x<=22 or x=28..31)
        # Note: stovepipe occupies x=23..29 at y=0..5, while x=30..31 at y=1..4 and x=28..31 at y=6 are open,
        # and steam can curl just in front of / beside the pipe with clean contrast!
        kettle_pts = {
            1: [(28, 6, STEAM_MID)],
            2: [(28, 6, STEAM_HI), (29, 5, STEAM_LO)],
            3: [(29, 5, STEAM_HI), (30, 4, STEAM_MID)],
            4: [(29, 4, STEAM_MID), (30, 4, STEAM_HI), (30, 3, STEAM_LO)],
            5: [(30, 3, STEAM_HI), (31, 3, STEAM_MID), (30, 2, STEAM_LO)],
            6: [(30, 2, STEAM_MID), (31, 2, STEAM_HI), (28, 6, STEAM_LO)],
            7: [(31, 1, STEAM_MID), (28, 6, STEAM_MID), (29, 5, STEAM_LO)],
            8: [(31, 1, STEAM_LO), (29, 5, STEAM_HI), (30, 4, STEAM_LO)],
            9: [(30, 4, STEAM_MID), (30, 3, STEAM_HI)],
            10: [(30, 3, STEAM_MID), (31, 2, STEAM_LO)],
            11: [(31, 2, STEAM_LO)],
        }
        for (sx, sy, scol) in kettle_pts.get(f, []):
            safe_set(px, W, H, sx, sy, scol)

        # 3) Gentle simmering vapor wisp above left stew pot lid (x=6..9, y=2..6 — 100% open air!)
        pot_pts = {
            2: [(7, 6, STEAM_LO)],
            3: [(7, 5, STEAM_MID), (8, 6, STEAM_LO)],
            4: [(7, 4, STEAM_MID), (8, 5, STEAM_HI)],
            5: [(8, 4, STEAM_HI), (7, 3, STEAM_LO)],
            6: [(8, 3, STEAM_MID), (9, 2, STEAM_LO)],
            7: [(8, 2, STEAM_LO), (6, 6, STEAM_LO)],
            8: [(6, 5, STEAM_MID), (7, 6, STEAM_LO)],
            9: [(6, 4, STEAM_MID), (7, 5, STEAM_LO)],
            10: [(7, 4, STEAM_LO)],
        }
        for (sx, sy, scol) in pot_pts.get(f, []):
            safe_set(px, W, H, sx, sy, scol)

        frames.append(fr)
    return frames


# =============================================================================
# 11. pirate_isles__pi-lantern-post (16x32, 12f) — Harbor brazier flame & sparks
# =============================================================================
def anim_pi_lantern_post(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    OUTLINE = hex_to_rgba("#141820")
    IRON_DARK = hex_to_rgba("#3a4452")
    IRON_MID = hex_to_rgba("#4e5a6a")
    IRON_HI = hex_to_rgba("#66748a")

    SMOKE_RIM = hex_to_rgba("#5a1a04")
    COAL_RED = hex_to_rgba("#a83808")
    FIRE_ORANGE = hex_to_rgba("#e8760e")
    FIRE_AMBER = hex_to_rgba("#fca424")
    FIRE_GOLD = hex_to_rgba("#ffd04a")
    FIRE_WHITE = hex_to_rgba("#fff2a0")

    flame_ramp = [SMOKE_RIM, COAL_RED, FIRE_ORANGE, FIRE_AMBER, FIRE_GOLD, FIRE_WHITE]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        sway = math.sin(ph) + 0.35 * math.sin(ph * 2.0)

        fr = orig.copy()
        px = fr.load()

        # Clear upper flame crown above the iron rim (y=0..2, x=0..15)
        for y in range(0, 3):
            for x in range(W):
                safe_set(px, W, H, x, y, TRANSPARENT)

        # 1) Churning coals & fire inside the open harbor bowl (y=3..7)
        core_x = 7.5 + 0.9 * sway
        for y in range(3, 8):
            for x in range(3, 13):
                orig_c = opx[x, y]
                if orig_c in (FIRE_ORANGE, FIRE_AMBER, FIRE_GOLD, FIRE_WHITE):
                    dist = math.hypot((x - core_x) * 0.85, (y - 4.2) * 1.1)
                    turb = 0.22 * math.sin(ph * 2.0 - y * 1.1 + x * 0.8)
                    heat = max(0.18, min(0.99, 1.05 - dist * 0.22 + turb))
                    safe_set(px, W, H, x, y, pick_ramp(flame_ramp, heat))

        # 2) Wind-whipped upper flame tongue rising across y=0..2
        tip_x = int(round(7.5 + 1.15 * sway))
        mid_x = int(round(7.5 + 0.65 * sway))

        # Base of crown at y=2 (width ~7-8px, bordered with outline/dark ember like orig `.0AAADAA0.`)
        safe_set(px, W, H, mid_x - 3, 2, OUTLINE)
        safe_set(px, W, H, mid_x + 4, 2, OUTLINE)
        for x in range(mid_x - 2, mid_x + 4):
            d = abs(x - (mid_x + 0.5))
            if d < 0.9:
                col = FIRE_WHITE if f % 3 != 0 else FIRE_GOLD
            elif d < 1.9:
                col = FIRE_AMBER if f % 2 == 0 else SMOKE_RIM
            else:
                col = SMOKE_RIM
            safe_set(px, W, H, x, 2, col)

        # Mid crown at y=1 (width ~5px)
        for x in range(tip_x - 2, tip_x + 3):
            d = abs(x - tip_x)
            if d == 0:
                col = FIRE_WHITE if f in (2, 5, 8, 11) else FIRE_GOLD
            elif d == 1:
                col = FIRE_GOLD if (x + f) % 2 == 0 else SMOKE_RIM
            else:
                col = SMOKE_RIM
            safe_set(px, W, H, x, 1, col)

        # Flame tip at y=0 (2-3px, flickers in height/shape)
        if f not in (4, 10):
            safe_set(px, W, H, tip_x - 1, 0, SMOKE_RIM)
            safe_set(px, W, H, tip_x, 0, FIRE_GOLD if f % 2 == 1 else FIRE_AMBER)
            safe_set(px, W, H, tip_x + 1, 0, SMOKE_RIM)
        else:
            safe_set(px, W, H, tip_x, 0, SMOKE_RIM)
            safe_set(px, W, H, tip_x + 1, 0, FIRE_GOLD)

        # Detached sea-breeze spark drifting off to the side
        if f in (2, 3):
            safe_set(px, W, H, min(14, tip_x + 3), 2 - (f - 2), FIRE_GOLD if f == 2 else FIRE_ORANGE)
        elif f in (8, 9):
            safe_set(px, W, H, max(1, tip_x - 3), 2 - (f - 8), FIRE_GOLD if f == 8 else SMOKE_RIM)

        # Warm rim glint on iron bowl edge
        safe_set(px, W, H, 2, 6, IRON_HI if sway < 0 else IRON_MID)
        safe_set(px, W, H, 13, 6, IRON_HI if sway > 0 else IRON_DARK)

        frames.append(fr)
    return frames


# =============================================================================
# 12. prehistoric__ph-ogv2-mammoth-totem-fire (48x48, 12f) — Ceremonial bonfire
# =============================================================================
def anim_ph_mammoth_totem_fire(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    WHITE = hex_to_rgba("#fcfaf4")
    PALE = hex_to_rgba("#f8eca0")
    GOLD = hex_to_rgba("#ecd060")
    PEACH = hex_to_rgba("#f6cc7c")
    AMBER = hex_to_rgba("#e8a448")
    COPPER = hex_to_rgba("#c67832")
    ORANGE = hex_to_rgba("#d86a44")
    RED = hex_to_rgba("#b84434")
    CRIMSON = hex_to_rgba("#8e2a30")

    fire_ramp = [CRIMSON, RED, ORANGE, COPPER, AMBER, PEACH, GOLD, PALE, WHITE]
    ramp_idx = {c: i for i, c in enumerate(fire_ramp)}

    # Capture bonfire pixels with their exact orig ramp indices so f=0..11 share full golden volume!
    bonfire_pixels = []
    for y in range(30, 41):
        for x in range(15, 33):
            if opx[x, y] in ramp_idx:
                bonfire_pixels.append((x, y, ramp_idx[opx[x, y]]))

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        surge = 0.5 - 0.5 * math.cos(ph)
        sway = math.sin(ph)

        fr = orig.copy()
        px = fr.load()

        # 1) Traveling upward flame tongues & lateral sway anchored to orig's lush golden-white volume
        for (x, y, base_i) in bonfire_pixels:
            # Sample slightly swayed x in orig for organic lateral tongue dance near top/mid
            sx = int(round(x - sway * (39 - y) * 0.14))
            sx = max(15, min(32, sx))
            ref_i = ramp_idx.get(opx[sx, y], base_i)

            w_t = 0.65 * math.sin(ph * 2.0 + y * 0.72 - x * 0.55) + 0.45 * math.cos(ph + x * 0.85)
            w_0 = 0.65 * math.sin(y * 0.72 - x * 0.55) + 0.45 * math.cos(x * 0.85)
            delta = w_t - w_0

            step = 1 if delta > 0.52 else (-1 if delta < -0.55 else 0)
            ni = max(0, min(len(fire_ramp) - 1, ref_i + step))
            safe_set(px, W, H, x, y, fire_ramp[ni])

        # Licking upper flame tongues reaching y=29..31
        for tx_base, p_off in [(20, 0.0), (23, 1.3), (27, 2.6)]:
            lick = math.sin(ph * 2.0 + p_off)
            if lick > 0.22:
                tx = tx_base + (1 if sway > 0.35 else (-1 if sway < -0.35 else 0))
                safe_set(px, W, H, tx, 30, PALE if lick > 0.68 else AMBER)
                if lick > 0.70:
                    safe_set(px, W, H, tx, 29, ORANGE)

        # 2) Rising ceremonial sparks spiraling in front of totem (y=28 -> 21, finishes before f=0)
        spark1_y = 30 - f
        spark1_x = 22 + int(round(1.5 * math.sin(f * 0.7)))
        if 21 <= spark1_y <= 29:
            scol = PALE if f <= 4 else (AMBER if f <= 8 else RED)
            safe_set(px, W, H, spark1_x, spark1_y, scol)

        if 2 <= f <= 10:
            spark2_y = 31 - (f - 1)
            spark2_x = 26 - int(round(1.3 * math.cos(f * 0.65)))
            scol2 = GOLD if f <= 5 else (ORANGE if f <= 8 else CRIMSON)
            safe_set(px, W, H, spark2_x, spark2_y, scol2)

        # 3) Firelight flicker inside the carved totem grate (y=25..28, x=20..26) & skull eyes (19,9),(28,9)
        for y in range(25, 29):
            for x in range(20, 27):
                c = opx[x, y]
                if c in (PEACH, COPPER):
                    w = math.sin(ph * 2.0 - y * 0.8 + x * 0.5)
                    if w > 0.35:
                        safe_set(px, W, H, x, y, PALE if c == PEACH else AMBER)
                    elif w < -0.45:
                        safe_set(px, W, H, x, y, AMBER if c == PEACH else RED)

        if surge > 0.55:
            safe_set(px, W, H, 19, 9, ORANGE if f in (5, 6, 7) else RED)
            safe_set(px, W, H, 28, 9, ORANGE if f in (5, 6, 7) else RED)

        frames.append(fr)
    return frames


# =============================================================================
# 13. sengoku_edo__se-in-hibachi (16x32, 12f) — Glowing sumi charcoal & incense wisp
# =============================================================================
def anim_se_hibachi(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    CHARCOAL = hex_to_rgba("#25181a")
    EMBER_DARK = hex_to_rgba("#79290e")
    EMBER_RED = hex_to_rgba("#c03b1f")
    EMBER_ORANGE = hex_to_rgba("#e4832a")
    EMBER_GOLD = hex_to_rgba("#f6c159")
    EMBER_WHITE = hex_to_rgba("#fce29c")

    ASH_DARK = hex_to_rgba("#a2a096")
    ASH_MID = hex_to_rgba("#bbb9af")
    WISP_LO = hex_to_rgba("#a2a096")
    WISP_MID = hex_to_rgba("#d6cfbc")
    WISP_HI = hex_to_rgba("#f5f0e1")

    ember_ramp = [EMBER_DARK, EMBER_RED, EMBER_ORANGE, EMBER_GOLD, EMBER_WHITE]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        breath = 0.5 - 0.5 * math.cos(ph)

        fr = orig.copy()
        px = fr.load()

        # 1) Glowing sumi charcoal bed & small cozy flame inside ash bowl (x=4..11, y=6..9)
        coal_coords = [
            (5, 9, 0.35), (6, 9, 0.70), (7, 9, 0.90), (8, 9, 0.85), (9, 9, 0.80),
            (6, 8, 0.65), (7, 8, 1.00), (8, 8, 0.92), (9, 8, 0.60),
        ]
        for (cx, cy, weight) in coal_coords:
            flick = 0.5 + 0.5 * math.sin(ph * 2.0 + cx * 0.9 - cy * 0.7)
            v = weight * (0.35 + 0.65 * breath) * (0.72 + 0.28 * flick)
            if (cx, cy) == (5, 9) and v < 0.35:
                safe_set(px, W, H, cx, cy, CHARCOAL)
            elif v > 0.22:
                safe_set(px, W, H, cx, cy, pick_ramp(ember_ramp, min(0.99, v)))
            else:
                safe_set(px, W, H, cx, cy, ASH_MID)

        # Small dancing charcoal flame tongue at y=6..7 above center coals (x=6..9)
        fx = 7 + (1 if math.sin(ph) > 0.25 else 0)
        if breath > 0.18:
            safe_set(px, W, H, fx, 7, EMBER_GOLD if breath > 0.55 else EMBER_ORANGE)
            safe_set(px, W, H, fx + (1 if fx == 7 else -1), 7, EMBER_RED if breath < 0.5 else EMBER_ORANGE)
        if breath > 0.48:
            safe_set(px, W, H, fx, 6, EMBER_WHITE if f == 6 else EMBER_GOLD)
            # Warm inner bowl rim reflection
            safe_set(px, W, H, 5, 7, ASH_MID)
            safe_set(px, W, H, 10, 7, ASH_MID)

        # 2) Delicate warm charcoal-heat / tea-incense wisp rising above y=0..3 (f=2..10 -> zero pop at f=0!)
        wisp_frames = {
            2: [(7, 3, WISP_LO)],
            3: [(7, 3, WISP_MID), (8, 2, WISP_LO)],
            4: [(8, 2, WISP_HI), (7, 1, WISP_LO)],
            5: [(8, 2, WISP_LO), (7, 1, WISP_MID), (7, 0, WISP_LO)],
            6: [(7, 1, WISP_HI), (8, 0, WISP_MID)],
            7: [(8, 1, WISP_MID), (8, 0, WISP_HI), (7, 3, WISP_LO)],
            8: [(9, 0, WISP_LO), (8, 2, WISP_MID)],
            9: [(8, 1, WISP_MID), (7, 2, WISP_LO)],
            10: [(7, 1, WISP_LO)],
        }
        for (wx, wy, wc) in wisp_frames.get(f, []):
            safe_set(px, W, H, wx, wy, wc)

        frames.append(fr)
    return frames


# =============================================================================
# 14. sengoku_edo__se-smithy (64x64, 12f) — Bellows forge fire, sparks & vent smoke
#     NOTE: Tile index 8 (x=0..15, y=32..47) is `-1` and MUST remain transparent!
# =============================================================================
def anim_se_smithy(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    DARK_INT = hex_to_rgba("#170f0e")
    BRICK_DIM = hex_to_rgba("#79290e")
    BRICK_WARM = hex_to_rgba("#b24818")
    FORGE_ORANGE = hex_to_rgba("#e4832a")
    FORGE_GOLD = hex_to_rgba("#f6c159")
    FORGE_WHITE = hex_to_rgba("#fff0b8")

    STONE_BASE = hex_to_rgba("#4f4f57")
    STONE_LIT = hex_to_rgba("#818189")
    ANVIL_LIT = hex_to_rgba("#d8b08c")

    SMOKE_0 = hex_to_rgba("#373f53")
    SMOKE_1 = hex_to_rgba("#4a5368")
    SMOKE_2 = hex_to_rgba("#5f697e")
    SMOKE_3 = hex_to_rgba("#788396")
    SMOKE_4 = hex_to_rgba("#95a0af")

    forge_ramp = [BRICK_DIM, BRICK_WARM, FORGE_ORANGE, FORGE_GOLD, FORGE_WHITE]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        # Bellows blast cycle: swells brightly around f=4..6, breathes rhythmically
        blast = 0.5 - 0.5 * math.cos(ph)

        fr = orig.copy()
        px = fr.load()

        # 1) Open blacksmith forge fire (x=38..45, y=47..52)
        sway = 0.65 * math.sin(ph * 2.0)
        for y in range(47, 53):
            for x in range(38, 46):
                if y == 47:
                    # Flame crests licking onto stone firebox lintel during bellows blast
                    lick = math.sin(ph * 2.0 - x * 0.9) + blast * 0.85
                    safe_set(px, W, H, x, y, FORGE_ORANGE if lick > 0.95 else (BRICK_WARM if lick > 0.65 else STONE_BASE))
                else:
                    dx = (x - (41.5 + sway * 0.45)) / 4.2
                    dy = (y - 50.0) / 2.6
                    core = max(0.0, 1.0 - 0.55 * (dx * dx + dy * dy))
                    turb = 0.18 * math.sin(ph * 2.0 + x * 0.85 - y * 1.1)
                    heat = core * (0.68 + 0.42 * blast) + turb
                    safe_set(px, W, H, x, y, pick_ramp(forge_ramp, max(0.25, min(0.99, heat))))

        # Chimney hood glowing brick joints (y=40..45, x=36..47 where opx == BRICK_DIM)
        for y in range(40, 46):
            for x in range(36, 48):
                if opx[x, y] == BRICK_DIM:
                    glow = blast * (1.0 - (45 - y) * 0.14) + 0.2 * math.sin(ph + y)
                    if glow > 0.55:
                        safe_set(px, W, H, x, y, FORGE_ORANGE if glow > 0.78 else BRICK_WARM)

        # Warm rim light on forge side stones (x=36..37, 46..47, y=48..52) & anvil horn (x=52..53, y=52)
        if blast > 0.48:
            for y in range(49, 52):
                safe_set(px, W, H, 37, y, STONE_LIT)
                safe_set(px, W, H, 46, y, STONE_LIT)
            safe_set(px, W, H, 52, 52, ANVIL_LIT)

        # 2) Ballistic forge sparks shooting into the dark workshop (x=33..55, y=41..51 — far from x<16!)
        sparks = [
            # (start_f, duration, x0, y0, vx, vy)
            (1, 5, 45.0, 49.0, 1.3, -0.8),
            (3, 5, 38.0, 49.0, -1.0, -0.6),
            (5, 5, 44.0, 48.0, 1.6, -0.4),
            (7, 4, 40.0, 48.0, -0.8, -1.1),
        ]
        for (sf, dur, x0, y0, vx, vy) in sparks:
            age = f - sf
            if 0 <= age < dur:
                sx = int(round(x0 + vx * age))
                sy = int(round(y0 + vy * age + 0.22 * age * age))
                if 32 <= sx <= 58 and 37 <= sy <= 58 and opx[sx, sy] == DARK_INT:
                    sc = FORGE_WHITE if age == 0 else (FORGE_GOLD if age <= 1 else (FORGE_ORANGE if age <= 2 else BRICK_DIM))
                    safe_set(px, W, H, sx, sy, sc)

        # 3) Roof smoke-vent louvers (x=22..41, y=9..11) & rising smoke wisps in sky pocket (x=44..52, y=0..3)
        smoke_ramp = [SMOKE_0, SMOKE_1, SMOKE_2, SMOKE_3, SMOKE_4]
        for y in range(9, 12):
            for x in range(22, 42):
                w = math.sin(ph - x * 0.35 + y * 0.9) * (0.35 + 0.65 * blast)
                if w > 0.38:
                    safe_set(px, W, H, x, y, SMOKE_2 if w > 0.68 else SMOKE_0)

        # Exterior smoke curl drifting off right side of roof monitor (x=44..51, y=0..3 — transparent in orig!)
        if 1 <= f <= 11:
            u = f / 12.0
            s_env = math.sin(u * math.pi)
            cx = 44.5 + u * 5.5
            cy = 3.2 - u * 2.8
            for y in range(0, 4):
                for x in range(44, 53):
                    if opx[x, y][3] == 0:
                        d = math.hypot((x - cx) * 0.85, (y - cy) * 1.1)
                        if d < 1.8 * s_env + 0.35:
                            if d > 1.0 and (x + y + f) % 2 != 0:
                                continue
                            idx = min(4, int((1.0 - d / 2.2) * 4.5 * s_env))
                            safe_set(px, W, H, x, y, smoke_ramp[idx])

        frames.append(fr)
    return frames


# =============================================================================
# 15. gothic_manor__gm-display-case (32x32, 8f) — Relic gleam, skull eyes & glass
# =============================================================================
def anim_gm_display_case(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    VELVET = hex_to_rgba("#521925")
    VELVET_DEEP = hex_to_rgba("#36111a")
    GLASS_LO = hex_to_rgba("#6a7f9e")
    GLASS_MID = hex_to_rgba("#747b92")
    GLASS_HI = hex_to_rgba("#9fb0c4")
    BONE = hex_to_rgba("#d6d0d0")
    SOCKET_DARK = hex_to_rgba("#17141f")

    GOLD_BASE = hex_to_rgba("#bf9b4d")
    GOLD_HI = hex_to_rgba("#e3c477")
    GOLD_SPARK = hex_to_rgba("#f6e2a4")
    RUBY_BASE = hex_to_rgba("#b54a52")
    RUBY_BRIGHT = hex_to_rgba("#e46d74")
    RUBY_CORE = hex_to_rgba("#f7b2b0")

    # Golden ring perimeter pixels around (18.5, 8.5)
    ring_pts = [
        (17, 7), (18, 7), (19, 7), (20, 7),
        (21, 8), (21, 9),
        (20, 10), (19, 10), (18, 10), (17, 10),
        (16, 9), (16, 8),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        pulse = 0.5 - 0.5 * math.cos(ph)

        fr = orig.copy()
        px = fr.load()

        # 1) Rotating golden glint orbiting the golden relic ring + central arcane shimmer
        head_idx = (f * len(ring_pts)) // N
        for i, (rx, ry) in enumerate(ring_pts):
            dist = min((i - head_idx) % len(ring_pts), (head_idx - i) % len(ring_pts))
            if dist == 0:
                safe_set(px, W, H, rx, ry, GOLD_SPARK)
            elif dist == 1:
                safe_set(px, W, H, rx, ry, GOLD_HI)
            elif dist >= 4:
                safe_set(px, W, H, rx, ry, GOLD_BASE)

        # Ruby gem at (19, 11) & inner ring velvet aura (x=17..20, y=8..9)
        if pulse > 0.65:
            safe_set(px, W, H, 19, 11, RUBY_CORE)
            safe_set(px, W, H, 18, 11, RUBY_BASE)
            safe_set(px, W, H, 20, 11, RUBY_BASE)
            safe_set(px, W, H, 18, 8, RUBY_BASE)
            safe_set(px, W, H, 19, 9, RUBY_BASE)
        elif pulse > 0.25:
            safe_set(px, W, H, 19, 11, RUBY_BRIGHT)
            safe_set(px, W, H, 18 + (f % 2), 8 + (f // 4), VELVET_DEEP)

        # 2) Haunted skull eye sockets at (9, 9) and (11, 9) awakening in sync with ruby!
        eye_col = SOCKET_DARK
        if f in (3, 5):
            eye_col = RUBY_BASE
        elif f == 4:
            eye_col = RUBY_CORE
        elif f in (2, 6):
            eye_col = VELVET
        safe_set(px, W, H, 9, 9, eye_col)
        safe_set(px, W, H, 11, 9, eye_col)

        # 3) Travelling moonlight sheen across the glass case (sweeps x=5..26 across f=1..7)
        sheen_x0 = 4 + f * 3
        for y in range(4, 15):
            sx = sheen_x0 + (y - 4) // 2
            if 4 <= sx <= 27 and opx[sx, y] == VELVET:
                safe_set(px, W, H, sx, y, GLASS_HI if 6 <= y <= 11 else GLASS_LO)
            if 4 <= sx + 1 <= 27 and opx[sx + 1, y] == VELVET and 5 <= y <= 10:
                safe_set(px, W, H, sx + 1, y, GLASS_MID)

        frames.append(fr)
    return frames


# =============================================================================
# 16. murim_wuxia__mu-in-screen-dragon (48x32, 8f) — Flowing Dragon Qi & Jade Mist
# =============================================================================
def anim_mu_screen_dragon(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # 6 painted silk panel interior x-ranges (wooden borders stay 100% untouched!)
    panels = [(4, 9), (11, 16), (18, 23), (25, 30), (32, 37), (39, 44)]

    QI_COPPER = hex_to_rgba("#d07a2c")
    QI_GOLD0 = hex_to_rgba("#d4ac38")
    QI_AMBER = hex_to_rgba("#e8a448")
    QI_GOLD1 = hex_to_rgba("#ecd060")
    QI_PALE = hex_to_rgba("#f8eca0")
    QI_WHITE = hex_to_rgba("#fcfaf4")

    JADE_DEEP = hex_to_rgba("#144a50")
    JADE_DARK = hex_to_rgba("#20706c")
    JADE_MID = hex_to_rgba("#3c9888")
    JADE_MIST0 = hex_to_rgba("#6cbca0")
    JADE_MIST1 = hex_to_rgba("#a4dcc0")
    SILK_CREAM = hex_to_rgba("#faf3dc")
    SILK_WARM = hex_to_rgba("#f2e8c4")

    SEAL_DARK = hex_to_rgba("#8e2a30")
    SEAL_RED = hex_to_rgba("#b84434")
    SEAL_GLOW = hex_to_rgba("#d85c48")

    qi_ramp = [QI_COPPER, QI_GOLD0, QI_AMBER, QI_GOLD1, QI_PALE, QI_WHITE]
    qi_set = set(qi_ramp)
    qi_idx = {c: i for i, c in enumerate(qi_ramp)}

    mist_ramp = [JADE_DARK, JADE_MID, JADE_MIST0, JADE_MIST1, SILK_CREAM, QI_WHITE]
    mist_set = {JADE_DARK, JADE_MID, JADE_MIST0, JADE_MIST1}
    mist_idx = {c: i for i, c in enumerate(mist_ramp)}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Golden Cloud-Dragon Qi circulating left-to-right across the 6 panels (y=5..12)
        # Wave center sweeps across x=4..44 over t=0..1
        wave_cx = 4.0 + t * 40.0
        for (x0, x1) in panels:
            for y in range(5, 13):
                for x in range(x0, x1 + 1):
                    c = opx[x, y]
                    # Circular wrap distance along the 40px span
                    dx = (x - wave_cx) % 40.0
                    if dx > 20.0:
                        dx -= 40.0

                    if c in qi_set:
                        bi = qi_idx[c]
                        if abs(dx) < 4.5:
                            boost = 2 if abs(dx) < 2.0 else 1
                            safe_set(px, W, H, x, y, qi_ramp[min(5, bi + boost)])
                        elif abs(dx) > 13.0 and bi > 0:
                            safe_set(px, W, H, x, y, qi_ramp[max(0, bi - 1)])
                    elif c in (JADE_DEEP, JADE_DARK, JADE_MID) and 6 <= y <= 11:
                        # Dragon scales & storm clouds shimmer when Qi crest passes
                        if abs(dx) < 3.2:
                            safe_set(px, W, H, x, y, JADE_MIST0 if c == JADE_MID else JADE_MID)
                    elif c in (SILK_CREAM, SILK_WARM) and 7 <= y <= 10:
                        # Subtle golden Qi mote trailing along dragon path
                        dragon_y = 8.5 + 1.2 * math.sin(x * 0.35)
                        if abs(dx) < 1.8 and abs(y - dragon_y) < 1.1:
                            safe_set(px, W, H, x, y, QI_PALE)

            # 2) Drifting celadon mountain mist & waterfall shimmer in lower landscape (y=13..24)
            for y in range(13, 25):
                for x in range(x0, x1 + 1):
                    c = opx[x, y]
                    if c in mist_set:
                        w_t = math.sin(ph - x * 0.28 + y * 0.45)
                        w_0 = math.sin(-x * 0.28 + y * 0.45)
                        diff = w_t - w_0
                        bi = mist_idx[c]
                        if diff > 0.65:
                            safe_set(px, W, H, x, y, mist_ramp[min(5, bi + 1)])
                        elif diff < -0.75 and bi > 0:
                            safe_set(px, W, H, x, y, mist_ramp[max(0, bi - 1)])

        # Cinnabar artist seal at (5,6..7) pulses warmly as Qi originates in Panel 1
        if f in (1, 7):
            safe_set(px, W, H, 5, 6, SEAL_GLOW)
            safe_set(px, W, H, 5, 7, SEAL_RED)
        elif f == 2:
            safe_set(px, W, H, 5, 6, SEAL_RED)
            safe_set(px, W, H, 5, 7, SEAL_DARK)

        frames.append(fr)
    return frames


# =============================================================================
# 17. pirate_isles__pi-totem (16x32, 8f) — Tiki jade crest & twin spirit faces
# =============================================================================
def anim_pi_totem(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    TEAL_DEEP = hex_to_rgba("#0c2e30")
    TEAL_MID = hex_to_rgba("#247a76")
    TEAL_BRIGHT = hex_to_rgba("#349690")
    TEAL_GLOW = hex_to_rgba("#6cd4ca")
    TEAL_WHITE = hex_to_rgba("#dcf8f2")

    EYE_WHITE = hex_to_rgba("#ffffff")
    PUPIL_DARK = hex_to_rgba("#1c1418")
    RED_LIP = hex_to_rgba("#cc4232")
    ORANGE_GLOW = hex_to_rgba("#f07838")
    GOLD_GLOW = hex_to_rgba("#ffd04a")
    TEETH = hex_to_rgba("#eeeadc")

    jade_ramp = [TEAL_DEEP, TEAL_MID, TEAL_BRIGHT, TEAL_GLOW, TEAL_WHITE]

    # Jade inlay positions in top headdress (y=0..6)
    jade_pts = [
        (7, 6), (8, 6),
        (4, 5), (11, 5),
        (4, 2), (11, 2),
        (6, 1), (7, 1), (8, 1), (9, 1),
        (7, 0), (8, 0),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Cascading turquoise spirit wave up the headdress jade inlays (y=6 -> y=0)
        for (jx, jy) in jade_pts:
            # orig at y=1 has AA at x=6,9; only touch actual jade or crest center
            if opx[jx, jy] not in (TEAL_BRIGHT, TEAL_DEEP):
                continue
            w = 0.5 - 0.5 * math.cos(ph - (6 - jy) * 0.45)
            safe_set(px, W, H, jx, jy, pick_ramp(jade_ramp, min(0.99, 0.35 + 0.65 * w)))

        # Tiny mystical sea-spirit motes flanking crown at y=0..1 on peak frames (f=3..6)
        if f in (4, 5):
            safe_set(px, W, H, 4, 0, TEAL_GLOW if f == 4 else TEAL_MID)
            safe_set(px, W, H, 11, 0, TEAL_GLOW if f == 5 else TEAL_MID)

        # 2) Lower Tiki Face awakening (y=17..22: eyes at x=5..6 & 9..10, mouth y=21..22)
        lo_pulse = 0.5 - 0.5 * math.cos(ph - 0.3)
        if lo_pulse > 0.55:
            # Eyes ignite with turquoise spirit flame & pupils shift/glow
            p_col = TEAL_WHITE if f in (2, 3) else TEAL_GLOW
            safe_set(px, W, H, 6, 18, p_col)
            safe_set(px, W, H, 10, 18, p_col)
            safe_set(px, W, H, 5, 17, TEAL_WHITE)
            safe_set(px, W, H, 9, 17, TEAL_WHITE)
            # Mouth glows warm ember-gold between teeth
            for mx in range(6, 10):
                if (mx + f) % 2 == 0:
                    safe_set(px, W, H, mx, 21, GOLD_GLOW if f == 3 else TEETH)
                safe_set(px, W, H, mx, 22, ORANGE_GLOW)
        elif f in (5, 6):
            # Pupils glance left before returning right at f=0
            safe_set(px, W, H, 5, 18, PUPIL_DARK)
            safe_set(px, W, H, 6, 18, EYE_WHITE)
            safe_set(px, W, H, 9, 18, PUPIL_DARK)
            safe_set(px, W, H, 10, 18, EYE_WHITE)

        # 3) Upper Tiki Face awakening (y=8..13: eyes at x=5..6 & 9..10, mouth y=12..13, staggered!)
        hi_pulse = 0.5 - 0.5 * math.cos(ph - 1.6)
        if hi_pulse > 0.52:
            p_col = GOLD_GLOW if f == 5 else (TEAL_GLOW if f == 4 else ORANGE_GLOW)
            safe_set(px, W, H, 6, 9, p_col)
            safe_set(px, W, H, 10, 9, p_col)
            for mx in range(6, 10):
                safe_set(px, W, H, mx, 13, GOLD_GLOW if (f == 5 and mx in (7, 8)) else ORANGE_GLOW)
            if f == 5:
                safe_set(px, W, H, 7, 12, GOLD_GLOW)
                safe_set(px, W, H, 8, 12, GOLD_GLOW)
        elif f in (1, 2):
            # Subtle glance left while lower face glows
            safe_set(px, W, H, 5, 9, PUPIL_DARK)
            safe_set(px, W, H, 6, 9, EYE_WHITE)
            safe_set(px, W, H, 9, 9, PUPIL_DARK)
            safe_set(px, W, H, 10, 9, EYE_WHITE)

        frames.append(fr)
    return frames


# =============================================================================
# 18. prehistoric__ph-totem (16x48, 8f) — Ascending shamanic totem awakening
# =============================================================================
def anim_ph_totem(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    PLUME_DARK = hex_to_rgba("#4a1414")
    CRIMSON = hex_to_rgba("#a83a2a")
    RUST = hex_to_rgba("#d0603a")
    OCHRE = hex_to_rgba("#cc6c2c")
    AMBER = hex_to_rgba("#e69a4a")
    GOLD_CROWN = hex_to_rgba("#bc9a45")
    GOLD_BRIGHT = hex_to_rgba("#f4ca6c")
    BONE = hex_to_rgba("#ebe2c8")
    PUPIL = hex_to_rgba("#1e1517")

    spirit_ramp = [PLUME_DARK, CRIMSON, RUST, OCHRE, AMBER, GOLD_BRIGHT, BONE]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        # Ascending ancestral spirit wave from y=42 up to y=1
        wave_y = 43.0 - t * 42.0

        fr = orig.copy()
        px = fr.load()

        # 1) Lower Crimson Maw (y=37..40, x=4..10; center EE at x=7..8, y=38..39)
        d_low = abs(38.5 - wave_y)
        if d_low < 11.0 or f in (1, 2, 3):
            v = max(0.0, 1.0 - d_low / 11.0)
            if f in (1, 2):
                v = max(v, 0.75 if f == 1 else 0.95)
            c_core = pick_ramp(spirit_ramp, min(0.99, v))
            for y in (38, 39):
                for x in (7, 8):
                    safe_set(px, W, H, x, y, c_core)
            if v > 0.55:
                for x in range(5, 10):
                    if opx[x, 37] == CRIMSON:
                        safe_set(px, W, H, x, 37, AMBER if v > 0.8 else RUST)
                    if opx[x, 40] == CRIMSON:
                        safe_set(px, W, H, x, 40, AMBER if v > 0.8 else RUST)

        # 2) Middle Fierce Beast Brows (y=27, x=4..6 & 9..11), Pupils (5,28),(10,28) & Fangs (y=31)
        if f in (2, 3, 4, 5):
            intense = f in (3, 4)
            brow_c = GOLD_BRIGHT if intense else AMBER
            eye_c = GOLD_BRIGHT if f == 3 else (AMBER if f == 4 else CRIMSON)
            for x in (4, 5, 6, 9, 10, 11):
                safe_set(px, W, H, x, 27, brow_c)
            safe_set(px, W, H, 5, 28, eye_c)
            safe_set(px, W, H, 10, 28, eye_c)
            if intense:
                for x in (5, 7, 9, 11):
                    safe_set(px, W, H, x, 31, GOLD_BRIGHT if (x + f) % 2 == 0 else BONE)

        # 3) Upper All-Seeing Eyes (x=4..6 & 9..11, y=16..18) & Beak (8, 19..20)
        if f in (3, 4, 5, 6):
            peak = f in (4, 5)
            pupil_c = BONE if f == 5 else (GOLD_BRIGHT if f == 4 else CRIMSON)
            ring_c = GOLD_BRIGHT if peak else AMBER
            safe_set(px, W, H, 5, 17, pupil_c)
            safe_set(px, W, H, 10, 17, pupil_c)
            if peak:
                safe_set(px, W, H, 4, 17, RUST)
                safe_set(px, W, H, 6, 17, RUST)
                safe_set(px, W, H, 9, 17, RUST)
                safe_set(px, W, H, 11, 17, RUST)
            safe_set(px, W, H, 8, 19, GOLD_BRIGHT if peak else AMBER)
            safe_set(px, W, H, 8, 20, AMBER if peak else OCHRE)
        elif f == 7:
            safe_set(px, W, H, 5, 17, PLUME_DARK)
            safe_set(px, W, H, 10, 17, PLUME_DARK)

        # 4) Golden Bird Crown (y=5..10), Crown Gem (8,4) & Feather Plumes (y=1..4)
        if f in (5, 6, 7):
            gem_c = BONE if f == 6 else GOLD_BRIGHT
            safe_set(px, W, H, 8, 4, gem_c)
            for y in range(5, 10):
                for x in range(3, 13):
                    if opx[x, y] == GOLD_CROWN and (x + y + f) % 2 == 0:
                        safe_set(px, W, H, x, y, GOLD_BRIGHT)
            # Plumes glow crimson-amber & sway 1px at tips y=1..2
            plume_c = AMBER if f == 6 else CRIMSON
            for y in range(1, 5):
                for x in range(2, 14):
                    if opx[x, y] == PLUME_DARK:
                        safe_set(px, W, H, x, y, TRANSPARENT if y <= 2 and f == 6 else plume_c)
            if f == 6:
                safe_set(px, W, H, 3, 1, GOLD_BRIGHT)
                safe_set(px, W, H, 9, 1, GOLD_BRIGHT)
                safe_set(px, W, H, 13, 1, GOLD_BRIGHT)
                safe_set(px, W, H, 4, 2, AMBER)
                safe_set(px, W, H, 9, 2, AMBER)
                safe_set(px, W, H, 13, 2, AMBER)

        frames.append(fr)
    return frames


# =============================================================================
# 19. prehistoric__ph-totem-b (16x48, 8f) — Four-beast shamanic spirit totem
#     NOTE: Tile index 0 (x=0..15, y=0..15) is `-1` and MUST remain transparent!
# =============================================================================
def anim_ph_totem_b(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    DARK_CORE = hex_to_rgba("#120c0d")
    PUPIL = hex_to_rgba("#1e1517")
    WOOD_GROOVE = hex_to_rgba("#371f13")
    WOOD_WARM = hex_to_rgba("#845535")
    CRIMSON = hex_to_rgba("#a83a2a")
    OCHRE = hex_to_rgba("#cc6c2c")
    AMBER = hex_to_rgba("#e69a4a")
    GOLD_BRIGHT = hex_to_rgba("#f4ca6c")
    BONE = hex_to_rgba("#ebe2c8")

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # STRICT BOUNDARY: Never touch y < 16 (tile 0 is `-1`!)
        # 1) Bottom Owl/Beast Eyes (y=36..38, x=4..6 & 9..11) & Beak (8, 39..40) — active f=1,2,3,4
        if f in (1, 2, 3, 4):
            peak = f in (2, 3)
            p_col = BONE if f == 2 else (GOLD_BRIGHT if f == 3 else CRIMSON)
            safe_set(px, W, H, 5, 37, p_col)
            safe_set(px, W, H, 10, 37, p_col)
            if peak:
                safe_set(px, W, H, 4, 37, CRIMSON)
                safe_set(px, W, H, 6, 37, CRIMSON)
                safe_set(px, W, H, 9, 37, CRIMSON)
                safe_set(px, W, H, 11, 37, CRIMSON)
            safe_set(px, W, H, 8, 39, GOLD_BRIGHT if peak else AMBER)
            safe_set(px, W, H, 8, 40, AMBER if peak else OCHRE)
            # Carved horizontal groove at y=33 glows softly
            if peak:
                for x in range(5, 11):
                    safe_set(px, W, H, x, 33, OCHRE if (x + f) % 2 == 0 else WOOD_WARM)

        # 2) Middle Crimson Maw (y=27..30, x=4..10; center AA at x=7..8, y=28..29) — active f=3,4,5,6
        if f in (3, 4, 5, 6):
            peak = f in (4, 5)
            core_c = GOLD_BRIGHT if f == 4 else (AMBER if f == 5 else CRIMSON)
            for y in (28, 29):
                for x in (7, 8):
                    safe_set(px, W, H, x, y, core_c)
            if peak:
                for x in range(5, 10):
                    if opx[x, 27] == CRIMSON:
                        safe_set(px, W, H, x, 27, AMBER)
                    if opx[x, 30] == CRIMSON:
                        safe_set(px, W, H, x, 30, AMBER)
                for x in range(5, 11):
                    safe_set(px, W, H, x, 23, OCHRE if (x + f) % 2 == 0 else WOOD_WARM)

        # 3) Top Fierce Beast Brows (y=17, x=4..6 & 9..11), Eyes (5,18),(10,18) & Fangs (y=21) — active f=5,6,7,1
        if f in (5, 6, 7, 1):
            peak = f in (6, 7)
            brow_c = GOLD_BRIGHT if f == 6 else (AMBER if f == 7 else OCHRE)
            eye_c = BONE if f == 6 else (GOLD_BRIGHT if f == 7 else CRIMSON)
            for x in (4, 5, 6, 9, 10, 11):
                safe_set(px, W, H, x, 17, brow_c)
            safe_set(px, W, H, 5, 18, eye_c)
            safe_set(px, W, H, 10, 18, eye_c)
            if peak:
                for x in (5, 7, 9, 11):
                    safe_set(px, W, H, x, 21, GOLD_BRIGHT if (x + f) % 2 == 0 else BONE)
                # Subtle lateral spirit ember motes at x=1, 14 (strictly y >= 17!)
                safe_set(px, W, H, 1, 18 if f == 6 else 17, AMBER if f == 6 else CRIMSON)
                safe_set(px, W, H, 14, 18 if f == 6 else 17, AMBER if f == 6 else CRIMSON)

        frames.append(fr)
    return frames


# =============================================================================
# Dispatch Table & Strip Builder
# =============================================================================
ANIMATORS = {
    "sengoku_edo__se-in-lantern-hang": anim_se_lantern_hang,
    "sengoku_edo__se-ogv2-nobori-banner-row": anim_se_nobori_banner_row,
    "gothic_manor__gm-clock": anim_gm_clock,
    "sengoku_edo__se-onsen": anim_se_onsen,
    "gothic_manor__gm-dead-tree-crows": anim_gm_dead_tree_crows,
    "murim_wuxia__mu-terrain-lotus-water": anim_mu_lotus_water,
    "pirate_isles__pi-bamboo-raft": anim_pi_bamboo_raft,
    "pirate_isles__pi-fishing-boat": anim_pi_fishing_boat,
    "prehistoric__ph-ogv2-dino-egg-nest": anim_ph_dino_egg_nest,
    "sengoku_edo__se-chozuya": anim_se_chozuya,
    "gothic_manor__gm-stove": anim_gm_stove,
    "pirate_isles__pi-lantern-post": anim_pi_lantern_post,
    "prehistoric__ph-ogv2-mammoth-totem-fire": anim_ph_mammoth_totem_fire,
    "sengoku_edo__se-in-hibachi": anim_se_hibachi,
    "sengoku_edo__se-smithy": anim_se_smithy,
    "gothic_manor__gm-display-case": anim_gm_display_case,
    "murim_wuxia__mu-in-screen-dragon": anim_mu_screen_dragon,
    "pirate_isles__pi-totem": anim_pi_totem,
    "prehistoric__ph-totem": anim_ph_totem,
    "prehistoric__ph-totem-b": anim_ph_totem_b,
}


def assert_empty_minus_one_cells(slug: str, frames: list[Image.Image], w_tiles: int, h_tiles: int, tiles: list[int], ts: int):
    for ti, tid in enumerate(tiles):
        if tid != -1:
            continue
        col = ti % w_tiles
        row = ti // w_tiles
        x0, y0 = col * ts, row * ts
        for fi, fr in enumerate(frames):
            fpx = fr.load()
            for y in range(y0, y0 + ts):
                for x in range(x0, x0 + ts):
                    if fpx[x, y][3] != 0:
                        raise AssertionError(
                            f"{slug}: frame {fi} encroached `-1` empty tile cell ({col},{row}) at ({x},{y})!"
                        )


def main():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    items = manifest["items"]
    assert len(items) == 20, f"Expected 20 items, found {len(items)}"

    for idx, it in enumerate(items):
        slug = it["slug"]
        orig_path = Path(it["origPng"])
        strip_path = Path(it["stripPng"])
        strip_path.parent.mkdir(parents=True, exist_ok=True)

        orig = Image.open(orig_path).convert("RGBA")
        W, H = orig.size
        N = it["frames"]

        if slug not in ANIMATORS:
            raise KeyError(f"Missing animator for {slug}")

        frames = ANIMATORS[slug](orig, N)
        assert len(frames) == N, f"{slug}: expected {N} frames, got {len(frames)}"

        # Hard guarantee: frame 0 == orig byte-for-byte
        frames[0] = orig.copy()

        # Hard guarantee: multi-tile `-1` empty cells stay 100% transparent
        assert_empty_minus_one_cells(slug, frames, it["w"], it["h"], it["tiles"], it["tileSize"])

        strip = Image.new("RGBA", (W * N, H), TRANSPARENT)
        for fi, fr in enumerate(frames):
            strip.paste(fr, (fi * W, 0))

        strip.save(strip_path)
        uniq = len({fr.tobytes() for fr in frames})
        print(f"[{idx + 1:02d}/20] {slug:45s} -> {strip.size[0]:4d}x{strip.size[1]:2d} ({uniq}/{N} unique)")


if __name__ == "__main__":
    main()
