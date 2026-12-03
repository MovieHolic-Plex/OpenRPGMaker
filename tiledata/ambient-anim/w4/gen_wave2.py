#!/usr/bin/env python3
"""
Carbon Pixel-Art Animator — Worker W4 (현대 도시 · 캠퍼스, Wave 2 — 19종)
Generates horizontal N-frame RGBA strips for tiledata/ambient-anim/w4/wave2_manifest.json.

Rules enforced:
  - Frame 0 is 100% byte-identical to origPng
  - Strictly binary alpha (0 or 255)
  - Zero newly introduced pure black (#000000) pixels
  - Deterministic, smooth cyclic physics (t = f / N) strictly localized to moving parts
  - Respects -1 tile slots in multi-tile layouts
"""
import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "wave2_manifest.json"
TAU = 2.0 * math.pi


def hex_rgba(hx: str, a: int = 255) -> tuple[int, int, int, int]:
    hx = hx.lstrip("#")
    r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
    if a == 255 and (r, g, b) == (0, 0, 0):
        b = 4  # never introduce pure #000000
    return (r, g, b, 255 if a else 0)


def px_hex(rgba: tuple[int, int, int, int]) -> str:
    if rgba[3] == 0:
        return ""
    return f"#{rgba[0]:02x}{rgba[1]:02x}{rgba[2]:02x}"


def put(px, W: int, H: int, x: int, y: int, c: tuple[int, int, int, int], valid_tiles=None):
    if not (0 <= x < W and 0 <= y < H):
        return
    if valid_tiles is not None and (x // 16, y // 16) not in valid_tiles:
        return
    if c[3] != 0:
        r, g, b = c[0], c[1], c[2]
        if (r, g, b) == (0, 0, 0):
            b = 4
        px[x, y] = (r, g, b, 255)
    else:
        px[x, y] = (0, 0, 0, 0)


def ramp_pick(ramp: list[tuple[int, int, int, int]], u: float) -> tuple[int, int, int, int]:
    """Pick from ordered dark->bright palette ramp for u in [0.0, 1.0]."""
    u = max(0.0, min(0.9999, u))
    return ramp[int(u * len(ramp))]


def valid_tile_coords(it: dict) -> set[tuple[int, int]]:
    w = it["w"]
    out = set()
    for idx, tid in enumerate(it["tiles"]):
        if tid > 0:
            out.add((idx % w, idx // w))
    return out


# ==============================================================================
# 0. modern_campus__mc-in-mc-water-fountain (16x32, 12f) — 음수대(스테인리스 대야)
# ==============================================================================
def anim_mc_water_fountain(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    c_recess = hex_rgba("#4e4d59")
    c_floor = hex_rgba("#646473")
    c_rip_dk = hex_rgba("#4a5d8a")
    c_blue = hex_rgba("#5882db")
    c_lt = hex_rgba("#7b9cf7")
    c_pale = hex_rgba("#c8d8fc")
    c_foam = hex_rgba("#f6f1fc")
    c_nozzle = hex_rgba("#bbb4c4")

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # Bubbler stream arcing from central nozzle (8,12) up to y=11 and splashing at (7..8, 14)
        if 1 <= f <= 10:
            surge = math.sin(phase)
            # Apex at y=11 during active flow
            put(px, W, H, 8, 11, c_foam if f % 3 == 1 else c_pale, vtiles)
            if surge > 0.15:
                put(px, W, H, 7, 11, c_lt if surge < 0.65 else c_pale, vtiles)
            put(px, W, H, 8, 12, c_nozzle if f % 4 == 0 else c_foam, vtiles)

            # Falling water column at x=7..8, y=12..14 with traveling bright beads
            for y in (12, 13, 14):
                bead = math.sin(y * 1.5 - phase * 3.0)
                col_main = c_foam if bead > 0.45 else (c_pale if bead > -0.15 else c_lt)
                if y >= 13:
                    put(px, W, H, 7, y, col_main, vtiles)
                    put(px, W, H, 8, y, c_lt if bead > 0.0 else c_blue, vtiles)
                elif surge > -0.2:
                    put(px, W, H, 7, 12, c_pale if bead > 0.2 else c_lt, vtiles)

            # Tiny splash droplets inside stainless basin recess (y=12..13)
            if f % 4 == 1:
                put(px, W, H, 6, 13, c_pale, vtiles)
            elif f % 4 == 3:
                put(px, W, H, 9, 13, c_pale, vtiles)

            # Concentric basin water ripples on stainless floor (y=14..15, x=4..11)
            for y, x0, x1 in ((14, 4, 11), (15, 5, 10)):
                for x in range(x0, x1 + 1):
                    if (x, y) in ((7, 14), (8, 14)):
                        continue
                    d = math.hypot(x - 7.5, (y - 14.0) * 1.4)
                    rip = math.sin(d * 1.9 - phase * 2.0)
                    if rip > 0.55:
                        put(px, W, H, x, y, c_pale if d < 1.8 else c_lt, vtiles)
                    elif rip > 0.15:
                        put(px, W, H, x, y, c_blue if d < 2.5 else c_rip_dk, vtiles)
                    else:
                        put(px, W, H, x, y, c_floor, vtiles)
        else:
            # f == 11: Gentle taper transitioning smoothly back to f=0 ((8,12)=#bbb4c4, (8,13)=#7b9cf7)
            put(px, W, H, 8, 12, c_pale, vtiles)
            put(px, W, H, 8, 13, c_pale, vtiles)
            put(px, W, H, 7, 14, c_lt, vtiles)
            put(px, W, H, 8, 14, c_rip_dk, vtiles)
            put(px, W, H, 6, 14, c_rip_dk, vtiles)
            put(px, W, H, 9, 14, c_rip_dk, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 1. modern_city__mc-prop-kr-lighthouse-red (32x64, 12f) — 한국 항구 방파제 빨간 원통 등대
# ==============================================================================
def anim_kr_lighthouse_red(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Palette colors from origPng
    c_wht = hex_rgba("#fcfaf4")
    c_ice = hex_rgba("#eef2f2")
    c_cyan_hi = hex_rgba("#c4e0e4")
    c_mint_hi = hex_rgba("#a4dcc0")
    c_sky = hex_rgba("#86b8c8")
    c_teal = hex_rgba("#5490a8")
    c_mid_b = hex_rgba("#346a86")
    c_deep_b = hex_rgba("#224868")
    c_navy = hex_rgba("#162a4a")
    c_mull_c = hex_rgba("#201e30")
    c_mull_l = hex_rgba("#2f2e42")

    c_pink = hex_rgba("#f4c8cc")
    c_rose = hex_rgba("#e09aa8")
    c_red_hi = hex_rgba("#d86a44")
    c_red_mid = hex_rgba("#b84434")
    c_red_dk = hex_rgba("#8e2a30")

    glass_ramp = [c_navy, c_deep_b, c_mid_b, c_teal, c_sky, c_mint_hi, c_cyan_hi, c_ice, c_wht]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        # Offset angle slightly so f=0 corresponds cleanly to front-center-left focus (~15.4)
        ang = TAU * f / N

        # 360-degree rotating Fresnel optic inside lantern room (x=12..19, y=7..10 & y=12)
        beam_x = 15.5 - 3.3 * math.sin(ang)
        front_depth = math.cos(ang)  # +1 facing front, -1 facing rear

        for y in (7, 8, 9, 10, 12):
            for x in range(12, 20):
                # Keep gallery rail posts on row 12 intact
                if y == 12 and px_hex(opx[x, y]) in ("#a8aeb0", "#646874", "#484a58"):
                    continue
                # Mullion columns at x=14 and x=17 stay dark unless intensely front-glared on y=9..10
                is_mullion = x in (14, 17)
                dist = abs(x - beam_x)
                row_focus = 1.0 if y in (9, 10) else (0.78 if y == 8 else 0.52)

                if front_depth >= -0.15:
                    # Front sweep: bright white/cyan optic core sweeping across glass panes
                    front_gain = 0.55 + 0.45 * max(0.0, front_depth)
                    intensity = max(0.0, 1.0 - dist / 2.8) * row_focus * front_gain
                    if is_mullion:
                        if intensity > 0.72 and y in (9, 10):
                            put(px, W, H, x, y, c_cyan_hi if intensity < 0.86 else c_wht, vtiles)
                        else:
                            put(px, W, H, x, y, c_mull_l if x == 14 else c_mull_c, vtiles)
                    else:
                        u = 0.20 + 0.80 * intensity
                        put(px, W, H, x, y, ramp_pick(glass_ramp, u), vtiles)
                else:
                    # Rear sweep: optic sweeps left-to-right behind central lens column (dimmer harbor glow)
                    rear_x = 15.5 + 2.8 * math.sin(ang)
                    rdist = abs(x - rear_x)
                    if is_mullion:
                        put(px, W, H, x, y, c_mull_l if x == 14 else c_mull_c, vtiles)
                    else:
                        u = 0.08 + 0.46 * max(0.0, 1.0 - rdist / 2.6) * row_focus
                        put(px, W, H, x, y, ramp_pick(glass_ramp, u), vtiles)

        # Crisp specular star-glints at lantern rim when beam aims dead-left (f=2..4) or dead-right (f=8..10)
        if f in (2, 3, 4):
            put(px, W, H, 11, 9, c_wht if f == 3 else c_cyan_hi, vtiles)
            put(px, W, H, 10, 9, c_cyan_hi if f == 3 else c_sky, vtiles)
            if f == 3:
                put(px, W, H, 9, 9, c_teal, vtiles)
                put(px, W, H, 10, 8, c_sky, vtiles)
            # Illuminate left gallery railing top (x=7..12, y=11)
            for rx in range(8, 13):
                put(px, W, H, rx, 11, c_wht if f == 3 else hex_rgba("#f2eeea"), vtiles)
        elif f in (8, 9, 10):
            put(px, W, H, 20, 9, c_wht if f == 9 else c_cyan_hi, vtiles)
            put(px, W, H, 21, 9, c_cyan_hi if f == 9 else c_sky, vtiles)
            if f == 9:
                put(px, W, H, 22, 9, c_teal, vtiles)
                put(px, W, H, 21, 8, c_sky, vtiles)
            # Illuminate right gallery railing top (x=19..24, y=11)
            for rx in range(19, 24):
                put(px, W, H, rx, 11, c_wht if f == 9 else hex_rgba("#f2eeea"), vtiles)
        elif f in (1, 11):
            # Front sweep illuminates center railing (x=13..18, y=11 & y=13)
            for rx in range(13, 18):
                put(px, W, H, rx, 11, c_wht, vtiles)

        # Top aviation obstruction beacon tip (x=15, y=0..1) smooth red/white marine flash
        beacon_wave = math.cos(ang + math.pi * 0.5)
        if beacon_wave > 0.45:
            put(px, W, H, 15, 0, c_wht, vtiles)
            put(px, W, H, 15, 1, c_pink, vtiles)
        elif beacon_wave > -0.15:
            put(px, W, H, 15, 0, c_red_hi, vtiles)
            put(px, W, H, 15, 1, c_red_mid, vtiles)
        else:
            put(px, W, H, 15, 0, c_red_mid, vtiles)
            put(px, W, H, 15, 1, c_red_dk, vtiles)

        # Subtle warm/cool stairwell glint in the 2 tower portholes (x=15..16, y=24..25 & y=40..41)
        pw = math.sin(ang)
        if pw > 0.35:
            put(px, W, H, 15, 24, c_cyan_hi, vtiles)
            put(px, W, H, 15, 40, c_sky, vtiles)
        elif pw < -0.35:
            put(px, W, H, 15, 24, c_teal, vtiles)
            put(px, W, H, 15, 40, c_cyan_hi, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 2. modern_city__mc-in-ogv2-kr-bbq-hood (16x32, 12f) — 고깃집 자바라 배기 후드
# ==============================================================================
def anim_kr_bbq_hood(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    copper_ramp = [
        hex_rgba("#7a3440"),
        hex_rgba("#a04a38"),
        hex_rgba("#a85420"),
        hex_rgba("#c67832"),
        hex_rgba("#d07a2c"),
        hex_rgba("#e0a04c"),
        hex_rgba("#e8a448"),
        hex_rgba("#f6cc7c"),
        hex_rgba("#f8eca0"),
        hex_rgba("#fcfaf4"),
    ]
    copper_base = {
        "#7a3440": 0.12,
        "#a04a38": 0.24,
        "#a85420": 0.32,
        "#c67832": 0.44,
        "#d07a2c": 0.52,
        "#e0a04c": 0.64,
        "#e8a448": 0.72,
        "#f6cc7c": 0.84,
        "#f8eca0": 0.92,
    }
    c_smoke_wht = hex_rgba("#fcfaf4")
    c_smoke_lt = hex_rgba("#cdd2d0")
    c_smoke_mid = hex_rgba("#a8aeb0")
    c_smoke_dk = hex_rgba("#646874")
    c_spark_hi = hex_rgba("#f8eca0")
    c_spark_lo = hex_rgba("#e8a448")
    c_throat_glow1 = hex_rgba("#562945")
    c_throat_glow2 = hex_rgba("#7a3440")

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Dancing charcoal firelight reflections traveling UP the 5 copper bellows rings & lower rim
        for y in range(4, 27):
            for x in range(2, 13):
                hx = px_hex(opx[x, y])
                if hx in copper_base:
                    wave = 0.65 * math.sin(y * 0.55 + phase * 2.0 - x * 0.25) + 0.35 * math.cos(phase)
                    u = copper_base[hx] + 0.18 * wave
                    put(px, W, H, x, y, ramp_pick(copper_ramp, u), vtiles)

        # 2) Warm firelight pulse inside bottom suction throat (x=6..9, y=27..28)
        throat_pulse = math.sin(phase * 2.0)
        if throat_pulse > 0.15:
            col_t = c_throat_glow2 if throat_pulse > 0.6 else c_throat_glow1
            put(px, W, H, 7, 27, col_t, vtiles)
            put(px, W, H, 8, 27, col_t, vtiles)
            if throat_pulse > 0.5:
                put(px, W, H, 7, 28, c_throat_glow1, vtiles)

        # 3) Upward-sucked BBQ smoke wisps & tiny ember spark entering intake bell (y=28..31 -> y=27)
        for base_x, f_off in ((6, 0), (9, 4), (7, 8)):
            age = (f + f_off) % 6  # 2 suction cycles per 12f, skip drawing outside bell on f=11 taper
            if f == 11 and age > 3:
                continue
            sy = 31 - (age * 3) // 5  # rises from y=31 into nozzle at y=28..29
            sx = base_x + (1 if age in (1, 2) and base_x < 8 else (-1 if age in (1, 2) and base_x > 8 else 0))
            if sy >= 29 and opx[sx, sy][3] == 0:
                if age <= 1:
                    put(px, W, H, sx, sy, c_smoke_dk, vtiles)
                elif age <= 3:
                    put(px, W, H, sx, sy, c_smoke_mid, vtiles)
                    if sy - 1 >= 29 and opx[sx, sy - 1][3] == 0:
                        put(px, W, H, sx, sy - 1, c_smoke_lt, vtiles)
                else:
                    put(px, W, H, sx, sy, c_smoke_wht if age == 4 else c_smoke_lt, vtiles)

        # Tiny glowing charcoal spark sucked upward on frames 2..5
        if 2 <= f <= 5:
            spy = 31 - (f - 2)
            spx_x = 8 if f in (2, 5) else 7
            if spy >= 29:
                put(px, W, H, spx_x, spy, c_spark_hi if f in (3, 4) else c_spark_lo, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 3. modern_city__mc-in-ogv2-kr-bbq-meat-fridge (48x32, 12f) — 숙성육 쇼케이스 & 쌈채소 셀프바
# ==============================================================================
def anim_kr_bbq_meat_fridge(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_wht = hex_rgba("#fcfaf4")
    c_mist_lt = hex_rgba("#c4e0e4")
    c_mist_mid = hex_rgba("#86b8c8")
    c_mist_dk = hex_rgba("#346a86")
    c_yel = hex_rgba("#f8eca0")
    c_amb = hex_rgba("#e8a448")
    c_pch = hex_rgba("#ee9a6a")
    c_maroon = hex_rgba("#7a3440")
    c_grn_hi = hex_rgba("#a0dca0")
    c_grn = hex_rgba("#68bc74")
    c_grn_dk = hex_rgba("#247048")
    c_lime = hex_rgba("#a4d468")

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Top digital temp display & compressor LEDs ((8,2), (10,2), (28,27))
        if f in (2, 3, 8, 9):
            put(px, W, H, 8, 2, c_yel if f in (3, 9) else c_amb, vtiles)
        put(px, W, H, 10, 2, c_grn_hi if f % 4 in (1, 2) else c_grn, vtiles)
        put(px, W, H, 28, 27, c_grn_hi if (f + 2) % 6 < 3 else (c_grn if (f + 2) % 6 < 5 else c_grn_dk), vtiles)

        # 2) Warm dry-aging top showcase bulb strip (x=9..22, y=5..6)
        for x in range(11, 21):
            hx5 = px_hex(opx[x, 5])
            if hx5 in ("#f8eca0", "#7a3440"):
                w = math.sin(x * 0.7 - phase)
                if hx5 == "#f8eca0":
                    put(px, W, H, x, 5, c_wht if w > 0.55 else (c_yel if w > -0.35 else c_amb), vtiles)
                    put(px, W, H, x, 6, c_yel if w > 0.55 else (c_amb if w > -0.35 else c_pch), vtiles)
                elif w > 0.72:
                    put(px, W, H, x, 5, c_pch, vtiles)

        # 3) Cold showcase glass specular sheen sweeping across Left (x=4..13) & Right (x=18..27) doors
        sweep_l = 4.0 + ((f * 10.0) / N)
        sweep_r = 18.0 + (((f + 5) % N) * 10.0 / N)
        for y in range(9, 24):
            # Left door diagonal shimmer (only touching white/cyan highlight or neutral shelf pixels, preserving meat contour)
            for x in range(4, 14):
                hx = px_hex(opx[x, y])
                if hx in ("#c4e0e4", "#86b8c8", "#fcfaf4"):
                    d = abs((x + (y - 10) * 0.45) - sweep_l)
                    if d < 1.4:
                        put(px, W, H, x, y, c_wht, vtiles)
                    elif d < 2.8:
                        put(px, W, H, x, y, c_mist_lt, vtiles)
                    else:
                        put(px, W, H, x, y, c_mist_mid if hx != "#fcfaf4" else c_mist_lt, vtiles)
            # Right door diagonal shimmer
            for x in range(18, 28):
                hx = px_hex(opx[x, y])
                if hx in ("#c4e0e4", "#86b8c8", "#fcfaf4"):
                    d = abs((x + (y - 10) * 0.45) - sweep_r)
                    if d < 1.4:
                        put(px, W, H, x, y, c_wht, vtiles)
                    elif d < 2.8:
                        put(px, W, H, x, y, c_mist_lt, vtiles)
                    else:
                        put(px, W, H, x, y, c_mist_mid if hx != "#fcfaf4" else c_mist_lt, vtiles)

        # 4) Right-side ssam-vegetable self-bar ultrasonic cooling mist (x=33..45, y=8..13)
        # Sneeze-guard frost shimmer on y=8..9
        for x in range(33, 46):
            mw = math.sin(x * 0.65 - phase * 2.0)
            if mw > 0.62:
                put(px, W, H, x, 8, c_wht if mw > 0.85 else c_mist_lt, vtiles)
            elif mw < -0.55 and px_hex(opx[x, 8]) != "#fcfaf4":
                put(px, W, H, x, 8, c_mist_mid, vtiles)

        # Gentle chilled mist droplets drifting in the y=10 chiller slot & kissing ssam greens (y=12..13)
        if f != 11:
            for m_idx, base_x in enumerate((35, 39, 43)):
                st = (f + m_idx * 4) % 6
                mx = base_x + (1 if st in (2, 3) else 0)
                if st in (1, 2):
                    put(px, W, H, mx, 10, c_wht if st == 1 else c_mist_lt, vtiles)
                elif st == 3:
                    put(px, W, H, mx, 10, c_mist_mid, vtiles)
                    put(px, W, H, mx, 12, c_grn_hi, vtiles)
                elif st == 4:
                    put(px, W, H, mx, 12, c_lime, vtiles)
                    put(px, W, H, mx + 1, 13, c_grn_hi, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 4. modern_city__mc-in-r11-jp-tea-hearth (32x32, 12f) — 다실 화로(2×2)
# ==============================================================================
def anim_jp_tea_hearth(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Warm binchotan charcoal & steam tones harmonious with tatami/ash/kettle palette
    ember_ramp = [
        hex_rgba("#52261e"),
        hex_rgba("#7a3022"),
        hex_rgba("#a64226"),
        hex_rgba("#cf6430"),
        hex_rgba("#e69545"),
        hex_rgba("#f5cc78"),
    ]
    c_kettle_warm = hex_rgba("#523a38")
    c_kettle_rim = hex_rgba("#6e483c")
    c_steam_hi = hex_rgba("#edf0dc")
    c_steam_mid = hex_rgba("#d2d8ba")
    c_steam_lo = hex_rgba("#b6be96")
    c_matcha_hi = hex_rgba("#7ed088")

    # Ash pixels right around the lower edge of the chagama kettle where charcoal glows
    ember_ring = [
        (13, 19), (18, 19),
        (13, 20), (14, 20), (17, 20), (18, 20),
        (14, 21), (15, 21), (16, 21), (17, 21),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Binchotan charcoal glow under the iron tea kettle (y=19..21, x=13..18)
        # Smooth envelope sin(pi * f / N) so f=0 -> f=1..11 -> f=0 breathes seamlessly with zero pop!
        env = math.sin(math.pi * f / N)  # 0.26 at f=1,11 -> 1.00 at f=6
        for ex, ey in ember_ring:
            dist_c = abs(ex - 15.5)  # 0.5 at center (15,16), 1.5 at (14,17), 2.5 at (13,18)
            local_env = max(0.0, env - dist_c * 0.18)
            if local_env <= 0.08:
                continue
            w = 0.55 * math.sin(ex * 1.1 + ey * 0.9 - phase * 2.0) + 0.45
            u = local_env * (0.35 + 0.62 * w)
            if u > 0.14:
                put(px, W, H, ex, ey, ramp_pick(ember_ramp, u), vtiles)

        # Warm ember reflection on the lower iron belly of the kettle (y=18..19, x=14..17)
        if env > 0.45:
            put(px, W, H, 15, 19, c_kettle_rim if env > 0.78 else c_kettle_warm, vtiles)
            put(px, W, H, 16, 19, c_kettle_warm, vtiles)
            if env > 0.80:
                put(px, W, H, 14, 18, c_kettle_warm, vtiles)
                put(px, W, H, 17, 18, c_kettle_warm, vtiles)

        # 2) Delicate white tea steam curling upward from kettle lid/vent (x=14..17, y=4..11)
        for start_f, x_base in ((0, 15), (6, 16)):
            age = (f - start_f) % N
            if 1 <= age <= 9:
                sy = 11 - age  # rises from y=10 up to y=2..4
                if sy < 3:
                    continue
                sx = x_base + round(math.sin(age * 0.7 + start_f) * 1.0)
                if age <= 3:
                    put(px, W, H, sx, sy, c_steam_hi, vtiles)
                    if sy + 1 <= 10:
                        put(px, W, H, sx + (1 if x_base == 15 else -1), sy + 1, c_steam_mid, vtiles)
                elif age <= 6:
                    put(px, W, H, sx, sy, c_steam_mid, vtiles)
                    put(px, W, H, sx + 1, sy, c_steam_lo, vtiles)
                else:
                    put(px, W, H, sx, sy, c_steam_lo, vtiles)

        # 3) Subtle warm glint on whisked green matcha surface at (4, 23)
        if f in (4, 5):
            put(px, W, H, 4, 23, c_matcha_hi, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 5. modern_campus__mc-c-campus-fire-cabinet (16x32, 8f) — 옥내 소화전함(경광등+벨)
# ==============================================================================
def anim_campus_fire_cabinet(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size

    dome_ramp = [
        hex_rgba("#4c1428"),
        hex_rgba("#641a30"),
        hex_rgba("#8e2a30"),
        hex_rgba("#b84434"),
        hex_rgba("#d86a44"),
        hex_rgba("#ee9a6a"),
        hex_rgba("#f6cc7c"),
        hex_rgba("#fcfaf4"),
    ]
    c_wht = hex_rgba("#fcfaf4")
    c_crm_lt = hex_rgba("#f2eeea")
    c_crm_mid = hex_rgba("#cdd2d0")
    c_crm_dk = hex_rgba("#848a92")
    c_pch = hex_rgba("#ee9a6a")
    c_gold = hex_rgba("#f6cc7c")

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        ang = TAU * f / N

        # 1) 360-degree rotating strobe reflector inside top dome (x=6..9, y=2..4)
        bx = 7.3 - 1.35 * math.sin(ang)
        front = math.cos(ang)

        for y, r_gain in ((2, 0.85), (3, 1.0), (4, 0.72)):
            for x in range(6, 10):
                d = abs(x - bx)
                if front >= -0.1:
                    u = (0.32 + 0.68 * max(0.0, 1.0 - d / 1.9)) * r_gain * (0.75 + 0.25 * max(0.0, front))
                else:
                    # Rear half-turn: deeper ruby glow moving opposite direction
                    rbx = 7.5 + 1.1 * math.sin(ang)
                    rd = abs(x - rbx)
                    u = (0.14 + 0.44 * max(0.0, 1.0 - rd / 1.8)) * r_gain
                put(px, W, H, x, y, ramp_pick(dome_ramp, u), vtiles)

        # 2) Specular reflection on chrome beacon collar (x=6..9, y=5) & top shoulder rim (y=4..5)
        if f in (1, 2):
            # Aimed left: warm glint on left shoulder (x=2..5, y=5) & left collar
            put(px, W, H, 6, 5, c_wht if f == 2 else c_crm_lt, vtiles)
            put(px, W, H, 7, 5, c_crm_mid, vtiles)
            put(px, W, H, 4, 4, hex_rgba("#d86a44"), vtiles)
            put(px, W, H, 5, 4, c_pch, vtiles)
        elif f in (6, 7):
            # Aimed right: warm glint on right shoulder (x=10..13, y=4..5) & right collar
            put(px, W, H, 8, 5, c_crm_lt, vtiles)
            put(px, W, H, 9, 5, c_gold if f == 6 else c_crm_mid, vtiles)
            put(px, W, H, 10, 4, hex_rgba("#b84434"), vtiles)
            put(px, W, H, 11, 4, hex_rgba("#8e2a30"), vtiles)
            put(px, W, H, 10, 5, hex_rgba("#d86a44"), vtiles)
        elif f in (3, 4, 5):
            # Rear pass: dimmer neutral chrome collar
            put(px, W, H, 6, 5, c_crm_mid, vtiles)
            put(px, W, H, 7, 5, c_crm_dk, vtiles)

        # 3) Manual alarm transmitter LED / window glint at (5, 10..11)
        if f in (1, 2, 3):
            put(px, W, H, 5, 10, c_wht if f == 2 else c_gold, vtiles)
        elif f in (5, 6):
            put(px, W, H, 5, 11, c_pch, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 6. modern_campus__mc-c-campus-nurse-desk (32x16, 8f) — 보건실 간호사 책상(모니터+차트)
# ==============================================================================
def anim_campus_nurse_desk(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size

    c_wht = hex_rgba("#fcfaf4")
    c_pale = hex_rgba("#c4e0e4")
    c_sky = hex_rgba("#86b8c8")
    c_teal = hex_rgba("#5490a8")
    c_mint = hex_rgba("#a4dcc0")
    c_grn = hex_rgba("#68bc74")
    c_red = hex_rgba("#b84434")
    c_coral = hex_rgba("#d86a44")
    c_pink = hex_rgba("#e09aa8")
    c_yel = hex_rgba("#f8eca0")
    c_gld = hex_rgba("#ecd060")

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()

        # 1) Nurse desk medical monitor (x=4..9, y=1..3): scrolling ECG pulse wave + heartbeat icon
        # Base clean LCD background
        for x in range(4, 10):
            put(px, W, H, x, 1, c_wht if x == 4 else (c_pale if x == 5 else c_sky), vtiles)
            put(px, W, H, x, 2, c_pale if x == 4 else c_sky, vtiles)
            put(px, W, H, x, 3, c_sky if x == 4 else c_teal, vtiles)

        # Traveling ECG R-wave peak moving left->right across x=4..7 (period 8)
        peak_x = 4 + (f % 4)
        for x in range(4, 8):
            if x == peak_x:
                # High ECG spike at y=1..2
                put(px, W, H, x, 1, c_wht, vtiles)
                put(px, W, H, x, 2, c_mint, vtiles)
            elif x == peak_x - 1:
                # Trailing S-dip at y=3
                put(px, W, H, x, 3, c_mint, vtiles)
            else:
                # Baseline at y=2
                put(px, W, H, x, 2, c_mint if (x + f) % 2 == 0 else c_pale, vtiles)

        # Heartbeat indicator at (8, 2) pulses bright coral/pink right as ECG peak hits x=7 (f=3, 7)
        if f in (3, 7):
            put(px, W, H, 8, 2, c_coral, vtiles)
            put(px, W, H, 8, 1, c_pink, vtiles)
            put(px, W, H, 7, 2, c_wht, vtiles)
        elif f in (4, 1):
            put(px, W, H, 8, 2, c_red, vtiles)
            put(px, W, H, 9, 2, c_pale, vtiles)
        else:
            put(px, W, H, 8, 2, c_red, vtiles)

        # Monitor power LED on bottom-right bezel (9, 4)
        put(px, W, H, 9, 4, c_mint if f % 4 in (1, 2) else c_grn, vtiles)

        # 2) Subtle warm light glint on amber medicine vials on right side of desk (x=21, 25, y=1..2)
        if f in (2, 3):
            put(px, W, H, 21, 1, c_yel, vtiles)
        elif f in (5, 6):
            put(px, W, H, 25, 2, c_yel, vtiles)
            put(px, W, H, 25, 1, c_wht, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 7. modern_campus__mc-c-campus-scoreboard (48x48, 8f) — 운동장 전광판(야구·육상)
# ==============================================================================
def anim_campus_scoreboard(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_wht = hex_rgba("#fcfaf4")
    c_cream = hex_rgba("#faf3dc")
    c_yel = hex_rgba("#f8eca0")
    c_gld = hex_rgba("#ecd060")
    c_amb = hex_rgba("#d4ac38")
    c_org = hex_rgba("#e8a448")
    c_hand = hex_rgba("#181c4c")
    c_hand_dk = hex_rgba("#0e1030")
    c_dial_l = hex_rgba("#fcfaf4")
    c_dial_r = hex_rgba("#f2e8c4")

    c_b_hi = hex_rgba("#a0dca0")
    c_b_mid = hex_rgba("#68bc74")
    c_b_lo = hex_rgba("#3c9858")
    c_s_hi = hex_rgba("#f8eca0")
    c_s_mid = hex_rgba("#ecd060")
    c_o_hi = hex_rgba("#ee9a6a")
    c_o_mid = hex_rgba("#b84434")
    c_off = hex_rgba("#2f2e42")
    c_cell_bg = hex_rgba("#14121f")

    # 8 clockwise second-hand tip positions around clock center (23.5, 6.0) inside dial (x=22..25, y=4..7)
    sec_tips = [
        (25, 6),  # f=0 (matches orig horizontal hand)
        (25, 7),  # f=1
        (24, 7),  # f=2
        (23, 7),  # f=3
        (22, 6),  # f=4
        (22, 5),  # f=5
        (23, 4),  # f=6
        (25, 5),  # f=7
    ]

    digit_hex = {"#faf3dc", "#f8eca0", "#ecd060", "#d4ac38", "#e8a448"}
    digit_ramp = [c_amb, c_gld, c_yel, c_cream, c_wht]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Top stadium analog clock: restore clean dial on (22..25, 4..7), keep pivot & hour hand, sweep second hand
        for cy in range(4, 8):
            for cx in range(22, 26):
                put(px, W, H, cx, cy, c_dial_l if cx <= 23 else c_dial_r, vtiles)
        # Center pivot (23, 6) + short hour hand at (22, 5)
        put(px, W, H, 23, 6, c_hand_dk, vtiles)
        put(px, W, H, 22, 5, c_hand, vtiles)
        sx, sy = sec_tips[f % 8]
        put(px, W, H, sx, sy, hex_rgba("#262e6c"), vtiles)
        # Connect center to tip if 2px away
        if sx == 25:
            put(px, W, H, 24, 6, c_hand_dk, vtiles)

        # 2) Big LED score digits "03" (x=8..14, y=15..19) & "02" (x=32..38, y=15..19): smooth bulb refresh wave
        for y in range(15, 20):
            scan = math.sin(y * 0.9 - phase)
            for x in list(range(8, 15)) + list(range(32, 39)):
                hx = px_hex(opx[x, y])
                if hx in digit_hex:
                    base_u = {
                        "#d4ac38": 0.25,
                        "#e8a448": 0.35,
                        "#ecd060": 0.50,
                        "#f8eca0": 0.72,
                        "#faf3dc": 0.88,
                    }[hx]
                    u = base_u + 0.16 * scan
                    put(px, W, H, x, y, ramp_pick(digit_ramp, u), vtiles)

        # 3) Center BSO baseball count panel (x=22..26, y=15, 17, 19)
        # Ball row y=15: 2 balls lit + 3rd ball pulsing during pitch sequence
        put(px, W, H, 22, 15, c_wht if f in (1, 2) else c_b_hi, vtiles)
        put(px, W, H, 23, 15, c_b_hi if f in (2, 3) else c_b_mid, vtiles)
        put(px, W, H, 25, 15, c_b_hi if f in (4, 5, 6) else (c_b_lo if f in (3, 7) else c_off), vtiles)

        # Strike row y=17: 1 strike lit + 2nd strike indicator on f=5..7
        put(px, W, H, 22, 17, c_wht if f in (3, 4) else c_s_hi, vtiles)
        put(px, W, H, 23, 17, c_s_hi if f in (4, 5) else c_s_mid, vtiles)
        put(px, W, H, 25, 17, c_s_mid if f in (5, 6) else c_off, vtiles)

        # Out row y=19: warm glow breath
        put(px, W, H, 22, 19, c_yel if f == 6 else c_o_hi, vtiles)
        put(px, W, H, 23, 19, c_o_hi if f in (5, 6, 7) else c_o_mid, vtiles)

        # 4) Live current-inning LED cursor in Inning 8 top box (x=31..32, y=24..25) + R/H total shimmer
        if f in (2, 3, 4, 5):
            col_cur = c_yel if f in (3, 4) else c_amb
            put(px, W, H, 31, 25, col_cur, vtiles)
            put(px, W, H, 32, 25, c_amb if f in (3, 4) else c_off, vtiles)
        elif f in (1, 6):
            put(px, W, H, 31, 25, c_off, vtiles)

        # R column (x=36..37) subtle glint
        if f in (3, 4):
            put(px, W, H, 36, 24, c_wht, vtiles)
            put(px, W, H, 36, 27, c_wht, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 8. modern_campus__mc-c-campus-screen-proj (48x32, 8f) — 영사 스크린(차트 슬라이드)
# ==============================================================================
def anim_campus_screen_proj(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_wht = hex_rgba("#fcfaf4")
    c_ice = hex_rgba("#eef2f2")
    c_grid = hex_rgba("#dde2e8")
    c_cyan = hex_rgba("#c4e0e4")
    c_sky = hex_rgba("#86b8c8")
    c_lt_b = hex_rgba("#a0c0e0")
    c_mid_b = hex_rgba("#6c98cc")
    c_dk_b = hex_rgba("#4470b0")
    c_mint = hex_rgba("#6cbca0")
    c_mint_hi = hex_rgba("#a4dcc0")
    c_laser = hex_rgba("#d86a44")
    c_laser_halo = hex_rgba("#f4c8cc")

    # 4 vertical bars in right-side chart (x_cols, orig_top_y, color_pair)
    bars_spec = [
        ((25, 26), 18, c_cyan, c_sky),
        ((28, 29), 16, c_cyan, c_lt_b),
        ((31, 32), 14, c_lt_b, c_mid_b),
        ((34, 35, 36), 12, c_lt_b, c_mid_b),
    ]

    # Laser pointer path highlighting the rising trend across the 4 bars
    laser_pts = [
        None,
        (25, 17),
        (28, 15),
        (31, 13),
        (35, 12),
        (35, 13),
        (13, 17),  # points briefly at left diagram root node!
        None,
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Top-right projector status LED (40, 3) gentle green pulse
        put(px, W, H, 40, 3, c_mint_hi if f in (2, 3, 4) else c_mint, vtiles)

        # 2) Subtle projector LCD scanline band gliding down slide background (y=7..24, x=7..40)
        scan_y = 7 + ((f * 17) // N)
        for dy in (0, 1):
            sy = scan_y + dy
            if 7 <= sy <= 24:
                for sx in range(7, 41):
                    hx = px_hex(opx[sx, sy])
                    if hx == "#fcfaf4":
                        put(px, W, H, sx, sy, c_ice if dy == 0 else c_wht, vtiles)
                    elif hx == "#eef2f2":
                        put(px, W, H, sx, sy, c_wht if dy == 0 else c_ice, vtiles)

        # 3) Animated 4-column bar chart (x=25..36, y=12..20): smooth height wave + active bar highlight
        active_bar = (f - 1) % 4
        for b_idx, (x_cols, base_top, col_l, col_r) in enumerate(bars_spec):
            # Smooth ±1px height modulation that returns cleanly toward base_top on f=7
            delta = round(math.sin(phase - b_idx * 0.85))
            if f == 7:
                delta = 0
            new_top = max(12, min(19, base_top - delta))

            for y in range(12, 21):
                # Background color when above bar top (preserve gridlines at y=13, 16, 19)
                for ix, x in enumerate(x_cols):
                    if y < new_top:
                        bg = c_grid if y in (13, 16, 19) else (c_wht if x <= 32 else c_ice)
                        put(px, W, H, x, y, bg, vtiles)
                    else:
                        if b_idx == active_bar and f <= 6:
                            # Highlighted bar gleams deeper royal blue / mint crest
                            if y == new_top:
                                put(px, W, H, x, y, c_mint if ix == 0 else c_mid_b, vtiles)
                            else:
                                put(px, W, H, x, y, c_mid_b if ix == 0 else c_dk_b, vtiles)
                        else:
                            if y == new_top:
                                put(px, W, H, x, y, c_cyan if ix == 0 else col_l, vtiles)
                            else:
                                put(px, W, H, x, y, col_l if ix == 0 else col_r, vtiles)

        # 4) Left hierarchy diagram node pulse (y=17..22, x=9..19)
        if f in (5, 6):
            # Top node (x=11..16, y=17..18) & lower nodes gleam
            for x in range(12, 16):
                put(px, W, H, x, 17, c_mid_b if f == 6 else c_lt_b, vtiles)
        elif f in (2, 3):
            for x in (10, 11, 17, 18):
                put(px, W, H, x, 21, c_mid_b, vtiles)

        # 5) Crisp presenter red laser pointer dot
        lp = laser_pts[f]
        if lp is not None:
            lx, ly = lp
            put(px, W, H, lx, ly, c_laser, vtiles)
            if px_hex(opx[lx + 1, ly]) in ("#fcfaf4", "#eef2f2", "#dde2e8"):
                put(px, W, H, lx + 1, ly, c_laser_halo, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 9. modern_campus__mc-c-campus-toilet-stall (16x32, 8f) — 화장실 칸막이 문(사용 표시등)
# ==============================================================================
def anim_campus_toilet_stall(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_wht = hex_rgba("#fcfaf4")
    c_ice = hex_rgba("#eef2f2")
    c_silv = hex_rgba("#cdd2d0")
    c_gray = hex_rgba("#a8aeb0")
    c_dk_gray = hex_rgba("#646874")

    c_grn_hi = hex_rgba("#a4dcc0")
    c_grn = hex_rgba("#68bc74")
    c_grn_dim = hex_rgba("#3d6a5a")

    c_red_hi = hex_rgba("#ee9a6a")
    c_red = hex_rgba("#b84434")
    c_red_mid = hex_rgba("#d86a44")
    c_red_dim = hex_rgba("#5a546c")

    c_ceil_dk = hex_rgba("#3e5070")
    c_ceil_mid = hex_rgba("#546a88")

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()

        # Smart restroom occupancy cycle:
        # f=1..4: OCCUPIED (Red indicator bright + overhead sensor amber/red, green dim, latch right)
        # f=5..7: VACANT (Green indicator bright + overhead sensor mint, red dim, latch left -> transitions to f=0)
        if 1 <= f <= 4:
            # Occupied state: red LED at (11,15) glows warmly, green (10,15) off/dim
            put(px, W, H, 10, 15, c_grn_dim, vtiles)
            put(px, W, H, 11, 15, c_red_hi if f in (2, 3) else c_red_mid, vtiles)
            # Subtle red LED spill onto bezel at (11,14) & (12,15)
            put(px, W, H, 11, 14, hex_rgba("#f4c8cc") if f in (2, 3) else c_silv, vtiles)
            if f in (2, 3):
                put(px, W, H, 12, 15, c_red, vtiles)
            # Latch slider shifted 1px right on row 16 (x=9..12)
            put(px, W, H, 9, 16, c_dk_gray, vtiles)
            put(px, W, H, 10, 16, c_gray, vtiles)
            put(px, W, H, 11, 16, c_wht, vtiles)
            put(px, W, H, 12, 16, c_silv, vtiles)
            # Overhead stall sensor LEDs at (6, 4) & (10, 4) glow warm red/coral
            col_sens = c_red_mid if f in (2, 3) else c_red
            put(px, W, H, 6, 4, col_sens, vtiles)
            put(px, W, H, 10, 4, col_sens, vtiles)
        else:
            # f in (5, 6, 7): Vacant state — bright mint/green LED at (10,15), red dimmed (f=7 transitions toward f=0)
            put(px, W, H, 10, 15, c_grn_hi if f in (5, 6) else c_grn, vtiles)
            put(px, W, H, 11, 15, c_red_dim if f in (5, 6) else c_red, vtiles)
            put(px, W, H, 10, 14, c_wht if f == 6 else c_silv, vtiles)
            if f == 6:
                put(px, W, H, 9, 15, c_grn, vtiles)
            # Overhead stall sensor LEDs at (6, 4) & (10, 4) glow vacant mint/green
            col_sens = c_grn_hi if f == 6 else (c_grn if f == 5 else c_ceil_mid)
            put(px, W, H, 6, 4, col_sens, vtiles)
            put(px, W, H, 10, 4, col_sens, vtiles)

        # Smooth brushed-metal light sheen gliding across top aluminum rail (x=2..13, y=1..2)
        sheen_x = 2 + ((f * 11) // N)
        for dx in (0, 1):
            sx = sheen_x + dx
            if 2 <= sx <= 13:
                put(px, W, H, sx, 1, c_wht, vtiles)
                if px_hex(opx[sx, 2]) in ("#cdd2d0", "#a8aeb0"):
                    put(px, W, H, sx, 2, c_ice if dx == 0 else c_silv, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 10. modern_campus__mc-c-campus-vending-low (32x32, 8f) — 교내 음료 자판기(와이드)
# ==============================================================================
def anim_campus_vending_low(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_wht = hex_rgba("#fcfaf4")
    c_cyan = hex_rgba("#c4e0e4")
    c_sky = hex_rgba("#86b8c8")
    c_mint = hex_rgba("#a4dcc0")
    c_lime = hex_rgba("#a0dca0")
    c_grn = hex_rgba("#68bc74")
    c_teal = hex_rgba("#6cbca0")
    c_yel = hex_rgba("#f8eca0")
    c_gld = hex_rgba("#ecd060")
    c_amb = hex_rgba("#e8a448")
    c_org = hex_rgba("#d86a44")
    c_scr_bg = hex_rgba("#1a1226")

    btn_xs = [5, 8, 11, 14, 17, 20]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Attract-mode LED chase across upper (y=13) & lower (y=18) 6 drink selection buttons
        for idx, bx in enumerate(btn_xs):
            # Upper row chase left -> right
            d_up = (idx - f) % 6
            if d_up == 0:
                put(px, W, H, bx, 13, c_wht, vtiles)
            elif d_up == 1:
                put(px, W, H, bx, 13, c_lime, vtiles)
            elif bx == 14:
                # Keep warm hot-drink indicator glowing orange/gold
                put(px, W, H, bx, 13, c_yel if f % 4 in (1, 2) else c_org, vtiles)
            else:
                put(px, W, H, bx, 13, c_cyan, vtiles)

            # Lower row chase right -> left
            d_dn = (idx + f) % 6
            if d_dn == 0:
                put(px, W, H, bx, 18, c_wht, vtiles)
            elif d_dn == 1:
                put(px, W, H, bx, 18, c_mint, vtiles)
            elif bx == 14:
                put(px, W, H, bx, 18, c_amb if f % 2 == 0 else c_org, vtiles)
            else:
                put(px, W, H, bx, 18, c_cyan, vtiles)

        # 2) Right-side digital OLED display (x=25..27, y=10): scrolling mint/cyan readout
        oled_pats = [
            (c_lime, c_lime, c_cyan),
            (c_cyan, c_wht, c_lime),
            (c_scr_bg, c_cyan, c_wht),
            (c_lime, c_scr_bg, c_cyan),
            (c_wht, c_lime, c_scr_bg),
            (c_lime, c_wht, c_lime),
            (c_cyan, c_lime, c_wht),
            (c_lime, c_cyan, c_cyan),
        ]
        p0, p1, p2 = oled_pats[f % 8]
        put(px, W, H, 25, 10, p0, vtiles)
        put(px, W, H, 26, 10, p1, vtiles)
        put(px, W, H, 27, 10, p2, vtiles)

        # 3) Bill/card slot amber LED guide (x=25..27, y=13) + contactless tap LED (27, 17)
        for ix, x in enumerate((25, 26, 27)):
            w = math.sin(phase - ix * 0.9)
            put(px, W, H, x, 13, c_yel if w > 0.35 else (c_gld if w > -0.35 else c_amb), vtiles)
        put(px, W, H, 27, 17, c_yel if f in (2, 3, 6) else c_amb, vtiles)

        # 4) Bottom-right eco/ready LED (x=25..26, y=25) & pickup port interior light bar (x=7..14, y=25)
        put(px, W, H, 25, 25, c_wht if f == 4 else (c_mint if f in (3, 5) else c_teal), vtiles)
        put(px, W, H, 26, 25, c_lime if f in (3, 4, 5) else c_grn, vtiles)

        # Cool showcase LED shimmer along middle shelf (x=4..21, y=14)
        shelf_x = 4 + ((f * 18) // N)
        for dx in range(3):
            if 4 <= shelf_x + dx <= 21:
                put(px, W, H, shelf_x + dx, 14, c_wht if dx == 1 else hex_rgba("#eef2f2"), vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 11. modern_campus__mc-in-mc-ogv2-broadcast-onair-wall (32x32, 8f) — 방송실 방음 조망창 & 방송중 표시등
# ==============================================================================
def anim_broadcast_onair_wall(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_wht = hex_rgba("#fcfaf4")
    c_yel = hex_rgba("#f8eca0")
    c_gld = hex_rgba("#ecd060")
    c_org = hex_rgba("#d86a44")
    c_red = hex_rgba("#b84434")
    c_dk_red = hex_rgba("#8e2a30")

    c_grn = hex_rgba("#68bc74")
    c_mint = hex_rgba("#a4dcc0")
    c_cyan = hex_rgba("#86b8c8")
    c_teal = hex_rgba("#5490a8")
    c_con_bg = hex_rgba("#201e30")

    # 3 tally lamps under "방송중" at x_centers 8, 16, 23 (3x3 boxes on y=8..10)
    lamps = [(7, 8), (15, 8), (22, 8)]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Smooth traveling neon glow across "방송중" ON-AIR lightbox (y=2..7, x=5..25) — zero block blink!
        glow_x = 5.0 + (f * 21.0) / N  # sweeps left -> right across "방 -> 송 -> 중"
        for y in range(2, 8):
            for x in range(5, 26):
                hx = px_hex(opx[x, y])
                d = abs(x - glow_x)
                if hx == "#fcfaf4":
                    if d > 6.5 and (x + y + f) % 3 == 0:
                        put(px, W, H, x, y, c_yel, vtiles)
                    else:
                        put(px, W, H, x, y, c_wht, vtiles)
                elif hx == "#d86a44":
                    put(px, W, H, x, y, c_yel if d < 2.8 else c_org, vtiles)
                elif hx == "#b84434":
                    put(px, W, H, x, y, c_org if d < 2.6 else c_red, vtiles)
                elif hx == "#8e2a30":
                    put(px, W, H, x, y, c_red if d < 3.0 else c_dk_red, vtiles)

        # 2) Three studio tally lamps (y=8..10): traveling cue highlight synchronized with glow_x
        for l_idx, (lx0, ly0) in enumerate(lamps):
            lamp_cx = lx0 + 1
            is_hot = abs(lamp_cx - glow_x) < 3.6
            ring_col = c_wht if is_hot else c_yel
            core_col = c_org if is_hot else c_red
            for dy in range(3):
                for dx in range(3):
                    if dx == 1 and dy == 1:
                        put(px, W, H, lx0 + dx, ly0 + dy, core_col, vtiles)
                    else:
                        put(px, W, H, lx0 + dx, ly0 + dy, ring_col, vtiles)

        # 3) Audio mixing console VU meters inside soundproof studio window (x=15, 17, 19, 21; y=22..24)
        # Restore clean console strip on x=15,17,19,21 y=22..23 first (preserving glass glint at (20,22))
        vu_specs = [
            (15, c_grn, c_mint, 0.0),
            (17, c_yel, c_wht, 1.3),
            (19, c_org, c_yel, 2.5),
            (21, c_teal, c_cyan, 3.8),
        ]
        for vx, col_lo, col_hi, ph_off in vu_specs:
            lvl = math.sin(phase * 2.0 + ph_off)
            put(px, W, H, vx, 23, col_lo if lvl > -0.65 else c_con_bg, vtiles)
            if lvl > 0.25:
                put(px, W, H, vx, 22, col_hi if lvl > 0.65 else col_lo, vtiles)
            else:
                put(px, W, H, vx, 22, c_con_bg, vtiles)

        # Studio booth ceiling monitor lamp (x=13..16, y=16) subtle warm shimmer
        if f in (2, 3, 4):
            put(px, W, H, 14, 16, c_yel, vtiles)
            put(px, W, H, 15, 16, c_yel, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 12. modern_campus__mc-in-mc-ogv2-campus-goods-display (48x48, 8f) — 대학 기념품샵 과잠바·마스코트 진열장
# ==============================================================================
def anim_campus_goods_display(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_wht = hex_rgba("#fcfaf4")
    c_cream = hex_rgba("#faf3dc")
    c_yel = hex_rgba("#f8eca0")
    c_gld = hex_rgba("#ecd060")
    c_amb = hex_rgba("#e8a448")
    c_tan = hex_rgba("#e6c898")
    c_wood_lt = hex_rgba("#d2ac78")
    c_ice = hex_rgba("#eef2f2")
    c_sky = hex_rgba("#6c98cc")

    # Perimeter loop around top illuminated crest lightbox (x=20..27, y=2..5)
    crest_ring = (
        [(x, 2) for x in range(20, 28)]
        + [(27, 3), (27, 4)]
        + [(x, 5) for x in range(27, 19, -1)]
        + [(20, 4), (20, 3)]
    )

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Top university crest lightbox (x=20..27, y=2..5): twin golden marquee glints + crest glow
        n_ring = len(crest_ring)
        for idx, (rx, ry) in enumerate(crest_ring):
            # Two opposite glints orbiting smoothly every 8 frames
            d1 = min((idx - (f * n_ring) // N) % n_ring, ((f * n_ring) // N - idx) % n_ring)
            d2 = min((idx - ((f * n_ring) // N + n_ring // 2)) % n_ring, (((f * n_ring) // N + n_ring // 2) - idx) % n_ring)
            d = min(d1, d2)
            if d == 0:
                put(px, W, H, rx, ry, c_wht, vtiles)
            elif d == 1:
                put(px, W, H, rx, ry, c_yel, vtiles)
            else:
                put(px, W, H, rx, ry, c_gld, vtiles)

        # Inner crest emblem shimmer (x=23..24, y=3 & x=22..25, y=4)
        if f in (2, 3, 6):
            put(px, W, H, 23, 3, c_wht, vtiles)
            put(px, W, H, 24, 3, c_wht, vtiles)
        elif f in (4, 5):
            put(px, W, H, 23, 4, c_yel, vtiles)
            put(px, W, H, 24, 4, c_yel, vtiles)

        # 2) Left & Right showcase halogen spotlights (x=9..12 & x=35..38, y=7..8)
        w_left = math.sin(phase)
        w_right = math.sin(phase + math.pi * 0.75)
        for x in range(9, 13):
            put(px, W, H, x, 7, c_wht if w_left > 0.35 else (c_yel if w_left > -0.35 else c_gld), vtiles)
        if w_left > 0.25:
            put(px, W, H, 12, 8, c_yel, vtiles)
            put(px, W, H, 13, 8, c_wht if w_left > 0.65 else c_cream, vtiles)
            put(px, W, H, 14, 8, c_yel, vtiles)

        for x in range(35, 39):
            put(px, W, H, x, 7, c_wht if w_right > 0.35 else (c_yel if w_right > -0.35 else c_gld), vtiles)
        if w_right > 0.25:
            put(px, W, H, 33, 8, c_yel, vtiles)
            put(px, W, H, 34, 8, c_wht if w_right > 0.65 else c_cream, vtiles)
            put(px, W, H, 35, 8, c_yel, vtiles)

        # 3) Foil chest patches & buttons on varsity jackets + merchandise gold pins
        # Left navy jacket gold patch (x=15..16, y=13..14)
        if f in (1, 2, 3):
            put(px, W, H, 15 + (f % 2), 13, c_wht, vtiles)
            put(px, W, H, 16, 14, c_wht if f == 2 else c_yel, vtiles)
        # Right crimson jacket gold patch (x=36..37, y=13..14)
        if f in (4, 5, 6):
            put(px, W, H, 36 + (f % 2), 13, c_wht, vtiles)
            put(px, W, H, 37, 14, c_wht if f == 5 else c_yel, vtiles)

        # Middle shelf acrylic mascot stand reflection (x=14..20, y=27..30) & enamel pins ((25,28), (40,28))
        if f in (2, 3):
            put(px, W, H, 15, 27, c_wht, vtiles)
            put(px, W, H, 16, 28, c_ice, vtiles)
            put(px, W, H, 25, 28, c_wht, vtiles)
        elif f in (5, 6):
            put(px, W, H, 19, 29, c_ice, vtiles)
            put(px, W, H, 40, 28, c_wht, vtiles)
            put(px, W, H, 10, 29, c_wht, vtiles)  # bear plush badge glint

        frames.append(im)
    return frames


# ==============================================================================
# 13. modern_campus__mc-in-mc-ogv2-campus-server-rack (32x48, 8f) — 전산실 유리도어 서버·연산랙 캐비닛
# ==============================================================================
def anim_campus_server_rack(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_wht = hex_rgba("#fcfaf4")
    c_mint_hi = hex_rgba("#a4dcc0")
    c_lime = hex_rgba("#a0dca0")
    c_grn = hex_rgba("#68bc74")
    c_grn_dk = hex_rgba("#3c9858")
    c_teal_hi = hex_rgba("#6cbca0")
    c_teal = hex_rgba("#3c9888")
    c_yel = hex_rgba("#f8eca0")
    c_gld = hex_rgba("#ecd060")
    c_amb = hex_rgba("#e8a448")
    c_sky = hex_rgba("#6c98cc")
    c_glass = hex_rgba("#86b8c8")
    c_blue_dk = hex_rgba("#2c4c90")
    c_dark = hex_rgba("#201e30")

    gpu_cols = [18, 20, 22, 24, 26]
    gpu_rows = [13, 17, 19, 27, 30, 33]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Top cable busbar data packets: left cyan bus (x=4..12, y=2) & right amber bus (x=16..26, y=2)
        pkt_l = 4 + ((f * 9) // N)
        for x in range(4, 13):
            d = abs(x - pkt_l)
            put(px, W, H, x, 2, c_wht if d == 0 else (c_mint_hi if d == 1 else c_teal_hi), vtiles)

        pkt_r = 26 - ((f * 11) // N)
        for x in range(16, 27):
            d = abs(x - pkt_r)
            put(px, W, H, x, 2, c_yel if d == 0 else (c_gld if d == 1 else c_amb), vtiles)

        # 2) Right GPU Compute Rack 5x6 LED matrix (x in {18,20,22,24,26}, y in {13,17,19,27,30,33})
        for r_idx, gy in enumerate(gpu_rows):
            for c_idx, gx in enumerate(gpu_cols):
                # Traveling diagonal tensor-compute wave across GPU nodes
                pat = (c_idx + r_idx * 2 + f) % 8
                if gy == 13:
                    # Top GPU power rail LEDs (amber/yellow/mint mix)
                    cols = [c_yel, c_mint_hi, c_lime, c_amb, c_teal_hi, c_gld, c_mint_hi, c_yel]
                    put(px, W, H, gx, gy, cols[pat], vtiles)
                elif gy == 19:
                    # Storage controller row (teal + amber alert activity)
                    cols = [c_teal_hi, c_mint_hi, c_amb, c_teal, c_teal_hi, c_yel, c_teal, c_teal_hi]
                    put(px, W, H, gx, gy, cols[pat], vtiles)
                else:
                    # Compute blade rows: crisp green/mint/yellow activity pulses
                    cols = [c_yel, c_mint_hi, c_lime, c_grn, c_dark, c_teal_hi, c_yel, c_mint_hi]
                    put(px, W, H, gx, gy, cols[pat], vtiles)

        # 3) Left Server Rack horizontal blade utilization bars & switch LEDs
        # Switch port LEDs on row 12 (x=4, 6, 7, 9, 11)
        sw_cols = [c_lime, c_mint_hi, c_grn, c_yel, c_teal_hi, c_dark, c_wht, c_grn]
        for idx, sx in enumerate((4, 6, 7, 9, 11)):
            put(px, W, H, sx, 12, sw_cols[(idx * 3 + f) % 8], vtiles)

        # Three blade server horizontal load meters (y=16,18; y=22,24; y=28,30, x=5..11)
        blade_rows = [
            (16, 8, c_teal, c_mint_hi, 0.0),
            (18, 7, c_teal, c_teal_hi, 1.2),
            (22, 9, c_grn_dk, c_lime, 2.1),
            (24, 7, c_grn_dk, c_grn, 3.3),
            (28, 8, c_teal, c_mint_hi, 4.2),
            (30, 7, c_teal, c_teal_hi, 5.4),
        ]
        for by, base_len, col_bar, col_tip, ph_off in blade_rows:
            cur_len = max(4, min(7, (base_len - 3) + round(math.sin(phase + ph_off) * 1.5)))
            for idx, bx in enumerate(range(5, 12)):
                # Preserve diagonal tempered-glass specular pixel if originally #86b8c8
                if px_hex(opx[bx, by]) == "#86b8c8":
                    put(px, W, H, bx, by, c_wht if f in (2, 6) else c_glass, vtiles)
                    continue
                if idx < cur_len - 1:
                    put(px, W, H, bx, by, col_bar, vtiles)
                elif idx == cur_len - 1:
                    put(px, W, H, bx, by, col_tip, vtiles)
                elif bx == 11 and by in (16, 22, 28):
                    # Right-end status LED on each blade
                    put(px, W, H, bx, by, c_yel if (by + f) % 3 == 0 else c_amb, vtiles)
                else:
                    put(px, W, H, bx, by, c_dark, vtiles)

        # 4) Left rack blue LCD network telemetry graph (x=5..9, y=33..34)
        for ix, tx in enumerate(range(5, 10)):
            hi_top = ((ix + f) % 3 == 0)
            put(px, W, H, tx, 33, c_mint_hi if hi_top else c_blue_dk, vtiles)
            put(px, W, H, tx, 34, c_blue_dk if hi_top else c_teal_hi, vtiles)

        # 5) Top & bottom UPS power indicators (y=10 & y=39)
        put(px, W, H, 12, 10, c_wht if f % 2 == 1 else c_lime, vtiles)
        put(px, W, H, 26, 10, c_wht if f % 2 == 0 else c_mint_hi, vtiles)
        put(px, W, H, 11, 39, c_yel if f in (3, 4) else c_gld, vtiles)
        put(px, W, H, 25, 39, c_yel if f in (6, 7) else c_amb, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 14. modern_campus__mc-in-mc-ogv2-cert-kiosk-duo (32x32, 8f) — 무인 재학·성적증명서 발급기 2연속
# ==============================================================================
def anim_cert_kiosk_duo(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size

    c_wht = hex_rgba("#fcfaf4")
    c_paper = hex_rgba("#faf3dc")
    c_text = hex_rgba("#848a92")
    c_line = hex_rgba("#c4cad6")
    c_cyan = hex_rgba("#c4e0e4")
    c_blue = hex_rgba("#6c98cc")
    c_indigo = hex_rgba("#5a68a8")
    c_navy = hex_rgba("#3a468c")
    c_mint = hex_rgba("#a4dcc0")
    c_teal = hex_rgba("#6cbca0")
    c_grn = hex_rgba("#68bc74")
    c_amb = hex_rgba("#e8a448")
    c_yel = hex_rgba("#f8eca0")
    c_gld = hex_rgba("#ecd060")
    c_seal = hex_rgba("#d86a44")
    c_tray = hex_rgba("#2f2e42")

    # Left kiosk 4 touchscreen menu quadrants: (x_range, y_range, base_col)
    quads = [
        ((5, 6, 7), (10, 11), c_blue),
        ((9, 10, 11), (10, 11), c_teal),
        ((9, 10, 11), (12, 13), c_indigo),
        ((5, 6, 7), (12, 13), c_amb),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()

        # 1) Top header status lamps (y=5) & university crest center glint (y=5, x=8 & x=23)
        put(px, W, H, 4, 5, c_wht if f in (1, 2) else c_mint, vtiles)
        put(px, W, H, 12, 5, c_wht if f in (1, 2) else c_mint, vtiles)
        put(px, W, H, 19, 5, c_mint if f in (4, 5, 6) else c_grn, vtiles)
        put(px, W, H, 27, 5, c_mint if f in (4, 5, 6) else c_grn, vtiles)
        if f in (2, 6):
            put(px, W, H, 8 if f == 2 else 23, 5, c_yel, vtiles)

        # 2) Left Kiosk Touchscreen (x=5..11, y=10..13): active menu selection cycling through the 4 tiles
        sel_q = (f // 2) % 4
        for q_idx, (qxs, qys, qcol) in enumerate(quads):
            is_sel = (q_idx == sel_q)
            for qy in qys:
                for qx in qxs:
                    if is_sel:
                        if qx == qxs[0] and qy == qys[0]:
                            put(px, W, H, qx, qy, c_wht, vtiles)
                        else:
                            put(px, W, H, qx, qy, c_yel if qcol == c_amb else (c_mint if qcol == c_teal else c_cyan), vtiles)
                    else:
                        put(px, W, H, qx, qy, qcol, vtiles)

        # Left NFC card pad (x=8..9, y=16..17) pulse
        if f in (3, 4):
            put(px, W, H, 8, 16, c_wht, vtiles)
            put(px, W, H, 9, 16, c_grn, vtiles)

        # 3) Right Kiosk Touchscreen (x=20..26, y=10..13): certificate verification scan + green progress bar
        scan_row = 10 + ((f - 1) % 3)
        for ry in (10, 11, 12):
            for rx in range(21, 25):
                if (rx, ry) == (24, 12):
                    put(px, W, H, rx, ry, c_yel if f == 4 else c_seal, vtiles)
                elif ry == scan_row and f <= 5:
                    put(px, W, H, rx, ry, c_cyan, vtiles)
                elif ry == 11 and rx in (21, 22, 23):
                    put(px, W, H, rx, ry, c_text, vtiles)
                else:
                    put(px, W, H, rx, ry, c_paper, vtiles)

        # Progress bar on y=13, x=21..25 filling left -> right
        prog = 1 + ((f * 5) // N)
        for idx, rx in enumerate(range(21, 26)):
            if idx < prog:
                put(px, W, H, rx, 13, c_mint if idx == prog - 1 else c_grn, vtiles)
            else:
                put(px, W, H, rx, 13, c_paper, vtiles)

        # 4) Right Kiosk document output bay (x=20..26, y=20..23): printed certificate slides 1px forward on f=3..6
        if 3 <= f <= 6:
            # Top navy rollers visible at y=20..21 while white sheet + red stamp shifts down 1px to y=21..23
            for rx in range(21, 26):
                put(px, W, H, rx, 20, c_navy, vtiles)
                put(px, W, H, rx, 21, c_wht, vtiles)
                put(px, W, H, rx, 22, c_line if rx in (21, 22, 23) else c_wht, vtiles)
                put(px, W, H, rx, 23, c_seal if rx == 25 else (c_yel if rx == 21 else c_wht), vtiles)
            # Tray yellow guide bar (y=26, x=19..27) lights up warm bright yellow while dispensing
            for rx in range(20, 27):
                put(px, W, H, rx, 26, c_yel if f in (4, 5) else c_gld, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 15. modern_campus__mc-in-mc-ogv2-coding-desk-row (48x32, 8f) — 컴퓨터실 와이드 모니터 코딩 책상열
# ==============================================================================
def anim_coding_desk_row(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size

    c_wht = hex_rgba("#fcfaf4")
    c_code_w = hex_rgba("#dde2e8")
    c_bg = hex_rgba("#0e1030")
    c_bg_dk = hex_rgba("#201e30")
    c_pink = hex_rgba("#e09aa8")
    c_mint = hex_rgba("#6cbca0")
    c_pale_m = hex_rgba("#a4dcc0")
    c_lime = hex_rgba("#a0dca0")
    c_grn = hex_rgba("#68bc74")
    c_blue = hex_rgba("#6c98cc")
    c_gld = hex_rgba("#ecd060")
    c_yel = hex_rgba("#f8eca0")
    c_amb = hex_rgba("#e8a448")

    # Terminal typing sequence on Center Monitor row y=6 (x=21..28)
    term_tokens = [c_grn, c_grn, c_bg, c_mint, c_mint, c_yel, c_code_w]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Left Monitor (x=6..13, y=3..7): active debugger/execution line highlight + typing cursor on y=7
        dbg_y = 3 + ((f - 1) % 5)
        if f <= 6:
            # Tiny execution gutter marker at x=5 (inside dark screen margin)
            put(px, W, H, 5, dbg_y, c_yel if f % 2 == 1 else c_amb, vtiles)
        # Typing cursor advancing on row 7 (x=10..12)
        cur_len = f % 4
        for dx in range(3):
            tx = 10 + dx
            if dx < cur_len:
                put(px, W, H, tx, 7, c_pale_m, vtiles)
            elif dx == cur_len and f % 2 == 1:
                put(px, W, H, tx, 7, c_wht, vtiles)
            else:
                put(px, W, H, tx, 7, c_bg, vtiles)

        # 2) Center Monitor (x=21..28, y=3..7): live terminal line typing across row y=6!
        typed = f if f <= 6 else 0  # f=7 clears line with blinking prompt before returning to f=0
        for idx in range(7):
            tx = 21 + idx
            if idx < typed:
                put(px, W, H, tx, 6, term_tokens[idx], vtiles)
            elif idx == typed and f <= 7:
                put(px, W, H, tx, 6, c_wht if f != 7 else c_mint, vtiles)
            else:
                put(px, W, H, tx, 6, c_bg_dk, vtiles)

        # 3) Right Monitor (x=36..44, y=3..7): animated 3-bar CPU/GPU profiler on x=42, 43, 44!
        # Bar heights (in rows from bottom y=7 upward, max 5 rows y=3..7)
        h_mint = max(2, min(5, 3 + round(math.sin(phase) * 1.4)))
        h_amb = max(2, min(5, 4 + round(math.cos(phase) * 1.2)))
        h_grn = max(1, min(4, 2 + round(math.sin(phase + 2.1) * 1.4)))
        for y in range(3, 8):
            dist_bot = 7 - y
            put(px, W, H, 42, y, (c_pale_m if dist_bot == h_mint - 1 else c_mint) if dist_bot < h_mint else c_bg, vtiles)
            put(px, W, H, 43, y, (c_yel if dist_bot == h_amb - 1 else c_amb) if dist_bot < h_amb else c_bg, vtiles)
            put(px, W, H, 44, y, (c_lime if dist_bot == h_grn - 1 else c_grn) if dist_bot < h_grn else c_bg, vtiles)

        # Code token shimmer on right monitor left pane (x=39, y=4)
        if f in (2, 3, 6):
            put(px, W, H, 40, 3, c_wht, vtiles)

        # 4) Monitor bezel power LEDs ((14,9), (29,9), (44,9)) & Under-desk PC tower HDD LEDs ((16,20), (31,20))
        put(px, W, H, 16, 20, c_wht if f in (1, 4) else (c_grn if f % 2 == 0 else c_mint), vtiles)
        put(px, W, H, 31, 20, c_wht if f in (3, 6) else (c_grn if f % 2 == 1 else c_mint), vtiles)
        if f in (2, 5):
            put(px, W, H, 12, 14, c_pale_m, vtiles)
            put(px, W, H, 42, 14, c_pale_m, vtiles)
        elif f in (4, 7):
            put(px, W, H, 27, 14, c_pale_m, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 16. modern_campus__mc-in-mc-ogv2-student-kiosk-bar (48x32, 8f) — 무인 식권발매기 & 커피 픽업바
# ==============================================================================
def anim_student_kiosk_bar(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_wht = hex_rgba("#fcfaf4")
    c_steam1 = hex_rgba("#eef2f2")
    c_steam2 = hex_rgba("#dde2e8")
    c_yel = hex_rgba("#f6cc7c")
    c_gld = hex_rgba("#ecd060")
    c_amb = hex_rgba("#e8a448")
    c_org = hex_rgba("#d86a44")
    c_mint = hex_rgba("#a4dcc0")
    c_lime = hex_rgba("#a0dca0")
    c_grn = hex_rgba("#68bc74")
    c_blue = hex_rgba("#6c98cc")
    c_cyan = hex_rgba("#c4e0e4")
    c_esp_dk = hex_rgba("#a4662c")
    c_esp_lt = hex_rgba("#d2ac78")
    c_crema = hex_rgba("#faf3dc")

    # Menu card top-left highlights on kiosk screen: (x0, y0)
    menu_cards = [(5, 7), (9, 7), (9, 10), (5, 10), (5, 13), (9, 13)]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()

        # 1) Left Meal-Ticket Kiosk Touchscreen (x=5..11, y=7..16)
        if f <= 6:
            cx0, cy0 = menu_cards[f - 1]
            # Bright selection outline/highlight on active menu card
            put(px, W, H, cx0, cy0, c_wht, vtiles)
            put(px, W, H, cx0 + 1, cy0, c_wht, vtiles)
            put(px, W, H, cx0 + 2, cy0, c_yel, vtiles)
        else:
            # f == 7: Checkout green button (x=9..11, y=16) flashes confirm!
            for bx in (9, 10, 11):
                put(px, W, H, bx, 16, c_mint if bx == 10 else c_lime, vtiles)

        # NFC yellow card reader pad (x=9..11, y=18..19) & mint sensor LED (10, 20)
        put(px, W, H, 10, 20, c_wht if f in (3, 7) else (c_grn if f % 2 == 0 else c_mint), vtiles)
        if f in (6, 7):
            for bx in (9, 10, 11):
                put(px, W, H, bx, 19, c_wht if bx == 10 else c_yel, vtiles)

        # Receipt ticket printing 1px downward in slot (x=5..6, y=20..22) on f=5..7
        if f in (5, 6, 7):
            put(px, W, H, 5, 22, c_wht, vtiles)
            put(px, W, H, 6, 22, c_wht, vtiles)
            put(px, W, H, 6, 21, c_blue, vtiles)

        # 2) Center Espresso Machine: dual grouphead espresso extraction (x=20 & x=26, y=11..12) + LEDs
        put(px, W, H, 20, 7, c_wht if f % 2 == 1 else c_lime, vtiles)
        put(px, W, H, 24, 7, c_yel if f in (2, 3, 4) else c_org, vtiles)

        if 1 <= f <= 6:
            # Rich espresso streams pouring from portafilter spouts (20,10) & (26,10) into cups
            for ex, ph_s in ((20, 0), (26, 1)):
                c_top = c_esp_lt if (f + ph_s) % 2 == 0 else c_esp_dk
                c_bot = c_crema if f >= 4 else c_esp_lt
                put(px, W, H, ex, 11, c_top, vtiles)
                put(px, W, H, ex, 12, c_bot, vtiles)

        # 3) Delicate warm steam wisps rising from top warming cups (x=20, 23, 26; y=1..2)
        for cup_idx, cup_x in enumerate((20, 23, 26)):
            st = (f + cup_idx * 3) % 8
            if st in (1, 2, 3):
                sy = 2 if st == 1 else 1
                sx = cup_x + (1 if st == 3 else 0)
                if opx[sx, sy][3] == 0:
                    put(px, W, H, sx, sy, c_wht if st == 1 else (c_steam1 if st == 2 else c_steam2), vtiles)

        # 4) Right iced-drink pickup bar condensation sparkle (x=37..42, y=9)
        glint_x = 37 + (f % 6)
        put(px, W, H, glint_x, 9, c_wht, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 17. modern_campus__mc-in-mc-screen-proj (48x32, 8f) — 교실 영사막(말아 내린 흰 막)
# ==============================================================================
def anim_classroom_screen_proj(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size

    # Harmonious cool-lavender/blue projector light ramp matching #f6f1fc / #e6e2f0 / #cac7d6
    c_bright = hex_rgba("#f6f1fc")
    c_base = hex_rgba("#e6e2f0")
    c_scan = hex_rgba("#eceaf8")
    c_tint1 = hex_rgba("#dce0f4")  # subtle fade step 1 (closest to #e6e2f0)
    c_tint2 = hex_rgba("#cad4f2")  # fade step 2
    c_proj_lt = hex_rgba("#b4c6f0")  # crisp projected diagram light blue
    c_proj_dk = hex_rgba("#8da8e8")  # crisp projected diagram accent blue
    c_proj_mint = hex_rgba("#9ad6d8")  # projected cyan-mint curve highlight

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Gentle projector lamp illumination seam breathing around x=19..20 (y=6..23) + horizontal scan band
        seam_x = 19 + round(math.sin(phase) * 1.5)
        scan_y = 6 + ((f * 18) // N)
        for y in range(6, 24):
            is_scan = (y == scan_y or y == scan_y + 1)
            for x in range(5, 43):
                if x <= seam_x:
                    put(px, W, H, x, y, c_bright, vtiles)
                else:
                    put(px, W, H, x, y, c_scan if is_scan else c_base, vtiles)

        # 2) Smoothly fading & animating projected lecture slide (f=1 fade-in -> f=2..5 live waveform & bullet bars -> f=6..7 fade-out to f=0!)
        if f in (1, 7):
            # Subtle transition frame: gentle slide header & axis ghost in c_tint1 / c_tint2 (zero harsh pop from/to f=0!)
            c_hdr = c_tint2 if f == 1 else c_tint1
            for x in range(9, 25):
                put(px, W, H, x, 9, c_hdr, vtiles)
            for x in range(9, 39):
                put(px, W, H, x, 11, c_tint1, vtiles)
            for y in range(13, 21):
                put(px, W, H, 22, y, c_tint1, vtiles)
            for x in range(22, 38):
                put(px, W, H, x, 20, c_tint1, vtiles)
        else:
            # f in 2..6: Crisp projected lecture slide (f=6 softens slightly before f=7)
            soft = (f == 6)
            col_hi = c_tint2 if soft else c_proj_dk
            col_mid = c_tint1 if soft else c_proj_lt
            col_wav = c_tint2 if soft else c_proj_mint

            # Slide title bar (y=9, x=9..24) & divider rule (y=11, x=9..38)
            for x in range(9, 25):
                if x not in (13, 19):
                    put(px, W, H, x, 9, col_hi if x < 13 else col_mid, vtiles)
            for x in range(9, 39):
                put(px, W, H, x, 11, c_tint2 if soft else c_tint2, vtiles)

            # Left bullet lines (y=13, 16, 19; x=9..18)
            for by, blen in ((13, 8), (16, 9), (19, 7)):
                put(px, W, H, 9, by, col_hi, vtiles)
                for bx in range(11, 11 + blen):
                    put(px, W, H, bx, by, col_mid, vtiles)

            # Right coordinate axes (x=22, y=13..20 & y=20, x=22..38) + live traveling sine wave!
            for y in range(13, 21):
                put(px, W, H, 22, y, col_mid, vtiles)
            for x in range(22, 39):
                put(px, W, H, x, 20, col_mid, vtiles)

            for x in range(23, 38):
                wy = 16 - round(math.sin((x - 23) * 0.55 - phase * 2.0) * 2.3)
                wy = max(13, min(19, wy))
                put(px, W, H, x, wy, col_hi if (x + f) % 3 == 0 else col_wav, vtiles)
                if wy + 1 < 20:
                    put(px, W, H, x, wy + 1, c_tint1, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 18. modern_campus__mc-in-mc-vending-low (32x32, 8f) — 낮은 자판기 겸 냉장 진열대(2칸)
# ==============================================================================
def anim_low_chiller_vending(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_wht = hex_rgba("#f6f1fc")
    c_lav_hi = hex_rgba("#e3dff2")
    c_lav = hex_rgba("#cdc9de")
    c_blue = hex_rgba("#7b9cf7")
    c_blue_dk = hex_rgba("#287ea8")
    c_mint = hex_rgba("#81f093")
    c_yel = hex_rgba("#ffe26e")
    c_pch = hex_rgba("#ffb278")
    c_coral = hex_rgba("#f78175")
    c_warm_dk = hex_rgba("#b22430")
    c_warm_br = hex_rgba("#8a3014")
    c_tube = hex_rgba("#7d8ebf")

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Upper-left digital readout panel (x=5..12, y=11..12): scrolling cool-blue/mint indicator bar
        bar_pos = 5 + f  # moves cleanly across x=6..12 on f=1..7!
        for x in range(5, 13):
            if x == bar_pos:
                put(px, W, H, x, 11, c_wht, vtiles)
                put(px, W, H, x, 12, c_mint, vtiles)
            elif x == bar_pos - 1:
                put(px, W, H, x, 11, c_blue, vtiles)
                put(px, W, H, x, 12, c_wht, vtiles)
            else:
                put(px, W, H, x, 11, c_lav, vtiles)
                put(px, W, H, x, 12, c_lav_hi, vtiles)

        # 2) Upper-right warm indicator window (x=20..24, y=12..14): smooth warm amber/gold glow breath
        warm_w = math.sin(phase)
        for x in range(20, 25):
            dist_c = abs(x - 22)
            if warm_w > 0.35:
                put(px, W, H, x, 12, c_yel if dist_c <= 1 else c_pch, vtiles)
                put(px, W, H, x, 13, c_coral if dist_c == 0 else c_warm_dk, vtiles)
            elif warm_w > -0.35:
                put(px, W, H, x, 12, c_yel if dist_c == 0 else c_pch, vtiles)
                put(px, W, H, x, 13, c_warm_dk if dist_c <= 1 else c_warm_br, vtiles)
            else:
                put(px, W, H, x, 12, c_pch if dist_c <= 1 else c_coral, vtiles)
                put(px, W, H, x, 13, c_warm_br, vtiles)

        # 3) Lower twin chilled glass cabinets (Left x=2..14, Right x=17..29; y=20..28)
        # Overhead fluorescent tube shimmer on y=20 + diagonal cold glass sheen across glass background (#4a7387)
        sweep_l = 2 + ((f * 13) // N)
        sweep_r = 17 + (((f + 4) % N) * 13 // N)

        for x in range(2, 15):
            put(px, W, H, x, 20, c_lav_hi if abs(x - sweep_l) <= 1 else (c_blue if abs(x - sweep_l) == 2 else c_tube), vtiles)
        for x in range(17, 30):
            put(px, W, H, x, 20, c_lav_hi if abs(x - sweep_r) <= 1 else (c_blue if abs(x - sweep_r) == 2 else c_tube), vtiles)

        # Diagonal glass reflection gliding across empty teal-glass pixels (#4a7387) + subtle bottle top sparkle
        for y in range(21, 29):
            sh_x_l = sweep_l - (y - 21) // 2
            if 2 <= sh_x_l <= 14:
                hx = px_hex(opx[sh_x_l, y])
                if hx == "#4a7387":
                    put(px, W, H, sh_x_l, y, c_blue if y <= 24 else c_blue_dk, vtiles)
                elif y in (22, 25) and hx in ("#ffe26e", "#81f093", "#f78175", "#7b9cf7"):
                    put(px, W, H, sh_x_l, y, c_wht, vtiles)

            sh_x_r = sweep_r - (y - 21) // 2
            if 17 <= sh_x_r <= 29:
                hx = px_hex(opx[sh_x_r, y])
                if hx == "#4a7387":
                    put(px, W, H, sh_x_r, y, c_blue if y <= 24 else c_blue_dk, vtiles)
                elif y in (22, 25) and hx in ("#ffe26e", "#81f093", "#f78175", "#7b9cf7"):
                    put(px, W, H, sh_x_r, y, c_wht, vtiles)

        frames.append(im)
    return frames


DISPATCH = {
    "mc-in-mc-water-fountain": anim_mc_water_fountain,
    "mc-prop-kr-lighthouse-red": anim_kr_lighthouse_red,
    "mc-in-ogv2-kr-bbq-hood": anim_kr_bbq_hood,
    "mc-in-ogv2-kr-bbq-meat-fridge": anim_kr_bbq_meat_fridge,
    "mc-in-r11-jp-tea-hearth": anim_jp_tea_hearth,
    "mc-c-campus-fire-cabinet": anim_campus_fire_cabinet,
    "mc-c-campus-nurse-desk": anim_campus_nurse_desk,
    "mc-c-campus-scoreboard": anim_campus_scoreboard,
    "mc-c-campus-screen-proj": anim_campus_screen_proj,
    "mc-c-campus-toilet-stall": anim_campus_toilet_stall,
    "mc-c-campus-vending-low": anim_campus_vending_low,
    "mc-in-mc-ogv2-broadcast-onair-wall": anim_broadcast_onair_wall,
    "mc-in-mc-ogv2-campus-goods-display": anim_campus_goods_display,
    "mc-in-mc-ogv2-campus-server-rack": anim_campus_server_rack,
    "mc-in-mc-ogv2-cert-kiosk-duo": anim_cert_kiosk_duo,
    "mc-in-mc-ogv2-coding-desk-row": anim_coding_desk_row,
    "mc-in-mc-ogv2-student-kiosk-bar": anim_student_kiosk_bar,
    "mc-in-mc-screen-proj": anim_classroom_screen_proj,
    "mc-in-mc-vending-low": anim_low_chiller_vending,
}


def sanitize_frame(im: Image.Image) -> Image.Image:
    """Ensure strictly binary alpha (0 or 255) and no newly introduced #000000 on frames 1..N-1."""
    W, H = im.size
    px = im.load()
    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                if a >= 128:
                    if (r, g, b) == (0, 0, 0):
                        b = 4
                    px[x, y] = (r, g, b, 255)
                else:
                    px[x, y] = (0, 0, 0, 0)
            elif a == 255 and (r, g, b) == (0, 0, 0):
                px[x, y] = (0, 0, 4, 255)
    return im


def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    items = manifest["items"]
    assert len(items) == 19, f"Expected 19 items, got {len(items)}"

    for idx, it in enumerate(items):
        item_id = it["id"]
        orig = Image.open(it["origPng"]).convert("RGBA")
        W, H = orig.size
        N = it["frames"]
        vtiles = valid_tile_coords(it)

        fn = DISPATCH[item_id]
        frames = fn(orig, N, vtiles)
        assert len(frames) == N, f"{item_id}: expected {N} frames, got {len(frames)}"

        # Assemble horizontal strip; frame 0 is guaranteed verbatim orig
        strip = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
        strip.paste(orig, (0, 0))
        for fi in range(1, N):
            strip.paste(sanitize_frame(frames[fi]), (fi * W, 0))

        out_path = Path(it["stripPng"])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        strip.save(out_path)
        print(f"[{idx+1:2d}/19] Generated {it['slug']} -> {out_path.name} ({W*N}x{H}, {N}f @{it['fps']}fps)")


if __name__ == "__main__":
    main()
