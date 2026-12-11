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
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def pick_shade(ramp: list[tuple[int, int, int, int]], t: float, lo_idx: int = 1) -> tuple[int, int, int, int]:
    hi_idx = len(ramp) - 1
    idx = int(round(lo_idx + clamp(t, 0.0, 1.0) * (hi_idx - lo_idx)))
    return ramp[int(clamp(idx, lo_idx, hi_idx))]


def set_px(px, w: int, h: int, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def apply_layer(
    px,
    w: int,
    h: int,
    color_map: dict[tuple[int, int], tuple[int, int, int, int]],
    outline_col: tuple[int, int, int, int],
) -> None:
    for (x, y) in list(color_map.keys()):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in color_map and 0 <= nx < w and 0 <= ny < h:
                px[nx, ny] = outline_col
    for (x, y), col in color_map.items():
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = col


def draw_contact_shadow(
    img: Image.Image,
    ellipses: list[tuple[float, float, float, float]],
) -> None:
    draw = ImageDraw.Draw(img)
    outer_col = PAL["pavement"][0]
    inner_col = PAL["ink"][0]
    for cx, cy, rx, ry in ellipses:
        draw.ellipse(
            [int(round(cx - rx)), int(round(cy - ry)), int(round(cx + rx)), int(round(cy + ry))],
            fill=outer_col,
        )
    for cx, cy, rx, ry in ellipses:
        irx = max(1.0, rx - 1.4)
        iry = max(1.0, ry - 0.9)
        draw.ellipse(
            [int(round(cx - irx)), int(round(cy - iry)), int(round(cx + irx)), int(round(cy + iry))],
            fill=inner_col,
        )


def build_fez_hamper() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # Ground contact shadow under flared base and tipped lid
    draw_contact_shadow(
        img,
        [
            (12.5, 27.3, 10.6, 2.8),
            (23.8, 26.8, 4.8, 2.0),
        ],
    )

    red = PAL["red"]
    ink = PAL["ink"]
    yel = PAL["yellow"]

    # 1. Flared Fez Hamper Body (frustum flaring toward base)
    cx = 12.5
    top_y, bot_y = 9.5, 24.8
    rx_top, ry_top = 7.1, 3.3
    rx_bot, ry_bot = 9.7, 3.8

    body_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    steps = 48
    for y in range(w):
        for x in range(h):
            fx, fy = x + 0.5, y + 0.5
            best_d2 = 999.0
            best_t = 0.0
            for s in range(steps + 1):
                t = s / steps
                cy_t = top_y + t * (bot_y - top_y)
                # Subtle rolled lip at top and base
                lip = 0.35 if t < 0.07 else (0.2 if t > 0.93 else 0.0)
                rx_t = rx_top + t * (rx_bot - rx_top) + lip
                ry_t = ry_top + t * (ry_bot - ry_top) + lip * 0.45
                d2 = ((fx - cx) / rx_t) ** 2 + ((fy - cy_t) / ry_t) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    best_t = t

            if best_d2 <= 1.0:
                # Check top plane vs front woven cylinder wall
                d_top = ((fx - cx) / (rx_top + 0.35)) ** 2 + ((fy - top_y) / (ry_top + 0.16)) ** 2
                d_open = ((fx - cx) / 5.3) ** 2 + ((fy - (top_y + 0.1)) / 2.3) ** 2
                d_open_rim = ((fx - cx) / 6.0) ** 2 + ((fy - (top_y + 0.1)) / 2.75) ** 2

                if d_open <= 1.0:
                    # Broad dark opening cavity
                    d_pit = ((fx - (cx + 0.2)) / 5.2) ** 2 + ((fy - (top_y + 1.55)) / 2.45) ** 2
                    if d_pit > 1.0:
                        # Inner back basket rim visible inside top-left/top-right
                        body_map[(x, y)] = red[2] if fx > cx + 1.0 else red[1]
                    else:
                        # Deep dark interior shadow
                        pit_shade = ((fx - cx) / 5.2) * 0.35 + ((fy - top_y) / 2.3) * 0.45
                        body_map[(x, y)] = ink[1] if pit_shade > 0.32 else ink[0]
                elif d_open_rim <= 1.0:
                    # Crisp dark inner lip framing the dark opening
                    body_map[(x, y)] = red[0]
                elif d_top <= 1.0:
                    # Rolled woven top rim (lit from top-left)
                    ang_light = -((fx - cx) / 7.2) * 0.55 - ((fy - top_y) / 3.4) * 0.45
                    weave = 0.12 if ((x + y) % 2 == 0) else -0.08
                    t_val = 0.62 + ang_light * 0.5 + weave
                    body_map[(x, y)] = pick_shade(red, t_val, lo_idx=2)
                else:
                    # Flared fez front wall with curved 3D basket weave
                    rx_cur = rx_top + best_t * (rx_bot - rx_top)
                    nx = clamp((fx - cx) / rx_cur, -1.0, 1.0)
                    # Top-left cylindrical illumination
                    cyl_light = math.cos((nx + 0.38) * 1.35)
                    vert_falloff = 1.0 - best_t * 0.24
                    base_light = cyl_light * 0.78 + vert_falloff * 0.22

                    # Curved weave rows following cylinder cross-section
                    curve_sag = 2.1 * math.sqrt(max(0.0, 1.0 - nx * nx))
                    row = int(math.floor((fy - curve_sag) / 2.0))
                    col = int(math.floor((math.asin(nx) + 1.58) * 3.8))
                    checker = (row + col) % 2
                    row_line = ((fy - curve_sag) % 2.0) > 1.45

                    weave_mod = 0.16 if checker == 0 else -0.14
                    if row_line and nx > 0.15:
                        weave_mod -= 0.16

                    # Rolled bottom border band
                    cy_bot = bot_y + ry_bot * math.sqrt(max(0.0, 1.0 - nx * nx))
                    if cy_bot - fy < 1.7:
                        weave_mod += 0.08 if ((x % 2) == 0) else -0.18

                    shade_t = (base_light - 0.12) / 0.88 + weave_mod
                    body_map[(x, y)] = pick_shade(red, shade_t, lo_idx=1)

    apply_layer(px, w, h, body_map, red[0])

    # 2. Flat Tasseled Lid Tipped Sideways on the right flank
    lid_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    ang = math.radians(58.0)
    ux, uy = math.cos(ang), math.sin(ang)       # Along tilted lid diameter
    vx, vy = math.sin(ang), -math.cos(ang)      # Outward normal (up-right)
    fcx, fcy = 24.1, 16.0                       # Outer flat face center
    bcx, bcy = fcx - vx * 1.6, fcy - vy * 1.6   # Back edge resting on hamper
    r_maj, r_min = 6.9, 3.3

    for y in range(w):
        for x in range(h):
            fx, fy = x + 0.5, y + 0.5
            # Test outer flat face ellipse
            du_f = (fx - fcx) * ux + (fy - fcy) * uy
            dv_f = (fx - fcx) * vx + (fy - fcy) * vy
            d_front = (du_f / r_maj) ** 2 + (dv_f / r_min) ** 2

            # Test disk thickness volume between back face and front face
            best_side = 999.0
            for s in range(7):
                st = s / 6.0
                mcx = bcx + st * (fcx - bcx)
                mcy = bcy + st * (fcy - bcy)
                du = (fx - mcx) * ux + (fy - mcy) * uy
                dv = (fx - mcx) * vx + (fy - mcy) * vy
                d_s = (du / r_maj) ** 2 + (dv / r_min) ** 2
                if d_s < best_side:
                    best_side = d_s

            if d_front <= 1.0:
                # Flat woven top of the tipped fez lid
                rim_ring = d_front > 0.72
                u_cell = int(math.floor((du_f + 8.0) / 2.0))
                v_cell = int(math.floor((dv_f + 5.0) / 1.6))
                weave = 0.14 if ((u_cell + v_cell) % 2 == 0) else -0.13
                # Top-left lighting across tilted flat plane
                plane_light = 0.58 - (du_f / r_maj) * 0.34 - (dv_f / r_min) * 0.10
                if rim_ring:
                    plane_light += 0.12 if du_f < 0 else -0.10
                lid_map[(x, y)] = pick_shade(red, plane_light + weave, lo_idx=1)
            elif best_side <= 1.0:
                # Cylindrical rim edge of the flat lid
                du_b = (fx - bcx) * ux + (fy - bcy) * uy
                edge_light = 0.38 - (du_b / r_maj) * 0.28
                weave = 0.10 if ((x + y) % 2 == 0) else -0.10
                lid_map[(x, y)] = pick_shade(red, edge_light + weave, lo_idx=1)

    apply_layer(px, w, h, lid_map, red[0])

    # 3. Golden Fez Tassel attached to center of tipped lid and draping down
    tassel_map: dict[tuple[int, int], tuple[int, int, int, int]] = {
        # Central brass/gold button cap at center of lid face
        (24, 15): yel[5],
        (25, 15): yel[4],
        (24, 16): yel[4],
        (25, 16): yel[2],
        # Hanging silk-gold cord
        (25, 17): yel[4],
        (25, 18): yel[3],
        # Tassel cinch knot
        (24, 19): yel[5],
        (25, 19): yel[4],
        (26, 19): yel[2],
        # Splayed tassel fringe strands (lit left, shaded right)
        (24, 20): yel[5],
        (25, 20): yel[4],
        (26, 20): yel[2],
        (23, 21): yel[5],
        (24, 21): yel[4],
        (25, 21): yel[3],
        (26, 21): yel[2],
        (23, 22): yel[4],
        (24, 22): yel[5],
        (25, 22): yel[2],
        (26, 22): yel[3],
        (27, 22): yel[1],
        (23, 23): yel[4],
        (24, 23): yel[3],
        (25, 23): yel[1],
        (26, 23): yel[2],
        (27, 23): yel[1],
        (23, 24): yel[3],
        (24, 24): yel[4],
        (26, 24): yel[2],
        (27, 24): yel[1],
        (24, 25): yel[3],
        (26, 25): yel[1],
    }
    apply_layer(px, w, h, tassel_map, yel[0])

    return img


def build_boot_rack() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # Ground contact shadow under oversized slipper cradle
    draw_contact_shadow(
        img,
        [
            (31.0, 27.8, 14.2, 2.7),
            (16.5, 26.8, 8.5, 2.4),
        ],
    )

    org = PAL["orange"]
    yel = PAL["yellow"]
    wood = PAL["wood"]
    pink = PAL["pink"]

    # Helper: smooth interpolated centerline nodes for high curled toe & forefoot
    toe_nodes = [
        (22.0, 17.6, 5.2, 4.5),
        (18.0, 18.4, 4.9, 4.3),
        (14.0, 18.4, 4.4, 4.0),
        (10.2, 17.0, 3.7, 3.5),
        (7.2, 14.4, 3.0, 2.9),
        (5.6, 11.0, 2.4, 2.4),
        (6.0, 7.6, 1.95, 1.95),
        (8.0, 5.1, 1.55, 1.55),
        (10.6, 4.5, 1.25, 1.25),
        (12.5, 5.6, 0.95, 0.95),
        (13.2, 7.2, 0.72, 0.72),
    ]

    dense_toe: list[tuple[float, float, float, float, float]] = []
    sub_steps = 8
    for i in range(len(toe_nodes) - 1):
        x0, y0, rx0, ry0 = toe_nodes[i]
        x1, y1, rx1, ry1 = toe_nodes[i + 1]
        for s in range(sub_steps):
            t = s / sub_steps
            prog = (i + t) / (len(toe_nodes) - 1)
            dense_toe.append(
                (
                    x0 + t * (x1 - x0),
                    y0 + t * (y1 - y0),
                    rx0 + t * (rx1 - rx0),
                    ry0 + t * (ry1 - ry0),
                    prog,
                )
            )
    last_n = toe_nodes[-1]
    dense_toe.append((last_n[0], last_n[1], last_n[2], last_n[3], 1.0))

    # 1. Stitched Leather Sole / Welt underneath forefoot and broad heel
    sole_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(h):
        for x in range(w):
            fx, fy = x + 0.5, y + 0.5
            # Heel sole footprint shifted down to floor level
            d_heel_sole = ((fx - 31.2) / 12.8) ** 2 + ((fy - 22.0) / 5.2) ** 2
            d_fore_sole = ((fx - 17.8) / 8.2) ** 2 + ((fy - 21.4) / 4.2) ** 2
            if (d_heel_sole <= 1.0 or d_fore_sole <= 1.0) and fy >= 20.5:
                nx = (fx - 25.0) / 18.5
                light = 0.62 - nx * 0.34 - ((fy - 21.0) / 6.5) * 0.25
                col = pick_shade(wood, light, lo_idx=2)
                # Periodic welt stitching along sole rim
                if (x + y) % 3 == 0 and 22.0 <= fy <= 26.8:
                    d_edge = min(abs(1.0 - d_heel_sole), abs(1.0 - d_fore_sole))
                    if d_edge < 0.26:
                        col = yel[3] if nx < 0.2 else yel[2]
                sole_map[(x, y)] = col

    apply_layer(px, w, h, sole_map, wood[0])

    # 2. Saffron Leather Slipper Body & High Curled Toe
    leather_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    heel_cx, heel_cy = 31.4, 15.0
    heel_rx, heel_ry = 12.6, 5.1

    for y in range(h):
        for x in range(w):
            fx, fy = x + 0.5, y + 0.5

            # A) Broad heel cradle wall extruded vertically in 3/4 view
            best_heel_d2 = 999.0
            best_drop = 0.0
            for s in range(15):
                drop = (s / 14.0) * 5.8
                taper = 1.0 - (s / 14.0) * 0.05
                rx_d = heel_rx * taper
                ry_d = heel_ry * taper
                d2 = ((fx - heel_cx) / rx_d) ** 2 + ((fy - (heel_cy + drop)) / ry_d) ** 2
                if d2 < best_heel_d2:
                    best_heel_d2 = d2
                    best_drop = drop

            # B) Midfoot bridge connecting vamp to heel cradle
            best_mid_d2 = 999.0
            for s in range(11):
                drop = (s / 10.0) * 4.5
                d2 = ((fx - 21.5) / 6.2) ** 2 + ((fy - (16.4 + drop)) / 4.4) ** 2
                if d2 < best_mid_d2:
                    best_mid_d2 = d2

            # C) Curled toe tube
            best_toe_d2 = 999.0
            best_node = (0.0, 0.0, 1.0, 1.0, 0.0)
            for ncx, ncy, nrx, nry, prog in dense_toe:
                d2 = ((fx - ncx) / nrx) ** 2 + ((fy - ncy) / nry) ** 2
                if d2 < best_toe_d2:
                    best_toe_d2 = d2
                    best_node = (ncx, ncy, nrx, nry, prog)

            in_heel = best_heel_d2 <= 1.0
            in_mid = best_mid_d2 <= 1.0
            in_toe = best_toe_d2 <= 1.0

            if in_heel or in_mid or in_toe:
                if in_toe and (best_toe_d2 <= best_heel_d2 and best_toe_d2 <= best_mid_d2 * 0.92):
                    ncx, ncy, nrx, nry, prog = best_node
                    dx_n = (fx - ncx) / nrx
                    dy_n = (fy - ncy) / nry
                    # 3D tube lighting from top-left (-0.55, -0.75)
                    nz = math.sqrt(max(0.0, 1.0 - min(1.0, dx_n * dx_n + dy_n * dy_n)))
                    dot = (-0.52 * dx_n - 0.72 * dy_n + 0.46 * nz)
                    shade_t = clamp(0.48 + dot * 0.56, 0.0, 1.0)
                    col = pick_shade(org, shade_t, lo_idx=1)

                    # Central stitched vamp ridge & golden saffron embroidery crest
                    if prog < 0.26 and abs(dy_n + 0.25) < 0.22 and 12 <= x <= 19:
                        col = yel[4] if (x % 2 == 0) else org[5]
                    leather_map[(x, y)] = col
                else:
                    # Broad heel cradle & collar
                    d_top_plane = ((fx - heel_cx) / heel_rx) ** 2 + ((fy - heel_cy) / heel_ry) ** 2
                    nx = clamp((fx - heel_cx) / heel_rx, -1.0, 1.0)
                    if d_top_plane <= 1.0:
                        # Rolled top collar rim of slipper heel
                        ny = (fy - heel_cy) / heel_ry
                        rim_light = 0.70 - nx * 0.26 - ny * 0.18
                        leather_map[(x, y)] = pick_shade(org, rim_light, lo_idx=2)
                    else:
                        # Curved vertical leather side wall of slipper cradle
                        wall_light = math.cos((nx + 0.35) * 1.3) * 0.72 + (1.0 - best_drop / 6.0) * 0.22
                        # Subtle leather crease highlight below front collar lip
                        if 1.1 <= best_drop <= 2.1 and nx < 0.35:
                            wall_light += 0.12
                        leather_map[(x, y)] = pick_shade(org, (wall_light - 0.10) / 0.85, lo_idx=1)

    # Gold embroidered diamond motif on vamp hood
    embroidery_pts = {
        (16, 15): yel[5],
        (15, 16): yel[4],
        (17, 16): yel[4],
        (16, 17): yel[3],
        (16, 16): org[2],
    }
    for pt, c in embroidery_pts.items():
        if pt in leather_map:
            leather_map[pt] = c

    apply_layer(px, w, h, leather_map, org[0])

    # 3. Plump Plum Mattress Tucked Inside Broad Heel
    mattress_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    mcx, mcy = 31.4, 14.0
    mrx, mry = 10.4, 4.1

    for y in range(h):
        for x in range(w):
            fx, fy = x + 0.5, y + 0.5
            dx = (fx - mcx) / mrx
            dy = (fy - mcy) / mry
            d2 = dx * dx + dy * dy
            # Clip left edge along arched vamp hood opening so mattress tucks under vamp
            vamp_hood_d = ((fx - 18.2) / 3.2) ** 2 + ((fy - 15.2) / 5.0) ** 2
            if d2 <= 1.0 and vamp_hood_d > 1.0:
                nz = math.sqrt(max(0.0, 1.0 - d2))
                # Plush domed pillow shading lit from top-left
                light = 0.44 + (-0.38 * dx - 0.52 * dy + 0.52 * nz) * 0.62

                # Piped mattress welt seam near outer perimeter
                if 0.68 <= d2 <= 0.84:
                    light += 0.14 if (dy < 0.1 and dx < 0.3) else -0.14

                # Subtle diagonal quilting lines
                if ((x + y) % 6 == 0) and d2 < 0.62:
                    light -= 0.11

                mattress_map[(x, y)] = pick_shade(pink, light, lo_idx=1)

    # Quilted button tufts across top plane of plum mattress
    for tx, ty in ((25, 13), (31, 13), (37, 14)):
        if (tx, ty) in mattress_map:
            mattress_map[(tx, ty)] = pink[1]
        if (tx - 1, ty - 1) in mattress_map:
            mattress_map[(tx - 1, ty - 1)] = pink[5]
        if (tx + 1, ty) in mattress_map:
            mattress_map[(tx + 1, ty)] = pink[2]

    apply_layer(px, w, h, mattress_map, pink[0])

    # 4. Re-assert Front Saffron Leather Collar Rim wrapping in front of mattress bottom edge
    for y in range(16, 23):
        for x in range(20, 45):
            fx, fy = x + 0.5, y + 0.5
            d_outer = ((fx - heel_cx) / heel_rx) ** 2 + ((fy - heel_cy) / heel_ry) ** 2
            d_inner = ((fx - heel_cx) / 10.6) ** 2 + ((fy - (heel_cy - 0.3)) / 3.9) ** 2
            if fy > heel_cy + 1.1 and d_outer <= 1.0 and d_inner >= 1.0:
                nx = clamp((fx - heel_cx) / heel_rx, -1.0, 1.0)
                rim_t = 0.72 - nx * 0.32
                px[x, y] = pick_shade(org, rim_t, lo_idx=2)
                # Keep dark saffron inner tuck border only if neighbor is outside mattress
                if y - 1 >= 0 and (x, y - 1) in mattress_map:
                    px[x, y - 1] = pink[0]

    return img


def build_pistachio_stool() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # Ground contact shadow under curved shell stool base
    draw_contact_shadow(img, [(16.0, 27.6, 10.4, 2.5)])

    crm = PAL["cream"]
    fol = PAL["foliage"]

    # 1. Upper Ivory Shell Half (Backrest) - pointed-arch pistachio shell standing at back
    back_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(h):
        for x in range(w):
            fx, fy = x + 0.5, y + 0.5
            if 2.6 <= fy <= 15.8:
                u = (fy - 2.6) / 13.2  # 0 at top pistachio point, 1 at hinge
                cx_b = 14.8 + u * 0.7
                # Pointed ogive pistachio arch tapering at top apex and pinching at hinge
                hw = 0.65 + 9.2 * (u ** 0.58) * (1.0 - 0.24 * (u ** 3.2))
                adx = abs(fx - cx_b)
                if adx <= hw:
                    rim_dist = hw - adx
                    top_dist = fy - 2.6
                    edge_dist = min(rim_dist, top_dist * 0.72)
                    nx = (fx - cx_b) / max(1.0, hw)

                    if edge_dist <= 2.1:
                        # Thick 2px cut ivory shell wall & outer top-left shoulder
                        rim_light = 0.82 - nx * 0.26 - u * 0.14
                        back_map[(x, y)] = pick_shade(crm, rim_light, lo_idx=2)
                    elif edge_dist <= 2.9:
                        # Crisp inner bevel step of the thick shell wall
                        back_map[(x, y)] = crm[2] if nx < 0.1 else crm[3]
                    else:
                        # Concave hollow inner shell bowl (cross-lit on inner right, shaded inner left & bottom)
                        hollow_light = 0.46 + nx * 0.26 - u * 0.28
                        # Subtle radial shell grain
                        if int(round(nx * 5.0)) % 2 == 0:
                            hollow_light += 0.06
                        back_map[(x, y)] = pick_shade(crm, hollow_light, lo_idx=1)

    apply_layer(px, w, h, back_map, crm[0])

    # 2. Lower Ivory Shell Half (Cupped Seat Base Hull)
    base_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(h):
        for x in range(w):
            fx, fy = x + 0.5, y + 0.5
            dx = (fx - 16.0) / 11.6
            if abs(dx) <= 1.0:
                span = math.sqrt(max(0.0, 1.0 - dx * dx))
                # Gentle pointed pistachio lip at front-center
                beak = 1.15 * (max(0.0, 1.0 - abs(dx - 0.03) * 1.85) ** 1.6)
                y_back_rim = 16.8 - 1.8 * span
                y_front_rim = 16.6 + 5.1 * span + beak
                y_hull_bot = 17.6 + 9.4 * (span ** 0.70)

                if y_back_rim <= fy <= y_hull_bot:
                    if fy <= y_front_rim:
                        # Upper rim & inner bowl bed before cushion overlay
                        rim_light = 0.72 - dx * 0.28
                        base_map[(x, y)] = pick_shade(crm, rim_light, lo_idx=2)
                    else:
                        # Convex rounded front face / belly of the lower ivory shell
                        v_prog = (fy - y_front_rim) / max(1.0, y_hull_bot - y_front_rim)
                        cyl_light = math.cos((dx + 0.36) * 1.32) * 0.74 + (1.0 - v_prog) * 0.24
                        # Subtle longitudinal pistachio shell ribs
                        rib = math.sin(dx * 9.0) * 0.07
                        # Darker bevel groove right under the thick front shell rim
                        if fy - y_front_rim < 1.0:
                            cyl_light -= 0.18
                        base_map[(x, y)] = pick_shade(crm, (cyl_light + rib - 0.12) / 0.86, lo_idx=1)

    apply_layer(px, w, h, base_map, crm[0])

    # 3. Plump Green Seat Cushion cupped inside lower shell
    cush_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    ccx, ccy = 16.0, 15.3
    crx, cry = 9.2, 4.6

    for y in range(h):
        for x in range(w):
            fx, fy = x + 0.5, y + 0.5
            dx = (fx - ccx) / crx
            # Asymmetric plump pillow dome (puffed high on top, rounded front bolster)
            dy = (fy - ccy) / (cry * (0.95 if fy < ccy else 1.06))
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                nz = math.sqrt(max(0.0, 1.0 - d2))
                light = 0.42 + (-0.40 * dx - 0.54 * dy + 0.54 * nz) * 0.66
                # Subtle cushion piping ridge around upper bolster
                if 0.66 <= d2 <= 0.82 and dy > -0.1:
                    light += 0.10 if dx < 0.2 else -0.10
                cush_map[(x, y)] = pick_shade(fol, light, lo_idx=1)

    # Twin plush button tufts on the green seat cushion
    for tx, ty in ((13, 14), (19, 14)):
        if (tx, ty) in cush_map:
            cush_map[(tx, ty)] = fol[1]
        if (tx - 1, ty - 1) in cush_map:
            cush_map[(tx - 1, ty - 1)] = fol[6]
        if (tx + 1, ty) in cush_map:
            cush_map[(tx + 1, ty)] = fol[2]
        if (tx, ty + 1) in cush_map:
            cush_map[(tx, ty + 1)] = fol[3]

    apply_layer(px, w, h, cush_map, fol[0])

    # 4. Thick Ivory Front Shell Rim cupping in front of the green cushion
    for y in range(16, 25):
        for x in range(4, 28):
            fx, fy = x + 0.5, y + 0.5
            dx = (fx - 16.0) / 11.6
            if abs(dx) <= 1.0:
                span = math.sqrt(max(0.0, 1.0 - dx * dx))
                beak = 1.15 * (max(0.0, 1.0 - abs(dx - 0.03) * 1.85) ** 1.6)
                y_front_rim = 16.6 + 5.1 * span + beak
                # 2.1px thick flat-topped ivory shell lip wrapping around the cushion front
                if y_front_rim - 2.1 <= fy <= y_front_rim and fy >= 17.2:
                    if y_front_rim - fy < 0.85:
                        # Outer lip bevel above convex shell front face
                        px[x, y] = crm[2] if dx < 0.2 else crm[1]
                    else:
                        # Bright thick cut ivory shell rim top
                        rim_t = 0.86 - dx * 0.30
                        px[x, y] = pick_shade(crm, rim_t, lo_idx=3)
                    # Preserve crisp green-outline tuck line right behind the ivory lip
                    if (x, y - 1) in cush_map and fy - 1.0 < y_front_rim - 2.1:
                        px[x, y - 1] = fol[0]

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-caravan-fez-hamper", (32, 32), build_fez_hamper()),
        ("fa-sand-sailing-boot-rack", (48, 32), build_boot_rack()),
        ("fa-oasis-pistachio-stool", (32, 32), build_pistachio_stool()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()