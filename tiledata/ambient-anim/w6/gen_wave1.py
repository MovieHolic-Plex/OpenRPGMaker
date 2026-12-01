#!/usr/bin/env python3
"""
W6 Wave 1 — Cyberpunk · SF · Wasteland Ruins (20 sprites)
High-craft pixel-art ambient animation generator (8f / 12f).

Rules enforced:
- Frame 0 is 100% byte-identical to origPng.
- Binary alpha only (0 or 255).
- Zero newly introduced pure black (#000000) pixels.
- Smooth cyclic phase t = f / N on physical moving parts only (no whole-sprite shake or random noise).
"""

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
MANIFEST_PATH = ROOT / "wave1_manifest.json"


def hex_to_rgba(hx: str, a: int = 255) -> tuple[int, int, int, int]:
    hx = hx.lstrip("#")
    r = int(hx[0:2], 16)
    g = int(hx[2:4], 16)
    b = int(hx[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        r, g, b = 11, 14, 21
    return (r, g, b, a)


def rgba_to_hex(px: tuple[int, int, int, int]) -> str:
    return f"#{px[0]:02x}{px[1]:02x}{px[2]:02x}"


def clone_frame(orig: Image.Image) -> Image.Image:
    return orig.copy()


# ---------------------------------------------------------------------------
# [00] cyberpunk_city__cp-v1-prop-holo-koi-fountain (64x64, 12f)
# ---------------------------------------------------------------------------
def anim_holo_koi_fountain(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    koi_hexes = {"#621c38", "#f27d35", "#ff6eff", "#e43ef2", "#ecf2ff", "#b828ce"}
    beam_hexes = {"#2c548e", "#4274b0", "#689cd0", "#9cc8ec"}

    # Separate floating 2x2 particles from main koi body & lattice
    particles = [
        [(31, 3), (32, 3), (31, 4), (32, 4)],       # top cyan
        [(21, 10), (22, 10), (21, 11), (22, 11)],   # upper-left cyan
        [(41, 12), (42, 12), (41, 13), (42, 13)],   # mid-right cyan
        [(22, 21), (23, 21), (22, 22), (23, 22)],   # lower-left pink
        [(42, 23), (43, 23), (42, 24), (43, 24)],   # lower-right pink
    ]
    particle_set = {pt for grp in particles for pt in grp}

    koi_pixels = []
    lattice_pixels = []
    for y in range(3, 30):
        for x in range(W):
            if (x, y) in particle_set:
                continue
            c = opx[x, y]
            if c[3] == 0:
                continue
            hx = rgba_to_hex(c)
            if hx in koi_hexes:
                koi_pixels.append((x, y, c, hx))
            elif hx in beam_hexes:
                lattice_pixels.append((x, y, c, hx))

    beam_ramp = [
        hex_to_rgba("#2c548e"),
        hex_to_rgba("#4274b0"),
        hex_to_rgba("#689cd0"),
        hex_to_rgba("#9cc8ec"),
    ]
    water_set = {"#1e3a6c", "#2c548e", "#4274b0", "#29acca", "#689cd0", "#9cc8ec"}
    water_ramp = [
        hex_to_rgba("#1e3a6c"),
        hex_to_rgba("#2c548e"),
        hex_to_rgba("#4274b0"),
        hex_to_rgba("#29acca"),
        hex_to_rgba("#689cd0"),
        hex_to_rgba("#9cc8ec"),
    ]
    water_idx = {rgba_to_hex(c): i for i, c in enumerate(water_ramp)}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # Clear upper hologram zone (y=2..29) to composite lattice + swimming koi + particles cleanly
        for y in range(2, 30):
            for x in range(10, 54):
                px[x, y] = (0, 0, 0, 0)

        # 1) Holo projection lattice scrolling upward
        for x, y, c, hx in lattice_pixels:
            phase = (y - x - f) % 4
            px[x, y] = beam_ramp[phase]

        # 2) Swimming S-curve holo koi + upward scanline sheen
        scan_y = 28.0 - 22.0 * t
        dy_body = round(math.sin(ang) * 1.0)
        for x, y, c, hx in koi_pixels:
            # Tail & fins undulate horizontally with phase lag
            if y >= 23:
                dx = round(math.sin(ang - 1.3) * 1.0)
            elif y <= 10:
                dx = round(math.sin(ang + 0.9) * 0.6)
            else:
                dx = 0
            nx, ny = x + dx, max(2, min(29, y + dy_body))
            out_c = c
            # Scanline shimmer inside koi (preserve dark outline #621c38)
            if hx != "#621c38" and abs(y - scan_y) <= 1.2:
                if hx in ("#ff6eff", "#f27d35"):
                    out_c = hex_to_rgba("#ecf2ff")
                elif hx in ("#e43ef2", "#b828ce"):
                    out_c = hex_to_rgba("#ff6eff")
            px[nx, ny] = out_c

        # 3) Floating holo particles gentle bob + color shimmer
        for idx, grp in enumerate(particles):
            p_ang = ang + idx * 1.25
            p_dy = round(math.sin(p_ang) * 1.0)
            is_pink = idx >= 3
            if math.cos(p_ang) > 0.45:
                p_col = hex_to_rgba("#ecf2ff")
            elif is_pink:
                p_col = hex_to_rgba("#ff6eff" if math.sin(p_ang) >= 0 else "#e43ef2")
            else:
                p_col = hex_to_rgba("#9cc8ec" if math.sin(p_ang) >= 0 else "#4dd4ec")
            for gx, gy in grp:
                px[gx, gy + p_dy] = p_col

        # 4) Central cyan lotus projector pulse (y=31..35, x=26..37)
        lotus_boost = math.sin(ang)
        for y in range(31, 36):
            for x in range(26, 38):
                hx = rgba_to_hex(opx[x, y])
                if opx[x, y][3] == 255 and hx in ("#4dd4ec", "#9cc8ec", "#689cd0"):
                    if lotus_boost > 0.45 and (x + y + f) % 2 == 0:
                        px[x, y] = hex_to_rgba("#ecf2ff" if hx == "#4dd4ec" else "#4dd4ec")
                    elif lotus_boost < -0.45 and hx == "#4dd4ec":
                        px[x, y] = hex_to_rgba("#29acca")

        # 5) Outward concentric water ripples in octagonal basin (y=33..48)
        for y in range(33, 48):
            for x in range(11, 53):
                # Skip central pedestal box (x=25..38, y=36..44)
                if 25 <= x <= 38 and 36 <= y <= 44:
                    continue
                c0 = opx[x, y]
                if c0[3] != 255:
                    continue
                hx = rgba_to_hex(c0)
                if hx in water_idx:
                    dist = math.hypot((x - 31.5) * 0.55, (y - 40.0) * 1.15)
                    wave = math.sin(dist * 1.45 - ang * 2.0)
                    base_i = water_idx[hx]
                    shift = 1 if wave > 0.55 else (-1 if wave < -0.6 else 0)
                    ni = max(0, min(len(water_ramp) - 1, base_i + shift))
                    px[x, y] = water_ramp[ni]

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [01] cyberpunk_city__cp-v1-prop-steam-manhole (32x32, 12f)
# ---------------------------------------------------------------------------
def anim_steam_manhole(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    steam_hexes = {"#4c5c79", "#6f83a6", "#99add0", "#c8daf5", "#ecf2ff"}
    steam_mask = set()
    for y in range(H):
        for x in range(W):
            if opx[x, y][3] == 255 and rgba_to_hex(opx[x, y]) in steam_hexes:
                steam_mask.add((x, y))

    c_dark = hex_to_rgba("#4c5c79")
    c_edge = hex_to_rgba("#6f83a6")
    c_mid = hex_to_rgba("#99add0")
    c_light = hex_to_rgba("#c8daf5")
    c_bright = hex_to_rgba("#ecf2ff")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # Clear upper steam region above grate (y=2..19) while preserving non-steam grate pixels
        for (x, y) in steam_mask:
            if y < 20:
                px[x, y] = (0, 0, 0, 0)

        # Flowing billowing steam plume rising up-right from grate (y=23 -> y=3)
        puff_cy = 18.0 - 13.0 * t
        puff_cx = 14.5 + 1.5 * math.sin(ang)
        puff2_cy = 18.0 - 13.0 * ((t + 0.5) % 1.0)
        puff2_cx = 14.0 - 1.2 * math.sin(ang)

        # Dynamic silhouette sway on upper plume (y=3..18)
        for y in range(3, 24):
            sway = round(math.sin(ang - y * 0.32) * (1.0 if y <= 14 else 0.4))
            for x in range(7, 29):
                src_x = x - sway if y < 19 else x
                if (src_x, y) not in steam_mask:
                    continue
                if y >= 20 and (x, y) not in steam_mask:
                    continue

                # Check if on boundary of shifted mask
                is_edge = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ny = y + dy
                    nsrc_x = (x + dx) - (round(math.sin(ang - ny * 0.32) * (1.0 if ny <= 14 else 0.4)) if ny < 19 else 0)
                    if (nsrc_x, ny) not in steam_mask:
                        is_edge = True
                        break

                if is_edge:
                    px[x, y] = c_dark if y >= 15 else c_edge
                else:
                    d1 = math.hypot(x - puff_cx, (y - puff_cy) * 1.15)
                    d2 = math.hypot(x - puff2_cx, (y - puff2_cy) * 1.15)
                    diag_band = (x + y + f) % 3
                    if (d1 < 3.4 or d2 < 3.1) and y <= 15:
                        px[x, y] = c_bright
                    elif diag_band == 0:
                        px[x, y] = c_mid
                    else:
                        px[x, y] = c_light

        # Subterranean heat vents under grate (y=22..26) warm breathing
        glow = math.sin(ang)
        for y in range(20, 28):
            for x in range(6, 26):
                c0 = opx[x, y]
                if c0[3] != 255:
                    continue
                hx = rgba_to_hex(c0)
                if hx == "#d65d22" and glow < -0.35 and (x + y) % 2 == 0:
                    px[x, y] = hex_to_rgba("#a7441b")
                elif hx == "#a7441b" and glow > 0.25:
                    if glow > 0.7 or (x + y + f) % 2 == 0:
                        px[x, y] = hex_to_rgba("#d65d22")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [02] wasteland_ruins__wl-ogv2-solar-wind-rig (32x64, 12f)
# ---------------------------------------------------------------------------
def anim_solar_wind_rig(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    teal_ramp = [
        hex_to_rgba("#0c2a34"),
        hex_to_rgba("#144a50"),
        hex_to_rgba("#20706c"),
        hex_to_rgba("#3c9888"),
        hex_to_rgba("#6cbca0"),
    ]
    ochre_ramp = [
        hex_to_rgba("#4a3020"),
        hex_to_rgba("#783420"),
        hex_to_rgba("#a85420"),
        hex_to_rgba("#d4ac38"),
        hex_to_rgba("#ecd060"),
        hex_to_rgba("#f8eca0"),
    ]
    teal_body = {"#144a50", "#20706c", "#3c9888", "#6cbca0"}
    ochre_body = {"#783420", "#a85420", "#d4ac38", "#ecd060", "#f8eca0"}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Top anemometer bar (y=2, x=11..20) 3D horizontal rotation around cx=15.5
        for x in range(11, 21):
            px[x, 2] = (0, 0, 0, 0)
        span = max(1.0, abs(math.cos(ang)) * 4.5)
        lx = int(round(15.5 - span))
        rx = int(round(15.5 + span))
        for x in range(lx, rx + 1):
            px[x, 2] = hex_to_rgba("#484a58")
        front_left = math.sin(ang) >= 0
        px[lx, 2] = hex_to_rgba("#d86a44" if front_left else "#b84434")
        px[rx, 2] = hex_to_rgba("#b84434" if front_left else "#d86a44")

        # 2) Savonius twin vertical-axis drums 3D cylindrical rotation (y=6..26)
        # Teal scoop catches sun on front pass (t=0..0.5), Ochre scoop 180deg opposed (t=0.5..1.0),
        # smoothly blending back to orig f=0 ambient shading at loop seam!
        teal_front = math.sin(ang)  # >0 on f=1..5, <=0 on f=6..11, 0 at f=0
        ochre_front = -math.sin(ang)  # >0 on f=7..11
        spec_teal_x = 6.5 + 8.0 * ((1.0 - math.cos(ang)) * 0.5)
        spec_ochre_x = 17.5 + 7.5 * ((1.0 + math.cos(ang)) * 0.5)
        for y in range(6, 27):
            # Left teal drum (preserve red stencil patch automatically via teal_body filter)
            for x in range(6, 15):
                hx = rgba_to_hex(opx[x, y])
                if hx in teal_body:
                    if teal_front > 0.05:
                        dist = abs(x - spec_teal_x)
                        is_rib = y in (13, 20)
                        if dist < 1.25 and teal_front > 0.4:
                            px[x, y] = teal_ramp[4]
                        elif dist < 2.5 or is_rib:
                            px[x, y] = teal_ramp[3]
                        elif dist < 5.0:
                            px[x, y] = teal_ramp[2]
                        else:
                            px[x, y] = teal_ramp[1]
                    elif teal_front < -0.25 and x >= 11 and hx == "#20706c":
                        # Subtle shadow deepen on receding side
                        px[x, y] = teal_ramp[1]
            # Right ochre drum
            for x in range(17, 26):
                hx = rgba_to_hex(opx[x, y])
                if hx in ochre_body:
                    if ochre_front > 0.05:
                        dist = abs(x - spec_ochre_x)
                        is_rib = y in (10, 15, 21)
                        if dist < 1.25 and ochre_front > 0.4:
                            px[x, y] = ochre_ramp[5]
                        elif dist < 2.5 or is_rib:
                            px[x, y] = ochre_ramp[4]
                        elif dist < 5.0:
                            px[x, y] = ochre_ramp[3]
                        else:
                            px[x, y] = ochre_ramp[2]
                    elif ochre_front < -0.25 and x >= 22 and hx == "#d4ac38":
                        px[x, y] = ochre_ramp[2]

        # 3) Solar panel diagonal sun-glint sweep (x=3..12, y=38..43)
        glint_pos = -2 + int(t * 18)
        for y in range(38, 44):
            if y == 40:
                continue  # horizontal divider frame
            for x in range(3, 13):
                hx = rgba_to_hex(opx[x, y])
                if hx in ("#2c4c90", "#6c98cc"):
                    d = (x - 3) + (y - 38)
                    if d == glint_pos or d == glint_pos + 1:
                        px[x, y] = hex_to_rgba("#a8aeb0" if d == glint_pos else "#6c98cc")
                    else:
                        px[x, y] = hex_to_rgba("#2c4c90")

        # 4) Analog meter needle oscillation (x=22..25, y=47..49) + status LEDs (y=52)
        for y in range(47, 50):
            for x in range(22, 26):
                px[x, y] = hex_to_rgba("#f2e8c4")
        if f in (3, 4, 5):
            # Needle deflects high-right
            needle = [(23, 49), (24, 48), (25, 48)]
        elif f in (8, 9, 10):
            # Needle dips mid-up
            needle = [(23, 49), (23, 48), (24, 47)]
        else:
            needle = [(23, 49), (24, 48), (25, 47)]
        for nx, ny in needle:
            px[nx, ny] = hex_to_rgba("#b84434")

        # Status LEDs at y=52: x=21, 22, 23, 25
        led_cols = ["#a0dca0", "#68bc74", "#ecd060", "#d07a2c"]
        active_led = (f // 3) % 4
        for idx, lx in enumerate([21, 22, 23, 25]):
            if idx == active_led:
                px[lx, 52] = hex_to_rgba("#f8eca0" if idx >= 2 else "#a0dca0")
            else:
                px[lx, 52] = hex_to_rgba("#68bc74" if idx < 2 else "#d4ac38")

        # 5) Battery bank charge pulse (y=50..52, x=9..17)
        charge_step = (f // 2) % 6
        for x in range(9, 18):
            if opx[x, 52][3] == 255 and rgba_to_hex(opx[x, 52]) == "#144a50":
                if (x - 9) <= charge_step + 2:
                    px[x, 52] = hex_to_rgba("#3c9888" if (x - 9) == charge_step + 2 else "#20706c")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [03] wasteland_ruins__wl-ogv2-drum-stove-camp (48x32, 12f)
# ---------------------------------------------------------------------------
def anim_drum_stove_camp(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    flame_ramp = [
        hex_to_rgba("#3d1f30"),  # 0 dark soot
        hex_to_rgba("#893437"),  # 1 deep red
        hex_to_rgba("#d07a2c"),  # 2 orange
        hex_to_rgba("#e8a448"),  # 3 bright amber
        hex_to_rgba("#ecd060"),  # 4 yellow flame
        hex_to_rgba("#fcfaf4"),  # 5 white-hot core
    ]

    # Pre-designed 12-frame rising smoke & ember choreography above chimney (x=9..17, y=0..1)
    smoke_frames = {
        1:  [(11, 1, "#ecd060"), (13, 0, "#b0aaa6"), (14, 1, "#908a94")],
        2:  [(11, 0, "#e8a448"), (14, 0, "#908a94"), (15, 0, "#646874")],
        3:  [(10, 1, "#d07a2c"), (12, 0, "#b0aaa6"), (15, 0, "#484a58")],
        4:  [(12, 1, "#ecd060"), (13, 0, "#b0aaa6"), (14, 0, "#908a94")],
        5:  [(12, 0, "#e8a448"), (14, 0, "#b0aaa6"), (15, 1, "#646874")],
        6:  [(11, 1, "#d07a2c"), (15, 0, "#908a94"), (16, 0, "#484a58")],
        7:  [(10, 1, "#ecd060"), (12, 1, "#b0aaa6"), (13, 0, "#908a94")],
        8:  [(10, 0, "#e8a448"), (13, 0, "#b0aaa6"), (14, 0, "#646874")],
        9:  [(12, 1, "#e8a448"), (14, 0, "#908a94"), (15, 0, "#484a58")],
        10: [(11, 1, "#ecd060"), (12, 0, "#908a94"), (13, 1, "#b0aaa6")],
        11: [(11, 1, "#e8a448"), (13, 0, "#b0aaa6"), (14, 1, "#908a94")],
    }

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Clear y=0..1 smoke zone and draw rising smoke/sparks
        for y in range(0, 2):
            for x in range(8, 20):
                px[x, y] = (0, 0, 0, 0)
        for sx, sy, shx in smoke_frames[f]:
            px[sx, sy] = hex_to_rgba(shx)

        # 2) Roaring fire inside the 4 vertical grate slots (x in 8, 10, 12, 14; y=19..23)
        slot_phases = {8: 0.0, 10: 1.4, 12: 2.9, 14: 4.3}
        total_heat = 0.0
        for sx, ph in slot_phases.items():
            # Multi-harmonic flame tongue height
            wave = 0.55 * math.sin(ang + ph) + 0.45 * math.sin(2.0 * ang - ph * 0.7)
            total_heat += wave
            # Center slots (10, 12) burn hotter than outer slots (8, 14)
            base_heat = 3.6 if sx in (10, 12) else 2.5
            for y in range(19, 24):
                depth = (y - 19) / 4.0  # 0 at top (19), 1 at bottom (23)
                # Flame peaks around y=21..22 and licks up to y=19
                arch = 1.0 - abs(depth - 0.62) * 1.35
                intensity = base_heat * arch + wave * 1.35 + 1.1
                idx = max(0, min(5, int(round(intensity))))
                px[sx, y] = flame_ramp[idx]

        # 3) Warm firelight bounce on left side of wooden bench (x=20..21, y=16..23) & firewood (x=6, y=26)
        flicker = math.sin(ang) + 0.5 * math.sin(2.0 * ang)
        for y in range(16, 24):
            if flicker > 0.55:
                px[20, y] = hex_to_rgba("#ecd060" if 19 <= y <= 21 else "#e8a448")
            elif flicker < -0.55:
                px[20, y] = hex_to_rgba("#d07a2c")
        if flicker > 0.5:
            px[6, 26] = hex_to_rgba("#ecd060")
        elif flicker < -0.5:
            px[6, 26] = hex_to_rgba("#d2ac78")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [04] cyberpunk_city__cp-v1-nat-neon-sakura-tree (48x64, 8f)
# ---------------------------------------------------------------------------
def anim_neon_sakura_tree(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Falling neon petal trajectories in open air left/right of trunk (f=1..7; f=0 untouched)
    petal_paths = [
        # Left side fluttering petal (emerges under left bough y=35 -> planter y=47)
        {1: (12, 36, "#ffaaff"), 2: (13, 38, "#ffe8ff"), 3: (12, 40, "#ff6eff"),
         4: (11, 42, "#ffaaff"), 5: (12, 44, "#ff9ec0"), 6: (14, 46, "#ff6eff"), 7: (15, 47, "#8a1ca0")},
        # Right side fluttering petal (emerges under right bough y=36 -> planter y=48)
        {1: (36, 37, "#ff6eff"), 2: (35, 39, "#ffaaff"), 3: (36, 41, "#ffe8ff"),
         4: (37, 43, "#ffaaff"), 5: (35, 45, "#ff6eff"), 6: (33, 46, "#ff9ec0"), 7: (32, 47, "#8a1ca0")},
        # Upper-left breeze petal near detached blossom (13,7)
        {1: (12, 8, "#ffaaff"), 2: (11, 9, "#ff6eff"), 3: (10, 10, "#ff9ec0"),
         6: (14, 7, "#ffaaff"), 7: (13, 7, "#ff6eff")},
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Bioluminescent fiber-optic blossom wave across sakura canopy (y=3..35)
        for y in range(3, 36):
            for x in range(2, 46):
                c0 = opx[x, y]
                if c0[3] != 255:
                    continue
                hx = rgba_to_hex(c0)
                wave = math.sin(x * 0.24 + y * 0.18 - ang)
                if hx == "#d7e1f6":
                    if wave > 0.35:
                        px[x, y] = hex_to_rgba("#ffe8ff")
                    elif wave < -0.45:
                        px[x, y] = hex_to_rgba("#689cd0")
                elif hx == "#ffe8ff" and wave < -0.55 and (x + y) % 2 == 0:
                    px[x, y] = hex_to_rgba("#ffaaff")
                elif hx == "#ffaaff" and wave > 0.65 and (x + y) % 2 == 0:
                    px[x, y] = hex_to_rgba("#ffe8ff")

        # 2) Falling neon petals in open air
        for path in petal_paths:
            if f in path:
                px_x, px_y, phx = path[f]
                if opx[px_x, px_y][3] == 0:
                    px[px_x, px_y] = hex_to_rgba(phx)

        # 3) Planter cyan rim shimmer (y=48) & magenta LED strip chaser (y=56, x=13..34)
        center_x = 23.5
        pulse_dist = t * 12.0
        for x in range(13, 35):
            if rgba_to_hex(opx[x, 56]) == "#ff6eff":
                d = abs(x - center_x)
                diff = min(abs(d - pulse_dist), abs(d - (pulse_dist - 12.0)), abs(d - (pulse_dist + 12.0)))
                if diff < 1.3:
                    px[x, 56] = hex_to_rgba("#ffe8ff")
                elif diff < 2.6:
                    px[x, 56] = hex_to_rgba("#ffaaff")
            if rgba_to_hex(opx[x, 48]) == "#689cd0":
                if (x + f) % 6 == 0:
                    px[x, 48] = hex_to_rgba("#d7e1f6")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [05] cyberpunk_city__cp-v1-prop-crosswalk-signal (16x48, 8f)
# ---------------------------------------------------------------------------
def anim_crosswalk_signal(orig: Image.Image, N: int) -> list[Image.Image]:
    # 8-frame walking LED pedestrian cycle inside x=5..10, y=14..19
    bg_g = hex_to_rgba("#14421b")
    on_g = hex_to_rgba("#65e968")

    # Each pose is list of (x, y) lit green pixels inside y=15..18, x=6..9
    walk_poses = [
        [(8, 15), (7, 16), (8, 16), (9, 16), (8, 17), (7, 18), (9, 18)],  # f=0 exact orig
        [(8, 15), (7, 16), (8, 16), (8, 17), (7, 18), (8, 18)],           # f=1 pass step
        [(8, 15), (8, 16), (9, 16), (8, 17), (8, 18)],                    # f=2 upright contact
        [(8, 15), (6, 16), (7, 16), (8, 16), (8, 17), (6, 18), (9, 18)],  # f=3 wide stride
        [(8, 15), (7, 16), (8, 16), (9, 16), (8, 17), (7, 18), (9, 18)],  # f=4 mid stride
        [(8, 15), (8, 16), (9, 16), (8, 17), (8, 18), (9, 18)],           # f=5 pass step 2
        [(8, 15), (7, 16), (8, 16), (8, 17), (8, 18)],                    # f=6 upright contact 2
        [(8, 15), (7, 16), (8, 16), (9, 16), (7, 17), (7, 18), (9, 18)],  # f=7 wide stride 2
    ]

    # Countdown red bar at y=11, x=6..9
    red_dim = hex_to_rgba("#79192a")
    red_lit = hex_to_rgba("#f55164")

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # 1) Clear green signal box (x=5..10, y=14..19) and draw walking figure
        for y in range(14, 20):
            for x in range(5, 11):
                px[x, y] = bg_g
        for wx, wy in walk_poses[f]:
            px[wx, wy] = on_g

        # 2) Top countdown bar progress (x=6..9, y=11)
        lit_count = 4 - (f // 2)  # 4, 3, 3, 2, 2, 1, 1
        for i, x in enumerate(range(6, 10)):
            px[x, 11] = red_lit if i < lit_count else red_dim

        # 3) Crosswalk push-button cyan LED pulse (x=7..8, y=30)
        if f in (2, 3):
            px[7, 30] = hex_to_rgba("#65e968")
            px[8, 30] = hex_to_rgba("#9cc8ec")
        elif f in (5, 6):
            px[7, 30] = hex_to_rgba("#4e4c72")
            px[8, 30] = hex_to_rgba("#9cc8ec")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [06] cyberpunk_city__cp-v1-prop-holo-ad-totem-cyan (32x48, 8f)
# ---------------------------------------------------------------------------
def anim_holo_totem_cyan(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    bg_set = {"#4274b0", "#2c548e", "#1e3a6c"}
    fg_set = {"#ecf2ff", "#4dd4ec", "#29acca", "#d7e1f6"}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Crisp anchored scanlines + smooth upward holographic refresh beam inside y=10..32, x=8..23
        scan_beam_y = 32.0 - 22.0 * t
        for y in range(10, 33):
            even = (y % 2 == 0)
            d_beam = abs(y - scan_beam_y)
            for x in range(8, 24):
                hx = rgba_to_hex(opx[x, y])
                if hx in bg_set or hx in fg_set:
                    is_right = x >= 21
                    if d_beam < 1.1:
                        px[x, y] = hex_to_rgba("#689cd0" if not is_right else "#4274b0")
                    elif d_beam < 2.2 and not even:
                        px[x, y] = hex_to_rgba("#4274b0" if not is_right else "#2c548e")
                    elif even:
                        px[x, y] = hex_to_rgba("#4274b0" if not is_right else "#2c548e")
                    else:
                        px[x, y] = hex_to_rgba("#2c548e" if not is_right else "#1e3a6c")

        # 2) Redraw sliced holo sphere (y=14..22) with bobbing + glitch slice on f=5 + luster wave
        bob_dy = -1 if f in (2, 3, 4) else 0
        for y in range(14, 23):
            glitch_dx = 1 if (f == 5 and 17 <= y <= 18) else (-1 if (f == 5 and 20 <= y <= 22) else 0)
            for x in range(9, 23):
                hx = rgba_to_hex(opx[x, y])
                if hx in fg_set:
                    nx = max(8, min(23, x + glitch_dx))
                    ny = max(11, min(32, y + bob_dy))
                    # Cycle luster across the 3 sphere slices
                    if abs(ny - scan_beam_y) <= 1:
                        col = hex_to_rgba("#ecf2ff")
                    elif hx == "#ecf2ff":
                        col = hex_to_rgba("#4dd4ec" if f in (4, 5) else "#ecf2ff")
                    elif hx == "#4dd4ec":
                        col = hex_to_rgba("#ecf2ff" if f in (2, 3) else "#4dd4ec")
                    else:
                        col = hex_to_rgba("#4dd4ec" if f in (6, 7) else "#29acca")
                    px[nx, ny] = col

        # 3) Animated data ticker bars at y=26, 29, 31
        ticker_specs = [
            (26, 9, 22, "#ecf2ff", "#d7e1f6", 1),
            (29, 10, 20, "#4dd4ec", "#29acca", -1),
            (31, 10, 17, "#d7e1f6", "#689cd0", 2),
        ]
        for ty, x0, x1, c_hi, c_lo, spd in ticker_specs:
            span = x1 - x0 + 1
            for x in range(x0, x1 + 1):
                slot = (x - x0 - f * spd) % span
                if slot == span - 1:
                    continue  # moving cursor gap for readable scrolling ticker!
                px[x, ty] = hex_to_rgba(c_hi if slot < span - 3 else c_lo)

        # 4) Projector upward glow (y=34..36) & base neon strip (y=41)
        if f in (2, 3, 6):
            for x in range(9, 23):
                px[x, 34] = hex_to_rgba("#4dd4ec" if (x + f) % 2 == 0 else "#689cd0")
            for x in range(7, 25):
                if rgba_to_hex(opx[x, 41]) == "#4274b0":
                    px[x, 41] = hex_to_rgba("#689cd0")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [07] cyberpunk_city__cp-v1-prop-holo-ad-totem-pink (32x48, 8f)
# ---------------------------------------------------------------------------
def anim_holo_totem_pink(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    bg_set = {"#e43ef2", "#b828ce", "#8a1ca0"}
    fg_set = {"#ecf2ff", "#f1cd41", "#d4a926", "#d7e1f6"}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # 1) Crisp anchored magenta scanlines + smooth refresh beam (counter-phased vs cyan totem)
        scan_beam_y = 10.0 + 22.0 * t
        for y in range(10, 33):
            even = (y % 2 == 0)
            d_beam = abs(y - scan_beam_y)
            for x in range(8, 24):
                hx = rgba_to_hex(opx[x, y])
                if hx in bg_set or hx in fg_set:
                    is_right = x >= 21
                    if d_beam < 1.1:
                        px[x, y] = hex_to_rgba("#ff6eff" if not is_right else "#e43ef2")
                    elif d_beam < 2.2 and not even:
                        px[x, y] = hex_to_rgba("#e43ef2" if not is_right else "#b828ce")
                    elif even:
                        px[x, y] = hex_to_rgba("#e43ef2" if not is_right else "#b828ce")
                    else:
                        px[x, y] = hex_to_rgba("#b828ce" if not is_right else "#8a1ca0")

        # 2) Sliced gold sun-coin holo logo (y=14..22) hover + micro-glitch on f=6
        bob_dy = -1 if f in (5, 6, 7) else 0
        for y in range(14, 23):
            glitch_dx = -1 if (f == 6 and 17 <= y <= 18) else (1 if (f == 6 and 14 <= y <= 16) else 0)
            for x in range(9, 23):
                hx = rgba_to_hex(opx[x, y])
                if hx in fg_set:
                    nx = max(8, min(23, x + glitch_dx))
                    ny = max(11, min(32, y + bob_dy))
                    if abs(ny - scan_beam_y) <= 1:
                        col = hex_to_rgba("#ecf2ff")
                    elif hx == "#ecf2ff":
                        col = hex_to_rgba("#f1cd41" if f in (3, 4) else "#ecf2ff")
                    elif hx == "#f1cd41":
                        col = hex_to_rgba("#ecf2ff" if f in (1, 2) else "#f1cd41")
                    else:
                        col = hex_to_rgba("#f1cd41" if f in (5, 6) else "#d4a926")
                    px[nx, ny] = col

        # 3) Animated ad ticker bars (y=26, 29, 31)
        ticker_specs = [
            (26, 9, 22, "#ecf2ff", "#d7e1f6", -1),
            (29, 10, 20, "#f1cd41", "#d4a926", 1),
            (31, 10, 17, "#d7e1f6", "#ff6eff", -2),
        ]
        for ty, x0, x1, c_hi, c_lo, spd in ticker_specs:
            span = x1 - x0 + 1
            for x in range(x0, x1 + 1):
                slot = (x - x0 - f * spd) % span
                if slot == span - 1:
                    continue
                px[x, ty] = hex_to_rgba(c_hi if slot < span - 3 else c_lo)

        # 4) Projector emitter glow (y=34..36) & base neon strip (y=41)
        if f in (1, 4, 5):
            for x in range(9, 23):
                px[x, 34] = hex_to_rgba("#ecf2ff" if (x + f) % 3 == 0 else "#ff6eff")
            for x in range(7, 25):
                if rgba_to_hex(opx[x, 41]) == "#e43ef2":
                    px[x, 41] = hex_to_rgba("#ff6eff")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [08] cyberpunk_city__cp-v1-prop-vending-trio (48x32, 8f)
# ---------------------------------------------------------------------------
def anim_vending_trio(orig: Image.Image, N: int) -> list[Image.Image]:
    opx = orig.load()

    # 3 machines: (header_x0..x1, screen_x0..x1, led_x, slot_x0..x1, win_x0..x1, base_col, hi_col, dim_col)
    machines = [
        (5, 14, 13, 14, 13, 7, 12, 5, 11, "#689cd0", "#ecf2ff", "#4274b0"),
        (19, 28, 27, 28, 27, 21, 26, 19, 25, "#ff6eff", "#ecf2ff", "#e43ef2"),
        (33, 42, 41, 42, 41, 35, 40, 33, 39, "#f1cd41", "#ecf2ff", "#d4a926"),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # Global marquee wave sweeping x=5..42 across 8 frames
        wave_x = 5.0 + 38.0 * t

        for m_idx, (hx0, hx1, sx0, sx1, lx, px0, px1, wx0, wx1, c_base, c_hi, c_dim) in enumerate(machines):
            # 1) Top neon header bar (y=9) marquee sweep
            for x in range(hx0, hx1 + 1):
                d = min(abs(x - wave_x), abs(x - (wave_x - 38.0)), abs(x - (wave_x + 38.0)))
                if d < 2.2:
                    px[x, 9] = hex_to_rgba(c_hi)
                elif d > 11.0:
                    px[x, 9] = hex_to_rgba(c_dim)
                else:
                    px[x, 9] = hex_to_rgba(c_base)

            # 2) Mini touchscreen UI scanline (y=12..15)
            scan_row = 12 + ((f + m_idx * 2) % 4)
            for y in range(12, 16):
                for x in range(sx0, sx1 + 1):
                    px[x, y] = hex_to_rgba("#ecf2ff" if y == scan_row else "#9cc8ec")

            # 3) Card/coin ready LED at (lx, 17) sequential pulse
            led_phase = (f + m_idx * 3) % 8
            if led_phase in (1, 2):
                px[lx, 17] = hex_to_rgba("#ecf2ff")
            elif led_phase == 5:
                px[lx, 17] = hex_to_rgba("#1d809a")
            else:
                px[lx, 17] = hex_to_rgba("#65e968")

            # 4) Pickup slot glow bar (y=24)
            active_machine = (f // 2) % 3
            if m_idx == active_machine:
                for x in range(px0, px1 + 1):
                    px[x, 24] = hex_to_rgba(c_hi if (x + f) % 2 == 0 else c_base)

            # 5) Subtle diagonal glass sheen across drink window background (y=12..20)
            sheen_diag = (f * 2 + m_idx * 4) % 16
            for y in range(12, 21):
                for x in range(wx0, wx1 + 1):
                    if rgba_to_hex(opx[x, y]) == c_base or (m_idx == 2 and rgba_to_hex(opx[x, y]) == "#d4a926"):
                        if (x - wx0) + (y - 12) == sheen_diag:
                            px[x, y] = hex_to_rgba("#9cc8ec" if m_idx == 0 else c_hi)

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [09] cyberpunk_city__cp-v1-prop-yatai-ramen-stall (48x48, 8f)
# ---------------------------------------------------------------------------
def anim_yatai_ramen_stall(orig: Image.Image, N: int) -> list[Image.Image]:
    opx = orig.load()

    # Original steam pixels over red noren (to restore clean noren background before drawing frame steam)
    # (12,18) is on dark beam #4d111d/#290a12; (14,19),(12,20),(11,21),(13,21) are over noren (#ab2137 / #ebddca)
    noren_restore = {
        (12, 18): "#4d111d",
        (14, 19): "#ab2137",
        (12, 20): "#ab2137",
        (11, 21): "#ebddca",
        (13, 21): "#ebddca",
    }

    # 7-frame rising broth steam puffs from pot (x=10..15, y=24 -> y=17)
    pot_steam = {
        1: [(11, 23, "#faf1e3"), (13, 22, "#faf1e3"), (12, 20, "#d7e1f6"), (14, 18, "#d7e1f6")],
        2: [(12, 23, "#faf1e3"), (11, 21, "#faf1e3"), (13, 19, "#d7e1f6"), (14, 17, "#d7e1f6")],
        3: [(14, 23, "#faf1e3"), (12, 22, "#d7e1f6"), (11, 20, "#d7e1f6"), (13, 18, "#d7e1f6")],
        4: [(13, 23, "#faf1e3"), (14, 21, "#faf1e3"), (12, 19, "#d7e1f6"), (11, 18, "#d7e1f6")],
        5: [(11, 23, "#faf1e3"), (13, 21, "#d7e1f6"), (14, 20, "#d7e1f6"), (12, 18, "#d7e1f6")],
        6: [(12, 23, "#faf1e3"), (11, 22, "#faf1e3"), (13, 20, "#d7e1f6"), (14, 18, "#d7e1f6")],
        7: [(13, 22, "#faf1e3"), (11, 21, "#d7e1f6"), (12, 19, "#d7e1f6"), (14, 19, "#d7e1f6")],
    }

    # Delicate steam wisps above the two served ramen bowls (x=21..24 & x=28..31, y=24..25)
    bowl_steam = {
        1: [(22, 25, "#ecf2ff"), (30, 24, "#d7e1f6")],
        2: [(22, 24, "#d7e1f6"), (29, 25, "#ecf2ff")],
        3: [(23, 24, "#d7e1f6"), (29, 24, "#d7e1f6")],
        4: [(23, 25, "#ecf2ff"), (30, 25, "#ecf2ff")],
        5: [(23, 24, "#d7e1f6"), (30, 24, "#d7e1f6")],
        6: [(22, 25, "#ecf2ff"), (29, 25, "#ecf2ff")],
        7: [(22, 24, "#d7e1f6"), (29, 24, "#d7e1f6")],
    }

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Restore clean noren behind original steam, then draw rising pot steam + bubbling broth rim
        for (rx, ry), rhx in noren_restore.items():
            px[rx, ry] = hex_to_rgba(rhx)
        for sx, sy, shx in pot_steam[f]:
            px[sx, sy] = hex_to_rgba(shx)
        # Boiling broth ripple at y=24, x=10..15
        for x in range(10, 16):
            px[x, 24] = hex_to_rgba("#faf1e3" if (x + f) % 3 != 0 else "#d7e1f6")

        # 2) Served ramen bowl wisps
        for bx, by, bhx in bowl_steam[f]:
            px[bx, by] = hex_to_rgba(bhx)

        # 3) Hanging yellow paper lanterns (chochin) warm breathing glow (x=15..17 & x=35..37, y=21..23)
        glow = math.sin(ang)
        for lx0 in (15, 35):
            l_glow = math.sin(ang + (0.0 if lx0 == 15 else 1.2))
            for y in range(21, 24):
                for x in range(lx0, lx0 + 3):
                    if x == lx0 + 1 and y == 22 and l_glow > 0.2:
                        px[x, y] = hex_to_rgba("#faf1e3")
                    elif l_glow < -0.45 and (x == lx0 or x == lx0 + 2):
                        px[x, y] = hex_to_rgba("#f27d35")
                    else:
                        px[x, y] = hex_to_rgba("#f1cd41")

        # 4) Subtle breeze ripple at noren bottom hems (y=23) + cyan water cooler shimmer (x=35..39, y=24..27)
        if f in (3, 4):
            for x in (9, 11, 13, 19, 21, 23, 29, 31, 33):
                px[x, 23] = hex_to_rgba("#f55164")
        shimmer_y = 24 + (f % 4)
        px[36 + (f % 3), shimmer_y] = hex_to_rgba("#ecf2ff")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [10] sf_station__sf-alarm (16x32, 8f)
# ---------------------------------------------------------------------------
def anim_sf_alarm(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    dome_interior = {"#ffffff", "#ffc26a", "#f09a40", "#d9792a", "#b85a1c"}
    dome_ramp = [
        hex_to_rgba("#8a3f12"),  # 0 back dark
        hex_to_rgba("#b85a1c"),  # 1 deep orange
        hex_to_rgba("#d9792a"),  # 2 mid orange
        hex_to_rgba("#f09a40"),  # 3 bright orange
        hex_to_rgba("#ffc26a"),  # 4 hot amber
        hex_to_rgba("#ffffff"),  # 5 specular core
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        # At f=0, reflector faces front-left (cx ~ 5.3). Sweep full 360 deg around dome center cx=7.5!
        theta = -0.68 + 2.0 * math.pi * (f / N)
        beam_x = 7.5 + 2.7 * math.sin(theta)
        facing_front = math.cos(theta)  # +1 facing viewer, -1 facing away

        fr = orig.copy()
        px = fr.load()

        # 1) 3D parabolic reflector rotating inside orange beacon dome (y=1..7, x=4..11)
        for y in range(1, 8):
            for x in range(4, 12):
                hx = rgba_to_hex(opx[x, y])
                if hx in dome_interior:
                    dx = abs(x - beam_x)
                    dy = abs(y - 3.0)
                    dist = math.hypot(dx, dy * 0.85)
                    if facing_front > 0.15:
                        if dist < 1.15 and facing_front > 0.55:
                            col = dome_ramp[5]
                        elif dist < 2.1:
                            col = dome_ramp[4]
                        elif dist < 3.2:
                            col = dome_ramp[3]
                        elif dist < 4.5:
                            col = dome_ramp[2]
                        else:
                            col = dome_ramp[1]
                    elif facing_front > -0.35:
                        # Side-angle pass
                        if dist < 1.6:
                            col = dome_ramp[4]
                        elif dist < 2.8:
                            col = dome_ramp[3]
                        elif dist < 4.2:
                            col = dome_ramp[2]
                        else:
                            col = dome_ramp[1]
                    else:
                        # Facing away (translucent amber glow travels right-to-left behind dome!)
                        if abs(x - beam_x) < 1.4 and 2 <= y <= 4:
                            col = dome_ramp[3]
                        elif abs(x - beam_x) < 2.7 and 1 <= y <= 5:
                            col = dome_ramp[2]
                        elif y <= 5:
                            col = dome_ramp[1]
                        else:
                            col = dome_ramp[0]
                    px[x, y] = col

        # 2) Collar bounce reflection at y=9, x=6..9 + subtle hazard stripe rim highlight
        for x in range(6, 10):
            if facing_front > 0.65:
                px[x, 9] = hex_to_rgba("#ffc26a" if abs(x - beam_x) < 1.6 else "#f09a40")
            elif facing_front > 0.0:
                px[x, 9] = hex_to_rgba("#d9792a")
            else:
                px[x, 9] = hex_to_rgba("#8396b2" if f == 4 else "#b85a1c")

        if facing_front > 0.7:
            for y in range(14, 18):
                for x in range(4, 12):
                    if rgba_to_hex(opx[x, y]) == "#d9792a" and y <= 15:
                        px[x, y] = hex_to_rgba("#f09a40")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [11] sf_station__sf-neon-sign-tower (16x48, 8f)
# ---------------------------------------------------------------------------
def anim_sf_neon_sign_tower(orig: Image.Image, N: int) -> list[Image.Image]:
    opx = orig.load()

    # Ordered perimeter of top pink inner ring (y=9..12, x=6..9) for smooth orbital spark
    ring_track = [(7, 9), (8, 9), (9, 9), (9, 10), (9, 11), (9, 12), (8, 12), (7, 12), (6, 12), (6, 11), (6, 10), (6, 9)]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Top Pink Ring (y=8..13, x=5..10): orbital white-cyan/hot-pink spark + breathing halo
        spark_idx = int(round(t * len(ring_track))) % len(ring_track)
        sx, sy = ring_track[spark_idx]
        ring_pulse = math.sin(ang)
        for y in range(8, 14):
            for x in range(5, 11):
                hx = rgba_to_hex(opx[x, y])
                if hx in ("#861a76", "#d63cbe", "#ff9eea"):
                    d = math.hypot(x - sx, y - sy)
                    if d < 1.1:
                        px[x, y] = hex_to_rgba("#a0ecf6" if d == 0 else "#ff9eea")
                    elif ring_pulse < -0.45 and hx == "#ff9eea":
                        px[x, y] = hex_to_rgba("#d63cbe")
                    elif ring_pulse > 0.45 and hx == "#861a76":
                        px[x, y] = hex_to_rgba("#d63cbe")

        # 2) Middle Cyan Equalizer Bar (y=16..18, x=4..11): center-outward pulse
        bar_span = 1.2 + 2.4 * (0.5 + 0.5 * math.cos(ang - 1.8))
        for x in range(4, 12):
            dc = abs(x - 7.5)
            if dc <= bar_span:
                px[x, 17] = hex_to_rgba("#a0ecf6")
                px[x, 16] = hex_to_rgba("#2cb0cc" if dc > 1.0 else "#a0ecf6")
                px[x, 18] = hex_to_rgba("#2cb0cc" if dc > 1.0 else "#a0ecf6")
            else:
                px[x, 17] = hex_to_rgba("#2cb0cc" if dc <= bar_span + 1.1 else "#12687e")
                px[x, 16] = hex_to_rgba("#12687e")
                px[x, 18] = hex_to_rgba("#12687e")

        # 3) Bottom Violet Diamond (y=21..27, x=4..11): radial inner-to-outer neon wave
        dia_phase = math.sin(ang - 3.4)
        for y in range(21, 28):
            for x in range(4, 12):
                hx = rgba_to_hex(opx[x, y])
                if hx == "#5a3cb4":
                    px[x, y] = hex_to_rgba("#9c84f0" if dia_phase > 0.35 else "#5a3cb4")
                elif hx == "#9c84f0":
                    if dia_phase > 0.55:
                        px[x, y] = hex_to_rgba("#ff9eea")
                    elif dia_phase < -0.45:
                        px[x, y] = hex_to_rgba("#5a3cb4")
        # Inner core spark on peak diamond frame
        if dia_phase > 0.65:
            px[7, 24] = hex_to_rgba("#9c84f0")
            px[8, 24] = hex_to_rgba("#9c84f0")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [12] sf_station__sf-server-rack (16x32, 8f)
# ---------------------------------------------------------------------------
def anim_sf_server_rack(orig: Image.Image, N: int) -> list[Image.Image]:
    c_off = hex_to_rgba("#071528")
    c_grn_hi = hex_to_rgba("#44b45c")
    c_grn_lo = hex_to_rgba("#1e6c32")
    c_cyn_hi = hex_to_rgba("#a0ecf6")
    c_cyn_lo = hex_to_rgba("#2cb0cc")
    c_amb_hi = hex_to_rgba("#f09a40")
    c_amb_lo = hex_to_rgba("#b85a1c")

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # 6 server bays:
        # Left column bays: x=4..6 (LED core x=4..5, wait: let's check exact coords in orig!)
        # Wait: in orig row 010: `03789a8778bc8760` -> indices:
        # x=0:'0', 1:'3', 2:'7', 3:'8', 4:'9', 5:'a', 6:'8', 7:'7', 8:'7', 9:'8', 10:'b', 11:'c', 12:'8', 13:'7'
        # Exact LED pixels in orig:
        # Bay L0: (4,10)=9, (5,10)=a  | Bay R0: (10,10)=b, (11,10)=c
        # Bay L1: (4,14)=b, (5,14)=c  | Bay R1: (10,14)=9, (11,14)=a
        # Bay L2: (4,18)=9, (5,18)=a  | Bay R2: (10,18)=d, (11,18)=e

        # 1) Green heartbeat ripple across L0 (y=10), R1 (y=14), L2 (y=18)
        grn_bays = [(4, 5, 10, 0), (10, 11, 14, 3), (4, 5, 18, 5)]
        for x0, x1, y, ph in grn_bays:
            st = (f + ph) % 8
            if st in (1, 2):
                px[x0, y] = c_cyn_hi if st == 1 else c_grn_hi
                px[x1, y] = c_grn_hi
            elif st == 5:
                px[x0, y] = c_grn_lo
                px[x1, y] = c_off
            else:
                px[x0, y] = c_grn_hi
                px[x1, y] = c_grn_lo

        # 2) Cyan network I/O packet ping-pong on R0 (10..11, 10) and L1 (4..5, 14)
        if f % 2 == 1:
            px[10, 10], px[11, 10] = c_cyn_hi, c_cyn_lo
            px[4, 14], px[5, 14] = c_cyn_lo, c_off
            if f in (3, 7):
                px[9, 10] = c_cyn_lo
        else:
            px[10, 10], px[11, 10] = c_off, c_cyn_lo
            px[4, 14], px[5, 14] = c_cyn_hi, c_cyn_lo
            if f in (2, 6):
                px[6, 14] = c_cyn_lo

        # 3) Amber disk warning bay R2 (10..11, 18) double-pulse
        if f in (1, 3):
            px[10, 18], px[11, 18] = c_cyn_hi, c_amb_hi
        elif f in (4, 5):
            px[10, 18], px[11, 18] = c_amb_lo, c_off
        else:
            px[10, 18], px[11, 18] = c_amb_hi, c_amb_lo

        # 4) Lower drive bay read-head indicator sweeping y=25 (x=4..11)
        head_x = 4 + f  # f=1..7 -> x=5..11
        px[head_x, 25] = c_cyn_lo if f % 2 == 0 else c_grn_lo

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [13] sf_station__sf-vending (16x32, 8f)
# ---------------------------------------------------------------------------
def anim_sf_vending(orig: Image.Image, N: int) -> list[Image.Image]:
    opx = orig.load()

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # 1) Left vertical neon strip (x=1, y=7..27) smooth traveling bright pulse
        crest_y = 7.0 + 21.0 * t
        for y in range(7, 28):
            d = min(abs(y - crest_y), abs(y - (crest_y - 21.0)), abs(y - (crest_y + 21.0)))
            if d < 1.6:
                px[1, y] = hex_to_rgba("#ffee86")
            elif d < 5.5:
                px[1, y] = hex_to_rgba("#f09a40")
            else:
                px[1, y] = hex_to_rgba("#b85a1c")

        # 2) 3 selection buttons at x=12, y in (10, 12, 14) sequential highlight
        active_btn = (f // 2) % 3
        btn_ys = [10, 12, 14]
        btn_base = ["#2cb0cc", "#f09a40", "#b85a1c"]
        for idx, by in enumerate(btn_ys):
            if idx == active_btn:
                px[12, by] = hex_to_rgba("#ffee86" if f % 2 == 0 else "#a0ecf6")
            else:
                px[12, by] = hex_to_rgba(btn_base[idx])

        # 3) Showcase top lamp shimmer (y=9, x=4..9) + glass sheen across shelf bg
        sheen_x = 3 + f
        for x in range(4, 10):
            px[x, 9] = hex_to_rgba("#2cb0cc" if x == sheen_x else "#a0ecf6")
        for y in range(10, 16):
            for x in range(4, 10):
                hx = rgba_to_hex(opx[x, y])
                if hx in ("#365c88", "#264268") and (x + y - 9) == f + 3:
                    px[x, y] = hex_to_rgba("#5b6c88")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [14] cyberpunk_city__cp-v1-in-cryo-med-pod (32x48, 8f)
# ---------------------------------------------------------------------------
def anim_cryo_med_pod(orig: Image.Image, N: int) -> list[Image.Image]:
    opx = orig.load()

    # Rising cryo bubbles inside x=11..21, y=10..26 (passing behind horizontal bars y=15, 22)
    bubbles = [
        (13, 25, 2),  # (x, start_y, speed_per_frame)
        (18, 21, 2),
        (15, 17, 2),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Smooth vertical cooling energy wave inside cryo glass (x=8..23, y=9..27)
        wave_y = 27.0 - 18.0 * t
        for y in range(9, 28):
            if y in (15, 22):
                continue  # preserve horizontal containment ribs
            d_wave = abs(y - wave_y)
            for x in range(8, 24):
                hx = rgba_to_hex(opx[x, y])
                if hx == "#9cc8ec" and x == 9:
                    # Shimmer vertical glass reflection
                    if d_wave <= 1.8:
                        px[x, y] = hex_to_rgba("#c8daf5")
                elif hx == "#689cd0":
                    if d_wave <= 1.8:
                        px[x, y] = hex_to_rgba("#9cc8ec")
                    elif math.sin(ang) < -0.5:
                        px[x, y] = hex_to_rgba("#29acca")
                elif hx == "#1d809a":
                    if d_wave <= 1.5:
                        px[x, y] = hex_to_rgba("#29acca")
                elif hx == "#155b70":
                    if d_wave <= 1.2 and 9 <= x <= 22:
                        px[x, y] = hex_to_rgba("#1d809a")

        # 2) Rising micro-bubbles (skip ribs y=15, 22)
        for bx, sy, spd in bubbles:
            by = 10 + ((sy - 10 - f * spd) % 16)
            sx = bx + (1 if (f // 2 + bx) % 2 == 0 else 0)
            if by not in (15, 22):
                px[sx, by] = hex_to_rgba("#c8daf5" if by <= 16 else "#4dd4ec")

        # 3) Lower biometric vitals bars (y=37 cyan x=8..16, y=39 amber x=8..16) + status LEDs (21,37)&(23,37)
        cyn_len = 8 + round(math.sin(ang) * 1.0)  # 7..9
        amb_len = 6 + round(math.cos(ang) * 1.0)  # 5..7
        scan_x = 8 + f  # ECG cursor dot x=9..15
        for x in range(8, 17):
            px[x, 37] = hex_to_rgba("#4dd4ec" if (x - 8) < cyn_len else "#14244c")
            px[x, 39] = hex_to_rgba("#d4a926" if (x - 8) < amb_len else "#14244c")
        if scan_x < 8 + cyn_len:
            px[scan_x, 37] = hex_to_rgba("#c8daf5")

        if f in (2, 3, 6, 7):
            px[21, 37] = hex_to_rgba("#3ec24b" if f < 5 else "#155b70")
            px[23, 37] = hex_to_rgba("#4dd4ec" if f % 2 == 0 else "#155b70")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [15] sf_station__sf-ogv2-stasis-pod (32x48, 8f)
# ---------------------------------------------------------------------------
def anim_sf_stasis_pod(orig: Image.Image, N: int) -> list[Image.Image]:
    opx = orig.load()

    # Original tank bubbles to relocate smoothly upward so f=1..7 have continuous rising streams!
    orig_bubbles = [
        # Left stream: (10,25) -> (11,19) -> (11,14)
        ((10, 25), "#fcfaf4", "#6cbca0"),
        ((11, 19), "#c4e0e4", "#6cbca0"),
        # Right stream: (20,28) -> (19,23) -> (18,16)
        ((20, 28), "#a4dcc0", "#3c9888"),
        ((19, 23), "#fcfaf4", "#6cbca0"),
        ((18, 16), "#fcfaf4", "#a4dcc0"),
    ]

    left_stream = [(10, 30), (10, 28), (10, 25), (10, 22), (11, 19), (11, 17), (11, 15), (11, 14)]
    right_stream = [(20, 30), (20, 28), (20, 26), (19, 23), (19, 21), (19, 19), (18, 16), (18, 14)]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Restore fluid behind original bubble pixels first
        for (bx, by), _, bg_hx in orig_bubbles:
            px[bx, by] = hex_to_rgba(bg_hx)

        # 2) Zero-G bio-specimen subtle 1px suspension float on frames 3, 4, 5 (x=12..18, y=16..26)
        if f in (3, 4, 5):
            # Shift specimen silhouette 1px up inside x=12..18, y=17..26
            spec_cols = {"#144a50", "#0c2a34", "#f8eca0", "#e09aa8"}
            saved = {}
            for y in range(17, 27):
                for x in range(12, 19):
                    hx = rgba_to_hex(opx[x, y])
                    if hx in spec_cols:
                        saved[(x, y)] = opx[x, y]
                        px[x, y] = hex_to_rgba("#6cbca0" if y <= 25 else "#20706c")
            for (sx, sy), scol in saved.items():
                px[sx, sy - 1] = scol

        # Bio-specimen glowing eye/core gentle pulse
        eye_y = 19 if f in (3, 4, 5) else 20
        if f in (2, 6):
            px[14, eye_y] = hex_to_rgba("#fcfaf4")

        # 3) Rising bubble streams (2 bubbles per side, spaced by 4 steps -> seamless 8f loop)
        for offset in (0, 4):
            lx, ly = left_stream[(2 + f + offset) % 8]
            rx, ry = right_stream[(1 + f + offset) % 8]
            px[lx, ly] = hex_to_rgba("#fcfaf4" if ly <= 22 else "#c4e0e4")
            px[rx, ry] = hex_to_rgba("#fcfaf4" if ry <= 23 else "#a4dcc0")

        # 4) Top dome status lights (y=9: left x=9..10 amber, right x=21..22 green)
        if f in (1, 2, 5, 6):
            px[9, 9] = hex_to_rgba("#fcfaf4" if f in (1, 5) else "#e8a448")
            px[21, 9] = hex_to_rgba("#a4dcc0" if f in (2, 6) else "#3c9888")

        # 5) Base console scrolling green ECG waveform (x=11..16, y=38..40) + 5 LEDs at y=42
        for y in range(38, 41):
            for x in range(11, 17):
                px[x, y] = hex_to_rgba("#1a1226")
        for x in range(11, 17):
            phase = (x - 11 - f) % 6
            if phase == 2:
                wy, wc = 38, "#a4d468"
            elif phase == 3:
                wy, wc = 40, "#4b8c3c"
            else:
                wy, wc = 39, "#73b83e"
            px[x, wy] = hex_to_rgba(wc)

        leds_x = [11, 13, 15, 18, 20]
        leds_base = ["#73b83e", "#6cbca0", "#a4dcc0", "#e8a448", "#f6cc7c"]
        active_led = f % 5
        for idx, lx in enumerate(leds_x):
            px[lx, 42] = hex_to_rgba("#fcfaf4" if idx == active_led else leds_base[idx])

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [16] sf_station__sf-reactor (32x32, 8f)
# ---------------------------------------------------------------------------
def anim_sf_reactor(orig: Image.Image, N: int) -> list[Image.Image]:
    opx = orig.load()

    c_wht = hex_to_rgba("#ffffff")
    c_ice = hex_to_rgba("#a0ecf6")
    c_cyn = hex_to_rgba("#2cb0cc")
    c_amb_hi = hex_to_rgba("#f09a40")
    c_amb_md = hex_to_rgba("#b85a1c")
    c_amb_lo = hex_to_rgba("#8a4626")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        pulse = math.sin(ang)  # -1..+1
        fr = orig.copy()
        px = fr.load()

        # 1) Top glowing cyan reactor core window (x=11..20, y=4..7) plasma breathing
        wht_rx = 1.6 + 1.8 * max(0.0, pulse)
        ice_rx = 3.4 + 1.5 * pulse
        for y in range(4, 8):
            for x in range(11, 21):
                hx = rgba_to_hex(opx[x, y])
                if hx in ("#2cb0cc", "#a0ecf6", "#ffffff"):
                    d = math.hypot((x - 15.5) * 0.85, (y - 5.6) * 1.45)
                    if d <= wht_rx:
                        px[x, y] = c_wht
                    elif d <= ice_rx:
                        px[x, y] = c_ice
                    else:
                        px[x, y] = c_cyn

        # Subtle core glow peeking into central vent slit (x=14..19, y=17) on peak surge
        if pulse > 0.35:
            for x in range(14, 20):
                px[x, 17] = c_cyn if (15 <= x <= 18 and pulse > 0.75) else hex_to_rgba("#4f5f7a")

        # 2) Vertical copper coolant pipes (x=3..4 and x=6..7, y=12..22) downward thermal pulse
        pipe_pulse_y = 12.0 + 11.0 * t
        for y in range(12, 23):
            if y == 19:
                continue  # pipe joint ring
            dy = min(abs(y - pipe_pulse_y), abs(y - (pipe_pulse_y - 11.0)))
            for px_l, px_r in ((3, 4), (6, 7)):
                if dy < 1.6:
                    px[px_l, y] = c_amb_hi
                    px[px_r, y] = c_amb_md
                else:
                    px[px_l, y] = c_amb_md
                    px[px_r, y] = c_amb_lo

        # 3) Horizontal plasma/coolant manifold ring (y=23..25, x=2..29) rightward surge
        surge_x = 2.0 + 28.0 * t
        for x in range(2, 30):
            if x in (13, 21):
                continue  # dark metal clamps
            dx = min(abs(x - surge_x), abs(x - (surge_x - 28.0)), abs(x - (surge_x + 28.0)))
            for y in (23, 24):
                hx = rgba_to_hex(opx[x, y])
                if hx in ("#f09a40", "#b85a1c", "#8a4626"):
                    if dx < 2.2:
                        px[x, y] = c_wht if (y == 23 and dx < 1.1) else c_amb_hi
                    elif dx > 9.0 and x < 26:
                        px[x, y] = c_amb_md
                    else:
                        px[x, y] = opx[x, y]

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [17] wasteland_ruins__wl-ogv2-mutant-specimen-vat (32x48, 8f)
# ---------------------------------------------------------------------------
def anim_mutant_specimen_vat(orig: Image.Image, N: int) -> list[Image.Image]:
    opx = orig.load()

    # Original scattered vat bubbles (#eef2f2) outside x=10 glass reflection bar
    orig_bubbles = [
        ((19, 15), "#73b83e"),
        ((11, 16), "#3c9858"),
        ((20, 21), "#3c9858"),
        ((19, 22), "#73b83e"),
        ((11, 27), "#3c9858"),
        ((18, 28), "#73b83e"),
        ((13, 31), "#73b83e"),
    ]
    left_bstream = [(13, 33), (13, 31), (12, 29), (11, 27), (11, 24), (11, 21), (11, 18), (11, 16)]
    right_bstream = [(19, 32), (18, 28), (19, 25), (19, 22), (20, 21), (20, 19), (19, 17), (19, 15)]

    tendril_cols = {"#701c2c", "#942c30", "#6a3050"}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Clear original scattered bubbles to fluid green
        for (bx, by), bg_hx in orig_bubbles:
            px[bx, by] = hex_to_rgba(bg_hx)

        # 2) Undulate mutant lower tendrils (y=26..32, x=11..20)
        sway_sign = 1 if f in (1, 2, 3) else (-1 if f in (5, 6, 7) else 0)
        if sway_sign != 0:
            saved_t = []
            for y in range(26, 33):
                for x in range(11, 21):
                    hx = rgba_to_hex(opx[x, y])
                    if hx in tendril_cols:
                        saved_t.append((x, y, opx[x, y]))
                        px[x, y] = hex_to_rgba("#73b83e" if 12 <= x <= 19 else "#3c9858")
            for tx, ty, tcol in saved_t:
                # Center stalk x=15 stays pinned at top y=26..27, sways at tip y>=29
                dx = sway_sign if (ty >= 29 or tx != 15) else 0
                nx = max(11, min(20, tx + dx))
                px[nx, ty] = tcol

        # 3) Mutant eyes bio-pulse ((14,20), (17,21), (15,23)) + top lamp shimmer (y=12..13)
        if f in (3, 4):
            px[14, 20] = hex_to_rgba("#c47088")  # brief organic blink
            px[17, 21] = hex_to_rgba("#f8eca0")
        elif f in (1, 6):
            px[15, 23] = hex_to_rgba("#f8eca0")

        if f in (2, 5):
            for x in range(13, 19):
                px[x, 12] = hex_to_rgba("#eef2f2" if (x + f) % 2 == 0 else "#f8eca0")

        # 4) Rising fluorescent vat bubbles
        for off in (0, 4):
            lx, ly = left_bstream[(1 + f + off) % 8]
            rx, ry = right_bstream[(1 + f + off) % 8]
            px[lx, ly] = hex_to_rgba("#eef2f2")
            px[rx, ry] = hex_to_rgba("#eef2f2" if ry <= 22 else "#a4d468")

        # 5) Base console LEDs ((14,40) green, (16,40) red, (17,39) green) & toxic puddle shimmer
        if f % 2 == 1:
            px[16, 40] = hex_to_rgba("#f8eca0" if f == 3 else "#14121f")
            px[14, 40] = hex_to_rgba("#a4d468")
        else:
            px[16, 40] = hex_to_rgba("#b84434")
            px[17, 39] = hex_to_rgba("#a4d468")

        puddle_pts = [(28, 44), (29, 44), (29, 45), (30, 45)]
        px_pud = puddle_pts[f % len(puddle_pts)]
        px[px_pud[0], px_pud[1]] = hex_to_rgba("#a4d468" if f % 2 == 0 else "#68bc74")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [18] wasteland_ruins__wl-ogv2-rad-decon-arch (48x48, 8f @ 6fps)
# ---------------------------------------------------------------------------
def anim_rad_decon_arch(orig: Image.Image, N: int) -> list[Image.Image]:
    opx = orig.load()

    # Original 16 mist pixels inside arch doorway (x=16..31, y=19..29)
    mist_cols = [
        hex_to_rgba("#c4e0e4"),  # near nozzle bright
        hex_to_rgba("#a4dcc0"),  # upper-mid green-cyan
        hex_to_rgba("#86b8c8"),  # mid mist
        hex_to_rgba("#6cbca0"),  # lower-mid
        hex_to_rgba("#5490a8"),  # bottom dissipating
    ]
    orig_mist = []
    for y in range(19, 31):
        for x in range(16, 32):
            if opx[x, y][3] == 255:
                orig_mist.append((x, y))

    # Hose pixels along left column (x=6..10, y=14..26)
    hose_pts = []
    for y in range(26, 13, -1):
        for x in range(6, 11):
            if opx[x, y][3] == 255 and rgba_to_hex(opx[x, y]) in ("#3c9888", "#20706c"):
                hose_pts.append((x, y))

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Clear original mist droplets inside doorway (x=16..31, y=19..34)
        for y in range(19, 35):
            for x in range(16, 32):
                px[x, y] = (0, 0, 0, 0)

        # Downward spraying decon mist from 3 brass nozzles (x=18, 23, 29 at y=18)
        for idx, (mx, my) in enumerate(orig_mist):
            # Advance each droplet downward by 2px per frame wrapping cleanly in y=19..34 (span 16 = 2 * 8!)
            ny = 19 + ((my - 19 + f * 2) % 16)
            spread = 1 if ((ny + idx + f) % 5 == 0 and mx < 30) else (-1 if ((ny + idx) % 7 == 0 and mx > 17) else 0)
            nx = max(16, min(31, mx + spread))
            c_idx = min(4, (ny - 19) // 3)
            px[nx, ny] = mist_cols[c_idx]

        # Fresh pressurized jet puffs right beneath the 3 nozzles (y=19..20)
        for n_idx, nx in enumerate((18, 23, 29)):
            if (f + n_idx) % 2 == 1:
                px[nx, 19] = mist_cols[0]
                px[nx + (1 if f % 3 == 0 else 0), 20] = mist_cols[1]

        # 2) Top roof orange hazard beacon strobe (x=23..24, y=2..3)
        beacon = math.sin(ang)
        if beacon > 0.3:
            px[23, 2] = hex_to_rgba("#f8eca0")
            px[24, 2] = hex_to_rgba("#f8eca0")
            px[23, 3] = hex_to_rgba("#f6cc7c")
            px[24, 3] = hex_to_rgba("#f6cc7c")
        elif beacon < -0.25:
            px[23, 2] = hex_to_rgba("#aa8024")
            px[24, 2] = hex_to_rgba("#783420")
            px[23, 3] = hex_to_rgba("#783420")
            px[24, 3] = hex_to_rgba("#783420")

        # 3) Chemical feed hose upward pump pulse (x=6..10, y=26->14)
        pump_y = 26 - int(t * 13)
        for hx, hy in hose_pts:
            if abs(hy - pump_y) <= 1:
                px[hx, hy] = hex_to_rgba("#6cbca0")
            elif abs(hy - pump_y) <= 3:
                px[hx, hy] = hex_to_rgba("#3c9888")
            else:
                px[hx, hy] = hex_to_rgba("#20706c")

        # 4) Right Geiger counter dial needle jitter (x=39..42, y=22..25) & LEDs (38,28), (40,28)
        if f in (2, 3, 6):
            for y in range(22, 26):
                for x in range(39, 43):
                    px[x, y] = hex_to_rgba("#f2e8c4")
            px[39, 22] = hex_to_rgba("#3c9858")
            # Deflected needle
            needle = [(40, 25), (41, 24), (41, 23), (41, 22)] if f == 6 else [(40, 25), (41, 24), (42, 24), (42, 23)]
            for gx, gy in needle:
                px[gx, gy] = hex_to_rgba("#b84434")

        if f % 2 == 1:
            px[38, 28] = hex_to_rgba("#a4dcc0")
            px[40, 28] = hex_to_rgba("#783420")
        else:
            px[38, 28] = hex_to_rgba("#3c9858")
            px[40, 28] = hex_to_rgba("#b84434")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [19] cyberpunk_city__cp-v1-bld-holo-obelisk-tower (64x128, 8f)
# ---------------------------------------------------------------------------
def anim_holo_obelisk_tower(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Collect exact pixel coordinates of the two giant orbital holo rings!
    # Upper Cyan Ring (y=40..53): exclude tower body x=13..50 EXCEPT front arc y=50..53!
    cyan_ring_cols = {"#1e3a6c", "#2c548e", "#4274b0", "#689cd0", "#c8daf5"}
    cyan_ring_pts = []
    for y in range(40, 54):
        for x in range(4, 60):
            if 13 <= x <= 50 and y < 50:
                continue
            if opx[x, y][3] == 255 and rgba_to_hex(opx[x, y]) in cyan_ring_cols:
                # Skip side neon strip on tower at x=15 (y=53) if part of tower
                if y == 53 and (x <= 17 or x >= 46):
                    continue
                cyan_ring_pts.append((x, y))

    cyan_ramp = [
        hex_to_rgba("#1e3a6c"),
        hex_to_rgba("#2c548e"),
        hex_to_rgba("#4274b0"),
        hex_to_rgba("#689cd0"),
        hex_to_rgba("#c8daf5"),
    ]

    # Lower Magenta Ring (y=70..83): exclude tower body x=13..50 EXCEPT front arc y=80..83!
    pink_ring_cols = {"#8a1ca0", "#b828ce", "#e43ef2", "#ff6eff", "#d7e1f6"}
    pink_ring_pts = []
    for y in range(70, 84):
        for x in range(4, 60):
            if 13 <= x <= 50 and y < 80:
                continue
            if opx[x, y][3] == 255 and rgba_to_hex(opx[x, y]) in pink_ring_cols:
                if y == 83 and (x <= 17 or x >= 46):
                    continue
                pink_ring_pts.append((x, y))

    pink_ramp = [
        hex_to_rgba("#8a1ca0"),
        hex_to_rgba("#b828ce"),
        hex_to_rgba("#e43ef2"),
        hex_to_rgba("#ff6eff"),
        hex_to_rgba("#d7e1f6"),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Counter-rotating Orbital Holo Rings!
        # Upper Cyan Ring spins clockwise (3 bright data segments around ellipse center (31.5, 46.5))
        for x, y in cyan_ring_pts:
            theta = math.atan2((y - 46.5) * 3.8, x - 31.5)
            # Front arc (y >= 49) naturally stays brighter than back wings (y <= 44)
            front_bias = 1.0 if y >= 49 else (-0.6 if y <= 44 else 0.2)
            wave = math.cos(3.0 * (theta - ang))
            val = 2.1 + front_bias + 1.45 * wave
            idx = max(0, min(4, int(round(val))))
            px[x, y] = cyan_ramp[idx]

        # Lower Magenta Ring spins counter-clockwise (3 bright data segments around (31.5, 76.5))
        for x, y in pink_ring_pts:
            theta = math.atan2((y - 76.5) * 3.8, x - 31.5)
            front_bias = 1.0 if y >= 79 else (-0.6 if y <= 74 else 0.2)
            wave = math.cos(3.0 * (theta + ang))
            val = 2.1 + front_bias + 1.45 * wave
            idx = max(0, min(4, int(round(val))))
            px[x, y] = pink_ramp[idx]

        # 2) Central Vertical Energy Conduit (x=31..32, y=43..92) upward surge packets
        for y in range(43, 93):
            # Preserve dark mullions and front holo rings (y=50..53, 80..83)
            if y in (48, 60, 72, 84) or (50 <= y <= 53) or (80 <= y <= 83):
                continue
            for x in (31, 32):
                hx = rgba_to_hex(opx[x, y])
                if hx in ("#29acca", "#4dd4ec"):
                    # Upward traveling wave with period 16px (2px/frame * 8f = 16px!)
                    phase = (y + f * 2) % 16
                    if phase in (0, 1):
                        px[x, y] = hex_to_rgba("#c8daf5")
                    elif phase in (2, 3, 4):
                        px[x, y] = hex_to_rgba("#4dd4ec")
                    else:
                        px[x, y] = hex_to_rgba("#29acca")

        # 3) Megacorp Gold/Magenta Diamond Emblem (y=33..43, x=26..36) core pulse
        dia_pulse = math.sin(ang)
        for y in range(33, 44):
            for x in range(26, 37):
                hx = rgba_to_hex(opx[x, y])
                if hx == "#ff6eff":
                    d = abs(x - 31) + abs(y - 38)
                    if dia_pulse > 0.35 and d <= 1:
                        px[x, y] = hex_to_rgba("#d7e1f6")
                    elif dia_pulse < -0.4 and d >= 2:
                        px[x, y] = hex_to_rgba("#e43ef2")
                elif hx == "#f1cd41" and dia_pulse > 0.6 and (x + y + f) % 2 == 0:
                    px[x, y] = hex_to_rgba("#c8daf5")

        # 4) Vertical Side Neon Strips (x=15 cyan, x=48 magenta, y=30..95 outside ring overlaps)
        for y in range(30, 96):
            if (49 <= y <= 53) or (79 <= y <= 83):
                continue
            if rgba_to_hex(opx[15, y]) in ("#1e3a6c", "#4274b0", "#689cd0"):
                ph_l = (y - f * 2) % 16
                px[15, y] = hex_to_rgba("#c8daf5" if ph_l < 2 else ("#689cd0" if ph_l < 7 else "#4274b0"))
            if rgba_to_hex(opx[48, y]) in ("#8a1ca0", "#e43ef2", "#ff6eff"):
                ph_r = (y + f * 2) % 16
                px[48, y] = hex_to_rgba("#d7e1f6" if ph_r < 2 else ("#ff6eff" if ph_r < 7 else "#e43ef2"))

        # 5) Rooftop Aircraft Warning Beacon (23,4), Holo Emitter (30..33, 2..3), Mini-Billboards (y=12..15), Bollards (y=110)
        px[23, 4] = hex_to_rgba("#f55164" if f in (1, 2, 5, 6) else "#68668e")
        for x in range(30, 34):
            px[x, 2] = hex_to_rgba("#c8daf5" if (x + f) % 2 == 0 else "#4dd4ec")
            px[x, 3] = hex_to_rgba("#9cc8ec" if f % 2 == 0 else "#689cd0")

        # Rooftop mini-screens scanline
        scan_ry = 12 + (f % 4)
        for x in range(24, 30):
            px[x, scan_ry] = hex_to_rgba("#689cd0")
        for x in range(34, 40):
            px[x, 15 - (f % 4)] = hex_to_rgba("#ff6eff")

        # Entrance bollards at y=110: (9,110),(10,110) and (53,110),(54,110)
        if f in (3, 4):
            px[9, 110] = px[10, 110] = hex_to_rgba("#d7e1f6")
            px[53, 110] = px[54, 110] = hex_to_rgba("#d7e1f6")
        elif f in (6, 7):
            px[9, 110] = px[10, 110] = hex_to_rgba("#b828ce")
            px[53, 110] = px[54, 110] = hex_to_rgba("#b828ce")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# Dispatcher & Safety Sanitizer
# ---------------------------------------------------------------------------
HANDLERS = {
    "cyberpunk_city__cp-v1-prop-holo-koi-fountain": anim_holo_koi_fountain,
    "cyberpunk_city__cp-v1-prop-steam-manhole": anim_steam_manhole,
    "wasteland_ruins__wl-ogv2-solar-wind-rig": anim_solar_wind_rig,
    "wasteland_ruins__wl-ogv2-drum-stove-camp": anim_drum_stove_camp,
    "cyberpunk_city__cp-v1-nat-neon-sakura-tree": anim_neon_sakura_tree,
    "cyberpunk_city__cp-v1-prop-crosswalk-signal": anim_crosswalk_signal,
    "cyberpunk_city__cp-v1-prop-holo-ad-totem-cyan": anim_holo_totem_cyan,
    "cyberpunk_city__cp-v1-prop-holo-ad-totem-pink": anim_holo_totem_pink,
    "cyberpunk_city__cp-v1-prop-vending-trio": anim_vending_trio,
    "cyberpunk_city__cp-v1-prop-yatai-ramen-stall": anim_yatai_ramen_stall,
    "sf_station__sf-alarm": anim_sf_alarm,
    "sf_station__sf-neon-sign-tower": anim_sf_neon_sign_tower,
    "sf_station__sf-server-rack": anim_sf_server_rack,
    "sf_station__sf-vending": anim_sf_vending,
    "cyberpunk_city__cp-v1-in-cryo-med-pod": anim_cryo_med_pod,
    "sf_station__sf-ogv2-stasis-pod": anim_sf_stasis_pod,
    "sf_station__sf-reactor": anim_sf_reactor,
    "wasteland_ruins__wl-ogv2-mutant-specimen-vat": anim_mutant_specimen_vat,
    "wasteland_ruins__wl-ogv2-rad-decon-arch": anim_rad_decon_arch,
    "cyberpunk_city__cp-v1-bld-holo-obelisk-tower": anim_holo_obelisk_tower,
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
                    or_, og, ob, oa = opx[x, y]
                    if oa == 255 and (or_, og, ob) == (0, 0, 0):
                        px[x, y] = (0, 0, 0, 255)
                    else:
                        px[x, y] = (11, 14, 21, 255)
                else:
                    px[x, y] = (r, g, b, 255)
    return fr


def main():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    items = manifest["items"]
    strips_dir = ROOT / "strips"
    strips_dir.mkdir(parents=True, exist_ok=True)

    for idx, it in enumerate(items):
        slug = it["slug"]
        N = it["frames"]
        orig = Image.open(it["origPng"]).convert("RGBA")
        W, H = orig.size

        if slug not in HANDLERS:
            raise KeyError(f"Missing animation handler for {slug}")

        frames = HANDLERS[slug](orig, N)
        assert len(frames) == N, f"{slug}: expected {N} frames, got {len(frames)}"

        # Frame 0 MUST be byte-for-byte identical to origPng
        frames[0] = orig.copy()
        for fi in range(1, N):
            frames[fi] = sanitize_frame(frames[fi], orig)

        strip = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
        for fi, fr in enumerate(frames):
            strip.paste(fr, (fi * W, 0))

        out_path = Path(it["stripPng"])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        strip.save(out_path, "PNG")
        print(f"[{idx+1:02d}/{len(items):02d}] Generated {out_path.name} ({W*N}x{H}, {N}f)")


if __name__ == "__main__":
    main()
