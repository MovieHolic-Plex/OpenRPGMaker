import math
import os
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def is_outline(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def rotated_ellipse_dist(x: float, y: float, cx: float, cy: float, a: float, b: float, deg: float) -> float:
    rad = math.radians(deg)
    ca, sa = math.cos(rad), math.sin(rad)
    dx, dy = x - cx, y - cy
    u = dx * ca + dy * sa
    v = -dx * sa + dy * ca
    return math.sqrt((u / a) ** 2 + (v / b) ** 2)


def draw_desert_bread_oven_pot() -> Image.Image:
    """32x32 3/4 top-down wide terracotta clay pot oven with plain sides and two flatbreads inside."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    rng = random.Random(4101)

    brick = PAL["brick"]
    soil = PAL["soil"]
    ink = PAL["ink"]
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    asphalt = PAL["asphalt"]

    cx = 15.5

    # 1. Soft opaque contact shadow on the ground (shifted slightly down-right)
    for y in range(23, 31):
        for x in range(4, 29):
            d = math.sqrt(((x - 16.3) / 10.6) ** 2 + ((y - 26.2) / 3.9) ** 2)
            if d <= 0.84:
                px[x, y] = asphalt[0]
            elif d <= 1.0:
                px[x, y] = asphalt[1]

    # 2. Wide rounded clay pot body via 3/4 foreshortened revolution slices (plain exterior, no vents/bands)
    def pot_radius(z: float) -> float:
        return 9.1 + 4.5 * math.sin(math.pi * (z ** 0.72) * 0.83)

    def pot_yc(z: float) -> float:
        return 24.8 - 15.8 * z

    def pot_k(z: float) -> float:
        return 0.44 + 0.04 * z

    pot_surface: dict[tuple[int, int], tuple[float, float, float, float]] = {}
    steps = 160
    dz = 1.0 / steps
    for i in range(steps + 1):
        z = i * dz
        r = pot_radius(z)
        r_next = pot_radius(min(1.0, z + 0.01))
        dr_dz = (r_next - r) / 0.01
        yc = pot_yc(z)
        k = pot_k(z)
        ry = r * k
        for y in range(2, 30):
            if abs(y - yc) > ry + 0.5:
                continue
            for x in range(1, 31):
                dx = (x - cx) / r
                dy = (y - yc) / ry
                if dx * dx + dy * dy <= 1.0:
                    # Painter's overwrite: higher slices and front-facing arcs cover behind
                    prev = pot_surface.get((x, y))
                    if prev is None or y >= yc - 0.3 or z >= prev[0]:
                        nx = max(-1.0, min(1.0, dx))
                        ny = math.sqrt(max(0.0, 1.0 - nx * nx))
                        nz = -dr_dz * 0.055
                        n_len = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
                        pot_surface[(x, y)] = (z, nx / n_len, ny / n_len, nz / n_len)

    # Ensure top rim outer ellipse is cleanly included in pot mask
    rim_cy = 9.0
    rim_rx, rim_ry = 11.4, 5.45
    for y in range(3, 16):
        for x in range(3, 29):
            if ((x - cx) / rim_rx) ** 2 + ((y - rim_cy) / rim_ry) ** 2 <= 1.0:
                if (x, y) not in pot_surface:
                    nx = (x - cx) / rim_rx
                    pot_surface[(x, y)] = (1.0, nx, 0.3, 0.85)

    pot_mask = set(pot_surface.keys())

    # Light direction from top-left-front
    lx, ly, lz = -0.60, 0.42, 0.68

    # Shade plain terracotta pot exterior
    for (x, y), (z, nx, ny, nz) in pot_surface.items():
        if is_outline(pot_mask, x, y):
            px[x, y] = brick[0]
            continue

        dot = nx * lx + ny * ly + nz * lz
        # Subtle potter's clay grain without forming bands
        grain = (rng.random() - 0.5) * 0.09 + 0.03 * math.sin(y * 1.7 + x * 0.4)
        val = dot + grain

        # Slight earthy darkening right along bottom base edge
        if y >= 27 and val < 0.35:
            val -= 0.14

        if val > 0.60 and z > 0.35:
            col = brick[6]
        elif val > 0.38:
            col = brick[5]
        elif val > 0.14:
            col = brick[4]
        elif val > -0.10:
            col = brick[3]
        elif val > -0.32:
            col = brick[2]
        else:
            col = brick[1]

        px[x, y] = col

    # Small dry-clay specular highlight on upper-left shoulder
    for hx, hy in ((6, 14), (7, 14), (7, 15), (8, 15), (6, 15)):
        if (hx, hy) in pot_mask and not is_outline(pot_mask, hx, hy):
            px[hx, hy] = brick[6]

    # Subtle dusty desert soil flecks near base
    for sx, sy in ((9, 26), (10, 27), (14, 27), (19, 27)):
        if (sx, sy) in pot_mask and not is_outline(pot_mask, sx, sy):
            px[sx, sy] = soil[2] if sx < 15 else soil[1]

    # 3. Rolled clay mouth rim & open round mouth
    mouth_cy = 9.15
    mouth_rx, mouth_ry = 9.0, 4.15

    mouth_mask: set[tuple[int, int]] = set()
    lip_mask: set[tuple[int, int]] = set()
    for y in range(3, 16):
        for x in range(3, 29):
            d_outer = ((x - cx) / rim_rx) ** 2 + ((y - rim_cy) / rim_ry) ** 2
            d_inner = ((x - cx) / mouth_rx) ** 2 + ((y - mouth_cy) / mouth_ry) ** 2
            if d_inner <= 1.0:
                mouth_mask.add((x, y))
            elif d_outer <= 1.0:
                lip_mask.add((x, y))

    # Shade rolled terracotta top lip smoothly into exterior (no dark neck band)
    for (x, y) in lip_mask:
        if is_outline(pot_mask, x, y):
            px[x, y] = brick[0]
            continue
        ang_l = -((x - cx) / rim_rx) * 0.58 - ((y - rim_cy) / rim_ry) * 0.48
        if ang_l > 0.32:
            px[x, y] = brick[6]
        elif ang_l > 0.08:
            px[x, y] = brick[5]
        elif ang_l > -0.18:
            px[x, y] = brick[4]
        elif ang_l > -0.42:
            px[x, y] = brick[3]
        else:
            px[x, y] = brick[2]

    # 4. Dark curved inner oven wall
    for (x, y) in mouth_mask:
        # 1px inner mouth rim bevel
        touches_lip = any((x + dx, y + dy) not in mouth_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        u = (x - cx) / mouth_rx
        v = (y - mouth_cy) / mouth_ry
        if touches_lip:
            # Top-left overhang casts deep shadow; lower-right inner lip catches light
            if u + v < -0.05:
                px[x, y] = brick[0]
            elif u + v < 0.55:
                px[x, y] = brick[1]
            else:
                px[x, y] = brick[2]
            continue

        # Interior curved wall: left/top-left under overhang is dark soot, back-right catches top-left light
        wall_light = u * 0.62 - v * 0.25
        if v > 0.52:
            # Deep bottom pit soot
            px[x, y] = ink[0] if u < 0.2 else soil[0]
        elif wall_light < -0.25:
            px[x, y] = ink[0]
        elif wall_light < 0.08:
            px[x, y] = brick[0]
        elif wall_light < 0.42:
            px[x, y] = soil[1]
        else:
            px[x, y] = brick[1]

    # 5. Two oval flatbreads stuck asymmetrically to the dark inner wall (12 o'clock & 3 o'clock, zero eye symmetry)
    inner_clip_rx, inner_clip_ry = 8.3, 3.55
    breads = [
        # (cx_b, cy_b, a, b, angle_deg, blister_coords)
        (13.7, 7.25, 3.15, 1.55, 6.0, {(13, 7): cedar[3], (15, 7): cedar[2], (12, 8): cedar[4]}),
        (19.6, 9.65, 2.75, 1.58, 30.0, {(19, 9): cedar[2], (20, 10): cedar[3], (18, 10): cedar[4]}),
    ]

    for bcx, bcy, ba, bb, bang, blisters in breads:
        for y in range(5, 14):
            for x in range(7, 25):
                # Clip inside inner rim bevel
                if ((x - cx) / inner_clip_rx) ** 2 + ((y - mouth_cy) / inner_clip_ry) ** 2 > 1.0:
                    continue
                d = rotated_ellipse_dist(x, y, bcx, bcy, ba, bb, bang)
                if d <= 1.0:
                    if (x, y) in blisters and d < 0.82:
                        px[x, y] = blisters[(x, y)]
                    elif d > 0.76:
                        # Toasted outer edge adhered against hot clay
                        if (x - bcx) + (y - bcy) < 0:
                            px[x, y] = cream[3]
                        else:
                            px[x, y] = cedar[3]
                    else:
                        shade = (x - bcx) * 0.22 + (y - bcy) * 0.35
                        if shade < -0.35:
                            px[x, y] = cream[6]
                        elif shade < 0.25:
                            px[x, y] = cream[5]
                        else:
                            px[x, y] = cream[4]

    return img


def draw_striped_market_tambourine() -> Image.Image:
    """32x32 3/4 top-down round tambourine lying flat on a low wooden stand with striped hide and rim jingle discs."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    maple = PAL["maple"]
    red = PAL["red"]
    teal = PAL["teal"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]

    cx = 15.5

    # 1. Opaque ground contact shadow under the low wooden stand
    for x in range(5, 28):
        px[x, 28] = asphalt[0] if 7 <= x <= 25 else asphalt[1]
    for x in range(6, 28):
        if 6 <= x <= 10 or 22 <= x <= 27:
            px[x, 29] = asphalt[1]
    for y in range(26, 28):
        for x in range(10, 22):
            px[x, y] = asphalt[0]

    # 2. Low wooden stand (sturdy rectangular 3/4 plinth with flat front rail and two wide square block feet)
    stand_mask: set[tuple[int, int]] = set()
    # Perspective tabletop corners visible beneath the round tambourine
    for y in range(19, 23):
        inset = (22 - y + 1) // 2
        xl = 5 + inset
        xr = 26 - inset
        for x in range(xl, xr + 1):
            stand_mask.add((x, y))

    # Front horizontal rail (y = 23..25)
    for y in range(23, 26):
        for x in range(5, 27):
            stand_mask.add((x, y))

    # Two sturdy 5px-wide rectangular wooden block feet (y = 26..28)
    for y in range(26, 29):
        for x in range(5, 10):
            stand_mask.add((x, y))
        for x in range(22, 27):
            stand_mask.add((x, y))

    # Tambourine geometric parameters for stand contact-shadow calculation
    tamb_cy = 10.0
    tamb_rx, tamb_ry = 12.5, 4.95
    rim_h = 6.0

    def tamb_bottom_y(x_val: float) -> float:
        u = (x_val - cx) / tamb_rx
        if abs(u) > 1.0:
            return -1.0
        return tamb_cy + tamb_ry * math.sqrt(max(0.0, 1.0 - u * u)) + rim_h

    for (x, y) in stand_mask:
        if is_outline(stand_mask, x, y):
            px[x, y] = wood[0]
            continue

        tb = tamb_bottom_y(x)
        near_drum = tb > 0 and (y - tb) <= 1.35

        if y <= 22:
            # Top horizontal wooden stand corners
            if near_drum:
                px[x, y] = wood[1]
            elif x < 16:
                px[x, y] = wood[6] if x <= 8 else wood[5]
            else:
                px[x, y] = wood[4] if x <= 23 else wood[3]
        elif y == 23:
            # Front top bevel of wooden stand
            if near_drum:
                px[x, y] = wood[2]
            elif x < 13:
                px[x, y] = wood[5]
            elif x < 21:
                px[x, y] = wood[4]
            else:
                px[x, y] = wood[3]
        elif y in (24, 25):
            # Front wooden apron with subtle horizontal wood grain
            if x < 11:
                col = wood[5] if (y == 24 and 7 <= x <= 9) else wood[4]
            elif x < 20:
                col = wood[2] if (y == 25 and 14 <= x <= 17) else wood[3]
            else:
                col = wood[2] if x < 24 else wood[1]
            px[x, y] = col
        else:
            # Square block feet (y = 26..27 interior)
            if x < 10:
                px[x, y] = wood[4] if x == 6 else wood[3]
            else:
                px[x, y] = wood[2] if x < 25 else wood[1]

    # 3. Round tambourine lying flat on the stand (top plane + cylindrical wooden rim)
    tamb_top_mask: set[tuple[int, int]] = set()
    tamb_wall_mask: set[tuple[int, int]] = set()

    for x in range(3, 29):
        u = (x - cx) / tamb_rx
        if abs(u) > 1.0:
            continue
        dy = tamb_ry * math.sqrt(max(0.0, 1.0 - u * u))
        y_top_min = tamb_cy - dy
        y_top_max = tamb_cy + dy
        y_wall_max = y_top_max + rim_h
        for y in range(4, 23):
            if y_top_min <= y <= y_top_max:
                tamb_top_mask.add((x, y))
            elif y_top_max < y <= y_wall_max:
                tamb_wall_mask.add((x, y))

    tamb_mask = tamb_top_mask | tamb_wall_mask

    # Shade cylindrical painted red-wood rim front wall
    for (x, y) in tamb_wall_mask:
        if is_outline(tamb_mask, x, y):
            px[x, y] = maple[0]
            continue

        nx = (x - cx) / tamb_rx
        u = nx
        y_crest = tamb_cy + tamb_ry * math.sqrt(max(0.0, 1.0 - u * u))
        v_wall = (y - y_crest) / rim_h

        if -0.72 <= nx <= -0.22:
            col = maple[5] if v_wall < 0.45 else maple[4]
        elif nx < -0.72:
            col = maple[3]
        elif -0.22 < nx <= 0.18:
            col = maple[4] if v_wall < 0.3 else maple[3]
        elif 0.18 < nx <= 0.58:
            col = maple[2]
        else:
            col = maple[1]
        px[x, y] = col

    # 4. Recessed metal/brass jingle discs set into 5 slots around the wooden rim (flush, zero claws)
    # Angles: 162, 126, 90 (front center), 54, 18 degrees
    slot_specs = [
        (4, 5, 13),    # far-left side slot
        (7, 10, 16),   # mid-left slot
        (14, 17, 17),  # front-center slot
        (21, 24, 16),  # mid-right slot
        (26, 27, 13),  # far-right side slot
    ]
    for x0, x1, y0 in slot_specs:
        is_right = x0 > 18
        for sy_off in range(3):
            y = y0 + sy_off
            for x in range(x0, x1 + 1):
                if (x, y) not in tamb_wall_mask or is_outline(tamb_mask, x, y):
                    continue
                is_slot_end = (x == x0 or x == x1) and (x1 - x0 >= 3)
                if sy_off == 0:
                    # Upper recessed cavity + top brass jingle glint
                    if is_slot_end:
                        px[x, y] = wood[0]
                    else:
                        px[x, y] = yellow[4] if is_right else yellow[5]
                elif sy_off == 1:
                    # Main gleaming horizontal brass jingle disc
                    if x == x0:
                        px[x, y] = yellow[4] if is_right else yellow[5]
                    elif x == x1:
                        px[x, y] = yellow[2]
                    else:
                        px[x, y] = yellow[3] if is_right else yellow[4]
                else:
                    # Lower paired brass jingle disc & dark slot base
                    if is_slot_end:
                        px[x, y] = wood[0]
                    else:
                        px[x, y] = yellow[2] if is_right else yellow[3]

    # 5. Top rim wooden bezel & pale stretched hide face with painted stripes
    hide_cy = 10.05
    hide_rx, hide_ry = 10.75, 4.0

    for (x, y) in tamb_top_mask:
        if is_outline(tamb_mask, x, y):
            px[x, y] = maple[0]
            continue

        hu = (x - cx) / hide_rx
        hv = (y - hide_cy) / hide_ry
        hd = math.sqrt(hu * hu + hv * hv)

        if hd > 1.0:
            # Top hoop bezel of the wooden rim
            rim_l = -((x - cx) / tamb_rx) * 0.6 - ((y - tamb_cy) / tamb_ry) * 0.5
            if rim_l > 0.35:
                px[x, y] = red[5]
            elif rim_l > 0.05:
                px[x, y] = maple[5]
            elif rim_l > -0.25:
                px[x, y] = maple[4]
            else:
                px[x, y] = maple[3]
            continue

        # Stretched pale hide lighting (top-left bright to bottom-right warm shade)
        light_t = hu * 0.55 + hv * 0.45
        edge_bevel = hd > 0.86

        # Diagonal painted market stripes across the pale hide face
        s = (x - cx) * 0.58 - (y - hide_cy) * 1.15
        abs_s = abs(s)

        if abs_s <= 1.32:
            # Center bold crimson stripe
            if edge_bevel or light_t > 0.45:
                px[x, y] = red[2]
            elif light_t < -0.15:
                px[x, y] = red[4]
            else:
                px[x, y] = red[3]
        elif 3.55 <= abs_s <= 5.15:
            # Flanking turquoise market stripes
            if edge_bevel or light_t > 0.45:
                px[x, y] = teal[2]
            elif light_t < -0.15:
                px[x, y] = teal[4]
            else:
                px[x, y] = teal[3]
        elif 7.35 <= abs_s <= 8.35:
            # Outer thin warm ochre accent pinstripes
            if edge_bevel or light_t > 0.35:
                px[x, y] = orange[2]
            else:
                px[x, y] = orange[4] if light_t < -0.1 else orange[3]
        else:
            # Pale taut hide disc
            if edge_bevel:
                px[x, y] = cream[2] if (hu + hv < 0) else cream[3]
            elif light_t < -0.28:
                px[x, y] = cream[6]
            elif light_t < 0.14:
                px[x, y] = cream[5]
            elif light_t < 0.52:
                px[x, y] = cream[4]
            else:
                px[x, y] = cream[3]

    return img


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected size (32, 32), got {img.size}")

    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-desert-bread-oven-pot": draw_desert_bread_oven_pot(),
        "fa-striped-market-tambourine": draw_striped_market_tambourine(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()