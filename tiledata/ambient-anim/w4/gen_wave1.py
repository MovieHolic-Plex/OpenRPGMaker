#!/usr/bin/env python3
"""
Carbon Pixel-Art Animator — Worker W4 (현대 도시 · 캠퍼스, Wave 1 — 19종)
Generates horizontal N-frame RGBA strips for tiledata/ambient-anim/w4/wave1_manifest.json.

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
MANIFEST = HERE / "wave1_manifest.json"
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
# 0. modern_campus__mc-fountain (48x48, 12f) — 분수(둥근 화강암 수반)
# ==============================================================================
def anim_mc_fountain(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()
    c_deep = hex_rgba("#164d75")
    c_dark = hex_rgba("#287ea8")
    c_mid = hex_rgba("#4f80d6")
    c_lt = hex_rgba("#7b9cf7")
    c_foam = hex_rgba("#f6f1fc")
    water_ramp = [c_dark, c_mid, c_lt, c_foam]
    water_hex = {"#164d75", "#287ea8", "#4f80d6", "#7b9cf7", "#f6f1fc"}
    jet_hex = {"#4f80d6", "#7b9cf7", "#f6f1fc"}

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Central conical water jet surging upward (y=1..17, x=17..30)
        for y in range(1, 18):
            for x in range(17, 31):
                hx = px_hex(opx[x, y])
                if hx in jet_hex:
                    # Upward-traveling foam crests (2 waves per 12f)
                    w = math.sin(y * 0.75 + phase * 2.0 + abs(x - 23.5) * 0.35)
                    base_u = 0.72 if hx == "#f6f1fc" else (0.58 if hx == "#7b9cf7" else 0.38)
                    u = base_u + 0.30 * w
                    put(px, W, H, x, y, ramp_pick(water_ramp, u), vtiles)

        # Crest tip bob at top of jet (x=23..24, y=0..2)
        crest = math.sin(phase * 2.0)
        if crest > 0.35:
            put(px, W, H, 23, 0, c_foam if crest > 0.75 else c_lt, vtiles)
            put(px, W, H, 24, 1, c_foam, vtiles)
        elif crest < -0.35:
            put(px, W, H, 24, 1, (0, 0, 0, 0), vtiles)
            put(px, W, H, 23, 2, c_foam, vtiles)

        # Symmetric falling parabolic droplets on left & right of cone (2 droplets per side)
        left_arc = [(21, 4), (20, 6), (19, 8), (18, 10), (17, 12), (16, 15)]
        right_arc = [(26, 4), (27, 6), (28, 8), (29, 10), (30, 12), (31, 15)]
        # Clear orig static droplets at (22,4) & (25,4) on non-zero frames to animate cleanly
        if f % 6 != 0:
            if px_hex(opx[25, 4]) == "#f6f1fc":
                put(px, W, H, 25, 4, (0, 0, 0, 0), vtiles)
        d_idx1 = f % 6
        d_idx2 = (f + 3) % 6
        lx1, ly1 = left_arc[d_idx1]
        rx2, ry2 = right_arc[d_idx2]
        if px_hex(opx[lx1, ly1]) == "":
            put(px, W, H, lx1, ly1, c_foam if d_idx1 < 3 else c_lt, vtiles)
        if px_hex(opx[rx2, ry2]) == "":
            put(px, W, H, rx2, ry2, c_foam if d_idx2 < 3 else c_lt, vtiles)
        # Splash foam at landing (y=16..17)
        if d_idx1 == 5:
            put(px, W, H, 16, 16, c_foam, vtiles)
            put(px, W, H, 17, 16, c_lt, vtiles)
        if d_idx2 == 5:
            put(px, W, H, 31, 16, c_foam, vtiles)
            put(px, W, H, 30, 16, c_lt, vtiles)

        # 2) Concentric elliptical ripples in granite basin (y=18..35)
        pool_outer_ramp = [c_deep, c_dark, c_mid, c_lt]
        for y in range(18, 36):
            for x in range(6, 42):
                # Keep central stone pedestal untouched (x=21..26, y=18..27)
                if 21 <= x <= 26 and 18 <= y <= 27:
                    continue
                hx = px_hex(opx[x, y])
                if hx not in water_hex:
                    continue
                dx = (x - 23.5) / 1.72
                dy = (y - 26.5) / 1.0
                r_ell = math.hypot(dx, dy)
                # Combine 2x radial wave with subtle 1x angular shimmer for 12/12 unique frames
                ang = math.atan2(dy, dx)
                rip = 0.80 * math.sin(r_ell * 1.45 - phase * 2.0) + 0.20 * math.sin(ang * 2.0 - phase)
                if r_ell < 5.4:
                    # Inner splash zone right under cone allows white foam highlights
                    base_u = {
                        "#164d75": 0.14, "#287ea8": 0.28, "#4f80d6": 0.50,
                        "#7b9cf7": 0.72, "#f6f1fc": 0.88,
                    }[hx]
                    u = base_u + 0.28 * rip
                    put(px, W, H, x, y, ramp_pick(water_ramp, u), vtiles)
                else:
                    # Outer basin uses deep/dark/mid/light blue ramp (matches f=0 density seamlessly!)
                    base_u = {
                        "#164d75": 0.16, "#287ea8": 0.36, "#4f80d6": 0.62,
                        "#7b9cf7": 0.86, "#f6f1fc": 0.92,
                    }[hx]
                    u = base_u + 0.24 * rip
                    put(px, W, H, x, y, ramp_pick(pool_outer_ramp, u), vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 1. modern_city__mc-in-r13-jumbo-dept-fountain (48x64, 12f) — 아트리움 분수
# ==============================================================================
def anim_dept_fountain(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()
    c_dark = hex_rgba("#3c80b2")
    c_mid = hex_rgba("#60b0d6")
    c_lt = hex_rgba("#b2e2f4")
    c_pale = hex_rgba("#e2f4fa")
    c_foam = hex_rgba("#f4f6f8")
    c_gold = hex_rgba("#e8c45c")
    pool_ramp = [c_dark, c_mid, c_lt, c_pale, c_foam]
    arc_hex = {"#b2e2f4", "#e2f4fa", "#f4f6f8"}
    water_hex = {"#3c80b2", "#60b0d6", "#b2e2f4", "#e2f4fa", "#f4f6f8"}

    # Collect outer parabolic arc pixels (outside bowls)
    arc_pixels = []
    for y in range(12, 45):
        for x in range(W):
            hx = px_hex(opx[x, y])
            if hx in arc_hex:
                # Exclude pixels inside middle bowl water (y=20..25, 13<=x<=34) or lower pool interior
                in_mid_bowl = (20 <= y <= 25 and 13 <= x <= 34)
                in_low_pool = (y >= 35 and 6 <= x <= 41)
                if not in_mid_bowl and not in_low_pool:
                    arc_pixels.append((x, y, hx))

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Parabolic water arcs streaming downward from upper tier to lower pool
        for x, y, hx in arc_pixels:
            # 3 pulses per 12 frames = period 4 frames downward along y
            s = math.sin((y * 0.85) - phase * 3.0 + (0.0 if x < 24 else 0.6))
            if s > 0.45:
                put(px, W, H, x, y, c_foam, vtiles)
            elif s > -0.15:
                put(px, W, H, x, y, c_pale, vtiles)
            elif s > -0.65:
                put(px, W, H, x, y, c_lt, vtiles)
            else:
                # Brief gap on outer mist droplets, or mid-blue on main arc
                if opx[x, max(0, y - 1)][3] == 0 and opx[x, min(H - 1, y + 1)][3] == 0:
                    put(px, W, H, x, y, (0, 0, 0, 0), vtiles)
                else:
                    put(px, W, H, x, y, c_mid, vtiles)

        # Secondary droplets dripping off middle bowl rim (x=13 & x=34, y=26..34)
        for side_x, ph_off in ((13, 0), (34, 3)):
            dy = 26 + ((f + ph_off) % 6) + ((f + ph_off) % 6) // 2
            if dy <= 33 and opx[side_x, dy][3] == 0:
                put(px, W, H, side_x, dy, c_pale if (f + ph_off) % 6 < 3 else c_lt, vtiles)

        # 2) Upper tier water shimmer (y=9..11, x=19..28) & Middle bowl ripples (y=20..25, x=13..34)
        for y in range(9, 26):
            for x in range(13, 35):
                hx = px_hex(opx[x, y])
                if hx == "#60b0d6":
                    r = abs(x - 23.5)
                    w = math.sin(r * 0.9 - phase * 2.0 + y * 0.3)
                    if w > 0.68:
                        put(px, W, H, x, y, c_pale, vtiles)
                    elif w > 0.35:
                        put(px, W, H, x, y, c_lt, vtiles)

        # 3) Lower pool concentric + splash-impact ripples (y=33..52, x=2..45)
        for y in range(33, 53):
            for x in range(2, 46):
                # Preserve central column (x=19..28, y=31..45) & wishing coins (#e8c45c)
                if 19 <= x <= 28 and y <= 45:
                    continue
                hx = px_hex(opx[x, y])
                if hx == "#e8c45c":
                    # Subtle underwater coin glint on 2 frames
                    if (f + x) % 12 in (3, 4):
                        put(px, W, H, x, y, c_foam, vtiles)
                    continue
                if hx not in water_hex:
                    continue
                # Primary concentric ring around center + left/right arc impact splashes at (4,41) & (43,41)
                r_center = math.hypot((x - 23.5) / 1.65, (y - 43.0) / 1.0)
                r_left = math.hypot(x - 5.0, y - 41.5)
                r_right = math.hypot(x - 42.0, y - 41.5)
                w_main = math.sin(r_center * 1.25 - phase * 2.0)
                w_imp = 0.0
                if r_left < 5.0:
                    w_imp = 0.45 * math.sin(r_left * 1.6 - phase * 3.0)
                elif r_right < 5.0:
                    w_imp = 0.45 * math.sin(r_right * 1.6 - phase * 3.0 + 0.6)
                base_u = {
                    "#3c80b2": 0.18,
                    "#60b0d6": 0.44,
                    "#b2e2f4": 0.70,
                    "#e2f4fa": 0.84,
                    "#f4f6f8": 0.94,
                }[hx]
                u = base_u + 0.24 * w_main + w_imp
                put(px, W, H, x, y, ramp_pick(pool_ramp, u), vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 2. modern_city__mc-prop-fountain-a (64x64, 12f) — 광장 분수
# ==============================================================================
def anim_plaza_fountain(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()
    c_deep = hex_rgba("#17373c")
    c_dark = hex_rgba("#265359")
    c_mid = hex_rgba("#326c72")
    c_lt = hex_rgba("#3f858a")
    c_foam = hex_rgba("#f1f3f3")
    water_ramp = [c_deep, c_dark, c_mid, c_lt, c_foam]
    water_hex = {"#17373c", "#265359", "#326c72", "#3f858a"}

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Top central geyser spout (y=5..19, x=24..39)
        for y in range(5, 20):
            for x in range(24, 40):
                hx = px_hex(opx[x, y])
                if hx in ("#265359", "#326c72", "#3f858a", "#f1f3f3"):
                    # Upward surge near center x=30..31, outward spill on sides
                    dist_c = abs(x - 30.5)
                    w = math.sin(y * 0.85 + phase * 2.0 - dist_c * 0.35)
                    if y <= 10:
                        if w > 0.55:
                            put(px, W, H, x, y, c_foam, vtiles)
                        elif w > -0.15:
                            put(px, W, H, x, y, c_lt, vtiles)
                        else:
                            put(px, W, H, x, y, c_mid, vtiles)
                    else:
                        # Upper basin water
                        base_u = {"#265359": 0.32, "#326c72": 0.52, "#3f858a": 0.74, "#f1f3f3": 0.90}[hx]
                        u = base_u + 0.22 * w
                        put(px, W, H, x, y, ramp_pick(water_ramp[:4] + [c_foam], min(0.92, u)), vtiles)

        # 2) Left & Right vertical waterfall columns (x=19..21 and x=41..43, y=20..38)
        for col_xs, ph_shift in (((19, 20, 21), 0.0), ((41, 42, 43), 0.8)):
            for y in range(20, 39):
                for ix, x in enumerate(col_xs):
                    hx = px_hex(opx[x, y])
                    if hx in water_hex:
                        # Fast downward falling streak (3 cycles per 12f = period 4)
                        fall = math.sin(y * 0.95 - phase * 3.0 + ph_shift + (0.4 if ix == 1 else 0.0))
                        if ix == 1 and fall > 0.62:
                            put(px, W, H, x, y, c_foam, vtiles)
                        elif fall > 0.15:
                            put(px, W, H, x, y, c_lt, vtiles)
                        elif fall > -0.45:
                            put(px, W, H, x, y, c_mid, vtiles)
                        else:
                            put(px, W, H, x, y, c_dark, vtiles)

        # 3) Lower main basin water & dual waterfall splash rings (y=26..51, x=8..55)
        for y in range(26, 52):
            for x in range(8, 56):
                # Skip waterfall columns already animated & central stone pillar (x=27..35, y=22..47)
                if (19 <= x <= 21 and y <= 38) or (41 <= x <= 43 and y <= 38):
                    continue
                if 27 <= x <= 35 and y <= 47:
                    continue
                hx = px_hex(opx[x, y])
                if hx not in water_hex:
                    continue
                d_left = math.hypot((x - 20.5) / 1.35, (y - 38.0) / 1.0)
                d_right = math.hypot((x - 42.0) / 1.35, (y - 38.0) / 1.0)
                d_min = min(d_left, d_right)
                rip = math.sin(d_min * 1.25 - phase * 2.0)
                base_u = {"#17373c": 0.14, "#265359": 0.35, "#326c72": 0.56, "#3f858a": 0.76}[hx]
                amp = 0.30 if d_min < 5.0 else 0.18
                u = base_u + amp * rip
                # White foam crests right at the waterfall splash zone (d_min < 2.6)
                if d_min < 2.5 and rip > 0.55:
                    put(px, W, H, x, y, c_foam, vtiles)
                else:
                    put(px, W, H, x, y, ramp_pick([c_deep, c_dark, c_mid, c_lt], u), vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 3. modern_city__mc-in-ogv2-kr-bbq-table-4 (48x48, 12f) — 드럼통 숯불 삼겹살 4인석
# ==============================================================================
def anim_kr_bbq_table(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()
    ember_ramp = [
        hex_rgba("#641a30"),
        hex_rgba("#8e2a30"),
        hex_rgba("#b84434"),
        hex_rgba("#d86a44"),
        hex_rgba("#e8a448"),
        hex_rgba("#f6cc7c"),
        hex_rgba("#f8eca0"),
    ]
    ember_hex = {
        "#641a30", "#8e2a30", "#b84434", "#d86a44", "#c67832",
        "#d07a2c", "#e8a448", "#f6cc7c", "#f8eca0",
    }
    meat_hex = {"#e09aa8", "#c47088", "#ee9a6a", "#f2e8c4"}
    c_spark = hex_rgba("#fcfaf4")
    c_smoke_hi = hex_rgba("#f2eeea")
    c_smoke_mid = hex_rgba("#cdd2d0")
    c_smoke_lo = hex_rgba("#a8aeb0")
    c_smoke_dim = hex_rgba("#848a92")

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Charcoal embers & grill glow inside central grill pan (x=18..29, y=18..26)
        for y in range(18, 27):
            for x in range(18, 30):
                hx = px_hex(opx[x, y])
                if hx in ember_hex:
                    w = 0.6 * math.sin(x * 0.95 - y * 1.1 - phase * 2.0) + 0.4 * math.cos(x * 0.6 + y * 0.8 - phase * 3.0)
                    base_u = {
                        "#641a30": 0.15, "#8e2a30": 0.28, "#b84434": 0.42,
                        "#c67832": 0.50, "#d07a2c": 0.54, "#d86a44": 0.60,
                        "#e8a448": 0.72, "#f6cc7c": 0.82, "#f8eca0": 0.90,
                    }[hx]
                    u = base_u + 0.28 * w
                    put(px, W, H, x, y, ramp_pick(ember_ramp, u), vtiles)
                elif hx in ("#1a1226", "#30303f") and 19 <= x <= 28 and 19 <= y <= 25:
                    # Charcoal slot glowing up when ember wave passes
                    w = math.sin(x * 1.2 + y * 1.3 - phase * 2.0)
                    if w > 0.55:
                        put(px, W, H, x, y, hex_rgba("#8e2a30") if w < 0.8 else hex_rgba("#d86a44"), vtiles)
                elif hx in meat_hex:
                    # Subtle sizzling fat glints on pork belly strips
                    sizzle = math.sin(x * 1.7 - y * 1.9 + phase * 3.0)
                    if sizzle > 0.84:
                        put(px, W, H, x, y, hex_rgba("#f8eca0"), vtiles)

        # 2) Three small dancing charcoal flame tongues on grill (staggered 6f subcycles)
        flames = [
            (20, 20, 0),
            (24, 22, 2),
            (27, 20, 4),
        ]
        for fx0, fy0, off in flames:
            st = (f + off) % 6
            if st == 1:
                put(px, W, H, fx0, fy0, hex_rgba("#f8eca0"), vtiles)
                put(px, W, H, fx0, fy0 - 1, hex_rgba("#d86a44"), vtiles)
            elif st == 2:
                put(px, W, H, fx0, fy0, c_spark, vtiles)
                put(px, W, H, fx0, fy0 - 1, hex_rgba("#f6cc7c"), vtiles)
                put(px, W, H, fx0 + 1, fy0 - 2, hex_rgba("#d86a44"), vtiles)
            elif st == 3:
                put(px, W, H, fx0, fy0 - 1, hex_rgba("#e8a448"), vtiles)
                put(px, W, H, fx0, fy0 - 2, hex_rgba("#b84434"), vtiles)

        # 3) Rising savory BBQ smoke wisps above the grill (y=8..17, x=19..28)
        # Two staggered 12-frame wisp lifecycles rising cleanly and dissipating
        for base_x, start_f in ((21, 0), (25, 6), (23, 3)):
            age = (f - start_f) % N  # 0..11; skip age==0 on start_f==0 (f>=1 anyway)
            if 1 <= age <= 9:
                sy = 18 - age  # rises from y=17 up to y=9
                sx = base_x + round(math.sin(age * 0.75 + base_x) * 1.0)
                if age <= 3:
                    # Compact bright puff over grill
                    put(px, W, H, sx, sy, c_smoke_hi, vtiles)
                    put(px, W, H, sx + 1, sy, c_smoke_mid, vtiles)
                    put(px, W, H, sx, sy - 1, c_smoke_mid, vtiles)
                elif age <= 6:
                    # Expanding soft curl
                    put(px, W, H, sx, sy, c_smoke_mid, vtiles)
                    put(px, W, H, sx - 1, sy - 1, c_smoke_lo, vtiles)
                    put(px, W, H, sx + 1, sy, c_smoke_lo, vtiles)
                else:
                    # Thinning wisp at top
                    put(px, W, H, sx, sy, c_smoke_lo if age == 7 else c_smoke_dim, vtiles)
                    if age == 7:
                        put(px, W, H, sx + 1, sy - 1, c_smoke_dim, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 4. modern_campus__mc-ogv2-shuttle-stop-totem (48x32, 8f) — 순환셔틀 도착안내기
# ==============================================================================
def anim_shuttle_totem(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()
    c_bg = hex_rgba("#1a1226")
    c_dim = hex_rgba("#2f2e42")
    c_wht = hex_rgba("#fcfaf4")
    c_yel = hex_rgba("#f8eca0")
    c_gld = hex_rgba("#ecd060")
    c_amb = hex_rgba("#e8a448")
    c_org = hex_rgba("#d86a44")
    c_teal = hex_rgba("#3c9888")
    c_lime = hex_rgba("#a4d468")
    c_grn = hex_rgba("#68bc74")
    c_mint = hex_rgba("#6cbca0")
    c_blue = hex_rgba("#6c98cc")

    # Extract row 16 ticker (x=5..12, length 8 -> exact 1px/frame cyclic scroll!)
    row16_orig = [opx[x, 16] for x in range(5, 13)]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()

        # 1) Row 16 status ticker scrolls 1px left per frame (period 8!)
        for i in range(8):
            put(px, W, H, 5 + i, 16, row16_orig[(i + f) % 8], vtiles)

        # 2) Row 18 ("곧 도착" top shuttle line: badge x=4..5, progress/text x=7..13)
        # Badge x=4..5 pulses orange <-> bright yellow-gold as bus approaches
        if f in (1, 2, 5, 6):
            put(px, W, H, 4, 18, c_yel if f in (2, 6) else c_amb, vtiles)
            put(px, W, H, 5, 18, c_amb if f in (2, 6) else c_org, vtiles)
        # Moving shuttle icon / progress dots across x=7..13
        bus_pos = 13 - (f % 7)  # moves right-to-left toward stop badge!
        for x in range(7, 14):
            if x == bus_pos:
                put(px, W, H, x, 18, c_wht, vtiles)
            elif x == bus_pos + 1 and x <= 13:
                put(px, W, H, x, 18, c_yel, vtiles)
            elif (x + f) % 3 == 0:
                put(px, W, H, x, 18, c_dim, vtiles)
            else:
                put(px, W, H, x, 18, c_lime, vtiles)

        # 3) Row 20 (Route 2 ETA bar x=7..13, badge x=4..5)
        fill2 = 4 - (f // 2) % 3  # gently shifting ETA bar + blinking colon dot
        for i, x in enumerate(range(7, 14)):
            if i == 0 and f % 2 == 1:
                put(px, W, H, x, 20, c_wht, vtiles)
            elif i < fill2:
                put(px, W, H, x, 20, c_yel if (i + f) % 2 == 0 else c_gld, vtiles)
            else:
                put(px, W, H, x, 20, c_dim, vtiles)
        if f in (3, 4):
            put(px, W, H, 4, 20, hex_rgba("#86b8c8"), vtiles)

        # 4) Row 22 (Route 3 ETA bar x=7..13)
        for i, x in enumerate(range(7, 14)):
            # Scrolling green dot-matrix ETA text
            pat = (i + f) % 7
            if pat in (0, 1, 3):
                put(px, W, H, x, 22, c_lime if pat == 0 else c_grn, vtiles)
            else:
                put(px, W, H, x, 22, c_dim, vtiles)

        # 5) Top-right totem arrival beacon (x=15, y=3..4) + shelter route map screen glint (x=24..27, y=16..17)
        if f in (1, 2, 3):
            put(px, W, H, 15, 3, c_wht if f == 2 else c_yel, vtiles)
            put(px, W, H, 15, 4, c_gld if f == 2 else c_amb, vtiles)
        elif f in (5, 6):
            put(px, W, H, 15, 3, c_yel, vtiles)
            put(px, W, H, 15, 4, hex_rgba("#d4ac38"), vtiles)

        # Route map indicator dot inside shelter panel (x=24..27, y=16..17)
        dot_pts = [(24, 16), (25, 16), (26, 16), (26, 17), (25, 17), (24, 17), (24, 16), (25, 16)]
        gx, gy = dot_pts[f % 8]
        put(px, W, H, 24, 16, hex_rgba("#f2eeea"), vtiles)  # clear orig orange dot at (24,16)
        put(px, W, H, gx, gy, c_org if f % 2 == 0 else c_amb, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 5. modern_city__mc-prop-kr-floor-signal (32x16, 8f) — 바닥형 녹색 보행신호등
# ==============================================================================
def anim_kr_floor_signal(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    # Exact green LED ramp from origPng palette (darkest off-lens -> hot white-mint core)
    led_ramp = [
        hex_rgba("#0c2a34"),
        hex_rgba("#144a50"),
        hex_rgba("#20706c"),
        hex_rgba("#247048"),
        hex_rgba("#3c9858"),
        hex_rgba("#68bc74"),
        hex_rgba("#a4dcc0"),
        hex_rgba("#eef2f2"),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # LED strip spans x=4..27, y=6..9 (8 LED modules of width 3px each)
        for seg in range(8):
            sx0 = 4 + seg * 3
            # Traveling pedestrian guidance wave left->right + subtle breathing pulse
            wave = 0.65 * math.cos(TAU * (seg / 8.0) - phase) + 0.35 * math.cos(phase)
            # Normalize wave in [-1, 1] -> brightness [0.15, 0.98]
            lvl = 0.56 + 0.40 * wave
            for dx in range(3):
                x = sx0 + dx
                if x > 27:
                    continue
                # Center column of each 3px LED module is brightest, row 8 is hot core
                col_boost = 0.10 if dx == 1 else (-0.06 if dx == 0 else 0.02)
                for y, row_boost in ((6, -0.22), (7, 0.02), (8, 0.18), (9, -0.14)):
                    u = max(0.02, min(0.99, lvl + col_boost + row_boost))
                    put(px, W, H, x, y, ramp_pick(led_ramp, u), vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 6. modern_city__mc-prop-signal-a (16x48, 8f) — 신호등 (적/황/녹 순환)
# ==============================================================================
def anim_traffic_signal(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    # Harmonious unlit & lit lens colors matching #091125 / #283d53 housing
    red_off = [(hex_rgba("#3d1828"), hex_rgba("#311222")), (hex_rgba("#2b1020"), hex_rgba("#220d1a"))]
    yel_off = [(hex_rgba("#3e3528"), hex_rgba("#332b20")), (hex_rgba("#2b241b"), hex_rgba("#231d16"))]
    grn_off = [(hex_rgba("#233d36"), hex_rgba("#1d332d")), (hex_rgba("#192b27"), hex_rgba("#152320"))]

    red_hi = [(hex_rgba("#ff8a92"), hex_rgba("#eb4658")), (hex_rgba("#d92b42"), hex_rgba("#a81834"))]
    red_mid = [(hex_rgba("#f26d78"), hex_rgba("#d63648")), (hex_rgba("#be2238"), hex_rgba("#921430"))]

    grn_hi = [(hex_rgba("#ccf7dc"), hex_rgba("#7ee0aa")), (hex_rgba("#4cc288"), hex_rgba("#2d9666"))]
    grn_mid = [(hex_rgba("#a8ebc4"), hex_rgba("#64cc95")), (hex_rgba("#3dad76"), hex_rgba("#258057"))]

    yel_hi = [(hex_rgba("#fcf0d2"), hex_rgba("#f0d28c")), (hex_rgba("#e2b856"), hex_rgba("#cc982c"))]

    def paint_lens(px, y0, mat):
        put(px, W, H, 7, y0, mat[0][0], vtiles)
        put(px, W, H, 8, y0, mat[0][1], vtiles)
        put(px, W, H, 7, y0 + 1, mat[1][0], vtiles)
        put(px, W, H, 8, y0 + 1, mat[1][1], vtiles)

    frames = [orig.copy()]
    # f=0 is origPng (Yellow ON).
    # Cycle: f=1..3 Red ON (with subtle glow pulse), f=4..6 Green ON (with subtle glow pulse), f=7 Yellow ON onset -> f=0 Yellow ON
    for f in range(1, N):
        im = orig.copy()
        px = im.load()

        if f in (1, 2, 3):
            # RED ON
            paint_lens(px, 11, red_hi if f == 2 else red_mid)
            paint_lens(px, 16, yel_off)
            paint_lens(px, 21, grn_off)
            # Subtle red hood spill on inner visor (x=6, y=11..12 & x=9, y=11..12)
            put(px, W, H, 6, 11, hex_rgba("#682942") if f == 2 else hex_rgba("#52243c"), vtiles)
            put(px, W, H, 6, 12, hex_rgba("#4a223a"), vtiles)
            if f == 2:
                put(px, W, H, 9, 11, hex_rgba("#381c30"), vtiles)
        elif f in (4, 5, 6):
            # GREEN ON
            paint_lens(px, 11, red_off)
            paint_lens(px, 16, yel_off)
            paint_lens(px, 21, grn_hi if f == 5 else grn_mid)
            # Subtle green hood spill on inner visor (x=6, y=21..22)
            put(px, W, H, 6, 21, hex_rgba("#386e64") if f == 5 else hex_rgba("#2e5956"), vtiles)
            put(px, W, H, 6, 22, hex_rgba("#294d4c"), vtiles)
            if f == 5:
                put(px, W, H, 9, 21, hex_rgba("#1f3d3b"), vtiles)
        else:
            # f == 7: AMBER / YELLOW bright onset (transitions cleanly into f=0 amber!)
            paint_lens(px, 11, red_off)
            paint_lens(px, 16, yel_hi)
            paint_lens(px, 21, grn_off)
            put(px, W, H, 6, 16, hex_rgba("#595046"), vtiles)
            put(px, W, H, 6, 17, hex_rgba("#46423e"), vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 7. modern_city__mc-in-pcb3-pcb3-b2b-red-1 (32x64, 8f) — PC방 양면 게이밍 2석 모듈
# ==============================================================================
def anim_pcbang_b2b(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()
    rgb_ramp = [
        hex_rgba("#4c1428"),
        hex_rgba("#701c2c"),
        hex_rgba("#b84434"),
        hex_rgba("#d86a44"),
        hex_rgba("#e8a448"),
        hex_rgba("#ecd060"),
        hex_rgba("#f8eca0"),
    ]
    c_hud_sky = hex_rgba("#5490a8")
    c_hud_lt = hex_rgba("#86b8c8")
    c_wht = hex_rgba("#eef2f2")
    c_reticle = hex_rgba("#a0dca0")
    c_wall_l = hex_rgba("#9a7048")
    c_wall_r = hex_rgba("#7a543e")
    c_floor = hex_rgba("#cdbd92")
    c_dark = hex_rgba("#2c1024")
    c_org = hex_rgba("#d86a44")
    c_flash1 = hex_rgba("#f8eca0")
    c_flash2 = hex_rgba("#f6cc7c")
    c_flash3 = hex_rgba("#ee9a6a")

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Front high-refresh FPS gaming monitor (x=5..19, y=30..35)
        # Strafe camera shift (-1, 0, +1) + moving green crosshair + muzzle flash
        cam = round(math.sin(phase) * 1.2)
        aim_x = 11 + cam
        aim_y = 33 if f % 4 != 2 else 32
        firing = f in (2, 5)

        # Row 30: Sky / top HUD compass bar
        for x in range(5, 20):
            if x == 10 + cam:
                put(px, W, H, x, 30, c_org, vtiles)
            elif x in (12 + cam, 13 + cam):
                put(px, W, H, x, 30, c_wht if x == 12 + cam else c_hud_lt, vtiles)
            else:
                put(px, W, H, x, 30, c_hud_sky, vtiles)

        # Rows 31..35: 3D FPS corridor perspective + target + muzzle flash
        for y in range(31, 36):
            l_edge = max(6, min(10, 9 + (cam // 2) - (y - 31) // 3))
            r_edge = min(18, max(14, 15 + (cam // 2) + (y - 31) // 3))
            for x in range(5, 20):
                if y == 31 and 9 <= x <= 14:
                    put(px, W, H, x, y, c_hud_sky, vtiles)
                elif x < l_edge:
                    put(px, W, H, x, y, c_wall_l, vtiles)
                elif x > r_edge:
                    put(px, W, H, x, y, c_wall_r, vtiles)
                else:
                    put(px, W, H, x, y, c_floor, vtiles)

        # Enemy silhouette & green FPS crosshair in corridor
        put(px, W, H, aim_x, aim_y + 1, c_org if not firing else c_flash1, vtiles)
        put(px, W, H, aim_x - 1, aim_y + 1, c_dark, vtiles)
        put(px, W, H, aim_x + 1, aim_y + 1, c_dark, vtiles)
        put(px, W, H, aim_x, aim_y, c_reticle, vtiles)

        # Weapon & muzzle flash on bottom-right of screen (x=13..16, y=34..35)
        put(px, W, H, 15, 35, hex_rgba("#201e30"), vtiles)
        put(px, W, H, 16, 35, c_org, vtiles)
        if firing:
            put(px, W, H, 13, 34, c_flash1, vtiles)
            put(px, W, H, 14, 34, c_flash2, vtiles)
            put(px, W, H, 14, 33, c_flash3, vtiles)

        # 2) Glass-panel RGB PC Tower cooling fans (front tower x=25..29, y=33..38; upper tower x=27, y=14..18)
        for y in range(33, 39):
            for x in range(25, 30):
                hx = px_hex(opx[x, y])
                if hx in ("#f8eca0", "#f6cc7c", "#ecd060", "#e8a448", "#ee9a6a", "#4c1428", "#2c1024"):
                    ang = math.atan2(y - 35.5, x - 27.0)
                    u = 0.5 + 0.48 * math.sin(ang * 2.0 - phase * 2.0)
                    put(px, W, H, x, y, ramp_pick(rgb_ramp, u), vtiles)

        for y in range(14, 19):
            u = 0.5 + 0.48 * math.sin(y * 1.1 - phase)
            put(px, W, H, 27, y, ramp_pick(rgb_ramp, u), vtiles)

        # 3) Center divider RGB LED bar (x=8..20, y=24) + Mechanical RGB Keyboard (x=5..11, y=41..42)
        for x in range(8, 21):
            u = 0.55 + 0.42 * math.sin(x * 0.55 - phase)
            put(px, W, H, x, 24, ramp_pick(rgb_ramp[2:], u), vtiles)

        for x in range(5, 12):
            u = 0.5 + 0.48 * math.sin(x * 0.85 - phase * 2.0)
            put(px, W, H, x, 42, ramp_pick(rgb_ramp[2:], u), vtiles)

        # Upper monitor rear RGB V-wings (x=5..15, y=13..15)
        for y in range(13, 16):
            for x in range(5, 16):
                if px_hex(opx[x, y]) in ("#ee9a6a", "#e8a448", "#b84434", "#701c2c"):
                    u = 0.45 + 0.45 * math.sin(abs(x - 10) * 0.7 - phase)
                    put(px, W, H, x, y, ramp_pick(rgb_ramp[1:], u), vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 8. modern_city__mc-in-opus-sento-bath (64x48, 8f) — 대욕장 탕 (온수 줄기·물결·김)
# ==============================================================================
def anim_sento_bath(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    c_water = hex_rgba("#5abee6")
    c_deep = hex_rgba("#3c96c8")
    c_glow = hex_rgba("#b4f0ff")
    c_wht = hex_rgba("#f4f6f8")
    c_steam = hex_rgba("#dcecf4")

    # Original 4 highlight bars: (x_start, y, phase_offset)
    bars = [
        (45, 10, 0.0),
        (12, 12, 1.4),
        (31, 20, 2.8),
        (20, 30, 4.2),
    ]
    spouts = [14, 34, 49]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # Clear original 4 static highlight bars back to bath water #5abee6 first
        for bx, by, _ in bars:
            for x in range(bx, bx + 7):
                put(px, W, H, x, by, c_water, vtiles)

        # 1) Three hot-water spouts pouring at top edge (x=14, 34, 49; y=5..9) + surface splash rings
        for idx, sx in enumerate(spouts):
            p_off = idx * (TAU / 3.0)
            # Pouring vertical water stream beads on y=5..9
            for y in range(5, 10):
                tx = sx + (1 if y >= 8 else 0)
                bead = math.sin(y * 1.4 - phase * 2.0 + p_off)
                put(px, W, H, tx, y, c_wht if bead > -0.2 else c_glow, vtiles)
            # Expanding small ripple ring on water surface around (sx+1, 9)
            rad = 1 + ((f + idx * 3) % 4)
            for rx in range(sx + 1 - rad, sx + 2 + rad):
                if 7 <= rx <= 56 and abs(rx - (sx + 1)) == rad:
                    put(px, W, H, rx, 9, c_glow, vtiles)
            if (f + idx) % 2 == 0:
                put(px, W, H, sx + 1, 10, c_glow, vtiles)

        # 2) Gliding & breathing cyan water shimmer bars across bath surface
        for bx, by, boff in bars:
            dx = round(2.0 * math.sin(phase + boff))
            half_w = 3 + (1 if math.cos(phase + boff) > 0.35 else 0)
            cx = bx + 3 + dx
            for x in range(cx - half_w, cx + half_w + 1):
                if 7 <= x <= 56:
                    if x == cx and math.cos(phase + boff) > 0.5:
                        put(px, W, H, x, by, c_wht, vtiles)
                    else:
                        put(px, W, H, x, by, c_glow, vtiles)

        # Secondary gentle wave line at y=25 & y=35
        for wx0, wy, woff in ((42, 25, 0.9), (14, 35, 3.5)):
            dx = round(2.0 * math.cos(phase + woff))
            for x in range(wx0 + dx, wx0 + dx + 5):
                if 8 <= x <= 55:
                    put(px, W, H, x, wy, c_glow, vtiles)

        # 3) Rising hot bath steam wisps (3 staggered plumes drifting upward over water)
        steam_plumes = [
            (18, 27, 0),
            (46, 33, 3),
            (30, 18, 5),
        ]
        for px0, py0, f0 in steam_plumes:
            age = (f - f0) % N
            if 1 <= age <= 6:
                sy = py0 - age
                sx = px0 + round(math.sin(age * 0.9 + px0) * 1.0)
                if age <= 2:
                    put(px, W, H, sx, sy, c_wht, vtiles)
                    put(px, W, H, sx + 1, sy, c_steam, vtiles)
                elif age <= 4:
                    put(px, W, H, sx, sy, c_wht, vtiles)
                    put(px, W, H, sx - 1, sy + 1, c_steam, vtiles)
                    put(px, W, H, sx + 1, sy - 1, c_steam, vtiles)
                else:
                    put(px, W, H, sx, sy, c_steam if age == 5 else c_glow, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 9. modern_city__mc-prop-kr-carwash-tunnel (64x48, 8f) — 자동 세차기 터널 부스
# ==============================================================================
def anim_carwash_tunnel(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()
    c_wht = hex_rgba("#fcfaf4")
    c_ice = hex_rgba("#eef2f2")
    c_foam = hex_rgba("#c4e0e4")
    c_sky = hex_rgba("#a0c0e0")
    c_cyan = hex_rgba("#86b8c8")
    c_blue = hex_rgba("#6c98cc")
    c_midb = hex_rgba("#4470b0")
    c_deepb = hex_rgba("#2c4c90")
    c_navyb = hex_rgba("#1c3068")
    c_curt1 = hex_rgba("#181c4c")
    c_curt2 = hex_rgba("#0e1030")

    brush_ramp = [c_navyb, c_deepb, c_midb, c_blue, c_sky, c_foam, c_wht]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Spin Left (x=19..25) & Right (x=38..44) vertical cylindrical carwash brushes (y=27..40)
        # Align helical foam ring spacing (~4.5px) with f=0 horizontal bands at y=30, 35, 39
        for y in range(27, 41):
            for ix, x in enumerate(range(19, 26)):
                cyl = [0.36, 0.68, 0.78, 0.62, 0.44, 0.28, 0.12][ix]
                helix = 0.26 * math.cos((y - 30) * (TAU / 4.5) + ix * 0.55 - phase * 2.0)
                put(px, W, H, x, y, ramp_pick(brush_ramp, cyl + helix), vtiles)

            for ix, x in enumerate(range(38, 45)):
                cyl = [0.12, 0.28, 0.44, 0.62, 0.78, 0.68, 0.36][ix]
                helix = 0.26 * math.cos((y - 30) * (TAU / 4.5) + (6 - ix) * 0.55 - phase * 2.0)
                put(px, W, H, x, y, ramp_pick(brush_ramp, cyl + helix), vtiles)

        # Whipping outer bristle tips on left (x=16..18, y=28..39) & right (x=45..47, y=28..39)
        c_wall_dark = hex_rgba("#484a58")
        c_wall_inner = hex_rgba("#201e30")
        for y in range(28, 40):
            # Restore orig background behind outer bristle tips cleanly
            for x in (16, 17, 18, 45, 46, 47):
                orig_hx = px_hex(opx[x, y])
                if orig_hx in ("#fcfaf4", "#c4e0e4"):
                    put(px, W, H, x, y, c_wall_inner if x in (17, 46) else c_wall_dark, vtiles)
            slot = (y + f) % 4
            if slot == 0:
                put(px, W, H, 16, y, c_wht, vtiles)
                put(px, W, H, 17, y, c_foam, vtiles)
                put(px, W, H, 47, y, c_wht, vtiles)
                put(px, W, H, 46, y, c_foam, vtiles)
            elif slot == 2:
                put(px, W, H, 17, y, c_foam, vtiles)
                put(px, W, H, 46, y, c_foam, vtiles)

        # 2) Fine water spray droplets flicked off inner brush edges into tunnel (x=26..37, y=31..40)
        # Keep center dark curtain clean like f=0; spray droplets hug inner edges x=26..29 & x=34..37!
        spray_pts = [
            (26, 31 + (f % 4), c_wht),
            (27, 32 + ((f * 2) % 6), c_foam),
            (28, 34 + ((f + 3) % 5), c_cyan),
            (37, 32 + ((f + 1) % 4), c_wht),
            (36, 31 + ((f * 2 + 2) % 6), c_foam),
            (35, 35 + ((f + 2) % 4), c_cyan),
        ]
        for sx, sy, sc in spray_pts:
            if 31 <= sy <= 39:
                put(px, W, H, sx, sy, sc, vtiles)

        # Wet soapy splash glints along tunnel floor (x=26..37, y=40..41)
        for x in range(26, 38):
            if (x + f * 2) % 6 == 0:
                put(px, W, H, x, 40, c_foam, vtiles)
            elif (x - f) % 5 == 0:
                put(px, W, H, x, 41, c_blue, vtiles)

        # 3) Overhead green "ENTER" arrow indicator pulse (x=7..9, y=18..20) & kiosk screen (x=6..9, y=30..32)
        arrow_row = 18 + (f % 3)
        for y in (18, 19, 20):
            for x in (7, 8, 9):
                if y == arrow_row and x == 8:
                    put(px, W, H, x, y, c_ice, vtiles)
                elif y == arrow_row:
                    put(px, W, H, x, y, hex_rgba("#a4dcc0"), vtiles)
                else:
                    put(px, W, H, x, y, hex_rgba("#3c9858"), vtiles)

        # Kiosk screen scan pulse
        put(px, W, H, 6 + (f % 4), 31, c_wht, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 10. modern_campus__mc-ogv2-welcome-arch-banner (64x48, 8f) — 캠퍼스 환영 아치 배너
# ==============================================================================
def anim_welcome_arch(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # 4 rooftop pennant flags: (pole_x, base_y, len_x, c_hi, c_mid, c_lo, phase_off)
    rooftop_flags = [
        (7, 3, 4, hex_rgba("#ee9a6a"), hex_rgba("#d86a44"), hex_rgba("#b84434"), 0.0),
        (20, 1, 4, hex_rgba("#a4dcc0"), hex_rgba("#6cbca0"), hex_rgba("#3c9888"), 1.2),
        (43, 1, 4, hex_rgba("#f4c8cc"), hex_rgba("#e09aa8"), hex_rgba("#c47088"), 2.4),
        (56, 3, 4, hex_rgba("#f8eca0"), hex_rgba("#f6cc7c"), hex_rgba("#e8a448"), 3.6),
    ]

    # Hanging triangular bunting pennants under arch beam (y=24..29, strictly <32 for vtiles!)
    # (cx, top_y, c_hi, c_mid, c_tip)
    buntings = [
        (22, 25, hex_rgba("#f8eca0"), hex_rgba("#ecd060"), hex_rgba("#d4ac38")),
        (26, 26, hex_rgba("#a4dcc0"), hex_rgba("#6cbca0"), hex_rgba("#3c9888")),
        (30, 26, hex_rgba("#f4c8cc"), hex_rgba("#e09aa8"), hex_rgba("#c47088")),
        (34, 26, hex_rgba("#f6cc7c"), hex_rgba("#e8a448"), hex_rgba("#d07a2c")),
        (38, 26, hex_rgba("#a0c0e0"), hex_rgba("#6c98cc"), hex_rgba("#4470b0")),
        (42, 25, hex_rgba("#f8eca0"), hex_rgba("#ecd060"), hex_rgba("#d4ac38")),
    ]

    banner_bg_hex = {"#0e1030", "#181c4c", "#262e6c"}
    navy_ramp = [hex_rgba("#0e1030"), hex_rgba("#181c4c"), hex_rgba("#262e6c"), hex_rgba("#4470b0")]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Flutter the 4 rooftop pennant flags
        for px_pole, by, flen, c_hi, c_mid, c_lo, poff in rooftop_flags:
            # Clear original flag region carefully without touching arch roof (keep y < 4 for middle, y < 5 for outer)
            for dx in range(1, flen + 2):
                x = px_pole + dx
                for y in range(max(0, by - 1), by + 3):
                    # Only clear if orig pixel was transparent or part of the pennant colors
                    hx = px_hex(opx[x, y])
                    if hx in ("", "#ee9a6a", "#d86a44", "#a4dcc0", "#6cbca0", "#f4c8cc", "#e09aa8", "#c47088", "#f6cc7c", "#e8a448"):
                        put(px, W, H, x, y, (0, 0, 0, 0), vtiles)

            # Redraw waving pennant cloth
            for dx in range(1, flen + 1):
                x = px_pole + dx
                w = math.sin(phase - dx * 0.9 + poff)
                dy = 0 if dx == 1 else round(0.65 * w)
                y_top = max(0, by + dy)
                # Taper height from 2px near pole to 1px at tip
                h_col = 2 if dx <= 3 else 1
                shade = c_hi if w > 0.25 else (c_mid if w > -0.35 else c_lo)
                shade_bot = c_mid if w > 0.1 else c_lo
                if opx[x, y_top][3] == 0 or px_hex(opx[x, y_top]) in ("#ee9a6a", "#d86a44", "#a4dcc0", "#6cbca0", "#f4c8cc", "#e09aa8", "#c47088", "#f6cc7c", "#e8a448"):
                    put(px, W, H, x, y_top, shade, vtiles)
                if h_col == 2 and y_top + 1 < H:
                    if opx[x, y_top + 1][3] == 0 or px_hex(opx[x, y_top + 1]) in ("#ee9a6a", "#d86a44", "#a4dcc0", "#6cbca0", "#f4c8cc", "#e09aa8", "#c47088", "#f6cc7c", "#e8a448"):
                        put(px, W, H, x, y_top + 1, shade_bot, vtiles)

        # 2) Wave the hanging triangular bunting pennants under the arch (y=25..29, strictly y <= 30)
        # Clear central bunting cloth pixels (x=20..44, y=25..29) while preserving dark string (#2f2e42 = I)
        for y in range(25, 30):
            for x in range(20, 45):
                hx = px_hex(opx[x, y])
                if hx != "#2f2e42":
                    put(px, W, H, x, y, (0, 0, 0, 0), vtiles)

        for cx, ty, c_hi, c_mid, c_tip in buntings:
            w = math.sin(phase - cx * 0.28)
            tip_dx = round(w * 1.0)
            bob_y = 1 if w > 0.55 else 0
            y0 = ty + bob_y
            # Top 3px of triangle
            for dx in (-1, 0, 1):
                c = c_hi if (dx <= 0 and w >= 0) or (dx >= 0 and w < 0) else c_mid
                put(px, W, H, cx + dx, y0, c, vtiles)
            # Mid 2px
            put(px, W, H, cx + (0 if tip_dx >= 0 else -1), y0 + 1, c_mid, vtiles)
            put(px, W, H, cx + (1 if tip_dx > 0 else 0), y0 + 1, c_tip, vtiles)
            # Bottom 1px tip (sways horizontally!)
            if y0 + 2 <= 30:
                put(px, W, H, cx + tip_dx, y0 + 2, c_tip, vtiles)

        # 3) Gentle diagonal wind ripple across main navy banner cloth (preserving '환영' text & shields)
        for y in range(10, 21):
            for x in range(16, 48):
                hx = px_hex(opx[x, y])
                if hx in banner_bg_hex:
                    w = math.sin(x * 0.32 + y * 0.45 - phase)
                    base_u = {"#0e1030": 0.15, "#181c4c": 0.45, "#262e6c": 0.72}[hx]
                    u = max(0.05, min(0.92, base_u + 0.22 * w))
                    put(px, W, H, x, y, ramp_pick(navy_ramp, u), vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 11. modern_city__mc-in-opus-izakaya-noren (32x32, 8f) — 붉은 노렌 (바람 물결)
# ==============================================================================
def anim_izakaya_noren(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()
    c_out = hex_rgba("#16141c")
    c_red = hex_rgba("#b42830")
    c_red_hi = hex_rgba("#cf3a42")
    c_red_lo = hex_rgba("#8c1d24")
    c_wht = hex_rgba("#f4f6f8")
    c_wht_lo = hex_rgba("#d5dae2")

    panels = [
        (2, 7, 0.0),
        (9, 15, 0.45),
        (16, 22, 0.45),  # keep center 2 crest panels cohesive in lateral sway so crest never splits!
        (24, 29, 0.90),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # Clear rows 4..22 so shifted panels leave clean gaps
        for y in range(4, 23):
            for x in range(W):
                put(px, W, H, x, y, (0, 0, 0, 0), vtiles)

        for p_idx, (x0, x1, poff) in enumerate(panels):
            # Subtle staggered fold shading per flap while lateral dx stays clean
            shade_off = p_idx * 0.45
            w_bot = math.sin(phase - poff - 1.1)
            lift = 1 if abs(w_bot) > 0.78 else 0
            y_end = 22 - lift

            for y in range(4, y_end + 1):
                # Top half y=4..12 stays vertically aligned (dx=0), lower tail y=13..22 sways ±1px
                rel = max(0.0, (y - 11) / 11.0)
                wave = math.sin(phase - poff - rel * 1.2)
                dx = round(wave * 1.05 * rel)
                src_y = 22 if y == y_end else min(21, round(4 + (y - 4) * (18.0 / (y_end - 4))))

                fold = math.sin(phase - shade_off - max(0.0, (y - 5) / 14.0) * 2.2)
                for sx in range(x0, x1 + 1):
                    orig_c = opx[sx, src_y]
                    if orig_c[3] == 0:
                        continue
                    hx = px_hex(orig_c)
                    if hx == "#16141c":
                        out_c = c_out
                    elif hx == "#f4f6f8":
                        out_c = c_wht if fold >= -0.35 else c_wht_lo
                    else:
                        if y >= 7 and fold > 0.42:
                            out_c = c_red_hi
                        elif y >= 7 and fold < -0.42:
                            out_c = c_red_lo
                        else:
                            out_c = c_red
                    put(px, W, H, sx + dx, y, out_c, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 12. modern_city__mc-prop-kr-lantern-string (48x16, 8f) — 청사초롱·전구 줄장식
# ==============================================================================
def anim_kr_lantern_string(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()
    c_hot = hex_rgba("#f8eca0")
    c_gld = hex_rgba("#ecd060")
    c_amb = hex_rgba("#e8a448")
    c_org = hex_rgba("#d86a44")
    c_red = hex_rgba("#b84434")
    c_dred = hex_rgba("#8e2a30")
    c_ice = hex_rgba("#c4e0e4")
    c_sky = hex_rgba("#a0c0e0")
    c_blue = hex_rgba("#6c98cc")
    c_midb = hex_rgba("#4470b0")

    # 5 lanterns: (x0, x1, y_mid, y_tassel_start, y_tassel_end, tassel_x, phase_off)
    lanterns = [
        (3, 7, 7, 11, 12, 5, 0.0),
        (12, 16, 8, 12, 13, 14, 0.8),
        (21, 25, 9, 13, 14, 23, 1.6),
        (31, 35, 8, 12, 13, 33, 2.4),
        (40, 44, 7, 11, 12, 42, 3.2),
    ]
    # 6 warm string bulbs: (cx, cy, phase_off)
    bulbs = [
        (2, 3, 0.0),
        (9, 4, 1.1),
        (18, 6, 2.2),
        (28, 6, 3.3),
        (38, 4, 4.4),
        (45, 3, 5.5),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Warm breathing glow + gentle silk tassel pendulum sway on 5 Cheongsachorong lanterns
        for x0, x1, y_mid, yt0, yt1, tx, poff in lanterns:
            glow = math.sin(phase + poff)
            sway = round(math.sin(phase - 0.5 + poff) * 1.0)

            # Inner silk candle glow modulation
            for y in range(y_mid - 2, yt0):
                for x in range(x0 + 1, x1):
                    hx = px_hex(opx[x, y])
                    if hx in ("#f8eca0", "#ecd060", "#e8a448", "#d86a44", "#b84434"):
                        if glow > 0.35:
                            put(px, W, H, x, y, c_hot if x == (x0 + x1) // 2 else c_gld, vtiles)
                        elif glow < -0.35:
                            put(px, W, H, x, y, c_amb if x == (x0 + x1) // 2 else c_org, vtiles)
                    elif hx in ("#c4e0e4", "#a0c0e0", "#6c98cc", "#6cbca0"):
                        if glow > 0.35:
                            put(px, W, H, x, y, c_ice if x == (x0 + x1) // 2 else c_sky, vtiles)
                        elif glow < -0.35:
                            put(px, W, H, x, y, c_blue if x == (x0 + x1) // 2 else c_midb, vtiles)

            # Pendulum sway on silk tail tassel
            for y in range(yt0, yt1 + 1):
                c_orig = opx[tx, y]
                put(px, W, H, tx, y, (0, 0, 0, 0), vtiles)
                dx = sway if y == yt1 else (sway if abs(math.sin(phase - 0.5 + poff)) > 0.85 else 0)
                put(px, W, H, tx + dx, y, c_orig, vtiles)

        # 2) Warm filament bulb twinkle along string
        for bx, by, boff in bulbs:
            b_glow = math.sin(phase * 2.0 + boff)
            if b_glow > 0.3:
                put(px, W, H, bx, by, c_hot, vtiles)
                if opx[bx, by + 1][3] == 255:
                    put(px, W, H, bx, by + 1, c_hot, vtiles)
            elif b_glow < -0.35:
                put(px, W, H, bx, by, c_amb, vtiles)
                if opx[bx, by + 1][3] == 255:
                    put(px, W, H, bx, by + 1, c_org, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 13. modern_city__mc-in-r13-jumbo-hosp-mri (64x64, 8f) — MRI 촬영 장치
# ==============================================================================
def anim_hosp_mri(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()
    c_lcd_dark = hex_rgba("#17373c")
    c_lcd_mid = hex_rgba("#265359")
    c_lcd_lt = hex_rgba("#326c72")
    c_lcd_hi = hex_rgba("#5fb8be")  # harmonious medical cyan-teal waveform
    c_laser_hi = hex_rgba("#8ce2e8")
    c_laser_mid = hex_rgba("#326c72")
    c_ring_hi = hex_rgba("#f3f4f7")
    c_ring_lt = hex_rgba("#dde0e7")
    c_bed_hi = hex_rgba("#8397b3")
    c_bed_mid = hex_rgba("#6f83a0")
    c_bed_lo = hex_rgba("#486090")
    c_bed_deep = hex_rgba("#3e5480")

    bore_hex = {"#202b48", "#263456", "#19274a", "#2d3e64", "#4a6ba1", "#3d578a", "#5e80b2"}

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Upper gantry LCD (x=29..36, y=11..13) & Side console monitor (x=49..58, y=30..32)
        for ix, x in enumerate(range(29, 37)):
            wy = 11 + ((ix + f) % 3)
            for y in (11, 12, 13):
                put(px, W, H, x, y, c_lcd_hi if y == wy else (c_lcd_lt if y == 12 else c_lcd_dark), vtiles)

        for ix, x in enumerate(range(49, 59)):
            # Scrolling sine ECG/MRI slice waveform
            val = round(1.0 + math.sin((ix + f * 1.5) * 0.9))
            wy = 30 + max(0, min(2, val))
            for y in (30, 31, 32):
                put(px, W, H, x, y, c_lcd_hi if y == wy else (c_lcd_mid if y == 32 else c_lcd_dark), vtiles)

        # 2) Rotating magnetic field indicator around circular bore bevel (center 24.5, 33.0, radius ~8.5)
        ang = phase - math.pi / 2.0
        for d_ang, col in ((0.0, c_ring_hi), (-0.35, c_ring_lt), (math.pi, c_ring_hi)):
            rx = round(24.5 + 8.5 * math.cos(ang + d_ang))
            ry = round(33.0 + 7.5 * math.sin(ang + d_ang))
            if 15 <= rx <= 34 and 25 <= ry <= 40:
                if px_hex(opx[rx, ry]) in ("#8d9095", "#a6a9ad", "#c6cad4", "#5e80b2", "#4a6ba1"):
                    put(px, W, H, rx, ry, col, vtiles)

        # 3) Motorized patient table cushion glide + sweeping MRI laser slice line
        # Table glides subtly inward & back (0..2px)
        slide = [0, 1, 2, 2, 2, 1, 1, 0][f]
        if slide > 0:
            for y in range(38, 54):
                src_y = min(54, y + slide)
                for x in range(20, 29):
                    if px_hex(opx[x, y]) in ("#3e5480", "#2d3e64", "#486090", "#6f83a0", "#8397b3"):
                        sc = opx[x, src_y]
                        if px_hex(sc) in ("#3e5480", "#2d3e64", "#486090", "#6f83a0", "#8397b3"):
                            put(px, W, H, x, y, sc, vtiles)

        # Sweeping horizontal MRI laser alignment line across bore & patient bed (y=30..47)
        scan_ys = [30, 33, 37, 41, 45, 42, 38, 34]
        sy = scan_ys[f]
        for x in range(16, 34):
            hx = px_hex(im.getpixel((x, sy)))
            if hx in bore_hex or (20 <= x <= 28 and 38 <= sy <= 48):
                put(px, W, H, x, sy, c_laser_hi if 20 <= x <= 28 else c_laser_mid, vtiles)
            if sy - 1 >= 29:
                hx_up = px_hex(im.getpixel((x, sy - 1)))
                if hx_up in bore_hex:
                    put(px, W, H, x, sy - 1, c_bed_hi, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 14. modern_city__mc-prop-kr-firetruck-r (96x32, 8f) — 한국 119 소방펌프차
# ==============================================================================
def anim_kr_firetruck(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    c_wht = hex_rgba("#fcfaf4")
    c_ice = hex_rgba("#eef2f2")
    c_pink = hex_rgba("#e09aa8")
    c_red_hi = hex_rgba("#ee9a6a")
    c_red_mid = hex_rgba("#d86a44")
    c_red_base = hex_rgba("#b84434")
    c_red_lo = hex_rgba("#8e2a30")
    c_red_off = hex_rgba("#701c2c")
    c_blu_hi = hex_rgba("#c4e0e4")
    c_blu_lt = hex_rgba("#86b8c8")
    c_blu_mid = hex_rgba("#6c98cc")
    c_blu_lo = hex_rgba("#346a86")
    c_blu_off = hex_rgba("#224868")
    c_amb_hi = hex_rgba("#ecd060")
    c_amb_lo = hex_rgba("#d4ac38")

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()

        # 1) Cab Roof Emergency Lightbar: Red dome (x=76..79, y=2..3), Divider (80..81), Blue dome (x=82..86, y=2..3)
        if f in (1, 2, 3):
            # RED DOME FLASHING (rotating hotspot x=76->77->78), BLUE DOME DIM ROTATING
            hot_x = 75 + f
            for x in range(76, 80):
                put(px, W, H, x, 2, c_wht if x == hot_x else c_red_hi, vtiles)
                put(px, W, H, x, 3, c_pink if x == hot_x else c_red_mid, vtiles)
            # Subtle red-white flash reflection on cab roof edge below red dome
            if f == 2:
                for x in range(76, 80):
                    put(px, W, H, x, 5, c_wht, vtiles)
            for x in range(82, 87):
                put(px, W, H, x, 2, c_blu_lo if x == 81 + f else c_blu_off, vtiles)
                put(px, W, H, x, 3, c_blu_off, vtiles)
        elif f == 4:
            # CROSSOVER CENTER STROBE
            for x in range(76, 80):
                put(px, W, H, x, 2, c_red_base, vtiles)
                put(px, W, H, x, 3, c_red_lo, vtiles)
            for x in (80, 81):
                put(px, W, H, x, 2, c_wht, vtiles)
                put(px, W, H, x, 3, c_wht, vtiles)
            for x in range(82, 87):
                put(px, W, H, x, 2, c_blu_mid, vtiles)
                put(px, W, H, x, 3, c_blu_lo, vtiles)
        else:
            # f in (5, 6, 7): BLUE DOME FLASHING (rotating hotspot x=83->84->85), RED DOME DIM
            hot_x = 78 + f  # 83, 84, 85
            for x in range(76, 80):
                put(px, W, H, x, 2, c_red_lo if x == 71 + f else c_red_off, vtiles)
                put(px, W, H, x, 3, c_red_off, vtiles)
            for x in range(82, 87):
                put(px, W, H, x, 2, c_wht if x == hot_x else c_blu_hi, vtiles)
                put(px, W, H, x, 3, c_blu_hi if x == hot_x else c_blu_lt, vtiles)
            if f == 6:
                for x in range(82, 87):
                    put(px, W, H, x, 5, c_wht, vtiles)

        # 2) Mid-truck amber beacon (x=59, y=2..3) & Rear upper red strobe (x=6..7, y=2..4)
        if f in (2, 3, 6, 7):
            put(px, W, H, 59, 2, c_wht if f in (2, 6) else c_amb_hi, vtiles)
            put(px, W, H, 59, 3, c_amb_hi, vtiles)
        else:
            put(px, W, H, 59, 2, c_amb_lo, vtiles)
            put(px, W, H, 59, 3, hex_rgba("#8e2a30"), vtiles)

        if f in (1, 2, 5, 6):
            for y in (2, 3, 4):
                put(px, W, H, 6, y, c_wht if (f in (1, 5) and y == 2) else c_red_hi, vtiles)
                put(px, W, H, 7, y, c_red_hi if y == 2 else c_red_mid, vtiles)
        else:
            for y in (2, 3, 4):
                put(px, W, H, 6, y, c_red_lo, vtiles)
                put(px, W, H, 7, y, c_red_off, vtiles)

        # 3) Side recessed strobe lamps (x=14..16, y=11 and x=44..46, y=11) — alternating wig-wag!
        if f in (1, 2, 3):
            # Rear side strobe red-hot, mid side strobe dim blue
            for x, c in ((14, c_wht), (15, c_red_hi), (16, c_red_mid)):
                put(px, W, H, x, 11, c, vtiles)
            for x in (44, 45, 46):
                put(px, W, H, x, 11, c_blu_off, vtiles)
        elif f in (5, 6, 7):
            # Rear side strobe dim red, mid side strobe bright white-cyan
            for x in (14, 15, 16):
                put(px, W, H, x, 11, c_red_off, vtiles)
            for x, c in ((44, c_wht), (45, c_wht), (46, c_blu_hi)):
                put(px, W, H, x, 11, c, vtiles)
        else:
            # f == 4 crossover
            for x in (14, 15, 16, 44, 45, 46):
                put(px, W, H, x, 11, c_blu_mid, vtiles)

        # 4) Front headlight & bumper strobe (x=90..91, y=20 & y=22)
        if f % 2 == 1:
            put(px, W, H, 90, 20, c_wht, vtiles)
            put(px, W, H, 91, 20, c_wht, vtiles)
            put(px, W, H, 90, 22, c_red_hi, vtiles)
            put(px, W, H, 91, 22, c_wht, vtiles)
        else:
            put(px, W, H, 90, 22, c_blu_hi, vtiles)
            put(px, W, H, 91, 22, c_blu_mid, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 15. modern_city__mc-prop-kr-patrol-car-r (64x32, 8f) — 한국 경찰 112 순찰차
# ==============================================================================
def anim_kr_patrol_car(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    c_wht = hex_rgba("#fcfaf4")
    c_ice = hex_rgba("#eef2f2")
    c_pink = hex_rgba("#e09aa8")
    c_red_hi = hex_rgba("#ee9a6a")
    c_red_mid = hex_rgba("#d86a44")
    c_red_lo = hex_rgba("#9c3438")
    c_red_off = hex_rgba("#5c1e2c")
    c_blu_hi = hex_rgba("#c4e0e4")
    c_blu_sky = hex_rgba("#a0c0e0")
    c_blu_lt = hex_rgba("#86b8c8")
    c_blu_mid = hex_rgba("#6c98cc")
    c_blu_lo = hex_rgba("#3a468c")
    c_blu_off = hex_rgba("#181c4c")
    c_amb_hi = hex_rgba("#ecd060")
    c_amb_lo = hex_rgba("#d4ac38")

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()

        # 1) Roof V-Bar Lightbar: Red dome (x=24..28, y=3..5), Center white (x=29..31), Blue dome (x=32..36, y=3..5)
        if f in (1, 2, 3):
            # RED DOME BLAZING + rotating specular spot (x=25, 26, 27), BLUE DOME DIM
            spot_x = 24 + f
            for y in (3, 4, 5):
                for x in range(24, 29):
                    if x == spot_x and y in (3, 4):
                        put(px, W, H, x, y, c_wht, vtiles)
                    elif abs(x - spot_x) <= 1 and y == 3:
                        put(px, W, H, x, y, c_pink, vtiles)
                    elif y <= 4:
                        put(px, W, H, x, y, c_red_hi, vtiles)
                    else:
                        put(px, W, H, x, y, c_red_mid, vtiles)
            # Center takedown dim
            for y in (3, 4, 5):
                for x in (29, 30, 31):
                    put(px, W, H, x, y, hex_rgba("#c4cad6") if y < 5 else hex_rgba("#848a92"), vtiles)
            # Blue dome dim with faint internal reflector
            for y in (3, 4, 5):
                for x in range(32, 37):
                    put(px, W, H, x, y, c_blu_lo if (x == 31 + f and y == 4) else c_blu_off, vtiles)
            # Roof reflection under red dome (y=7, x=24..28)
            for x in range(24, 29):
                put(px, W, H, x, 7, c_pink if f == 2 else c_wht, vtiles)

        elif f == 4:
            # CENTER WHITE TAKEDOWN STROBE FLASH + Red/Blue crossover
            for y in (3, 4, 5):
                for x in range(24, 29):
                    put(px, W, H, x, y, c_red_lo, vtiles)
                for x in (29, 30, 31):
                    put(px, W, H, x, y, c_wht, vtiles)
                for x in range(32, 37):
                    put(px, W, H, x, y, c_blu_mid if y == 3 else c_blu_lo, vtiles)
            for x in (29, 30, 31):
                put(px, W, H, x, 7, c_wht, vtiles)

        else:
            # f in (5, 6, 7): BLUE DOME BLAZING + rotating specular spot (x=33, 34, 35), RED DOME DIM
            spot_x = 28 + f  # 33, 34, 35
            for y in (3, 4, 5):
                for x in range(24, 29):
                    put(px, W, H, x, y, c_red_lo if (x == 20 + f and y == 4) else c_red_off, vtiles)
                for x in (29, 30, 31):
                    put(px, W, H, x, y, hex_rgba("#dde2e8") if y < 5 else hex_rgba("#848a92"), vtiles)
                for x in range(32, 37):
                    if x == spot_x and y in (3, 4):
                        put(px, W, H, x, y, c_wht, vtiles)
                    elif abs(x - spot_x) <= 1 and y == 3:
                        put(px, W, H, x, y, c_blu_hi, vtiles)
                    elif y <= 4:
                        put(px, W, H, x, y, c_blu_sky, vtiles)
                    else:
                        put(px, W, H, x, y, c_blu_lt, vtiles)
            # Roof reflection under blue dome (y=7, x=32..36)
            for x in range(32, 37):
                put(px, W, H, x, 7, c_blu_hi if f == 6 else c_ice, vtiles)

        # 2) Front headlight wig-wag (x=56..59, y=18..19), turn marker (54, 15), & rear taillight (x=4..7, y=16..18)
        if f in (1, 2, 5, 6):
            for x in range(56, 60):
                put(px, W, H, x, 18, c_wht if f in (2, 6) else c_blu_hi, vtiles)
            put(px, W, H, 54, 15, c_wht if f in (2, 6) else c_amb_hi, vtiles)
        else:
            put(px, W, H, 54, 15, c_amb_lo, vtiles)

        if f in (1, 2, 3):
            put(px, W, H, 5, 17, c_wht, vtiles)
            put(px, W, H, 6, 17, c_red_hi, vtiles)
        elif f in (5, 6, 7):
            put(px, W, H, 5, 17, c_red_lo, vtiles)
            put(px, W, H, 6, 17, c_red_lo, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 16. modern_campus__mc-c-campus-fountain (32x16, 12f) — 교정 음수대(타일 수조+수도꼭지)
# ==============================================================================
def anim_campus_trough(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    trough_ramp = [
        hex_rgba("#346a86"),
        hex_rgba("#20706c"),
        hex_rgba("#3c9888"),
        hex_rgba("#5490a8"),
        hex_rgba("#6cbca0"),
        hex_rgba("#86b8c8"),
        hex_rgba("#c4e0e4"),
        hex_rgba("#fcfaf4"),
    ]
    c_wht = hex_rgba("#fcfaf4")
    c_ice = hex_rgba("#eef2f2")
    c_foam = hex_rgba("#c4e0e4")
    c_cyan = hex_rgba("#86b8c8")
    c_blue = hex_rgba("#5490a8")

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Left faucet stream (spout x=10, y=3..4 -> trough y=5..6) & Right faucet stream (spout x=22, y=3..4 -> trough y=5..6)
        for spout_x, p_off in ((10, 0.0), (22, 2.1)):
            bead = 0.7 * math.sin(phase * 2.0 + p_off) + 0.3 * math.cos(phase + p_off)
            # Pouring vertical stream at y=4 (replacing dark wall under spout mouth)
            put(px, W, H, spout_x, 4, c_wht if bead > 0.1 else c_foam, vtiles)
            # Splash crest at y=5..6 directly under spout
            put(px, W, H, spout_x, 5, c_wht if bead <= 0.2 else c_ice, vtiles)
            put(px, W, H, spout_x, 6, c_foam if bead > 0.0 else c_cyan, vtiles)

        # 2) Rippling turquoise water in Left basin (x=5..13, y=5..6) & Right basin (x=18..26, y=5..6)
        for x0, x1, sp_x, p_off in ((5, 13, 10, 0.0), (18, 26, 22, 2.1)):
            for y in (5, 6):
                for x in range(x0, x1 + 1):
                    if x == sp_x:
                        continue
                    dist = abs(x - sp_x) + (0.5 if y == 6 else 0.0)
                    w = 0.75 * math.sin(dist * 1.45 - phase * 2.0 + p_off) + 0.25 * math.sin(dist * 0.9 - phase + p_off)
                    u = 0.50 + 0.44 * w - 0.06 * dist
                    put(px, W, H, x, y, ramp_pick(trough_ramp, u), vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 17. modern_campus__mc-c-campus-in-fountain (16x32, 12f) — 복도 냉온수기(스테인리스)
# ==============================================================================
def anim_hall_cooler(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    c_wht = hex_rgba("#fcfaf4")
    c_ice = hex_rgba("#eef2f2")
    c_foam = hex_rgba("#c4e0e4")
    c_cyan = hex_rgba("#86b8c8")
    c_blue = hex_rgba("#6c98cc")
    c_slate = hex_rgba("#7088a0")
    c_mint = hex_rgba("#6cbca0")
    c_panel = hex_rgba("#8088a0")

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # 1) Top LED status strip (x=5..10, y=8): traveling cold-chill indicator
        active_led = 5 + (f % 6)
        for x in range(5, 11):
            if x == active_led:
                put(px, W, H, x, 8, c_wht, vtiles)
            elif x == active_led - 1 or (active_led == 5 and x == 10):
                put(px, W, H, x, 8, c_foam, vtiles)
            elif x == 9:
                put(px, W, H, x, 8, c_cyan, vtiles)
            else:
                put(px, W, H, x, 8, c_panel, vtiles)

        # 2) Chilled water dispensing stream in recessed alcove (spout x=5..6, y=10 -> drip tray y=13)
        if 1 <= f <= 9:
            # Active chilled stream pouring down x=5..6, y=10..12
            put(px, W, H, 5, 10, c_wht if f % 2 == 1 else c_foam, vtiles)
            put(px, W, H, 6, 10, c_foam if f % 2 == 1 else c_cyan, vtiles)
            for y in (11, 12):
                w = math.sin(y * 1.6 - phase * 3.0)
                put(px, W, H, 5, y, c_wht if w > 0.1 else c_foam, vtiles)
                put(px, W, H, 6, y, c_cyan if w > -0.2 else c_blue, vtiles)
            # Tiny splash droplet beside stream at y=12
            if f % 3 == 1:
                put(px, W, H, 4, 12, c_foam, vtiles)
            elif f % 3 == 2:
                put(px, W, H, 7, 12, c_foam, vtiles)
        elif f == 10:
            # Tapering stream: falling droplet mid-air at y=11..12
            put(px, W, H, 5, 10, c_foam, vtiles)
            put(px, W, H, 5, 11, c_wht, vtiles)
            put(px, W, H, 6, 12, c_cyan, vtiles)
        else:
            # f == 11: Last droplet hitting tray at y=12..13 before returning cleanly to f=0
            put(px, W, H, 5, 12, c_foam, vtiles)
            put(px, W, H, 6, 10, c_foam, vtiles)

        # 3) Rippling water sheen across stainless drip tray (x=5..12, y=13)
        for x in range(5, 13):
            d = abs(x - 5.5)
            rip = math.sin(d * 1.4 - phase * 2.0)
            if rip > 0.45:
                put(px, W, H, x, 13, c_wht if d < 2.0 else c_foam, vtiles)
            elif rip > -0.15:
                put(px, W, H, x, 13, c_cyan, vtiles)
            elif x >= 11:
                put(px, W, H, x, 13, c_blue, vtiles)

        # 4) Eco / filter green LED gentle breath at (4, 16)
        if f in (3, 4, 5):
            put(px, W, H, 4, 16, c_foam if f == 4 else c_mint, vtiles)
            if f == 4:
                put(px, W, H, 5, 16, c_mint, vtiles)

        frames.append(im)
    return frames


# ==============================================================================
# 18. modern_campus__mc-drinking-fountain (32x16, 12f) — 음수대(스테인리스 대야 둘)
# ==============================================================================
def anim_drinking_fountain(orig: Image.Image, N: int, vtiles: set) -> list[Image.Image]:
    W, H = orig.size
    c_basin = hex_rgba("#4e4d59")
    c_basin_dk = hex_rgba("#3a3942")
    c_rip_dk = hex_rgba("#3d5488")
    c_blue = hex_rgba("#4f80d6")
    c_lt = hex_rgba("#7b9cf7")
    c_foam = hex_rgba("#dce6fc")

    # Parabolic bubbler arc cells inside left basin (nozzle at right x=11, y=6 arcing left to drain x=8, y=6..7)
    base_arc = [
        (11, 6),
        (10, 5),
        (9, 5),
        (8, 5),
        (7, 6),
        (7, 7),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        phase = TAU * f / N

        # Animate Left basin (offset 0) & Right basin (offset +16, phase shifted by 3 frames)
        for x_off, f_off in ((0, 0), (16, 3)):
            # Clear original 2 static water pixels first
            put(px, W, H, 10 + x_off, 6, c_basin, vtiles)
            put(px, W, H, 9 + x_off, 7, c_basin, vtiles)

            ph = TAU * ((f + f_off) % N) / N
            surge = math.sin(ph)  # gentle pressure variation in drinking arc

            # Draw continuous parabolic drinking water arc with traveling bright beads
            for idx, (ax, ay) in enumerate(base_arc):
                # At high pressure surge, apex (idx 2,3) rises 1px higher to y=4!
                py_arc = ay - (1 if (surge > 0.45 and idx in (2, 3)) else 0)
                px_arc = ax + x_off
                bead = math.sin(idx * 1.3 - ph * 3.0)
                if bead > 0.45:
                    col = c_foam
                elif bead > -0.25:
                    col = c_lt
                else:
                    col = c_blue
                put(px, W, H, px_arc, py_arc, col, vtiles)

            # Basin floor concentric water ripples around splash landing (x=6..11, y=6..8, preserving drain at 8+x_off,6)
            for y in (6, 7, 8):
                for bx in range(4, 12):
                    tx = bx + x_off
                    if (bx, y) == (8, 6):  # preserve dark drain hole!
                        continue
                    if (bx == 3 or bx == 12) and y == 8:
                        continue
                    # Don't overwrite bright arc pixels already drawn
                    if im.getpixel((tx, y)) in (c_foam, c_lt, c_blue):
                        continue
                    d = math.hypot(bx - 7.5, y - 6.8)
                    rip = math.sin(d * 1.8 - ph * 2.0)
                    if d < 3.6 and rip > 0.52:
                        put(px, W, H, tx, y, c_lt if d < 1.8 else c_blue, vtiles)
                    elif d < 4.2 and rip > 0.18:
                        put(px, W, H, tx, y, c_rip_dk, vtiles)

        frames.append(im)
    return frames


DISPATCH = {
    "mc-fountain": anim_mc_fountain,
    "mc-in-r13-jumbo-dept-fountain": anim_dept_fountain,
    "mc-prop-fountain-a": anim_plaza_fountain,
    "mc-in-ogv2-kr-bbq-table-4": anim_kr_bbq_table,
    "mc-ogv2-shuttle-stop-totem": anim_shuttle_totem,
    "mc-prop-kr-floor-signal": anim_kr_floor_signal,
    "mc-prop-signal-a": anim_traffic_signal,
    "mc-in-pcb3-pcb3-b2b-red-1": anim_pcbang_b2b,
    "mc-in-opus-sento-bath": anim_sento_bath,
    "mc-prop-kr-carwash-tunnel": anim_carwash_tunnel,
    "mc-ogv2-welcome-arch-banner": anim_welcome_arch,
    "mc-in-opus-izakaya-noren": anim_izakaya_noren,
    "mc-prop-kr-lantern-string": anim_kr_lantern_string,
    "mc-in-r13-jumbo-hosp-mri": anim_hosp_mri,
    "mc-prop-kr-firetruck-r": anim_kr_firetruck,
    "mc-prop-kr-patrol-car-r": anim_kr_patrol_car,
    "mc-c-campus-fountain": anim_campus_trough,
    "mc-c-campus-in-fountain": anim_hall_cooler,
    "mc-drinking-fountain": anim_drinking_fountain,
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
