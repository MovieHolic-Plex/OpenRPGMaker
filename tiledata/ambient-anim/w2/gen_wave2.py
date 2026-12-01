#!/usr/bin/env python3
"""
Wave 2 Ambient Pixel-Art Strip Animator for Worker W2 (Joseon · Desert · Snow — 19 assets).

Rules enforced:
  - Frame 0 is 100% byte-identical to origPng.
  - Binary alpha only (0 or 255).
  - Zero newly introduced pure black (#000000) pixels.
  - Strictly localized, physically grounded cyclic motion (t = f / N) using native palette ramps:
      * Pierced censer / braziers / torches / campfire: phase-lagged S-curve flame tongues,
        upward filigree firelight waves, breathing coal beds, rising sparks, warm metal glints.
      * Snow smithy: roaring stone forge fire + flying anvil sparks, synchronized steel anvil &
        hearth firelight bounce, warm 4-pane window flicker, chimney flue fire & drifting smoke.
      * Cave & ice crystals: internal helical prism light refraction, aurora vein pulses,
        sweeping facet highlights, floating luminescent motes.
      * Seal altars & rune stone: clockwise orbiting arcane/aurora seal rings, radial core breath,
        propagating carved rune waves, gentle spirit motes.
      * Joseon Geumjul altar & Agungi stove pot: rising incense/cauldron S-curve steam ribbons,
        phase-lagged breeze sway on hanging Hanji talismans, lively woodfire inside the firebox.
      * Desert plunge pools & oasis spring: cascading spout/rock-cleft water streams, outward
        concentric water ripples, upwelling foam rings, rising bath steam, desert breeze on reeds.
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
# 1. desert_east__de-brazier-stand-1 (16x32, 12f) — 놋 화로대 · 다른 그림 1 (타공 놋 뚜껑)
# ==============================================================================
def anim_de_brazier_stand_1(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_BRASS_DRK = hex_to_rgba("#7a4e14")
    C_BRASS_MID = hex_to_rgba("#a8761e")
    C_GOLD = hex_to_rgba("#d1a52e")
    C_GOLD_HI = hex_to_rgba("#ecd062")
    C_RIM_SPEC = hex_to_rgba("#fbeea6")

    C_RED = hex_to_rgba("#c45210")
    C_ORG = hex_to_rgba("#f09028")
    C_YEL = hex_to_rgba("#fcd060")
    C_WHT = hex_to_rgba("#fff4c0")

    C_TEAL = hex_to_rgba("#2aa296")
    C_AQUA = hex_to_rgba("#52c4b0")
    C_DEEP_TEAL = hex_to_rgba("#1b7e7a")

    fire_ramp = [C_BRASS_MID, C_RED, C_ORG, C_YEL, C_WHT]

    # Pierced filigree firelight slots inside the brass dome (y=5..10)
    filigree_slots: list[tuple[int, int, int]] = []
    for y in range(5, 11):
        for x in range(2, 14):
            hx = rgb_hex(opx[x, y])
            if hx in ("#c45210", "#f09028", "#fcd060", "#fff4c0"):
                base_i = {"#c45210": 1, "#f09028": 2, "#fcd060": 3, "#fff4c0": 4}[hx]
                filigree_slots.append((x, y, base_i))
            elif y in (6, 8, 10) and x in (5, 7, 8, 10) and hx == "#a8761e":
                filigree_slots.append((x, y, 0))

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Upward-licking inner flame light shining through pierced dome filigree (y=5..10)
        for sx, sy, bi in filigree_slots:
            wave = math.sin(2.0 * math.pi * (t * 2.0 + (10 - sy) * 0.16 + sx * 0.11))
            sway = math.cos(2.0 * math.pi * (t + sx * 0.19 - sy * 0.08))
            val = 0.65 * wave + 0.35 * sway
            if bi == 0:
                if val > 0.55:
                    px[sx, sy] = C_ORG if val < 0.80 else C_YEL
            else:
                delta = 1 if val > 0.38 else (-1 if val < -0.42 else 0)
                ni = max(1, min(4, bi + delta))
                if ni == 4 and sy <= 5:
                    ni = 3
                px[sx, sy] = fire_ramp[ni]

        # B. Open glowing ember & flame grate band at y=13 (x=3..12)
        grate_ramp = [C_RED, C_ORG, C_YEL, C_WHT]
        for x in range(3, 13):
            ph = math.sin(2.0 * math.pi * (t * 2.0 - x * 0.18))
            c_osc = math.cos(2.0 * math.pi * (t + x * 0.27))
            score = 0.6 * ph + 0.4 * c_osc
            if score > 0.58 and 5 <= x <= 10:
                px[x, 13] = C_WHT
            elif score > 0.12:
                px[x, 13] = C_YEL
            elif score > -0.38:
                px[x, 13] = C_ORG
            else:
                px[x, 13] = C_RED

        # Tiny side ember lick peeking from grate (y=13) & top vent heat spark (y=0)
        if f in (2, 3, 4):
            set_px(px, W, H, 7, 0, C_YEL if f == 3 else C_ORG)
        elif f in (8, 9, 10):
            set_px(px, W, H, 8, 0, C_ORG if f == 9 else C_RED)

        # C. Warm firelight reflection traveling along brass rim (y=12) & turquoise collars (y=18, 29)
        rim_shift = round(2.5 * math.sin(2.0 * math.pi * t))
        for x in range(0, 14):
            hx = rgb_hex(opx[x, 12])
            if hx in ("#fbeea6", "#ecd062", "#d1a52e", "#a8761e"):
                d = x - (3 + rim_shift)
                if d <= 0:
                    px[x, 12] = C_RIM_SPEC if d == 0 else C_GOLD_HI
                elif d <= 3:
                    px[x, 12] = C_GOLD_HI
                elif d <= 8:
                    px[x, 12] = C_GOLD
                else:
                    px[x, 12] = C_BRASS_MID

        glow = math.sin(2.0 * math.pi * t * 2.0)
        if glow > 0.4:
            px[6, 18] = C_AQUA
            px[7, 18] = C_TEAL
            px[7, 29] = C_AQUA
        elif glow < -0.4:
            px[5, 18] = C_TEAL
            px[8, 18] = C_TEAL
            px[4, 29] = C_DEEP_TEAL

        frames.append(fr)
    return frames


# ==============================================================================
# 2. desert_east__de-torch-stand-1 (16x32, 12f) — 돌 화톳대 · 다른 그림 1
# ==============================================================================
def anim_de_torch_stand_1(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_DARK = hex_to_rgba("#2a1a14")
    C_COAL = hex_to_rgba("#3e2a20")
    C_DEEP = hex_to_rgba("#7a2a08")
    C_RED = hex_to_rgba("#c45210")
    C_ORG = hex_to_rgba("#f09028")
    C_YEL = hex_to_rgba("#fcd060")
    C_WHT = hex_to_rgba("#fff4c0")

    C_BRASS_SPEC = hex_to_rgba("#fbeea6")
    C_BRASS_HI = hex_to_rgba("#ecd062")
    C_BRASS_GOLD = hex_to_rgba("#d1a52e")
    C_SAND_HI = hex_to_rgba("#f2d3a0")
    C_SAND_MID = hex_to_rgba("#e3b77e")
    C_AQUA = hex_to_rgba("#52c4b0")
    C_TEAL = hex_to_rgba("#2aa296")

    fire_ramp = [C_COAL, C_DEEP, C_RED, C_ORG, C_YEL, C_WHT]
    fire_hex = {
        "#2a1a14": 0,
        "#3e2a20": 0,
        "#7a2a08": 1,
        "#c45210": 2,
        "#f09028": 3,
        "#fcd060": 4,
        "#fff4c0": 5,
    }

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # Clear open-air flame crown y=0..5 before drawing phase-lagged tongues
        for y in range(0, 6):
            for x in range(0, W):
                px[x, y] = (0, 0, 0, 0)

        # A. Rolling coals & fire inside the brass rim (y=6..8, preserving rim pixels!)
        for y in range(6, 9):
            for x in range(2, 14):
                hx = rgb_hex(opx[x, y])
                if hx not in fire_hex:
                    continue
                bi = fire_hex[hx]
                w = math.sin(2.0 * math.pi * (t * 2.0 - (8 - y) * 0.25 + (x - 7.5) * 0.14))
                delta = 1 if w > 0.42 else (-1 if w < -0.48 else 0)
                ni = max(0 if y == 8 else 2, min(5, bi + delta))
                if ni == 5 and not (5 <= x <= 10 and y <= 7):
                    ni = 4
                px[x, y] = fire_ramp[ni]

        # B. Three phase-lagged dancing flame tongues across y=0..5 (left, center, right)
        # Base flame bed at y=5 (x=2..13) & y=4 (x=3..12)
        sway_c = round(math.sin(2.0 * math.pi * t))
        sway_l = round(math.sin(2.0 * math.pi * (t + 0.33)))
        sway_r = round(math.sin(2.0 * math.pi * (t + 0.67)))

        for x in range(2, 14):
            dist = abs(x - (7.5 + 0.4 * sway_c))
            if dist < 1.8:
                px[x, 5] = C_WHT
            elif dist < 3.6:
                px[x, 5] = C_YEL
            elif dist < 5.0:
                px[x, 5] = C_ORG
            else:
                px[x, 5] = C_RED

        # Center main tongue (peaks to y=0..1)
        cx = 7 + sway_c
        tall_c = 1 if f in (1, 2, 3, 7, 8, 9) else 0
        for dx, col4 in ((-1, C_YEL), (0, C_WHT), (1, C_YEL), (2, C_ORG)):
            set_px(px, W, H, cx + dx, 4, col4)
        set_px(px, W, H, cx - 1, 3, C_ORG)
        set_px(px, W, H, cx, 3, C_YEL if tall_c else C_ORG)
        set_px(px, W, H, cx + 1, 3, C_ORG if tall_c else C_RED)
        set_px(px, W, H, cx, 2, C_YEL if f in (2, 8) else C_ORG)
        if tall_c:
            set_px(px, W, H, cx, 1, C_ORG if f in (2, 8) else C_RED)
        if f in (2, 8):
            set_px(px, W, H, cx, 0, C_DEEP)

        # Left secondary tongue (around x=4, y=2..4)
        lx = 4 + (1 if sway_l > 0 else 0)
        tall_l = 1 if f in (3, 4, 5, 10, 11) else 0
        set_px(px, W, H, lx - 1, 4, C_RED)
        set_px(px, W, H, lx, 4, C_YEL if tall_l else C_ORG)
        set_px(px, W, H, lx, 3, C_ORG if tall_l else C_RED)
        if tall_l:
            set_px(px, W, H, lx, 2, C_RED)

        # Right secondary tongue (around x=11, y=2..4)
        rx = 11 + (-1 if sway_r < 0 else 0)
        tall_r = 1 if f in (1, 5, 6, 7, 11) else 0
        set_px(px, W, H, rx, 4, C_YEL if tall_r else C_ORG)
        set_px(px, W, H, rx + 1, 4, C_RED)
        set_px(px, W, H, rx, 3, C_ORG if tall_r else C_RED)
        if tall_r:
            set_px(px, W, H, rx, 2, C_ORG if f == 6 else C_RED)

        # Rising ember sparks (left & right alternating)
        if f in (4, 5):
            set_px(px, W, H, 4, 1 - (f - 4), C_ORG if f == 4 else C_DEEP)
        elif f in (9, 10):
            set_px(px, W, H, 11, 1 - (f - 9), C_ORG if f == 9 else C_DEEP)

        # C. Subtle firelight shimmer on brass bowl lip (y=9), stone cap (y=13), & turquoise inlay (y=18)
        glow = math.sin(2.0 * math.pi * t * 2.0)
        if glow > 0.35:
            px[3, 9] = C_BRASS_SPEC
            px[4, 13] = C_SAND_HI
            px[6, 18] = C_AQUA
        elif glow < -0.35:
            px[2, 9] = C_BRASS_GOLD
            px[4, 13] = C_SAND_MID
            px[5, 18] = C_TEAL

        frames.append(fr)
    return frames


# ==============================================================================
# 3. joseon_baram__jb-cav_brazier (16x32, 12f) — 조선 동굴 화로대 1×2
# ==============================================================================
def anim_jb_cav_brazier(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_SMK = hex_to_rgba("#947c5c")
    C_AMB_EDGE = hex_to_rgba("#a9683e")
    C_RUST = hex_to_rgba("#974f22")
    C_CORE = hex_to_rgba("#f0c070")
    C_ORG = hex_to_rgba("#e39a3b")
    C_COPPER = hex_to_rgba("#c8741a")
    C_GOLD_BRN = hex_to_rgba("#a56714")
    C_DRK_BRN = hex_to_rgba("#7a2e12")

    C_CRIM_HI = hex_to_rgba("#d4443a")
    C_CRIM = hex_to_rgba("#b82a22")
    C_RED_MID = hex_to_rgba("#9e1e1a")
    C_COAL_DRK = hex_to_rgba("#5c130a")
    C_RIM_SPEC = hex_to_rgba("#c4c6c3")
    C_RIM_MID = hex_to_rgba("#7a7e7e")
    C_RIM_SHD = hex_to_rgba("#3f4744")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # Clear flame region above coal bed (y=4..11)
        for y in range(4, 12):
            for x in range(4, 13):
                px[x, y] = (0, 0, 0, 0)

        # A. Phase-lagged S-curve cave flame (y=6..11)
        sway_base = round(0.6 * math.sin(2.0 * math.pi * t))
        sway_mid = round(math.sin(2.0 * math.pi * (t - 0.18)))
        sway_tip = round(math.sin(2.0 * math.pi * (t - 0.36)))
        stretch = 1 if f in (2, 3, 4, 8, 9) else 0

        # Row 11 (base above coals, width 5)
        bx = 6 + sway_base
        set_px(px, W, H, bx, 11, C_RUST)
        set_px(px, W, H, bx + 1, 11, C_COPPER)
        set_px(px, W, H, bx + 2, 11, C_ORG if f % 2 == 0 else C_COPPER)
        set_px(px, W, H, bx + 3, 11, C_COPPER)
        set_px(px, W, H, bx + 4, 11, C_DRK_BRN)

        # Row 10 (bright orange waist, width 5)
        mx = 6 + sway_mid
        set_px(px, W, H, mx, 10, C_AMB_EDGE)
        set_px(px, W, H, mx + 1, 10, C_ORG)
        set_px(px, W, H, mx + 2, 10, C_CORE if stretch else C_ORG)
        set_px(px, W, H, mx + 3, 10, C_ORG)
        set_px(px, W, H, mx + 4, 10, C_RUST)

        # Row 9 & Row 8 (golden-white core, width 3)
        tx9 = 7 + sway_mid
        set_px(px, W, H, tx9, 9, C_AMB_EDGE)
        set_px(px, W, H, tx9 + 1, 9, C_CORE)
        set_px(px, W, H, tx9 + 2, 9, C_RUST if not stretch else C_ORG)

        tx8 = 7 + sway_tip
        set_px(px, W, H, tx8, 8, C_SMK if not stretch else C_AMB_EDGE)
        set_px(px, W, H, tx8 + 1, 8, C_CORE if stretch else C_ORG)
        set_px(px, W, H, tx8 + 2, 8, C_AMB_EDGE)

        # Row 7 & optional stretched Row 6 tip
        set_px(px, W, H, 8 + sway_tip, 7, C_ORG if stretch else C_SMK)
        if stretch:
            set_px(px, W, H, 7 + sway_tip, 7, C_SMK)
            set_px(px, W, H, 8 + sway_tip, 6, C_SMK)

        # Tiny rising cave spark / smoke mote (f=3..5 and f=9..10)
        if f in (3, 4, 5):
            sy = 5 - (f - 3)
            set_px(px, W, H, 8 + sway_tip, sy, C_ORG if f == 3 else C_SMK)
        elif f in (9, 10):
            sy = 5 - (f - 9)
            set_px(px, W, H, 8 + sway_tip, sy, C_CRIM_HI if f == 9 else C_SMK)

        # B. Breathing crimson coal bed (y=12..14, x=6..10)
        coal_ramp = [C_COAL_DRK, C_RED_MID, C_CRIM, C_CRIM_HI, C_ORG]
        coal_hex = {
            "#5c130a": 0, "#781a14": 0, "#7d3711": 1,
            "#9e1e1a": 1, "#b82a22": 2, "#d4443a": 3,
        }
        for y in range(12, 15):
            for x in range(6, 11):
                hx = rgb_hex(opx[x, y])
                if hx in coal_hex:
                    bi = coal_hex[hx]
                    cw = math.sin(2.0 * math.pi * (t * 2.0 + x * 0.22 - y * 0.31))
                    delta = 1 if cw > 0.42 else (-1 if cw < -0.48 else 0)
                    ni = max(0, min(4 if y == 12 else 3, bi + delta))
                    px[x, y] = coal_ramp[ni]

        # C. Warm firelight flicker on copper bowl belly (y=15..17) & iron rim (y=14, 16)
        glow = math.sin(2.0 * math.pi * t * 2.0)
        if glow > 0.40:
            px[6, 14] = C_RIM_SPEC
            px[6, 15] = C_ORG
            px[8, 15] = C_COPPER
            px[7, 16] = C_ORG
        elif glow < -0.40:
            px[6, 14] = C_RIM_SHD
            px[3, 16] = C_RIM_SHD
            px[6, 15] = C_GOLD_BRN

        frames.append(fr)
    return frames


# ==============================================================================
# 4. snow_north__sn-lamp-post (16x32, 12f) — 불바구니 기둥
# ==============================================================================
def anim_sn_lamp_post(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_OUT = hex_to_rgba("#071528")
    C_IRON_LIT = hex_to_rgba("#7888a0")
    C_IRON_MID = hex_to_rgba("#5a6680")
    C_IRON_DRK = hex_to_rgba("#414a60")
    C_EMB = hex_to_rgba("#b5561c")
    C_ORG = hex_to_rgba("#e8922e")
    C_YEL = hex_to_rgba("#fbcf6a")
    C_WOOD_HI = hex_to_rgba("#aa7e50")
    C_WOOD_MID = hex_to_rgba("#8e623c")

    fire_ramp = [C_EMB, C_ORG, C_YEL]
    fire_hex = {"#b5561c": 0, "#e8922e": 1, "#fbcf6a": 2}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Rolling charcoal & flame glow across top basket opening (y=4..7, x=3..12)
        for y in range(4, 8):
            for x in range(3, 13):
                hx = rgb_hex(opx[x, y])
                if hx not in fire_hex:
                    continue
                bi = fire_hex[hx]
                w = math.sin(2.0 * math.pi * (t * 2.0 - math.hypot(x - 7.5, y - 5.2) * 0.32 + x * 0.13))
                delta = 1 if w > 0.38 else (-1 if w < -0.45 else 0)
                ni = max(0, min(2, bi + delta))
                if y == 7 and ni == 2:
                    ni = 1
                px[x, y] = fire_ramp[ni]

        # B. Licking flame tongues rising out of the iron basket (y=0..3, x=5..10)
        sway = round(math.sin(2.0 * math.pi * t))
        cx = 7 + sway
        sx = 9 - (1 if sway > 0 else 0)

        # Flame licking over back rim at y=3 & y=2
        set_px(px, W, H, cx, 3, C_YEL if f % 3 != 0 else C_ORG)
        set_px(px, W, H, cx + 1, 3, C_ORG)
        set_px(px, W, H, sx, 3, C_ORG if f % 2 == 1 else C_EMB)

        if f in (1, 2, 3, 6, 7, 8, 9):
            set_px(px, W, H, cx, 2, C_ORG if f in (2, 7, 8) else C_EMB)
            set_px(px, W, H, cx - 1, 2, C_OUT)
            set_px(px, W, H, cx + 1, 2, C_OUT)
            if f in (2, 7, 8):
                set_px(px, W, H, cx, 1, C_EMB)
                set_px(px, W, H, cx, 0, C_OUT)
            else:
                set_px(px, W, H, cx, 1, C_OUT)

        # Tiny glowing cold-night spark rising at f=3..4 and f=9..10
        if f == 3:
            set_px(px, W, H, 6, 1, C_YEL)
        elif f == 4:
            set_px(px, W, H, 5, 0, C_EMB)
        elif f == 9:
            set_px(px, W, H, 10, 1, C_ORG)
        elif f == 10:
            set_px(px, W, H, 10, 0, C_EMB)

        # C. Glowing coals seen between vertical iron cage ribs (y=9..10, x in 5,7,9,11)
        for rx_bar in (5, 7, 9, 11):
            for ry_bar in (9, 10):
                ph = math.sin(2.0 * math.pi * (t * 2.0 + rx_bar * 0.21 - ry_bar * 0.3))
                if ph > 0.55 and ry_bar == 9 and rx_bar in (7, 9):
                    px[rx_bar, ry_bar] = C_YEL
                elif ph > 0.05:
                    px[rx_bar, ry_bar] = C_ORG
                else:
                    px[rx_bar, ry_bar] = C_EMB

        # D. Warm firelight glint on iron rim (y=8) & top of log post (y=13..14)
        glow = math.sin(2.0 * math.pi * t * 2.0)
        if glow > 0.4:
            px[5, 8] = C_IRON_LIT
            px[6, 8] = C_IRON_LIT
            px[7, 13] = C_WOOD_HI
        elif glow < -0.4:
            px[4, 8] = C_IRON_MID
            px[6, 13] = C_WOOD_MID

        frames.append(fr)
    return frames


# ==============================================================================
# 5. snow_north__sn-smithy (64x64, 12f) — 대장간(돌 화덕 굴뚝, 열린 앞 차양, 모루 불빛)
# ==============================================================================
def anim_sn_smithy(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_SOOT = hex_to_rgba("#170e08")
    C_EMB = hex_to_rgba("#b5561c")
    C_ORG = hex_to_rgba("#e8922e")
    C_YEL = hex_to_rgba("#fbcf6a")
    C_WHT = hex_to_rgba("#f6f9fd")
    C_SNOW_MID = hex_to_rgba("#dce5f1")
    C_SNOW_SHD = hex_to_rgba("#bccade")
    C_SMK_LIT = hex_to_rgba("#97a8c6")
    C_SMK_MID = hex_to_rgba("#7888a0")
    C_SMK_DRK = hex_to_rgba("#5a6680")
    C_CHAR = hex_to_rgba("#2a3042")
    C_ICE = hex_to_rgba("#98cfdc")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # Bellows surge wave (2 surges per 12-frame loop: peaks around f=3 and f=9)
        surge = math.sin(2.0 * math.pi * t * 2.0)

        # A. Open front-awning stone forge firebox (x=51..56, y=48..53)
        for y in range(48, 54):
            for x in range(51, 57):
                hx = rgb_hex(opx[x, y])
                if hx not in ("#170e08", "#b5561c", "#e8922e", "#fbcf6a"):
                    continue
                cx_dist = abs(x - (53.5 + 0.45 * math.sin(2.0 * math.pi * (t * 2.0 - (53 - y) * 0.18))))
                height_drive = (y - 47.6) * 0.52 + 0.55 * surge - cx_dist * 0.48
                if height_drive > 2.45 and 52 <= x <= 55 and y >= 51:
                    px[x, y] = C_WHT if (f in (3, 9) and y == 52 and x in (53, 54)) else C_YEL
                elif height_drive > 1.55:
                    px[x, y] = C_YEL
                elif height_drive > 0.78:
                    px[x, y] = C_ORG
                elif height_drive > 0.15:
                    px[x, y] = C_EMB
                else:
                    px[x, y] = C_SOOT

        # Warm brick arch & hearth lip bounce around the forge mouth (y=47, y=54)
        if surge > 0.3:
            px[53, 47] = C_YEL
            px[54, 47] = C_YEL
            px[52, 54] = C_EMB
            px[53, 54] = C_ORG
            px[54, 54] = C_EMB
        elif surge < -0.35:
            px[53, 47] = C_EMB
            px[54, 47] = C_EMB
            px[53, 54] = C_SMK_DRK

        # Flying forge sparks drifting under the dark awning toward the anvil (x=47..51, y=49..53)
        spark_paths = {
            1: [(50, 50, C_YEL)],
            2: [(49, 49, C_ORG), (50, 52, C_YEL)],
            3: [(48, 49, C_EMB), (49, 51, C_ORG)],
            4: [(48, 51, C_EMB)],
            7: [(50, 51, C_YEL)],
            8: [(49, 50, C_ORG), (50, 49, C_YEL)],
            9: [(48, 50, C_EMB), (49, 48, C_ORG)],
            10: [(48, 48, C_EMB)],
        }
        for sx, sy, scol in spark_paths.get(f, []):
            set_px(px, W, H, sx, sy, scol)

        # B. Steel anvil firelight reflection ("모루 불빛", x=42..47, y=52..53)
        # Right horn of the anvil (x=45..47, y=52..53) faces the roaring forge!
        if surge > 0.35:
            px[46, 52] = C_YEL
            px[47, 52] = C_ORG
            px[44, 52] = C_SNOW_MID
            px[47, 53] = C_EMB
        elif surge > -0.15:
            px[46, 52] = C_SNOW_SHD
            px[47, 52] = C_EMB
        else:
            px[46, 52] = C_SMK_DRK
            px[47, 52] = C_SMK_MID

        # C. Stone chimney flue fire throat (x=52..54, y=4..7) & rising smoke/sparks (y=1..5)
        flue_wave = math.sin(2.0 * math.pi * (t * 2.0 - 0.15))
        px[53, 6] = C_YEL if flue_wave > -0.2 else C_ORG
        px[54, 6] = C_YEL if flue_wave > 0.4 else C_ORG
        px[52, 6] = C_ORG if flue_wave > 0.25 else C_EMB
        px[53, 5] = C_ORG if flue_wave > 0.1 else C_EMB
        px[54, 5] = C_YEL if flue_wave > 0.45 else (C_ORG if flue_wave > -0.2 else C_EMB)
        px[52, 5] = C_EMB if flue_wave > 0.35 else C_SOOT
        if flue_wave > 0.4:
            px[53, 4] = C_EMB

        # Gentle smoke puff & tiny spark rising up chimney face (x=52..56, y=1..4, clear at f=0)
        chimney_puffs = {
            1: [(53, 4, C_SMK_DRK)],
            2: [(53, 3, C_SMK_MID), (54, 4, C_EMB)],
            3: [(53, 2, C_SMK_LIT), (54, 3, C_SMK_MID)],
            4: [(54, 2, C_SNOW_SHD), (55, 2, C_SMK_LIT)],
            5: [(55, 1, C_SMK_LIT)],
            7: [(53, 4, C_EMB), (54, 4, C_SMK_DRK)],
            8: [(53, 3, C_ORG), (54, 3, C_SMK_MID)],
            9: [(54, 2, C_SMK_LIT), (53, 2, C_EMB)],
            10: [(54, 1, C_SNOW_SHD), (55, 2, C_SMK_MID)],
            11: [(55, 1, C_SMK_MID)],
        }
        for cx_s, cy_s, ccol in chimney_puffs.get(f, []):
            set_px(px, W, H, cx_s, cy_s, ccol)

        # D. Left 4-pane smithy window warm hearth flicker (x in 7,9,11,13; y in 41..43, 45..48)
        win_glow = math.sin(2.0 * math.pi * (t + 0.2))
        for wy in (41, 42, 43, 45, 46, 47, 48):
            for wx in (7, 9, 11, 13):
                dist = (wy - 41) * 0.42 + (wx - 7) * 0.12 - win_glow * 1.15
                if dist < 0.85:
                    px[wx, wy] = C_YEL
                elif dist < 2.35:
                    px[wx, wy] = C_ORG
                else:
                    px[wx, wy] = C_EMB

        # Snowy window sill reflection (y=49, x=7..12) + eaves icicle glint (61,30), (56,31)
        if win_glow > 0.45:
            px[10, 49] = C_WHT
            px[11, 49] = C_SNOW_MID
        if f in (4, 5):
            px[61, 30] = C_WHT
        elif f in (10, 11):
            px[56, 31] = C_WHT
            px[61, 30] = C_ICE

        frames.append(fr)
    return frames


# ==============================================================================
# 6. desert_east__de-seal-altar (32x32, 8f) — 봉인 제단(사암 제단·봉인)
# ==============================================================================
def anim_de_seal_altar(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_SEAL_DRK = hex_to_rgba("#135a5c")
    C_SEAL_DEEP = hex_to_rgba("#1b7e7a")
    C_SEAL_MID = hex_to_rgba("#2aa296")
    C_SEAL_AQUA = hex_to_rgba("#52c4b0")
    C_GOLD_DRK = hex_to_rgba("#7a4e14")
    C_GOLD = hex_to_rgba("#d1a52e")
    C_GOLD_HI = hex_to_rgba("#ecd062")
    C_CORE_WHT = hex_to_rgba("#fbeea6")

    C_FRIEZE_0 = hex_to_rgba("#1f2c64")
    C_FRIEZE_1 = hex_to_rgba("#2c4490")
    C_FRIEZE_2 = hex_to_rgba("#4366b8")
    C_FRIEZE_3 = hex_to_rgba("#74a0dc")

    seal_ring_ramp = [C_SEAL_DRK, C_SEAL_DEEP, C_SEAL_MID, C_SEAL_AQUA, C_CORE_WHT]
    frieze_ramp = [C_FRIEZE_0, C_FRIEZE_1, C_FRIEZE_2, C_FRIEZE_3, C_SEAL_AQUA]
    frieze_hex = {
        "#1f2c64": 0, "#2c4490": 1, "#4366b8": 2, "#74a0dc": 3, "#52c4b0": 4,
    }

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()
        pulse = math.sin(2.0 * math.pi * t)

        # A. Top surface circular arcane seal: clockwise orbiting turquoise energy + golden core breath
        for y in range(3, 12):
            for x in range(9, 23):
                hx = rgb_hex(opx[x, y])
                dx = (x - 15.5) / 1.25
                dy = y - 7.0
                ang = math.atan2(dy, dx)  # -pi..pi

                if hx in ("#135a5c", "#1b7e7a", "#2aa296", "#52c4b0"):
                    # Smooth clockwise traveling wave around seal ring
                    orb = math.sin(ang - 2.0 * math.pi * t)
                    orb2 = math.sin(2.0 * (ang - 2.0 * math.pi * t))
                    val = 0.7 * orb + 0.3 * orb2
                    if val > 0.72:
                        px[x, y] = C_CORE_WHT
                    elif val > 0.25:
                        px[x, y] = C_SEAL_AQUA
                    elif val > -0.25:
                        px[x, y] = C_SEAL_MID
                    elif val > -0.68:
                        px[x, y] = C_SEAL_DEEP
                    else:
                        px[x, y] = C_SEAL_DRK
                elif hx in ("#fbeea6", "#ecd062") and 13 <= x <= 18 and 5 <= y <= 9:
                    # Central golden seal eye breath
                    r_c = math.hypot(x - 15.5, y - 7.0)
                    c_val = pulse - r_c * 0.32
                    if c_val > 0.05:
                        px[x, y] = C_CORE_WHT
                    elif c_val > -0.65:
                        px[x, y] = C_GOLD_HI
                    else:
                        px[x, y] = C_GOLD
                elif hx in ("#d1a52e", "#7a4e14"):
                    # Subtle gold border shimmer following the orbiting wave
                    orb_g = math.sin(ang - 2.0 * math.pi * t + 0.5)
                    if hx == "#d1a52e" and orb_g > 0.68:
                        px[x, y] = C_GOLD_HI
                    elif hx == "#7a4e14" and orb_g > 0.55:
                        px[x, y] = C_GOLD

        # B. Propagating rune wave across the lapis-lazuli waist frieze (x=5..26, y=19..21)
        for y in range(19, 22):
            for x in range(5, 27):
                hx = rgb_hex(opx[x, y])
                if hx not in frieze_hex:
                    continue
                bi = frieze_hex[hx]
                fw = math.sin(2.0 * math.pi * (t - (x - 5) / 11.0))
                delta = 1 if fw > 0.45 else (-1 if fw < -0.52 else 0)
                ni = max(0, min(4 if y == 20 else 3, bi + delta))
                px[x, y] = frieze_ramp[ni]

        # Gold molding glint above frieze (y=18)
        glint_x = 5 + int((f * 20) // N)
        if rgb_hex(opx[glint_x, 18]) == "#d1a52e":
            px[glint_x, 18] = C_GOLD_HI

        # C. Gentle floating arcane motes above the top seal slab (f=1..7, clear at f=0)
        motes_l = {1: (12, 5), 2: (12, 4), 3: (11, 3), 4: (12, 2), 5: (12, 0)}
        motes_r = {3: (19, 5), 4: (19, 4), 5: (20, 3), 6: (19, 2), 7: (19, 0)}
        if f in motes_l:
            mx, my = motes_l[f]
            set_px(px, W, H, mx, my, C_SEAL_AQUA if f <= 3 else C_FRIEZE_3)
        if f in motes_r:
            mx, my = motes_r[f]
            set_px(px, W, H, mx, my, C_CORE_WHT if f == 4 else C_SEAL_AQUA)

        frames.append(fr)
    return frames


# ==============================================================================
# 7. joseon_baram__jb-cav_crystal_b (32x16, 8f) — 조선 동굴 수정 군락 B 2×1
# ==============================================================================
def anim_jb_cav_crystal_b(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_DEEP = hex_to_rgba("#14204a")
    C_DARK = hex_to_rgba("#2d4061")
    C_EDGE = hex_to_rgba("#556061")
    C_BODY = hex_to_rgba("#6a72b0")
    C_GLOW = hex_to_rgba("#a8b0e0")
    C_ROCK_GLINT = hex_to_rgba("#929491")

    crys_ramp = [C_DEEP, C_DARK, C_EDGE, C_BODY, C_GLOW]
    crys_hex = {
        "#14204a": 0,
        "#2d4061": 1,
        "#556061": 2,
        "#6a72b0": 3,
        "#a8b0e0": 4,
    }

    # Floating luminous cave motes around left & right clusters (f=1..7)
    mote_a = {1: (6, 4), 2: (6, 3), 3: (7, 2), 4: (7, 1), 5: (6, 0)}
    mote_b = {2: (18, 6), 3: (18, 5), 4: (19, 4), 5: (19, 3), 6: (18, 2), 7: (18, 1)}
    mote_c = {1: (29, 4), 2: (30, 3), 3: (30, 2), 4: (29, 1)}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Upward refractive luminescence sweeping through left (x<18) & right (x>=18) clusters
        for y in range(0, 13):
            for x in range(0, W):
                hx = rgb_hex(opx[x, y])
                if hx not in crys_hex:
                    continue
                bi = crys_hex[hx]
                cluster_ph = 0.0 if x < 18 else 0.38
                wave = math.sin(2.0 * math.pi * (t + cluster_ph - (12 - y) / 9.0 - (x % 8) * 0.04))
                delta = 0
                if bi == 4:
                    delta = 0 if wave > -0.35 else -1
                else:
                    if wave > 0.46:
                        delta = 1
                        if wave > 0.84 and bi >= 2:
                            delta = 2
                    elif wave < -0.58 and bi > 0:
                        delta = -1
                ni = max(0, min(4, bi + delta))
                px[x, y] = crys_ramp[ni]

        # Subtle crystal tip gleam at (10, 0) and (27, 0)
        if f in (3, 4):
            px[10, 0] = C_GLOW
        if f in (6, 7):
            px[27, 0] = C_GLOW

        # B. Drifting luminescence motes in cave air
        if f in mote_a:
            mx, my = mote_a[f]
            if px[mx, my][3] == 0:
                set_px(px, W, H, mx, my, C_GLOW if f in (2, 3) else C_BODY)
        if f in mote_b:
            mx, my = mote_b[f]
            if px[mx, my][3] == 0:
                set_px(px, W, H, mx, my, C_GLOW if f in (4, 5) else (C_BODY if f < 6 else C_DARK))
        if f in mote_c:
            mx, my = mote_c[f]
            if px[mx, my][3] == 0:
                set_px(px, W, H, mx, my, C_BODY if f != 2 else C_GLOW)

        # Faint mineral reflection on rock seam (11, 11)
        if f in (2, 3, 4):
            px[11, 11] = C_GLOW if f == 3 else C_ROCK_GLINT

        frames.append(fr)
    return frames


# ==============================================================================
# 8. joseon_baram__jb-cav_crystal_c (16x32, 8f) — 조선 동굴 수정 기둥 C 1×2
# ==============================================================================
def anim_jb_cav_crystal_c(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_DEEP = hex_to_rgba("#14204a")
    C_DARK = hex_to_rgba("#2d4061")
    C_EDGE = hex_to_rgba("#556061")
    C_BODY = hex_to_rgba("#6a72b0")
    C_GLOW = hex_to_rgba("#a8b0e0")

    crys_ramp = [C_DEEP, C_DARK, C_EDGE, C_BODY, C_GLOW]
    crys_hex = {
        "#14204a": 0,
        "#2d4061": 1,
        "#556061": 2,
        "#6a72b0": 3,
        "#a8b0e0": 4,
    }

    mote_l = {1: (4, 21), 2: (3, 19), 3: (3, 17), 4: (4, 15), 5: (4, 13), 6: (5, 10)}
    mote_r = {2: (11, 22), 3: (12, 20), 4: (12, 18), 5: (11, 16), 6: (11, 14), 7: (10, 11)}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Helical upward light band climbing the tall crystal obelisk (y=4..28)
        for y in range(4, 29):
            for x in range(5, 11):
                hx = rgb_hex(opx[x, y])
                if hx not in crys_hex:
                    continue
                bi = crys_hex[hx]
                # Helical phase: upward travel + facet twist across x
                wave = math.sin(2.0 * math.pi * (t - (28 - y) / 13.0 - (x - 6) * 0.08))
                delta = 0
                if bi == 4:
                    delta = 0 if wave > -0.30 else -1
                else:
                    if wave > 0.42:
                        delta = 1
                        if wave > 0.80 and bi >= 1:
                            delta = 2
                    elif wave < -0.58 and bi > 0:
                        delta = -1
                ni = max(0, min(4, bi + delta))
                px[x, y] = crys_ramp[ni]

        # Apex star gleam when upward pulse reaches spire tip (y=3..5)
        if f in (5, 6):
            px[8, 4] = C_GLOW
            if f == 6:
                set_px(px, W, H, 8, 3, C_BODY)

        # B. Rising luminescent spore motes beside crystal facets
        if f in mote_l:
            mx, my = mote_l[f]
            if px[mx, my][3] == 0:
                set_px(px, W, H, mx, my, C_GLOW if f in (3, 4) else C_BODY)
        if f in mote_r:
            mx, my = mote_r[f]
            if px[mx, my][3] == 0:
                set_px(px, W, H, mx, my, C_GLOW if f in (4, 5) else (C_BODY if f < 7 else C_DARK))

        frames.append(fr)
    return frames


# ==============================================================================
# 9. joseon_baram__jb-geumjul_altar (48x32, 8f) — 조선 금줄 제단 3×2
# ==============================================================================
def anim_jb_geumjul_altar(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_PAP_HI = hex_to_rgba("#e8e4e0")
    C_PAP_LIT = hex_to_rgba("#dee0dd")
    C_PAP_MID = hex_to_rgba("#d3d0cc")
    C_PAP_WARM = hex_to_rgba("#baaea5")
    C_SMK_WARM = hex_to_rgba("#9a8a80")
    C_SMK_GRY = hex_to_rgba("#7a7e7e")

    C_EMB_HI = hex_to_rgba("#df9050")
    C_EMB_MID = hex_to_rgba("#c6773b")
    C_ROPE_HI = hex_to_rgba("#df9050")
    C_ROPE_MID = hex_to_rgba("#af632e")
    C_ROPE_SHD = hex_to_rgba("#874c29")
    C_ROPE_DRK = hex_to_rgba("#653819")

    C_ALTAR_TOP = hex_to_rgba("#816a56")
    C_STONE_MID = hex_to_rgba("#929491")
    C_STONE_DRK = hex_to_rgba("#595b58")

    # Background restoration behind the 3 hanging Geumjul paper/charcoal strips when their lower tips sway +1px right:
    # Strip 1: x=18..19, y=18..22 (hangs in front of left stone cairn edge / gap / altar top)
    # Strip 2: x=26..27, y=18..22 (hangs in front of gap / right stone cairn edge / altar top)
    # Strip 3: x=42..43, y=15..19 (hangs in open air on right)
    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Sacred incense ember glow at (24, 9) & delicate rising S-curve smoke ribbon (y=2..8)
        emb_pulse = math.sin(2.0 * math.pi * t)
        px[24, 9] = C_EMB_HI if emb_pulse > 0.25 else (C_EMB_MID if emb_pulse > -0.45 else C_ROPE_MID)

        # Continuous S-curve incense smoke rising from center offering bowl (x=22..26, y=2..8)
        # Clear default static smoke tip at y=8 first so ribbon glides smoothly
        for x in range(21, 27):
            px[x, 8] = (0, 0, 0, 0)

        for y in range(2, 9):
            # Upward phase: 1 full curl over 8 frames
            ph = 2.0 * math.pi * ((8 - y) / 6.5 - t)
            sx = round(23.5 + 1.15 * math.sin(ph))
            if y >= 7:
                set_px(px, W, H, sx, y, C_PAP_MID if y == 8 else C_SMK_WARM)
                set_px(px, W, H, sx + 1, y, C_SMK_GRY)
            elif y >= 4:
                if (y + f) % 4 != 0:
                    set_px(px, W, H, sx, y, C_SMK_WARM if y == 6 else C_SMK_GRY)
            else:
                # Top faint dissipation wisps (active mid-cycle so loop is airy)
                if (y + f) % 3 == 0:
                    set_px(px, W, H, sx, y, C_SMK_GRY)

        # B. Gentle mountain breeze swaying the 3 hanging Geumjul strips (phase-lagged)
        # Sway schedule across f=1..7: smooth rightward breeze on f=2,3,4 and flutter on f=6,7
        # 1) Right hanging charcoal/paper tassel (x=42..43, y=15..19, in open air)
        if f in (2, 3, 4):
            for y in range(17, 20):
                c0, c1 = opx[42, y], opx[43, y]
                px[42, y] = (0, 0, 0, 0)
                set_px(px, W, H, 43, y, c0)
                if y >= 18 or f == 3:
                    set_px(px, W, H, 44, y, c1)
                else:
                    set_px(px, W, H, 43, y, c1)
        elif f in (6, 7):
            px[42, 18] = C_SMK_WARM
            px[42, 19] = C_SMK_GRY

        # 2) Left Hanji paper talisman (x=18..19, y=18..22) & Center-Right Hanji talisman (x=26..27, y=18..22)
        if f in (2, 3, 4):
            # Lower tips (y=20..22) shift +1px right in the breeze
            for y in (20, 21, 22):
                c_l0, c_l1 = opx[18, y], opx[19, y]
                # Restore background exposed at x=18
                px[18, y] = C_ALTAR_TOP if y == 22 else C_STONE_DRK
                px[19, y] = C_PAP_LIT if f == 3 and y <= 21 else c_l0
                px[20, y] = c_l1

            if f in (3, 4):
                for y in (20, 21, 22):
                    c_r0, c_r1 = opx[26, y], opx[27, y]
                    px[26, y] = C_ALTAR_TOP if y == 22 else (0, 0, 0, 0)
                    px[27, y] = C_PAP_HI if f == 3 and y <= 21 else c_r0
                    px[28, y] = c_r1
        else:
            # Subtle cloth light ripple along the white Hanji paper folds when vertical
            for y in range(18, 23):
                w_p = math.sin(2.0 * math.pi * (t - (y - 18) * 0.22))
                if w_p > 0.45:
                    px[18, y] = C_PAP_HI
                    px[26, y] = C_PAP_HI
                elif w_p < -0.45:
                    px[18, y] = C_PAP_WARM
                    px[26, y] = C_PAP_MID

        # C. Sacred golden light pulse traveling along the braided Geumjul straw rope (x=3..45, y=12..17)
        for y in range(12, 18):
            for x in range(3, 46):
                # Exclude center earthen vessel (x=20..28, y=11..15)
                if 20 <= x <= 28 and y <= 15:
                    continue
                hx = rgb_hex(opx[x, y])
                if hx in ("#df9050", "#af632e", "#874c29"):
                    rw = math.sin(2.0 * math.pi * (t - abs(x - 24.0) / 18.0))
                    if rw > 0.58:
                        px[x, y] = C_ROPE_HI
                    elif rw > 0.05:
                        px[x, y] = C_ROPE_MID
                    elif rw < -0.58 and hx != "#df9050":
                        px[x, y] = C_ROPE_DRK
                    else:
                        px[x, y] = C_ROPE_SHD

        # D. Faint sacred spirit motes hovering above the twin stone cairns (x=13..14 & x=32..33)
        if f in (1, 2, 3):
            set_px(px, W, H, 13, 8 - (f - 1), C_PAP_LIT if f == 2 else C_SMK_GRY)
        if f in (5, 6, 7):
            set_px(px, W, H, 33, 8 - (f - 5), C_PAP_LIT if f == 6 else C_SMK_GRY)

        frames.append(fr)
    return frames


# ==============================================================================
# 10. joseon_baram__jb-stove_pot (32x32, 8f) — 조선 가마솥 부뚜막 2×2
# ==============================================================================
def anim_jb_stove_pot(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_SOOT = hex_to_rgba("#1c2523")
    C_SMK_DRK = hex_to_rgba("#2c3433")
    C_IRON_DRK = hex_to_rgba("#3f4744")
    C_IRON_MID = hex_to_rgba("#556061")
    C_IRON_LIT = hex_to_rgba("#7a7e7e")
    C_STEAM_HI = hex_to_rgba("#a2a4a6")

    C_FLAME_HI = hex_to_rgba("#dcb680")
    C_FLAME_ORG = hex_to_rgba("#e39a3b")
    C_FLAME_COP = hex_to_rgba("#c8741a")
    C_EMB_BRN = hex_to_rgba("#6b5040")
    C_CLAY_MAIN = hex_to_rgba("#c89a66")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Lively woodfire dancing inside the arched Agungi firebox (x=9..19, y=20..25)
        for y in range(20, 26):
            for x in range(9, 20):
                # Keep clay corners untouched if outside dark firebox
                if rgb_hex(opx[x, y]) in ("#c89a66", "#dcb680"):
                    continue
                px[x, y] = C_SOOT

        # Four phase-lagged woodfire tongues licking up inside x=10..18, y=21..25
        tongues = [(11, 0.0), (13, 0.35), (15, 0.70), (17, 0.18)]
        for tx, ph in tongues:
            val = math.sin(2.0 * math.pi * (t + ph))
            sway = 1 if math.cos(2.0 * math.pi * (t + ph)) > 0.5 else 0
            cx = max(10, min(18, tx + sway))
            # Coal base at y=25
            px[cx, 25] = C_FLAME_ORG if val > 0.3 else C_FLAME_COP
            if cx - 1 >= 10:
                px[cx - 1, 25] = C_FLAME_COP if val > 0.0 else C_EMB_BRN
            # Flame body at y=24
            px[cx, 24] = C_FLAME_HI if val > 0.55 else (C_FLAME_ORG if val > -0.25 else C_FLAME_COP)
            # Upper licks at y=23 & y=22
            if val > -0.05:
                px[cx, 23] = C_FLAME_ORG if val > 0.55 else C_FLAME_COP
            if val > 0.48:
                px[cx, 22] = C_FLAME_COP
                px[cx, 21] = C_SMK_DRK
            else:
                # Warm soot swirl inside top of firebox (y=20..22)
                sy_smk = 20 + ((tx + f) % 3)
                if px[cx, sy_smk] == C_SOOT:
                    px[cx, sy_smk] = C_SMK_DRK

        # Warm firelight reflection on clay hearth apron (y=24..25)
        hearth_glow = math.sin(2.0 * math.pi * t)
        if hearth_glow > 0.3:
            px[8, 24] = C_FLAME_HI
            px[20, 24] = C_FLAME_HI
        elif hearth_glow < -0.35:
            px[5, 25] = C_CLAY_MAIN
            px[26, 25] = C_CLAY_MAIN

        # B. Two simmering steam ribbons escaping from under the iron cauldron lid (f=1..7)
        # Left lid seam steam (rising from x=6, y=10 -> y=3)
        ly = 11 - f  # f=1->10, ..., f=7->4
        lx = 6 + round(0.8 * math.sin(2.0 * math.pi * (f / 8.0)))
        if px[lx, ly][3] == 0:
            set_px(px, W, H, lx, ly, C_STEAM_HI if f <= 4 else C_IRON_LIT)
        if ly + 1 <= 10 and px[lx + 1, ly + 1][3] == 0:
            set_px(px, W, H, lx + 1, ly + 1, C_IRON_LIT if f <= 4 else C_IRON_MID)

        # Right-top lid knob steam curl (rising from x=16..18, y=8 -> y=2)
        if f >= 2:
            ry = 10 - f  # f=2->8, ..., f=7->3
            rx = 16 + (1 if f in (3, 4, 5) else 0)
            if px[rx, ry][3] == 0:
                set_px(px, W, H, rx, ry, C_STEAM_HI if f <= 4 else C_IRON_LIT)
            if f <= 5 and px[rx - 1, ry + 1][3] == 0:
                set_px(px, W, H, rx - 1, ry + 1, C_IRON_MID)

        # Subtle specular sheen shift on hot iron cauldron dome (x=7..11, y=11..13)
        if f in (2, 3):
            px[11, 11] = C_STEAM_HI
            px[12, 12] = C_STEAM_HI
        elif f in (6, 7):
            px[11, 12] = C_IRON_LIT

        frames.append(fr)
    return frames


# ==============================================================================
# 11. snow_north__sn-ice-crystal (16x32, 8f) — 얼음 결정 무리
# ==============================================================================
def anim_sn_ice_crystal(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_DEEP = hex_to_rgba("#4486a2")
    C_MID = hex_to_rgba("#68aac0")
    C_LITE = hex_to_rgba("#98cfdc")
    C_AURORA = hex_to_rgba("#3fae8c")
    C_WHT = hex_to_rgba("#f6f9fd")

    ice_ramp = [C_DEEP, C_MID, C_LITE, C_WHT]
    ice_hex = {"#4486a2": 0, "#68aac0": 1, "#98cfdc": 2, "#f6f9fd": 3}

    # Cold air frost/aurora motes beside left & right crystal tips (f=1..7)
    mote_l = {1: (2, 12), 2: (2, 11), 3: (1, 10), 4: (2, 9), 5: (2, 8)}
    mote_r = {2: (14, 10), 3: (14, 9), 4: (13, 8), 5: (13, 7), 6: (14, 6), 7: (13, 5)}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Upward prism light refraction + internal aurora emerald vein pulse
        for y in range(2, 31):
            for x in range(0, W):
                hx = rgb_hex(opx[x, y])
                if hx == "#3fae8c":
                    # Central aurora core vein (x=8, y=7..20) pulses & sends white-cyan sparks upward
                    aw = math.sin(2.0 * math.pi * (t - (20 - y) / 9.0))
                    if aw > 0.68:
                        px[x, y] = C_WHT if y <= 12 else C_LITE
                    elif aw < -0.58:
                        px[x, y] = C_MID
                    else:
                        px[x, y] = C_AURORA
                elif hx in ice_hex:
                    bi = ice_hex[hx]
                    # Diagonal facet specular band sweeping up all 3 crystal spires
                    fw = math.sin(2.0 * math.pi * (t - (30 - y) / 12.0 - x * 0.06))
                    # Secondary aurora tint bleeding into adjacent facet at x=7,9 when vein surges
                    if x in (7, 9) and 8 <= y <= 19 and fw > 0.65:
                        px[x, y] = C_AURORA if x == 9 else C_WHT
                        continue
                    delta = 0
                    if bi == 3:
                        delta = 0 if fw > -0.25 else -1
                    else:
                        if fw > 0.50:
                            delta = 1
                            if fw > 0.85 and bi >= 1:
                                delta = 2
                        elif fw < -0.60 and bi > 0:
                            delta = -1
                    ni = max(0, min(3, bi + delta))
                    px[x, y] = ice_ramp[ni]

        # Apex crystal star twinkle above main spire (y=1) on peak frame f=4..5
        if f in (4, 5):
            set_px(px, W, H, 7 if f == 4 else 8, 1, C_WHT if f == 4 else C_LITE)

        # B. Floating frost & aurora motes
        if f in mote_l:
            mx, my = mote_l[f]
            if px[mx, my][3] == 0:
                set_px(px, W, H, mx, my, C_WHT if f == 3 else C_LITE)
        if f in mote_r:
            mx, my = mote_r[f]
            if px[mx, my][3] == 0:
                set_px(px, W, H, mx, my, C_AURORA if f in (4, 5) else C_LITE)

        frames.append(fr)
    return frames


# ==============================================================================
# 12. snow_north__sn-rune-stone (16x32, 8f) — 새김 돌(추상 띠 무늬, 글자 없음)
# ==============================================================================
def anim_sn_rune_stone(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_CARVE_DRK = hex_to_rgba("#2a3042")
    C_CARVE_SHD = hex_to_rgba("#414a60")
    C_SLATE = hex_to_rgba("#5a6680")
    C_GLOW_DIM = hex_to_rgba("#7383a8")
    C_GLOW_ICE = hex_to_rgba("#bccade")
    C_GLOW_LIT = hex_to_rgba("#dce5f1")
    C_WHT = hex_to_rgba("#f6f9fd")
    C_AURORA = hex_to_rgba("#3fae8c")

    # Collect all carved geometric band pixels (y=11..22, x=5..10 where orig is #2a3042 or #3fae8c)
    carved_band: list[tuple[int, int]] = []
    for y in range(11, 23):
        for x in range(5, 11):
            if rgb_hex(opx[x, y]) in ("#2a3042", "#3fae8c"):
                carved_band.append((x, y))

    # Inner diamond centers (7..8, 15..18)
    inner_cores = [(7, 15), (8, 15), (7, 16), (8, 16), (7, 17), (8, 17), (7, 18), (8, 18)]

    mote_l = {1: (1, 19), 2: (1, 18), 3: (1, 16), 4: (1, 15), 5: (1, 13)}
    mote_r = {3: (14, 17), 4: (14, 16), 5: (14, 14), 6: (14, 13), 7: (14, 11)}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Flowing aurora energy wave along the carved geometric double-diamond band (y=11..22)
        for cx, cy in carved_band:
            # Upward symmetric wave from bottom bar (y=22) to top bar (y=11)
            wave = math.sin(2.0 * math.pi * (t - (22 - cy) / 9.0 - abs(cx - 7.5) * 0.05))
            if wave > 0.72:
                px[cx, cy] = C_GLOW_LIT if cy in (14, 19) else C_AURORA
            elif wave > 0.28:
                px[cx, cy] = C_AURORA
            elif wave > -0.10:
                px[cx, cy] = C_GLOW_DIM
            else:
                px[cx, cy] = C_CARVE_DRK

        # Inner diamond chambers pulse gently in resonance
        core_pulse = math.sin(2.0 * math.pi * (t - 0.25))
        for ix, iy in inner_cores:
            if (ix, iy) in carved_band:
                continue
            if core_pulse > 0.55 and iy in (15, 18):
                px[ix, iy] = C_AURORA
            elif core_pulse > 0.25 and iy in (16, 17):
                px[ix, iy] = C_GLOW_DIM
            else:
                px[ix, iy] = C_SLATE

        # B. Subtle snow-cap & snow-base reflection when top/bottom rune bars illuminate
        if f in (3, 4):
            px[8, 7] = C_WHT
            px[9, 7] = C_GLOW_LIT
        if f in (7, 1):
            px[6, 29] = C_WHT
            px[11, 29] = C_WHT

        # C. Drifting frost/aurora motes beside the standing stone
        if f in mote_l:
            mx, my = mote_l[f]
            set_px(px, W, H, mx, my, C_AURORA if f in (2, 3) else C_GLOW_ICE)
        if f in mote_r:
            mx, my = mote_r[f]
            set_px(px, W, H, mx, my, C_AURORA if f in (4, 5) else C_GLOW_ICE)

        frames.append(fr)
    return frames


# ==============================================================================
# 13. snow_north__sn-seal-altar (32x32, 8f) — 봉인 제단(오로라 빛 고리 돌 제단)
# ==============================================================================
def anim_sn_seal_altar(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_AUR_DARK = hex_to_rgba("#1f3d39")
    C_AUR_DEEP = hex_to_rgba("#426d5b")
    C_AUR_MID = hex_to_rgba("#3fae8c")
    C_AUR_CYAN = hex_to_rgba("#98cfdc")
    C_SNOW_LIT = hex_to_rgba("#dce5f1")
    C_SNOW_WHT = hex_to_rgba("#f6f9fd")
    C_SLATE_HI = hex_to_rgba("#97a8c6")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()
        pulse = math.sin(2.0 * math.pi * t)

        # A. Top oval aurora ring (y=5..13, x=6..25) & central aurora eye (x=14..17, y=8..10)
        for y in range(5, 14):
            for x in range(6, 26):
                hx = rgb_hex(opx[x, y])
                if hx not in ("#426d5b", "#3fae8c", "#98cfdc"):
                    continue
                if 13 <= x <= 18 and 8 <= y <= 10:
                    # Central aurora core eye breathing radially
                    r_c = math.hypot(x - 15.5, y - 9.0)
                    cv = pulse - r_c * 0.38
                    if cv > 0.22:
                        px[x, y] = C_SNOW_WHT if r_c < 0.9 else C_AUR_CYAN
                    elif cv > -0.25:
                        px[x, y] = C_AUR_CYAN if r_c < 0.9 else C_AUR_MID
                    else:
                        px[x, y] = C_AUR_MID if r_c < 0.9 else C_AUR_DEEP
                else:
                    # Outer oval ring: 2-lobe clockwise aurora wave
                    ang = math.atan2(y - 9.0, (x - 15.5) / 1.85)
                    orb = 0.65 * math.sin(ang - 2.0 * math.pi * t) + 0.35 * math.sin(2.0 * (ang - 2.0 * math.pi * t))
                    if orb > 0.65:
                        px[x, y] = C_SNOW_WHT if orb > 0.86 else C_AUR_CYAN
                    elif orb > 0.08:
                        px[x, y] = C_AUR_MID
                    else:
                        px[x, y] = C_AUR_DEEP

        # B. Front vertical stone seal emblem (x=14..17, y=20..22) synchronized with core breath
        front_ramp = [C_AUR_DARK, C_AUR_DEEP, C_AUR_MID, C_AUR_CYAN, C_SNOW_LIT]
        front_hex = {"#1f3d39": 0, "#426d5b": 1, "#3fae8c": 2, "#98cfdc": 3}
        for y in range(20, 23):
            for x in range(14, 18):
                hx = rgb_hex(opx[x, y])
                if hx in front_hex:
                    bi = front_hex[hx]
                    delta = 1 if pulse > 0.30 else (-1 if pulse < -0.45 else 0)
                    if pulse > 0.75 and bi >= 1:
                        delta = 2
                    ni = max(0, min(4, bi + delta))
                    px[x, y] = front_ramp[ni]

        # C. Delicate rising aurora motes over the slate slab (y=3..7, staying inside stone silhouette)
        motes = {
            1: [(10, 6, C_AUR_CYAN), (21, 7, C_AUR_MID)],
            2: [(10, 5, C_AUR_MID), (21, 6, C_AUR_CYAN)],
            3: [(11, 4, C_SNOW_LIT), (20, 5, C_AUR_MID)],
            4: [(15, 7, C_AUR_CYAN), (20, 4, C_SNOW_LIT)],
            5: [(15, 6, C_AUR_MID), (12, 7, C_AUR_CYAN)],
            6: [(16, 5, C_SNOW_LIT), (12, 6, C_AUR_MID)],
            7: [(11, 5, C_SLATE_HI), (19, 7, C_AUR_MID)],
        }
        for mx, my, mcol in motes.get(f, []):
            set_px(px, W, H, mx, my, mcol)

        frames.append(fr)
    return frames


# ==============================================================================
# 14. desert_east__de-brazier-1 (16x16, 12f) — 놋 화로 · 다른 그림 1 (낮은 숯불 화로)
# ==============================================================================
def anim_de_brazier_1(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_DARK = hex_to_rgba("#2a1a14")
    C_DEEP = hex_to_rgba("#7a2a08")
    C_RED = hex_to_rgba("#c45210")
    C_ORG = hex_to_rgba("#f09028")
    C_YEL = hex_to_rgba("#fcd060")
    C_WHT = hex_to_rgba("#fff4c0")

    C_RIM_SPEC = hex_to_rgba("#ebc39b")
    C_RIM_HI = hex_to_rgba("#d9a478")
    C_RIM_MID = hex_to_rgba("#c4855c")

    fire_ramp = [C_DARK, C_DEEP, C_RED, C_ORG, C_YEL, C_WHT]
    fire_hex = {
        "#2a1a14": 0,
        "#7a2a08": 1,
        "#c45210": 2,
        "#f09028": 3,
        "#fcd060": 4,
        "#fff4c0": 5,
    }

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Rolling, breathing ember & flame bed inside copper bowl (y=4..8, x=2..13)
        for y in range(4, 9):
            for x in range(2, 14):
                hx = rgb_hex(opx[x, y])
                if hx not in fire_hex:
                    continue
                bi = fire_hex[hx]
                w = math.sin(2.0 * math.pi * (t * 2.0 - math.hypot(x - 7.5, y - 5.8) * 0.28 + x * 0.13))
                delta = 1 if w > 0.38 else (-1 if w < -0.45 else 0)
                ni = max(0 if y == 8 else 1, min(5, bi + delta))
                if ni == 5 and not (4 <= x <= 11 and y <= 6):
                    ni = 4
                px[x, y] = fire_ramp[ni]

        # B. Three short, lively flame licks rising over the back rim (y=1..3, x=4..11)
        licks = [(5, 0.0), (8, 0.34), (10, 0.68)]
        for lx, ph in licks:
            val = math.sin(2.0 * math.pi * (t + ph))
            sway = 1 if math.cos(2.0 * math.pi * (t + ph)) > 0.45 else 0
            cx = lx + sway
            if val > 0.05:
                px[cx, 3] = C_YEL if val > 0.62 else C_ORG
                if val > 0.38:
                    px[cx, 2] = C_ORG if val > 0.75 else C_RED
                if val > 0.72:
                    set_px(px, W, H, cx, 1, C_DEEP)

        # Rising tiny spark on f=3..4 and f=9
        if f in (3, 4):
            set_px(px, W, H, 8, 1 - (f - 3), C_ORG if f == 3 else C_DEEP)
        elif f == 9:
            set_px(px, W, H, 5, 1, C_DEEP)

        # C. Warm copper rim glint (y=3..6 left edge)
        glow = math.sin(2.0 * math.pi * t * 2.0)
        if glow > 0.4:
            px[4, 3] = C_RIM_SPEC
            px[1, 5] = C_RIM_SPEC
        elif glow < -0.4:
            px[2, 3] = C_RIM_HI
            px[2, 4] = C_RIM_MID

        frames.append(fr)
    return frames


# ==============================================================================
# 15. desert_east__de-brazier-2 (16x16, 12f) — 놋 화로 · 다른 그림 2 (장다리 화로)
# ==============================================================================
def anim_de_brazier_2(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_DARK = hex_to_rgba("#2a1a14")
    C_COAL = hex_to_rgba("#3e2a20")
    C_DEEP = hex_to_rgba("#7a2a08")
    C_RED = hex_to_rgba("#c45210")
    C_ORG = hex_to_rgba("#f09028")
    C_YEL = hex_to_rgba("#fcd060")
    C_WHT = hex_to_rgba("#fff4c0")

    C_RIM_SPEC = hex_to_rgba("#ebc39b")
    C_RIM_HI = hex_to_rgba("#d9a478")

    # Restore clean back copper rim on y=2..3 when flame sways
    # In orig: y=2 has A=#8f5038 at x=3..4,11..12 and B=#ad6a48 at x=5,10
    C_COP_DRK = hex_to_rgba("#8f5038")
    C_COP_MID = hex_to_rgba("#ad6a48")

    coal_ramp = [C_COAL, C_DEEP, C_RED, C_ORG, C_YEL, C_WHT]
    coal_hex = {
        "#2a1a14": 0, "#3e2a20": 0, "#7a2a08": 1,
        "#c45210": 2, "#f09028": 3, "#fcd060": 4, "#fff4c0": 5,
    }

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # Clear above-rim air (y=0..1) and reset back rim span (y=2, x=3..12)
        for y in (0, 1):
            for x in range(0, W):
                px[x, y] = (0, 0, 0, 0)
        for x in range(3, 13):
            px[x, 2] = C_COP_MID if x in (5, 10) else C_COP_DRK

        # A. Rolling coal & inner fire bed (y=3..6, x=2..13)
        for y in range(3, 7):
            for x in range(2, 14):
                hx = rgb_hex(opx[x, y])
                if hx not in coal_hex:
                    continue
                bi = coal_hex[hx]
                w = math.sin(2.0 * math.pi * (t * 2.0 - math.hypot(x - 7.5, y - 4.0) * 0.30 + x * 0.12))
                delta = 1 if w > 0.40 else (-1 if w < -0.48 else 0)
                ni = max(0, min(5 if y <= 4 else 4, bi + delta))
                px[x, y] = coal_ramp[ni]

        # B. S-curve central bonfire tongue (y=0..4, swaying around x=7..8) + side licks
        sway_mid = round(0.75 * math.sin(2.0 * math.pi * t))
        sway_tip = round(math.sin(2.0 * math.pi * (t - 0.22)))
        tall = 1 if f in (1, 2, 3, 7, 8, 9) else 0

        # Row 3 & Row 2 core flame
        cx3 = 7 + sway_mid
        set_px(px, W, H, cx3 - 1, 3, C_YEL)
        set_px(px, W, H, cx3, 3, C_WHT)
        set_px(px, W, H, cx3 + 1, 3, C_WHT if tall else C_YEL)
        set_px(px, W, H, cx3 + 2, 3, C_ORG)

        cx2 = 7 + sway_mid
        set_px(px, W, H, cx2 - 1, 2, C_ORG)
        set_px(px, W, H, cx2, 2, C_YEL)
        set_px(px, W, H, cx2 + 1, 2, C_WHT if tall else C_YEL)
        set_px(px, W, H, cx2 + 2, 2, C_ORG if tall else C_RED)

        # Row 1 & Row 0 flame crest
        cx1 = 7 + sway_tip
        set_px(px, W, H, cx1 - 1, 1, C_RED if not tall else C_ORG)
        set_px(px, W, H, cx1, 1, C_YEL if tall else C_ORG)
        set_px(px, W, H, cx1 + 1, 1, C_ORG if tall else C_RED)
        if tall:
            set_px(px, W, H, cx1, 0, C_ORG if f in (2, 8) else C_RED)

        # Alternating side ember sparks (y=0..1)
        if f == 4:
            set_px(px, W, H, 5, 1, C_ORG)
        elif f == 5:
            set_px(px, W, H, 5, 0, C_DEEP)
        elif f == 10:
            set_px(px, W, H, 10, 1, C_ORG)
        elif f == 11:
            set_px(px, W, H, 10, 0, C_DEEP)

        # C. Specular shimmer on left copper bowl highlight (x=1..2, y=4..6)
        glow = math.sin(2.0 * math.pi * t * 2.0)
        if glow > 0.38:
            px[1, 4] = C_RIM_SPEC
            px[2, 6] = C_RIM_SPEC
        elif glow < -0.38:
            px[1, 5] = C_RIM_HI

        frames.append(fr)
    return frames


# ==============================================================================
# 16. desert_east__de-campfire (16x16, 12f) — 돌 둘린 모닥불
# ==============================================================================
def anim_de_campfire(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_CHAR = hex_to_rgba("#2a1a14")
    C_STONE_TOP = hex_to_rgba("#44372f")
    C_STONE_LIT = hex_to_rgba("#9a8672")
    C_STONE_MID = hex_to_rgba("#7c6858")
    C_LOG_DRK = hex_to_rgba("#5c3a1e")
    C_LOG_LIT = hex_to_rgba("#7f5428")
    C_EMB = hex_to_rgba("#7a2a08")
    C_ORG = hex_to_rgba("#f09028")
    C_YEL = hex_to_rgba("#fcd060")

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # Reset sky y=0..4 and back stone row y=5 (orig y=5: ....BBBIDBBB.... -> x=7,8 were I,D)
        for y in range(0, 5):
            for x in range(0, W):
                px[x, y] = (0, 0, 0, 0)
        px[7, 5] = C_STONE_TOP
        px[8, 5] = C_STONE_LIT

        # Clear flame pixels inside stone pit y=6..7 (x=6..9) to base char before drawing dancing fire
        for x in range(6, 10):
            px[x, 6] = C_CHAR
            px[x, 7] = C_CHAR

        # A. Crackling twin campfire tongues over crossed logs (y=3..7, x=5..10)
        sway_a = round(0.8 * math.sin(2.0 * math.pi * t))
        sway_b = round(0.8 * math.cos(2.0 * math.pi * t))
        tall_a = 1 if f in (1, 2, 3, 7, 8) else 0
        tall_b = 1 if f in (4, 5, 6, 10, 11) else 0

        # Base fire heart on y=7 & y=6
        px[6, 7] = C_ORG if sway_a <= 0 else C_EMB
        px[7, 7] = C_YEL if f % 2 == 0 else C_ORG
        px[8, 7] = C_YEL if f % 2 == 1 else C_ORG
        px[9, 7] = C_ORG if sway_b >= 0 else C_EMB

        ca = 7 + sway_a
        cb = 8 + sway_b
        set_px(px, W, H, ca, 6, C_YEL)
        set_px(px, W, H, cb, 6, C_ORG if cb != ca else C_YEL)
        set_px(px, W, H, 7, 6, C_YEL if tall_a else C_ORG)

        # Row 5 & Row 4 tongues licking above back stones
        set_px(px, W, H, ca, 5, C_YEL if tall_a else C_ORG)
        set_px(px, W, H, cb, 5, C_ORG if tall_b else C_EMB)
        if tall_a:
            set_px(px, W, H, ca, 4, C_ORG if f in (2, 8) else C_EMB)
            if f == 2:
                set_px(px, W, H, ca, 3, C_EMB)
        elif tall_b:
            set_px(px, W, H, cb, 4, C_ORG if f == 5 else C_EMB)
            if f == 5:
                set_px(px, W, H, cb, 3, C_EMB)
        else:
            set_px(px, W, H, 8, 4, C_EMB)

        # Rising campfire wood sparks (f=3..4 and f=9..10)
        if f == 3:
            set_px(px, W, H, 7, 2, C_ORG)
        elif f == 4:
            set_px(px, W, H, 6, 1, C_EMB)
        elif f == 9:
            set_px(px, W, H, 9, 2, C_ORG)
        elif f == 10:
            set_px(px, W, H, 9, 1, C_EMB)

        # B. Glowing embers pulsing among the crossed logs (y=8..10) & warm stone bounce
        pulse = math.sin(2.0 * math.pi * t * 2.0)
        if pulse > 0.35:
            px[7, 8] = C_ORG
            px[8, 8] = C_EMB
            px[8, 9] = C_EMB
            # Warm orange-brown firelight on inner stone faces
            px[4, 6] = C_LOG_LIT
            px[12, 7] = C_LOG_LIT
        elif pulse < -0.35:
            px[6, 8] = C_EMB
            px[9, 9] = C_EMB
            px[4, 6] = C_STONE_MID

        frames.append(fr)
    return frames


# ==============================================================================
# 17. desert_east__de-plunge-pool (48x32, 8f@6fps) — 타일 탕(물)
# ==============================================================================
def anim_de_plunge_pool(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_DEEP = hex_to_rgba("#12445a")
    C_BASE = hex_to_rgba("#1a6478")
    C_MID = hex_to_rgba("#2a8a96")
    C_TEAL = hex_to_rgba("#2aa296")
    C_LITE = hex_to_rgba("#4cb0b0")
    C_FOAM = hex_to_rgba("#8ad8cc")

    C_STM_HI = hex_to_rgba("#f2eff0")
    C_STM_MID = hex_to_rgba("#ddd9dc")
    C_STM_SHD = hex_to_rgba("#c0bcc2")

    water_ramp = [C_DEEP, C_BASE, C_MID, C_LITE, C_FOAM]
    water_hex = {
        "#12445a": 0,
        "#1a6478": 1,
        "#2a8a96": 2,
        "#2aa296": 2,
        "#4cb0b0": 3,
        "#8ad8cc": 4,
    }

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Smooth outward ripples from brass spout (23.5, 8.5) across bath water (y=8..23, x=3..44)
        for y in range(8, 24):
            for x in range(3, 45):
                hx = rgb_hex(opx[x, y])
                if hx not in water_hex:
                    continue
                # Preserve top dark border shadow at y=8 unless near spout or step ripple
                if y == 8 and hx == "#12445a" and not (20 <= x <= 27):
                    continue
                bi = water_hex[hx]
                r_ell = math.hypot((x - 23.5) / 1.85, (y - 8.5) / 0.95)
                wave = 0.65 * math.sin(2.0 * math.pi * (r_ell / 5.5 - t)) + 0.35 * math.sin(
                    2.0 * math.pi * (t + x / 14.0 - y / 9.0)
                )
                delta = 0
                if wave > 0.52:
                    delta = 1
                elif wave < -0.56:
                    delta = -1
                ni = max(0, min(4 if r_ell < 5.5 else 3, bi + delta))
                px[x, y] = water_ramp[ni]

        # Gentle water shimmer lapping over submerged left marble steps (x=3..10, y=11..22)
        for y in range(11, 23):
            lap = math.sin(2.0 * math.pi * (t - y * 0.18))
            if lap > 0.58 and rgb_hex(opx[9, y]) in ("#ddd9dc", "#9c97a0"):
                px[9, y] = C_STM_HI

        # B. Continuous water stream pouring down from top brass spout (x=23, y=2..8) & splash collar
        for y in range(2, 9):
            p = (y - f) % 3
            px[23, y] = C_STM_HI if p == 0 else (C_FOAM if p == 1 else C_LITE)
            if y >= 6 and (y + f) % 2 == 0:
                px[24, y] = C_LITE if y == 8 else C_MID

        # Churning splash ring at spout entry (x=21..25, y=8..9)
        for sx in range(21, 26):
            sp = (sx + f) % 3
            px[sx, 8] = C_FOAM if sp == 0 else (C_LITE if sp == 1 else C_MID)
            if sx in (22, 23, 24):
                px[sx, 9] = C_STM_HI if (sx + f) % 4 == 0 else C_FOAM

        # C. Three rising S-curve warm bath-steam wisps (x≈15, x≈30, x≈40; f=1..7)
        steam_cols = [(15, 0), (30, 3), (40, 5)]
        for base_x, ph_off in steam_cols:
            age = (f + ph_off) % 8
            if 1 <= age <= 6:
                sy = 16 - age * 2  # rises from water (y=14) over back tile wall (y=4..7)
                sx = base_x + round(math.sin(2.0 * math.pi * (age / 6.0)))
                c_main = C_STM_HI if age <= 3 else (C_STM_MID if age <= 5 else C_STM_SHD)
                set_px(px, W, H, sx, sy, c_main)
                if age <= 4:
                    set_px(px, W, H, sx + 1, sy + 1, C_STM_SHD)

        frames.append(fr)
    return frames


# ==============================================================================
# 18. desert_east__de-plunge-pool-1 (48x32, 8f@6fps) — 타일 탕(물) · 다른 그림 1
# ==============================================================================
def anim_de_plunge_pool_1(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_SHD = hex_to_rgba("#2a8a96")
    C_TEAL = hex_to_rgba("#2aa296")
    C_BASE = hex_to_rgba("#4cb0b0")
    C_MINT = hex_to_rgba("#52c4b0")
    C_AQUA = hex_to_rgba("#8ad8cc")
    C_IVORY = hex_to_rgba("#f5eedf")
    C_STM_SAND = hex_to_rgba("#e6dbc6")

    water_ramp = [C_SHD, C_BASE, C_MINT, C_AQUA, C_IVORY]
    water_hex = {
        "#2a8a96": 0,
        "#2aa296": 0,
        "#4cb0b0": 1,
        "#52c4b0": 2,
        "#8ad8cc": 3,
        "#f5eedf": 4,
    }

    # Three warm upwelling spring centers inside the turquoise hammam pool
    upwell_centers = [(15.0, 9.0, 0.0), (19.0, 13.0, 0.33), (32.0, 9.0, 0.5), (31.0, 17.0, 0.75)]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Gliding turquoise water ripples & breathing ivory upwelling rings (y=6..23, x=4..44)
        for y in range(6, 24):
            for x in range(4, 45):
                hx = rgb_hex(opx[x, y])
                if hx not in water_hex:
                    continue
                # Keep top/right shadow border #2a8a96 calm except gentle shimmer
                if (y == 6 or x == 44) and hx == "#2a8a96":
                    if (x + y + f) % 7 == 0:
                        px[x, y] = C_TEAL
                    continue

                bi = water_hex[hx]
                # Nearest upwelling ring distance
                min_r = min(math.hypot((x - ux) / 1.35, (y - uy) / 0.85) for ux, uy, _ in upwell_centers)
                wave = 0.65 * math.sin(2.0 * math.pi * (min_r / 4.2 - t)) + 0.35 * math.sin(
                    2.0 * math.pi * (t + x / 13.0 + y / 10.0)
                )

                delta = 0
                if bi == 4:
                    # Ivory foam ring breathes softly without blanking whole patches
                    delta = 0 if wave > -0.30 else -1
                else:
                    if wave > 0.52:
                        delta = 1
                    elif wave < -0.58 and bi > 1:
                        delta = -1

                ni = max(0 if bi == 0 else 1, min(4 if min_r < 3.6 else 3, bi + delta))
                px[x, y] = water_ramp[ni]

        # Gentle water caustics along submerged sandstone steps (x=8..11, y=9..20)
        for y in range(9, 21):
            if (y - f) % 4 == 0 and rgb_hex(opx[11, y]) in ("#d3c4ad", "#948170"):
                px[11, y] = C_STM_SAND

        # B. Three warm hammam steam wisps rising gently above upwelling rings (f=1..7)
        steam_emitters = [(15, 9, 0), (26, 14, 2), (37, 11, 5)]
        for ex, ey, poff in steam_emitters:
            age = (f + poff) % 8
            if 1 <= age <= 6:
                sy = ey - age  # rises 1px per frame up to y=3..8
                sx = ex + round(0.9 * math.sin(2.0 * math.pi * (age / 6.0)))
                set_px(px, W, H, sx, sy, C_IVORY if age <= 4 else C_STM_SAND)
                if age <= 3:
                    set_px(px, W, H, sx - 1, sy + 1, C_AQUA if sy >= 7 else C_STM_SAND)

        frames.append(fr)
    return frames


# ==============================================================================
# 19. desert_east__de-spring (48x48, 8f@6fps) — 샘 · 오아시스 돌 샘
# ==============================================================================
def anim_de_spring(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    C_DEEP = hex_to_rgba("#12445a")
    C_BASE = hex_to_rgba("#1a6478")
    C_MID = hex_to_rgba("#2a8a96")
    C_TEAL = hex_to_rgba("#2aa296")
    C_LITE = hex_to_rgba("#4cb0b0")
    C_JADE = hex_to_rgba("#52c4b0")
    C_FOAM = hex_to_rgba("#8ad8cc")
    C_MINT_HI = hex_to_rgba("#96e2cf")
    C_SAND_WHT = hex_to_rgba("#f2d3a0")

    water_ramp = [C_DEEP, C_BASE, C_MID, C_LITE, C_FOAM, C_MINT_HI]
    water_hex = {
        "#12445a": 0,
        "#1a6478": 1,
        "#2a8a96": 2,
        "#4cb0b0": 3,
        "#8ad8cc": 4,
        "#96e2cf": 5,
    }

    # Upper-left desert reed tips (x=4..11, y=2..8) for gentle breeze sway
    reed_tips: list[tuple[int, int, tuple[int, int, int, int]]] = []
    for y in range(2, 9):
        for x in range(4, 12):
            if opx[x, y][3] > 0 and rgb_hex(opx[x, y]) in ("#7f5428", "#88a43a", "#64832a", "#46621f"):
                reed_tips.append((x, y, opx[x, y]))

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # A. Cascading waterfall stream from sandstone rock cleft (x=24..25, y=6..17)
        for y in range(6, 18):
            p = (y - f) % 4
            if y <= 14:
                px[24, y] = C_MINT_HI if p == 0 else (C_FOAM if p in (1, 2) else C_LITE)
                px[25, y] = C_FOAM if p == 1 else (C_LITE if p in (0, 2) else C_MID)
            else:
                # Waterfall plunge splash zone (y=15..17, x=23..26)
                for sx in range(23, 27):
                    if rgb_hex(opx[sx, y]) in water_hex:
                        sp = (sx + y - f) % 3
                        px[sx, y] = C_MINT_HI if sp == 0 else (C_FOAM if sp == 1 else C_LITE)

        # B. Concentric outward ripples from central upwelling spring eye (24.5, 22.0) across pool (y=16..29, x=13..37)
        for y in range(16, 30):
            for x in range(13, 38):
                if 23 <= x <= 26 and y <= 17:
                    continue
                hx = rgb_hex(opx[x, y])
                if hx not in water_hex:
                    continue
                # Keep outer rock-shadow ring #12445a anchored
                if hx == "#12445a":
                    continue
                bi = water_hex[hx]
                r_ell = math.hypot((x - 24.5) / 1.45, (y - 22.0) / 0.85)
                wave = math.sin(2.0 * math.pi * (r_ell / 3.8 - t))
                if r_ell <= 1.6:
                    # Central bubbling eye
                    px[x, y] = C_MINT_HI if wave > 0.1 else (C_FOAM if wave > -0.45 else C_LITE)
                else:
                    delta = 1 if wave > 0.48 else (-1 if wave < -0.55 else 0)
                    ni = max(1, min(5 if r_ell < 3.6 else 4, bi + delta))
                    px[x, y] = water_ramp[ni]

        # Subtle shimmer along shallow mineral terrace edge (#96e2cf at x=10..15, y=12..31)
        for y in range(12, 32):
            for x in range(9, 16):
                if rgb_hex(opx[x, y]) == "#96e2cf":
                    if (y - f) % 4 == 0:
                        px[x, y] = C_FOAM

        # C. Two soft oasis mist wisps rising from waterfall splash & spring eye (f=1..7)
        # Wisp 1: rises from (21, 18) -> (20, 12)
        if 1 <= f <= 6:
            my1 = 19 - f
            mx1 = 21 - (1 if f in (3, 4) else 0)
            set_px(px, W, H, mx1, my1, C_MINT_HI if f <= 3 else C_FOAM)
        # Wisp 2: rises from (28, 20) -> (29, 14)
        if 2 <= f <= 7:
            my2 = 22 - f
            mx2 = 28 + (1 if f in (4, 5) else 0)
            set_px(px, W, H, mx2, my2, C_MINT_HI if f <= 4 else C_FOAM)

        # D. Gentle desert breeze nodding the upper-left reed tips +1px right (f=2,3,4; top seed heads also f=5)
        if f in (2, 3, 4, 5):
            for rx, ry, _ in reed_tips:
                if ry <= 5 or (f in (2, 3, 4) and ry <= 7):
                    px[rx, ry] = (0, 0, 0, 0)
            for rx, ry, rcol in reed_tips:
                if ry <= 5:
                    dx = 1
                elif f in (2, 3, 4) and ry <= 7:
                    dx = 1 if f == 3 else 0
                else:
                    dx = 0
                set_px(px, W, H, rx + dx, ry, rcol)

        frames.append(fr)
    return frames


# ==============================================================================
# Dispatcher & Strip Builder
# ==============================================================================
DISPATCH = {
    "desert_east__de-brazier-stand-1": anim_de_brazier_stand_1,
    "desert_east__de-torch-stand-1": anim_de_torch_stand_1,
    "joseon_baram__jb-cav_brazier": anim_jb_cav_brazier,
    "snow_north__sn-lamp-post": anim_sn_lamp_post,
    "snow_north__sn-smithy": anim_sn_smithy,
    "desert_east__de-seal-altar": anim_de_seal_altar,
    "joseon_baram__jb-cav_crystal_b": anim_jb_cav_crystal_b,
    "joseon_baram__jb-cav_crystal_c": anim_jb_cav_crystal_c,
    "joseon_baram__jb-geumjul_altar": anim_jb_geumjul_altar,
    "joseon_baram__jb-stove_pot": anim_jb_stove_pot,
    "snow_north__sn-ice-crystal": anim_sn_ice_crystal,
    "snow_north__sn-rune-stone": anim_sn_rune_stone,
    "snow_north__sn-seal-altar": anim_sn_seal_altar,
    "desert_east__de-brazier-1": anim_de_brazier_1,
    "desert_east__de-brazier-2": anim_de_brazier_2,
    "desert_east__de-campfire": anim_de_campfire,
    "desert_east__de-plunge-pool": anim_de_plunge_pool,
    "desert_east__de-plunge-pool-1": anim_de_plunge_pool_1,
    "desert_east__de-spring": anim_de_spring,
}


def main():
    here = Path(__file__).resolve().parent
    manifest_path = here / "wave2_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    for it in manifest["items"]:
        slug = it["slug"]
        orig = Image.open(it["origPng"]).convert("RGBA")
        W, H = orig.size
        N = it["frames"]
        tw = it["tileSize"]
        gw, gh = it["w"], it["h"]
        tiles = it["tiles"]

        if slug not in DISPATCH:
            raise KeyError(f"Missing animator for {slug}")

        frames = DISPATCH[slug](orig, N)
        assert len(frames) == N, f"{slug}: expected {N} frames, got {len(frames)}"
        assert frames[0].tobytes() == orig.tobytes(), f"{slug}: frame 0 mismatch"

        strip = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
        strip.paste(orig, (0, 0))

        # Safety sanitize frames 1..N-1 (binary alpha + zero new #000000 + empty -1 tile guard)
        opx = orig.load()
        orig_black = {
            (x, y)
            for y in range(H)
            for x in range(W)
            if opx[x, y][3] == 255 and opx[x, y][:3] == (0, 0, 0)
        }
        empty_cells = {
            (idx % gw, idx // gw)
            for idx, tid in enumerate(tiles)
            if tid == -1
        }

        for fi in range(1, N):
            fr = frames[fi]
            fpx = fr.load()
            for y in range(H):
                for x in range(W):
                    if (x // tw, y // tw) in empty_cells:
                        fpx[x, y] = (0, 0, 0, 0)
                        continue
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
