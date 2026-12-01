#!/usr/bin/env python3
"""
Carbon Pixel-Art Animator — Worker W3 Wave 1 (20 assets)
Themes: Pirate Isles · Sengoku/Edo · Murim Wuxia · Gothic Manor · Prehistoric

Rules enforced:
  - Frame 0 is 100% byte-identical to origPng.
  - Binary alpha only (0 or 255).
  - Zero newly introduced pure black (#000000) pixels.
  - Localized, physically grounded looping animations parameterized by t = f / N (8f / 12f).
  - Palette-locked / palette-harmonious color ramps per sprite.
"""

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
MANIFEST_PATH = HERE / "wave1_manifest.json"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        r, g, b = 12, 12, 18
    return (r, g, b, 255)


TRANSPARENT = (0, 0, 0, 0)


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
# 00. gothic_manor__gm-bld-fountain (48x64, 12f) — Moonlit water ripples & drips
# =============================================================================
def anim_gm_fountain(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()
    DEEP = hex_to_rgba("#13202d")
    DARK = hex_to_rgba("#1c2f41")
    MID = hex_to_rgba("#39596f")
    GLINT = hex_to_rgba("#6c8fa6")
    FOAM = hex_to_rgba("#b8b2b6")

    # Water pool mask inside stone basin (y=38..51)
    water_pool = set()
    for y in range(38, 52):
        for x in range(6, 42):
            if opx[x, y] in (DEEP, DARK, MID):
                water_pool.add((x, y))

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # 1) Concentric elliptical ripples around central pedestal (23.5, 43.0)
        #    plus secondary ripples around left (13, 41) & right (34, 42) drip points
        phase = 2.0 * math.pi * t
        for (x, y) in water_pool:
            # Keep outer rim shadow mostly DARK except gentle wave
            orig_c = opx[x, y]
            dx0 = (x - 23.5) / 1.9
            dy0 = (y - 43.0)
            dist0 = math.hypot(dx0, dy0)

            dxL = (x - 13.0) / 1.5
            dyL = (y - 41.0)
            distL = math.hypot(dxL, dyL)

            dxR = (x - 34.0) / 1.5
            dyR = (y - 42.0)
            distR = math.hypot(dxR, dyR)

            w0 = math.sin(dist0 * 1.45 - phase)
            wL = math.sin(distL * 1.6 - phase + 0.6)
            wR = math.sin(distR * 1.6 - phase - 2.1)
            val = 0.50 * w0 + 0.30 * wL + 0.25 * wR

            if orig_c == DARK:
                if val > 0.62 and 39 <= y <= 46:
                    safe_set(px, W, H, x, y, MID)
            else:
                # Reset baseline pool then paint traveling crests
                if val > 0.76:
                    safe_set(px, W, H, x, y, GLINT if (x + y + f) % 3 == 0 else MID)
                elif val > 0.48:
                    safe_set(px, W, H, x, y, MID)
                elif val > 0.18:
                    safe_set(px, W, H, x, y, DARK)
                else:
                    safe_set(px, W, H, x, y, DEEP)

        # Preserve smooth continuity with f=0's left highlight bar at y=41, x=9..16
        fade0 = max(0.0, math.cos(phase))
        if fade0 > 0.35:
            for x in range(10, 16):
                if (x + f) % 2 == 0:
                    safe_set(px, W, H, x, 41, MID)

        # 2) Alternating water droplets falling from pedestal/angel lip into basin
        # Left trickle: f = 1..5, splash at f = 5,6
        if 1 <= f <= 4:
            dy = 31 + (f - 1) * 2
            safe_set(px, W, H, 19, dy, GLINT)
            if dy + 1 <= 39:
                safe_set(px, W, H, 19, dy + 1, FOAM)
        elif f == 5:
            safe_set(px, W, H, 18, 40, FOAM)
            safe_set(px, W, H, 20, 40, GLINT)
            safe_set(px, W, H, 19, 41, GLINT)
        elif f == 6:
            safe_set(px, W, H, 17, 41, MID)
            safe_set(px, W, H, 21, 41, MID)

        # Right trickle: f = 7..10, splash at f = 11
        if 7 <= f <= 10:
            dy = 31 + (f - 7) * 2
            safe_set(px, W, H, 28, dy, GLINT)
            if dy + 1 <= 39:
                safe_set(px, W, H, 28, dy + 1, FOAM)
        elif f == 11:
            safe_set(px, W, H, 27, 40, GLINT)
            safe_set(px, W, H, 29, 40, FOAM)
            safe_set(px, W, H, 28, 41, MID)

        frames.append(fr)
    return frames


# =============================================================================
# 01. pirate_isles__pi-lighthouse (32x96, 12f) — Rotating Fresnel beacon & beam
# =============================================================================
def anim_pi_lighthouse(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_WHITE = hex_to_rgba("#fff2a0")
    C_GOLD = hex_to_rgba("#ffd04a")
    C_WARM = hex_to_rgba("#f0c43a")
    C_AMBER = hex_to_rgba("#fca424")
    C_OCHRE = hex_to_rgba("#c89650")
    C_DIM = hex_to_rgba("#ae7838")
    C_DARKGLASS = hex_to_rgba("#603c26")
    C_MULLION_DARK = hex_to_rgba("#2a323e")
    C_MULLION_LIT = hex_to_rgba("#4e5a6a")

    glass_ramp = [C_DARKGLASS, C_DIM, C_OCHRE, C_AMBER, C_WARM, C_GOLD, C_WHITE]

    # At f=0, hotspot is at left-front (~ -0.65 rad from front, i.e. x ~ 12.8)
    theta0 = -0.65
    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        theta = theta0 + 2.0 * math.pi * t
        # Beam unit vector: sin(theta) = horizontal (-1 left, +1 right), cos(theta) = depth (+1 front, -1 back)
        bx = math.sin(theta)
        bz = math.cos(theta)

        fr = orig.copy()
        px = fr.load()

        # 1) Lantern cylinder interior (x=11..15 left pane, x=17..21 right pane, y=12..20)
        lens_x = 16.0 + 4.3 * bx
        for y in range(12, 21):
            vy = 1.0 - abs(y - 14.5) * 0.08
            for x in list(range(11, 16)) + list(range(17, 22)):
                dist = abs(x - lens_x)
                if bz >= 0.0:
                    # Front-facing sweep: bright concentrated Fresnel hotspot
                    front_boost = 0.62 + 0.38 * bz
                    lum = max(0.22, (1.0 - dist / 7.2) * front_boost * vy)
                    if y == 20:
                        lum *= 0.80
                else:
                    # Rear sweep: warm reflected lantern glow still pans smoothly across panes (never static!)
                    rear_x = 16.0 - 4.0 * bx
                    rdist = abs(x - rear_x)
                    lum = max(0.14, (0.68 - rdist / 9.5) * (0.65 + 0.20 * (1.0 + bz)) * vy)
                safe_set(px, W, H, x, y, pick_ramp(glass_ramp, lum))

            # Center mullion bar at x=16 catches rim-light when beam sweeps directly in front
            if y < 20:
                if bz > 0.65 and abs(bx) < 0.55:
                    safe_set(px, W, H, 16, y, C_MULLION_LIT)
                else:
                    safe_set(px, W, H, 16, y, C_MULLION_DARK)

        # 2) Exterior dithered pixel-art light cone into night sky (y=11..19)
        # Left outer frame is at x=9, so left sky is x <= 8
        if bx < -0.45:
            reach = int(round((abs(bx) - 0.40) * 14.0))  # up to 8px (x=8 down to 1)
            for dx in range(1, min(9, reach + 1)):
                x = 9 - dx
                spread = 1 + dx // 3
                for y in range(max(11, 14 - spread), min(20, 17 + spread)):
                    if x >= 0 and opx[x, y][3] == 0:
                        if dx <= 2 or (x + y + f) % 2 == 0:
                            if dx >= 6 and (x + y) % 3 != 0:
                                continue
                            col = C_WHITE if (dx <= 2 and 13 <= y <= 16) else (C_GOLD if dx <= 5 else C_AMBER)
                            safe_set(px, W, H, x, y, col)

        # Right outer frame is at x=23, so right sky starts at x = 23 + dx (x >= 24)!
        if bx > 0.45:
            reach = int(round((bx - 0.40) * 14.0))  # up to 8px (x=24 up to 31)
            for dx in range(1, min(9, reach + 1)):
                x = 23 + dx
                spread = 1 + dx // 3
                for y in range(max(11, 14 - spread), min(20, 17 + spread)):
                    if x < W and opx[x, y][3] == 0:
                        if dx <= 2 or (x + y + f) % 2 == 0:
                            if dx >= 6 and (x + y) % 3 != 0:
                                continue
                            col = C_WHITE if (dx <= 2 and 13 <= y <= 16) else (C_GOLD if dx <= 5 else C_AMBER)
                            safe_set(px, W, H, x, y, col)

        # Direct front flare glint when bz > 0.82
        if bz > 0.82:
            gx = int(round(lens_x))
            for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                if 11 <= gx + ox <= 21 and gx + ox != 16:
                    safe_set(px, W, H, gx + ox, 14 + oy, C_WHITE)

        frames.append(fr)
    return frames


# =============================================================================
# 02. gothic_manor__gm-ogv2-gargoyle-fireplace (48x48, 12f) — Hearth & candles
# =============================================================================
def anim_gm_fireplace(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    SOOT0 = hex_to_rgba("#140c14")
    SOOT1 = hex_to_rgba("#331e22")
    EMBER_DARK = hex_to_rgba("#8e2a30")
    RED = hex_to_rgba("#b84434")
    COPPER = hex_to_rgba("#c67832")
    ORANGE = hex_to_rgba("#d07a2c")
    AMBER = hex_to_rgba("#e8a448")
    GOLD = hex_to_rgba("#ecd060")
    PALE = hex_to_rgba("#f8eca0")
    WHITE = hex_to_rgba("#faf3dc")
    EYE_BRIGHT = hex_to_rgba("#b84434")

    fire_ramp = [EMBER_DARK, RED, ORANGE, AMBER, GOLD, PALE, WHITE]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Clear inner flame box (x=17..30, y=30..38) to brick/soot pattern, keep side masonry
        for y in range(30, 39):
            for x in range(17, 31):
                # Keep bottom grate/ash corners at y=38
                if y == 38 and x in (17, 18, 30):
                    continue
                base_bg = SOOT1 if (y % 2 == 1 and (x // 3) % 2 == 1) else SOOT0
                safe_set(px, W, H, x, y, base_bg)

        # 2) Multi-tongued hearth flames rising from y=38 up to y=30
        breath = 0.5 * math.sin(ph)
        for x in range(18, 30):
            u = (x - 23.5) / 5.8  # -1..1
            # 3 tongues: left (x~20), tall center (x~23.5), right (x~27)
            envelope = max(0.0, 1.0 - 0.72 * (u * u))
            lobes = 0.9 * math.cos((x - 23.5) * 1.05 + 0.35 * math.sin(ph))
            wave = 0.85 * math.sin(ph * 2.0 - x * 0.7) + 0.55 * math.cos(ph - x * 0.9)
            top_y = 30.8 + (1.0 - envelope) * 5.2 - 0.8 * lobes - 0.75 * wave - 0.4 * breath

            for y in range(30, 39):
                if y >= top_y:
                    depth = (y - top_y) / max(1.5, (38.5 - top_y))
                    center_hot = max(0.0, 1.0 - abs(u) * 0.85)
                    sway_x = 0.35 * math.sin(ph + (38 - y) * 0.55)
                    heat = depth * (0.62 + 0.45 * center_hot) + 0.08 * sway_x
                    safe_set(px, W, H, x, y, pick_ramp(fire_ramp, min(0.99, heat)))

        # Rising sparks inside dark firebox
        sp1_y = 35 - ((f * 1) % 6)
        sp1_x = 21 + int(round(math.sin(ph + sp1_y)))
        if 30 <= sp1_y <= 34:
            safe_set(px, W, H, sp1_x, sp1_y, GOLD if sp1_y > 31 else ORANGE)

        sp2_y = 35 - (((f + 6) * 1) % 6)
        sp2_x = 26 + int(round(math.cos(ph + sp2_y)))
        if 30 <= sp2_y <= 34:
            safe_set(px, W, H, sp2_x, sp2_y, AMBER if sp2_y > 31 else RED)

        # Glowing coal bed at y=39 (x=18..29)
        for x in range(18, 30):
            c_val = math.sin(ph + x * 0.8)
            safe_set(px, W, H, x, 39, GOLD if c_val > 0.55 else (ORANGE if c_val > 0.1 else RED))

        # 3) Warm hearthstone reflection pulse at y=41..42 (x=19..29)
        if math.sin(ph) > 0.25:
            for x in range(21, 27):
                if opx[x, 41] in (ORANGE, AMBER):
                    safe_set(px, W, H, x, 41, GOLD if (x + f) % 2 == 0 else AMBER)
        elif math.sin(ph) < -0.35:
            for x in range(20, 28):
                if opx[x, 41] == AMBER:
                    safe_set(px, W, H, x, 41, COPPER)

        # 4) Left (x=10..12, y=16..18) & Right (x=35..37, y=16..18) mantel candles
        WALL_DARK = hex_to_rgba("#2f2e42")
        WALL_SHAD = hex_to_rgba("#5a546c")
        for cx, cphase in [(11, ph), (36, ph + 1.7)]:
            # Restore clean wall background around flame
            for yy in range(15, 19):
                for xx in range(cx - 1, cx + 2):
                    orig_bg = opx[xx, yy]
                    if orig_bg in (ORANGE, AMBER, PALE, WHITE):
                        safe_set(px, W, H, xx, yy, WALL_DARK if xx <= cx else WALL_SHAD)
            lean = int(round(0.65 * math.sin(cphase)))
            tall = 1 if math.cos(cphase * 2.0) > 0.45 else 0
            safe_set(px, W, H, cx, 18, WHITE)
            safe_set(px, W, H, cx + lean, 17, PALE)
            safe_set(px, W, H, cx, 17, AMBER if lean != 0 else PALE)
            safe_set(px, W, H, cx + lean, 16 - tall, AMBER if tall == 0 else ORANGE)
            if tall == 1:
                safe_set(px, W, H, cx + lean, 16, GOLD)

        # Subtle portrait eye glint on peak fire frames
        if f in (3, 4, 5):
            safe_set(px, W, H, 19, 14, EYE_BRIGHT)
            safe_set(px, W, H, 28, 14, EYE_BRIGHT)

        frames.append(fr)
    return frames


# =============================================================================
# 03. murim_wuxia__mu-alchemy-pill-furnace (48x48, 12f) — Samadhi fire & Qi smoke
# =============================================================================
def anim_mu_pill_furnace(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Palette colors
    GOLD_W = hex_to_rgba("#faf3dc")
    GOLD_P = hex_to_rgba("#f8eca0")
    GOLD_M = hex_to_rgba("#ecd060")
    GOLD_D = hex_to_rgba("#d4ac38")
    AMBER = hex_to_rgba("#e8a448")
    ORANGE = hex_to_rgba("#d07a2c")
    VENT_DARK = hex_to_rgba("#4a2236")

    QI_W = hex_to_rgba("#fcfaf4")
    QI_P = hex_to_rgba("#d0dcb8")
    QI_C = hex_to_rgba("#a4dcc0")
    QI_G = hex_to_rgba("#a8c49a")
    JADE_B = hex_to_rgba("#a0dca0")
    JADE_M = hex_to_rgba("#6cbca0")
    JADE_D = hex_to_rgba("#3c9888")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Clear upper transparent vapor region y=0..4 (all pixels in y=0..4 are vapor wisps)
        for y in range(0, 5):
            for x in range(18, 38):
                safe_set(px, W, H, x, y, TRANSPARENT)

        # Left golden elixir steam stream (matches f=0 cluster at x=22..25, y=1..4)
        for y in range(0, 5):
            # Upward traveling wave anchored at (23.2, 4)
            vy = 4 - y
            sx = 23.0 + 0.9 * math.sin(vy * 1.2 - ph)
            ix = int(round(sx))
            if y == 0 and math.sin(ph) < 0.0:
                continue
            c_main = GOLD_W if y <= 1 else (GOLD_P if y in (2, 4) else GOLD_M)
            c_side = GOLD_P if y <= 2 else GOLD_D
            safe_set(px, W, H, ix, y, c_main)
            if y in (2, 4):
                safe_set(px, W, H, ix - 1, y, GOLD_P)
                safe_set(px, W, H, ix + 1, y, c_side)
            elif y == 1:
                safe_set(px, W, H, ix + 1, y, GOLD_W)

        # Right jade spiritual qi stream (matches f=0 cluster at x=28..34, y=1..4)
        for y in range(0, 5):
            vy = 4 - y
            qx = 29.5 + vy * 0.85 + 1.1 * math.sin(vy * 1.1 - ph + 0.8)
            iqx = int(round(qx))
            if y == 0 and math.cos(ph) < 0.1:
                continue
            if y == 4:
                safe_set(px, W, H, iqx, y, QI_G)
                safe_set(px, W, H, iqx + 1, y, QI_W)
            elif y == 3:
                safe_set(px, W, H, iqx, y, QI_C)
            elif y == 2:
                safe_set(px, W, H, iqx, y, QI_P)
                safe_set(px, W, H, iqx + 1, y, QI_W)
            else:
                safe_set(px, W, H, iqx, y, QI_G if y == 1 else JADE_M)

        # 2) Central Jade Bagua Elixir Window (x=22..25, y=21..24) swirling energy
        core_pts = [(22, 22), (23, 22), (24, 22), (24, 23), (23, 23), (22, 23)]
        hot_idx = (f // 2) % len(core_pts)
        next_idx = (hot_idx + 1) % len(core_pts)
        for i, (cx, cy) in enumerate(core_pts):
            if i == hot_idx:
                safe_set(px, W, H, cx, cy, GOLD_W)
            elif i == next_idx:
                safe_set(px, W, H, cx, cy, GOLD_P)
            elif (i + f) % 3 == 0:
                safe_set(px, W, H, cx, cy, JADE_B)
            else:
                safe_set(px, W, H, cx, cy, JADE_M)

        # 3) Lower Samadhi Fire Vents (left vent x=17..21, right vent x=26..30, y=32..36)
        vent_fire_cols = [VENT_DARK, ORANGE, AMBER, GOLD_M, GOLD_P, JADE_B, JADE_D]
        for side, (vx0, vx1, ph_off) in enumerate([(17, 21, 0.0), (26, 30, 1.9)]):
            for y in range(32, 37):
                for x in range(vx0, vx1 + 1):
                    orig_c = opx[x, y]
                    # Only animate inside the vent cavity / flame pixels (don't touch outer leg armor)
                    if orig_c in vent_fire_cols:
                        w = math.sin(ph + ph_off - (36 - y) * 0.9 + x * 0.6)
                        if y >= 35:
                            # Bottom vent opening: glowing fire vs dark cavity
                            col = AMBER if w > 0.55 else (ORANGE if w > 0.15 else VENT_DARK)
                        elif y == 34:
                            col = GOLD_P if w > 0.6 else (AMBER if w > 0.0 else JADE_M)
                        else:
                            # Upper qi-fire lick
                            col = JADE_B if w > 0.5 else (GOLD_M if w > 0.0 else JADE_D)
                        safe_set(px, W, H, x, y, col)

        frames.append(fr)
    return frames


# =============================================================================
# 04. murim_wuxia__mu-in-wok-hearth (48x32, 12f) — Twin fireboxes, wok & steam
# =============================================================================
def anim_mu_wok_hearth(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    DARK_ARCH = hex_to_rgba("#14121f")
    DARK_CAV = hex_to_rgba("#201e30")
    DEEP_RED = hex_to_rgba("#6b2c2b")
    RED = hex_to_rgba("#b84434")
    ORANGE = hex_to_rgba("#d07a2c")
    CORAL = hex_to_rgba("#d86a44")
    AMBER = hex_to_rgba("#e8a448")
    GOLD = hex_to_rgba("#ecd060")
    WARM_Y = hex_to_rgba("#f6cc7c")
    PALE_Y = hex_to_rgba("#f8eca0")

    STEAM_W = hex_to_rgba("#fcfaf4")
    STEAM_L = hex_to_rgba("#f2eeea")
    STEAM_M = hex_to_rgba("#e4e0e2")
    LADLE = hex_to_rgba("#a8aeb0")
    SCALLION1 = hex_to_rgba("#a0dca0")
    SCALLION2 = hex_to_rgba("#68bc74")

    fire_ramp = [DEEP_RED, RED, ORANGE, AMBER, WARM_Y, PALE_Y]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Twin brick fireboxes: Left x=11..16, Right x=31..36, y=22..28
        for bx0, bx1, p_off in [(11, 16, 0.0), (31, 36, 2.3)]:
            cx = (bx0 + bx1) / 2.0
            for y in range(22, 29):
                for x in range(bx0, bx1 + 1):
                    if y == 22 and x in (bx0, bx1):
                        continue  # arch corner pixels
                    if y == 28:
                        # Glowing ember bed
                        v = math.sin(ph + p_off + x * 0.9)
                        safe_set(px, W, H, x, y, AMBER if v > 0.45 else ORANGE)
                        continue
                    u = abs(x - cx) / 2.8
                    wave = 0.7 * math.sin(ph * 2.0 + p_off - x * 0.9) + 0.5 * math.cos(ph + p_off + x * 0.6)
                    top_y = 22.8 + u * 2.1 - 0.65 * wave
                    if y < top_y:
                        safe_set(px, W, H, x, y, DARK_CAV if y == 22 else DARK_ARCH)
                    else:
                        heat = (y - top_y) / max(1.2, 27.8 - top_y) * (1.05 - 0.35 * u)
                        safe_set(px, W, H, x, y, pick_ramp(fire_ramp, heat))

        # 2) Simmering wok broth bubbles (x=9..18, y=12..14), preserving ladle & scallions
        for y in range(12, 15):
            for x in range(9, 19):
                oc = opx[x, y]
                if oc in (LADLE, SCALLION1, SCALLION2) or oc not in (ORANGE, WARM_Y, PALE_Y, CORAL, STEAM_W):
                    continue
                bw = math.sin(ph * 2.0 + x * 1.3 - y * 1.7)
                if bw > 0.80:
                    safe_set(px, W, H, x, y, STEAM_W if (x + y + f) % 2 == 0 else PALE_Y)
                elif bw > 0.45:
                    safe_set(px, W, H, x, y, WARM_Y)
                elif bw < -0.55:
                    safe_set(px, W, H, x, y, CORAL)
                else:
                    safe_set(px, W, H, x, y, ORANGE)

        # 3) Clear ONLY original steam pixels in y=0..7 and advect 3 smooth steam plumes
        steam_cols = (STEAM_W, STEAM_L, STEAM_M)
        for y in range(0, 8):
            for x in range(8, 45):
                if opx[x, y] in steam_cols:
                    safe_set(px, W, H, x, y, TRANSPARENT)

        # Plume A: above simmering wok (x=10..15, y=2..7)
        for k in range(5):
            prog = (k / 5.0 + t) % 1.0
            sy = int(round(7.2 - prog * 5.2))
            sx = int(round(12.2 + 1.6 * math.sin(prog * 2.0 * math.pi + 0.5)))
            if 1 <= sy <= 7 and opx[sx, sy][3] == 0 or opx[sx, sy] in steam_cols:
                col = STEAM_W if prog < 0.45 else (STEAM_L if prog < 0.78 else STEAM_M)
                safe_set(px, W, H, sx, sy, col)
                if 0.2 < prog < 0.65 and opx[sx + 2, sy][3] == 0:
                    safe_set(px, W, H, sx + 2, sy, STEAM_L)

        # Plume B: middle vent between wok & steamer (x=25..26, y=1..4)
        for k in range(3):
            prog = (k / 3.0 + t) % 1.0
            sy = int(round(4.2 - prog * 3.2))
            sx = int(round(25.4 + 0.8 * math.sin(prog * 2.0 * math.pi)))
            if 0 <= sy <= 4 and (opx[sx, sy][3] == 0 or opx[sx, sy] in steam_cols):
                safe_set(px, W, H, sx, sy, STEAM_W if prog < 0.5 else STEAM_L)

        # Plume C: top of bamboo steamer stack (x=39..43, y=0..3)
        for k in range(3):
            prog = (k / 3.0 + t + 0.25) % 1.0
            sy = int(round(3.2 - prog * 3.0))
            sx = int(round(40.8 + 1.0 * math.cos(prog * 2.0 * math.pi)))
            if 0 <= sy <= 3 and (opx[sx, sy][3] == 0 or opx[sx, sy] in steam_cols):
                safe_set(px, W, H, sx, sy, STEAM_W if prog < 0.4 else (STEAM_L if prog < 0.75 else STEAM_M))

        frames.append(fr)
    return frames


# =============================================================================
# 05. pirate_isles__pi-fireplace (32x32, 12f) — Tavern hearth, kettle & candles
# =============================================================================
def anim_pi_fireplace(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    SOOT_DARK = hex_to_rgba("#1e1a1a")
    SOOT_MID = hex_to_rgba("#2a2026")
    OUTLINE_F = hex_to_rgba("#5a1a04")
    BROWN_F = hex_to_rgba("#8c5a2c")
    AMBER = hex_to_rgba("#fca424")
    WARM = hex_to_rgba("#f0c43a")
    GOLD = hex_to_rgba("#ffd04a")
    WHITE = hex_to_rgba("#fff2a0")
    KETTLE_RIM = hex_to_rgba("#66748a")
    STEAM_G = hex_to_rgba("#aea290")

    fire_cols = {OUTLINE_F, BROWN_F, AMBER, WARM, GOLD, WHITE, hex_to_rgba("#c89650")}
    fire_ramp = [BROWN_F, AMBER, WARM, GOLD, WHITE]

    # Identify mutable hearth cavity + flame pixels (excluding stone arch & hanging iron kettle!)
    kettle_cols = {
        hex_to_rgba("#3a4452"),
        hex_to_rgba("#4e5a6a"),
        hex_to_rgba("#2a323e"),
        hex_to_rgba("#1e242e"),
    }
    hearth_mask = set()
    for y in range(13, 25):
        for x in range(8, 23):
            c = opx[x, y]
            if c in kettle_cols:
                continue
            if c in fire_cols or c in (SOOT_DARK, SOOT_MID, hex_to_rgba("#1c1418")):
                hearth_mask.add((x, y))

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Clear ONLY flame pixels in hearth_mask (preserve original brick soot background!)
        for (x, y) in hearth_mask:
            if opx[x, y] in fire_cols:
                safe_set(px, W, H, x, y, SOOT_MID if y >= 16 else SOOT_DARK)

        # 2) Multi-tongue log fire rising from y=24 around/under the hanging kettle (anchored to f=0 shape)
        for (x, y) in hearth_mask:
            u = (x - 14.8) / 5.6
            env = max(0.0, 1.0 - 0.68 * u * u)
            kettle_cap = 20.0 if x >= 18 else 14.2
            wave = 0.85 * math.sin(ph * 2.0 - x * 0.85) + 0.55 * (math.cos(ph + x * 0.7) - math.cos(x * 0.7))
            top_y = max(kettle_cap, 15.8 + (1.0 - env) * 6.5 - 1.05 * wave)
            if y >= top_y:
                depth = (y - top_y) / max(1.5, 24.5 - top_y)
                heat = depth * (0.72 + 0.36 * env)
                safe_set(px, W, H, x, y, pick_ramp(fire_ramp, min(0.99, heat)))

        # Rising spark in upper left soot cavity
        sy = 18 - (f % 5)
        sx = 12 + (f // 4) % 3
        if (sx, sy) in hearth_mask:
            safe_set(px, W, H, sx, sy, GOLD if sy >= 16 else AMBER)

        # Subtle kettle spout steam puff at (16, 17) / (15, 16) on half cycle
        if f in (2, 3, 4):
            if (16, 17) in hearth_mask:
                safe_set(px, W, H, 16, 17, STEAM_G)
        if f in (3, 4, 5):
            if (15, 16) in hearth_mask:
                safe_set(px, W, H, 15, 16, STEAM_G)

        # Warm fire reflection glint on bottom-left of kettle (18, 20)
        if math.sin(ph) > 0.2:
            safe_set(px, W, H, 18, 20, KETTLE_RIM)

        # 3) Left (x=3..6, y=0..1) and Right (x=25..28, y=0..1) mantel candles
        for cx, cph in [(4, ph), (26, ph + 2.1)]:
            for yy in (0, 1):
                for xx in range(cx - 1, cx + 3):
                    safe_set(px, W, H, xx, yy, TRANSPARENT)
            sway = 1 if math.sin(cph) > 0.45 else 0
            # Crisp dark-amber outline (#5a1a04) matching pirate_isles style
            safe_set(px, W, H, cx + sway, 0, WHITE if math.cos(cph) > -0.3 else GOLD)
            safe_set(px, W, H, cx + sway - 1, 0, OUTLINE_F)
            safe_set(px, W, H, cx + sway + 1, 0, OUTLINE_F)
            safe_set(px, W, H, cx, 1, GOLD)
            safe_set(px, W, H, cx + 1, 1, AMBER if sway == 0 else WHITE)
            safe_set(px, W, H, cx - 1, 1, OUTLINE_F)
            safe_set(px, W, H, cx + 2, 1, OUTLINE_F)

        frames.append(fr)
    return frames


# =============================================================================
# 06. pirate_isles__pi-tiki-torch (16x32, 12f) — Sea-breeze tiki torch flame
# =============================================================================
def anim_pi_tiki_torch(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    OIL_DARK = hex_to_rgba("#2a2026")
    OUT_F = hex_to_rgba("#5a1a04")
    BOWL_OUT = hex_to_rgba("#3e2a10")
    RIM_MID = hex_to_rgba("#c49a3e")
    RIM_LIT = hex_to_rgba("#dcb85a")
    DEEP_O = hex_to_rgba("#e8760e")
    ORANGE = hex_to_rgba("#fca424")
    GOLD = hex_to_rgba("#ffd04a")
    WHITE = hex_to_rgba("#fff2a0")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # Clear upper flame sky y=0..2 and central flame column at y=3..6
        for y in range(0, 3):
            for x in range(0, W):
                safe_set(px, W, H, x, y, TRANSPARENT)
        safe_set(px, W, H, 6, 3, BOWL_OUT)
        safe_set(px, W, H, 9, 3, BOWL_OUT)
        for y in range(4, 7):
            for x in range(5, 11):
                safe_set(px, W, H, x, y, OIL_DARK)

        # Sea-breeze sway: smooth lateral lean (-1, 0, +1) + twin-lobe oil flame
        sway_f = math.sin(ph)
        lean = 1 if sway_f > 0.45 else (-1 if sway_f < -0.45 else 0)
        stretch = 1 if math.cos(ph * 2.0) > 0.35 else 0

        # Burning oil surface inside bamboo bowl (y=4..6, x=5..10)
        safe_set(px, W, H, 7, 4, WHITE)
        safe_set(px, W, H, 8, 4, GOLD if lean >= 0 else ORANGE)
        safe_set(px, W, H, 5, 4, ORANGE if lean <= 0 else DEEP_O)
        safe_set(px, W, H, 10, 4, ORANGE if lean >= 0 else DEEP_O)
        safe_set(px, W, H, 7 + (1 if lean > 0 else 0), 5, GOLD)
        safe_set(px, W, H, 6, 6, ORANGE if f % 2 == 0 else DEEP_O)
        safe_set(px, W, H, 8 + lean, 6, ORANGE)

        # Bowl rim warm pulse (y=4..5)
        if math.cos(ph) < -0.3:
            safe_set(px, W, H, 3, 5, RIM_MID)
            safe_set(px, W, H, 12, 5, RIM_MID)
        else:
            safe_set(px, W, H, 3, 5, RIM_LIT)
            safe_set(px, W, H, 12, 5, RIM_LIT)

        # Flame body at y=0..3 with crisp #5a1a04 dark outline (pirate_isles art style)
        # Row y=3 (x=6..9 inside bowl lip)
        safe_set(px, W, H, 6, 3, OUT_F)
        safe_set(px, W, H, 7, 3, WHITE if stretch else GOLD)
        safe_set(px, W, H, 8, 3, GOLD if lean <= 0 else WHITE)
        safe_set(px, W, H, 9, 3, OUT_F)

        # Row y=2
        cx2 = 7 + (1 if lean > 0 else 0)
        inner2 = [DEEP_O, WHITE, GOLD, ORANGE] if lean >= 0 else [ORANGE, GOLD, WHITE, DEEP_O]
        safe_set(px, W, H, cx2 - 2, 2, OUT_F)
        for i, col in enumerate(inner2):
            safe_set(px, W, H, cx2 - 1 + i, 2, col)
        safe_set(px, W, H, cx2 + 3, 2, OUT_F)

        # Row y=1
        cx1 = 7 + lean
        safe_set(px, W, H, cx1 - 1, 1, OUT_F)
        safe_set(px, W, H, cx1, 1, WHITE if stretch else GOLD)
        safe_set(px, W, H, cx1 + 1, 1, ORANGE if lean >= 0 else GOLD)
        safe_set(px, W, H, cx1 + 2, 1, OUT_F)

        # Row y=0 tip + occasional detached spark
        if stretch or abs(sway_f) < 0.75:
            tip_x = 7 + lean
            safe_set(px, W, H, tip_x - 1, 0, OUT_F)
            safe_set(px, W, H, tip_x, 0, GOLD if stretch else ORANGE)
            safe_set(px, W, H, tip_x + 1, 0, OUT_F)
        if f in (3, 9):
            sp_x = 10 if f == 3 else 5
            safe_set(px, W, H, sp_x, 0, ORANGE)

        frames.append(fr)
    return frames


# =============================================================================
# 07. pirate_isles__pi-torch-stand (16x32, 12f) — Standing iron brazier fire
# =============================================================================
def anim_pi_torch_stand(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    IRON_OUT = hex_to_rgba("#141820")
    OUT_F = hex_to_rgba("#5a1a04")
    EMBER = hex_to_rgba("#c24a0a")
    DEEP_O = hex_to_rgba("#e8760e")
    ORANGE = hex_to_rgba("#fca424")
    GOLD = hex_to_rgba("#ffd04a")
    WHITE = hex_to_rgba("#fff2a0")

    coal_ramp = [EMBER, DEEP_O, ORANGE, GOLD, WHITE]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Clear upper sky flame area y=0..6 (and central flame columns inside y=7..8)
        for y in range(0, 7):
            for x in range(0, W):
                safe_set(px, W, H, x, y, TRANSPARENT)

        # 2) Rolling coal bed inside wide iron bowl (y=9..12)
        for y in range(9, 13):
            for x in range(2, 14):
                if opx[x, y] in (ORANGE, GOLD, EMBER, DEEP_O):
                    cw = 0.55 + 0.38 * math.sin(ph * 2.0 - x * 0.75 + y * 0.9)
                    safe_set(px, W, H, x, y, pick_ramp(coal_ramp, min(0.92, max(0.05, cw))))

        # 3) Sculpted 2-tongue bonfire plume (y=0..8) with crisp #5a1a04 / #141820 outline
        sway = math.sin(ph)
        sway2 = math.cos(ph * 2.0)

        # Base inside bowl lip y=7..8 (preserve iron rim at x=1..3 and x=13..14)
        for x in range(4, 13):
            u = abs(x - 8.0) / 4.5
            safe_set(px, W, H, x, 8, WHITE if u < 0.45 else (GOLD if u < 0.78 else ORANGE))
        for x in range(6, 12):
            u = abs(x - 8.2 - 0.5 * sway) / 3.2
            safe_set(px, W, H, x, 7, WHITE if u < 0.5 else (GOLD if u < 0.85 else ORANGE))
        safe_set(px, W, H, 12, 7, OUT_F)

        # Dynamic flame rows y=0..6: main core + secondary side lick
        for y in range(0, 7):
            prog = (6 - y) / 6.0  # 0 at y=6 -> 1 at y=0
            center = 8.0 + (1.1 * prog) * sway + 0.35 * math.sin(ph * 2.0 + y * 0.7)
            half_w = (3.2 - 2.35 * prog) + 0.35 * sway2 * (1.0 - prog)
            if half_w < 0.45:
                continue
            x0 = max(3, int(round(center - half_w)))
            x1 = min(12, int(round(center + half_w)))
            # Left & right crisp dark flame outline
            safe_set(px, W, H, x0 - 1, y, IRON_OUT if (y == 6 and x0 - 1 <= 4) else OUT_F)
            safe_set(px, W, H, x1 + 1, y, OUT_F)
            for x in range(x0, x1 + 1):
                d = abs(x - center) / max(0.8, half_w + 0.4)
                heat = (1.0 - d * 0.75) * (1.0 - prog * 0.42)
                if heat > 0.62:
                    col = WHITE
                elif heat > 0.42:
                    col = GOLD
                elif heat > 0.22:
                    col = ORANGE
                else:
                    col = DEEP_O
                safe_set(px, W, H, x, y, col)

        # Detached dancing side tongue / spark (matching f=0's right tongue style)
        sp_side = 11 if sway <= 0.2 else 4
        sp_y = 3 - (f % 3)
        safe_set(px, W, H, sp_side, sp_y, GOLD if sp_y == 3 else ORANGE)
        safe_set(px, W, H, sp_side, sp_y - 1, OUT_F)

        frames.append(fr)
    return frames


# =============================================================================
# 08. sengoku_edo__se-in-irori (32x48, 12f) — Glowing charcoal, small lick & steam
# =============================================================================
def anim_se_irori(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    COAL_BLK = hex_to_rgba("#25181a")
    KETTLE_D = hex_to_rgba("#362325")
    KETTLE_M = hex_to_rgba("#4b3131")
    ASH_MAIN = hex_to_rgba("#a2a096")
    ASH_RIM = hex_to_rgba("#a69f90")
    EMBER_R = hex_to_rgba("#b74914")
    EMBER_O = hex_to_rgba("#e4832a")
    EMBER_G = hex_to_rgba("#f6c159")
    WARM_TAN = hex_to_rgba("#ca9d64")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Restore baseline ash & coal bed (x=10..22, y=26..32), then animate edge embers like f=0
        for y in range(26, 33):
            for x in range(10, 23):
                if 27 <= y <= 30 and 12 <= x <= 19:
                    safe_set(px, W, H, x, y, COAL_BLK)
                else:
                    safe_set(px, W, H, x, y, ASH_MAIN)

        # Breathing embers hugging the charcoal perimeter (matching f=0's perimeter layout!)
        ember_spots = [
            (20, 27, 0.0), (10, 28, 0.6), (20, 29, 1.3),
            (10, 31, 0.4), (13, 31, 1.8), (11, 29, 2.6), (19, 28, 3.4),
        ]
        for ex, ey, eph in ember_spots:
            v = math.cos(ph - eph)
            if v > 0.45:
                safe_set(px, W, H, ex, ey, EMBER_G)
                safe_set(px, W, H, ex + 1, ey, EMBER_R)
            elif v > -0.15:
                safe_set(px, W, H, ex, ey, EMBER_O)
                safe_set(px, W, H, ex + 1, ey, EMBER_R)
            else:
                safe_set(px, W, H, ex, ey, EMBER_R)

        # Small dancing charcoal flame lick rising from top of coal pile under kettle (y=26..27)
        fx = 15 + int(round(1.2 * math.sin(ph)))
        safe_set(px, W, H, fx, 27, EMBER_O if f in (1, 11) else EMBER_G)
        if 2 <= f <= 10:
            safe_set(px, W, H, fx + 1, 27, EMBER_R)
            safe_set(px, W, H, fx, 26, EMBER_O if f % 2 == 0 else EMBER_R)

        # Warm reflection on bottom of hanging iron kettle (y=25, x=14..17)
        if 3 <= f <= 8:
            safe_set(px, W, H, 15, 25, KETTLE_M)
            safe_set(px, W, H, 16, 25, KETTLE_D)

        # 2) Graceful pale steam curl rising directly from kettle lid rim (x=19..21, y=18 -> 13)
        if 1 <= f <= 10:
            prog = (f - 1) / 9.0
            sy = int(round(18.0 - prog * 5.0))
            sx = 19 + int(round(0.8 * math.sin(prog * 2.0 * math.pi)))
            if opx[sx, sy][3] == 0:
                safe_set(px, W, H, sx, sy, ASH_RIM if prog < 0.5 else ASH_MAIN)
            if 0.2 <= prog <= 0.7 and opx[sx + 1, sy - 1][3] == 0:
                safe_set(px, W, H, sx + 1, sy - 1, ASH_MAIN)

        frames.append(fr)
    return frames


# =============================================================================
# 09. sengoku_edo__se-in-se-ogv2-katana-forge-bellows (64x48, 12f)
#     Box bellows (hakofuigo) piston stroke + synchronized white-hot forge roar
# =============================================================================
def anim_se_katana_forge(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Palette colors
    FIRE_W = hex_to_rgba("#fcfaf4")
    FIRE_P = hex_to_rgba("#f8eca0")
    FIRE_G = hex_to_rgba("#ecd060")
    FIRE_Y = hex_to_rgba("#f6cc7c")
    FIRE_A = hex_to_rgba("#e8a448")
    FIRE_O = hex_to_rgba("#d86a44")
    FIRE_U = hex_to_rgba("#d07a2c")
    FIRE_R = hex_to_rgba("#b84434")
    FIRE_D = hex_to_rgba("#8e2a30")
    CAV_DARK = hex_to_rgba("#14121f")
    CAV_MID = hex_to_rgba("#201e30")

    SHIDE_W = hex_to_rgba("#fcfaf4")
    SHIDE_L = hex_to_rgba("#f2eeea")
    SHIDE_S = hex_to_rgba("#dde2e8")

    # Piston stroke schedule (dx in 0..3 px to the right, smoothly returning to 0 at f=0)
    # f:      0  1  2  3  4  5  6  7  8  9 10 11
    stroke = [0, 1, 2, 3, 3, 2, 2, 1, 1, 0, 0, 0]
    # Forge blast intensity lags piston push slightly (peaks at f=3..6)
    blast = [0.0, 0.25, 0.60, 0.95, 1.00, 0.90, 0.70, 0.50, 0.35, 0.20, 0.12, 0.06]

    forge_ramp = [FIRE_D, FIRE_R, FIRE_O, FIRE_A, FIRE_Y, FIRE_G, FIRE_P, FIRE_W]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        dx_piston = stroke[f]
        b_pow = blast[f]

        fr = orig.copy()
        px = fr.load()

        # 1) Animate Hakofuigo box-bellows handle & piston rod (x=1..5, y=27..35)
        if dx_piston > 0:
            for y in range(27, 36):
                for x in range(1, 6):
                    safe_set(px, W, H, x, y, TRANSPARENT)
            for y in range(27, 36):
                for x in range(1, 6):
                    c = opx[x, y]
                    if c[3] > 0:
                        nx = x + dx_piston
                        # Piston slides cleanly into the front wall of the box (x=6)
                        if nx < 6:
                            safe_set(px, W, H, nx, y, c)

        # 2) Clear upper forge flame & spark zone (x=38..53, y=10..17, sparing shide paper at x<=35 and x>=54)
        fire_palette = {FIRE_W, FIRE_P, FIRE_G, FIRE_Y, FIRE_A, FIRE_O, FIRE_U, FIRE_R, FIRE_D}
        for y in range(10, 18):
            for x in range(38, 54):
                # Keep hanging shide paper strips at x=39..41, y=7..9 and x=45..47, y=7..9; at y=10..11 x=40..41 & 46..47
                if y in (10, 11) and x in (40, 41, 46, 47) and opx[x, y] in (SHIDE_W, SHIDE_L, SHIDE_S):
                    continue
                if opx[x, y] in fire_palette or opx[x, y][3] == 0:
                    safe_set(px, W, H, x, y, TRANSPARENT)

        # Clear interior forge hearth flame region (x=39..52, y=18..26) where fire_palette is present
        hearth_cells = []
        for y in range(18, 27):
            for x in range(38, 53):
                if opx[x, y] in fire_palette:
                    hearth_cells.append((x, y))
                    safe_set(px, W, H, x, y, CAV_DARK if x < 41 or x > 50 else CAV_MID)

        # Paint roaring white-hot katana forge fire (y=10..26, x=39..52)
        # Baseline top_y=12.8 matches f=0's tall forge blaze; surges up to y=10.2 on bellows blast!
        extra_h = 2.6 * b_pow
        for y in range(10, 27):
            for x in range(39, 52):
                if y >= 18 and (x, y) not in hearth_cells:
                    continue
                if y in (10, 11) and x in (40, 41, 46, 47) and opx[x, y] in (SHIDE_W, SHIDE_L, SHIDE_S):
                    continue
                u = (x - 45.2) / 5.4
                env = max(0.0, 1.0 - 0.82 * u * u)
                wave = 0.75 * math.sin(ph * 2.0 - x * 0.8) + 0.45 * math.cos(ph + x * 0.65)
                top_y = 12.8 - extra_h * env + (1.0 - env) * 8.2 - 0.75 * wave
                if y >= top_y:
                    depth = (y - top_y) / max(2.0, 26.5 - top_y)
                    heat = min(0.999, depth * (0.76 + 0.40 * env + 0.22 * b_pow))
                    safe_set(px, W, H, x, y, pick_ramp(forge_ramp, heat))

        # Flying forge sparks shooting upward on air blast (y=10..15)
        for si in range(4):
            prog = ((f + si * 3) % 12) / 12.0
            sy = int(round(16.0 - prog * (5.0 + 2.0 * b_pow)))
            sx = 42 + si * 2 + int(round(math.sin(ph + si * 1.7)))
            if 10 <= sy <= 16 and px[sx, sy][3] == 0:
                scol = FIRE_W if (b_pow > 0.6 and sy >= 13) else (FIRE_G if sy >= 12 else FIRE_O)
                safe_set(px, W, H, sx, sy, scol)

        # Bottom air-vent coal grates (y=27..29, x=38..50) brighten with bellows blast
        for y in range(27, 30):
            for x in range(38, 51):
                if opx[x, y] in (FIRE_D, FIRE_R, FIRE_O, FIRE_A, FIRE_G):
                    v = 0.35 + 0.45 * b_pow + 0.20 * math.sin(ph + x * 0.7)
                    safe_set(px, W, H, x, y, pick_ramp(forge_ramp, min(0.88, max(0.05, v))))

        # Subtle heat-draft flutter on bottom tips of shide paper strips (y=10..11)
        if f in (4, 5, 6):
            safe_set(px, W, H, 33, 10, SHIDE_S)
            safe_set(px, W, H, 54, 10, SHIDE_S)

        frames.append(fr)
    return frames


# =============================================================================
# 10. sengoku_edo__se-in-se-ogv2-sobaya-noodle-boiler (48x32, 12f)
#     Kamado stove fire, boiling soba cauldron & rising steam plume
# =============================================================================
def anim_se_sobaya_boiler(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    DARK_ARCH = hex_to_rgba("#14121f")
    DARK_CAV = hex_to_rgba("#201e30")
    FIRE_D = hex_to_rgba("#8e2a30")
    FIRE_R = hex_to_rgba("#b84434")
    FIRE_F = hex_to_rgba("#a85420")
    FIRE_O = hex_to_rgba("#d86a44")
    FIRE_A = hex_to_rgba("#e8a448")
    FIRE_Y = hex_to_rgba("#f6cc7c")
    FIRE_P = hex_to_rgba("#f8eca0")

    STEAM_W = hex_to_rgba("#fcfaf4")
    STEAM_L = hex_to_rgba("#f2eeea")
    STEAM_M = hex_to_rgba("#e4e0e2")
    BOIL_FOAM = hex_to_rgba("#f2e8c4")
    NOODLE_Y = hex_to_rgba("#e4d6a8")

    fire_ramp = [FIRE_D, FIRE_R, FIRE_O, FIRE_A, FIRE_Y, FIRE_P]
    steam_cols = (STEAM_W, STEAM_L, STEAM_M)

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Stove firebox (x=13..19, y=22..28)
        for y in range(22, 29):
            for x in range(13, 20):
                if y == 28:
                    v = math.sin(ph + x * 0.9)
                    safe_set(px, W, H, x, y, FIRE_O if v > 0.35 else FIRE_F)
                    continue
                u = abs(x - 16.0) / 3.2
                wave = 0.75 * math.sin(ph * 2.0 - x * 0.85) + 0.45 * math.cos(ph + x * 0.6)
                top_y = 22.8 + u * 2.2 - 0.75 * wave
                if y < top_y:
                    safe_set(px, W, H, x, y, DARK_CAV if y == 22 else DARK_ARCH)
                else:
                    heat = (y - top_y) / max(1.2, 27.8 - top_y) * (1.05 - 0.32 * u)
                    safe_set(px, W, H, x, y, pick_ramp(fire_ramp, min(0.99, heat)))

        # 2) Boiling broth around lifted soba noodles (x=15..20, y=10..15)
        for y in range(10, 16):
            for x in range(15, 21):
                oc = opx[x, y]
                if oc in (NOODLE_Y, STEAM_W, hex_to_rgba("#928484")):
                    bw = math.sin(ph * 2.0 + x * 1.4 - y * 1.6)
                    if bw > 0.72:
                        safe_set(px, W, H, x, y, STEAM_W)
                    elif bw > 0.25:
                        safe_set(px, W, H, x, y, BOIL_FOAM)
                    else:
                        safe_set(px, W, H, x, y, NOODLE_Y)

        # 3) Clear original steam droplets in y=0..7 and advect rising S-wave steam plume
        for y in range(0, 8):
            for x in range(12, 24):
                if opx[x, y] in steam_cols:
                    safe_set(px, W, H, x, y, TRANSPARENT)

        for k in range(6):
            prog = (k / 6.0 + t) % 1.0
            sy = int(round(7.3 - prog * 6.5))
            sx = int(round(16.8 + 1.8 * math.sin(prog * 2.0 * math.pi + 0.4)))
            if 0 <= sy <= 7 and opx[sx, sy][3] == 0 or opx[sx, sy] in steam_cols:
                col = STEAM_W if prog < 0.48 else (STEAM_L if prog < 0.78 else STEAM_M)
                safe_set(px, W, H, sx, sy, col)
                # Twin stream offset matching f=0's dual-column droplets
                sx2 = sx + (3 if prog < 0.5 else 2)
                if 1 <= sy <= 6 and sx2 < 23 and (opx[sx2, sy][3] == 0 or opx[sx2, sy] in steam_cols):
                    if (k + f) % 2 == 0:
                        safe_set(px, W, H, sx2, sy, STEAM_L if prog < 0.6 else STEAM_M)

        frames.append(fr)
    return frames


# =============================================================================
# 11. sengoku_edo__se-ogv2-kagaribi-brazier (32x32, 12f)
#     Night-camp iron tripod brazier blaze, glowing cage coals & sparks
# =============================================================================
def anim_se_kagaribi(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    WHITE = hex_to_rgba("#fcfaf4")
    CREAM = hex_to_rgba("#faf3dc")
    PALE = hex_to_rgba("#f8eca0")
    WARM_Y = hex_to_rgba("#f6cc7c")
    GOLD = hex_to_rgba("#ecd060")
    AMBER = hex_to_rgba("#e8a448")
    ORANGE = hex_to_rgba("#d07a2c")
    CORAL = hex_to_rgba("#d86a44")
    RED = hex_to_rgba("#b84434")
    CRIMSON = hex_to_rgba("#8e2a30")
    OCHRE = hex_to_rgba("#d4ac38")
    RUST = hex_to_rgba("#a85420")

    fire_ramp = [RED, CORAL, ORANGE, AMBER, WARM_Y, GOLD, PALE, CREAM, WHITE]
    cage_coal_cols = {CRIMSON, AMBER, GOLD}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Clear upper blaze & spark sky (y=0..12, sparing outer iron rim '5' at (7,12) & (24,12))
        IRON_TIP = hex_to_rgba("#414257")
        for y in range(0, 13):
            for x in range(6, 26):
                if opx[x, y] == IRON_TIP:
                    continue
                safe_set(px, W, H, x, y, TRANSPARENT)

        # Sculpt blazing triangular Kagaribi fire (y=2..12) + row y=13 lip
        sway = math.sin(ph)
        for y in range(3, 13):
            prog = (12 - y) / 9.5  # 0 at y=12 -> ~1 at y=3
            center = 15.5 + 0.85 * prog * sway + 0.35 * math.sin(ph * 2.0 + y * 0.6)
            half_w = (7.2 - 5.4 * prog) + 0.45 * math.cos(ph * 2.0 - y * 0.5) * (1.0 - 0.5 * prog)
            if half_w < 0.6:
                continue
            x0 = max(8, int(round(center - half_w)))
            x1 = min(23, int(round(center + half_w)))
            for x in range(x0, x1 + 1):
                if opx[x, y] == IRON_TIP:
                    continue
                d = abs(x - center) / max(1.0, half_w + 0.3)
                lobe = 0.14 * math.cos((x - center) * 1.4 + ph)
                heat = (1.0 - 0.82 * d + lobe) * (1.0 - 0.35 * prog)
                safe_set(px, W, H, x, y, pick_ramp(fire_ramp, min(0.999, max(0.02, heat))))

        # Flickering flame base between iron basket teeth at y=13 (x=9..22)
        IRON_DARK = hex_to_rgba("#14121f")
        for x in range(9, 23):
            if opx[x, 13] != IRON_DARK:
                v = 0.62 + 0.25 * math.sin(ph * 2.0 + x * 0.7)
                safe_set(px, W, H, x, 13, pick_ramp(fire_ramp, v))

        # 4 rising camp-fire sparks in y=0..7 matching f=0's airy ember scatter
        spark_seeds = [(13.0, 0.0, -1.2), (17.5, 0.33, 1.1), (10.5, 0.62, -1.8), (20.5, 0.81, 1.6)]
        for sx0, off, drift in spark_seeds:
            prog = (t + off) % 1.0
            sy = int(round(6.5 - prog * 6.0))
            sx = int(round(sx0 + drift * prog + 0.6 * math.sin(prog * 6.28)))
            if 0 <= sy <= 7 and px[sx, sy][3] == 0:
                sc = PALE if prog < 0.3 else (AMBER if prog < 0.65 else (CORAL if prog < 0.85 else RED))
                safe_set(px, W, H, sx, sy, sc)

        # 2) Glowing coals between iron cage bars (y=16..17, ONLY on coal pixels, never iron bars)
        for y in (16, 17):
            for x in range(9, 23):
                if opx[x, y] in cage_coal_cols:
                    cv = math.sin(ph * 2.0 + x * 0.9 - y)
                    safe_set(px, W, H, x, y, PALE if cv > 0.65 else (GOLD if cv > 0.2 else (AMBER if cv > -0.3 else CRIMSON)))

        # 3) Fallen embers on dark ground beneath tripod (pulse softly)
        ground_embers = [(16, 27, 0.0), (13, 28, 1.5), (21, 28, 3.0), (15, 29, 4.5)]
        for gx, gy, gph in ground_embers:
            gv = math.sin(ph + gph)
            safe_set(px, W, H, gx, gy, OCHRE if gv > 0.45 else (RED if gv > -0.2 else RUST))

        frames.append(fr)
    return frames


# =============================================================================
# 12. gothic_manor__gm-ogv2-occult-orrery-desk (48x32, 8f)
#     Rotating brass celestial orrery rings/planets + green occult lamp glow
# =============================================================================
def anim_gm_orrery_desk(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    BRASS_HI = hex_to_rgba("#f8eca0")
    BRASS_G = hex_to_rgba("#ecd060")
    BRASS_M = hex_to_rgba("#d4ac38")
    BRASS_D = hex_to_rgba("#aa8024")
    BRASS_SH = hex_to_rgba("#7a5420")
    SUN_O = hex_to_rgba("#d07a2c")
    PLANET_C = hex_to_rgba("#6cbca0")
    PLANET_B = hex_to_rgba("#6c98cc")

    LAMP_PALE = hex_to_rgba("#a0dca0")
    LAMP_MID = hex_to_rgba("#68bc74")
    LAMP_GREEN = hex_to_rgba("#3c9858")
    LAMP_DARK = hex_to_rgba("#204c2c")
    CANDLE_W = hex_to_rgba("#fcfaf4")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Brass Celestial Orrery (x=7..17, y=0..6, centered around sun at (12, 4))
        # Clear upper spherical cage y=0..6, x=7..17 and redraw rotating inclined brass rings + sun + planets
        for y in range(0, 7):
            for x in range(7, 18):
                safe_set(px, W, H, x, y, TRANSPARENT)

        # Central vertical axis & glowing brass sun at (12, 3..5)
        safe_set(px, W, H, 12, 0, BRASS_G if f % 2 == 0 else BRASS_HI)
        for y in range(1, 7):
            safe_set(px, W, H, 12, y, BRASS_SH if y in (1, 6) else SUN_O)
        for sx, sy in [(11, 4), (12, 4), (13, 4), (12, 3), (12, 5)]:
            safe_set(px, W, H, sx, sy, SUN_O if (sx, sy) != (12, 4) else (BRASS_HI if f % 2 == 0 else BRASS_G))

        # Outer meridian ring (fixed silhouette radius rx=4.6, ry=2.8 around (12.0, 3.8)) + rotating inner armillary ring!
        for deg in range(0, 360, 10):
            a = math.radians(deg)
            rx = int(round(12.0 + 4.6 * math.cos(a)))
            ry = int(round(3.8 + 2.6 * math.sin(a)))
            if 0 <= ry <= 6 and 7 <= rx <= 17:
                # Specular glint rotates around the outer meridian
                glint = math.cos(a - ph)
                col = BRASS_HI if glint > 0.75 else (BRASS_G if glint > 0.2 else BRASS_D)
                safe_set(px, W, H, rx, ry, col)

        # Tilted rotating ecliptic ring (width oscillates with cos(ph) for 3D gyroscope spin!)
        tilt_w = 4.2 * math.cos(ph)
        for s in range(-12, 13):
            u = s / 12.0
            ang = u * math.pi
            ex = int(round(12.0 + tilt_w * math.sin(ang)))
            ey = int(round(3.8 + 2.4 * math.cos(ang) * 0.85))
            if 1 <= ey <= 6 and 7 <= ex <= 17:
                safe_set(px, W, H, ex, ey, BRASS_G if s % 2 == 0 else BRASS_M)

        # Orbiting cyan & sapphire planet beads along inclined equatorial ellipse
        p1_a = 2.4 + ph
        p1_x = int(round(12.0 + 3.6 * math.cos(p1_a)))
        p1_y = int(round(4.2 + 1.5 * math.sin(p1_a)))
        if 1 <= p1_y <= 6:
            safe_set(px, W, H, p1_x, p1_y, PLANET_C)

        p2_a = 0.5 - ph
        p2_x = int(round(12.0 + 3.4 * math.cos(p2_a)))
        p2_y = int(round(4.6 + 1.4 * math.sin(p2_a)))
        if 1 <= p2_y <= 6:
            safe_set(px, W, H, p2_x, p2_y, PLANET_B)

        # 2) Green Banker's / Alchemist Lamp luminescence wave (x=36..43, y=5..10)
        lamp_pulse = math.sin(ph)
        for y in range(5, 8):
            for x in range(36, 44):
                oc = opx[x, y]
                if oc in (LAMP_PALE, LAMP_MID, LAMP_GREEN, LAMP_DARK):
                    # Sweep highlight across curved emerald glass shade
                    lx = (x - 39.5) / 3.5
                    g_val = 0.52 - 0.28 * lx + 0.28 * lamp_pulse
                    if g_val > 0.72:
                        safe_set(px, W, H, x, y, LAMP_PALE)
                    elif g_val > 0.48:
                        safe_set(px, W, H, x, y, LAMP_MID)
                    elif g_val > 0.25:
                        safe_set(px, W, H, x, y, LAMP_GREEN)
                    else:
                        safe_set(px, W, H, x, y, LAMP_DARK)

        # Warm light cone under green lamp (x=37..42, y=8..10)
        for x in range(37, 43):
            if opx[x, 8] in (LAMP_MID, BRASS_HI):
                safe_set(px, W, H, x, 8, CANDLE_W if (lamp_pulse > 0.35 and 38 <= x <= 41) else BRASS_HI)
            if opx[x, 9] in (BRASS_HI, BRASS_M):
                safe_set(px, W, H, x, 9, BRASS_HI if lamp_pulse > 0.0 else BRASS_G)

        # 3) Small white candle wick flicker at (31, 6..7) + subtle grimoire glyph pulse at (28, 11)
        if f in (2, 3, 6):
            safe_set(px, W, H, 31, 6, BRASS_HI if f != 3 else BRASS_G)
        if f in (3, 4, 5):
            safe_set(px, W, H, 28, 11, PLANET_C if f == 4 else PLANET_B)
            # Subtle eerie emerald glint in skull eye sockets at peak occult pulse (f=4)
            if f == 4:
                safe_set(px, W, H, 32, 12, LAMP_DARK)
                safe_set(px, W, H, 34, 12, LAMP_DARK)

        frames.append(fr)
    return frames


# =============================================================================
# 13. sengoku_edo__se-in-kamado (32x32, 8f) — Dual-pot stove fire & alternating steam
# =============================================================================
def anim_se_kamado(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    DARK_CAV = hex_to_rgba("#14111a")
    RIM_DARK = hex_to_rgba("#362325")
    EMBER_D = hex_to_rgba("#4b3131")
    EMBER_R = hex_to_rgba("#b74914")
    ORANGE = hex_to_rgba("#e4832a")
    GOLD = hex_to_rgba("#f6c159")
    CREAM_W = hex_to_rgba("#f5f0e1")
    STEAM_B = hex_to_rgba("#e8e1ce")
    STEAM_A = hex_to_rgba("#d6cfbc")
    STEAM_8 = hex_to_rgba("#c0b9a8")

    fire_ramp = [EMBER_D, EMBER_R, ORANGE, GOLD, CREAM_W]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Dual fireboxes: Left x=7..10, Right x=21..24, y=19..23
        for bx0, bx1, p_off in [(7, 10, 0.0), (21, 24, 2.2)]:
            cx = (bx0 + bx1) / 2.0
            for y in range(19, 24):
                for x in range(bx0, bx1 + 1):
                    u = abs(x - cx) / 2.0
                    wave = 0.85 * math.sin(ph + p_off - x * 1.1) + 0.45 * math.cos(ph * 2.0 + p_off)
                    top_y = 20.1 + u * 1.1 - 0.85 * wave
                    if y < top_y:
                        safe_set(px, W, H, x, y, DARK_CAV)
                    else:
                        heat = (y - top_y) / max(1.1, 23.6 - top_y) * (1.0 - 0.22 * u)
                        safe_set(px, W, H, x, y, pick_ramp(fire_ramp, min(0.95, heat)))

        # 2) Alternating natural steam puffs from left pot (f=1..5) and right pot (f=3..7)
        #    Both complete their rise & dissipate cycle cleanly before f=0 (zero pop!)
        if 1 <= f <= 5:
            pL = (f - 1) / 4.0  # 0.0 -> 1.0
            sy = int(round(5.5 - pL * 4.5))  # y=5..1
            sx = 9 + int(round(1.0 * math.sin(pL * math.pi * 1.5)))
            col = CREAM_W if pL < 0.35 else (STEAM_B if pL < 0.7 else STEAM_8)
            safe_set(px, W, H, sx, sy, col)
            if 0.2 <= pL <= 0.65:
                safe_set(px, W, H, sx + 1, sy + 1, STEAM_A)
            # Subtle steam seam glint at wooden lid edge
            if f in (2, 3):
                safe_set(px, W, H, 6, 7, STEAM_B)

        if 3 <= f <= 7:
            pR = (f - 3) / 4.0  # 0.0 -> 1.0
            sy = int(round(5.5 - pR * 4.5))
            sx = 22 + int(round(1.0 * math.cos(pR * math.pi * 1.5)))
            col = CREAM_W if pR < 0.35 else (STEAM_B if pR < 0.7 else STEAM_8)
            safe_set(px, W, H, sx, sy, col)
            if 0.2 <= pR <= 0.65:
                safe_set(px, W, H, sx - 1, sy + 1, STEAM_A)
            if f in (4, 5):
                safe_set(px, W, H, 25, 7, STEAM_B)

        frames.append(fr)
    return frames


# =============================================================================
# 14. prehistoric__ph-stone-circle (64x48, 8f)
#     Ancient megalithic sun-rune pulse & drifting spirit/amber dust motes
# =============================================================================
def anim_ph_stone_circle(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    STONE_HI = hex_to_rgba("#b2a593")
    STONE_M = hex_to_rgba("#928577")
    OCHRE_WARM = hex_to_rgba("#c89e62")
    AMBER_GLOW = hex_to_rgba("#e2be78")
    SUN_GOLD = hex_to_rgba("#f5dc9c")
    EARTH_DARK = hex_to_rgba("#704a2d")

    # Carved inner-face rune coordinates on the 9 main standing stones around the oval
    stone_runes = [
        # (angle_rad, [(x, y), ...]) clockwise from top-left
        (-2.25, [(13, 8), (13, 9), (14, 9), (13, 10)]),
        (-1.65, [(28, 7), (28, 8), (29, 8), (28, 9)]),
        (-1.05, [(43, 7), (43, 8), (44, 8), (43, 9)]),
        (-0.45, [(54, 12), (54, 13), (55, 13)]),
        (0.20, [(56, 21), (56, 22), (55, 22), (56, 23)]),
        (0.85, [(49, 28), (49, 29), (50, 29), (49, 30)]),
        (1.45, [(35, 29), (35, 30), (36, 30), (35, 31)]),
        (2.15, [(20, 28), (20, 29), (21, 29), (20, 30)]),
        (2.85, [(7, 18), (7, 19), (8, 19), (7, 20)]),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        # Envelope sin(pi * t) smoothly tapers 0 -> 1 -> 0 so f=0 has zero jump!
        env = math.sin(math.pi * t)
        sweep_ang = -math.pi + 2.0 * math.pi * t

        fr = orig.copy()
        px = fr.load()

        # 1) Clockwise sun-rune wave across the standing monoliths
        for s_ang, pts in stone_runes:
            # Angular proximity to sweeping sun-alignment wave
            da = math.atan2(math.sin(s_ang - sweep_ang), math.cos(s_ang - sweep_ang))
            prox = max(0.0, 1.0 - abs(da) / 1.65)
            inten = env * (0.35 + 0.65 * prox)
            for idx, (rx, ry) in enumerate(pts):
                loc = inten * (1.0 if idx in (1, 2) else 0.78)
                if loc > 0.70:
                    safe_set(px, W, H, rx, ry, SUN_GOLD)
                elif loc > 0.48:
                    safe_set(px, W, H, rx, ry, AMBER_GLOW)
                elif loc > 0.26:
                    safe_set(px, W, H, rx, ry, OCHRE_WARM)
                elif loc > 0.12:
                    safe_set(px, W, H, rx, ry, STONE_HI)

        # 2) Subtle ancient ritual ring pulse on the packed-earth floor (center ~(31.5, 24.5))
        for deg in range(0, 360, 24):
            a = math.radians(deg) + sweep_ang * 0.5
            gx = int(round(31.5 + 11.0 * math.cos(a)))
            gy = int(round(23.5 + 4.2 * math.sin(a)))
            if opx[gx, gy] in (hex_to_rgba("#8a5f3a"), EARTH_DARK):
                w = env * (0.5 + 0.5 * math.cos(a - sweep_ang))
                if w > 0.58:
                    safe_set(px, W, H, gx, gy, AMBER_GLOW if w > 0.78 else OCHRE_WARM)
                elif w > 0.30:
                    safe_set(px, W, H, gx, gy, STONE_M)

        # 3) 3 tiny golden spirit/sun dust motes rising gently above the earth circle (f=1..7)
        mote_seeds = [(25, 24, 0.0), (32, 22, 1.8), (39, 25, 3.5)]
        for mx0, my0, mph in mote_seeds:
            my = int(round(my0 - f * 0.85))
            mx = mx0 + int(round(math.sin(t * 6.28 + mph)))
            if env > 0.35:
                safe_set(px, W, H, mx, my, SUN_GOLD if env > 0.75 else OCHRE_WARM)

        frames.append(fr)
    return frames


# =============================================================================
# 15. murim_wuxia__mu-in-dojo-censer (48x48, 8f)
#     S-curve incense smoke ribbon + warm breathing belly vents
# =============================================================================
def anim_mu_dojo_censer(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    SMOKE_W = hex_to_rgba("#eef2f2")
    SMOKE_L = hex_to_rgba("#dde2e8")
    SMOKE_M = hex_to_rgba("#c4cad6")
    SMOKE_D = hex_to_rgba("#aa9a94")

    GOLD_P = hex_to_rgba("#f8eca0")
    GOLD_M = hex_to_rgba("#ecd060")
    GOLD_D = hex_to_rgba("#d4ac38")
    AMBER = hex_to_rgba("#e8a448")
    EMBER_B = hex_to_rgba("#77423a")
    EMBER_L = hex_to_rgba("#95593f")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Clear smoke region y=0..5 (lid finial starts at y=6)
        for y in range(0, 6):
            for x in range(18, 30):
                safe_set(px, W, H, x, y, TRANSPARENT)

        # Continuous S-curve incense ribbon anchored to lid tip (23.5, 6)
        # Matches f=0's exact curve x(y=5..1) = [24.5, 25.5, 23.5, 22.5, 24.5] at ph=0!
        for y in range(0, 6):
            if y == 0 and f not in (2, 3, 6, 7):
                continue
            sx = 23.8 + 1.45 * math.sin((5 - y) * 1.35 - ph + 0.55)
            ix = int(round(sx))
            if y >= 4:
                safe_set(px, W, H, ix, y, SMOKE_L)
                safe_set(px, W, H, ix + 1, y, SMOKE_M if y == 5 else SMOKE_W)
            elif y >= 2:
                safe_set(px, W, H, ix, y, SMOKE_L)
                safe_set(px, W, H, ix + 1, y, SMOKE_W)
            elif y == 1:
                safe_set(px, W, H, ix, y, SMOKE_M)
                safe_set(px, W, H, ix + 1, y, SMOKE_L)
            else:
                safe_set(px, W, H, ix, y, SMOKE_D)

        # Delicate secondary wisp from side lid vents at y=8..9
        if f in (2, 3, 4):
            safe_set(px, W, H, 19, 9 - (f - 2), SMOKE_M if f == 2 else SMOKE_D)
        if f in (5, 6, 7):
            safe_set(px, W, H, 28, 9 - (f - 5), SMOKE_M if f == 5 else SMOKE_D)

        # 2) Subtle breathing ember glow inside carved belly vents (y=20..23, x=13..34)
        breath = math.sin(ph)
        for y in range(20, 24):
            for x in range(13, 35):
                oc = opx[x, y]
                w = breath + 0.35 * math.sin(x * 0.6 + ph)
                if oc == GOLD_M and w > 0.55:
                    safe_set(px, W, H, x, y, GOLD_P)
                elif oc == EMBER_B and w > 0.65:
                    safe_set(px, W, H, x, y, EMBER_L)
                elif oc == GOLD_D and w > 0.55:
                    safe_set(px, W, H, x, y, AMBER)

        frames.append(fr)
    return frames


# =============================================================================
# 16. murim_wuxia__mu-prop-bronze-ding (32x48, 8f)
#     Courtyard 3-legged bronze ding: 3 glowing incense tips & tall S-plume
# =============================================================================
def anim_mu_bronze_ding(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    SMOKE_B = hex_to_rgba("#fcfaf4")
    SMOKE_A = hex_to_rgba("#eef2f2")
    SMOKE_Z = hex_to_rgba("#f2eeea")
    SMOKE_X = hex_to_rgba("#dde2e8")
    SMOKE_T = hex_to_rgba("#c4cad6")

    TIP_WARM = hex_to_rgba("#f6cc7c")
    TIP_HOT = hex_to_rgba("#f8eca0")
    TIP_DIM = hex_to_rgba("#e8a448")
    STICK_RED = hex_to_rgba("#b84434")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Clear tall incense smoke plume y=0..10 (incense tips start at y=11)
        for y in range(0, 11):
            for x in range(10, 22):
                safe_set(px, W, H, x, y, TRANSPARENT)

        # Advect 10px-tall S-curve smoke ribbon upward!
        # Matches f=0's exact wave: center(y) = 15.3 - 1.35 * sin(2*pi*(10 - y)/6.0 - ph)
        for y in range(0, 11):
            if y == 0 and f not in (1, 2, 5, 6):
                continue
            u = 10 - y
            amp = min(1.45, 0.35 + u * 0.16)
            cx = 15.3 - amp * math.sin(2.0 * math.pi * (u / 6.0) - ph)
            ix = int(round(cx))

            if y == 0:
                safe_set(px, W, H, ix, y, SMOKE_X)
            elif y == 1:
                safe_set(px, W, H, ix, y, SMOKE_X if f % 2 == 0 else SMOKE_T)
            elif y == 2:
                safe_set(px, W, H, ix, y, SMOKE_B)
                safe_set(px, W, H, ix + 1, y, SMOKE_T)
            else:
                # 3px wide silky ribbon: soft outer edge + bright white core + soft trailing edge
                safe_set(px, W, H, ix - 1, y, SMOKE_T if y % 2 == 1 else SMOKE_X)
                safe_set(px, W, H, ix, y, SMOKE_B)
                safe_set(px, W, H, ix + 1, y, SMOKE_A if y % 3 == 1 else (SMOKE_Z if y % 3 == 0 else SMOKE_X))

        # 2) Glowing cherry-ember pulse on the 3 incense stick tips: (16,11), (14,12), (18,12)
        tips = [(16, 11, 0.0), (14, 12, 2.1), (18, 12, 4.2)]
        for tx, ty, tph in tips:
            tv = math.sin(ph + tph)
            if tv > 0.55:
                safe_set(px, W, H, tx, ty, SMOKE_B if tv > 0.85 else TIP_HOT)
            elif tv > -0.25:
                safe_set(px, W, H, tx, ty, TIP_WARM)
            else:
                safe_set(px, W, H, tx, ty, TIP_DIM if tv > -0.7 else STICK_RED)

        frames.append(fr)
    return frames


# =============================================================================
# 17. murim_wuxia__mu-prop-sect-banners (48x48, 8f)
#     Dual Crimson & Indigo Sect Banners — Traveling cloth wave, folds & tassels
# =============================================================================
def anim_mu_sect_banners(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Left crimson banner fold ramp
    R_DARK = hex_to_rgba("#8e2a30")
    R_MID = hex_to_rgba("#b84434")
    R_LIT = hex_to_rgba("#d86a44")
    # Right indigo banner fold ramp
    B_DARK = hex_to_rgba("#181c4c")
    B_MID = hex_to_rgba("#262e6c")
    B_LIT = hex_to_rgba("#3a468c")
    # Gold & Jade trim ramps
    G_MID = hex_to_rgba("#ecd060")
    G_LIT = hex_to_rgba("#f8eca0")
    G_SHAD = hex_to_rgba("#d4ac38")
    J_DARK = hex_to_rgba("#3c9888")
    J_MID = hex_to_rgba("#6cbca0")
    J_LIT = hex_to_rgba("#a4dcc0")

    def shade_banner_px(c, fold: float):
        if fold > 0.52:
            if c == R_MID:
                return R_LIT
            if c == R_DARK:
                return R_MID
            if c == B_MID:
                return B_LIT
            if c == B_DARK:
                return B_MID
            if c == G_MID:
                return G_LIT
            if c == J_MID:
                return J_LIT
            if c == J_DARK:
                return J_MID
        elif fold < -0.52:
            if c == R_LIT:
                return R_MID
            if c == R_MID:
                return R_DARK
            if c == B_LIT:
                return B_MID
            if c == B_MID:
                return B_DARK
            if c == G_LIT:
                return G_MID
            if c == G_MID:
                return G_SHAD
            if c == J_LIT:
                return J_MID
            if c == J_MID:
                return J_DARK
        return c

    # Explicit cloth/emblem color sets so iron pole brackets (#848a92) & stone pedestals (#6d6363) NEVER move!
    clothL_cols = {
        R_DARK, R_MID, R_LIT, G_MID, G_LIT, G_SHAD,
        hex_to_rgba("#faf3dc"),
    }
    clothR_cols = {
        B_DARK, B_MID, B_LIT, J_DARK, J_MID, J_LIT,
        hex_to_rgba("#eef2f2"), hex_to_rgba("#fcfaf4"),
    }

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # Animate Left Banner Cloth (x=11..25, y=6..31; pole at x<=10, bracket at (11..12,30), pedestal y>=32)
        protectedL = set()
        for y in range(6, 32):
            for x in range(11, 26):
                if y == 6 and x <= 21:
                    protectedL.add((x, y))
                elif opx[x, y][3] > 0 and opx[x, y] not in clothL_cols:
                    protectedL.add((x, y))
                else:
                    safe_set(px, W, H, x, y, TRANSPARENT)

        for y in range(6, 32):
            for x in range(11, 26):
                if (x, y) in protectedL:
                    continue
                u = max(0.0, (x - 11.0) / 11.0)
                v = max(0.0, (y - 6.0) / 22.0)
                pin = min(1.0, 0.55 * u + 0.65 * v)
                w = math.sin(ph - v * 3.6 - u * 1.8)
                dx = int(round(1.10 * pin * w)) if (x >= 12 and y >= 8) else 0
                dy = int(round(0.60 * pin * math.cos(ph - v * 3.2))) if (u > 0.55 and y >= 9) else 0
                sx = max(11, x - dx)
                sy = max(7, y - dy)
                if sx < 26 and sy < 32 and (sx, sy) not in protectedL:
                    src_c = opx[sx, sy]
                    if src_c in clothL_cols:
                        fold = w * min(1.0, 0.35 + 0.75 * pin)
                        safe_set(px, W, H, x, y, shade_banner_px(src_c, fold))

        # Left banner hanging left tassel (x=6, y=7..10) gentle sway
        tasselL_dx = 1 if math.sin(ph) > 0.55 else 0
        if tasselL_dx != 0:
            for y in range(8, 11):
                c = opx[6, y]
                safe_set(px, W, H, 6, y, TRANSPARENT)
                safe_set(px, W, H, 6 - tasselL_dx, y, c)

        # Animate Right Indigo Banner Cloth (x=32..46, y=8..32; pole x<=31, bracket (32..33,31), pedestal y>=33)
        phR = ph - 1.1
        protectedR = set()
        for y in range(8, 33):
            for x in range(32, 47):
                if y == 8 and x <= 43:
                    protectedR.add((x, y))
                elif opx[x, y][3] > 0 and opx[x, y] not in clothR_cols:
                    protectedR.add((x, y))
                else:
                    safe_set(px, W, H, x, y, TRANSPARENT)

        for y in range(8, 33):
            for x in range(32, 47):
                if (x, y) in protectedR:
                    continue
                u = max(0.0, (x - 32.0) / 11.0)
                v = max(0.0, (y - 8.0) / 22.0)
                pin = min(1.0, 0.55 * u + 0.65 * v)
                w = math.sin(phR - v * 3.6 - u * 1.8)
                dx = int(round(1.10 * pin * w)) if (x >= 33 and y >= 10) else 0
                dy = int(round(0.60 * pin * math.cos(phR - v * 3.2))) if (u > 0.55 and y >= 11) else 0
                sx = max(32, x - dx)
                sy = max(9, y - dy)
                if sx < W and sy < 33 and (sx, sy) not in protectedR:
                    src_c = opx[sx, sy]
                    if src_c in clothR_cols:
                        fold = w * min(1.0, 0.35 + 0.75 * pin)
                        safe_set(px, W, H, x, y, shade_banner_px(src_c, fold))

        # Right banner hanging left jade tassel (x=27, y=9..12) gentle sway
        tasselR_dx = 1 if math.sin(phR) > 0.55 else 0
        if tasselR_dx != 0:
            for y in range(10, 13):
                c = opx[27, y]
                safe_set(px, W, H, 27, y, TRANSPARENT)
                safe_set(px, W, H, 27 - tasselR_dx, y, c)

        frames.append(fr)
    return frames


# =============================================================================
# 18. pirate_isles__pi-flagpole (16x32, 8f)
#     Jolly Roger Pirate Flag billowing in sea wind (skull & crossbones intact)
# =============================================================================
def anim_pi_flagpole(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    CLOTH_BASE = hex_to_rgba("#2a2026")
    CLOTH_DARK = hex_to_rgba("#1c1418")
    CLOTH_HI = hex_to_rgba("#3e3832")
    SKULL_W = hex_to_rgba("#ffffff")
    BONE_L = hex_to_rgba("#eeeadc")
    BONE_S = hex_to_rgba("#d8d2c0")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # Clear flag cloth region x=9..15, y=0..12 (pole is at x=6..8, finial x=5..10 at y=0..1)
        for y in range(0, 13):
            for x in range(9, 16):
                # Preserve brass finial at x=9..10, y=0..1!
                if y in (0, 1) and x in (9, 10):
                    continue
                safe_set(px, W, H, x, y, TRANSPARENT)

        # Column-by-column traveling sea-wind wave from pole (x=9, pinned) to fly edge (x=15)
        for x in range(9, 16):
            u = (x - 9.0) / 6.0  # 0 at pole -> 1 at fly tip
            # Wave relative to f=0's rest curve so f=0 -> f=1 and f=7 -> f=0 transition smoothly!
            w_now = math.sin(ph - u * 2.6)
            w_rest = math.sin(-u * 2.6)
            # Column x=9 pinned (dy=0); outer columns billow -1..+1 px
            dy = 0 if x == 9 else int(round(0.95 * u * (w_now - w_rest)))
            dy = max(-1, min(1, dy))

            # Subtle foreshortening: when fly edge curls sharply (abs(w_now) > 0.92), tuck x=15 slightly
            if x == 15 and f in (3, 7):
                continue

            fold = w_now * (0.25 + 0.75 * u)
            for sy in range(1, 12):
                if sy == 1 and x in (9, 10):
                    continue  # finial pixel
                src_c = opx[x, sy]
                if src_c[3] == 0:
                    continue
                ny = sy + dy
                if ny < 0 or ny > 12 or (ny in (0, 1) and x in (9, 10)):
                    continue

                # Modulate cloth fold lighting while keeping skull & crossbones super crisp!
                out_c = src_c
                if src_c == CLOTH_BASE:
                    if fold > 0.58 and 2 < sy < 10:
                        out_c = CLOTH_HI
                    elif fold < -0.58:
                        out_c = CLOTH_DARK
                elif src_c == SKULL_W and fold < -0.60:
                    out_c = BONE_L
                elif src_c == BONE_L and fold < -0.55:
                    out_c = BONE_S
                safe_set(px, W, H, x, ny, out_c)

            # When x=15 tucks on curl frames (f=3, 7), accentuate curl fold on x=14
            if x == 14 and f in (3, 7):
                for yy in range(2, 11):
                    if px[14, yy][3] > 0 and px[14, yy] == CLOTH_BASE:
                        safe_set(px, W, H, 14, yy, CLOTH_HI if f == 3 else CLOTH_DARK)

        frames.append(fr)
    return frames


# =============================================================================
# 19. sengoku_edo__se-in-door-noren (16x48, 8f)
#     Split indigo shop noren swaying in doorway draft (rod pinned at y=16..17)
# =============================================================================
def anim_se_door_noren(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size

    HEM_DARK = hex_to_rgba("#1d2a4d")
    INDIGO_SH = hex_to_rgba("#2b3d6a")
    INDIGO_MID = hex_to_rgba("#405788")
    INDIGO_HI = hex_to_rgba("#5d77a6")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ph = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # Clear interior doorway cloth zone x=2..13, y=18..31 (keep rod sleeve y=16..17 & wood jambs x=0..1, 14..15)
        for y in range(18, 32):
            for x in range(2, 14):
                safe_set(px, W, H, x, y, TRANSPARENT)

        # Left panel (rest x=2..7, hem y=29) & Right panel (rest x=9..13, hem y=29)
        # Gentle shop-door breeze: panels billow outward/upward (f=1..4) and settle with slight lag (f=5..7)
        breezeL = math.sin(ph)
        breezeR = math.sin(ph - 0.85)

        # Left noren panel (base lit indigo #405788)
        liftL = 1 if breezeL > 0.45 else 0
        hemL = 29 - liftL
        for y in range(18, hemL + 1):
            v = (y - 18.0) / 11.0  # 0 at top -> 1 at bottom
            fold = math.sin(ph - v * 3.1)
            # Center slit edge at x=7 pulls back 1px near bottom when billowing strongly
            right_x = 6 if (breezeL > 0.55 and y >= 24) else 7
            left_x = 3 if (breezeL < -0.65 and y >= 26) else 2
            for x in range(left_x, right_x + 1):
                if y == hemL:
                    col = HEM_DARK
                elif fold > 0.58 and y >= 20:
                    col = INDIGO_HI
                elif fold < -0.52 and y >= 20:
                    col = INDIGO_SH
                else:
                    col = INDIGO_MID
                safe_set(px, W, H, x, y, col)

        # Right noren panel (base shaded indigo #2b3d6a)
        liftR = 1 if breezeR > 0.45 else 0
        hemR = 29 - liftR
        for y in range(18, hemR + 1):
            v = (y - 18.0) / 11.0
            fold = math.sin(ph - 0.85 - v * 3.1)
            left_x = 10 if (breezeR > 0.55 and y >= 24) else 9
            right_x = 12 if (breezeR < -0.65 and y >= 26) else 13
            for x in range(left_x, right_x + 1):
                if y == hemR:
                    col = HEM_DARK
                elif fold > 0.52 and y >= 20:
                    col = INDIGO_MID
                elif fold < -0.58 and y >= 21:
                    col = HEM_DARK
                else:
                    col = INDIGO_SH
                safe_set(px, W, H, x, y, col)

        frames.append(fr)
    return frames


# =============================================================================
# Dispatch Table & Strip Builder
# =============================================================================
ANIMATORS = {
    "gothic_manor__gm-bld-fountain": anim_gm_fountain,
    "pirate_isles__pi-lighthouse": anim_pi_lighthouse,
    "gothic_manor__gm-ogv2-gargoyle-fireplace": anim_gm_fireplace,
    "murim_wuxia__mu-alchemy-pill-furnace": anim_mu_pill_furnace,
    "murim_wuxia__mu-in-wok-hearth": anim_mu_wok_hearth,
    "pirate_isles__pi-fireplace": anim_pi_fireplace,
    "pirate_isles__pi-tiki-torch": anim_pi_tiki_torch,
    "pirate_isles__pi-torch-stand": anim_pi_torch_stand,
    "sengoku_edo__se-in-irori": anim_se_irori,
    "sengoku_edo__se-in-se-ogv2-katana-forge-bellows": anim_se_katana_forge,
    "sengoku_edo__se-in-se-ogv2-sobaya-noodle-boiler": anim_se_sobaya_boiler,
    "sengoku_edo__se-ogv2-kagaribi-brazier": anim_se_kagaribi,
    "gothic_manor__gm-ogv2-occult-orrery-desk": anim_gm_orrery_desk,
    "sengoku_edo__se-in-kamado": anim_se_kamado,
    "prehistoric__ph-stone-circle": anim_ph_stone_circle,
    "murim_wuxia__mu-in-dojo-censer": anim_mu_dojo_censer,
    "murim_wuxia__mu-prop-bronze-ding": anim_mu_bronze_ding,
    "murim_wuxia__mu-prop-sect-banners": anim_mu_sect_banners,
    "pirate_isles__pi-flagpole": anim_pi_flagpole,
    "sengoku_edo__se-in-door-noren": anim_se_door_noren,
}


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

        strip = Image.new("RGBA", (W * N, H), TRANSPARENT)
        for fi, fr in enumerate(frames):
            strip.paste(fr, (fi * W, 0))

        strip.save(strip_path)
        uniq = len({fr.tobytes() for fr in frames})
        print(f"[{idx + 1:02d}/20] {slug:50s} -> {strip.size[0]:4d}x{strip.size[1]:2d} ({uniq}/{N} unique)")


if __name__ == "__main__":
    main()
