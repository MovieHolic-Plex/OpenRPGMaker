#!/usr/bin/env python3
"""
Wave 2 Ambient Pixel-Art Strip Generator for Worker W7
(Steampunk City · Wizarding World · Sky Island — 20 assets)

Rules enforced:
- Frame 0 is 100% byte-identical to origPng.
- Binary alpha only (0 or 255).
- Zero newly introduced pure black (#000000) pixels.
- Multi-tile `-1` empty cells are strictly preserved transparent.
- Sub-part physical cyclical animation (t = f / N) using original sprite palettes.
"""

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
MANIFEST_PATH = HERE / "wave2_manifest.json"


def hex_rgba(hx: str) -> tuple[int, int, int, int]:
    hx = hx.lstrip("#")
    r = int(hx[0:2], 16)
    g = int(hx[2:4], 16)
    b = int(hx[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        r, g, b = 20, 18, 31
    return (r, g, b, 255)


def rgb_hex(px_val: tuple[int, int, int, int]) -> str:
    return f"#{px_val[0]:02x}{px_val[1]:02x}{px_val[2]:02x}"


def set_px(px, W: int, H: int, x: int, y: int, col: tuple[int, int, int, int]):
    if 0 <= x < W and 0 <= y < H:
        if col[3] == 255 and col[0] == 0 and col[1] == 0 and col[2] == 0:
            col = (20, 18, 31, 255)
        px[x, y] = col


def draw_line_px(px, W: int, H: int, x0: float, y0: float, x1: float, y1: float, col: tuple[int, int, int, int]):
    steps = max(1, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
    for i in range(steps + 1):
        u = i / steps
        xi = int(round(x0 + (x1 - x0) * u))
        yi = int(round(y0 + (y1 - y0) * u))
        set_px(px, W, H, xi, yi, col)


# ---------------------------------------------------------------------------
# [00] wizarding_world__wz-v2-in-chalkboard-orrery (48x48, 12f)
# ---------------------------------------------------------------------------
def anim_wz_chalkboard_orrery(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_white = hex_rgba("#fcfaf4")
    c_chalk = hex_rgba("#faf3dc")
    c_ice = hex_rgba("#c4e0e4")
    c_cyan_lt = hex_rgba("#86b8c8")
    c_cyan = hex_rgba("#5490a8")
    c_teal_lt = hex_rgba("#a4dcc0")
    c_teal = hex_rgba("#6cbca0")
    c_gold_hi = hex_rgba("#f8eca0")
    c_gold = hex_rgba("#ecd060")
    c_brass = hex_rgba("#d4ac38")
    c_brass_dk = hex_rgba("#aa8024")
    c_copper = hex_rgba("#d07a2c")
    c_copper_dk = hex_rgba("#a85420")
    c_board = hex_rgba("#201e30")
    c_board_lt = hex_rgba("#2f2e42")

    # Chalkboard rune circle center: (18.0, 19.5)
    cb_cx, cb_cy = 18.0, 19.5
    rune_ring_cols = {"#5490a8", "#86b8c8", "#c4e0e4", "#f2e8c4", "#e4d6a8"}

    # Orrery center: sun at (39.5, 22.5), tilted brass orbital ellipse
    or_cx, or_cy = 39.5, 22.0

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        ang = 2.0 * math.pi * f / N

        # 1. Chalkboard outer rune ring traveling arcane pulse (x=8..28, y=11..28)
        for y in range(11, 29):
            for x in range(8, 29):
                hx = rgb_hex(opx[x, y])
                if hx in rune_ring_cols:
                    r = math.hypot(x - cb_cx, y - cb_cy)
                    if 5.5 <= r <= 9.2:
                        pa = math.atan2(y - cb_cy, x - cb_cx)
                        # Two opposite luminous pulses orbiting clockwise
                        w = math.cos(2.0 * (pa - ang))
                        w0 = math.cos(2.0 * pa)
                        delta = w - w0
                        if delta > 0.75:
                            px[x, y] = c_white
                        elif delta > 0.25:
                            px[x, y] = c_ice
                        elif delta < -0.65 and hx in ("#c4e0e4", "#86b8c8"):
                            px[x, y] = c_cyan

        # 2. Chalkboard central star core rotation/pulse (x=16..20, y=17..22)
        # Clear inner core around (18, 19.5) and draw rotating 4-ray starlight
        core_pts = [(17, 18), (18, 18), (19, 18), (16, 19), (17, 19), (18, 19), (19, 19),
                    (17, 20), (18, 20), (19, 20), (20, 20), (18, 21)]
        for (cxp, cyp) in core_pts:
            if rgb_hex(opx[cxp, cyp]) in ("#fcfaf4", "#f8eca0", "#ecd060", "#201e30", "#2a2c4a"):
                px[cxp, cyp] = c_board
        px[18, 19] = c_white
        px[18, 20] = c_white if f % 2 == 0 else c_gold_hi
        # Rotating rays every frame
        for k in range(4):
            ra = ang + k * (math.pi / 2.0) + math.pi / 4.0
            rx = int(round(18.0 + 1.6 * math.cos(ra)))
            ry = int(round(19.5 + 1.6 * math.sin(ra)))
            set_px(px, W, H, rx, ry, c_gold_hi if k % 2 == 0 else c_gold)

        # Twinkle chalk planets/stars at top-right (26..27, 11..12) and bottom-left (8..11, 26..28)
        if f in (2, 3, 4):
            px[26, 11] = c_white
            px[27, 12] = c_teal_lt
            px[9, 27] = c_ice
        elif f in (8, 9, 10):
            px[28, 10] = c_white
            px[8, 12] = c_white
            px[11, 28] = c_white

        # 3. Brass Orrery: orbit the teal planet around the tilted equatorial ring!
        # Restore original teal planet spot (34..35, 21..22) to brass ring & background
        px[34, 21] = c_brass_dk
        px[35, 21] = (0, 0, 0, 0)
        px[34, 22] = c_brass_dk
        px[35, 22] = (0, 0, 0, 0)

        # Tilted ellipse starting at left (-pi) at f=0 -> (34.5, 21.5)
        orb_t = math.pi + ang
        # Tilted ring axes: rx=5.2, ry=2.2, tilt=-18 deg
        tilt = math.radians(-18.0)
        ex = 5.2 * math.cos(orb_t)
        ey = 2.2 * math.sin(orb_t)
        pl_x = int(round(or_cx + ex * math.cos(tilt) - ey * math.sin(tilt)))
        pl_y = int(round(or_cy + ex * math.sin(tilt) + ey * math.cos(tilt)))
        in_front = math.sin(orb_t) >= -0.15  # front half of orbit passes in front of sun

        # Pulsing central brass sun (x=38..41, y=21..24)
        if f in (3, 4, 9, 10):
            px[39, 22] = c_white
            px[40, 22] = c_gold_hi
        elif f in (6, 7):
            px[39, 21] = c_white

        # Draw orbiting teal planet (2x2 crisp bead)
        for dy_p in (0, 1):
            for dx_p in (0, 1):
                txp, typ = pl_x + dx_p, pl_y + dy_p
                if 32 <= txp <= 46 and 15 <= typ <= 28:
                    # If behind sun, don't overwrite sun core (38..41, 21..24)
                    if not in_front and (38 <= txp <= 41 and 21 <= typ <= 24):
                        continue
                    col_p = c_teal_lt if (dx_p == 0 and dy_p == 0) else c_teal
                    set_px(px, W, H, txp, typ, col_p)

        # Secondary tiny golden moonlet on perpendicular meridian ring
        m_t = -math.pi / 2.0 + ang
        mx = int(round(or_cx + 2.4 * math.cos(m_t)))
        my = int(round(21.5 + 5.6 * math.sin(m_t)))
        if not (38 <= mx <= 41 and 21 <= my <= 24):
            set_px(px, W, H, mx, my, c_white if f % 2 == 0 else c_gold_hi)

        # Traveling specular glint along outer brass armillary ring + top finial (42, 13..14)
        for y in range(15, 30):
            for x in range(32, 47):
                hx = rgb_hex(opx[x, y])
                if hx in ("#f8eca0", "#d4ac38", "#aa8024", "#a85420"):
                    ra = math.atan2(y - 21.5, x - 39.5)
                    if math.cos(ra - ang) > 0.86 and hx != "#a85420":
                        px[x, y] = c_white if hx == "#f8eca0" else c_gold_hi
        if f in (1, 2, 7, 8):
            px[42, 13] = c_white
            px[42, 14] = c_gold_hi

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [01] wizarding_world__wz-v2-in-wizard-chess (32x32, 8f)
# ---------------------------------------------------------------------------
def anim_wz_wizard_chess(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_white = hex_rgba("#fcfaf4")
    c_ivory = hex_rgba("#f2e8c4")
    c_marble_sh = hex_rgba("#a4acbe")
    c_sq_dark = hex_rgba("#3b4263")
    c_sq_navy = hex_rgba("#2a2c4a")
    c_gold_hi = hex_rgba("#f8eca0")
    c_gold = hex_rgba("#ecd060")
    c_brass = hex_rgba("#d4ac38")
    c_red_hi = hex_rgba("#ee9a6a")
    c_red_lt = hex_rgba("#d86a44")
    c_red = hex_rgba("#b84434")
    c_red_dk = hex_rgba("#8e2a30")
    c_shadow = hex_rgba("#2c1024")

    # Extract White striker piece at x=18..19, y=10..13 and Red target pawn at x=18, y=7..9
    # White striker moves forward (up: dy=-1, -2), clashes with arcane spark, returns smoothly
    w_dy = [0, -1, -2, -2, -1, 0, 0, 0]
    # Left red pawn (x=11, y=7..9) advances 1px on f=5..6 and resets
    lp_dy = [0, 0, 0, 0, 0, 1, 1, 0]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # 1. Animate White Knight/Bishop at x=18..19, y=10..13 advancing to challenge Red Pawn
        dy = w_dy[f]
        if dy != 0:
            # Restore board squares at x=18..19, y=10..13
            for y in range(10, 14):
                for x in (18, 19):
                    px[x, y] = c_sq_dark if ((x // 2 + y // 2) % 2 == 0) else c_ivory
            # Redraw shifted white piece
            for y in range(10, 14):
                for x in (18, 19):
                    ny = y + dy
                    val = opx[x, y]
                    set_px(px, W, H, x, ny, val)

        # Magical clash sparks & Red Pawn recoil at (18, 7..9) on f=2, 3, 4
        if f in (2, 3):
            # Red pawn recoils 1px up (to y=6..8)
            px[18, 6] = c_red_hi
            px[18, 7] = c_red
            px[18, 8] = c_shadow
            # Arcane golden clash sparks at (17..19, 8..9)
            px[17, 8] = c_white if f == 3 else c_gold_hi
            px[19, 8] = c_gold
            if f == 3:
                px[18, 9] = c_white
                px[16, 7] = c_gold_hi
                px[20, 9] = c_gold_hi
        elif f == 4:
            px[17, 9] = c_gold

        # 2. Left Red Pawn (x=11, y=7..9) counter-step on f=5, 6, 7
        ldy = lp_dy[f]
        if ldy > 0:
            px[11, 7] = c_sq_dark
            px[11, 8] = c_red_hi if f == 6 else c_red_lt
            px[11, 9] = c_red if f == 6 else c_red_dk
            px[11, 10] = c_shadow
            if f == 6:
                px[11, 11] = c_gold_hi
                px[10, 10] = c_gold
        elif f == 7:
            # Subtle magic aura as it settles back
            px[11, 7] = c_red_hi

        # 3. Red King/Queen Crown command gleam (x=12..15, y=2..4)
        if f in (1, 2):
            px[14, 2] = c_white
            px[14, 3] = c_gold_hi
            px[15, 3] = c_white
        elif f == 5:
            px[12, 3] = c_gold_hi
            px[14, 2] = c_gold
            px[15, 3] = c_gold_hi
        elif f == 6:
            px[13, 3] = c_white
            px[14, 2] = c_white

        # 4. Front drawer golden emblem glint (x=14..17, y=19..21)
        if f in (3, 4):
            px[15, 20] = c_white
            px[16, 20] = c_gold_hi

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [02] wizarding_world__wz-v4-in-portrait-cluster (48x32, 8f)
# ---------------------------------------------------------------------------
def anim_wz_portrait_cluster(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_dark = hex_rgba("#140c14")
    c_bg_wiz = hex_rgba("#1a1226")
    c_skin = hex_rgba("#f6ead8")
    c_skin_sh = hex_rgba("#d6c4b4")
    c_beard = hex_rgba("#dde2e8")
    c_beard_sh = hex_rgba("#a4acbe")
    c_gold_hi = hex_rgba("#f8eca0")
    c_gold = hex_rgba("#d4ac38")
    c_wand = hex_rgba("#b88c5c")
    c_star = hex_rgba("#faf3dc")
    c_sky_dk = hex_rgba("#181c4c")
    c_sky_mid = hex_rgba("#262e6c")
    c_lake = hex_rgba("#5490a8")
    c_lake_dk = hex_rgba("#1e2440")

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # 1. Left Wizard Portrait (x=5..16, y=5..26):
        # Eye gaze shift + blink + wand raise & golden tip sparkle!
        # Orig eyes: (9, 12)=#140c14, (10, 12)=#f6ead8, (11, 12)=#140c14, (12, 12)=#d6c4b4
        if f in (1, 2, 3):
            # Glance right toward the other portraits!
            px[9, 12] = c_skin
            px[10, 12] = c_dark
            px[11, 12] = c_skin
            px[12, 12] = c_dark
        elif f == 4:
            # Blink
            px[9, 12] = c_skin_sh
            px[11, 12] = c_skin_sh
        elif f in (6, 7):
            # Subtle eyebrow/hat tilt gleam
            px[10, 9] = c_gold_hi
            px[11, 9] = c_gold_hi

        # Wand at x=14, y=17..22: raise wand 1px on f=2..5 + emit arcane starlight!
        if f in (2, 3, 4, 5):
            px[14, 16] = c_star if f in (3, 4) else c_gold_hi
            px[14, 17] = c_wand
            if f == 3:
                px[13, 15] = c_gold_hi
                px[15, 16] = c_gold
            elif f == 4:
                px[14, 15] = c_star
                px[13, 16] = c_gold
                px[15, 15] = c_gold_hi
            # Slight beard movement as he chuckles/speaks on f=3,4
            if f in (3, 4):
                px[10, 15] = c_skin_sh
                px[10, 16] = c_beard
                px[11, 17] = c_beard

        # 2. Top-Right Night Landscape Portrait (x=25..42, y=4..11):
        # Twinkling night stars + moonlit lake reflection shimmer (x=35..41, y=10)
        if f % 2 == 1:
            px[27, 4] = c_SkyStar = c_star
        else:
            px[27, 4] = c_sky_dk
            px[35, 4] = c_gold_hi

        if f in (2, 3, 6, 7):
            px[41, 6] = c_gold_hi
        if f in (4, 5):
            # Castle window flicker at (29, 5) and (33, 6)
            px[29, 5] = c_gold
            px[33, 6] = c_star

        # Moon reflection drifting on lake row y=10, x=36..41
        for lx in range(36, 42):
            wave = math.sin(2.0 * math.pi * f / N + (lx - 37) * 1.1)
            if 37 <= lx <= 40:
                px[lx, 10] = c_beard if wave > 0.55 else (c_lake if wave > -0.45 else c_lake_dk)
            elif lx == 36 and wave > 0.4:
                px[lx, 10] = c_lake
            elif lx == 41 and wave < -0.4:
                px[lx, 10] = c_lake

        # 3. Bottom-Right Scholar Portrait (x=27..40, y=18..28):
        # Glance toward left wizard + page turn in open yellow book (x=31..35, y=26..27)
        # Orig face y=21: (32,21)=#f6ead8, (33,21)=#3d1f30, (34,21)=#f6ead8, (35,21)=#d6c4b4
        if f in (2, 3, 4):
            # Look left toward the tall wizard
            px[32, 21] = hex_rgba("#3d1f30")
            px[33, 21] = c_skin
        # Page flutter at y=25..27, x=31..35
        if f in (1, 5):
            px[33, 25] = c_gold_hi
            px[34, 26] = c_star
        elif f in (2, 6):
            px[32, 25] = c_star
            px[33, 26] = c_gold_hi
        elif f in (3, 7):
            px[31, 26] = c_gold_hi
            px[34, 26] = hex_rgba("#e8c890")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [03] sky_island__si-windsock (16x32, 8f)
# ---------------------------------------------------------------------------
def anim_si_windsock(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_red_lt = hex_rgba("#b8463d")
    c_red_mid = hex_rgba("#962c33")
    c_red_dk = hex_rgba("#6e1f2c")
    c_crm_lt = hex_rgba("#f3ead5")
    c_crm_mid = hex_rgba("#e2d6bd")
    c_crm_dk = hex_rgba("#8d7a6f")
    c_sign_hi = hex_rgba("#d6d4de")
    c_sign_mid = hex_rgba("#8e93a0")

    # Windsock columns x=9..15, base vertical span at f=0:
    # x=9,10: red (y=8..15, h=8)
    # x=11,12: cream (y=9..14, h=6)
    # x=13,14: red (y=9..14 / 10..13, h=5 / 4)
    # x=15: cream (y=10..13, h=4)
    col_specs = [
        (9, 8.0, 8, True),
        (10, 8.0, 8, True),
        (11, 9.0, 6, False),
        (12, 9.0, 6, False),
        (13, 9.2, 5, True),
        (14, 9.8, 4, True),
        (15, 10.2, 4, False),
    ]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        t = 2.0 * math.pi * f / N

        # Clear windsock cloth area x=9..15, y=6..18
        for y in range(6, 19):
            for x in range(9, 16):
                # Keep top sign corner at (12, 6)
                if y == 6 and x <= 12:
                    continue
                px[x, y] = (0, 0, 0, 0)

        for (x, base_top, h_col, is_red) in col_specs:
            dist = x - 9  # 0 at pole mount, 6 at tail tip
            amp = 0.28 * dist  # 0 px at x=9 up to ~1.7 px at x=15
            phase = t - dist * 0.72
            phase0 = -dist * 0.72
            # Smooth traveling wave anchored near orig at f=0
            dy_f = amp * math.sin(phase) - (amp * 0.35) * math.sin(phase0) * (1.0 - math.sin(math.pi * f / N))
            y_top = int(round(base_top + dy_f))
            # Cloth slope determines windward highlight
            slope = math.cos(phase)

            for k in range(h_col):
                yy = y_top + k
                if yy <= 6 and x <= 12:
                    continue
                frac = k / max(1, h_col - 1)
                if is_red:
                    if frac < 0.32 or (frac < 0.5 and slope > 0.35):
                        col = c_red_lt
                    elif frac < 0.82:
                        col = c_red_mid
                    else:
                        col = c_red_dk
                else:
                    if frac < 0.34 or (frac < 0.55 and slope > 0.35):
                        col = c_crm_lt
                    elif frac < 0.82:
                        col = c_crm_mid
                    else:
                        col = c_crm_dk
                set_px(px, W, H, x, yy, col)

        # Subtle metallic glint across top weather vane plate (x=3..11, y=1..4)
        gx = 3 + f
        if 3 <= gx <= 11:
            px[gx, 1] = c_sign_hi
            if gx > 3:
                px[gx - 1, 2] = c_sign_hi

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [04] steampunk_city__sp-v2-in-gear-lathe-machine (48x32, 8f)
# ---------------------------------------------------------------------------
def anim_sp_gear_lathe(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_gold_hi = hex_rgba("#f8eca0")
    c_gold = hex_rgba("#ecd060")
    c_brass = hex_rgba("#d4ac38")
    c_brass_dk = hex_rgba("#aa8024")
    c_bronze = hex_rgba("#7a5420")
    c_hub = hex_rgba("#30303f")
    c_outline = hex_rgba("#1c1a2c")
    c_belt_hi = hex_rgba("#cdd2d0")
    c_belt_lt = hex_rgba("#a8aeb0")
    c_belt_mid = hex_rgba("#848a92")
    c_belt_dk = hex_rgba("#565464")
    c_red_lt = hex_rgba("#d86a44")
    c_red_dk = hex_rgba("#8e2a30")
    c_green_lt = hex_rgba("#7ea67e")
    c_green_mid = hex_rgba("#588868")
    c_green_dk = hex_rgba("#3d6a5a")
    c_green_sh = hex_rgba("#2a4e48")
    c_green_dp = hex_rgba("#1c3638")

    # Build clean background behind the left brass gear (center (8, 10), x=4..12, y=6..14)
    bg = orig.copy()
    bpx = bg.load()
    for y in range(6, 15):
        for x in range(4, 13):
            if y == 14:
                bpx[x, y] = c_outline if x >= 4 else (0, 0, 0, 0)
            elif y == 13:
                bpx[x, y] = c_outline if x in (4, 5, 6) else (c_green_dp if x >= 7 else (0, 0, 0, 0))
            elif x < 6:
                bpx[x, y] = (0, 0, 0, 0)
            elif x == 6:
                bpx[x, y] = c_outline
            else:
                # Inside green headstock housing x=7..12, y=6..12
                if y == 6:
                    bpx[x, y] = c_green_lt
                elif y in (7, 8):
                    bpx[x, y] = c_green_mid
                elif y == 9:
                    bpx[x, y] = c_outline
                elif y == 10:
                    bpx[x, y] = c_green_dk
                else:
                    bpx[x, y] = c_green_sh

    frames = [orig.copy()]
    for f in range(1, N):
        fr = bg.copy()
        px = fr.load()

        # 1. Rotate left 4-tooth brass gear around (8.0, 10.0): 90 deg per 4 frames (2 teeth in 8f)
        cx, cy = 8.0, 10.0
        theta = (math.pi / 2.0) * (f / 4.0)
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                r = math.hypot(dx, dy)
                if r > 4.35:
                    continue
                ang = math.atan2(dy, dx) - theta
                # 4-tooth gear profile: radius oscillates between 2.9 (valley) and 4.35 (tooth tip)
                r_max = 3.45 + 0.90 * math.cos(4.0 * ang)
                if r <= r_max:
                    gx, gy = int(cx + dx), int(cy + dy)
                    if dx == 0 and dy == 0:
                        px[gx, gy] = c_hub
                    else:
                        # Top-left directional brass lighting
                        lit = -dx * 0.7 - dy * 0.7
                        if lit >= 1.6:
                            col = c_gold_hi if r > 2.4 else c_gold
                        elif lit >= 0.2:
                            col = c_gold if (dx + dy) % 2 == 0 else c_brass
                        elif lit >= -1.3:
                            col = c_brass if r < 2.2 else c_brass_dk
                        else:
                            col = c_bronze
                        set_px(px, W, H, gx, gy, col)

        # 2. Vertical drive belt scrolling (x=17..19, y=8..13)
        for y in range(8, 14):
            ph = (y - f) % 3
            c_b = c_belt_lt if ph == 0 else (c_belt_mid if ph == 1 else c_belt_dk)
            px[17, y] = c_belt_lt if ph == 1 else c_belt_mid
            px[18, y] = c_b
            px[19, y] = c_belt_dk if ph == 2 else c_belt_mid

        # 3. Spinning brass cylinder on lathe chuck (x=20..31, y=9..12) + tool bit cutting sparks!
        for x in range(20, 32):
            # Rapid helical turning sheen moving horizontally with f
            sp = (x + f * 2) % 6
            px[x, 9] = c_gold_hi if sp != 0 else c_gold
            px[x, 10] = c_gold_hi if sp == 2 else (c_brass if sp == 5 else c_gold)
            px[x, 11] = c_gold if sp in (1, 2) else c_brass
            if x in (20, 21, 22, 30, 31):
                px[x, 12] = c_brass if sp < 3 else c_brass_dk

        # Cutting sparks flying off tool post at (25..27, 12) into y=7..8
        if f % 2 == 1:
            sx = 25 + (f % 3)
            set_px(px, W, H, sx, 8, c_gold_hi)
            set_px(px, W, H, sx + 1, 7, c_red_lt)
        else:
            sx = 27 - (f // 2) % 3
            set_px(px, W, H, sx, 8, c_gold)
            if f in (2, 6):
                set_px(px, W, H, sx - 1, 7, c_gold_hi)

        # Carriage center brass dial/gear rotation (x=24..28, y=15..18)
        if f % 2 == 1:
            px[25, 15] = c_brass
            px[27, 15] = c_outline
            px[26, 16] = c_gold_hi
        else:
            px[25, 16] = c_gold_hi
            px[27, 16] = c_brass_dk

        # 4. Right Red Handwheel (center (42, 10), x=40..44, y=8..12) rotating 4-spoke!
        # Restore housing behind wheel x=40..44, y=8..12
        px[40, 8], px[41, 8], px[42, 8], px[43, 8], px[44, 8] = c_red_lt, c_red_lt, c_red_lt, (0, 0, 0, 0), (0, 0, 0, 0)
        for wy in range(9, 12):
            px[40, wy] = c_red_lt
            for wx in range(41, 45):
                px[wx, wy] = c_outline if (wx == 41 and wy in (9, 11)) else (0, 0, 0, 0)
        px[41, 12], px[42, 12], px[43, 12], px[44, 12] = c_red_dk, c_red_dk, c_red_dk, (0, 0, 0, 0)

        # Rim ring around (42, 10)
        rim_pts = [(41, 8), (42, 8), (43, 8), (44, 9), (44, 10), (44, 11),
                   (43, 12), (42, 12), (41, 12), (40, 11), (40, 10), (40, 9)]
        for rxp, ryp in rim_pts:
            px[rxp, ryp] = c_red_lt if (rxp + ryp) <= 52 else c_red_dk
        px[42, 10] = c_gold_hi if f % 2 == 0 else c_gold
        if f % 2 == 1:
            # Cardinal `+` spokes
            px[42, 9] = c_red_dk
            px[42, 11] = c_red_dk
            px[41, 10] = c_red_lt
            px[43, 10] = c_red_dk
        else:
            # Diagonal `x` spokes
            px[41, 9] = c_red_lt
            px[43, 9] = c_red_dk
            px[41, 11] = c_red_dk
            px[43, 11] = c_red_dk

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [05] wizarding_world__wz-clock-gear-l (64x64, 8f)
# ---------------------------------------------------------------------------
def anim_wz_clock_gear_l(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_out = hex_rgba("#30252a")
    c_sh = hex_rgba("#473a2c")
    c_dk = hex_rgba("#75603b")
    c_mid = hex_rgba("#af8a4d")
    c_lt = hex_rgba("#e4c980")
    c_hi = hex_rgba("#ffe0a0")

    # Exact center of outer gear ring & hub boss
    cx, cy = 31.5, 32.0
    hcx, hcy = 31.2, 32.8

    # Spokes in orig sit inside the recessed dish (5.6 < r_hub <= 17.8) at ~ -86, 184, 92, 4 deg.
    base_spoke_ang = math.radians(-86.0)

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # 1. Rotate outer 16-tooth ring (r >= 21.6) by 1 tooth pitch (22.5 deg * f / N)
        # via direct inverse-sampling from orig so 3D tooth facets & outlines match Frame 0!
        tooth_theta = math.radians(22.5 * f / N)
        cos_t = math.cos(-tooth_theta)
        sin_t = math.sin(-tooth_theta)

        for y in range(0, H):
            for x in range(0, W):
                dx = x - cx
                dy = y - cy
                r = math.hypot(dx, dy)
                if r >= 21.6:
                    sx = int(round(cx + dx * cos_t - dy * sin_t))
                    sy = int(round(cy + dx * sin_t + dy * cos_t))
                    if 0 <= sx < W and 0 <= sy < H:
                        px[x, y] = opx[sx, sy]
                    else:
                        px[x, y] = (0, 0, 0, 0)

        # 2. Rotate the 4 inner spokes inside the recessed web dish (5.5 <= r_h <= 17.6)
        # by 90 deg * (f / N) so spokes land cleanly on the next spoke at f=N!
        spoke_theta = (math.pi / 2.0) * (f / N)
        for y in range(13, 52):
            for x in range(12, 51):
                dx = x - hcx
                dy = y - hcy
                rh = math.hypot(dx, dy)
                if 5.5 <= rh <= 17.6:
                    # Preserve inner top-left rim shadow (#30252a / #473a2c) near outer boundary of dish
                    orig_hx = rgb_hex(opx[x, y])
                    if rh > 16.2 and orig_hx in ("#30252a", "#473a2c"):
                        continue
                    # Default recessed web plate color
                    col = c_dk
                    for k in range(4):
                        sa = base_spoke_ang + spoke_theta + k * (math.pi / 2.0)
                        ux, uy = math.cos(sa), math.sin(sa)
                        proj = dx * ux + dy * uy
                        perp = -dx * uy + dy * ux
                        # Upper/left-facing spokes catch light (wider bright #e4c980 face), lower/right are #af8a4d
                        spoke_lit = (-ux * 0.7 - uy * 0.7)
                        half_w = 1.85 if spoke_lit > 0.0 else 1.25
                        if proj > 0 and abs(perp) <= half_w:
                            if spoke_lit > 0.15:
                                col = c_lt if perp <= 0.65 else c_mid
                            else:
                                col = c_mid
                            break
                    px[x, y] = col

        # 3. Subtle rotating specular sheen on central brass boss around solid #30252a axle pin
        glint_ang = -math.pi * 0.75 + 2.0 * math.pi * (f / N)
        gx = int(round(hcx + 3.2 * math.cos(glint_ang)))
        gy = int(round(hcy + 3.2 * math.sin(glint_ang)))
        if rgb_hex(opx[gx, gy]) in ("#e4c980", "#af8a4d"):
            px[gx, gy] = c_hi

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [06] wizarding_world__wz-v2-in-mirror-erised (32x48, 8f)
# ---------------------------------------------------------------------------
def anim_wz_mirror_erised(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_white = hex_rgba("#fcfaf4")
    c_pale = hex_rgba("#eef2f2")
    c_mist = hex_rgba("#dde2e8")
    c_silver = hex_rgba("#c4cad6")
    c_ice = hex_rgba("#c4e0e4")
    c_sky = hex_rgba("#86b8c8")
    c_cerul = hex_rgba("#5490a8")
    c_deep = hex_rgba("#224868")
    c_gem_lt = hex_rgba("#a4dcc0")
    c_gem = hex_rgba("#6cbca0")
    c_gold_hi = hex_rgba("#faf3dc")
    c_gold_lt = hex_rgba("#f8eca0")
    c_gold = hex_rgba("#ecd060")

    glass_set = {
        "#224868", "#5490a8", "#86b8c8", "#c4cad6",
        "#c4e0e4", "#dde2e8", "#eef2f2", "#fcfaf4", "#a4dcc0",
    }
    ramp = [c_deep, c_cerul, c_sky, c_ice, c_mist, c_pale, c_white]
    idx_map = {
        "#224868": 0, "#5490a8": 1, "#86b8c8": 2, "#c4cad6": 3,
        "#c4e0e4": 3, "#a4dcc0": 4, "#dde2e8": 4, "#eef2f2": 5, "#fcfaf4": 6,
    }

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        ang = 2.0 * math.pi * f / N

        # 1. Diagonal enchanted mirror shimmer & ghostly wish-aura inside glass (x=10..21, y=12..39)
        for y in range(12, 40):
            for x in range(10, 22):
                hx = rgb_hex(opx[x, y])
                if hx not in glass_set:
                    continue
                # Diagonal sheen coordinate (parallel to orig's x + y bands)
                diag = (x + y) * 0.52
                w_now = math.sin(diag - ang)
                w_0 = math.sin(diag)
                delta = w_now - w_0

                # Subtle heart-desire silhouette pulse in center of glass (x=14..18, y=22..32)
                heart_d = math.hypot((x - 16.0) * 1.2, (y - 26.5) * 0.65)
                aura = math.sin(math.pi * f / N) * max(0.0, 1.0 - heart_d / 4.2)

                bi = idx_map[hx]
                shift = 0
                if delta > 0.65:
                    shift = 2 if delta > 1.25 else 1
                elif delta < -0.65:
                    shift = -2 if delta < -1.25 else -1

                if aura > 0.45 and f in (3, 4, 5):
                    # Mint/emerald desire glimmer at heart of mirror
                    if (x + y + f) % 3 == 0:
                        px[x, y] = c_gem_lt
                        continue
                    shift = max(shift, 1)

                ni = max(0, min(6, bi + shift))
                px[x, y] = ramp[ni]

        # 2. Top gable emerald gem pulse (x=14..17, y=7..8)
        if f in (2, 3, 4):
            px[15, 7] = c_white if f == 3 else c_gem_lt
            px[15, 8] = c_gem_lt
            px[16, 8] = c_gem_lt if f == 3 else c_gem
        elif f in (6, 7):
            px[16, 7] = c_gem_lt

        # 3. Traveling golden sheen up & down the ornate gothic pillars (y=1..40)
        gy = 3 + ((f * 5) % 36)
        for dy_g in (-1, 0, 1):
            yy = gy + dy_g
            if 4 <= yy <= 39:
                for gx in (5, 6, 25, 26):
                    if rgb_hex(opx[gx, yy]) in ("#ecd060", "#d4ac38", "#f8eca0"):
                        px[gx, yy] = c_gold_hi if dy_g == 0 else c_gold_lt

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [07] steampunk_city__sp-v2-prop-gantry-steam-crane (80x80, 8f)
#      neg cells: (0,0) -> x=0..15,y=0..15 ; (2,4) -> x=32..47,y=64..79
# ---------------------------------------------------------------------------
def anim_sp_gantry_crane(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_st_w = hex_rgba("#eef2f2")
    c_st_lt = hex_rgba("#dde2e8")
    c_st_mid = hex_rgba("#cdd2d0")
    c_st_dk = hex_rgba("#abb1bf")
    c_out = hex_rgba("#14121f")
    c_cab1 = hex_rgba("#646874")
    c_cab2 = hex_rgba("#484a58")
    c_steel_hi = hex_rgba("#cfd4e0")
    c_steel_lt = hex_rgba("#a8aeb0")
    c_steel_mid = hex_rgba("#848a92")
    c_steel_dk = hex_rgba("#626e80")
    c_fire_w = hex_rgba("#f4f0e8")
    c_fire_lt = hex_rgba("#ffb999")
    c_fire_mid = hex_rgba("#f4a281")

    # Capture hook block + iron hook sprite (x=65..76, y=47..63)
    hook_pixels = {}
    for y in range(47, 64):
        for x in range(65, 77):
            if opx[x, y][3] > 0:
                hook_pixels[(x, y)] = opx[x, y]

    # Smooth hoist cycle over 8 frames (up 3px and back down smoothly)
    hoist_dy = [0, -1, -2, -3, -3, -2, -1, 0]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        dy = hoist_dy[f]

        # 1. Smokestack steam plume (stack lip at x=20..24, y=5; stay strictly in x>=18, y>=1)
        for y in range(1, 6):
            for x in range(23, 35):
                if y == 5 and x <= 24:
                    continue
                px[x, y] = (0, 0, 0, 0)

        # Two overlapping billowing steam puffs drifting up-right from (22, 5)
        for k in range(3):
            age = (f + k * 2.6) % N
            prog = age / N  # 0..1
            sx = int(round(22.5 + prog * 11.0))
            sy = int(round(4.6 - prog * 3.2 - 0.5 * math.sin(prog * math.pi)))
            col_main = c_st_w if prog < 0.35 else (c_st_lt if prog < 0.7 else c_st_mid)
            col_sub = c_st_lt if prog < 0.5 else c_st_dk
            for dx_s, dy_s, cs in ((0, 0, col_main), (1, 0, col_main), (2, 0, col_sub),
                                   (0, -1, col_sub), (1, -1, col_main)):
                tx, ty = sx + dx_s, sy + dy_s
                if tx >= 18 and 1 <= ty <= 5 and not (ty == 5 and 20 <= tx <= 24):
                    set_px(px, W, H, tx, ty, cs)

        # 2. Boiler firebox window pulse (x=21..23, y=23..25)
        if f in (2, 3, 4):
            px[21, 24] = c_fire_lt
            px[22, 24] = c_fire_w
            px[23, 25] = c_fire_mid
        elif f in (6, 7):
            px[21, 23] = c_fire_mid
            px[23, 24] = c_fire_lt

        # 3. Boom tip pulley wheel rotation (center (72, 7), x=70..74, y=5..9)
        pulley_ring = [(71, 5), (72, 5), (73, 5), (74, 6), (74, 7), (74, 8),
                       (73, 9), (72, 9), (71, 9), (70, 8), (70, 7), (70, 6)]
        for idx_p, (px_i, py_i) in enumerate(pulley_ring):
            if opx[px_i, py_i][3] > 0:
                ph = (idx_p - f * 2) % 4
                px[px_i, py_i] = c_steel_hi if ph == 0 else (c_steel_lt if ph == 1 else c_steel_dk)

        # 4. Twin hoist cables (x=70 and x=73, y=11..46+dy) + hoisting hook block!
        for (hx_p, hy_p) in hook_pixels:
            px[hx_p, hy_p] = (0, 0, 0, 0)
        # Clear lower cable rows exposed by upward hoist
        for y in range(42, 48):
            px[70, y] = (0, 0, 0, 0)
            px[73, y] = (0, 0, 0, 0)

        # Redraw scrolling twin steel cables down to (46 + dy)
        cable_end = 46 + dy
        for y in range(11, cable_end + 1):
            ch_l = (y - dy) % 2
            ch_r = (y + dy) % 2
            px[70, y] = c_cab1 if ch_l == 0 else c_out
            px[73, y] = c_out if ch_r == 0 else c_cab2

        # Paste hook block & hook shifted by dy
        for (hx_p, hy_p), val in hook_pixels.items():
            set_px(px, W, H, hx_p, hy_p + dy, val)

        # 5. Under-gantry large cogwheel tooth glint (x=21..46, y=43..55 — well above y=64 neg cell)
        for y in range(48, 56):
            for x in range(22, 46):
                hx = rgb_hex(opx[x, y])
                if hx in ("#626e80", "#abb1bf"):
                    ang_g = math.atan2(y - 45.0, x - 34.0)
                    w_g = math.cos(6.0 * ang_g - 2.0 * math.pi * f / N)
                    if w_g > 0.65:
                        px[x, y] = c_steel_lt if hx == "#abb1bf" else c_steel_mid

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [08] sky_island__si-airship (128x96, 8f)
#      neg cells: (0,0), (0,1), (0,2), (0,5) -> x=0..15 for y=0..47 and y=80..95
# ---------------------------------------------------------------------------
def anim_si_airship(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_prop_hi = hex_rgba("#fffaee")
    c_prop_lt = hex_rgba("#f3ead5")
    c_prop_mid = hex_rgba("#e2d6bd")
    c_prop_sh = hex_rgba("#cbbba3")
    c_prop_dk = hex_rgba("#ad9a88")
    c_hub_lt = hex_rgba("#e8c95c")
    c_hub = hex_rgba("#cba23d")
    c_hub_dk = hex_rgba("#a87c2a")
    c_rope = hex_rgba("#522f26")
    c_port_hi = hex_rgba("#fffaee")
    c_port_lt = hex_rgba("#7ddbe3")
    c_port_dk = hex_rgba("#2b88ab")
    c_fin_lt = hex_rgba("#d86b52")
    c_fin_mid = hex_rgba("#b8463d")
    c_fin_dk = hex_rgba("#962c33")
    c_fin_out = hex_rgba("#6e1f2c")

    # Extract gasbag + tail fin pixels (y=5..35, x=18..126 — strictly x>=16!)
    bag_pixels = {}
    for y in range(5, 36):
        for x in range(18, 127):
            if opx[x, y][3] > 0:
                bag_pixels[(x, y)] = opx[x, y]

    # Gentle 1px buoyancy lift on gasbag while moored hull remains steady:
    bag_dy = [0, 0, -1, -1, -1, 0, 0, 0]
    # Propeller half-span (2 full blade flips over 8 frames -> crisp high-speed spin!)
    prop_spans = [10, 6, 2, 6, 10, 6, 2, 6]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()

        # 1. Buoyant gasbag lift (1px) + taut suspension rigging
        bdy = bag_dy[f]
        if bdy != 0:
            for (bx, by) in bag_pixels:
                px[bx, by] = (0, 0, 0, 0)
            for (bx, by), val in bag_pixels.items():
                set_px(px, W, H, bx, by + bdy, val)
            # Extend top of the 4 suspension ropes by 1px so no gap opens under balloon
            for rx in (34, 52, 80, 98):
                for ry in range(34, 38):
                    if opx[rx, ry][3] > 0 and rgb_hex(opx[rx, ry]) == "#522f26":
                        set_px(px, W, H, rx, ry - 1, c_rope)
                        break

        # 2. Subtle wind flutter on red tail rudder trailing edge (x=122..126, y=8..28+bdy)
        if f in (2, 3, 6, 7):
            flap_in = 1 if f in (2, 3) else 0
            for y in range(10 + bdy, 28 + bdy):
                for x in range(122, 127):
                    if px[x, y][3] > 0:
                        if flap_in and x >= 125:
                            px[x, y] = (0, 0, 0, 0)
                        elif not flap_in and x == 124:
                            px[x, y] = c_fin_lt if y < 18 + bdy else c_fin_mid

        # 3. Spinning stern vertical propeller (x=121..126, y=64..83, hub center y=73.5)
        for y in range(64, 84):
            for x in range(121, 127):
                px[x, y] = (0, 0, 0, 0)

        span = prop_spans[f]
        flip = (f >= 4)
        y_top = 74 - span
        y_bot = 73 + span
        for y in range(y_top, y_bot + 1):
            dist = min(y - y_top, y_bot - y)
            if abs(y - 73.5) <= 2.2:
                # Brass spinner hub
                px[121, y] = c_prop_lt
                px[122, y] = c_prop_lt
                px[123, y] = c_hub_lt if f % 2 == 1 else c_hub
                px[124, y] = c_hub if f % 2 == 1 else c_hub_dk
                px[125, y] = c_prop_sh
                if span >= 6:
                    px[126, y] = c_prop_sh
            else:
                # Foreshortened spinning blade
                c_lead = c_prop_hi if (y < 74) != flip else c_prop_lt
                c_trail = c_prop_sh if (y < 74) != flip else c_prop_dk
                if dist == 0:
                    px[123, y] = c_lead
                    px[124, y] = c_trail
                elif dist == 1 and span >= 6:
                    px[122, y] = c_lead
                    px[123, y] = c_prop_lt
                    px[124, y] = c_trail
                    px[125, y] = c_trail
                else:
                    px[122, y] = c_lead
                    px[123, y] = c_prop_lt if span > 2 else c_prop_hi
                    px[124, y] = c_prop_mid if span == 2 else c_trail
                    px[125, y] = c_trail

        # Subtle rotational motion-arc wisps when blade is edge-on (span == 2)
        if span == 2:
            for wy in (66, 68, 79, 81):
                px[123, wy] = c_prop_mid
                px[124, wy] = c_prop_sh

        # 4. Helm golden compass crystal pulse (x=104..106, y=50..53) + 3 hull porthole glints
        if f in (1, 2, 5, 6):
            px[105, 51] = c_prop_hi
            px[104, 51] = c_hub_lt
        porthole_xs = [43, 63, 83]
        active_port = porthole_xs[f % 3]
        px[active_port, 75] = c_port_hi
        px[active_port + 1, 76] = c_port_hi

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [09] steampunk_city__sp-airship-docked (128x80, 8f)
#      neg cells: (0,3),(1,3),(6,3),(7,3),(0,4),(1,4),(6,4),(7,4)
#      -> x=0..31 and x=96..127 for y=48..79 MUST stay transparent!
# ---------------------------------------------------------------------------
def anim_sp_airship_docked(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_gold_hi = hex_rgba("#fdeca6")
    c_gold_lt = hex_rgba("#e8d393")
    c_amber = hex_rgba("#eeae31")
    c_brass = hex_rgba("#d0a75c")
    c_brass_mid = hex_rgba("#b1792b")
    c_brass_dk = hex_rgba("#874d0f")
    c_red_lt = hex_rgba("#bb7967")
    c_red_mid = hex_rgba("#b24037")
    c_red_dk = hex_rgba("#830d0d")
    c_red_sh = hex_rgba("#4e1606")
    c_cable = hex_rgba("#2a3440")
    c_dark = hex_rgba("#19222e")

    # Gasbag + tail assembly occupies y=3..44 (strictly above y=48 neg cells!)
    bag_pixels = {}
    for y in range(3, 45):
        for x in range(0, W):
            if opx[x, y][3] > 0:
                bag_pixels[(x, y)] = opx[x, y]

    bag_dy = [0, 0, -1, -1, -1, 0, 0, 0]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        bdy = bag_dy[f]

        # 1. Buoyant gasbag envelope 1px gentle float + taut mooring cables (y=44..47)
        if bdy != 0:
            for (bx, by) in bag_pixels:
                px[bx, by] = (0, 0, 0, 0)
            for (bx, by), val in bag_pixels.items():
                set_px(px, W, H, bx, by + bdy, val)
            # Keep the 5 suspension cables connected at y=44
            for cx_cab in (49, 59, 69, 79, 89):
                px[cx_cab, 44] = c_cable

        # 2. Articulated red tail rudder flap (x=121..127, y=4+bdy..43+bdy)
        # Rudder pivots around brass hinge at x=120: foreshortens 1px & shifts lighting!
        rud_phase = f % 4  # 0: neutral, 1: port(bright), 2: foreshortened, 3: starboard(shaded)
        if rud_phase in (1, 2, 3):
            for y in range(4 + bdy, 44 + bdy):
                for x in range(121, 128):
                    val = px[x, y]
                    if val[3] == 0:
                        continue
                    hx = rgb_hex(val)
                    if rud_phase == 2 and x == 127:
                        # Foreshorten outer column by 1px and move border to x=126
                        if px[126, y][3] > 0:
                            px[126, y] = c_brass_dk
                        px[127, y] = (0, 0, 0, 0)
                    elif rud_phase == 1:
                        # Sunlit deflection
                        if hx == "#830d0d":
                            px[x, y] = c_red_mid
                        elif hx == "#4e1606":
                            px[x, y] = c_red_dk
                    elif rud_phase == 3:
                        # Shaded deflection
                        if hx == "#830d0d" and x >= 122:
                            px[x, y] = c_red_sh

        # 3. Traveling sunlight sheen across brass envelope ribs (x=18..104, y=4+bdy..42+bdy)
        sheen_x = 18 + int((f / N) * 86)
        for y in range(5 + bdy, 40 + bdy):
            for x in range(max(16, sheen_x - 6), min(106, sheen_x + 7)):
                hx = rgb_hex(px[x, y]) if px[x, y][3] > 0 else ""
                if hx in ("#d0a75c", "#b1792b") and y < 26 + bdy:
                    px[x, y] = c_gold_lt if hx == "#d0a75c" else c_brass

        # 4. Gondola rear circular brass auxiliary turbine/vent (center (89.5, 60.5), x=87..92, y=58..63)
        # Strictly inside gondola x=34..93!
        vent_ring = [(89, 59), (90, 59), (91, 60), (91, 61), (90, 62), (89, 62), (88, 61), (88, 60)]
        for vi, (vx, vy) in enumerate(vent_ring):
            ph = (vi - f) % 4
            px[vx, vy] = c_gold_lt if ph == 0 else (c_brass if ph == 1 else c_brass_mid)

        # 5. Warm lantern glow ripple in the 4 lit gondola windows (y=59..62)
        lit_wins = [(45, 0), (53, 2), (61, 4), (77, 6)]
        for wx0, w_off in lit_wins:
            ph = (f + w_off) % N
            if ph in (1, 2):
                px[wx0 + 1, 59] = c_gold_hi
                px[wx0 + 2, 60] = c_gold_hi
                px[wx0 + 3, 61] = c_amber
            elif ph in (5, 6):
                px[wx0 + 1, 59] = c_amber
                px[wx0 + 2, 59] = c_amber

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [10] steampunk_city__sp-clock-tower (64x176, 8f)
# ---------------------------------------------------------------------------
def anim_sp_clock_tower(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_hand = hex_rgba("#1e150a")
    c_tick = hex_rgba("#19222e")
    c_dial = hex_rgba("#b0a59e")
    c_dial_sh = hex_rgba("#8e847d")
    c_hub_hi = hex_rgba("#e8d393")
    c_hub_lt = hex_rgba("#d0a75c")
    c_hub_mid = hex_rgba("#b1792b")
    c_hub_dk = hex_rgba("#874d0f")
    c_lantern_hi = hex_rgba("#fdeca6")
    c_lantern_mid = hex_rgba("#eeae31")

    # Build clean clock dial background (erase f=0 minute & hour hands #1e150a)
    bg = orig.copy()
    bpx = bg.load()
    for y in range(48, 62):
        for x in range(23, 41):
            if rgb_hex(opx[x, y]) == "#1e150a":
                # Restore inner dial circle ring (#8e847d) vs dial plate (#b0a59e)
                r = math.hypot(x - 31.5, y - 55.0)
                bpx[x, y] = c_dial_sh if 6.4 <= r <= 7.6 else c_dial

    # Center of clock hands: (31.5, 55.0)
    # Orig minute hand points to ~ -28 deg (x=39, y=51); hour hand points to ~ -152 deg (x=26, y=52)
    min_a0 = math.atan2(51.0 - 55.0, 39.0 - 31.5)
    hr_a0 = math.atan2(52.0 - 55.0, 26.0 - 31.5)

    frames = [orig.copy()]
    for f in range(1, N):
        fr = bg.copy()
        px = fr.load()

        # 1. Rotate minute hand 360 deg clockwise over 8 frames; keep hour hand steady
        ma = min_a0 + 2.0 * math.pi * (f / N)
        mx1 = 31.5 + 8.3 * math.cos(ma)
        my1 = 55.0 + 8.3 * math.sin(ma)
        hx1 = 31.5 + 6.0 * math.cos(hr_a0)
        hy1 = 55.0 + 6.0 * math.sin(hr_a0)

        draw_line_px(px, W, H, 31.5, 55.0, hx1, hy1, c_hand)
        draw_line_px(px, W, H, 31.5, 55.0, mx1, my1, c_hand)

        # Restore central brass cap (x=30..33, y=54..56) cleanly on top
        for y in (54, 55, 56):
            for x in (30, 31, 32, 33):
                if rgb_hex(opx[x, y]) in ("#e8d393", "#d0a75c", "#b1792b", "#874d0f"):
                    px[x, y] = opx[x, y]
        if f % 2 == 1:
            px[30, 54] = c_hub_hi
            px[31, 54] = c_hub_hi

        # 2. Upper-left peeking brass escapement gear (x=17..25, y=41..48) tooth tick
        if f % 2 == 1:
            for y in range(41, 49):
                for x in range(17, 26):
                    hx = rgb_hex(opx[x, y])
                    if hx == "#b1792b" and (x + y) % 2 == 0:
                        px[x, y] = c_hub_lt
                    elif hx == "#d0a75c":
                        px[x, y] = c_hub_mid

        # 3. Traveling brass bezel sheen around clock rim (r ~ 10.5..12.8)
        for y in range(42, 69):
            for x in range(18, 46):
                r = math.hypot(x - 31.5, y - 55.5)
                if 10.2 <= r <= 13.0:
                    hx = rgb_hex(opx[x, y])
                    if hx in ("#d0a75c", "#b1792b"):
                        ba = math.atan2(y - 55.5, x - 31.5)
                        if math.cos(ba - ma) > 0.85:
                            px[x, y] = c_hub_hi if hx == "#d0a75c" else c_hub_lt

        # 4. Twin entrance brass lanterns warm gaslight flicker (x=10..12 & x=51..53, y=150..152)
        # Plus brass keystone gear glint above door (x=28..35, y=138..142)
        l_bright = f in (1, 2, 5)
        r_bright = f in (3, 4, 7)
        px[11, 150] = c_lantern_hi if l_bright else c_lantern_mid
        px[10, 151] = c_lantern_hi if l_bright else c_lantern_mid
        px[12, 151] = c_lantern_hi if not l_bright else c_lantern_mid
        px[52, 150] = c_lantern_hi if r_bright else c_lantern_mid
        px[51, 151] = c_lantern_hi if not r_bright else c_lantern_mid
        px[53, 151] = c_lantern_hi if r_bright else c_lantern_mid

        if f in (2, 3, 6):
            px[30, 139] = c_hub_hi
            px[32, 140] = c_hub_lt

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [11] steampunk_city__sp-ogv2-steam-vent-manhole (32x32, 12f)
# ---------------------------------------------------------------------------
def anim_sp_steam_vent_manhole(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_st1 = hex_rgba("#fcfaf4")
    c_st2 = hex_rgba("#f2eeea")
    c_st3 = hex_rgba("#e4e0e2")
    c_st4 = hex_rgba("#dde2e8")
    c_st5 = hex_rgba("#c4cad6")
    c_st6 = hex_rgba("#a4acbe")

    c_stone_hi = hex_rgba("#dcd4c4")
    c_stone = hex_rgba("#aa9a94")
    c_brass_hi = hex_rgba("#f8eca0")
    c_brass = hex_rgba("#d4ac38")
    c_grate = hex_rgba("#414257")
    c_hole = hex_rgba("#14121f")
    c_ember_lt = hex_rgba("#d07a2c")
    c_ember_mid = hex_rgba("#a85420")
    c_ember_dk = hex_rgba("#7a3440")

    steam_hexes = {"#fcfaf4", "#f2eeea", "#e4e0e2", "#dde2e8", "#c4cad6", "#a4acbe"}

    # Reconstruct clean manhole plate under f=0 steam pixels
    bg = orig.copy()
    bpx = bg.load()
    for y in range(0, 20):
        for x in range(6, 26):
            if rgb_hex(opx[x, y]) in steam_hexes:
                if y <= 9:
                    bpx[x, y] = (0, 0, 0, 0)
                elif y == 10:
                    bpx[x, y] = c_stone_hi if x <= 22 else (0, 0, 0, 0)
                elif y == 11:
                    bpx[x, y] = c_stone if x <= 23 else (0, 0, 0, 0)
                elif y == 12:
                    bpx[x, y] = c_brass_hi if 11 <= x <= 21 else c_stone
                elif y in (13, 14):
                    bpx[x, y] = c_brass if 10 <= x <= 22 else c_stone
                else:
                    # Inside dark grate x=10..21, y=15..19
                    bpx[x, y] = c_hole if (x in (11, 12, 18, 19)) else c_grate

    frames = [orig.copy()]
    for f in range(1, N):
        fr = bg.copy()
        px = fr.load()
        t = 2.0 * math.pi * f / N

        # 1. Main central steam plume rising from grate (y=18 up to y=1)
        for y in range(1, 19):
            prog = (18 - y) / 17.0  # 0 at base (y=18), 1 at top (y=1)
            # Base centerline matches orig's S-curve from (15.5, 17) -> (18.0, 9) -> (15.5, 2)
            base_cx = 15.2 + 2.4 * math.sin(prog * math.pi * 1.15)
            # Cyclic traveling wave shifted upward with f, zeroed at f=0 via phase diff
            wave = math.sin(prog * 7.5 - t) - math.sin(prog * 7.5)
            cx = base_cx + wave * (0.45 + 0.75 * prog)
            half_w = 2.1 - 0.7 * prog + 0.45 * math.sin(prog * 9.0 - t)

            # Puff density gap near top so steam breaks into rising wisps
            dens = math.sin(prog * 6.0 - t)
            if y <= 4 and dens < -0.25:
                continue

            x_lo = int(round(cx - half_w))
            x_hi = int(round(cx + half_w))
            for x in range(x_lo, x_hi + 1):
                if x < 9 or x > 25:
                    continue
                rel = (x - cx) / max(0.8, half_w)
                if rel < -0.35:
                    col = c_st1
                elif rel < 0.2:
                    col = c_st2 if (y + f) % 2 == 0 else c_st3
                elif rel < 0.65:
                    col = c_st5
                else:
                    col = c_st6
                set_px(px, W, H, x, y, col)

        # 2. Left brass relief-valve pipe jet (nozzle at (9, 9), rising y=3..8, x=6..11)
        for k in range(2):
            age = (f + k * 6) % N
            if age <= 9:
                p = age / 9.0
                jx = int(round(9.2 - p * 2.0 + 0.4 * math.sin(p * 5.0)))
                jy = int(round(7.5 - p * 4.8))
                set_px(px, W, H, jx, jy, c_st1 if p < 0.5 else c_st2)
                set_px(px, W, H, jx + 1, jy, c_st5 if p < 0.6 else c_st6)
                if p < 0.65:
                    set_px(px, W, H, jx, jy - 1, c_st2)

        # 3. Sub-grate hot boiler valve glow pulse ((18, 16) and (12, 21))
        glow_ph = math.sin(t)
        if glow_ph > 0.35:
            px[18, 16] = c_ember_lt
            px[12, 21] = c_ember_lt
        elif glow_ph > -0.35:
            px[18, 16] = c_ember_mid
            px[12, 21] = c_ember_mid
        else:
            px[18, 16] = c_ember_dk
            px[12, 21] = c_ember_dk

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [12] steampunk_city__sp-v2-prop-steam-vent-grate (32x32, 12f)
# ---------------------------------------------------------------------------
def anim_sp_steam_vent_grate(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_out = hex_rgba("#5c6480")
    c_st1 = hex_rgba("#fcfaf4")
    c_st2 = hex_rgba("#eef2f2")
    c_st3 = hex_rgba("#dde2e8")
    c_st4 = hex_rgba("#a4acbe")
    c_heat_hi = hex_rgba("#fcfaf4")
    c_heat = hex_rgba("#f77638")
    c_bar = hex_rgba("#898f9c")
    c_slot = hex_rgba("#14121f")
    c_rim_dk = hex_rgba("#2b203f")
    c_plate = hex_rgba("#c4b8ac")
    c_plate_sh = hex_rgba("#aa9a94")
    c_grate_top = hex_rgba("#16191f")

    cloud_hexes = {"#5c6480", "#fcfaf4", "#eef2f2", "#dde2e8", "#a4acbe"}

    # Build clean floor grate background without the steam cloud (y=0..21)
    bg = orig.copy()
    bpx = bg.load()
    for y in range(0, 22):
        for x in range(0, W):
            if rgb_hex(opx[x, y]) in cloud_hexes:
                if y <= 16:
                    bpx[x, y] = (0, 0, 0, 0)
                elif y == 17:
                    bpx[x, y] = c_rim_dk if 3 <= x <= 28 else (0, 0, 0, 0)
                elif y == 18:
                    bpx[x, y] = c_plate if x < 18 else c_plate_sh
                elif y == 19:
                    bpx[x, y] = c_grate_top
                elif y in (20, 21):
                    # Vertical grate bars at x in (7,9,10,12,13,15,16,18,19,21,22,24)
                    bpx[x, y] = c_slot if x in (8, 11, 14, 17, 20, 23) else c_bar

    # Extract orig cloud interior mask (excluding #5c6480 outline) per row y=2..20
    orig_spans = {}
    for y in range(2, 21):
        xs = [x for x in range(W) if rgb_hex(opx[x, y]) in ("#fcfaf4", "#eef2f2", "#dde2e8", "#a4acbe")]
        if xs:
            orig_spans[y] = (min(xs), max(xs))

    frames = [orig.copy()]
    for f in range(1, N):
        fr = bg.copy()
        px = fr.load()
        t = 2.0 * math.pi * f / N

        # 1. Undulate & advect the billowing outlined steam cloud upward
        cloud_interior = set()
        # Top puff rises 1px on mid-surge frames
        if f in (3, 4, 5, 6):
            for x in range(14, 20):
                cloud_interior.add((x, 2))

        for y, (x0, x1) in orig_spans.items():
            w_l = math.sin(t - y * 0.48) - math.sin(-y * 0.48)
            w_r = math.sin(t - y * 0.48 + 1.7) - math.sin(-y * 0.48 + 1.7)
            scale = 0.85 if y < 17 else 0.45
            nx0 = max(6, int(round(x0 + w_l * scale)))
            nx1 = min(25, int(round(x1 + w_r * scale)))
            for x in range(nx0, nx1 + 1):
                cloud_interior.add((x, y))

        # Draw 1px #5c6480 outline around cloud_interior (down to y=21)
        for (cx, cy) in cloud_interior:
            for ox, oy in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                if (ox, oy) not in cloud_interior and 1 <= oy <= 21 and 4 <= ox <= 27:
                    px[ox, oy] = c_out

        # Shade cloud interior with upward-advecting billowing lobes
        for (cx, cy) in cloud_interior:
            # Find row bounds
            rxs = [x for x in range(4, 28) if (x, cy) in cloud_interior]
            rx0, rx1 = min(rxs), max(rxs)
            u = (cx - rx0) / max(1.0, rx1 - rx0)  # 0 left (sunlit) -> 1 right (shaded)
            lobe_wave = 0.16 * math.sin(cy * 0.85 + f * (2.0 * math.pi / N) * 2.0)
            shade = u + lobe_wave
            if shade < 0.28:
                px[cx, cy] = c_st1
            elif shade < 0.56:
                px[cx, cy] = c_st2
            elif shade < 0.80:
                px[cx, cy] = c_st3
            else:
                px[cx, cy] = c_st4

        # 2. Pulse glowing orange heating element inside grate slots (y=21..23, x=8,11,14,17,20,23)
        for idx_s, sx in enumerate((8, 11, 14, 17, 20, 23)):
            w_h = math.sin(t + idx_s * 0.7)
            if w_h > 0.55:
                px[sx, 22] = c_heat_hi
                if px[sx, 21] == c_slot:
                    px[sx, 21] = c_heat
            elif w_h < -0.55:
                px[sx, 22] = c_heat
                px[sx, 23] = c_heat

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [13] steampunk_city__sp-furnace (32x32, 12f)
# ---------------------------------------------------------------------------
def anim_sp_furnace(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_coal = hex_rgba("#111719")
    c_crust = hex_rgba("#4e1606")
    c_dkred = hex_rgba("#662c1c")
    c_midred = hex_rgba("#814534")
    c_red = hex_rgba("#b24037")
    c_salmon = hex_rgba("#bb7967")
    c_amber = hex_rgba("#eeae31")
    c_bright = hex_rgba("#fdeca6")

    # Top open fire mouth mask (where orig has #b24037 or #111719 in y=4..11)
    mouth_mask = set()
    for y in range(4, 12):
        for x in range(5, 27):
            if rgb_hex(opx[x, y]) in ("#b24037", "#111719"):
                mouth_mask.add((x, y))

    # 4 floating slag/coal chunks in mouth: orig at (15,7), (12,8), (21,8), (18,9)
    coals = [(15, 7, 0.0), (12, 8, 1.6), (21, 8, 3.1), (18, 9, 4.7)]

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        t = 2.0 * math.pi * f / N
        env = math.sin(math.pi * f / N)  # smooth 0 -> 1 -> 0 envelope for bright surges

        # 1. Churning molten fire & flame tongues in open furnace mouth (y=4..11)
        for (mx, my) in mouth_mask:
            w = (
                math.sin(mx * 0.65 + t)
                + 0.7 * math.cos(my * 0.9 - t * 2.0)
                - (math.sin(mx * 0.65) + 0.7 * math.cos(my * 0.9)) * (1.0 - env)
            )
            dist_c = math.hypot((mx - 16.0) * 0.55, (my - 7.8) * 1.1)
            heat = (1.6 - dist_c * 0.25) + w * 0.65 * (0.4 + 0.6 * env)
            if heat > 1.85 and env > 0.35:
                px[mx, my] = c_bright if heat > 2.25 else c_amber
            elif heat > 1.35:
                px[mx, my] = c_salmon
            elif heat < 0.45:
                px[mx, my] = c_midred
            else:
                px[mx, my] = c_red

        # Bobbing dark coal chunks on the molten surface
        for cx0, cy0, ph in coals:
            dx_c = int(round(0.6 * math.sin(t + ph)))
            dy_c = int(round(0.5 * math.sin(t * 2.0 + ph) * env))
            ncx, ncy = cx0 + dx_c, cy0 + dy_c
            if (ncx, ncy) in mouth_mask:
                px[ncx, ncy] = c_coal

        # Rising spark/ember above open furnace mouth (y=2..4) on active frames
        for s_id, sx0 in ((0, 13), (1, 19)):
            s_age = (f + s_id * 6) % N
            if 2 <= s_age <= 7:
                sy = 5 - (s_age - 1) // 2
                sx = sx0 + ((s_age % 2) if s_id == 0 else -(s_age % 2))
                set_px(px, W, H, sx, sy, c_bright if s_age <= 4 else c_salmon)

        # 2. Lower iron firebox grate (3 vertical slots: x=12..13, 15..16, 18..19, y=21..24)
        grate_slots = [([12, 13], 0.0), ([15, 16], 2.1), ([18, 19], 4.2)]
        for xs, ph in grate_slots:
            w_g = math.sin(t + ph)
            for x in xs:
                for y in range(21, 25):
                    h_val = (y - 20.5) * 0.5 + w_g * 0.75 * (0.35 + 0.65 * env)
                    if h_val > 1.65:
                        px[x, y] = c_bright if (y == 23 and env > 0.5) else c_amber
                    elif h_val > 1.15:
                        px[x, y] = c_salmon
                    elif h_val < 0.45:
                        px[x, y] = c_crust if y == 21 else c_dkred
                    else:
                        px[x, y] = c_red

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [14] steampunk_city__sp-great-heart (64x48, 12f)
# ---------------------------------------------------------------------------
def anim_sp_great_heart(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_fire_w = hex_rgba("#fdeca6")
    c_fire_hi = hex_rgba("#eeae31")
    c_fire_mid = hex_rgba("#ba6900")
    c_fire_dk = hex_rgba("#874d0f")
    c_fire_sh = hex_rgba("#5c2b08")

    c_br_hi = hex_rgba("#e8d393")
    c_br_lt = hex_rgba("#d0a75c")
    c_br_mid = hex_rgba("#b1792b")
    c_br_dk = hex_rgba("#874d0f")

    c_dial = hex_rgba("#b0a59e")
    c_dial_sh = hex_rgba("#414b59")
    c_pivot = hex_rgba("#1e150a")
    c_red = hex_rgba("#b24037")
    c_red_dk = hex_rgba("#830d0d")

    # Build clean background for top-right centrifugal flyball governor (x=49..62, y=1..8)
    # and right pressure dial needle (x=52..58, y=18..24)
    bg = orig.copy()
    bpx = bg.load()
    for y in range(1, 9):
        for x in range(49, 63):
            if y == 8 and 52 <= x <= 59:
                continue  # keep governor base collar
            bpx[x, y] = (0, 0, 0, 0)
    # Redraw central governor spindle x=55..56, y=1..8
    for y in range(1, 8):
        bpx[55, y] = c_br_hi if y == 1 else c_br_lt
        bpx[56, y] = c_br_lt if y == 1 else c_br_mid
    bpx[54, 7] = c_br_dk
    bpx[57, 7] = c_br_dk

    # Clear red gauge needle at (56, 20), (57, 19)
    bpx[56, 20] = c_dial
    bpx[57, 19] = c_dial

    # Heartbeat double-pulse curve ("lub-dub") over 12 frames (0 at f=0)
    heartbeat = [0.0, 0.85, 1.0, 0.45, 0.95, 0.70, 0.30, 0.15, -0.25, -0.35, -0.15, 0.25]
    fire_ramp = [c_fire_sh, c_fire_dk, c_fire_mid, c_fire_hi, c_fire_w]
    fire_idx = {"#5c2b08": 0, "#874d0f": 1, "#ba6900": 2, "#eeae31": 3, "#fdeca6": 4}

    frames = [orig.copy()]
    for f in range(1, N):
        fr = bg.copy()
        px = fr.load()
        hb = heartbeat[f]

        # 1. Centrifugal flyball governor spinning (2 half-rotations over 12 frames = 180 deg per 6f!)
        gov_ang = math.pi * (f / 6.0)
        cos_g = math.cos(gov_ang)
        sin_g = math.sin(gov_ang)
        # Flyballs lift slightly (y=4.5 -> 3.8) when heartbeat pressure surges!
        lift = 0.5 * max(0.0, hb)
        ball_r = 5.4 + 0.5 * max(0.0, hb)

        balls = [
            (55.5 - ball_r * cos_g, 5.2 - lift, sin_g),
            (55.5 + ball_r * cos_g, 5.2 - lift, -sin_g),
        ]
        # Sort back-to-front by z (sin_g) so spindle occludes rear ball and front ball occludes spindle
        for bx_f, by_f, bz in sorted(balls, key=lambda item: item[2]):
            if bz >= 0:
                # Ensure spindle is drawn before front ball
                for sy in range(1, 8):
                    px[55, sy] = c_br_hi if sy == 1 else c_br_lt
                    px[56, sy] = c_br_lt if sy == 1 else c_br_mid
            # Draw linkage arm from crown (55.5, 2.0) to ball and collar (55.5, 7.0)
            draw_line_px(px, W, H, 55.5, 2.0, bx_f, by_f, c_br_dk)
            draw_line_px(px, W, H, 55.5, 7.0, bx_f, by_f + 1.0, c_br_dk)
            # Draw 3x3 brass flyball
            bxi, byi = int(round(bx_f)), int(round(by_f))
            for dy_b in (-1, 0, 1):
                for dx_b in (-1, 0, 1):
                    if abs(dx_b) + abs(dy_b) == 2 and dy_b == -1 and dx_b == 1:
                        continue
                    col_b = (
                        c_br_hi if (dx_b <= 0 and dy_b <= 0)
                        else (c_br_lt if dx_b + dy_b <= 0 else (c_br_mid if dx_b + dy_b == 1 else c_br_dk))
                    )
                    set_px(px, W, H, bxi + dx_b, byi + dy_b, col_b)
            if bz < 0:
                # Redraw spindle in front of rear ball
                for sy in range(1, 8):
                    px[55, sy] = c_br_hi if sy == 1 else c_br_lt
                    px[56, sy] = c_br_lt if sy == 1 else c_br_mid

        # 2. Central boiler heart firebox pulse (x=25..34, y=25..33)
        for y in range(25, 34):
            for x in range(25, 35):
                hx = rgb_hex(opx[x, y])
                if hx in fire_idx:
                    bi = fire_idx[hx]
                    flick = 0.35 * math.sin(2.0 * math.pi * f / N * 2.0 + x * 0.8 + y * 0.5)
                    delta = hb * 1.4 + flick
                    step = 1 if delta > 0.45 else (-1 if delta < -0.35 else 0)
                    if hb > 0.85 and bi >= 2:
                        step = max(step, 1)
                    ni = max(1, min(4, bi + step))
                    px[x, y] = fire_ramp[ni]

        # 3. Arterial copper pipes pulse (left x=6..12, y=15..17 & right x=44..50, y=15..17)
        if hb > 0.4:
            pulse_x = 44 + (f % 6)
            if 44 <= pulse_x <= 50:
                px[pulse_x, 15] = c_br_lt
                px[pulse_x, 16] = c_br_mid
            lp_x = 12 - (f % 6)
            if 7 <= lp_x <= 12:
                px[lp_x, 15] = c_br_lt
        # Small boiler dial on left body (x=17..19, y=18..20)
        if f in (1, 2, 4, 5):
            px[19, 18] = c_pivot
            px[18, 19] = c_dial
            px[19, 19] = c_pivot

        # 4. Right pressure gauge needle (center (55, 21)) deflecting with heartbeat
        n_ang = math.radians(-45.0 + hb * 42.0)
        nx1 = int(round(55.0 + 2.6 * math.cos(n_ang)))
        ny1 = int(round(21.0 + 2.6 * math.sin(n_ang)))
        nxm = int(round(55.0 + 1.4 * math.cos(n_ang)))
        nym = int(round(21.0 + 1.4 * math.sin(n_ang)))
        px[nxm, nym] = c_red
        px[nx1, ny1] = c_red
        px[55, 21] = c_pivot

        # 5. Lower-right red valve wheel slight turn glint & left exhaust stack steam puff (x=2..5, y=7..11)
        if f % 2 == 1:
            px[53, 29] = c_red_dk
            px[57, 29] = c_red
            px[55, 28] = c_red
        if 2 <= f <= 7:
            sy = 11 - (f - 1) // 2
            sx = 3 + (f % 2)
            set_px(px, W, H, sx, sy, c_dial if f <= 4 else hex_rgba("#7f8a99"))
            if f in (3, 4, 5):
                set_px(px, W, H, sx - 1, sy - 1, c_dial)

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [15] steampunk_city__sp-ogv2-brass-boiler-engine (48x48, 12f)
# ---------------------------------------------------------------------------
def anim_sp_brass_boiler_engine(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_white = hex_rgba("#fcfaf4")
    c_steam = hex_rgba("#c4cad6")
    c_steam_dk = hex_rgba("#a8aeb0")
    c_gold_hi = hex_rgba("#f8eca0")
    c_gold = hex_rgba("#ecd060")
    c_brass = hex_rgba("#d4ac38")
    c_cop_lt = hex_rgba("#f6cc7c")
    c_cop = hex_rgba("#e8a448")
    c_red = hex_rgba("#b84434")
    c_red_dk = hex_rgba("#8e2a30")
    c_out = hex_rgba("#14121f")
    c_spoke = hex_rgba("#484a58")
    c_spoke_lt = hex_rgba("#646874")
    c_fire_dk = hex_rgba("#201e30")

    # Right spoked wheel center: (37.0, 27.0), inner spoke zone r in [3.2 .. 7.6]
    wcx, wcy = 37.0, 27.0
    spoke_zone = set()
    for y in range(19, 36):
        for x in range(30, 45):
            r = math.hypot(x - wcx, y - wcy)
            if 3.1 <= r <= 7.6:
                # Keep foreground lower-left engine block x=30..32, y>=29 and yellow oil rod x=33, y=28..33
                if x <= 32 and y >= 29:
                    continue
                if x == 33 and 28 <= y <= 33:
                    continue
                spoke_zone.add((x, y))

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        t = 2.0 * math.pi * f / N

        # 1. Rotate 8-spoke flywheel (45 deg per 6 frames = 90 deg over 12f!)
        for (sx, sy) in spoke_zone:
            px[sx, sy] = (0, 0, 0, 0)

        phi = (math.pi / 4.0) * (f / 6.0)
        for k in range(8):
            ang = -math.pi / 2.0 + phi + k * (math.pi / 4.0)
            for s in range(6, 17):
                r = s * 0.46
                xi = int(round(wcx + r * math.cos(ang)))
                yi = int(round(wcy + r * math.sin(ang)))
                if (xi, yi) in spoke_zone:
                    px[xi, yi] = c_spoke_lt if math.sin(ang + math.cos(ang)) < 0 else c_spoke

        # Rotate outer gear rim sheen & teeth (r in 7.7 .. 9.6)
        for y in range(17, 37):
            for x in range(29, 46):
                if x <= 32 and y >= 29:
                    continue
                r = math.hypot(x - wcx, y - wcy)
                if 7.7 <= r <= 9.6 and opx[x, y][3] > 0:
                    hx = rgb_hex(opx[x, y])
                    if hx in ("#a8aeb0", "#646874", "#484a58"):
                        ra = math.atan2(y - wcy, x - wcx)
                        gl = math.cos(4.0 * ra - 2.0 * t)
                        px[x, y] = c_steam_dk if gl > 0.45 else (c_spoke_lt if gl > -0.3 else c_spoke)

        # Hub brass glint (x=36..38, y=26..28)
        px[36 + (f % 2), 26 + ((f // 2) % 2)] = c_white if f % 3 == 0 else c_gold_hi

        # 2. Twin pressure gauge needles (left dial center (11,21), right dial center (19,21))
        # Clear orig red needles at (12,20) and (19,19)
        px[12, 20] = c_white
        px[19, 19] = c_white
        l_tips = [(12, 20), (13, 20), (13, 21), (13, 20), (12, 20), (11, 19),
                  (10, 20), (11, 19), (12, 19), (12, 20), (13, 20), (12, 20)]
        r_tips = [(19, 19), (20, 19), (20, 20), (21, 20), (20, 20), (20, 19),
                  (19, 19), (18, 20), (18, 19), (19, 19), (20, 19), (20, 20)]
        lx, ly = l_tips[f]
        rx, ry = r_tips[f]
        px[lx, ly] = c_red
        px[rx, ry] = c_red

        # 3. Boiler firebox slots (x=13, 15..17, 19, y=31..33) roaring flames
        fire_cols = [c_fire_dk, c_red_dk, c_red, c_cop, c_cop_lt, c_gold_hi, c_white]
        for slot_i, xs in enumerate(([13], [15, 16, 17], [19])):
            w_f = math.sin(t * 2.0 + slot_i * 1.9)
            for x in xs:
                for y in (31, 32, 33):
                    base_h = (y - 30.2) * 1.9 + (0.6 if x == 16 else 0.0)
                    idx = max(0, min(6, int(round(base_h + w_f * 1.4))))
                    px[x, y] = fire_cols[idx]

        # 4. Top safety-valve steam plume (x=13..24, y=1..5) & right whistle steam (x=42..46, y=10..14)
        for y in range(1, 6):
            for x in range(13, 25):
                if y == 5 and x >= 22:
                    continue  # red valve wheel starts at x=23, y=5
                px[x, y] = (0, 0, 0, 0)
        for y in range(10, 15):
            for x in range(41, 47):
                px[x, y] = (0, 0, 0, 0)

        # Top valve rising/drifting puffs from (15..16, 5) toward right
        for k in range(3):
            age = (f + k * 4) % N
            prog = age / N
            sx = int(round(14.5 + prog * 8.5))
            sy = int(round(4.5 - prog * 3.3))
            c1 = c_white if prog < 0.6 else c_steam
            c2 = c_steam
            for dx_s, dy_s, cs in ((0, 0, c1), (1, 0, c1), (2, 0, c2), (1, -1, c2)):
                tx, ty = sx + dx_s, sy + dy_s
                if 12 <= tx <= 24 and 1 <= ty <= 5 and not (ty == 5 and tx >= 22):
                    set_px(px, W, H, tx, ty, cs)

        # Right whistle rhythmic vertical puffs from (42..43, 14)
        for k in range(2):
            age = (f + k * 6) % N
            if age <= 9:
                prog = age / 9.0
                wx = int(round(42.5 + prog * 2.2))
                wy = int(round(14.0 - prog * 4.0))
                set_px(px, W, H, wx, wy, c_white if prog < 0.55 else c_steam)
                set_px(px, W, H, wx + 1, wy, c_steam)
                if prog < 0.6:
                    set_px(px, W, H, wx, wy - 1, c_white)

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [16] steampunk_city__sp-ogv2-steam-carriage-r (80x48, 12f)
#      neg cell: (4,0) -> x=64..79, y=0..15 MUST stay transparent!
# ---------------------------------------------------------------------------
def anim_sp_steam_carriage(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_white = hex_rgba("#fcfaf4")
    c_st1 = hex_rgba("#f2eeea")
    c_st2 = hex_rgba("#e4e0e2")
    c_st3 = hex_rgba("#c4cad6")
    c_st4 = hex_rgba("#a4acbe")
    c_gold_hi = hex_rgba("#f8eca0")
    c_gold = hex_rgba("#ecd060")
    c_brass = hex_rgba("#d4ac38")
    c_cop_hi = hex_rgba("#f6cc7c")
    c_cop = hex_rgba("#e8a448")
    c_org = hex_rgba("#d86a44")
    c_red = hex_rgba("#b84434")
    c_dark = hex_rgba("#201e30")

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        t = 2.0 * math.pi * f / N

        # 1. Rear brass smokestack steam puffs trailing upper-left (stack cap x=8..16, y=4)
        # Clear orig steam at x=1..11, y=0..4 (leaving stack cap x>=8, y=4 intact)
        for y in range(0, 5):
            for x in range(0, 12):
                if y == 4 and x >= 8:
                    continue
                px[x, y] = (0, 0, 0, 0)

        for k in range(3):
            age = (f + k * 4) % N
            prog = age / N
            sx = int(round(8.5 - prog * 7.2))
            sy = int(round(3.6 - prog * 2.8))
            c_m = c_st1 if prog < 0.45 else (c_st2 if prog < 0.75 else c_st3)
            c_s = c_st3 if prog < 0.55 else c_st4
            for dx_s, dy_s, cs in ((0, 0, c_m), (-1, 0, c_m), (-2, 0, c_s), (-1, -1, c_s)):
                tx, ty = sx + dx_s, sy + dy_s
                if 1 <= tx <= 11 and 0 <= ty <= 4 and not (ty == 4 and tx >= 8):
                    set_px(px, W, H, tx, ty, cs)

        # 2. Brass safety whistle puff at (16..18, 12) venting into y=9..11 on f=2..6
        if 2 <= f <= 6:
            wy = 11 - (f - 2) // 2
            set_px(px, W, H, 17, wy, c_white if f <= 4 else c_st3)
            if f in (3, 4):
                set_px(px, W, H, 16, wy - 1, c_st2)

        # 3. Boiler firebox grate flames (x=9..13, y=27..30; interior x=10..12, y=28..29)
        fire_ramp = [c_dark, c_red, c_org, c_cop, c_gold, c_gold_hi, c_white]
        for x in (10, 11, 12):
            for y in (28, 29):
                wf = math.sin(t * 2.0 + x * 1.4 + y * 0.9)
                bi = 4 if (x == 10 and y == 28) else (2 if (x == 12 and y == 29) else 1)
                ni = max(0, min(6, int(round(bi + wf * 1.7))))
                px[x, y] = fire_ramp[ni]

        # Warm boiler copper sheen breathing (x=8..14, y=18..24)
        if f in (3, 4, 9, 10):
            for y in range(20, 25):
                px[11, y] = c_cop_hi
        elif f in (6, 7):
            for y in range(20, 25):
                px[10, y] = c_cop_hi

        # 4. Under-chassis horizontal brass steam cylinder piston glint (x=36..52, y=36..37)
        piston_x = 36 + int(((math.sin(t) + 1.0) * 0.5) * 14)
        px[piston_x, 36] = c_gold_hi
        if piston_x + 1 <= 51:
            px[piston_x + 1, 36] = c_gold_hi

        # 5. Canopy crimson-gold fringe gentle breeze ripple (x=21..54, y=14..15)
        for x in range(22, 54, 3):
            if rgb_hex(opx[x, 15]) in ("#aa8024", "#ecd060"):
                w_t = math.sin(t - x * 0.35)
                if w_t > 0.55:
                    px[x, 15] = c_gold_hi

        # 6. Front brass headlamp warm beam shimmer (x=72..75, y=18..28 — strictly y>=18, safe from (4,0)!)
        if f in (1, 2, 3, 7, 8, 9):
            px[72, 19] = c_white if f in (2, 8) else c_gold_hi
            px[74, 26] = c_white if f in (2, 8) else c_gold_hi
            px[74, 27] = c_white
            px[74, 28] = c_gold_hi

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [17] steampunk_city__sp-ogv2-v3-foundry-lorry-copper-r (80x32, 12f)
# ---------------------------------------------------------------------------
def anim_sp_foundry_lorry(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_st1 = hex_rgba("#fcfaf4")
    c_st2 = hex_rgba("#eef2f2")
    c_st3 = hex_rgba("#dde2e8")
    c_st4 = hex_rgba("#a4acbe")
    c_st5 = hex_rgba("#8491a6")

    c_cop_hi = hex_rgba("#ffb999")
    c_cop_lt = hex_rgba("#f4a281")
    c_cop_mid = hex_rgba("#e88c6a")
    c_cop_dk = hex_rgba("#aa533c")
    c_ind_hi = hex_rgba("#ffb999")
    c_ind = hex_rgba("#fe8e4a")
    c_lamp_w = hex_rgba("#eef2f2")
    c_lamp_cy = hex_rgba("#84eaff")
    c_lamp_md = hex_rgba("#5fdffc")
    c_tail_hi = hex_rgba("#ff8da2")
    c_tail = hex_rgba("#ef4565")

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        t = 2.0 * math.pi * f / N

        # 1. Vertical copper exhaust stack behind cab (cap at x=50..52, y=3..4)
        # Clear orig steam at x=45..52, y=0..3 (preserve dark stack cap x=50..52, y=3)
        for y in range(0, 4):
            for x in range(40, 53):
                if y == 3 and x >= 50:
                    continue
                px[x, y] = (0, 0, 0, 0)

        # Chugging pressurized steam puffs rising & trailing left from (49..50, 3)
        for k in range(3):
            age = (f + k * 4) % N
            prog = age / N
            sx = int(round(49.5 - prog * 7.5))
            sy = int(round(2.8 - prog * 2.5))
            c1 = c_st1 if prog < 0.45 else (c_st3 if prog < 0.75 else c_st4)
            c2 = c_st3 if prog < 0.55 else c_st5
            for dx_s, dy_s, cs in ((0, 0, c1), (-1, 0, c1), (-2, 0, c2), (0, -1, c2)):
                tx, ty = sx + dx_s, sy + dy_s
                if 41 <= tx <= 51 and 0 <= ty <= 3 and not (ty == 3 and tx >= 50):
                    set_px(px, W, H, tx, ty, cs)

        # 2. Under-bed copper boiler tank (x=28..39, y=23..26) furnace heat pulse
        # + tailpipe tip (x=47, y=24..25) condensate steam wisp!
        heat_w = math.sin(t * 2.0)
        for x in (28, 29, 30, 32, 33, 34, 35, 37, 38, 39):
            if heat_w > 0.4:
                px[x, 24] = c_cop_hi if x in (29, 33, 38) else c_cop_lt
                px[x, 23] = c_cop_mid
            elif heat_w < -0.4:
                px[x, 24] = c_cop_dk if x in (30, 35, 39) else c_cop_mid

        # Under-chassis tailpipe steam wisp at x=48..50, y=24..25 on f=2..5 and f=8..11
        p_age = f % 6
        if 1 <= p_age <= 4:
            wx = 47 + p_age
            if wx <= 50:
                set_px(px, W, H, wx, 24, c_st3 if p_age <= 2 else c_st5)
                if p_age == 2:
                    set_px(px, W, H, wx - 1, 25, c_st4)

        # 3. Front arc headlamp shimmer (x=74..76, y=17..19) + amber boiler indicator (74, 20)
        if f % 4 in (1, 2):
            px[75, 17] = c_lamp_w
            px[76, 18] = c_lamp_w
            px[75, 18] = c_lamp_cy
            px[74, 20] = c_ind_hi
        else:
            px[76, 17] = c_lamp_md
            px[75, 18] = c_lamp_w
            px[74, 20] = c_ind

        # 4. Rear ruby tail-lamp pulse (x=3..4, y=21..23)
        if f in (2, 3, 4, 8, 9, 10):
            px[3, 21] = c_tail_hi
            px[4, 22] = c_tail_hi
            px[3, 23] = c_tail_hi
        else:
            px[3, 22] = c_tail

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [18] wizarding_world__wz-furn-fireplace (48x48, 12f)
# ---------------------------------------------------------------------------
def anim_wz_fireplace(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_hearth_bg = hex_rgba("#171923")
    c_hearth_sh = hex_rgba("#292c38")
    c_log_dk = hex_rgba("#51372f")
    c_log_mid = hex_rgba("#78503a")
    c_log_lt = hex_rgba("#a8774a")
    c_log_hi = hex_rgba("#cca36b")
    c_andiron_hi = hex_rgba("#99a7b7")

    # Warm harmonious hearth flame ramp
    c_fl_w = hex_rgba("#fcfaf4")
    c_fl_hi = hex_rgba("#f8eca0")
    c_fl_yel = hex_rgba("#ecd060")
    c_fl_org = hex_rgba("#d07a2c")
    c_fl_red = hex_rgba("#a85420")

    # Smooth cyclic envelope: 0 at f=0, rises smoothly at f=1..6, settles back at f=7..11 -> f=0!
    # That prevents any sudden flash between f=11, f=0, and f=1 while giving rich dancing fire.
    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        env = math.sin(math.pi * f / N)  # 0.259 at f=1,11; 0.5 at f=2,10; 1.0 at f=6
        t = 2.0 * math.pi * f / N

        # 1. Dancing hearth flames rising from logs (x=19..28, base y=33..34 up to y=27)
        for x in range(19, 29):
            # Multi-tongue profile: 3 main tongues at x=20.5, 24.0, 27.0
            t1 = math.exp(-((x - 20.5 - 0.5 * math.sin(t)) ** 2) / 2.2)
            t2 = 1.25 * math.exp(-((x - 24.0 - 0.6 * math.cos(t * 2.0)) ** 2) / 3.0)
            t3 = math.exp(-((x - 27.2 + 0.5 * math.sin(t + 1.2)) ** 2) / 2.2)
            tongue = max(t1, t2, t3)
            flick = 0.85 + 0.25 * math.sin(t * 2.0 + x * 1.1)
            h_px = env * tongue * flick * 5.8  # up to ~6px tall at peak

            if h_px < 0.55:
                continue

            base_y = 33 if x in (20, 21, 22, 26, 27) else 34
            top_y = max(27, int(round(base_y - h_px)))
            for y in range(top_y, base_y + 1):
                # Only paint over dark hearth backdrop or upper log edge
                if rgb_hex(opx[x, y]) not in ("#171923", "#cca36b", "#a8774a", "#78503a"):
                    continue
                u = (base_y - y) / max(1.0, h_px)  # 0 at base (hottest), 1 at tip
                if env < 0.35:
                    # Gentle smoldering transition on f=1 and f=11!
                    px[x, y] = c_fl_org if u < 0.5 else c_log_hi
                else:
                    if u < 0.22 and env > 0.65:
                        px[x, y] = c_fl_w if x in (23, 24, 25) else c_fl_hi
                    elif u < 0.45:
                        px[x, y] = c_fl_hi if env > 0.55 else c_fl_yel
                    elif u < 0.72:
                        px[x, y] = c_fl_yel if env > 0.5 else c_fl_org
                    else:
                        px[x, y] = c_fl_org if u < 0.9 else c_fl_red

        # Rising tiny hearth spark at peak frames (f=4..8)
        if 4 <= f <= 8:
            sy = 30 - (f - 3)
            sx = 23 + ((f % 3) - 1)
            if rgb_hex(opx[sx, sy]) == "#171923":
                px[sx, sy] = c_fl_hi if f <= 6 else c_fl_org

        # 2. Warm firelight reflection on logs (y=32..36) & iron andirons ((16..17, 33), (30..31, 33))
        if env > 0.4:
            for y in range(32, 37):
                for x in range(18, 30):
                    hx = rgb_hex(opx[x, y])
                    if hx == "#cca36b" and env > 0.7:
                        px[x, y] = c_fl_yel
                    elif hx == "#a8774a" and (x + y + f) % 2 == 0:
                        px[x, y] = c_log_hi
            px[17, 33] = c_log_hi if env > 0.7 else c_andiron_hi
            px[30, 33] = c_log_hi if env > 0.7 else c_andiron_hi

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [19] wizarding_world__wz-v4-in-wall-sconce-pair (32x32, 12f)
# ---------------------------------------------------------------------------
def anim_wz_wall_sconce_pair(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    c_core = hex_rgba("#f8eca0")
    c_yel = hex_rgba("#ecd060")
    c_amb = hex_rgba("#e8a448")
    c_org = hex_rgba("#d07a2c")
    c_red = hex_rgba("#a85420")
    c_grn_hi = hex_rgba("#a0dca0")
    c_grn_mid = hex_rgba("#68bc74")
    c_teal = hex_rgba("#20706c")
    c_grn_dk = hex_rgba("#247048")
    c_rim_hi = hex_rgba("#848a92")
    c_rim_mid = hex_rgba("#646874")

    def draw_torch_flame(px, cx: float, phase: float, f: int):
        # Clear flame region above iron bracket (y=2..12, x around cx)
        x_lo = int(cx) - 4
        x_hi = int(cx) + 4
        for y in range(2, 13):
            for x in range(x_lo, x_hi + 1):
                px[x, y] = (0, 0, 0, 0)

        # Sway & stretch
        sway = 0.75 * math.sin(phase)
        stretch = 0.75 * math.sin(phase * 2.0 + 0.6)
        top_y = int(round(4.0 - stretch))  # 3..5

        for y in range(top_y, 13):
            u = (12.0 - y) / max(1.0, 12.0 - top_y)  # 0 at base (y=12), 1 at tip
            # Flame width bulges at y=9..10 (u ~ 0.35), tapers to tip
            half_w = 2.8 * math.sin(min(1.0, u * 0.92 + 0.08) * math.pi)
            if y == 12:
                half_w = 2.0
            row_cx = cx + sway * (u ** 1.3)
            rx0 = int(round(row_cx - half_w))
            rx1 = int(round(row_cx + half_w))

            for x in range(rx0, rx1 + 1):
                dx = abs(x - row_cx)
                rel = dx / max(0.75, half_w)
                if u >= 0.82:
                    # Magical emerald-green flame tip!
                    col = c_grn_hi if dx < 0.7 else c_grn_mid
                elif u >= 0.62:
                    if rel > 0.65:
                        col = c_teal if (x + y) % 2 == 0 else c_grn_dk
                    elif rel > 0.3:
                        col = c_yel
                    else:
                        col = c_core
                else:
                    if rel < 0.36 and y <= 11:
                        col = c_core
                    elif rel < 0.62:
                        col = c_yel if y <= 10 else c_amb
                    elif rel < 0.85:
                        col = c_amb if y <= 10 else c_org
                    else:
                        col = c_grn_dk if (y <= 9 and dx >= 2.2) else (c_org if y == 9 else c_red)
                set_px(px, W, H, x, y, col)

        # Rising detached green arcane spark every cycle
        sp_age = int(round(((phase / (2.0 * math.pi)) * N))) % N
        if sp_age in (2, 3, 4):
            sy = top_y - (sp_age - 1)
            sx = int(round(cx + sway))
            set_px(px, W, H, sx, sy, c_grn_hi if sp_age == 2 else c_grn_mid)

        # Warm flicker glint on iron sconce cup rim (y=14)
        icx = int(cx)
        if math.sin(phase * 2.0) > 0.3:
            px[icx - 1, 14] = c_rim_hi
            px[icx, 14] = c_rim_hi
            px[icx + 1, 14] = c_rim_mid

    frames = [orig.copy()]
    for f in range(1, N):
        fr = orig.copy()
        px = fr.load()
        t = 2.0 * math.pi * f / N
        # Left sconce (cx=7.0) and Right sconce (cx=24.0) dance asynchronously (pi phase offset)
        draw_torch_flame(px, 7.0, t, f)
        draw_torch_flame(px, 24.0, t + math.pi * 0.85, f)
        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# Dispatcher & Strip Builder
# ---------------------------------------------------------------------------
HANDLERS = {
    "wizarding_world__wz-v2-in-chalkboard-orrery": anim_wz_chalkboard_orrery,
    "wizarding_world__wz-v2-in-wizard-chess": anim_wz_wizard_chess,
    "wizarding_world__wz-v4-in-portrait-cluster": anim_wz_portrait_cluster,
    "sky_island__si-windsock": anim_si_windsock,
    "steampunk_city__sp-v2-in-gear-lathe-machine": anim_sp_gear_lathe,
    "wizarding_world__wz-clock-gear-l": anim_wz_clock_gear_l,
    "wizarding_world__wz-v2-in-mirror-erised": anim_wz_mirror_erised,
    "steampunk_city__sp-v2-prop-gantry-steam-crane": anim_sp_gantry_crane,
    "sky_island__si-airship": anim_si_airship,
    "steampunk_city__sp-airship-docked": anim_sp_airship_docked,
    "steampunk_city__sp-clock-tower": anim_sp_clock_tower,
    "steampunk_city__sp-ogv2-steam-vent-manhole": anim_sp_steam_vent_manhole,
    "steampunk_city__sp-v2-prop-steam-vent-grate": anim_sp_steam_vent_grate,
    "steampunk_city__sp-furnace": anim_sp_furnace,
    "steampunk_city__sp-great-heart": anim_sp_great_heart,
    "steampunk_city__sp-ogv2-brass-boiler-engine": anim_sp_brass_boiler_engine,
    "steampunk_city__sp-ogv2-steam-carriage-r": anim_sp_steam_carriage,
    "steampunk_city__sp-ogv2-v3-foundry-lorry-copper-r": anim_sp_foundry_lorry,
    "wizarding_world__wz-furn-fireplace": anim_wz_fireplace,
    "wizarding_world__wz-v4-in-wall-sconce-pair": anim_wz_wall_sconce_pair,
}


def sanitize_frame(fr: Image.Image, orig: Image.Image, it: dict) -> Image.Image:
    """Enforce binary alpha (0 or 255), zero newly introduced #000000, and untouched -1 cells."""
    W, H = orig.size
    opx = orig.load()
    px = fr.load()

    # Clear any `-1` empty cells strictly
    ts = it.get("tileSize", 16)
    tw = it["w"]
    for idx_t, tid in enumerate(it.get("tiles", [])):
        if tid == -1:
            tx = (idx_t % tw) * ts
            ty = (idx_t // tw) * ts
            for yy in range(ty, min(H, ty + ts)):
                for xx in range(tx, min(W, tx + ts)):
                    px[xx, yy] = opx[xx, yy]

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
            frames[fi] = sanitize_frame(frames[fi], orig, it)

        strip = Image.new("RGBA", (W * N, H), (0, 0, 0, 0))
        for fi, fr in enumerate(frames):
            strip.paste(fr, (fi * W, 0))

        out_path = Path(it["stripPng"])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        strip.save(out_path, "PNG")
        print(f"  [{idx + 1:02d}/{len(items):02d}] {slug} -> {W * N}x{H} ({N}f)")

    print("Done generating all Wave 2 strips.")


if __name__ == "__main__":
    main()
