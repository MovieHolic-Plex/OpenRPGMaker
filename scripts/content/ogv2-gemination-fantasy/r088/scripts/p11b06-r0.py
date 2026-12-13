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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_split_pitch_keg() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    coolwhite = PAL["coolwhite"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    mat_grid = [["" for _ in range(w)] for _ in range(h)]

    def put(x: int, y: int, col: tuple[int, int, int, int], mat: str) -> None:
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = col
            mat_grid[y][x] = mat

    # 1. Ground contact shadow under barrel base
    cx = 13.5
    for y in range(23, 30):
        for x in range(4, 25):
            dx = (x - (cx + 0.8)) / 8.8
            dy = (y - 25.6) / 3.1
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put(x, y, asphalt[0] if d2 < 0.72 else pavement[0], "shadow")

    # 2. Upright 3/4 oak barrel silhouette (union of horizontal elliptical cross-sections)
    y_top_c = 6.0
    y_bot_c = 23.2
    rx_end = 7.6
    ry_end = 3.5
    bulge = 1.8

    inside_barrel = [[False for _ in range(w)] for _ in range(h)]
    slice_t = [[0.0 for _ in range(w)] for _ in range(h)]
    slice_rx = [[rx_end for _ in range(w)] for _ in range(h)]

    steps = 90
    for i in range(steps + 1):
        t = i / steps
        yc = y_top_c + t * (y_bot_c - y_top_c)
        rx = rx_end + bulge * math.sin(math.pi * t)
        ry = ry_end * (rx / rx_end)
        for y in range(max(0, int(yc - ry - 1)), min(h, int(yc + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
                ed = ((x - cx) / rx) ** 2 + ((y - yc) / ry) ** 2
                if ed <= 1.0:
                    inside_barrel[y][x] = True
                    # Front-most / lowest t slice facing viewer wins
                    if y >= yc or not mat_grid[y][x]:
                        slice_t[y][x] = t
                        slice_rx[y][x] = rx

    # Paint barrel front wall & staves
    stave_angles = [-1.02, -0.52, -0.04, 0.46, 0.96]
    for y in range(h):
        for x in range(w):
            if not inside_barrel[y][x]:
                continue
            top_ed = ((x - cx) / rx_end) ** 2 + ((y - y_top_c) / ry_end) ** 2
            if top_ed <= 1.0:
                continue

            rx = slice_rx[y][x]
            nx = max(-1.0, min(1.0, (x - cx) / max(1.0, rx)))
            y_front_top = y_top_c + ry_end * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - cx) / rx_end) ** 2)))
            t_v = max(0.0, min(1.0, (y - y_front_top) / (y_bot_c - y_top_c)))

            # Cylindrical top-left lighting
            if nx < -0.74:
                shade = 3
            elif nx < -0.52:
                shade = 5
            elif nx < -0.12:
                shade = 6 if t_v < 0.52 else 5
            elif nx < 0.24:
                shade = 5 if t_v < 0.42 else 4
            elif nx < 0.56:
                shade = 3
            elif nx < 0.80:
                shade = 2
            else:
                shade = 1

            # Vertical curved stave seams
            theta = math.asin(nx)
            for sa in stave_angles:
                diff = theta - sa
                if abs(diff) < 0.085:
                    shade = max(1, shade - 2)
                    break
                elif 0.085 <= diff < 0.16 and nx < 0.45:
                    shade = min(6, shade + 1)

            # Subtle bottom vertical darkening
            if t_v > 0.86:
                shade = max(1, shade - 1)

            put(x, y, wood[shade], "wood")

    # 3. Three curved iron hoops (middle hoop slipped/tilted toward front-right split)
    hoop_specs = [
        (0.07, 0.00, 2.0),   # Upper chime hoop
        (0.49, 0.11, 2.0),   # Middle loose/tilted hoop
        (0.83, 0.01, 2.1),   # Bottom base hoop
    ]
    for t_base, tilt, thickness in hoop_specs:
        yc_h = y_top_c + t_base * (y_bot_c - y_top_c)
        rx_h = rx_end + bulge * math.sin(math.pi * t_base) + 0.55
        ry_h = ry_end * (rx_h / rx_end)
        for x in range(max(0, int(cx - rx_h - 1)), min(w, int(cx + rx_h + 2))):
            u = (x - cx) / rx_h
            if abs(u) > 1.0:
                continue
            y_curve = yc_h + tilt * (x - cx) + ry_h * math.sqrt(max(0.0, 1.0 - u * u))
            y0 = int(round(y_curve - thickness * 0.45))
            y1 = y0 + int(round(thickness)) - 1
            for yy in range(y0, y1 + 1):
                if yy < int(y_top_c):
                    continue
                is_top_row = (yy == y0)
                if u < -0.78:
                    sc = steel[2]
                elif u < -0.50:
                    sc = steel[5] if is_top_row else steel[4]
                elif u < -0.10:
                    sc = steel[6] if is_top_row else steel[5]
                elif u < 0.30:
                    sc = steel[4] if is_top_row else steel[3]
                elif u < 0.68:
                    sc = steel[2]
                else:
                    sc = steel[1]
                put(x, yy, sc, "steel")

            # Drop shadow directly under iron hoop onto wooden staves
            y_sh = y1 + 1
            if 0 <= y_sh < h and mat_grid[y_sh][x] == "wood":
                cur_c = px[x, y_sh]
                if cur_c in wood:
                    idx = wood.index(cur_c)
                    put(x, y_sh, wood[max(1, idx - 2)], "wood")

        # Iron rivet accent on hoop
        rx_riv = int(round(cx - rx_h * 0.42))
        u_riv = (rx_riv - cx) / rx_h
        ry_riv = int(round(yc_h + tilt * (rx_riv - cx) + ry_h * math.sqrt(max(0.0, 1.0 - u_riv * u_riv))))
        if 0 <= rx_riv < w and 0 <= ry_riv < h:
            put(rx_riv, ry_riv, steel[6], "steel")
            if rx_riv + 1 < w and mat_grid[ry_riv][rx_riv + 1] == "steel":
                put(rx_riv + 1, ry_riv, steel[1], "steel")

    # 4. Top plane: barrel chime, dark pitch inside, and sideways-cocked wooden lid
    for y in range(1, 12):
        for x in range(4, 24):
            ed = ((x - cx) / rx_end) ** 2 + ((y - y_top_c) / ry_end) ** 2
            if ed <= 1.0:
                in_ed = ((x - cx) / (rx_end - 1.5)) ** 2 + ((y - (y_top_c + 0.25)) / (ry_end - 1.0)) ** 2
                if in_ed > 1.0:
                    # Wooden chime ring
                    if y < y_top_c - 0.5:
                        c_col = cedar[5] if x < cx else wood[5]
                    elif x < cx - 2.0:
                        c_col = cedar[5]
                    elif x < cx + 2.0:
                        c_col = wood[5]
                    else:
                        c_col = wood[3]
                    put(x, y, c_col, "wood")
                else:
                    # Dark glossy pitch brimming inside recessed head
                    p_col = kuro[1] if (x + y) % 3 != 0 else ink[0]
                    if y < y_top_c - 0.3:
                        p_col = kuro[0]
                    put(x, y, p_col, "pitch")

    # Wet pitch highlight inside open right side of barrel top
    put(17, 6, kuro[5], "pitch")
    put(16, 6, coolwhite[3], "pitch")

    # Cocked oak lid resting askew over the left/back portion of the barrel head
    lid_cx, lid_cy = 11.7, 5.1
    ang = math.radians(-14.0)
    ca, sa_sin = math.cos(ang), math.sin(ang)
    for y in range(1, 10):
        for x in range(5, 20):
            dx = x - lid_cx
            dy = y - lid_cy
            rx_l = dx * ca + dy * sa_sin
            ry_l = -dx * sa_sin + dy * ca
            ed_l = (rx_l / 4.8) ** 2 + (ry_l / 2.2) ** 2
            if ed_l <= 1.0:
                if ed_l > 0.72 and (ry_l > 0.4 or rx_l > 2.2):
                    # Thick bottom/right edge of cocked lid casting shadow into barrel opening
                    put(x, y, wood[0] if ry_l > 1.1 else wood[2], "wood")
                else:
                    # Lit top planks of cocked lid
                    if abs(ry_l + 0.15) < 0.36:
                        l_col = wood[3]
                    elif rx_l < -1.0:
                        l_col = cedar[5]
                    elif rx_l < 1.8:
                        l_col = wood[6]
                    else:
                        l_col = wood[5]
                    put(x, y, l_col, "wood")

    # 5. Split front stave & splintered wood edges
    for y in range(10, 26):
        x_sp = 15.0 + 0.08 * (y - 10)
        hw = 1.1 + 0.85 * math.sin(math.pi * min(1.0, (y - 9.0) / 14.0))
        xl = int(round(x_sp - hw))
        xr = int(round(x_sp + hw))
        # Left edge shadow, right edge bright splinter catching top-left light
        if 0 <= xl - 1 < w and mat_grid[y][xl - 1] in ("wood", "steel"):
            if mat_grid[y][xl - 1] == "wood":
                put(xl - 1, y, wood[1], "wood")
        if 0 <= xr + 1 < w and mat_grid[y][xr + 1] == "wood" and y % 4 != 2:
            put(xr + 1, y, cedar[5] if y < 19 else wood[6], "wood")

    # 6. Thick glossy black pitch oozing down split stave and pooling on ground
    pitch_mask = [[False for _ in range(w)] for _ in range(h)]

    # Vertical bulging pitch tongue
    for y in range(10, 27):
        t_p = (y - 10.0) / 16.0
        x_sp = 15.1 + 0.12 * (y - 10)
        hw = 1.15 + 1.55 * math.sin(math.pi * min(1.0, t_p * 0.92))
        if y >= 22:
            hw += (y - 21) * 0.42
        for x in range(int(math.floor(x_sp - hw)), int(math.ceil(x_sp + hw)) + 1):
            if 0 <= x < w and abs(x - x_sp) <= hw:
                pitch_mask[y][x] = True

    # Spreading viscous ground pitch pool (union of organic lobes)
    pool_lobes = [
        (16.2, 26.8, 4.8, 2.3),
        (21.2, 27.3, 6.8, 2.6),
        (25.6, 27.9, 3.8, 1.9),
    ]
    for y in range(23, 31):
        for x in range(10, 30):
            for lcx, lcy, lrx, lry in pool_lobes:
                if ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2 <= 1.0:
                    pitch_mask[y][x] = True
                    break

    for y in range(h):
        for x in range(w):
            if not pitch_mask[y][x]:
                continue
            # Deep black pitch body with rounded dark sheen
            if y < 25:
                x_sp = 15.1 + 0.12 * (y - 10)
                dx = x - x_sp
                if dx < -0.4:
                    p_col = kuro[2]
                elif dx < 0.7:
                    p_col = kuro[1]
                else:
                    p_col = ink[0]
            else:
                p_col = kuro[1] if y <= 27 else ink[0]
                if 13 <= x <= 25 and y == 26:
                    p_col = kuro[2]
            put(x, y, p_col, "pitch")

    # Material-specific outer outlines (darkest shade of own ramp, never #000000)
    snap_mat = [row[:] for row in mat_grid]
    outline_map = {
        "wood": wood[0],
        "steel": steel[0],
        "pitch": kuro[0],
    }
    for y in range(h):
        for x in range(w):
            m = snap_mat[y][x]
            if m not in outline_map:
                continue
            is_edge = False
            for nx_i, ny_i in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx_i < w and 0 <= ny_i < h) or snap_mat[ny_i][nx_i] in ("", "shadow"):
                    is_edge = True
                    break
            if is_edge:
                px[x, y] = outline_map[m]

    # Pitch-to-wood/steel border darkening so black pitch tongue stands out crisply
    for y in range(10, 28):
        for x in range(10, 29):
            if snap_mat[y][x] == "pitch":
                for nx_i, ny_i in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx_i < w and 0 <= ny_i < h and snap_mat[ny_i][nx_i] in ("wood", "steel"):
                        px[x, y] = kuro[0]
                        break

    # Crisp liquid specular highlights on glossy pitch tongue and ground pool
    gloss_bright = [
        (14, 13), (14, 14), (15, 18), (15, 19), (15, 23),
        (14, 26), (15, 26), (19, 26), (20, 26), (21, 26), (25, 27),
    ]
    gloss_mid = [
        (14, 12), (14, 15), (15, 17), (15, 20), (15, 22), (15, 24),
        (13, 26), (16, 26), (18, 26), (22, 26), (24, 27), (26, 27),
        (17, 28), (18, 28), (22, 28),
    ]
    for gx, gy in gloss_mid:
        if 0 <= gx < w and 0 <= gy < h and snap_mat[gy][gx] == "pitch":
            px[gx, gy] = kuro[5]
    for gx, gy in gloss_bright:
        if 0 <= gx < w and 0 <= gy < h and snap_mat[gy][gx] == "pitch":
            px[gx, gy] = coolwhite[4]

    return img


def draw_cargo_lamp_shades() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    mat_grid = [["" for _ in range(w)] for _ in range(h)]

    def put(x: int, y: int, col: tuple[int, int, int, int], mat: str) -> None:
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = col
            mat_grid[y][x] = mat

    # 1. Soft opaque contact shadow under the wooden crate
    for x in range(3, 31):
        put(x, 29, asphalt[0] if 4 <= x <= 29 else pavement[0], "shadow")
    for y in range(26, 29):
        put(30, y, pavement[0], "shadow")
    put(4, 30, pavement[0], "shadow")
    for x in range(5, 29):
        put(x, 30, asphalt[0] if 6 <= x <= 27 else pavement[0], "shadow")

    # 2. 3/4 Top-down wooden shipping crate / low cradle (x=2..29, y=13..28)
    # Top plane of crate (y=13..20): open shipping cradle bed + wooden side/back walls
    for y in range(13, 21):
        for x in range(2, 30):
            if y == 13:
                put(x, y, wood[0], "wood")
            elif y == 14:
                c = cedar[4] if x < 14 else wood[5]
                put(x, y, c, "wood")
            else:
                if x in (3, 4):
                    put(x, y, cedar[5] if x == 3 else wood[5], "wood")
                elif x in (27, 28):
                    put(x, y, wood[4] if x == 27 else wood[3], "wood")
                elif x in (2, 29):
                    put(x, y, wood[0], "wood")
                else:
                    # Dark recessed wooden cradle bed & interior cross-supports
                    if y == 15:
                        put(x, y, darkwood[1], "wood")
                    elif x in (9, 10, 19, 20):
                        put(x, y, darkwood[4] if y < 18 else darkwood[3], "wood")
                    else:
                        put(x, y, darkwood[2] if (x + y) % 2 == 0 else darkwood[1], "wood")

    # Front face of crate (y=20..28): low cradle cutout in center (y=21..28), higher corner posts
    for y in range(20, 29):
        for x in range(2, 30):
            if y == 20 and 7 <= x <= 24:
                # Cradle dip so front lamp shade rim nests cleanly inside
                continue
            if x in (2, 29) or y == 28:
                put(x, y, wood[0], "wood")
                continue
            if (y == 20 and (x < 7 or x > 24)) or (y == 21 and 7 <= x <= 24):
                # Top front rim of crate wall
                put(x, y, wood[6] if x < 12 else (wood[5] if x < 21 else wood[4]), "wood")
                continue

            # Vertical corner battens/cleats at left (x=3..4) and right (x=27..28)
            if x in (3, 4):
                put(x, y, wood[5] if x == 3 else wood[4], "wood")
            elif x == 5:
                put(x, y, wood[2], "wood")
            elif x == 26:
                put(x, y, wood[1], "wood")
            elif x in (27, 28):
                put(x, y, wood[3] if x == 27 else wood[2], "wood")
            else:
                # Horizontal front crate planks with seam at y=24
                if y == 24:
                    put(x, y, wood[1] if x > 15 else wood[2], "wood")
                elif y == 25:
                    put(x, y, wood[5] if x < 14 else (wood[4] if x < 22 else wood[3]), "wood")
                else:
                    put(x, y, wood[4] if x < 13 else (wood[3] if x < 21 else wood[2]), "wood")

    # Small iron crate corner nails (kept strictly at extreme corners, zero symmetry in middle)
    for nx_nail, ny_nail, ncol in ((3, 22, steel[3]), (3, 26, steel[2]), (28, 22, steel[1]), (28, 26, steel[1])):
        put(nx_nail, ny_nail, ncol, "wood")

    # 3. Three nested conical brass ship lamp shades lying on their side in 3/4 view
    # Orthonormal 3/4 camera basis: U = +X (right), W = screen down, D = toward camera (top-front)
    pitch_rad = math.radians(35.0)
    sp, cp = math.sin(pitch_rad), math.cos(pitch_rad)
    U = (1.0, 0.0, 0.0)
    W = (0.0, -cp, sp)
    D = (0.0, sp, cp)

    def dot3(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
        return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

    def norm3(a: tuple[float, float, float]) -> tuple[float, float, float]:
        ln = math.sqrt(max(1e-12, dot3(a, a)))
        return (a[0] / ln, a[1] / ln, a[2] / ln)

    # Cone axis pointing from front-left (open wide silver bowl) to back-right (3 stepped rims + neck)
    A = norm3((0.73, 0.09, -0.68))
    L_cone = 6.4
    R0 = 5.9
    R1 = 2.25
    step_s = 5.1

    m_base = (-4.8, 3.8, 3.5)
    centers = [
        (
            m_base[0] + idx * step_s * A[0],
            m_base[1] + idx * step_s * A[1],
            m_base[2] + idx * step_s * A[2],
        )
        for idx in range(3)
    ]

    def shade_sdf_single(p: tuple[float, float, float], idx: int) -> tuple[float, str, float, float]:
        mc = centers[idx]
        vx, vy, vz = p[0] - mc[0], p[1] - mc[1], p[2] - mc[2]
        s = vx * A[0] + vy * A[1] + vz * A[2]
        v2 = vx * vx + vy * vy + vz * vz
        r = math.sqrt(max(0.0, v2 - s * s))

        # Conical shell wall from (0, R0) to (L_cone, R1)
        dx_c = L_cone
        dy_c = R1 - R0
        len2 = dx_c * dx_c + dy_c * dy_c
        t = max(0.0, min(1.0, (s * dx_c + (r - R0) * dy_c) / len2))
        ps = t * dx_c
        pr = R0 + t * dy_c
        d_cone = math.hypot(s - ps, r - pr) - 0.42

        # Rolled brass bead rim around open mouth
        d_rim = math.hypot(s - 0.0, r - (R0 + 0.22)) - 0.68

        # Cylindrical brass lamp-fitter collar at narrow end
        tc = max(0.0, min(1.5, s - L_cone))
        d_collar = math.hypot(s - (L_cone + tc), r - (R1 - 0.12)) - 0.44

        # Inner socket throat baffle near narrow end
        d_throat = math.hypot(s - (L_cone + 0.35), max(0.0, r - (R1 - 0.05))) - 0.38

        d_min = min(d_cone, d_rim, d_collar, d_throat)
        if d_rim <= d_min + 0.05:
            part = "rim"
        elif d_throat <= d_min + 0.03 and r < R1 - 0.45:
            part = "throat"
        elif d_collar <= d_min + 0.03 and s >= L_cone - 0.05:
            part = "collar"
        else:
            r_mid = R0 + (R1 - R0) * max(0.0, min(1.0, s / L_cone))
            part = "silver" if r < r_mid - 0.02 else "cone"
        return (d_min, part, s, r)

    def scene_sdf(p: tuple[float, float, float]) -> tuple[float, int, str, float, float]:
        best_d = 1e9
        best_i = -1
        best_part = ""
        best_s = 0.0
        best_r = 0.0
        for idx in range(3):
            d_i, part_i, s_i, r_i = shade_sdf_single(p, idx)
            if d_i < best_d:
                best_d = d_i
                best_i = idx
                best_part = part_i
                best_s = s_i
                best_r = r_i
        return (best_d, best_i, best_part, best_s, best_r)

    def calc_normal(p: tuple[float, float, float], idx: int) -> tuple[float, float, float]:
        eps = 0.06
        dx = shade_sdf_single((p[0] + eps, p[1], p[2]), idx)[0] - shade_sdf_single((p[0] - eps, p[1], p[2]), idx)[0]
        dy = shade_sdf_single((p[0], p[1] + eps, p[2]), idx)[0] - shade_sdf_single((p[0], p[1] - eps, p[2]), idx)[0]
        dz = shade_sdf_single((p[0], p[1], p[2] + eps), idx)[0] - shade_sdf_single((p[0], p[1], p[2] - eps), idx)[0]
        return norm3((dx, dy, dz))

    # Top-left directional key light
    L_dir = norm3((-0.55, 0.72, 0.42))
    H_vec = norm3((L_dir[0] + D[0], L_dir[1] + D[1], L_dir[2] + D[2]))

    cx0, cy0 = 15.5, 15.5
    shade_owner = [[-1 for _ in range(w)] for _ in range(h)]
    shade_part = [["" for _ in range(w)] for _ in range(h)]

    for y in range(1, 22):
        for x in range(4, 28):
            u = x - cx0
            wv = y - cy0
            p0 = (
                u * U[0] + wv * W[0],
                u * U[1] + wv * W[1],
                u * U[2] + wv * W[2],
            )

            sz = 18.0
            hit = False
            hit_i = -1
            hit_part = ""
            hit_p = p0
            while sz > -18.0:
                pt = (p0[0] + sz * D[0], p0[1] + sz * D[1], p0[2] + sz * D[2])
                d_val, idx_h, part_h, _, _ = scene_sdf(pt)
                if d_val < 0.035:
                    hit = True
                    hit_i = idx_h
                    hit_part = part_h
                    hit_p = pt
                    break
                sz -= max(0.06, d_val * 0.85)

            if not hit:
                continue

            shade_owner[y][x] = hit_i
            shade_part[y][x] = hit_part
            nrm = calc_normal(hit_p, hit_i)
            ndotl = dot3(nrm, L_dir)
            ndoth = max(0.0, dot3(nrm, H_vec))

            if hit_part == "throat":
                col = steel[1] if ndotl < 0.2 else steel[2]
                put(x, y, col, "silver")
            elif hit_part == "silver":
                # Shiny concave tin/silver interior of open front lamp shade
                val = ndotl * 0.75 + 0.35 * (ndoth ** 3)
                if val > 0.62:
                    col = coolwhite[5]
                elif val > 0.36:
                    col = coolwhite[4]
                elif val > 0.12:
                    col = coolwhite[3]
                elif val > -0.15:
                    col = coolwhite[2]
                else:
                    col = coolwhite[1]
                put(x, y, col, "silver")
            elif hit_part == "rim":
                # Bright rolled brass rim bead on each of the 3 nested shades
                if ndotl > 0.52 or ndoth > 0.86:
                    col = yellow[5]
                elif ndotl > 0.10:
                    col = yellow[4]
                elif ndotl > -0.30:
                    col = yellow[3]
                else:
                    col = yellow[2]
                put(x, y, col, "brass")
            else:
                # Conical brass exterior & back fitter collar
                spec = ndoth ** 6
                if spec > 0.58 and ndotl > 0.25:
                    col = yellow[5]
                elif ndotl > 0.45:
                    col = yellow[4]
                elif ndotl > 0.06:
                    col = yellow[3]
                elif ndotl > -0.32:
                    col = yellow[2]
                else:
                    col = yellow[1]
                put(x, y, col, "brass")

    # Cast soft shadow from nested shades onto top rim of front wooden crate rail
    for x in range(7, 24):
        if shade_owner[20][x] != -1 or shade_owner[19][x] != -1:
            if mat_grid[21][x] == "wood":
                put(x, 21, wood[2], "wood")
            if mat_grid[22][x] == "wood" and 8 <= x <= 16:
                put(x, 22, wood[2], "wood")

    # Crisp dark brass separation crease where Shade 0 nests into Shade 1, and Shade 1 into Shade 2
    for y in range(2, 21):
        for x in range(5, 27):
            own = shade_owner[y][x]
            if own in (0, 1) and shade_part[y][x] == "cone":
                touches_next = False
                for nx_i, ny_i in ((x + 1, y), (x, y - 1), (x, y + 1), (x - 1, y)):
                    if 0 <= nx_i < w and 0 <= ny_i < h and shade_owner[ny_i][nx_i] == own + 1:
                        touches_next = True
                        break
                if touches_next:
                    px[x, y] = yellow[0] if y > 11 else yellow[1]

    # Material-matched outer outlines: brass shades outlined in yellow[0], crate outlined in wood[0]
    snap_mat = [row[:] for row in mat_grid]
    for y in range(h):
        for x in range(w):
            m = snap_mat[y][x]
            if m in ("brass", "silver"):
                # Outline outer silhouette of the nested lamp shades against transparent or crate backdrop
                is_sil = False
                for nx_i, ny_i in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not (0 <= nx_i < w and 0 <= ny_i < h) or snap_mat[ny_i][nx_i] in ("", "shadow", "wood"):
                        is_sil = True
                        break
                if is_sil:
                    px[x, y] = yellow[0] if m == "brass" else steel[0]
            elif m == "wood":
                is_sil = False
                for nx_i, ny_i in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not (0 <= nx_i < w and 0 <= ny_i < h) or snap_mat[ny_i][nx_i] in ("", "shadow"):
                        is_sil = True
                        break
                if is_sil:
                    px[x, y] = wood[0]

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-harbor-split-pitch-keg": draw_split_pitch_keg(),
        "fa-harbor-cargo-lamp-shades": draw_cargo_lamp_shades(),
    }

    for sprite_id, image in sprites.items():
        validate_sprite(image, (32, 32), sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        image.save(out_path, format="PNG")


if __name__ == "__main__":
    main()