#!/usr/bin/env python3
"""
W6 Wave 2 — Cyberpunk · SF · Wasteland Ruins (20 sprites)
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
MANIFEST_PATH = ROOT / "wave2_manifest.json"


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


# ---------------------------------------------------------------------------
# [00] wasteland_ruins__wl-wash-line (48x32, 8f) — 넝마 빨랫줄
# ---------------------------------------------------------------------------
def anim_wl_wash_line(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Five distinct cloth color families (interior shading ramps, dark -> bright)
    blue_ramp = ["#2d436e", "#3d578a", "#4a6ba1", "#5e80b2", "#a1b2ae"]
    grey_ramp = ["#848794", "#a1a3ac", "#c1cfcc", "#e4e9e8"]
    pink_ramp = ["#b02967", "#ca3b78", "#ce628e", "#d580a7", "#dd9dbd"]
    green_ramp = ["#2e5042", "#406958", "#4f7f69", "#5e957b", "#8ca29d"]
    ochre_ramp = ["#988514", "#b89b1f", "#d3ad2f", "#d7b750", "#dbc270"]

    ramps = [blue_ramp, grey_ramp, pink_ramp, green_ramp, ochre_ramp]
    color_to_ramp = {}
    for rmp in ramps:
        for idx, hx in enumerate(rmp):
            color_to_ramp[hx] = (rmp, idx)

    # Cloth bounding columns for tattered lower-hem wind sway (y=13..20)
    # Posts are at x=0..3 and x=44..47; cloths occupy x=4..42, y=6..20
    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # Clear lower cloth & hem zone (x=4..43, y=12..21) so swaying hems redraw cleanly
        for y in range(12, 22):
            for x in range(4, 44):
                px[x, y] = (0, 0, 0, 0)

        # Redraw cloths y=8..20 with traveling wind wave (top rope y=6..9 stays anchored)
        for y in range(8, 21):
            for x in range(4, 43):
                c0 = opx[x, y]
                if c0[3] != 255:
                    continue
                hx = rgba_to_hex(c0)

                # Traveling wind wave from left to right across the 5 rags
                wave = math.sin(ang - x * 0.19 - y * 0.16)

                # Shade ripple on interior cloth folds (y=10..18), preserving dark outlines
                out_c = c0
                if y >= 10 and hx in color_to_ramp:
                    # Protect rope pixels between cloths at y=9..11
                    is_rope = hx in ("#b89b1f", "#d3ad2f", "#988514") and (
                        x in (12, 19, 26, 35) or (x >= 38 and y <= 10)
                    )
                    if not is_rope:
                        rmp, base_i = color_to_ramp[hx]
                        shift = 1 if wave > 0.60 else (-1 if wave < -0.62 else 0)
                        ni = max(0, min(len(rmp) - 1, base_i + shift))
                        out_c = hex_to_rgba(rmp[ni])

                if y < 12:
                    px[x, y] = out_c
                else:
                    # Physical cloth sway increases toward tattered bottom tips
                    dx = 0
                    dy = 0
                    if y >= 15:
                        if wave > 0.36:
                            dx = 1
                        if y >= 17 and wave > 0.58:
                            dy = -1
                    elif y >= 13 and wave > 0.65:
                        dx = 1

                    nx = max(4, min(43, x + dx))
                    ny = max(12, min(21, y + dy))
                    px[nx, ny] = out_c
                    # Fill 1px stretch gap inside cloth body so no internal holes open at y=12..16
                    if dx == 1 and y <= 16 and px[x, ny][3] == 0:
                        left_nb = opx[x - 1, y]
                        if left_nb[3] == 255 and x - 1 >= 4:
                            px[x, ny] = left_nb

        # Subtle water breeze ripple in the metal wash tub (x=30..39, y=24..25)
        tub_water = ["#326c72", "#3f858a", "#a1b2ae", "#b5c2bf"]
        for y in (24, 25):
            for x in range(30, 40):
                hx = rgba_to_hex(opx[x, y])
                if hx in tub_water:
                    w_tub = math.sin(ang + x * 0.7 + y)
                    if w_tub > 0.65:
                        px[x, y] = hex_to_rgba("#b5c2bf" if y == 24 else "#3f858a")
                    elif w_tub < -0.55:
                        px[x, y] = hex_to_rgba("#326c72")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [01] cyberpunk_city__cp-v1-prop-delivery-drone-pad (32x32, 8f)
# ---------------------------------------------------------------------------
def anim_delivery_drone_pad(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Separate hovering quadcopter pixels from landing pad pixels:
    # Rows 6..14: all opaque pixels belong to the drone.
    # Rows 15..16: central cargo box & landing skids at x=11..20 belong to drone.
    drone_pixels = []
    for y in range(6, 17):
        for x in range(W):
            if y >= 15 and not (11 <= x <= 20):
                continue
            c = opx[x, y]
            if c[3] == 255:
                drone_pixels.append((x, y, c))

    # 4 rotor blade interior slots (x_start, x_end, base_y, phase_dir)
    rotors = [
        (6, 10, 7, 1),    # upper-left
        (21, 25, 7, -1),  # upper-right
        (5, 9, 13, -1),   # lower-left
        (22, 26, 13, 1),  # lower-right
    ]

    # 8-step rotor blade blur patterns (5px wide) for crisp high-RPM prop rotation
    blade_patterns = [
        ["#9cc8ec", "#9cc8ec", "#8684ac", "#9cc8ec", "#9cc8ec"],
        ["#689cd0", "#e1edff", "#8684ac", "#4c5c79", "#212838"],
        ["#212838", "#ecf2ff", "#8684ac", "#ecf2ff", "#212838"],
        ["#212838", "#4c5c79", "#8684ac", "#e1edff", "#689cd0"],
        ["#ecf2ff", "#9cc8ec", "#68668e", "#9cc8ec", "#ecf2ff"],
        ["#9cc8ec", "#689cd0", "#8684ac", "#e1edff", "#4c5c79"],
        ["#212838", "#c8daf5", "#68668e", "#c8daf5", "#212838"],
        ["#4c5c79", "#e1edff", "#8684ac", "#689cd0", "#9cc8ec"],
    ]

    # 6 amber approach strobe pairs at y=26
    amber_pairs = [(4, 5), (8, 9), (12, 13), (16, 17), (20, 21), (24, 25)]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) 1px hover bob of the quadcopter on f=2..5
        dy = -1 if f in (2, 3, 4, 5) else 0

        # Clear drone region & restore landing pad deck where drone lifts off (y=15..16, x=11..20)
        for y in range(5, 15):
            for x in range(3, 29):
                px[x, y] = (0, 0, 0, 0)
        for x in range(11, 21):
            # Pad background behind cargo pod at y=15 (violet rim #261e46) and y=16 (deck #181d2a)
            px[x, 15] = hex_to_rgba("#261e46")
            px[x, 16] = hex_to_rgba("#181d2a")

        # Composite drone at (x, y + dy)
        for x, y, c in drone_pixels:
            px[x, y + dy] = c

        # 2) Animate 4 counter-rotating rotor blades
        for rx0, rx1, ry, rdir in rotors:
            pat = blade_patterns[(f * rdir) % 8]
            for i, x in enumerate(range(rx0, rx1 + 1)):
                px[x, ry + dy] = hex_to_rgba(pat[i])

        # Cargo pod status bar gleam (x=14..17, y=14+dy)
        gleam_x = 14 + (f % 4)
        for x in range(14, 18):
            px[x, 14 + dy] = hex_to_rgba("#ecf2ff" if x != gleam_x else "#9cc8ec")

        # 3) Helipad 'H' cyan downwash pulse & perimeter frame chaser (y=17..23)
        h_pulse = math.sin(ang)
        for y in range(17, 24):
            for x in range(8, 24):
                hx = rgba_to_hex(opx[x, y])
                if hx == "#29acca":
                    if h_pulse > 0.35 and (x + y + f) % 2 == 0:
                        px[x, y] = hex_to_rgba("#689cd0")
                    elif h_pulse > 0.7:
                        px[x, y] = hex_to_rgba("#9cc8ec")
                elif hx == "#689cd0":
                    # Perimeter chaser wave around pad frame
                    perim = (x + y - f * 3) % 12
                    if perim in (0, 1):
                        px[x, y] = hex_to_rgba("#9cc8ec")
                    elif perim == 6:
                        px[x, y] = hex_to_rgba("#4c5c79")

        # 4) 6 Amber Landing Approach Strobe Lights (y=26) — inward pair chase
        # Pairs (0,5) -> (1,4) -> (2,3)
        active_pair = (f // 2) % 3
        pair_groups = [(0, 5), (1, 4), (2, 3)]
        for idx, (lx0, lx1) in enumerate(amber_pairs):
            if idx in pair_groups[active_pair]:
                col = hex_to_rgba("#ecf2ff" if f % 2 == 1 else "#d65d22")
            else:
                col = hex_to_rgba("#d4a926" if (idx + f) % 2 == 0 else "#4e4c72")
            px[lx0, 26] = col
            px[lx1, 26] = col

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [02] cyberpunk_city__cp-v1-prop-spinner-police-r (64x32, 8f)
# ---------------------------------------------------------------------------
def anim_spinner_police_r(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Separate spinner hull (y=2..25 + hover-wheel skirts at y=26..27) from ground shadow (y=26..30)
    hull_pixels = []
    for y in range(2, 26):
        for x in range(W):
            if opx[x, y][3] == 255:
                hull_pixels.append((x, y, opx[x, y]))
    # At y=26..27, wheel-well hover fan tips are at x=10..18 and x=43..51 (non-shadow colors)
    shadow_hexes = {"#11151f", "#0b0e15"}
    for y in (26, 27):
        for x in range(W):
            c = opx[x, y]
            if c[3] == 255 and rgba_to_hex(c) not in shadow_hexes:
                hull_pixels.append((x, y, c))

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) 1px anti-gravity hover float on f=2, 3, 4, 5
        dy = -1 if f in (2, 3, 4, 5) else 0
        if dy != 0:
            # Clear hull zone y=1..25 and redraw shadow under vacated y=25..27
            for y in range(1, 26):
                for x in range(W):
                    px[x, y] = (0, 0, 0, 0)
            for x in range(10, 19):
                px[x, 26] = hex_to_rgba("#11151f")
                px[x, 27] = hex_to_rgba("#0b0e15")
            for x in range(43, 52):
                px[x, 26] = hex_to_rgba("#11151f")
                px[x, 27] = hex_to_rgba("#0b0e15")
            for x, y, c in hull_pixels:
                px[x, y + dy] = c

        # 2) Police Rooftop Lightbar Alternating Strobe (x=26..33, y=2+dy..3+dy)
        # f=1,2,3: Red strobe blaze, Blue dim | f=4: Split crossover | f=5,6,7: Blue strobe blaze, Red dim
        ly0 = 2 + dy
        roof_y = 5 + dy
        if f in (1, 2, 3):
            red_core = "#ecf2ff" if f == 2 else "#ff6eff"
            for y in (ly0, ly0 + 1):
                for x in range(26, 30):
                    px[x, y] = hex_to_rgba(red_core if x in (27, 28) else "#f55164")
                for x in range(30, 34):
                    px[x, y] = hex_to_rgba("#1e3a6c" if x in (30, 33) else "#2c548e")
            # Crimson strobe bounce on roof bevel
            for x in range(24, 30):
                px[x, roof_y] = hex_to_rgba("#ff6eff" if f == 2 and x in (26, 27) else "#f55164")
        elif f == 4:
            for y in (ly0, ly0 + 1):
                for x in range(26, 30):
                    px[x, y] = hex_to_rgba("#f55164" if x in (26, 29) else "#ff6eff")
                for x in range(30, 34):
                    px[x, y] = hex_to_rgba("#3a7bee" if x in (30, 33) else "#ecf2ff")
        else:  # f in (5, 6, 7)
            blue_core = "#ecf2ff" if f == 6 else "#9cc8ec"
            for y in (ly0, ly0 + 1):
                for x in range(26, 30):
                    px[x, y] = hex_to_rgba("#383658" if x in (26, 29) else "#261e46")
                for x in range(30, 34):
                    px[x, y] = hex_to_rgba(blue_core if x in (31, 32) else "#3a7bee")
            # Electric blue strobe bounce on roof bevel
            for x in range(30, 36):
                px[x, roof_y] = hex_to_rgba("#ecf2ff" if f == 6 and x in (31, 32) else "#3a7bee")

        # 3) Front & Rear Vector Hover Thruster Hubs (centers (15, 25+dy) & (48, 25+dy))
        for cx in (15, 48):
            cy = 25 + dy
            # Rotating 4-spoke thruster glow inside the diamond
            phase = f % 4
            px[cx, cy] = hex_to_rgba("#ecf2ff" if f % 2 == 1 else "#9cc8ec")
            spokes = [(cx, cy - 1), (cx + 1, cy), (cx, cy + 1), (cx - 1, cy)]
            for s_idx, (sx, sy) in enumerate(spokes):
                if s_idx == phase or s_idx == (phase + 2) % 4:
                    px[sx, sy] = hex_to_rgba("#9cc8ec" if s_idx == phase else "#689cd0")
                else:
                    px[sx, sy] = hex_to_rgba("#3a7bee")
            # Subtle ground glow directly beneath thruster on shadow y=28
            if f in (2, 3, 6):
                px[cx, 28] = hex_to_rgba("#14244c")

        # 4) Rear Crimson Thruster (x=3..5, y=18+dy..20+dy), Headlight (58,20+dy) & Side Trim Pulse
        px[4, 19 + dy] = hex_to_rgba("#ecf2ff" if f in (2, 6) else ("#f55164" if f == 4 else "#ff6eff"))
        px[58, 20 + dy] = hex_to_rgba("#9cc8ec" if f == 4 else "#ecf2ff")
        if f in (1, 5):
            px[57, 20 + dy] = px[59, 20 + dy] = hex_to_rgba("#ecf2ff")

        # Side cyan accent strips (x=12..17 and x=46..51 at y=20+dy) chaser
        runner = f % 6
        px[12 + runner, 20 + dy] = hex_to_rgba("#c8daf5")
        px[46 + runner, 20 + dy] = hex_to_rgba("#c8daf5")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [03] sf_station__sf-airlock (48x48, 8f)
# ---------------------------------------------------------------------------
def anim_sf_airlock(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Rooftop Rotating Parabolic Amber Beacon (x=19..28, y=5..10)
        # Beam sweeps left -> center -> right on front pass (f=1..5) and behind filament (f=6..7)
        beam_x = 23.5 + 4.2 * math.sin(ang)
        front_pass = math.cos(ang - 0.8)  # smoothly varies beam forward intensity
        for y in range(5, 11):
            for x in range(19, 29):
                hx0 = rgba_to_hex(opx[x, y])
                if hx0 not in ("#f09a40", "#ffffff", "#b85a1c"):
                    continue
                dist = abs(x - beam_x)
                if y == 10:
                    px[x, y] = hex_to_rgba("#f09a40" if dist < 2.2 and front_pass > -0.2 else "#b85a1c")
                elif dist < 1.15 and front_pass > -0.15 and 6 <= y <= 8:
                    px[x, y] = hex_to_rgba("#ffffff")
                elif dist < 2.4 and front_pass > -0.35:
                    px[x, y] = hex_to_rgba("#d9bc2c" if y <= 7 else "#f09a40")
                elif dist < 4.0:
                    px[x, y] = hex_to_rgba("#f09a40")
                else:
                    px[x, y] = hex_to_rgba("#b85a1c")

        # Directional amber light spill on roof panels & collar (y=6..12)
        if beam_x < 22.8:
            # Left roof cast
            px[7, 7] = px[8, 7] = hex_to_rgba("#d9bc2c" if f == 6 else "#ffffff")
            for x in range(14, 18):
                px[x, 7] = hex_to_rgba("#8396b2")
        elif beam_x > 24.2:
            # Right roof cast
            px[39, 7] = px[40, 7] = hex_to_rgba("#d9bc2c" if f == 2 else "#ffffff")
            for x in range(30, 34):
                px[x, 7] = hex_to_rgba("#8396b2")
        if front_pass > 0.25:
            for x in range(20, 28):
                px[x, 12] = hex_to_rgba("#a3b4cb")

        # 2) Left & Right Access Keypads Cyan Vertical Scan Bar (x=10 & x=37, y=29..31)
        # 4-color vertical cycle: #ffffff, #a0ecf6, #2cb0cc, #264268
        pad_ramp = ["#ffffff", "#a0ecf6", "#2cb0cc", "#264268"]
        for i, y in enumerate((29, 30, 31)):
            c_l = hex_to_rgba(pad_ramp[(i - f) % 4])
            c_r = hex_to_rgba(pad_ramp[(i - f) % 4])
            px[10, y] = c_l
            px[37, y] = c_r

        # 3) Blast Door Twin Porthole Windows Internal Telemetry Shimmer (x=19..21 & 26..28, y=28..31)
        sheen_pos = (f + 1) % 8
        for wx0 in (19, 26):
            for y in range(28, 32):
                for x in range(wx0, wx0 + 3):
                    d = (x - wx0) + (y - 28)
                    if d == sheen_pos:
                        px[x, y] = hex_to_rgba("#a0ecf6")
                    elif d == sheen_pos - 1:
                        px[x, y] = hex_to_rgba("#4c7aa8")
                    elif d <= 2:
                        px[x, y] = hex_to_rgba("#365c88")
                    else:
                        px[x, y] = hex_to_rgba("#264268")

        # 4) Pressurized Door Lock Amber Indicators ((20, 38..39) & (27, 38..39))
        if f in (2, 3):
            lock_col = hex_to_rgba("#ffffff")
        elif f in (5, 6):
            lock_col = hex_to_rgba("#b85a1c")
        else:
            lock_col = hex_to_rgba("#f09a40")
        for y in (38, 39):
            px[20, y] = lock_col
            px[27, y] = lock_col

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [04] sf_station__sf-pod-car (48x32, 8f)
# ---------------------------------------------------------------------------
def anim_sf_pod_car(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Pod hull is y=2..26; twin plasma thruster plumes are y=27..30
    hull_pixels = []
    for y in range(2, 27):
        for x in range(W):
            if opx[x, y][3] == 255:
                hull_pixels.append((x, y, opx[x, y]))

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Smooth 1px hover float of the pod body on f=2, 3, 4, 5
        dy = -1 if f in (2, 3, 4, 5) else 0
        if dy != 0:
            for y in range(1, 27):
                for x in range(W):
                    px[x, y] = (0, 0, 0, 0)
            for x, y, c in hull_pixels:
                px[x, y + dy] = c

        # 2) Glass Dome Canopy Diagonal Sky Glint Sweep (x=11..30, y=4+dy..10+dy)
        canopy_blues = {"#a3b4cb", "#4c7aa8", "#365c88", "#264268"}
        glint_band = -2 + f * 3
        for y in range(4, 11):
            for x in range(11, 31):
                hx0 = rgba_to_hex(opx[x, y])
                if hx0 in canopy_blues:
                    diag = (x - 11) + (y - 4)
                    if diag in (glint_band, glint_band + 1):
                        px[x, y + dy] = hex_to_rgba("#a3b4cb" if diag == glint_band else "#4c7aa8")
                    elif x >= 24 or y >= 9:
                        px[x, y + dy] = hex_to_rgba("#264268")
                    else:
                        px[x, y + dy] = hex_to_rgba("#365c88")

        # 3) Full-Width Underbody Cyan Hover Rail Wave (x=5..42, y=25+dy)
        rail_y = 25 + dy
        for x in range(5, 43):
            if opx[x, 25][3] == 255 and rgba_to_hex(opx[x, 25]) in ("#12687e", "#2cb0cc", "#a0ecf6"):
                ph = (x + f * 5) % 12
                if ph in (0, 1):
                    px[x, rail_y] = hex_to_rgba("#ffffff")
                elif ph in (2, 3, 4, 5):
                    px[x, rail_y] = hex_to_rgba("#a0ecf6")
                elif ph in (6, 7, 8, 9):
                    px[x, rail_y] = hex_to_rgba("#2cb0cc")
                else:
                    px[x, rail_y] = hex_to_rgba("#12687e")

        # 4) Twin Bottom Hover Thruster Plasma Plumes (x=6..14 & x=33..41, y=27..30)
        # Clear y=27..31 and draw pulsing concentric plasma rings
        for y in range(27, 32):
            for x in range(5, 43):
                if px[x, y][3] == 255 and y >= 27:
                    px[x, y] = (0, 0, 0, 0)

        # If hull lifted by -1, connect nozzle neck at y=26 with dark cyan #12687e
        if dy == -1:
            for cx in (10, 37):
                for x in range(cx - 2, cx + 3):
                    px[x, 26] = hex_to_rgba("#12687e" if abs(x - cx) == 2 else "#2cb0cc")

        thrust_pulse = math.sin(ang * 2.0)  # 2 plasma pulses per 8-frame cycle
        for idx_p, cx in enumerate((10.0, 37.0)):
            local_p = math.sin(ang * 2.0 - idx_p * 0.8)
            rx_scale = 4.3 + 0.45 * local_p
            for y in range(27, 31):
                for x in range(int(cx) - 4, int(cx) + 5):
                    nd = math.hypot((x - cx) / rx_scale, (y - 28.6) / 2.15)
                    if nd <= 1.02:
                        if nd < 0.38:
                            px[x, y] = hex_to_rgba("#ffffff")
                        elif nd < 0.66:
                            px[x, y] = hex_to_rgba("#a0ecf6")
                        elif nd < 0.86:
                            px[x, y] = hex_to_rgba("#2cb0cc")
                        else:
                            px[x, y] = hex_to_rgba("#12687e")

        # 5) Front Headlight Gleam (x=2..3, y=20..21+dy) & Rear Amber Lamp (x=44..45, y=20+dy)
        if f in (2, 6):
            px[4, 20 + dy] = hex_to_rgba("#ffffff")
            px[44, 20 + dy] = hex_to_rgba("#ffffff")
        elif f == 4:
            px[44, 20 + dy] = hex_to_rgba("#b85a1c")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [05] cyberpunk_city__cp-v1-prop-maglev-car (112x48, 8f)
# ---------------------------------------------------------------------------
def anim_maglev_car(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Train car body occupies y=4..36; y=37 is magnetic air-gap (#16142a); y=38..46 is guideway track
    car_pixels = []
    for y in range(4, 37):
        for x in range(W):
            if opx[x, y][3] == 255:
                car_pixels.append((x, y, opx[x, y]))

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) 1px magnetic levitation float on f=2, 3, 4, 5 (filling y=36 with #16142a so zero gap opens!)
        dy = -1 if f in (2, 3, 4, 5) else 0
        if dy != 0:
            for y in range(3, 37):
                for x in range(W):
                    px[x, y] = (0, 0, 0, 0)
            # Fill vacated y=36 under body with dark magnetic cushion #16142a
            for x in range(7, 106):
                px[x, 36] = hex_to_rgba("#16142a")
            for x, y, c in car_pixels:
                px[x, y + dy] = c

        # 2) High-speed Electromagnetic Induction Wave along Guideway Track Coils (y=41, x=1..110)
        # Track coils repeat every 6px: 4px coil + 2px dark #191330 divider
        for x in range(1, 111):
            if rgba_to_hex(opx[x, 41]) == "#689cd0":
                coil_idx = x // 6
                # Wave races right-to-left (under forward-facing nose on right)
                ph = (coil_idx + f * 2) % 8
                if ph == 0:
                    px[x, 41] = hex_to_rgba("#ecf2ff")
                elif ph in (1, 7):
                    px[x, 41] = hex_to_rgba("#9cc8ec")
                elif ph in (2, 6):
                    px[x, 41] = hex_to_rgba("#29acca")
                elif ph == 4:
                    px[x, 41] = hex_to_rgba("#1e3a6c")
                else:
                    px[x, 41] = hex_to_rgba("#689cd0")

        # Matching magnetic flux shimmer in air-gap y=37 (x=10..102)
        for x in range(10, 103):
            if (x + f * 12) % 24 in (0, 1, 2):
                px[x, 37] = hex_to_rgba("#1e3a6c")

        # 3) Upper & Lower Cyan Neon Livery Stripes Surge (y=15+dy & y=28..29+dy)
        surge_x = 8.0 + 96.0 * t
        for x in range(8, 108):
            d = min(abs(x - surge_x), abs(x - (surge_x - 96.0)), abs(x - (surge_x + 96.0)))
            if rgba_to_hex(opx[x, 15]) == "#29acca":
                if d < 4.0:
                    px[x, 15 + dy] = hex_to_rgba("#ecf2ff")
                elif d < 10.0:
                    px[x, 15 + dy] = hex_to_rgba("#9cc8ec")
            if rgba_to_hex(opx[x, 29]) == "#29acca":
                if d < 5.0:
                    px[x, 29 + dy] = hex_to_rgba("#ecf2ff")
                elif d < 12.0:
                    px[x, 29 + dy] = hex_to_rgba("#9cc8ec")

        # 4) Gliding Diagonal City-Light Reflections across Passenger Windows (y=19..27, x=8..90)
        win_glass = {"#1e3a6c", "#689cd0"}
        for y in range(19, 28):
            for x in range(8, 91):
                hx0 = rgba_to_hex(opx[x, y])
                if hx0 in win_glass:
                    # Smooth right-to-left diagonal reflection band (period 16px = 2px/frame * 8f)
                    band = (x + (y - 19) + f * 2) % 16
                    if band in (0, 1):
                        px[x, y + dy] = hex_to_rgba("#689cd0")
                    elif band == 2 and y <= 23:
                        px[x, y + dy] = hex_to_rgba("#4274b0")
                    else:
                        px[x, y + dy] = hex_to_rgba("#1e3a6c")

        # 5) Twin Door Green Status Bars (y=18+dy, x=29..36 & x=65..72) & Nose Headlight (x=103..108, y=28..30+dy)
        for dx0 in (29, 65):
            for x in range(dx0, dx0 + 8):
                dist_c = abs(x - (dx0 + 3.5))
                if f in (2, 3, 6) and dist_c < 1.6:
                    px[x, 18 + dy] = hex_to_rgba("#ecf2ff")
                else:
                    px[x, 18 + dy] = hex_to_rgba("#65e968")

        # Nose magenta marker (103, 29+dy) & white high-beam gleam
        px[103, 29 + dy] = hex_to_rgba("#ecf2ff" if f in (1, 5) else "#ff6eff")
        if f in (2, 3, 6, 7):
            px[108, 29 + dy] = hex_to_rgba("#ecf2ff")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [06] wasteland_ruins__wl-ogv2-radio-beacon-mast (48x64, 12f)
# ---------------------------------------------------------------------------
def anim_radio_beacon_mast(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Pre-designed 12-frame beacon light ray halo around top dome (x=15..28, y=2..5)
    # Dome occupies x=19..24, y=4..9. Rays sit in open transparent air around dome!
    ray_choreo = {
        1:  [(21, 2, "#ecd060"), (22, 2, "#f8eca0"), (18, 3, "#e8a448"), (25, 3, "#f8eca0"),
             (17, 5, "#e8a448"), (26, 5, "#f8eca0"), (27, 5, "#ecd060")],
        2:  [(22, 2, "#e8a448"), (25, 3, "#ecd060"), (26, 4, "#e8a448"),
             (26, 5, "#ecd060"), (27, 5, "#e8a448")],
        3:  [(25, 4, "#d07a2c"), (26, 5, "#e8a448")],
        4:  [(17, 5, "#d07a2c"), (26, 5, "#d07a2c")],
        5:  [(18, 3, "#e8a448"), (16, 5, "#e8a448"), (17, 5, "#ecd060"), (26, 5, "#e8a448")],
        6:  [(21, 2, "#ecd060"), (22, 2, "#ecd060"), (18, 3, "#f8eca0"), (25, 3, "#ecd060"),
             (16, 5, "#ecd060"), (17, 5, "#f8eca0"), (26, 5, "#f8eca0"), (27, 5, "#e8a448")],
        7:  [(21, 2, "#f8eca0"), (18, 3, "#ecd060"), (16, 4, "#e8a448"),
             (16, 5, "#e8a448"), (17, 5, "#ecd060"), (26, 5, "#e8a448")],
        8:  [(17, 4, "#d07a2c"), (17, 5, "#e8a448")],
        9:  [(17, 5, "#d07a2c"), (26, 5, "#d07a2c")],
        10: [(21, 2, "#e8a448"), (18, 3, "#e8a448"), (25, 3, "#e8a448"),
             (17, 5, "#ecd060"), (26, 5, "#ecd060")],
        11: [(21, 2, "#f8eca0"), (22, 2, "#ecd060"), (18, 3, "#ecd060"), (25, 3, "#ecd060"),
             (16, 5, "#e8a448"), (17, 5, "#f8eca0"), (26, 5, "#f8eca0"), (27, 5, "#e8a448")],
    }

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Clear open-air ray pixels around top dome & draw cyclic lighthouse rays
        for y in range(2, 6):
            for x in range(15, 29):
                if 19 <= x <= 24 and y >= 4:
                    continue
                px[x, y] = (0, 0, 0, 0)
        for rx, ry, rhx in ray_choreo[f]:
            px[rx, ry] = hex_to_rgba(rhx)

        # Rotating twin-beam Fresnel hotspot inside amber dome (x=19..24, y=4..8)
        # Twin beams peak at f=0 & f=6 (cos(2*ang) == 1)
        beam_x = 21.5 + 1.8 * math.sin(ang)
        intensity = 0.5 + 0.5 * math.cos(2.0 * ang)
        dome_ramp = ["#a85420", "#aa8024", "#e8a448", "#ecd060", "#f8eca0"]
        for y in range(4, 9):
            for x in range(19, 25):
                if opx[x, y][3] != 255:
                    continue
                if x in (19, 24) and y >= 5:
                    # Dome vertical glass edge
                    px[x, y] = hex_to_rgba("#aa8024" if y == 8 else ("#e8a448" if intensity > 0.7 and abs(x - beam_x) < 1.6 else "#a85420"))
                else:
                    d = abs(x - beam_x) + (y - 5) * 0.35
                    val = 1.6 + intensity * 2.6 - d * 0.95
                    idx = max(0, min(4, int(round(val))))
                    px[x, y] = hex_to_rgba(dome_ramp[idx])

        # 2) Outward RF Transmission Pulse on the 6 Yagi Antenna Tips (y=15) & Dish Feedhorn (11..13, 27)
        # Symmetric pairs from mast outward: (17, 26) -> (14, 29) -> (11, 32)
        rf_stage = (f // 2) % 3
        yagi_pairs = [(17, 26), (14, 29), (11, 32)]
        for p_idx, (lx, rx) in enumerate(yagi_pairs):
            if p_idx == rf_stage:
                c_tip = hex_to_rgba("#f8eca0" if f % 2 == 1 else "#ecd060")
            elif p_idx == (rf_stage - 1) % 3:
                c_tip = hex_to_rgba("#e8a448")
            else:
                c_tip = hex_to_rgba("#d07a2c")
            px[lx, 15] = c_tip
            px[rx, 15] = c_tip

        # Parabolic dish feedhorn tip (11, 27) RF pulse
        px[11, 27] = hex_to_rgba("#f8eca0" if f in (2, 3, 8, 9) else ("#d07a2c" if f in (5, 11) else "#ecd060"))

        # 3) Live Green CRT Shortwave Oscilloscope (x=26..32, y=45..49, phosphor bg #0e2a2c)
        for y in range(45, 50):
            for x in range(26, 33):
                px[x, y] = hex_to_rgba("#0e2a2c")
        for x in range(26, 33):
            wave_y = 47.0 - 1.25 * math.sin((x - 26) * 1.05 - ang * 2.0)
            iy = max(45, min(49, int(round(wave_y))))
            px[x, iy] = hex_to_rgba("#a0dca0" if (x + f) % 2 == 0 else "#68bc74")
            # Soft phosphor persistence pixel on steep slopes
            if abs(wave_y - iy) > 0.38:
                iy2 = max(45, min(49, iy + (1 if wave_y > iy else -1)))
                if px[x, iy2] == hex_to_rgba("#0e2a2c"):
                    px[x, iy2] = hex_to_rgba("#566432")

        # 4) Backlit Analog VU Meter Needle (x=34..38, y=45..48)
        # Restore clean cream dial #f2e8c4 & pivot #484a58, then draw swinging red/orange needle
        for y in range(45, 49):
            for x in range(34, 39):
                px[x, y] = hex_to_rgba("#f2e8c4")
        px[35, 45] = hex_to_rgba("#484a58")
        px[36, 48] = hex_to_rgba("#484a58")
        if f in (1, 2, 7, 8):
            # High signal deflection right
            px[37, 47] = hex_to_rgba("#b84434")
            px[38, 46] = hex_to_rgba("#d86a44")
        elif f in (4, 5, 10):
            # Low signal dip left-up
            px[35, 47] = hex_to_rgba("#b84434")
            px[35, 46] = hex_to_rgba("#d86a44")
        else:
            # Mid deflection
            px[36, 47] = hex_to_rgba("#b84434")
            px[37, 46] = hex_to_rgba("#d86a44")

        # 5) Warm Vacuum Tube Heater Window (x=34..37, y=50..52) & 3 Pilot Lamps (x=27,29,31, y=51)
        tube_warmth = math.sin(ang)
        for y in range(50, 53):
            for x in range(34, 38):
                if tube_warmth > 0.35 and (x in (35, 36) and y in (50, 51)):
                    px[x, y] = hex_to_rgba("#f8eca0" if (x + y + f) % 2 == 0 else "#ecd060")
                elif tube_warmth < -0.4:
                    px[x, y] = hex_to_rgba("#d07a2c" if y == 52 else "#d4ac38")
                else:
                    px[x, y] = hex_to_rgba("#f8eca0" if (x == 35 and y == 50) else "#d4ac38")

        # Pilot lamps at y=51: (27,51), (29,51), (31,51)
        px[27, 51] = hex_to_rgba("#ecd060" if f % 4 == 2 else "#f8eca0")
        px[29, 51] = hex_to_rgba("#f8eca0" if f in (3, 9) else ("#b84434" if f in (6, 11) else "#d86a44"))
        px[31, 51] = hex_to_rgba("#a0dca0" if f % 3 == 0 else "#68bc74")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [07] cyberpunk_city__cp-v1-in-noodle-broth-boiler (32x32, 12f)
# ---------------------------------------------------------------------------
def anim_noodle_broth_boiler(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Delicate rising steam wisps above left vat (x=9..12) and right vat (x=19..22) in y=0..4
    steam_choreo = {
        1:  [(10, 4, "#8684ac"), (21, 3, "#68668e"), (20, 1, "#4e4c72")],
        2:  [(10, 3, "#ecf2ff"), (11, 4, "#68668e"), (21, 2, "#8684ac"), (20, 0, "#4e4c72")],
        3:  [(9, 2, "#8684ac"), (10, 4, "#4e4c72"), (20, 1, "#68668e"), (19, 4, "#8684ac")],
        4:  [(9, 1, "#68668e"), (11, 3, "#8684ac"), (19, 3, "#ecf2ff"), (20, 4, "#68668e")],
        5:  [(10, 0, "#4e4c72"), (11, 2, "#68668e"), (20, 2, "#8684ac"), (21, 4, "#4e4c72")],
        6:  [(11, 1, "#4e4c72"), (10, 4, "#8684ac"), (20, 1, "#68668e")],
        7:  [(10, 3, "#ecf2ff"), (9, 4, "#68668e"), (21, 4, "#8684ac"), (20, 0, "#4e4c72")],
        8:  [(9, 2, "#8684ac"), (10, 4, "#4e4c72"), (21, 3, "#ecf2ff"), (22, 4, "#68668e")],
        9:  [(10, 1, "#68668e"), (11, 4, "#8684ac"), (20, 2, "#8684ac"), (21, 4, "#4e4c72")],
        10: [(10, 0, "#4e4c72"), (11, 3, "#68668e"), (19, 1, "#68668e"), (20, 3, "#4e4c72")],
        11: [(11, 2, "#4e4c72"), (20, 0, "#4e4c72"), (20, 4, "#68668e")],
    }

    # 5 gas burner x positions inside dark combustion slot (x=8..23, y=23..25)
    jet_xs = [10, 13, 16, 19, 22]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Rising steam wisps above boiler (y=0..4)
        for sx, sy, shx in steam_choreo[f]:
            px[sx, sy] = hex_to_rgba(shx)

        # 2) Rolling Simmering Broth & Popping Bubbles in Twin Vats (x=8..13 & x=18..23, y=8..11)
        # Left vat (x=8..13) & Right vat (x=18..23), staggered phase
        for vat_idx, vx0 in enumerate((8, 18)):
            for y in range(8, 12):
                for x in range(vx0, vx0 + 6):
                    px[x, y] = hex_to_rgba("#b69845")
            # Swirling convection dark gold edge + 2 rising white/silver bubbles
            b1_x = vx0 + 1 + ((f + vat_idx * 3) % 4)
            b1_y = 11 - ((f + vat_idx * 2) % 4)
            b2_x = vx0 + 4 - ((f + vat_idx * 5) % 3)
            b2_y = 8 + ((f + vat_idx) % 3)
            px[b1_x, b1_y] = hex_to_rgba("#ecf2ff")
            px[b2_x, b2_y] = hex_to_rgba("#ecf2ff" if (f + vat_idx) % 3 == 0 else "#8684ac")
            swirl_x = vx0 + ((f + vat_idx * 2) % 6)
            swirl_y = 8 if (f + vat_idx) % 2 == 0 else 11
            if (swirl_x, swirl_y) not in ((b1_x, b1_y), (b2_x, b2_y)):
                px[swirl_x, swirl_y] = hex_to_rgba("#73482f")

        # 3) 4 Red Thermostat Burner Indicators (y=19..20, x=(8,9), (13,14), (18,19), (23,24))
        knob_groups = [(8, 9), (13, 14), (18, 19), (23, 24)]
        for k_idx, (kx0, kx1) in enumerate(knob_groups):
            k_wave = math.sin(ang + k_idx * 1.55)
            for y in (19, 20):
                for x in (kx0, kx1):
                    if k_wave > 0.55 and y == 19 and x == kx0:
                        px[x, y] = hex_to_rgba("#b69845")  # warm incandescent highlight
                    elif k_wave < -0.6:
                        px[x, y] = hex_to_rgba("#73482f")
                    else:
                        px[x, y] = hex_to_rgba("#ab2137")

        # 4) 5 Dancing Blue Gas Burner Flames inside Bottom Slot (x=8..23, y=23..25)
        for y in range(23, 26):
            for x in range(8, 24):
                px[x, y] = hex_to_rgba("#0e0a1c")
        for j_idx, jx in enumerate(jet_xs):
            j_wave = math.sin(ang * 2.0 + j_idx * 1.3)
            if j_wave > 0.35:
                # Tall white-tipped blue gas jet
                px[jx, 23] = hex_to_rgba("#689cd0")
                px[jx, 24] = hex_to_rgba("#ecf2ff")
                px[jx, 25] = hex_to_rgba("#4e4c72")
            elif j_wave < -0.35:
                # Low wide blue flame lick
                px[jx, 24] = hex_to_rgba("#4e4c72")
                px[jx - 1, 24] = hex_to_rgba("#252340")
                px[jx, 25] = hex_to_rgba("#689cd0")
            else:
                # Mid steady blue flame
                px[jx, 24] = hex_to_rgba("#689cd0")
                px[jx, 23] = hex_to_rgba("#252340")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [08] cyberpunk_city__cp-v1-bld-subway-neon-entrance (64x64, 8f)
# ---------------------------------------------------------------------------
def anim_subway_neon_entrance(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Original LED text pattern on y=28..30, x=18..40 (23 columns) so scrolling loops cleanly!
    ticker_cols = [rgba_to_hex(opx[x, 29]) == "#9cc8ec" for x in range(18, 41)]
    L_tick = len(ticker_cols)

    # Stairwell step-edge LED rows
    step_ys = [40, 43, 46, 49, 52, 55, 58]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Top Cyan Neon Tube (y=26, x=6..57) & Bottom Magenta Neon Tube (y=32, x=6..57)
        # Counter-propagating dual-pulse light waves
        for x in range(6, 58):
            ph_top = (x - f * 7) % 26
            if ph_top in (0, 1, 2):
                px[x, 26] = hex_to_rgba("#ecf2ff")
            elif ph_top in (3, 4, 5, 24, 25):
                px[x, 26] = hex_to_rgba("#9cc8ec")
            elif ph_top in (12, 13, 14):
                px[x, 26] = hex_to_rgba("#4274b0")
            else:
                px[x, 26] = hex_to_rgba("#689cd0")

            ph_bot = (x + f * 7) % 26
            if ph_bot in (0, 1, 2):
                px[x, 32] = hex_to_rgba("#ecf2ff")
            elif ph_bot in (3, 4, 5, 24, 25):
                px[x, 32] = hex_to_rgba("#ff6eff")
            elif ph_bot in (12, 13, 14):
                px[x, 32] = hex_to_rgba("#4e4c72")
            else:
                px[x, 32] = hex_to_rgba("#e43ef2")

        # 2) Scrolling LED Station Ticker (x=18..40, y=28..30)
        shift = (f * 3) % L_tick
        for i, x in enumerate(range(18, 41)):
            lit = ticker_cols[(i + shift) % L_tick]
            for y in (28, 29, 30):
                if lit:
                    px[x, y] = hex_to_rgba("#ecf2ff" if y == 28 and (i + f) % 5 == 0 else "#9cc8ec")
                else:
                    px[x, y] = hex_to_rgba("#12203d")

        # 3) Metro '[M]' Sign (x=8..15, y=27..31), Green Exit Box (x=43..47) & Pink Badge (x=50..54)
        m_pulse = math.sin(ang)
        for y in range(27, 32):
            for x in range(8, 16):
                if rgba_to_hex(opx[x, y]) == "#29acca":
                    if m_pulse > 0.45:
                        px[x, y] = hex_to_rgba("#689cd0")
                    elif m_pulse < -0.45:
                        px[x, y] = hex_to_rgba("#4274b0")
        for y in range(28, 31):
            for x in range(50, 55):
                if f in (2, 3) and x == 49 + f:
                    px[x, y] = hex_to_rgba("#ecf2ff")
                elif f in (5, 6):
                    px[x, y] = hex_to_rgba("#e43ef2")
                else:
                    px[x, y] = hex_to_rgba("#ff6eff")

        # 4) Downward Cascading Stairwell Step-Edge Guide LEDs (x=19, 32, 44 on step_ys)
        for s_idx, sy in enumerate(step_ys):
            ph_s = (s_idx - f) % len(step_ys)
            if ph_s == 0:
                c_led = hex_to_rgba("#ecf2ff")
            elif ph_s == 1:
                c_led = hex_to_rgba("#9cc8ec")
            elif ph_s in (2, 3):
                c_led = hex_to_rgba("#689cd0")
            else:
                c_led = hex_to_rgba("#4274b0")
            px[19, sy] = c_led
            px[32, sy] = c_led
            px[44, sy] = c_led

        # 5) Subtle passing neon glint on upper canopy skylights (y=8..19)
        sky_set = {"#1e3a6c", "#14244c", "#4274b0", "#689cd0", "#9cc8ec"}
        for y in range(8, 20):
            if y == 13:
                continue
            for x in range(9, 55):
                hx0 = rgba_to_hex(opx[x, y])
                if hx0 in ("#9cc8ec", "#689cd0") and (x + y + f * 2) % 8 == 0:
                    px[x, y] = hex_to_rgba("#ecf2ff" if hx0 == "#9cc8ec" else "#9cc8ec")
                elif hx0 == "#9cc8ec" and (x + y + f * 2) % 8 == 4:
                    px[x, y] = hex_to_rgba("#689cd0")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [09] cyberpunk_city__cp-v1-decal-refl-cyan (32x32, 8f)
# ---------------------------------------------------------------------------
def anim_decal_refl_cyan(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    cyan_ramp = [
        "#2a426e",  # 0 deepest wet shadow
        "#38568a",  # 1 dark slate blue
        "#4a6ca6",  # 2 mid-dark reflection
        "#1e88b8",  # 3 deep cyan
        "#2cbce2",  # 4 bright cyan
        "#52ecff",  # 5 electric cyan
        "#9ef8ff",  # 6 white-cyan specular
    ]
    ramp_idx = {hx: i for i, hx in enumerate(cyan_ramp)}

    # Group rows into horizontal reflection ripples: (y_top, y_bot_inclusive)
    bands = [(2, 3), (6, 7), (10, 11), (14, 15), (18, 18), (22, 23), (26, 26)]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        px = fr.load()

        for b_idx, (y0, y1) in enumerate(bands):
            # Subtle 1px horizontal water-puddle undulation on alternating phases
            sway_val = math.sin(ang - b_idx * 0.95)
            dx = 1 if sway_val > 0.62 else (-1 if sway_val < -0.62 else 0)

            for y in range(y0, y1 + 1):
                for x in range(W):
                    c0 = opx[x, y]
                    if c0[3] != 255:
                        continue
                    hx = rgba_to_hex(c0)
                    base_i = ramp_idx[hx]

                    # Propagating puddle ripple brightness modulation
                    ripple = math.sin(ang * 1.0 - b_idx * 0.85 + x * 0.18)
                    shift = 1 if ripple > 0.38 else (-1 if ripple < -0.42 else 0)
                    ni = max(0, min(len(cyan_ramp) - 1, base_i + shift))
                    nx = max(1, min(W - 2, x + dx))
                    px[nx, y] = hex_to_rgba(cyan_ramp[ni])

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [10] cyberpunk_city__cp-v1-decal-refl-pink (32x32, 8f)
# ---------------------------------------------------------------------------
def anim_decal_refl_pink(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    pink_ramp = [
        "#492c68",  # 0 deepest violet puddle
        "#603a82",  # 1 dark plum
        "#7a4b9e",  # 2 muted orchid
        "#b828ce",  # 3 rich purple-magenta
        "#e43ef2",  # 4 vivid magenta
        "#ff6eff",  # 5 hot neon pink
        "#ffaaff",  # 6 pale pink-white specular
    ]
    ramp_idx = {hx: i for i, hx in enumerate(pink_ramp)}

    bands = [(2, 3), (6, 7), (10, 11), (14, 15), (18, 19), (22, 22)]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        # Counter-phased relative to cyan decal so paired street puddles shimmer organically
        ang = 2.0 * math.pi * t
        fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        px = fr.load()

        for b_idx, (y0, y1) in enumerate(bands):
            sway_val = math.sin(ang + b_idx * 1.05)
            dx = -1 if sway_val > 0.62 else (1 if sway_val < -0.62 else 0)

            for y in range(y0, y1 + 1):
                for x in range(W):
                    c0 = opx[x, y]
                    if c0[3] != 255:
                        continue
                    hx = rgba_to_hex(c0)
                    base_i = ramp_idx[hx]

                    ripple = math.sin(ang - b_idx * 0.9 - x * 0.18 + 1.1)
                    shift = 1 if ripple > 0.38 else (-1 if ripple < -0.42 else 0)
                    ni = max(0, min(len(pink_ramp) - 1, base_i + shift))
                    nx = max(1, min(W - 2, x + dx))
                    px[nx, y] = hex_to_rgba(pink_ramp[ni])

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [11] cyberpunk_city__cp-v1-door-club-neon (32x32, 8f)
# ---------------------------------------------------------------------------
def anim_door_club_neon(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Ordered perimeter path of Outer Magenta Neon Arch:
    # Left leg up (x=2, y=28..6) -> Top bar (x=3..28, y=6) -> Right leg down (x=29, y=6..28)
    outer_arch = (
        [(2, y) for y in range(28, 5, -1)]
        + [(x, 6) for x in range(3, 29)]
        + [(29, y) for y in range(6, 29)]
    )
    L_out = len(outer_arch)  # 72 px

    # Ordered perimeter path of Inner Cyan Neon Arch:
    # Left leg up (x=4, y=28..8) -> Top bar (x=5..26, y=8) -> Right leg down (x=27, y=8..28)
    inner_arch = (
        [(4, y) for y in range(28, 7, -1)]
        + [(x, 8) for x in range(5, 27)]
        + [(27, y) for y in range(8, 29)]
    )
    L_in = len(inner_arch)  # 64 px

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Twin Clockwise Chaser Comets along Outer Magenta Neon Arch
        step_out = int(round(t * L_out))
        for idx, (ax, ay) in enumerate(outer_arch):
            ph = (idx - step_out) % (L_out // 2)  # period 36px (2 comets)
            if ph in (0, 1, 2):
                px[ax, ay] = hex_to_rgba("#ffaaff")
            elif ph < 18:
                px[ax, ay] = hex_to_rgba("#ff6eff")
            elif ph < 30:
                px[ax, ay] = hex_to_rgba("#e43ef2")
            else:
                px[ax, ay] = hex_to_rgba("#8684ac" if ph == 35 else "#4e4c72")

        # 2) Counter-Clockwise Club Bass Pulse along Inner Cyan Arch
        step_in = int(round(t * L_in))
        for idx, (cx, cy) in enumerate(inner_arch):
            ph = (idx + step_in) % (L_in // 2)  # period 32px
            if ph in (0, 1, 2):
                px[cx, cy] = hex_to_rgba("#8684ac")
            elif ph < 16:
                px[cx, cy] = hex_to_rgba("#689cd0")
            elif ph < 27:
                px[cx, cy] = hex_to_rgba("#4274b0")
            else:
                px[cx, cy] = hex_to_rgba("#2c3549")

        # 3) Bottom Threshold Magenta Floor Marquee Dashes (y=30, x=2..29)
        # Preserve 1px dark spacers at x=4, 7, 10, 13, 16, 19, 22, 25, 28
        for x in range(2, 30):
            if rgba_to_hex(opx[x, 30]) == "#e43ef2":
                seg = (x - 2) // 3
                ph_m = (seg - f) % 5
                if ph_m == 0:
                    px[x, 30] = hex_to_rgba("#ffaaff")
                elif ph_m in (1, 2):
                    px[x, 30] = hex_to_rgba("#ff6eff")
                elif ph_m == 3:
                    px[x, 30] = hex_to_rgba("#e43ef2")
                else:
                    px[x, 30] = hex_to_rgba("#4e4c72")

        # 4) Warm Gold/Amber Push-Plates on Double Doors (x=11..13 & x=18..20, y=19..20)
        beat = math.sin(ang * 2.0)
        if beat > 0.4:
            glint_dx = f % 3
            px[11 + glint_dx, 20] = hex_to_rgba("#f1cd41")
            px[18 + glint_dx, 20] = hex_to_rgba("#f1cd41")
        elif beat < -0.4:
            px[12, 19] = hex_to_rgba("#d65d22")
            px[19, 19] = hex_to_rgba("#d65d22")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [12] cyberpunk_city__cp-v1-in-arcade-cabinet-pair (32x48, 8f)
# ---------------------------------------------------------------------------
def anim_arcade_cabinet_pair(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Left CRT (x=6..11, y=19..22): Pink cyber-shooter (ship dodges & fires white laser!)
    left_ship_y = {1: 20, 2: 19, 3: 19, 4: 20, 5: 21, 6: 21, 7: 20}
    left_shots = {
        1: [(9, 20)],
        2: [(10, 20), (8, 19)],
        3: [(11, 20), (9, 19)],
        4: [(10, 19), (8, 20)],
        5: [(11, 19), (9, 20), (8, 21)],
        6: [(10, 20), (9, 21)],
        7: [(11, 20), (10, 21)],
    }

    # Right CRT (x=20..25, y=19..22): Cyan cyber-pong/breakout (paddle + bouncing energy orb!)
    right_orb = {
        1: (22, 19),
        2: (23, 20),
        3: (24, 21),
        4: (23, 22),
        5: (22, 21),
        6: (21, 20),
        7: (22, 20),
    }

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # 1) Top Neon Marquee Headers (y=12..14, Left x=4..13, Right x=18..27)
        sweep_l = 5 + (f % 8)
        sweep_r = 26 - (f % 8)
        for x in range(5, 13):
            px[x, 13] = hex_to_rgba("#ff6eff" if x == sweep_l else "#ecf2ff")
            px[x, 12] = hex_to_rgba("#ff6eff" if abs(x - sweep_l) <= 1 else "#e43ef2")
            px[x, 14] = hex_to_rgba("#ff6eff" if abs(x - sweep_l) <= 1 else "#e43ef2")
        for x in range(19, 27):
            px[x, 13] = hex_to_rgba("#4dd4ec" if x == sweep_r else "#ecf2ff")
            px[x, 12] = hex_to_rgba("#4dd4ec" if abs(x - sweep_r) <= 1 else "#29acca")
            px[x, 14] = hex_to_rgba("#4dd4ec" if abs(x - sweep_r) <= 1 else "#29acca")

        # 2) Left CRT Gameplay (x=6..11, y=19..22)
        scan_l = 19 + (f % 4)
        for y in range(19, 23):
            for x in range(6, 12):
                px[x, y] = hex_to_rgba("#e43ef2" if y == scan_l else "#ff6eff")
        # Enemy target on right edge & yellow player ship + laser shots
        px[11, 19 + ((f // 2) % 3)] = hex_to_rgba("#dc2c46")
        px[7, left_ship_y[f]] = hex_to_rgba("#f1cd41")
        for sx, sy in left_shots[f]:
            px[sx, sy] = hex_to_rgba("#ecf2ff")

        # 3) Right CRT Gameplay (x=20..25, y=19..22)
        scan_r = 22 - (f % 4)
        for y in range(19, 23):
            for x in range(20, 26):
                px[x, y] = hex_to_rgba("#29acca" if y == scan_r else "#4dd4ec")
        # Brick row shimmer on x=25 & bouncing yellow orb + white paddle
        px[25, 19] = px[25, 21] = hex_to_rgba("#ecf2ff" if f % 2 == 0 else "#29acca")
        ox, oy = right_orb[f]
        px[20, max(19, min(22, oy))] = hex_to_rgba("#ecf2ff")
        px[ox, oy] = hex_to_rgba("#f1cd41")

        # 4) Arcade Control Panel Attract-Mode Buttons (y=28..29) & Coin Slots (y=38)
        # Left buttons: (6,28) red, (10,28) gold, (12,29) cyan
        # Right buttons: (20,28) red, (24,28) gold, (26,29) cyan
        btn_cycle = f % 3
        px[6, 28] = hex_to_rgba("#ecf2ff" if btn_cycle == 0 else "#dc2c46")
        px[10, 28] = hex_to_rgba("#f1cd41" if btn_cycle == 1 else "#d4a926")
        px[12, 29] = hex_to_rgba("#4dd4ec" if btn_cycle == 2 else "#29acca")

        px[20, 28] = hex_to_rgba("#ecf2ff" if btn_cycle == 2 else "#dc2c46")
        px[24, 28] = hex_to_rgba("#f1cd41" if btn_cycle == 0 else "#d4a926")
        px[26, 29] = hex_to_rgba("#4dd4ec" if btn_cycle == 1 else "#29acca")

        # Coin-return orange slots pulse gently at y=38
        if f in (3, 4):
            px[7, 38] = px[10, 38] = hex_to_rgba("#f1cd41")
        elif f in (6, 7):
            px[21, 38] = px[24, 38] = hex_to_rgba("#f1cd41")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [13] cyberpunk_city__cp-v1-in-biomonitor-console (32x32, 8f)
# ---------------------------------------------------------------------------
def anim_biomonitor_console(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Exact 14-column ECG waveform from orig (x=6..19) — two 7-column QRS complexes!
    # x=6:13, 7:13, 8:12, 9:15, 10:10, 11:14, 12:13, 13:13, 14:13, 15:11, 16:15, 17:12, 18:13, 19:13
    ecg_ys = [13, 13, 12, 15, 10, 14, 13, 13, 13, 11, 15, 12, 13, 13]
    # Add x=20 (in orig: (19,13),(20,13) — wait let's check x=6..20: 15 columns!)
    # Let's extract exact orig ECG y per column x=6..20 directly from opx so zero guesswork!
    orig_ecg = []
    for x in range(6, 21):
        ys = [y for y in range(10, 16) if rgba_to_hex(opx[x, y]) == "#4dd4ec"]
        orig_ecg.append(ys[0] if ys else 13)
    L_ecg = len(orig_ecg)  # 15 columns

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Clear ECG screen region (x=6..20, y=10..15) to #0c1430 & draw scrolling ECG + sweep cursor
        for y in range(10, 16):
            for x in range(6, 21):
                px[x, y] = hex_to_rgba("#0c1430")

        # Scroll leftward + bright phosphor sweep head moving left-to-right across x=6..20
        shift = (f * 2) % L_ecg
        cursor_i = int(round(t * L_ecg)) % L_ecg
        for i in range(L_ecg):
            x = 6 + i
            y = orig_ecg[(i + shift) % L_ecg]
            dist_behind = (cursor_i - i) % L_ecg
            if dist_behind == 0:
                px[x, y] = hex_to_rgba("#c8daf5")  # bright phosphor write-beam head
            elif dist_behind == L_ecg - 1:
                px[x, y] = hex_to_rgba("#29acca")  # phosphor fade just ahead of erase bar
            else:
                px[x, y] = hex_to_rgba("#4dd4ec")

        # 2) Right Vital Readouts: Magenta BPM box (x=22..24, y=10..11) & Amber SpO2 box (x=22..24, y=14..15)
        # Pulse on QRS beat (f in (1, 2, 5, 6))
        for x in range(22, 25):
            if f in (2, 6):
                px[x, 10] = hex_to_rgba("#c8daf5" if x == 23 else "#e43ef2")
                px[x, 11] = hex_to_rgba("#e43ef2")
            elif f in (4, 7) and x == 24:
                px[x, 10] = px[x, 11] = hex_to_rgba("#383658")

            # Amber bar level meter oscillation
            bar_w = 3 if f in (1, 2, 3, 5, 6) else 2
            if (x - 22) < bar_w:
                px[x, 14] = hex_to_rgba("#c8daf5" if (f == 3 and x == 23) else "#d4a926")
                px[x, 15] = hex_to_rgba("#d4a926")
            else:
                px[x, 14] = px[x, 15] = hex_to_rgba("#252340")

        # 3) Console Deck Cyan Telemetry LEDs (y=21, x=7, 10, 13, 16, 19, 22) & Red Beat LED (24, 20)
        led_xs = [7, 10, 13, 16, 19, 22]
        active_idx = f % len(led_xs)
        for idx, lx in enumerate(led_xs):
            if idx == active_idx:
                px[lx, 21] = hex_to_rgba("#c8daf5")
            elif idx == (active_idx - 1) % len(led_xs):
                px[lx, 21] = hex_to_rgba("#4dd4ec")
            else:
                px[lx, 21] = hex_to_rgba("#29acca")

        # Red heartbeat sync LED at (24, 20)
        if f in (2, 6):
            px[24, 20] = hex_to_rgba("#c8daf5")
        elif f in (4, 7):
            px[24, 20] = hex_to_rgba("#383658")
        else:
            px[24, 20] = hex_to_rgba("#dc2c46")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [14] cyberpunk_city__cp-v1-in-blade-server-rack (32x48, 8f)
# ---------------------------------------------------------------------------
def anim_blade_server_rack(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    blade_ys = [16, 20, 24, 28, 32, 36, 40]  # 7 server blades

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        fr = orig.copy()
        px = fr.load()

        # 1) Top Dark Telemetry LCD Screen (x=9..22, y=6..9) — sleek cyan/green load bar & scan pulse
        bar_len = 3 + int(round(7.0 * (0.5 + 0.5 * math.sin(2.0 * math.pi * t))))
        for x in range(10, 22):
            pos = x - 10
            if pos < bar_len:
                px[x, 7] = hex_to_rgba("#4dd4ec" if pos == bar_len - 1 else "#29acca")
            if pos < max(2, 10 - bar_len):
                px[x, 8] = hex_to_rgba("#3ec24b")

        # 2) Cascading Full-Duplex Packet Activity across All 7 Server Blades
        for b_idx, by in enumerate(blade_ys):
            # Left cyan link LED (x=8): downward waterfall wave
            ph_down = (b_idx - f) % 7
            if ph_down == 0:
                px[8, by] = hex_to_rgba("#4dd4ec")
                px[9, by] = hex_to_rgba("#29acca")  # subtle crisp halo on blade face
            elif ph_down in (1, 2):
                px[8, by] = hex_to_rgba("#29acca")
            elif ph_down == 4:
                px[8, by] = hex_to_rgba("#383658")
            else:
                px[8, by] = hex_to_rgba("#4dd4ec")

            # Middle status LED (x=10): green (#3ec24b) / amber (#d65d22) load cycle
            orig_mid = rgba_to_hex(opx[10, by])
            ph_mid = (b_idx + f * 2) % 8
            if orig_mid == "#3ec24b":
                px[10, by] = hex_to_rgba("#4dd4ec" if ph_mid == 0 else ("#252340" if ph_mid == 4 else "#3ec24b"))
            else:
                px[10, by] = hex_to_rgba("#3ec24b" if ph_mid == 2 else ("#252340" if ph_mid == 6 else "#d65d22"))

            # Right network activity LED (x=12): upward return-bus wave
            ph_up = (b_idx + f) % 7
            if ph_up == 0:
                px[12, by] = hex_to_rgba("#4dd4ec")
            elif ph_up == 3:
                px[12, by] = hex_to_rgba("#252340")
            else:
                px[12, by] = hex_to_rgba("#29acca")

            # Drive bay optical bus read head inside dark slot (x=16..23, y=by)
            head_x = 16 + ((f + b_idx * 2) % 8)
            if (b_idx + f) % 2 == 0:
                px[head_x, by] = hex_to_rgba("#4dd4ec" if ph_down == 0 else "#29acca")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [15] sf_station__sf-beacon (16x16, 12f)
# ---------------------------------------------------------------------------
def anim_sf_beacon(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Collect circular orange lens pixels (y=3..7, x=5..10) & metal top-deck pixels (y=1..9, x=1..14)
    lens_hexes = {"#ffffff", "#f09a40", "#b85a1c"}
    deck_hexes = {"#a3b4cb", "#8396b2", "#667896", "#4f5f7a"}

    lens_pts = []
    deck_pts = []
    for y in range(1, 10):
        for x in range(1, 15):
            hx = rgba_to_hex(opx[x, y])
            if hx in lens_hexes:
                lens_pts.append((x, y))
            elif hx in deck_hexes:
                deck_pts.append((x, y, hx))

    # In orig (f=0), specular #ffffff is at (6,4),(7,4),(6,5) -> angle ~ -2.35 rad (upper-left)
    base_theta = -2.35

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        beam_theta = base_theta + 2.0 * math.pi * t
        hx_dir = math.cos(beam_theta)
        hy_dir = math.sin(beam_theta)

        fr = orig.copy()
        px = fr.load()

        # 1) Orbiting hotspot & shadow inside the circular orange dome (center 7.5, 5.0)
        spot_x = 7.5 + 1.35 * hx_dir
        spot_y = 5.0 + 1.15 * hy_dir
        for x, y in lens_pts:
            d = math.hypot(x - spot_x, y - spot_y)
            if d < 1.35:
                px[x, y] = hex_to_rgba("#ffffff")
            elif d < 2.25:
                px[x, y] = hex_to_rgba("#d9bc2c")
            elif d < 3.45:
                px[x, y] = hex_to_rgba("#f09a40")
            else:
                px[x, y] = hex_to_rgba("#b85a1c")

        # 2) Directional rotating amber light cast across the surrounding steel top deck
        for x, y, dhx in deck_pts:
            vx = x - 7.5
            vy = y - 5.0
            vlen = max(0.001, math.hypot(vx, vy))
            align = (vx * hx_dir + vy * hy_dir) / vlen
            if align > 0.72 and vlen < 6.2:
                px[x, y] = hex_to_rgba("#d9bc2c" if vlen < 4.5 else "#a3b4cb")
            elif align < -0.65 and dhx == "#8396b2":
                px[x, y] = hex_to_rgba("#667896")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [16] sf_station__sf-c-street-bench-neon (32x16, 8f)
# ---------------------------------------------------------------------------
def anim_sf_bench_neon(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Underglow ramp (dim -> white-hot)
    tube_ramp = ["#5490a8", "#86b8c8", "#a4dcc0", "#c4e0e4", "#fcfaf4"]
    spill_ramp = ["#20706c", "#346a86", "#3c9888", "#6cbca0", "#86b8c8", "#a4dcc0"]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Under-seat Full-Width Mint-Cyan Neon Tube (y=11, x=4..27) & Ground Spill (y=12..13)
        for x in range(4, 28):
            # Smooth outward symmetrical wave + gentle traveling shimmer
            dist_c = abs(x - 15.5)
            wave = math.cos(dist_c * 0.52 - ang)
            idx_t = max(0, min(4, int(round(2.4 + 2.1 * wave))))
            px[x, 11] = hex_to_rgba(tube_ramp[idx_t])

            # Row 12 cyan/mint underglow cast (skip center support strut x=15..16 if #20706c -> keep slightly dimmer)
            if x in (15, 16):
                px[x, 12] = hex_to_rgba("#3c9888" if wave > 0.3 else "#20706c")
            else:
                idx_s = max(0, min(5, int(round(2.7 + 2.2 * wave))))
                px[x, 12] = hex_to_rgba(spill_ramp[idx_s])

            # Row 13 floor grille reflection (#162a4a, #1c3068, #346a86)
            hx13 = rgba_to_hex(opx[x, 13])
            if hx13 in ("#1c3068", "#162a4a"):
                if wave > 0.55 and x % 2 == 0:
                    px[x, 13] = hex_to_rgba("#346a86")
                elif wave < -0.35:
                    px[x, 13] = hex_to_rgba("#162a4a")
                else:
                    px[x, 13] = hex_to_rgba("#1c3068")

        # 2) Side Armrest Neon Caps ((2,8),(3,8) and (28,8),(29,8))
        arm_pulse = -math.cos(ang)  # counter-phased to center underglow
        if arm_pulse > 0.35:
            px[2, 8] = px[29, 8] = hex_to_rgba("#fcfaf4")
            px[3, 8] = px[28, 8] = hex_to_rgba("#a4dcc0")
        elif arm_pulse < -0.35:
            px[2, 8] = px[29, 8] = hex_to_rgba("#86b8c8")
            px[3, 8] = px[28, 8] = hex_to_rgba("#20706c")
        else:
            px[2, 8] = hex_to_rgba("#c4e0e4")
            px[3, 8] = px[28, 8] = hex_to_rgba("#3c9888")
            px[29, 8] = hex_to_rgba("#86b8c8")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [17] sf_station__sf-c-street-neon-bars-wall (32x16, 8f)
# ---------------------------------------------------------------------------
def anim_sf_neon_bars_wall(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    cyan_top = ["#3c9888", "#86b8c8", "#a4dcc0", "#c4e0e4", "#fcfaf4"]
    cyan_bot = ["#0c2a34", "#3c9888", "#86b8c8", "#a4dcc0"]

    pink_top = ["#c47088", "#e09aa8", "#f4c8cc", "#fcfaf4"]
    pink_bot = ["#4a2028", "#8e2a30", "#c47088", "#e09aa8"]

    gold_top = ["#e8a448", "#f6cc7c", "#f8eca0", "#fcfaf4"]
    gold_bot = ["#d07a2c", "#e8a448", "#f6cc7c", "#f8eca0"]

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Top Cyan/Mint Neon Tube (y=5..6, x=5..26, bracket at x=19) — flows left-to-right
        for x in range(5, 27):
            if x == 19:
                continue  # preserve physical mounting clamp
            w1 = math.sin(x * 0.45 - ang)
            px[x, 5] = hex_to_rgba(cyan_top[max(0, min(4, int(round(2.3 + 2.0 * w1))))])
            px[x, 6] = hex_to_rgba(cyan_bot[max(0, min(3, int(round(1.7 + 1.4 * w1))))])

        # 2) Middle Rose/Crimson Neon Tube (y=8..9, x=5..26, bracket at x=11) — flows right-to-left
        for x in range(5, 27):
            if x == 11:
                continue  # preserve physical mounting clamp
            w2 = math.sin(x * 0.45 + ang + 1.2)
            px[x, 8] = hex_to_rgba(pink_top[max(0, min(3, int(round(1.6 + 1.6 * w2))))])
            px[x, 9] = hex_to_rgba(pink_bot[max(0, min(3, int(round(1.7 + 1.4 * w2))))])

        # 3) Bottom Gold/Amber Neon Tube (y=11..12, x=5..26, bracket at x=16) — outward harmonic pulse
        for x in range(5, 27):
            if x == 16:
                continue  # preserve physical mounting clamp
            w3 = math.cos((x - 15.5) * 0.42 - ang)
            px[x, 11] = hex_to_rgba(gold_top[max(0, min(3, int(round(1.7 + 1.6 * w3))))])
            px[x, 12] = hex_to_rgba(gold_bot[max(0, min(3, int(round(1.6 + 1.4 * w3))))])

        # Subtle metal housing top-bevel glint shift (y=2, x=5..26)
        if f in (2, 3, 6):
            px[7, 2] = hex_to_rgba("#fcfaf4" if f == 2 else "#a8aeb0")
            px[24, 2] = hex_to_rgba("#fcfaf4" if f == 6 else "#484a58")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [18] sf_station__sf-holo-table (32x32, 8f)
# ---------------------------------------------------------------------------
def anim_sf_holo_table(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    holo_hexes = {"#12687e", "#2cb0cc", "#a0ecf6", "#ffffff"}
    holo_ramp = ["#12687e", "#2cb0cc", "#a0ecf6", "#ffffff"]

    # Collect floating planet + ring hologram pixels (y=0..9, x=6..25 where color in holo_hexes)
    planet_pixels = []
    for y in range(0, 10):
        for x in range(6, 26):
            c = opx[x, y]
            if c[3] == 255 and rgba_to_hex(c) in holo_hexes:
                planet_pixels.append((x, y, rgba_to_hex(c)))

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Clear floating hologram planet region & restore occluded tabletop back-rim at y=8..9
        for y in range(0, 8):
            for x in range(6, 26):
                px[x, y] = (0, 0, 0, 0)
        for x in range(12, 20):
            px[x, 8] = hex_to_rgba("#1c2230")  # table back outline
        for x in range(14, 18):
            px[x, 9] = hex_to_rgba("#8396b2")  # table top rim bevel

        # 1px hologram levitation on f=2, 3, 4 (clamping y=0 top cap cleanly) + orbital ring/planet spin
        dy = -1 if f in (2, 3, 4) else 0
        ring_orb_x = 15.5 + 8.5 * math.sin(ang)
        ring_front = math.cos(ang)  # >0 when moonlet sweeps across front ring

        for x, y, hx0 in planet_pixels:
            ny = y + dy
            if ny < 0:
                continue  # top 4px cap softly clips at y=0 while whole sphere & ring rise 1px

            is_ring = (4 <= y <= 6) and (x <= 10 or x >= 21 or y == 5)
            if is_ring:
                # Orbiting bright data packet / moonlet along the planetary ring
                d_orb = abs(x - ring_orb_x)
                if d_orb < 1.5 and (ring_front > -0.15 or y == 5):
                    col = hex_to_rgba("#ffffff")
                elif d_orb < 3.2 and y == 5:
                    col = hex_to_rgba("#a0ecf6")
                else:
                    col = hex_to_rgba(hx0)
            else:
                # Preserve 3D spherical lighting while sweeping a holographic scanband + continent meridian
                scan_y = 8.0 - 8.0 * t
                lon_wave = math.sin((x - 15.5) * 0.75 + (y - 4.0) * 0.25 - ang)
                base_i = holo_ramp.index(hx0)
                if abs(y - scan_y) < 0.85 and x < 19:
                    ni = min(3, base_i + 1)
                elif lon_wave > 0.68 and 12 <= x <= 18 and 1 <= y <= 7:
                    ni = min(3, base_i + 1)
                elif lon_wave < -0.68 and 12 <= x <= 18 and 1 <= y <= 7:
                    ni = max(0, base_i - 1)
                else:
                    ni = base_i
                col = hex_to_rgba(holo_ramp[ni])

            px[x, ny] = col

        # Ensure top silhouette stays round when dy == -1
        if dy == -1:
            for x in range(14, 18):
                px[x, 0] = hex_to_rgba("#2cb0cc")

        # 2) Central Tabletop Projector Emitter Radial Pulse (x=10..21, y=13..17)
        for y in range(13, 18):
            for x in range(10, 22):
                hx0 = rgba_to_hex(opx[x, y])
                if hx0 in holo_hexes:
                    dist = math.hypot((x - 15.5) * 0.65, (y - 15.0) * 1.35)
                    pulse = math.cos(dist * 1.6 - ang)
                    val = 2.8 - dist * 0.75 + 0.85 * pulse
                    idx = max(0, min(3, int(round(val))))
                    px[x, y] = hex_to_rgba(holo_ramp[idx])

        # 3) Pedestal Base Cyan Neon Strip Wave (x=7..24, y=27)
        for x in range(7, 25):
            ph = (x - f * 2) % 18
            if ph in (0, 1, 2):
                px[x, 27] = hex_to_rgba("#ffffff")
            elif ph < 11:
                px[x, 27] = hex_to_rgba("#a0ecf6")
            elif ph < 15:
                px[x, 27] = hex_to_rgba("#2cb0cc")
            else:
                px[x, 27] = hex_to_rgba("#12687e")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# [19] sf_station__sf-med-scanner (32x32, 8f)
# ---------------------------------------------------------------------------
def anim_sf_med_scanner(orig: Image.Image, N: int) -> list[Image.Image]:
    W, H = orig.size
    opx = orig.load()

    # Ordered octagonal cyan gantry ring coordinates (clockwise around bore center (15.5, 16.0))
    ring_pts = []
    for y in range(9, 23):
        for x in range(8, 24):
            if rgba_to_hex(opx[x, y]) == "#2cb0cc":
                theta = math.atan2(y - 16.0, x - 15.5)
                ring_pts.append((theta, x, y))
    ring_pts.sort(key=lambda item: item[0])

    frames = [orig.copy()]
    for f in range(1, N):
        t = f / N
        ang = 2.0 * math.pi * t
        fr = orig.copy()
        px = fr.load()

        # 1) Twin Opposing Diagnostic Sensors Orbiting the Cyan Bore Ring
        L_ring = len(ring_pts)
        step = int(round(t * L_ring))
        for idx, (_, rx, ry) in enumerate(ring_pts):
            ph = (idx - step) % (L_ring // 2)
            if ph in (0, 1):
                px[rx, ry] = hex_to_rgba("#a0ecf6")
            elif ph == (L_ring // 4):
                px[rx, ry] = hex_to_rgba("#3b475e")
            else:
                px[rx, ry] = hex_to_rgba("#2cb0cc")

        # 2) Horizontal Cyan Medical Laser Sweep across the Patient Bed (x=11..20, y=18..27)
        # Sweeps smoothly down & back across the bed surface without touching outer housing!
        laser_y = int(round(22.5 - 4.5 * math.cos(ang)))  # ranges 18..27 across f=1..7
        for y in range(18, 28):
            if abs(y - laser_y) == 0:
                for x in range(11, 21):
                    px[x, y] = hex_to_rgba("#a0ecf6" if 12 <= x <= 18 else "#2cb0cc")
            elif abs(y - laser_y) == 1:
                for x in range(11, 21):
                    px[x, y] = hex_to_rgba("#2cb0cc" if x == 20 else "#a0ecf6")

        # Bore interior ambient glow when laser sweeps near bore throat (y=14..16, x=11..20)
        if laser_y <= 20:
            for x in range(12, 20):
                px[x, 14] = hex_to_rgba("#2e384c")

        # 3) Top Overhead Progress Bar (x=10..21, y=4) synced with scan cycle
        prog_x = 10 + int(round(11.0 * (0.5 - 0.5 * math.cos(ang))))
        for x in range(10, 22):
            if abs(x - prog_x) <= 2:
                px[x, 4] = hex_to_rgba("#a0ecf6")
            elif x <= prog_x:
                px[x, 4] = hex_to_rgba("#2cb0cc")
            else:
                px[x, 4] = hex_to_rgba("#3b475e")

        # 4) Left Amber Status LED (x=3..4, y=14) & Right Cyan Status LED (x=27..28, y=14)
        px[27, 14] = px[28, 14] = hex_to_rgba("#a0ecf6" if f in (2, 3, 6) else "#2cb0cc")
        if f == 4:
            px[3, 14] = px[4, 14] = hex_to_rgba("#59626f")
        elif f in (1, 5):
            px[3, 14] = hex_to_rgba("#c3cad2")
            px[4, 14] = hex_to_rgba("#f09a40")

        frames.append(fr)
    return frames


# ---------------------------------------------------------------------------
# Dispatcher & Safety Sanitizer
# ---------------------------------------------------------------------------
HANDLERS = {
    "wasteland_ruins__wl-wash-line": anim_wl_wash_line,
    "cyberpunk_city__cp-v1-prop-delivery-drone-pad": anim_delivery_drone_pad,
    "cyberpunk_city__cp-v1-prop-spinner-police-r": anim_spinner_police_r,
    "sf_station__sf-airlock": anim_sf_airlock,
    "sf_station__sf-pod-car": anim_sf_pod_car,
    "cyberpunk_city__cp-v1-prop-maglev-car": anim_maglev_car,
    "wasteland_ruins__wl-ogv2-radio-beacon-mast": anim_radio_beacon_mast,
    "cyberpunk_city__cp-v1-in-noodle-broth-boiler": anim_noodle_broth_boiler,
    "cyberpunk_city__cp-v1-bld-subway-neon-entrance": anim_subway_neon_entrance,
    "cyberpunk_city__cp-v1-decal-refl-cyan": anim_decal_refl_cyan,
    "cyberpunk_city__cp-v1-decal-refl-pink": anim_decal_refl_pink,
    "cyberpunk_city__cp-v1-door-club-neon": anim_door_club_neon,
    "cyberpunk_city__cp-v1-in-arcade-cabinet-pair": anim_arcade_cabinet_pair,
    "cyberpunk_city__cp-v1-in-biomonitor-console": anim_biomonitor_console,
    "cyberpunk_city__cp-v1-in-blade-server-rack": anim_blade_server_rack,
    "sf_station__sf-beacon": anim_sf_beacon,
    "sf_station__sf-c-street-bench-neon": anim_sf_bench_neon,
    "sf_station__sf-c-street-neon-bars-wall": anim_sf_neon_bars_wall,
    "sf_station__sf-holo-table": anim_sf_holo_table,
    "sf_station__sf-med-scanner": anim_sf_med_scanner,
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
