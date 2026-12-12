import math
import os
import pathlib
import random
import sys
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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img: Image.Image, y: int, x0: int, x1: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put_px(img, x, y, col)


def draw_copper_kettledrum_blank() -> Image.Image:
    """32x32 px: A new copper kettledrum stands on three splayed iron feet,
    with a taut cream hide top and four dark straps descending over its hemispherical front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cream = PAL["cream"]
    copper = PAL["orange"]
    strap = PAL["darkwood"]
    iron = PAL["steel"]
    shd = PAL["asphalt"]

    # 1. Soft opaque contact shadow under drum belly and three splayed feet
    for y in range(26, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 12.2
            dy = (y - 28.2) / 2.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put_px(img, x, y, shd[1] if d2 < 0.55 else shd[2])
    hspan(img, 28, 2, 6, shd[2])
    hspan(img, 29, 2, 5, shd[1])
    hspan(img, 28, 25, 29, shd[2])
    hspan(img, 29, 26, 29, shd[1])
    hspan(img, 30, 13, 18, shd[2])
    hspan(img, 30, 14, 17, shd[1])

    # 2. Hemispherical new copper bowl (cx=15.5, cy=9.0, rx=12.6, ry=16.2)
    bowl_mask = set()
    for y in range(8, 26):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.6
            dy = (y - 9.0) / 16.2
            if dx * dx + dy * dy <= 1.0:
                bowl_mask.add((x, y))

    lx, ly, lz = -0.52, -0.46, 0.72
    for (x, y) in bowl_mask:
        is_edge = False
        for nx_off, ny_off in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + nx_off, y + ny_off)
            if nb[1] >= 9 and nb not in bowl_mask:
                is_edge = True
                break
        if is_edge:
            put_px(img, x, y, copper[0])
            continue

        nx = (x - 15.5) / 12.6
        ny = (y - 9.5) / 16.0
        nz = math.sqrt(max(0.02, 1.0 - min(0.98, nx * nx + ny * ny)))
        ndotl = nx * lx + ny * ly + nz * lz

        spec_dist = (x - 9.2) ** 2 + ((y - 16.0) * 0.85) ** 2
        if spec_dist <= 3.2:
            col = copper[5]
        elif ndotl > 0.75 or spec_dist <= 10.5:
            col = copper[4]
        elif ndotl > 0.47:
            col = copper[3]
        elif ndotl > 0.18:
            col = copper[2]
        else:
            # Subtle metallic bounce highlight just inside right outline
            if nx > 0.76 and y < 20:
                col = copper[2]
            else:
                col = copper[1]
        put_px(img, x, y, col)

    # 3. Four dark leather straps descending over the hemispherical front
    # Meridians at angles -49, -16, +16, +49 degrees following 3D sphere curvature
    for idx, phi_deg in enumerate((-49.0, -16.0, 16.0, 49.0)):
        phi = math.radians(phi_deg)
        pts_by_y = {}
        for step in range(40):
            lat = math.radians(10.0 + (54.0 * step / 39.0))
            sy = int(round(9.0 + 15.8 * math.sin(lat)))
            rx_lat = 11.9 * math.cos(lat)
            sx = 15.5 + rx_lat * math.sin(phi)
            x_left = int(math.floor(sx - 0.35))
            pts_by_y[sy] = x_left

        ys = sorted(pts_by_y.keys())
        for sy in ys:
            xl = pts_by_y[sy]
            xr = xl + 1
            if (xl, sy) not in bowl_mask or (xr, sy) not in bowl_mask:
                continue
            if sy == ys[-1]:
                put_px(img, xl, sy, strap[0])
                put_px(img, xr, sy, strap[0])
            else:
                if idx == 0:
                    c_lit = strap[4] if sy < 17 else strap[3]
                    c_shd = strap[1]
                elif idx == 1:
                    c_lit = strap[4] if sy < 18 else strap[3]
                    c_shd = strap[0]
                elif idx == 2:
                    c_lit = strap[3] if sy < 17 else strap[2]
                    c_shd = strap[0]
                else:
                    c_lit = strap[2]
                    c_shd = strap[0]
                put_px(img, xl, sy, c_lit)
                put_px(img, xr, sy, c_shd)

    # 4. Three splayed wrought-iron feet mounted to lower kettle bowl
    # Left splayed iron foot
    left_rows = [
        (20, 7, 8, [iron[0], iron[3]]),
        (21, 6, 8, [iron[0], iron[4], iron[0]]),
        (22, 6, 8, [iron[0], iron[3], iron[1]]),
        (23, 5, 7, [iron[0], iron[3], iron[0]]),
        (24, 4, 6, [iron[0], iron[3], iron[1]]),
        (25, 4, 6, [iron[0], iron[2], iron[0]]),
        (26, 3, 5, [iron[0], iron[3], iron[0]]),
        (27, 2, 5, [iron[0], iron[4], iron[2], iron[0]]),
        (28, 2, 5, [iron[0], iron[0], iron[0], iron[0]]),
    ]
    for y, x0, x1, cols in left_rows:
        for i, x in enumerate(range(x0, x1 + 1)):
            put_px(img, x, y, cols[i])

    # Right splayed iron foot
    right_rows = [
        (20, 23, 24, [iron[2], iron[0]]),
        (21, 23, 25, [iron[0], iron[3], iron[0]]),
        (22, 23, 25, [iron[1], iron[2], iron[0]]),
        (23, 24, 26, [iron[0], iron[2], iron[0]]),
        (24, 25, 27, [iron[1], iron[2], iron[0]]),
        (25, 25, 27, [iron[0], iron[1], iron[0]]),
        (26, 26, 28, [iron[0], iron[2], iron[0]]),
        (27, 26, 29, [iron[0], iron[2], iron[3], iron[0]]),
        (28, 26, 29, [iron[0], iron[0], iron[0], iron[0]]),
    ]
    for y, x0, x1, cols in right_rows:
        for i, x in enumerate(range(x0, x1 + 1)):
            put_px(img, x, y, cols[i])

    # Front-center splayed iron foot
    center_rows = [
        (24, 14, 17, [iron[0], iron[3], iron[2], iron[0]]),
        (25, 14, 17, [iron[0], iron[4], iron[1], iron[0]]),
        (26, 14, 17, [iron[0], iron[3], iron[1], iron[0]]),
        (27, 14, 17, [iron[0], iron[3], iron[2], iron[0]]),
        (28, 13, 18, [iron[0], iron[4], iron[3], iron[2], iron[1], iron[0]]),
        (29, 13, 18, [iron[0], iron[0], iron[0], iron[0], iron[0], iron[0]]),
    ]
    for y, x0, x1, cols in center_rows:
        for i, x in enumerate(range(x0, x1 + 1)):
            put_px(img, x, y, cols[i])

    # 5. Taut cream hide top + wrapped hide collar overlapping the upper rim
    top_mask = set()
    collar_mask = set()
    for y in range(2, 16):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.6
            dy_top = (y - 7.1) / 5.0
            if dx * dx + dy_top * dy_top <= 1.0:
                top_mask.add((x, y))
            if abs(dx) <= 1.0:
                y_front_edge = 7.1 + 5.0 * math.sqrt(max(0.0, 1.0 - dx * dx))
                if 7.0 <= y <= y_front_edge + 2.15:
                    collar_mask.add((x, y))

    hide_mask = top_mask | collar_mask
    for (x, y) in hide_mask:
        # Outer boundary against transparent background or lower collar edge over copper
        out_top = any(
            (x + ox, y + oy) not in hide_mask and (y + oy) < 9
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        side_out = (x - 1, y) not in hide_mask or (x + 1, y) not in hide_mask
        bot_out = (x, y + 1) not in hide_mask and y >= 8

        if out_top or side_out or bot_out:
            put_px(img, x, y, cream[0])
            continue

        dx = (x - 15.5) / 12.6
        y_front_crest = 7.1 + 5.0 * math.sqrt(max(0.0, 1.0 - dx * dx))

        if (x, y) in top_mask and y < y_front_crest - 0.7:
            # Flat taut cream drumhead plane
            d_light = ((x - 11.2) / 12.5) ** 2 + ((y - 5.2) / 4.6) ** 2
            if d_light < 0.16:
                col = cream[6]
            elif d_light < 0.56:
                col = cream[5]
            elif d_light < 1.08:
                col = cream[4]
            else:
                col = cream[3]
        elif abs(y - y_front_crest + 0.3) <= 0.75:
            # Stretched hide rim ridge catching top-left light
            if x <= 14:
                col = cream[6]
            elif x <= 21:
                col = cream[5]
            else:
                col = cream[4]
        else:
            # Vertical wrapped hide skirt above bottom cream[0] border
            if x <= 10:
                col = cream[4]
            elif x <= 19:
                col = cream[3]
            else:
                col = cream[2]
        put_px(img, x, y, col)

    # Small dark strap loop notches biting slightly onto the lower hide collar edge
    for lx in (6, 12, 19, 25):
        for sy in range(11, 15):
            if (lx, sy) in hide_mask and (lx, sy + 1) not in hide_mask:
                put_px(img, lx, sy, strap[0])
                if (lx + 1, sy) in hide_mask and lx < 25:
                    put_px(img, lx + 1, sy, strap[2] if lx < 16 else strap[1])
                break

    # Unused draw variable kept clean
    _ = draw
    return img


def draw_giant_brass_padbolt() -> Image.Image:
    """32x16 px: A platter-sized brass coat button lies tilted against a wood chip,
    exposing four square sewing holes in its domed top and a thick rolled front edge."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    brass = PAL["yellow"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cavity = PAL["darkwood"]
    shd = PAL["asphalt"]

    # 1. Ground contact shadow under low front-left button edge and wood chip
    hspan(img, 14, 4, 21, shd[2])
    hspan(img, 14, 6, 18, shd[1])
    hspan(img, 15, 7, 16, shd[2])
    hspan(img, 13, 17, 28, shd[2])
    hspan(img, 13, 18, 26, shd[1])
    hspan(img, 12, 18, 29, shd[2])
    hspan(img, 12, 19, 26, shd[1])

    # 2. Splintered wood chip wedged beneath and projecting right of the button
    chip_rows = {
        3: (21, 25, "outline"),
        4: (20, 28, "top"),
        5: (19, 29, "top"),
        6: (19, 28, "top"),
        7: (19, 30, "top"),
        8: (19, 29, "ridge"),
        9: (19, 29, "front"),
        10: (19, 28, "front"),
        11: (20, 27, "front"),
        12: (21, 26, "outline"),
    }
    chip_mask = set()
    for cy, (x0, x1, _) in chip_rows.items():
        for cx in range(x0, x1 + 1):
            chip_mask.add((cx, cy))

    for (cx, cy) in chip_mask:
        _, _, zone = chip_rows[cy]
        is_border = any(
            (cx + ox, cy + oy) not in chip_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border or zone == "outline":
            put_px(img, cx, cy, wood[0])
        elif zone == "top":
            if cx <= 23:
                col = wood[2] if cy >= 7 else wood[3]
            elif (cx + cy) % 4 == 0:
                col = cedar[5]
            elif cy == 5 or cx <= 26:
                col = wood[6]
            else:
                col = wood[5]
            put_px(img, cx, cy, col)
        elif zone == "ridge":
            col = wood[2] if cx <= 23 else (wood[6] if cx <= 26 else wood[5])
            put_px(img, cx, cy, col)
        else:
            if cx <= 23:
                col = wood[1]
            elif cy == 9:
                col = wood[4] if cx % 2 == 0 else wood[3]
            else:
                col = wood[2] if cx <= 26 else wood[1]
            put_px(img, cx, cy, col)

    # 3. Platter-sized brass coat button tilted upward toward right onto wood chip
    btn_mask = set()
    top_info = {}
    for x in range(2, 26):
        dx = (x - 13.5) / 11.6
        if abs(dx) > 1.0:
            continue
        cy_x = 5.65 - 0.13 * (x - 13.5)
        span = math.sqrt(max(0.0, 1.0 - dx * dx))
        half_h = 4.35 * span
        y_top = cy_x - half_h
        y_front = cy_x + half_h
        thick = 2.0 + 2.0 * span
        y_bot = y_front + thick
        top_info[x] = (cy_x, half_h, y_top, y_front, y_bot)
        for y in range(1, 15):
            if y_top - 0.35 <= y <= y_bot + 0.15:
                btn_mask.add((x, y))

    for (x, y) in btn_mask:
        is_outline = any(
            (x + ox, y + oy) not in btn_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            put_px(img, x, y, brass[0])
            continue

        cy_x, half_h, y_top, y_front, y_bot = top_info[x]
        dx = (x - 13.5) / 11.6

        if y > y_front - 0.35:
            # Thick rolled front edge
            vf = (y - (y_front - 0.2)) / max(1.0, y_bot - y_front + 0.2)
            if vf < 0.28:
                # Top rounded crest of thick rolled front edge
                if x <= 12:
                    col = brass[5]
                elif x <= 19:
                    col = brass[4]
                else:
                    col = brass[3]
            elif vf < 0.58:
                if x <= 10:
                    col = brass[4]
                elif x <= 18:
                    col = brass[3]
                else:
                    col = brass[2]
            elif vf < 0.82:
                if x <= 9:
                    col = brass[3]
                elif x <= 18:
                    col = brass[2]
                else:
                    col = brass[1]
            else:
                col = brass[2] if 7 <= x <= 12 else brass[1]
            put_px(img, x, y, col)
        else:
            # Top plane: rolled back/side rim, subtle circular channel, convex domed center
            dy = (y - cy_x) / 4.35
            r_norm = math.sqrt(dx * dx + dy * dy)
            if r_norm >= 0.80:
                col = brass[4] if x <= 15 else brass[3]
            elif r_norm >= 0.67:
                # Recessed rim channel separating rolled edge from domed center
                col = brass[2] if (x <= 15 and y <= cy_x) else (brass[2] if x <= 18 else brass[1])
            else:
                # Convex domed brass top lit from top-left
                d_dome = ((x - 9.0) / 8.5) ** 2 + ((y - (cy_x - 1.0)) / 3.2) ** 2
                if d_dome < 0.20:
                    col = brass[5]
                elif d_dome < 0.85:
                    col = brass[4]
                elif d_dome < 1.85:
                    col = brass[3]
                else:
                    col = brass[2]
            put_px(img, x, y, col)

    # 4. Four crisp 2x2 square sewing holes in the domed top (following rightward tilt)
    holes = [
        (10, 4, True),   # Top-left square hole
        (15, 3, False),  # Top-right square hole (1px higher due to tilt)
        (10, 7, True),   # Bottom-left square hole
        (15, 6, False),  # Bottom-right square hole (1px higher due to tilt)
    ]
    for hx, hy, is_left in holes:
        # Top pixels show dark brass inner thickness; bottom pixels show deep through-hole shadow
        put_px(img, hx, hy, brass[0])
        put_px(img, hx + 1, hy, brass[0])
        put_px(img, hx, hy + 1, cavity[0])
        put_px(img, hx + 1, hy + 1, cavity[0])
        # Punched square rim highlight on bottom-right edge catching top-left light
        glint = brass[5] if is_left else brass[4]
        put_px(img, hx + 2, hy + 1, glint)
        put_px(img, hx + 1, hy + 2, brass[4])

    _ = draw
    return img


def draw_smiths_kneeling_mat() -> Image.Image:
    """32x16 px: A thick russet apron lies folded into a kneeling pad,
    with its narrow bib projecting from the back and two broad leather layers visible at the front."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    russet = PAL["aka"]
    tie = PAL["cha"]
    iron = PAL["steel"]
    shd = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the kneeling pad, bib, and tucked strap
    hspan(img, 15, 3, 29, shd[2])
    hspan(img, 15, 5, 27, shd[1])
    hspan(img, 14, 28, 30, shd[2])
    put_px(img, 9, 4, shd[2])
    put_px(img, 22, 4, shd[2])

    # 2. Small tucked neck-loop leather strap peeking beside the narrow back bib
    put_px(img, 8, 2, tie[0])
    put_px(img, 9, 2, tie[3])
    put_px(img, 10, 2, tie[2])
    put_px(img, 7, 3, tie[0])
    put_px(img, 8, 3, tie[2])
    put_px(img, 9, 3, tie[0])
    put_px(img, 8, 4, tie[0])

    # 3. Narrow apron bib projecting from the back (x=10..21, y=1..4)
    hspan(img, 1, 11, 20, russet[0])
    put_px(img, 10, 2, russet[0])
    hspan(img, 2, 11, 15, russet[4])
    hspan(img, 2, 16, 20, russet[3])
    put_px(img, 21, 2, russet[0])
    # Two small metal corner grommets on the apron bib
    put_px(img, 12, 2, iron[4])
    put_px(img, 19, 2, iron[3])

    put_px(img, 10, 3, russet[0])
    hspan(img, 3, 11, 15, russet[3])
    hspan(img, 3, 16, 20, russet[2])
    put_px(img, 21, 3, russet[0])

    # Step shadow where bib tucks behind the thick folded pad
    put_px(img, 10, 4, russet[0])
    hspan(img, 4, 11, 20, russet[1])
    put_px(img, 21, 4, russet[0])

    # 4. Small folded waist-tie tail peeking out at right side (x=28..30, y=11..13)
    put_px(img, 28, 11, tie[0])
    put_px(img, 29, 11, tie[0])
    put_px(img, 28, 12, tie[3])
    put_px(img, 29, 12, tie[4])
    put_px(img, 30, 12, tie[0])
    put_px(img, 28, 13, tie[0])
    put_px(img, 29, 13, tie[0])

    # 5. Thick folded russet kneeling pad: top plane (y=4..8)
    # Rear border of the broad folded pad (stepping up in front of narrow bib)
    hspan(img, 4, 5, 10, russet[0])
    hspan(img, 4, 11, 20, russet[0])
    hspan(img, 4, 21, 26, russet[0])

    # y=5: back-top ridge catching top-left light
    hspan(img, 5, 3, 4, russet[0])
    hspan(img, 5, 5, 13, russet[5])
    hspan(img, 5, 6, 9, russet[6])
    hspan(img, 5, 14, 21, russet[4])
    hspan(img, 5, 22, 25, russet[3])
    hspan(img, 5, 26, 27, russet[0])

    # y=6: cushioned top plane with subtle left & right knee-wear hollows
    put_px(img, 2, 6, russet[0])
    hspan(img, 6, 3, 4, russet[5])
    hspan(img, 6, 5, 8, russet[4])
    hspan(img, 6, 9, 12, russet[3])   # Left knee hollow upper shade
    hspan(img, 6, 13, 17, russet[4])  # Soft center crown
    hspan(img, 6, 18, 21, russet[2])  # Right knee hollow upper shade
    hspan(img, 6, 22, 26, russet[3])
    put_px(img, 27, 6, russet[2])
    put_px(img, 28, 6, russet[0])

    # y=7: lower half of cushioned top plane
    put_px(img, 2, 7, russet[0])
    hspan(img, 7, 3, 4, russet[5])
    hspan(img, 7, 5, 15, russet[4])
    put_px(img, 10, 7, russet[5])     # Lit lower rim of left knee hollow
    put_px(img, 11, 7, russet[5])
    hspan(img, 7, 16, 25, russet[3])
    put_px(img, 19, 7, russet[4])     # Lit lower rim of right knee hollow
    put_px(img, 20, 7, russet[4])
    hspan(img, 7, 26, 27, russet[2])
    put_px(img, 28, 7, russet[0])

    # 6. Front face: UPPER broad leather layer (y=8..10)
    # y=8: rounded front crest of upper leather layer
    put_px(img, 2, 8, russet[0])
    hspan(img, 8, 3, 4, russet[5])
    hspan(img, 8, 5, 11, russet[6])
    hspan(img, 8, 12, 19, russet[5])
    hspan(img, 8, 20, 25, russet[4])
    hspan(img, 8, 26, 27, russet[3])
    put_px(img, 28, 8, russet[0])

    # y=9: upper leather layer thick vertical front face
    put_px(img, 2, 9, russet[0])
    hspan(img, 9, 3, 13, russet[4])
    hspan(img, 9, 14, 21, russet[3])
    hspan(img, 9, 22, 27, russet[2])
    put_px(img, 28, 9, russet[0])

    # y=10: upper leather layer lower bevel
    put_px(img, 2, 10, russet[0])
    hspan(img, 10, 3, 12, russet[3])
    hspan(img, 10, 13, 20, russet[2])
    hspan(img, 10, 21, 26, russet[1])
    put_px(img, 27, 10, russet[0])

    # 7. Deep horizontal fold seam (y=11) + left continuous thick C-fold loop
    put_px(img, 2, 11, russet[0])
    put_px(img, 3, 11, russet[3])     # Continuous curved C-fold on left side
    put_px(img, 4, 11, russet[1])     # Inner fold pinch
    hspan(img, 11, 5, 27, russet[0])  # Crisp separation shadow between the two layers

    # 8. Front face: LOWER broad leather layer (y=12..14)
    # y=12: projecting top lip of lower leather layer catching top-left light
    put_px(img, 2, 12, russet[0])
    hspan(img, 12, 3, 4, russet[4])
    hspan(img, 12, 5, 12, russet[5])
    hspan(img, 12, 13, 20, russet[4])
    hspan(img, 12, 21, 26, russet[3])
    put_px(img, 27, 12, russet[2])
    put_px(img, 28, 12, russet[0])

    # y=13: lower leather layer thick vertical front face
    put_px(img, 3, 13, russet[0])
    hspan(img, 13, 4, 12, russet[3])
    hspan(img, 13, 13, 21, russet[2])
    hspan(img, 13, 22, 27, russet[1])
    put_px(img, 28, 13, russet[0])

    # y=14: dark russet bottom outline of lower leather layer
    hspan(img, 14, 4, 27, russet[0])

    _ = draw
    return img


def validate_sprite(sprite_id: str, img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-copper-kettledrum-blank", (32, 32), draw_copper_kettledrum_blank()),
        ("fa-giant-brass-padbolt", (32, 16), draw_giant_brass_padbolt()),
        ("fa-smiths-kneeling-mat", (32, 16), draw_smiths_kneeling_mat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()