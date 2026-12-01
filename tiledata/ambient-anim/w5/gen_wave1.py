#!/usr/bin/env python3
"""
Carbon Pixel-Art Animator — Worker W5, Wave 1 (jp_city, 19 assets)
Generates horizontal N-frame RGBA PNG strips in tiledata/ambient-anim/w5/strips/.

Rules strictly enforced:
  - Frame 0 is 100% byte-identical to origPng.
  - Binary alpha only (0 or 255).
  - Zero newly introduced pure black (#000000) pixels.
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


def rgb_hex(px):
    return f"#{px[0]:02x}{px[1]:02x}{px[2]:02x}"


def clamp_int(v: int, lo: int, hi: int) -> int:
    return lo if v < lo else (hi if v > hi else v)


def periodic_wave_delta(phi: float, t: float) -> float:
    """
    1-periodic unidirectional traveling wave perturbation that is identically 0 at t=0
    and continuous across t = (N-1)/N -> 0 -> 1/N.
    """
    return math.sin(TWO_PI * (phi - t)) - math.sin(TWO_PI * phi)


# ---------------------------------------------------------------------------
# 1. jp_city__jp-lot-fountain (48x48, 12f, 8fps)
# ---------------------------------------------------------------------------
def anim_lot_fountain(orig: Image.Image, N: int):
    W, H = orig.size
    opx = orig.load()

    # Water color ramp (dark -> bright foam)
    RAMP_HEX = ["#39536b", "#4a7387", "#627ca3", "#7d8ebf", "#cdc9de", "#e3dff2"]
    RAMP = [hex_rgba(c) for c in RAMP_HEX]
    WATER_SET = {"#39536b", "#4a7387", "#627ca3", "#7d8ebf"}
    IDX_MAP = {c: i for i, c in enumerate(RAMP_HEX)}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Lower main basin elliptical ripples around center (23.5, 24.0)
        for y in range(16, 33):
            for x in range(4, 44):
                # Skip central stone pedestal (x=20..27, y=15..25)
                if 20 <= x <= 27 and 15 <= y <= 25:
                    continue
                hx = rgb_hex(opx[x, y])
                if opx[x, y][3] == 255 and hx in WATER_SET:
                    idx0 = IDX_MAP[hx]
                    dx = (x - 23.5) / 1.0
                    dy = (y - 24.0) / 0.55
                    dist = math.hypot(dx, dy)
                    phi = dist / 6.5
                    # Align phase nudge for existing highlight pixels so they glide outward smoothly
                    delta = periodic_wave_delta(phi, t)
                    step = int(round(1.35 * delta))
                    new_idx = clamp_int(idx0 + step, 0, 4)
                    px[x, y] = RAMP[new_idx]

        # (B) Upper dish water surface (y=10, x=20..28) & lip (y=11, x=21..27)
        for x in range(20, 29):
            hx = rgb_hex(opx[x, 10])
            if hx in WATER_SET:
                phi = abs(x - 24.0) / 3.5
                step = int(round(1.3 * periodic_wave_delta(phi, t)))
                px[x, 10] = RAMP[clamp_int(IDX_MAP[hx] + step, 0, 5)]

        # (C) Central vertical spout jet (x=24, y=2..9) + tip crown & parabolic spray droplets
        for y in range(3, 10):
            phi = (9 - y) / 4.0
            # Upward moving jet crests (y decreases as t increases -> phi = (9-y)/4)
            step = int(round(1.2 * periodic_wave_delta(phi, t)))
            px[24, y] = RAMP[clamp_int(3 + step, 2, 5)]

        # Spout tip pulse at (24, 1..2) and symmetric falling droplet arcs
        # Left/right droplet trajectories (3 steps per side, 2 droplets in flight across 12f)
        if f in (2, 3, 8, 9):
            px[24, 2] = RAMP[5]  # #e3dff2 bright crest
            px[24, 1] = RAMP[3]  # #7d8ebf high jet peak
        elif f in (1, 4, 7, 10):
            px[24, 2] = RAMP[4]  # #cdc9de

        # Clear default f=0 spray at (23,2) & (25,2) on middle frames, restore near loop ends
        if f not in (1, 11):
            px[23, 2] = (0, 0, 0, 0)
            px[25, 2] = (0, 0, 0, 0)

        arc_left = [(23, 2), (22, 3), (21, 5), (20, 7)]
        arc_right = [(25, 2), (26, 3), (27, 5), (28, 7)]
        # Two staggered droplet waves over 12 frames
        for wave_offset in (0, 6):
            age = (f + wave_offset) % 6  # 0..5
            if age < len(arc_left):
                lx, ly = arc_left[age]
                rx, ry = arc_right[age]
                c_drop = RAMP[4] if age <= 1 else RAMP[3]
                if opx[lx, ly][3] == 0:
                    px[lx, ly] = c_drop
                if opx[rx, ry][3] == 0:
                    px[rx, ry] = c_drop
            elif age == 4:
                # Splash glint on upper dish water rim (20, 9) & (28, 9)
                px[20, 9] = RAMP[5]
                px[28, 9] = RAMP[5]

        # (D) Overflow waterfalls spilling from upper dish lips (x=16 & x=31, y=13..19)
        for sx in (16, 31):
            for y in range(13, 20):
                # Only draw over upper dish lip / water / foam zone, not dark outline #1a1226 except lip
                orig_hx = rgb_hex(opx[sx, y])
                if y == 13 or orig_hx in ("#e3dff2", "#cdc9de", "#4a7387", "#39536b", "#7d8ebf"):
                    fall_phase = ((y - 13) - f) % 4
                    if fall_phase == 0:
                        px[sx, y] = RAMP[5]  # bright white-blue foam bead
                    elif fall_phase == 1:
                        px[sx, y] = RAMP[3]  # #7d8ebf stream
                    elif fall_phase == 2 and y >= 16:
                        px[sx, y] = RAMP[2]  # #627ca3
            # Splash foam where stream meets lower basin at y=19..20
            if f % 3 == 1:
                px[sx, 19] = RAMP[4]
                px[sx - 1 if sx == 16 else sx + 1, 19] = RAMP[3]
            elif f % 3 == 2:
                px[sx, 20] = RAMP[3]

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 2. jp_city__jp-prop-chozuya (96x64, 12f, 8fps)
# ---------------------------------------------------------------------------
def anim_chozuya(orig: Image.Image, N: int):
    opx = orig.load()
    RAMP_HEX = ["#293952", "#39536b", "#4a7387", "#627ca3", "#7d8ebf", "#9eb0e0", "#f6f1fc"]
    RAMP = [hex_rgba(c) for c in RAMP_HEX]
    IDX_MAP = {c: i for i, c in enumerate(RAMP_HEX)}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Propagating water waves across the stone basin (x=30..64, y=39..44)
        # Originating from the bamboo spout/ladle mouth around (55.5, 41.0)
        for y in range(39, 45):
            for x in range(30, 65):
                hx = rgb_hex(opx[x, y])
                if opx[x, y][3] == 255 and hx in IDX_MAP:
                    idx0 = IDX_MAP[hx]
                    dx = (x - 55.5) / 1.3
                    dy = (y - 41.0) / 0.65
                    dist = math.hypot(dx, dy)
                    phi = dist / 6.0
                    delta = periodic_wave_delta(phi, t)
                    step = int(round(1.35 * delta))
                    px[x, y] = RAMP[clamp_int(idx0 + step, 0, 6)]

        # (B) Continuous pouring water stream & splash foam at bamboo spout tip (x=54..56, y=39..42)
        # Bamboo pixels themselves (#593e39, #87735e, #452b2d, #331f21) are untouched;
        # water emerges at x=54..55, y=40..42 right at the mouth of the bamboo pipe!
        stream_pts = [(55, 40), (55, 41), (54, 41), (55, 42), (54, 42)]
        for k, (sx, sy) in enumerate(stream_pts):
            if rgb_hex(opx[sx, sy]) in IDX_MAP:
                phase = (k - f) % 4
                if phase == 0:
                    px[sx, sy] = RAMP[6]  # #f6f1fc crisp white foam
                elif phase == 1:
                    px[sx, sy] = RAMP[5]  # #9eb0e0 bright crest
                elif phase == 2:
                    px[sx, sy] = RAMP[4]  # #7d8ebf

        # Secondary gentle ripple ring glint around splash point (53, 41..42)
        if f in (2, 6, 10):
            px[53, 41] = RAMP[5]
            px[54, 40] = RAMP[5]
        elif f in (4, 8):
            px[52, 41] = RAMP[4]
            px[53, 42] = RAMP[5]

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 3 & 4. Akiba Vertical Neon Signs (32x96, 8f, 8fps) — Blue & Red
# ---------------------------------------------------------------------------
def _anim_akiba_neon(orig: Image.Image, N: int, ramp_hex, border_bright_hex):
    W, H = orig.size
    opx = orig.load()
    RAMP = [hex_rgba(c) for c in ramp_hex]
    IDX_MAP = {c: i for i, c in enumerate(ramp_hex)}
    BORDER_BRIGHT = hex_rgba(border_bright_hex)
    DARK_BG = {"#1a1226", "#100a1a", "#28272e"}

    # Sign panels (y0, y1) for glyph wave (y<=82 is neon box; y>=83 is pole/base)
    PANELS = [(8, 23), (34, 38), (49, 64), (76, 78)]
    # Tube bevel frames around each panel: (x0, y0, x1, y1)
    TUBE_BOXES = [(5, 6, 26, 25), (5, 33, 26, 39), (5, 47, 26, 66), (5, 74, 26, 80)]

    # Precompute perimeter arc coordinate s in [0, 1) for each tube box
    perim_lists = []
    for (x0, y0, x1, y1) in TUBE_BOXES:
        pts = []
        for x in range(x0, x1 + 1):
            pts.append((x, y0))
        for y in range(y0 + 1, y1 + 1):
            pts.append((x1, y))
        for x in range(x1 - 1, x0 - 1, -1):
            pts.append((x, y1))
        for y in range(y1 - 1, y0, -1):
            pts.append((x0, y))
        perim_lists.append(pts)

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Smooth downward luminance wave across lit neon glyphs inside all 4 panels
        for (py0, py1) in PANELS:
            for y in range(py0, py1 + 1):
                phi = y / 32.0
                delta = periodic_wave_delta(phi, t)
                for x in range(6, 26):
                    hx = rgb_hex(opx[x, y])
                    if hx not in DARK_BG and hx in IDX_MAP:
                        idx0 = IDX_MAP[hx]
                        step = int(round(1.25 * delta))
                        px[x, y] = RAMP[clamp_int(idx0 + step, 1, len(RAMP) - 1)]

        # (B) Clockwise neon chaser gleam around each panel's inner tube frame
        for p_idx, pts in enumerate(perim_lists):
            L = len(pts)
            for i, (bx, by) in enumerate(pts):
                hx = rgb_hex(opx[bx, by])
                if hx in IDX_MAP:
                    s = (i / L + 0.25 * p_idx) % 1.0
                    # 2 opposing chase beads per perimeter loop
                    d2 = math.sin(TWO_PI * (2.0 * s - t)) - math.sin(TWO_PI * (2.0 * s))
                    step = int(round(1.4 * d2))
                    new_i = clamp_int(IDX_MAP[hx] + step, 0, len(RAMP) - 1)
                    px[bx, by] = BORDER_BRIGHT if (step >= 2 and new_i == len(RAMP) - 1) else RAMP[new_i]

        # (C) Subtle top-cap neon reflection shimmer (y=1..4, 28..31, 42..45, 69..72)
        for cap_y in (1, 28, 42, 69):
            gleam_x = 3 + int((f * 3.2 + cap_y) % 24)
            for dx in (0, 1):
                gx = gleam_x + dx
                if 2 <= gx <= 28 and rgb_hex(opx[gx, cap_y]) in IDX_MAP:
                    px[gx, cap_y] = RAMP[-1]

        frames.append(im)
    return frames


def anim_akiba_neon_b(orig: Image.Image, N: int):
    # Blue/cyan neon ramp (dark navy -> mid slate-blue -> bright cyan -> hot ice-cyan)
    ramp = ["#233352", "#31486b", "#456184", "#627e9c", "#86b4aa", "#bce3dc"]
    return _anim_akiba_neon(orig, N, ramp, "#d8f2ee")


def anim_akiba_neon_r(orig: Image.Image, N: int):
    # Red/coral neon ramp (deep wine -> crimson -> coral-red -> hot neon peach)
    ramp = ["#5a1d1a", "#862c22", "#a9432f", "#bf6446", "#de8264", "#f2ae8e"]
    return _anim_akiba_neon(orig, N, ramp, "#fad0b8")


# ---------------------------------------------------------------------------
# Helper for drawing 5x5 / 4x4 circular traffic signal lamps cleanly
# ---------------------------------------------------------------------------
LAMP_THEMES = {
    "green_on": (hex_rgba("#a3a0ad"), hex_rgba("#689e63"), hex_rgba("#49804c"), hex_rgba("#34633c")),
    "green_bright": (hex_rgba("#cac7d6"), hex_rgba("#82ba78"), hex_rgba("#689e63"), hex_rgba("#49804c")),
    "green_dim": (hex_rgba("#34633c"), hex_rgba("#254a32"), hex_rgba("#254a32"), hex_rgba("#1e3b28")),
    "yellow_on": (hex_rgba("#fae29f"), hex_rgba("#d9be6c"), hex_rgba("#b89d53"), hex_rgba("#856437")),
    "yellow_dim": (hex_rgba("#856437"), hex_rgba("#856437"), hex_rgba("#52351e"), hex_rgba("#52351e")),
    "red_on": (hex_rgba("#f0a88c"), hex_rgba("#de8264"), hex_rgba("#a9432f"), hex_rgba("#862c22")),
    "red_dim": (hex_rgba("#862c22"), hex_rgba("#5a1d1a"), hex_rgba("#5a1d1a"), hex_rgba("#421615")),
}


def paint_lamp_rect(px, x0, y0, w, h, theme_key):
    glint, core, mid, rim = LAMP_THEMES[theme_key]
    cx = (w - 1) / 2.0
    cy = (h - 1) / 2.0
    for dy in range(h):
        for dx in range(w):
            if dx == 1 and dy == 0:
                px[x0 + dx, y0 + dy] = glint
            elif abs(dx - cx) <= cx - 0.8 and abs(dy - cy) <= cy - 0.8:
                px[x0 + dx, y0 + dy] = core
            elif (dx in (0, w - 1)) and (dy in (0, h - 1)):
                px[x0 + dx, y0 + dy] = rim
            else:
                px[x0 + dx, y0 + dy] = mid


# ---------------------------------------------------------------------------
# 5. jp_city__jp-prop-signal (32x96, 8f, 8fps)
# ---------------------------------------------------------------------------
def anim_prop_signal(orig: Image.Image, N: int):
    # Top 3-lamp car head: Green (x=4..8, y=9..13), Yellow (x=10..14, y=9..13), Red (x=16..20, y=9..13)
    # Mid-pole ped box: Red (x=25..28, y=38..43), Green (x=25..28, y=46..51)
    # Push-button indicator: (27, 59..61)
    frames = [orig.copy()]
    # Sequence of (car_G, car_Y, car_R, ped_R, ped_G, btn_lit) for f=1..7
    SEQ = [
        None,
        ("green_bright", "yellow_dim", "red_dim", "red_on", "green_dim", False),
        ("green_on", "yellow_dim", "red_dim", "red_on", "green_dim", True),
        ("green_dim", "yellow_on", "red_dim", "red_on", "green_dim", True),
        ("green_dim", "yellow_on", "red_dim", "red_dim", "green_dim", False),
        ("green_dim", "yellow_dim", "red_on", "red_dim", "green_bright", False),
        ("green_dim", "yellow_dim", "red_on", "red_dim", "green_on", True),
        ("green_on", "yellow_dim", "red_on", "red_on", "green_dim", False),
    ]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        cg, cy, cr, pr, pg, btn = SEQ[f]
        paint_lamp_rect(px, 4, 9, 5, 5, cg)
        paint_lamp_rect(px, 10, 9, 5, 5, cy)
        paint_lamp_rect(px, 16, 9, 5, 5, cr)

        # Pedestrian Red window (x=25..28, y=38..43)
        if pr == "red_dim":
            paint_lamp_rect(px, 25, 38, 4, 6, "red_dim")
        else:
            paint_lamp_rect(px, 25, 38, 4, 6, "red_on")
            px[26, 40] = hex_rgba("#cac7d6")
            px[27, 40] = hex_rgba("#cac7d6")
            px[26, 41] = hex_rgba("#cac7d6")
            px[27, 41] = hex_rgba("#cac7d6")

        # Pedestrian Green window (x=25..28, y=46..51)
        if pg in ("green_on", "green_bright"):
            paint_lamp_rect(px, 25, 46, 4, 6, pg)
            px[26, 48] = hex_rgba("#cac7d6")
            px[27, 48] = hex_rgba("#cac7d6")
            px[26, 49] = hex_rgba("#a3a0ad")
            px[27, 49] = hex_rgba("#cac7d6")

        # Push button wait LED at (26..27, 59..61)
        if btn:
            px[26, 60] = hex_rgba("#de8264")
            px[27, 60] = hex_rgba("#b89d53")

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 6. jp_city__jp-prop-signal-overhead (64x48, 8f, 8fps)
# ---------------------------------------------------------------------------
def anim_signal_overhead(orig: Image.Image, N: int):
    # Left Car (y=11..14): G x=16..19, Y x=21..24, R x=26..29
    # Right Car (y=11..14): G x=38..41, Y x=43..46, R x=48..51
    # Left Ped: R (x=10..13, y=24..28), G (x=10..13, y=30..34)
    # Right Ped: R (x=50..53, y=24..28), G (x=50..53, y=30..34)
    # Bottom Pole Blinkers: Left (x=8..10, y=38..41), Right (x=53..55, y=38..41)
    frames = [orig.copy()]
    # f=0 has: Left=(R, ped R), Right=(G, ped G), both blinkers bright
    SEQ = [
        None,
        # f=1: Right G steady, Right Ped G blinks dim, blinker L bright / R dim
        (("green_dim", "yellow_dim", "red_on"), ("green_bright", "yellow_dim", "red_dim"), "R", "G_blink", True, False),
        # f=2: Right Car -> Yellow, Right Ped -> Red
        (("green_dim", "yellow_dim", "red_on"), ("green_dim", "yellow_on", "red_dim"), "R", "R", False, True),
        # f=3: All-red brief clearance / Right Yellow->Red
        (("green_dim", "yellow_dim", "red_on"), ("green_dim", "yellow_dim", "red_on"), "R", "R", True, False),
        # f=4: Left Car -> Green, Left Ped -> Green!
        (("green_bright", "yellow_dim", "red_dim"), ("green_dim", "yellow_dim", "red_on"), "G", "R", False, True),
        # f=5: Left Car Green steady, Left Ped Green blink
        (("green_on", "yellow_dim", "red_dim"), ("green_dim", "yellow_dim", "red_on"), "G_blink", "R", True, False),
        # f=6: Left Car -> Yellow, Left Ped -> Red
        (("green_dim", "yellow_on", "red_dim"), ("green_dim", "yellow_dim", "red_on"), "R", "R", False, True),
        # f=7: Left Car -> Red, Right Car pre-glows Green, Right Ped pre-glows Green
        (("green_dim", "yellow_dim", "red_on"), ("green_on", "yellow_dim", "red_dim"), "R", "G_blink", True, True),
    ]

    def paint_ped_pair(px, x0, state):
        if state == "R":
            paint_lamp_rect(px, x0, 24, 4, 5, "red_on")
            px[x0 + 1, 26] = hex_rgba("#cac7d6")
            px[x0 + 2, 26] = hex_rgba("#cac7d6")
            paint_lamp_rect(px, x0, 30, 4, 5, "green_dim")
        elif state == "G":
            paint_lamp_rect(px, x0, 24, 4, 5, "red_dim")
            paint_lamp_rect(px, x0, 30, 4, 5, "green_bright")
            px[x0 + 1, 32] = hex_rgba("#cac7d6")
            px[x0 + 2, 32] = hex_rgba("#cac7d6")
        else:  # G_blink
            paint_lamp_rect(px, x0, 24, 4, 5, "red_dim")
            paint_lamp_rect(px, x0, 30, 4, 5, "green_on")

    def paint_blinker(px, x0, lit):
        c_outer = hex_rgba("#b89d53") if lit else hex_rgba("#52351e")
        c_inner = hex_rgba("#fae29f") if lit else hex_rgba("#856437")
        for dy in range(4):
            for dx in range(3):
                px[x0 + dx, 38 + dy] = c_inner if (dx == 1 and dy in (1, 2)) else c_outer

    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        l_car, r_car, l_ped, r_ped, bl_l, bl_r = SEQ[f]
        paint_lamp_rect(px, 16, 11, 4, 4, l_car[0])
        paint_lamp_rect(px, 21, 11, 4, 4, l_car[1])
        paint_lamp_rect(px, 26, 11, 4, 4, l_car[2])

        paint_lamp_rect(px, 38, 11, 4, 4, r_car[0])
        paint_lamp_rect(px, 43, 11, 4, 4, r_car[1])
        paint_lamp_rect(px, 48, 11, 4, 4, r_car[2])

        paint_ped_pair(px, 10, l_ped)
        paint_ped_pair(px, 50, r_ped)
        paint_blinker(px, 8, bl_l)
        paint_blinker(px, 53, bl_r)
        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 7. jp_city__jp-road-signal-car (16x32, 8f, 8fps)
# ---------------------------------------------------------------------------
def anim_road_signal_car(orig: Image.Image, N: int):
    # 3x3 lamps at y=6..8: Green x=2..4 (LIT in f=0), Yellow x=6..8, Red x=10..12
    frames = [orig.copy()]
    SEQ = [
        None,
        ("green_bright", "yellow_dim", "red_dim"),
        ("green_on", "yellow_on", "red_dim"),
        ("green_dim", "yellow_on", "red_dim"),
        ("green_dim", "yellow_dim", "red_on"),
        ("green_dim", "yellow_dim", "red_on"),
        ("green_dim", "yellow_dim", "red_on"),
        ("green_on", "yellow_dim", "red_dim"),
    ]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        cg, cy, cr = SEQ[f]
        paint_lamp_rect(px, 2, 6, 3, 3, cg)
        paint_lamp_rect(px, 6, 6, 3, 3, cy)
        paint_lamp_rect(px, 10, 6, 3, 3, cr)
        # Add subtle core variation between f=4,5,6 so every frame is unique
        if f == 5:
            px[11, 7] = hex_rgba("#fad0b8")
        elif f == 6:
            px[10, 6] = hex_rgba("#de8264")
            px[11, 7] = hex_rgba("#de8264")
        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 8. jp_city__jp-road-signal-ped (16x32, 8f, 8fps)
# ---------------------------------------------------------------------------
def anim_road_signal_ped(orig: Image.Image, N: int):
    # Upper Red box: x=4..11, y=2..5 (dark bg #28272e)
    # Lower Green box: x=4..11, y=7..10 (dark bg #28272e)
    BG = hex_rgba("#28272e")
    RED_LIT = hex_rgba("#de8264")
    RED_HOT = hex_rgba("#f2a68a")
    RED_OFF = hex_rgba("#4a2222")
    GRN_LIT = hex_rgba("#689e63")
    GRN_HOT = hex_rgba("#8fd488")
    GRN_MID = hex_rgba("#49804c")
    GRN_OFF = hex_rgba("#254a32")

    RED_PERSON = [(7, 2), (8, 2), (6, 3), (7, 3), (8, 3), (9, 3), (7, 4), (8, 4), (6, 5), (9, 5)]
    WALK_POSE_A = [(7, 7), (8, 7), (6, 8), (7, 8), (8, 8), (5, 9), (7, 9), (8, 9), (9, 9), (7, 10), (9, 10)]
    WALK_POSE_B = [(7, 7), (8, 7), (6, 8), (7, 8), (8, 8), (6, 9), (7, 9), (8, 9), (6, 10), (8, 10)]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        for y in list(range(2, 6)) + list(range(7, 11)):
            for x in range(4, 12):
                px[x, y] = BG

        if f == 1:
            # Red bright pulse, Green dark
            for (x, y) in RED_PERSON:
                px[x, y] = RED_HOT if y in (2, 3) else RED_LIT
            for (x, y) in WALK_POSE_A:
                px[x, y] = GRN_OFF
        elif f in (2, 3, 4, 5):
            # Red off silhouette, Green WALK animated stride!
            for (x, y) in RED_PERSON:
                px[x, y] = RED_OFF
            pose = WALK_POSE_A if (f % 2 == 0) else WALK_POSE_B
            c_top = GRN_HOT if f in (2, 3) else GRN_LIT
            for (x, y) in pose:
                px[x, y] = c_top if y <= 8 else GRN_LIT
        elif f == 6:
            # Pre-red green blink (dimmer green)
            for (x, y) in RED_PERSON:
                px[x, y] = RED_OFF
            for (x, y) in WALK_POSE_A:
                px[x, y] = GRN_MID
        else:  # f == 7: Red re-ignites
            for (x, y) in RED_PERSON:
                px[x, y] = hex_rgba("#bf6446") if y >= 4 else RED_LIT
            for (x, y) in WALK_POSE_A:
                px[x, y] = GRN_OFF

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 9. jp_city__jp-st-barber--alley (16x32, 8f, 8fps)
# ---------------------------------------------------------------------------
def anim_barber_pole(orig: Image.Image, N: int):
    """
    Exact 8-row vertical periodicity (y=6..19, x=5..9) in origPng!
    Shifting (y - 6 + f) % 8 scrolls the helical Red/White/Blue stripes upward
    at a constant 1.0 px/frame while preserving cylindrical right-edge shading.
    """
    opx = orig.load()
    # Extract the exact 8-row periodic stripe pattern from origPng y=6..13, x=5..9
    stripe_rows = [[opx[x, 6 + k] for x in range(5, 10)] for k in range(8)]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()
        for y in range(6, 20):
            row_colors = stripe_rows[(y - 6 + f) % 8]
            for i, x in enumerate(range(5, 10)):
                px[x, y] = row_colors[i]

        # Subtle traveling specular gleam on the chrome dome cap (x=5..8, y=4)
        cap_cols = [hex_rgba("#a8aeb0"), hex_rgba("#cdd2d0"), hex_rgba("#f2eeea"), hex_rgba("#a8aeb0")]
        gleam_pos = f % 4
        for i, x in enumerate(range(5, 9)):
            px[x, 4] = hex_rgba("#f2eeea") if i == gleam_pos else cap_cols[i]

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 10. jp_city__jp-st-gacha--alley (16x32, 8f, 8fps)
# ---------------------------------------------------------------------------
def anim_gacha_alley(orig: Image.Image, N: int):
    opx = orig.load()
    GLASS_BASE = {"#86b8c8", "#c4e0e4", "#5490a8"}
    GLASS_SHEEN_1 = hex_rgba("#c4e0e4")
    GLASS_SHEEN_2 = hex_rgba("#eef2f2")

    # Capsule bright highlight lift map
    CAP_BRIGHT = {
        "#d86a44": hex_rgba("#f8eca0"),
        "#b84434": hex_rgba("#d86a44"),
        "#ecd060": hex_rgba("#f8eca0"),
        "#6c98cc": hex_rgba("#c4e0e4"),
        "#4470b0": hex_rgba("#6c98cc"),
        "#3c9858": hex_rgba("#86b8c8"),
    }

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()

        # (A) Diagonal LED showcase light sweep across upper (y=4..8) & lower (y=17..21) windows
        band_u = 3 + int(f * 1.6)  # sweeps x+y-4 across 2..15
        band_l = 3 + int(((f + 4) % N) * 1.6)
        for (wy0, wy1, band) in ((4, 8, band_u), (17, 21, band_l)):
            for y in range(wy0, wy1 + 1):
                for x in range(2, 11):
                    hx = rgb_hex(opx[x, y])
                    diag = (x - 2) + (y - wy0)
                    dist = abs(diag - band)
                    if dist == 0:
                        if hx in GLASS_BASE:
                            px[x, y] = GLASS_SHEEN_2
                        elif hx in CAP_BRIGHT:
                            px[x, y] = CAP_BRIGHT[hx]
                    elif dist == 1 and hx in GLASS_BASE:
                        px[x, y] = GLASS_SHEEN_1

        # (B) Upper rotary coin crank (x=3..5, y=11..12) turns & dispenses a capsule into chute (x=8..10, y=11..13)
        dial_ring = [(4, 11), (5, 11), (5, 12), (4, 12), (3, 12), (3, 11)]
        knob_idx = f % len(dial_ring)
        for i, (dx, dy) in enumerate(dial_ring):
            if i == knob_idx:
                px[dx, dy] = hex_rgba("#eef2f2")
            elif i == (knob_idx + 3) % len(dial_ring):
                px[dx, dy] = hex_rgba("#5c6480")
            else:
                px[dx, dy] = hex_rgba("#848a92")

        # Capsule drop choreography in upper dispenser slot (x=8..10, y=11..13, dark #1a1226 at f=0)
        if f == 3:
            # Capsule emerges at top of chute (y=11)
            px[8, 11] = hex_rgba("#f8eca0")
            px[9, 11] = hex_rgba("#ecd060")
        elif f == 4:
            # Drops to middle of chute (y=12)
            px[8, 12] = hex_rgba("#f8eca0")
            px[9, 12] = hex_rgba("#d86a44")
            px[8, 13] = hex_rgba("#b84434")
            px[9, 13] = hex_rgba("#8e2a30")
        elif f in (5, 6):
            # Rests at bottom of chute with glint before pickup
            px[8, 12] = hex_rgba("#ecd060") if f == 5 else hex_rgba("#aa8024")
            px[9, 12] = hex_rgba("#d86a44") if f == 5 else hex_rgba("#8e2a30")
            px[8, 13] = hex_rgba("#b84434")
            px[9, 13] = hex_rgba("#8e2a30")

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 11. jp_city__jp-tram-ped-signal (16x48, 8f, 8fps)
# ---------------------------------------------------------------------------
def anim_tram_ped_signal(orig: Image.Image, N: int):
    # Upper Red compartment: x=5..11, y=3..9 (housing bg #5a1d1a / #3a1616)
    # Lower Green compartment: x=5..11, y=12..18 (housing bg #254a32)
    RED_BG = hex_rgba("#421716")
    RED_ON_A = hex_rgba("#de8264")
    RED_ON_B = hex_rgba("#bf6446")
    RED_HOT = hex_rgba("#f2ac91")
    RED_OFF = hex_rgba("#6e2420")

    GRN_BG = hex_rgba("#254a32")
    GRN_HOT = hex_rgba("#8fd488")
    GRN_ON = hex_rgba("#689e63")
    GRN_MID = hex_rgba("#49804c")
    GRN_OFF = hex_rgba("#34633c")

    RED_MAN = [
        (8, 4),
        (7, 5), (8, 5), (9, 5),
        (7, 6), (8, 6), (9, 6),
        (8, 7),
        (7, 8), (9, 8),
    ]
    GRN_WALK_A = [
        (8, 13),
        (7, 14), (8, 14), (9, 14),
        (7, 15), (8, 15),
        (8, 16),
        (7, 17), (9, 17),
        (6, 18), (9, 18),
    ]
    GRN_WALK_B = [
        (8, 13),
        (7, 14), (8, 14), (9, 14),
        (8, 15), (9, 15),
        (8, 16),
        (7, 17), (8, 17),
        (7, 18), (10, 18),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()

        # Clear interior of both signal windows
        for y in range(3, 10):
            for x in range(5, 12):
                px[x, y] = hex_rgba("#5a1d1a") if f in (1, 7) else RED_BG
        for y in range(12, 19):
            for x in range(5, 12):
                px[x, y] = GRN_BG

        if f == 1:
            # Red standing person bright glow
            for (x, y) in RED_MAN:
                px[x, y] = RED_HOT if (x == 8 and y in (5, 6)) else (RED_ON_B if x == 9 else RED_ON_A)
            for (x, y) in GRN_WALK_A:
                px[x, y] = GRN_OFF
        elif f in (2, 3, 4, 5):
            # Green walking person active with alternating stride & subtle LED shimmer (8/8 unique frames)
            for (x, y) in RED_MAN:
                px[x, y] = RED_OFF
            pose = GRN_WALK_A if (f % 2 == 0) else GRN_WALK_B
            for (x, y) in pose:
                if f == 2:
                    px[x, y] = GRN_HOT if y <= 15 else GRN_ON
                elif f == 3:
                    px[x, y] = GRN_HOT if y <= 14 else GRN_ON
                elif f == 4:
                    px[x, y] = GRN_ON if y >= 15 else GRN_HOT
                    px[8, 13] = GRN_ON
                else:  # f == 5
                    px[x, y] = GRN_ON if y <= 16 else GRN_MID
        elif f == 6:
            # Pre-red green blink
            for (x, y) in RED_MAN:
                px[x, y] = RED_OFF
            for (x, y) in GRN_WALK_A:
                px[x, y] = GRN_MID
        else:  # f == 7
            for (x, y) in RED_MAN:
                px[x, y] = RED_ON_A if y <= 6 else RED_ON_B
            for (x, y) in GRN_WALK_A:
                px[x, y] = GRN_OFF

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 12. jp_city__jp-door-noren (32x48, 8f, 6fps)
# ---------------------------------------------------------------------------
def anim_door_noren(orig: Image.Image, N: int):
    """
    Hanging two-panel indigo noren curtain (y=12..28, x=2..29; rod at y=12).
    Lower wooden lattice door (y=29..45) stays completely stationary.
    """
    W, H = orig.size
    opx = orig.load()

    INDIGO_FOLD_BRIGHT = hex_rgba("#2d3c7a")
    INDIGO_DARK = hex_rgba("#12173d")
    TRANSOM_REVEAL = hex_rgba("#331f21")
    SLIT_SHADOW = hex_rgba("#12173d")

    # Smooth row-threshold pendulum curves for left & right flaps (no jagged notches!)
    # Each entry: (dx_sign, start_y_for_shift, lift_center_hem)
    FLAP_L_CFG = [
        (0, 99, False),   # f=0
        (1, 22, False),   # f=1: gentle lower sway right
        (1, 17, True),    # f=2: full breeze right + subtle arched hem lift
        (1, 20, False),   # f=3: settling from right
        (0, 99, False),   # f=4: passing center with soft fold wave
        (-1, 22, False),  # f=5: gentle sway left
        (-1, 17, True),   # f=6: full breeze left + subtle arched hem lift
        (-1, 23, False),  # f=7: settling back to f=0
    ]
    FLAP_R_CFG = [
        (0, 99, False),
        (0, 99, False),
        (1, 19, False),
        (1, 17, True),
        (1, 23, False),
        (0, 99, False),
        (-1, 19, False),
        (-1, 21, True),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        for y in range(13, 29):
            for x in range(0, W):
                px[x, y] = (0, 0, 0, 0)

        s_l, y_l, lift_l = FLAP_L_CFG[f]
        s_r, y_r, lift_r = FLAP_R_CFG[f]

        for y in range(13, 29):
            dx_l = s_l if y >= y_l else 0
            dx_r = s_r if y >= y_r else 0

            # Left flap (orig x=2..15)
            for ox in range(2, 16):
                c = opx[ox, y]
                if c[3] == 255:
                    nx = clamp_int(ox + dx_l, 1, 30)
                    if rgb_hex(c) == "#1f295c" and 14 <= y <= 27:
                        fold = periodic_wave_delta((ox + 0.45 * y) / 13.0, t)
                        if fold > 0.75:
                            c = INDIGO_FOLD_BRIGHT
                        elif fold < -0.85:
                            c = INDIGO_DARK
                    px[nx, y] = c

            # Right flap (orig x=16..29)
            for ox in range(16, 30):
                c = opx[ox, y]
                if c[3] == 255:
                    nx = clamp_int(ox + dx_r, 1, 30)
                    if rgb_hex(c) == "#1f295c" and 14 <= y <= 27:
                        fold = periodic_wave_delta((ox + 0.45 * y) / 13.0 + 0.15, t)
                        if fold > 0.75:
                            c = INDIGO_FOLD_BRIGHT
                        elif fold < -0.85:
                            c = INDIGO_DARK
                    px[nx, y] = c

            # Keep center doorway slit (x=14..17) backed by dark interior shadow, never transparent holes
            for sx in range(14, 18):
                if px[sx, y][3] == 0:
                    px[sx, y] = SLIT_SHADOW

        # Smooth arched 1px billow lift along middle of flap hem (revealing dark wood lintel underneath)
        if lift_l:
            for x in range(5 + s_l, 13 + s_l):
                if px[x, 28][3] == 255:
                    px[x, 27] = INDIGO_DARK
                    px[x, 28] = TRANSOM_REVEAL
        if lift_r:
            for x in range(19 + s_r, 27 + s_r):
                if px[x, 28][3] == 255:
                    px[x, 27] = INDIGO_DARK
                    px[x, 28] = TRANSOM_REVEAL

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 13. jp_city__jp-prop-nobori-aka (16x48, 8f, 6fps)
# ---------------------------------------------------------------------------
def anim_nobori_aka(orig: Image.Image, N: int):
    """
    Red vertical nobori flag:
      - Top crossbar (y=2..3) & left pole (x=1..3, y=3..43) & base (y=44..47) stay 100% static.
      - Banner cloth (x=4..13, y=4..34) ripples with a smooth, long-wavelength downward wind curve
        (zero jagged sawtooth steps!).
    """
    W, H = orig.size
    opx = orig.load()

    RED_RAMP_HEX = ["#5a1d1a", "#862c22", "#a9432f", "#bf6446", "#d67a5c"]
    RED_RAMP = [hex_rgba(c) for c in RED_RAMP_HEX]
    RED_IDX = {c: i for i, c in enumerate(RED_RAMP_HEX)}

    WHT_RAMP_HEX = ["#a3a0ad", "#cac7d6", "#f6f1fc"]
    WHT_RAMP = [hex_rgba(c) for c in WHT_RAMP_HEX]
    WHT_IDX = {c: i for i, c in enumerate(WHT_RAMP_HEX)}

    OUTLINE = hex_rgba("#28272e")
    HEM_DARK = hex_rgba("#5a1d1a")

    def smooth_edge_dx(y: int, f: int) -> int:
        """Continuous downward-propagating C/S-curve along y=4..34 (steps by at most 1px over long spans)."""
        if y <= 5 or f == 0:
            return 0
        if f == 1:
            return 1 if 8 <= y <= 21 else 0
        if f == 2:
            return 1 if 12 <= y <= 28 else 0
        if f == 3:
            return 1 if 17 <= y <= 34 else 0
        if f == 4:
            if 8 <= y <= 17:
                return -1
            if 24 <= y <= 34:
                return 1
            return 0
        if f == 5:
            return -1 if 12 <= y <= 26 else 0
        if f == 6:
            return -1 if 17 <= y <= 33 else 0
        if f == 7:
            return -1 if 24 <= y <= 34 else 0
        return 0

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        for y in range(4, 36):
            for x in range(4, W):
                px[x, y] = (0, 0, 0, 0)

        for y in range(4, 35):
            v = (y - 4) / 30.0
            edge_dx = smooth_edge_dx(y, f)
            orig_right = 13 if y <= 33 else 12
            new_right = orig_right + edge_dx

            for nx in range(4, new_right + 1):
                if nx == new_right:
                    px[nx, y] = OUTLINE
                    continue
                if nx == new_right - 1 and y < 33:
                    px[nx, y] = HEM_DARK
                    continue
                if y == 33:
                    px[nx, y] = opx[min(nx, 12), 33]
                    continue
                if y == 34:
                    px[nx, y] = OUTLINE
                    continue

                # Smoothly resample interior cloth [4 .. new_right-2] from orig [4 .. 11]
                span_new = max(1, (new_right - 2) - 4)
                ox = 4 + int(round((nx - 4) * 7.0 / span_new))
                ox = clamp_int(ox, 4, 11)
                c0 = opx[ox, y]
                hx = rgb_hex(c0)

                # Long-wavelength diagonal cloth sheen wave traveling down-right
                u = (nx - 4) / 8.0
                fold = u * periodic_wave_delta(0.75 * v + 0.15 * u, t)
                step = int(round(0.95 * fold))

                if hx in RED_IDX:
                    px[nx, y] = RED_RAMP[clamp_int(RED_IDX[hx] + step, 0, len(RED_RAMP) - 1)]
                elif hx in WHT_IDX:
                    px[nx, y] = WHT_RAMP[clamp_int(WHT_IDX[hx] + step, 0, len(WHT_RAMP) - 1)]
                else:
                    px[nx, y] = c0

        # Subtle 1px flutter lift at the outer bottom corner on peak upward gust (f=3)
        if f == 3:
            for x in range(9, 15):
                if px[x, 34][3] == 255:
                    px[x, 33] = OUTLINE
                    px[x, 34] = (0, 0, 0, 0)

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 14. jp_city__jp-prop-string-lanterns4 (64x16, 8f, 6fps)
# ---------------------------------------------------------------------------
def anim_string_lanterns4(orig: Image.Image, N: int):
    """
    4 red chochin lanterns hanging from a twin-span catenary wire (y=0..6).
    Each lantern pivots cleanly below its wire cap with phase-lagged 1px pendulum sway
    + warm internal candle glow wave.
    """
    W, H = orig.size
    opx = orig.load()

    # (x0, x1, y_top, y_swing_start, y1)
    LANTERNS = [
        (7, 13, 6, 8, 14),
        (20, 26, 7, 9, 15),
        (36, 42, 6, 7, 15),   # L3 red shoulder begins at y=7 beneath y=6 cap!
        (49, 55, 7, 10, 15),  # L4 red shoulder begins at y=10 beneath y=7..9 cap!
    ]
    SWAY_A = [0, 1, 1, 0, 0, -1, -1, 0]
    SWAY_B = [0, 0, 1, 1, 0, 0, -1, -1]

    RED_GLOW_RAMP = ["#5a1d1a", "#862c22", "#a9432f", "#bf6446", "#de8264", "#e8a472"]
    RED_RGBA = [hex_rgba(c) for c in RED_GLOW_RAMP]
    RED_MAP = {c: i for i, c in enumerate(RED_GLOW_RAMP)}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        for idx, (x0, x1, y_top, y_sw, y1) in enumerate(LANTERNS):
            sway_seq = SWAY_A if (idx % 2 == 0) else SWAY_B
            dx_bot = sway_seq[f]

            for y in range(y_sw, y1 + 1):
                for x in range(max(0, x0 - 1), min(W, x1 + 2)):
                    px[x, y] = (0, 0, 0, 0)

            glow_delta = periodic_wave_delta(0.25 * idx, t)
            glow_step = int(round(0.95 * glow_delta))

            for y in range(y_top, y1 + 1):
                shift = dx_bot if y >= y_sw else 0
                for x in range(x0, x1 + 1):
                    c = opx[x, y]
                    if c[3] == 255:
                        hx = rgb_hex(c)
                        if hx in RED_MAP:
                            c = RED_RGBA[clamp_int(RED_MAP[hx] + glow_step, 0, len(RED_RGBA) - 1)]
                        px[x + shift, y] = c

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 15. jp_city__jp-st-ac-stack--alley (16x32, 8f, 8fps)
# ---------------------------------------------------------------------------
def anim_ac_stack(orig: Image.Image, N: int):
    """
    2-tier AC outdoor unit:
      Upper circular fan interior: x=4..7, y=7..10
      Lower circular fan interior: x=4..7, y=18..21
    Rotates the exact 12-pixel perimeter fan-blade ring 360 degrees across 8 frames!
    """
    opx = orig.load()

    # 12-pixel clockwise ring offsets within a 4x4 fan box
    RING_OFFS = [
        (0, 0), (1, 0), (2, 0), (3, 0),
        (3, 1), (3, 2), (3, 3),
        (2, 3), (1, 3), (0, 3),
        (0, 2), (0, 1),
    ]
    HUB_OFFS = [(1, 1), (2, 1), (2, 2), (1, 2)]

    ring_u0 = [opx[4 + dx, 7 + dy] for (dx, dy) in RING_OFFS]
    ring_l0 = [opx[4 + dx, 18 + dy] for (dx, dy) in RING_OFFS]

    # Monotonic clockwise shifts around the 12-slot ring (0 at f=0, 11 at f=7 -> seamless 360 deg!)
    SHIFT_U = [0, 1, 3, 4, 6, 7, 9, 11]
    SHIFT_L = [0, 2, 3, 5, 6, 8, 9, 11]

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()

        su = SHIFT_U[f]
        sl = SHIFT_L[f]
        for i, (dx, dy) in enumerate(RING_OFFS):
            px[4 + dx, 7 + dy] = ring_u0[(i - su) % 12]
            px[4 + dx, 18 + dy] = ring_l0[(i - sl) % 12]

        # Subtle rotating specular bevel on the 2x2 fan hub (#484a58 orbiting #30303f)
        hu_idx = f % 4
        hl_idx = (f + 2) % 4
        for j, (dx, dy) in enumerate(HUB_OFFS):
            px[4 + dx, 7 + dy] = hex_rgba("#484a58") if j == hu_idx else hex_rgba("#30303f")
            px[4 + dx, 18 + dy] = hex_rgba("#484a58") if j == hl_idx else hex_rgba("#30303f")

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 16. jp_city__jp-prop-kaminarimon (192x144, 8f, 6fps)
# ---------------------------------------------------------------------------
def anim_kaminarimon(orig: Image.Image, N: int):
    """
    Giant Kaminarimon chochin lantern (x=77..114, y=60..120) hanging in the central archway (#28272e).
      1. Dignified heavy pivoted sway (±1px on lower half y>=88, smooth mid transition, zero ring artifacts).
      2. Bottom metal/tassel fringe ripple (y=118..120, x=83..108).
      3. Smooth, ring-free warm candle breathing inside the central luminous core (preserving cylindrical
         left-to-right gradient, bamboo ribs, and black 雷門 calligraphy).
    """
    opx = orig.load()
    ARCH_BG = hex_rgba("#28272e")

    # Subtle warm candle tints that preserve cylindrical banding (no concentric bullseye rings!)
    WARM_LIFT = {
        "#de8264": hex_rgba("#eab082"),
        "#bf6446": hex_rgba("#d47854"),
        "#a9432f": hex_rgba("#bf6446"),
    }
    WARM_DEEP = {
        "#de8264": hex_rgba("#d27456"),
        "#bf6446": hex_rgba("#b0563b"),
    }

    LOWER_SWAY = [0, 1, 1, 0, 0, -1, -1, 0]
    MID_SWAY = [0, 0, 1, 0, 0, 0, -1, 0]
    RIB_ROWS = {66, 71, 76, 81, 86, 91, 96, 101, 106, 111, 116}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        for y in range(62, 121):
            for x in range(76, 116):
                px[x, y] = ARCH_BG

        dx_mid = MID_SWAY[f]
        dx_low = LOWER_SWAY[f]

        # Smooth candle breathing envelope across the 8 frames: warm peak f=2..3, gentle dip f=6
        candle = math.sin(TWO_PI * t)

        for y in range(62, 120):
            if y < 78:
                shift = 0
            elif y < 92:
                shift = dx_mid
            else:
                shift = dx_low

            is_rib = (y in RIB_ROWS)
            in_candle_band = (71 < y < 106) and (not is_rib)

            for x in range(77, 115):
                c = opx[x, y]
                hx = rgb_hex(c)
                if hx == "#28272e" and (x <= 82 or x >= 109) and y < 117:
                    continue

                # Smooth central core candle glow (no concentric rings!)
                if in_candle_band and (81 <= x <= 109):
                    # Soft vertical window strongest near heart of lantern (y=82..96)
                    core_y = 77 <= y <= 100
                    if candle > 0.55 and (core_y or 84 <= x <= 106) and hx in WARM_LIFT:
                        c = WARM_LIFT[hx]
                    elif 0.2 < candle <= 0.55 and core_y and (85 <= x <= 105) and hx in WARM_LIFT:
                        c = WARM_LIFT[hx]
                    elif candle < -0.65 and (not core_y) and hx in WARM_DEEP:
                        c = WARM_DEEP[hx]

                nx = clamp_int(x + shift, 76, 115)
                px[nx, y] = c

        # Bottom fringe flutter along y=118..120, x=83..108
        for ox in range(83, 109):
            nx = ox + dx_low
            w_fringe = periodic_wave_delta(ox / 9.0, t)
            px[nx, 118] = hex_rgba("#bbb4c4") if w_fringe > 0.65 else hex_rgba("#817c8c")
            if w_fringe > 0.55:
                px[nx, 119] = hex_rgba("#856437")
                px[nx, 120] = hex_rgba("#817c8c")
            elif w_fringe < -0.8:
                px[nx, 119] = ARCH_BG
            else:
                px[nx, 119] = hex_rgba("#817c8c")

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 17. jp_city__jp-st-tap--alley (16x32, 8f, 6fps)
# ---------------------------------------------------------------------------
def anim_tap_alley(orig: Image.Image, N: int):
    """
    Courtyard brass tap (x=0..4, y=15..18) dripping a water bead down x=3, y=19..22
    into the blue water bucket (rim y=23, water interior x=4..7, y=24), triggering a
    clean concentric bucket-water ripple.
    """
    DROP_BRIGHT = hex_rgba("#6c98cc")
    DROP_MID = hex_rgba("#4470b0")
    DROP_DEEP = hex_rgba("#2c4c90")
    WATER_DARK = hex_rgba("#1c3068")
    BRASS_GLINT = hex_rgba("#ecd060")

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()

        if f == 1:
            # Drop swells beneath brass tap nozzle at (3, 19)
            px[3, 19] = DROP_MID
            px[2, 17] = BRASS_GLINT
        elif f == 2:
            # Full glistening bead about to detach
            px[3, 19] = DROP_BRIGHT
            px[3, 20] = DROP_MID
            px[3, 17] = BRASS_GLINT
        elif f == 3:
            # Falling mid-air (y=20..21)
            px[3, 20] = DROP_MID
            px[3, 21] = DROP_BRIGHT
        elif f == 4:
            # Reaching bucket rim (y=21..22)
            px[3, 21] = DROP_DEEP
            px[3, 22] = DROP_BRIGHT
            px[4, 24] = DROP_DEEP
        elif f == 5:
            # Splash impact into bucket water (x=4..7, y=24) + crown droplet at (5, 22)
            px[5, 22] = DROP_BRIGHT
            px[4, 24] = DROP_BRIGHT
            px[5, 24] = DROP_MID
            px[6, 24] = DROP_DEEP
            px[7, 24] = WATER_DARK
        elif f == 6:
            # Ripple travels rightward across bucket surface (x=4..7, y=24)
            px[4, 24] = DROP_DEEP
            px[5, 24] = DROP_BRIGHT
            px[6, 24] = DROP_MID
            px[7, 24] = DROP_DEEP
            px[6, 23] = DROP_MID
        else:  # f == 7: Ripple settles at right wall before returning to calm #1c3068 at f=0
            px[4, 24] = WATER_DARK
            px[5, 24] = DROP_DEEP
            px[6, 24] = DROP_BRIGHT
            px[7, 24] = DROP_MID

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 18. jp_city__jp-in-wh-fountain-dry (32x32, 12f, 8fps)
# ---------------------------------------------------------------------------
def anim_fountain_dry(orig: Image.Image, N: int):
    """
    Old half-dry warehouse stone fountain:
      Central nozzle (x=15..16, y=6..7) sputters a weak bubble of water that trickles
      down the weathered groove on the square pillar (x=15, y=9..17) and spreads a
      shallow glistening damp ripple at the pillar foot (x=11..20, y=18..21) before seeping away.
    """
    opx = orig.load()
    WET_DARK = hex_rgba("#393742")
    WET_SLATE = hex_rgba("#4a6278")
    WET_MID = hex_rgba("#7f8191")
    WET_GLINT = hex_rgba("#999dad")
    WET_FOAM = hex_rgba("#cdc9de")

    frames = [orig.copy()]
    for f in range(1, N):
        im = orig.copy()
        px = im.load()

        # (A) Sputtering bubble at central cap nozzle (x=15..16, y=6..8) in f=1..5
        if f == 1:
            px[15, 7] = WET_GLINT
            px[16, 7] = WET_MID
        elif f == 2:
            px[15, 6] = WET_FOAM
            px[16, 6] = WET_GLINT
            px[15, 7] = WET_SLATE
        elif f == 3:
            px[15, 6] = WET_GLINT
            px[15, 7] = WET_FOAM
            px[15, 8] = WET_GLINT
            px[16, 7] = WET_MID
        elif f == 4:
            px[15, 7] = WET_MID
            px[15, 8] = WET_FOAM
            px[15, 9] = WET_GLINT
        elif f == 5:
            px[15, 8] = WET_SLATE
            px[15, 9] = WET_MID

        # (B) Trickle running down the pillar face groove (x=15, y=10..17) in f=3..9
        if 3 <= f <= 9:
            head_y = 9 + int((f - 3) * 1.4)  # advances 9 -> 17
            for y in range(10, 18):
                if y == head_y:
                    px[15, y] = WET_FOAM
                elif y == head_y - 1:
                    px[15, y] = WET_GLINT
                elif head_y - 3 <= y < head_y - 1:
                    px[15, y] = WET_SLATE

        # (C) Shallow damp puddle ring expanding on basin floor around pillar base (y=18..21, x=11..20) in f=6..11
        if f >= 6:
            rad = (f - 5.5) * 1.15  # expands 0.6 -> 6.3
            for y in range(18, 22):
                for x in range(10, 22):
                    # Only paint on the dry basin slate floor (#575666 / #4c3027 / #777580) outside pillar (x=13..18, y<=18)
                    if y == 18 and 13 <= x <= 18:
                        continue
                    hx = rgb_hex(opx[x, y])
                    if hx in ("#575666", "#777580", "#4c3027"):
                        d = math.hypot((x - 15.5) / 1.0, (y - 18.5) / 0.55)
                        diff = abs(d - rad)
                        if diff < 0.75 and f <= 10:
                            px[x, y] = WET_GLINT if f <= 8 else WET_MID
                        elif d < rad and f <= 9:
                            px[x, y] = WET_SLATE
                        elif diff < 1.1 and f == 11:
                            px[x, y] = WET_DARK  # damp trace evaporating before f=0

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# 19. jp_city__jp-spring-basin (32x32, 12f, 8fps)
# ---------------------------------------------------------------------------
def anim_spring_basin(orig: Image.Image, N: int):
    """
    Stone spring basin fed by a vertical green bamboo spout (x=13..18, y=0..9):
      - Falling water stream at x=14..17, y=10..12
      - Concentric elliptical ripples across spring water (#39536b, #3c726f, #4a7387, #7d8ebf)
      - Preserves bamboo pipe (y<=9) and wooden ladle (x>=19, y>=16) untouched.
    """
    opx = orig.load()
    RAMP_HEX = ["#39536b", "#3c726f", "#4a7387", "#7d8ebf", "#cdc9de", "#e3dff2"]
    RAMP = [hex_rgba(c) for c in RAMP_HEX]
    WATER_SET = {"#39536b", "#3c726f", "#4a7387", "#7d8ebf"}
    IDX_MAP = {c: i for i, c in enumerate(RAMP_HEX)}

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        im = orig.copy()
        px = im.load()

        # (A) Outward-propagating elliptical ripples around splash center (15.5, 12.5)
        for y in range(10, 19):
            for x in range(6, 26):
                # Skip falling stream core (15..16, 10..12) handled below
                if 15 <= x <= 16 and 10 <= y <= 12:
                    continue
                hx = rgb_hex(opx[x, y])
                if opx[x, y][3] == 255 and hx in WATER_SET:
                    idx0 = IDX_MAP[hx]
                    dist = math.hypot((x - 15.5) / 1.0, (y - 12.5) / 0.65)
                    phi = dist / 4.5
                    delta = periodic_wave_delta(phi, t)
                    step = int(round(1.3 * delta))
                    px[x, y] = RAMP[clamp_int(idx0 + step, 0, 4)]

        # (B) Falling water stream from bamboo mouth (x=15..16, y=10..12) + splash foam collar
        for y in (10, 11, 12):
            for x in (15, 16):
                phase = ((y - 10) + (x - 15) - f) % 3
                if phase == 0:
                    px[x, y] = RAMP[5]  # #e3dff2 crisp foam
                elif phase == 1:
                    px[x, y] = RAMP[4]  # #cdc9de
                else:
                    px[x, y] = RAMP[3]  # #7d8ebf

        # Alternating splash droplets right beside the stream impact at y=11..12
        if f % 4 == 1:
            px[14, 11] = RAMP[5]
            px[17, 12] = RAMP[4]
        elif f % 4 == 3:
            px[17, 11] = RAMP[5]
            px[14, 12] = RAMP[4]

        frames.append(im)
    return frames


# ---------------------------------------------------------------------------
# Dispatcher & Strip Builder
# ---------------------------------------------------------------------------
DISPATCH = {
    "jp_city__jp-lot-fountain": anim_lot_fountain,
    "jp_city__jp-prop-chozuya": anim_chozuya,
    "jp_city__jp-prop-akiba-neon-b": anim_akiba_neon_b,
    "jp_city__jp-prop-akiba-neon-r": anim_akiba_neon_r,
    "jp_city__jp-prop-signal": anim_prop_signal,
    "jp_city__jp-prop-signal-overhead": anim_signal_overhead,
    "jp_city__jp-road-signal-car": anim_road_signal_car,
    "jp_city__jp-road-signal-ped": anim_road_signal_ped,
    "jp_city__jp-st-barber--alley": anim_barber_pole,
    "jp_city__jp-st-gacha--alley": anim_gacha_alley,
    "jp_city__jp-tram-ped-signal": anim_tram_ped_signal,
    "jp_city__jp-door-noren": anim_door_noren,
    "jp_city__jp-prop-nobori-aka": anim_nobori_aka,
    "jp_city__jp-prop-string-lanterns4": anim_string_lanterns4,
    "jp_city__jp-st-ac-stack--alley": anim_ac_stack,
    "jp_city__jp-prop-kaminarimon": anim_kaminarimon,
    "jp_city__jp-st-tap--alley": anim_tap_alley,
    "jp_city__jp-in-wh-fountain-dry": anim_fountain_dry,
    "jp_city__jp-spring-basin": anim_spring_basin,
}


def sanitize_frame(fr: Image.Image, orig: Image.Image) -> Image.Image:
    """Enforce binary alpha (0 or 255) and zero newly-introduced #000000 pixels."""
    W, H = fr.size
    px = fr.load()
    opx = orig.load()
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
    manifest_path = here / "wave1_manifest.json"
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
            sanitize_frame(frames[fi], orig)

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
