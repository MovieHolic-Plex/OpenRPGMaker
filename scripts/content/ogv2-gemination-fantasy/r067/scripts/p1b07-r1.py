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


def hex_to_rgba(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def rect(draw, x1, y1, x2, y2, fill, outline=None):
    draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)


def draw_square_cobalt_inkwell(img, ix, iy):
    """Draws a 6x8 square cobalt glass inkwell in 3/4 view at top-left shoulder (ix, iy-1)."""
    b = PAL["blue"]
    y_pal = PAL["yellow"]
    dw = PAL["darkwood"]
    ink = PAL["ink"]

    # Contact shadow on the walnut ledge
    hline(img, ix + 1, ix + 5, iy + 6, dw[1])
    put(img, ix + 6, iy + 5, PAL["wood"][2])

    # Square glass back rim
    hline(img, ix, ix + 5, iy - 1, b[0])

    # 3/4 square glass top shoulder (2 rows)
    put(img, ix, iy, b[0])
    put(img, ix + 1, iy, b[5])
    put(img, ix + 2, iy, y_pal[2])
    put(img, ix + 3, iy, ink[0])
    put(img, ix + 4, iy, b[4])
    put(img, ix + 5, iy, b[0])

    put(img, ix, iy + 1, b[0])
    put(img, ix + 1, iy + 1, b[5])
    put(img, ix + 2, iy + 1, b[5])
    put(img, ix + 3, iy + 1, b[4])
    put(img, ix + 4, iy + 1, b[3])
    put(img, ix + 5, iy + 1, b[0])

    # Front vertical square glass face with rich cobalt ink volume & specular reflection
    rows = [
        (b[0], b[5], b[3], b[2], b[2], b[0]),
        (b[0], b[4], b[1], b[1], b[2], b[0]),
        (b[0], b[3], b[2], b[3], b[1], b[0]),
    ]
    for dy, row_cols in enumerate(rows):
        for dx, col in enumerate(row_cols):
            put(img, ix + dx, iy + 2 + dy, col)

    # Bottom square outline
    hline(img, ix, ix + 5, iy + 5, b[0])

    # Brass stopper / ink cap centered on top plane
    hline(img, ix + 2, ix + 3, iy - 2, y_pal[0])
    put(img, ix + 1, iy - 1, b[0])
    put(img, ix + 2, iy - 1, y_pal[5])
    put(img, ix + 3, iy - 1, y_pal[3])
    put(img, ix + 4, iy - 1, b[0])


def make_tilted_ink_cabinet():
    """32x48 freestanding stepped walnut cabinet with 3 square cobalt inkwells & wide bottom drawer."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    w = PAL["wood"]
    dw = PAL["darkwood"]
    yl = PAL["yellow"]
    ku = PAL["kuro"]
    asp = PAL["asphalt"]

    # Ground contact shadow (opaque dark ramp shades)
    hline(img, 4, 27, 45, asp[0])
    hline(img, 4, 8, 45, ku[0])
    hline(img, 23, 27, 45, ku[0])
    hline(img, 8, 23, 44, ku[0])
    hline(img, 9, 22, 43, ku[0])
    put(img, 29, 44, asp[0])

    # --- STEP 1 (Left tallest column: x=3..11) ---
    # Back gallery rail
    hline(img, 4, 10, 2, w[0])
    put(img, 3, 3, w[0])
    hline(img, 4, 9, 3, w[5])
    put(img, 10, 3, w[4])
    put(img, 11, 3, w[0])
    put(img, 3, 4, w[0])
    hline(img, 4, 10, 4, w[2])
    put(img, 11, 4, w[0])

    # Top ledge 1 surface (y=5..12)
    rect(draw, 4, 5, 10, 11, fill=w[4])
    vline(img, 3, 5, 12, w[0])
    vline(img, 11, 5, 7, w[0])
    vline(img, 11, 8, 12, w[1])
    vline(img, 4, 5, 11, w[5])
    hline(img, 5, 8, 7, w[5])
    hline(img, 6, 10, 10, w[3])
    hline(img, 4, 9, 12, w[6])
    put(img, 10, 12, w[5])

    # Overhanging front molding of ledge 1
    put(img, 2, 13, w[0])
    hline(img, 3, 9, 13, w[4])
    put(img, 10, 13, w[3])
    put(img, 11, 13, w[0])
    put(img, 3, 14, w[0])
    hline(img, 4, 10, 14, w[1])
    put(img, 11, 14, w[1])

    # Front panel face of column 1 (y=15..30)
    rect(draw, 4, 15, 10, 30, fill=w[3])
    vline(img, 3, 15, 30, w[0])
    vline(img, 4, 15, 30, w[4])
    vline(img, 11, 15, 30, w[1])
    # Tall recessed walnut cabinet door panel
    hline(img, 5, 9, 16, w[1])
    vline(img, 5, 16, 29, w[1])
    hline(img, 6, 9, 29, w[4])
    vline(img, 9, 17, 29, w[4])
    rect(draw, 6, 17, 8, 28, fill=w[3])
    vline(img, 6, 18, 21, w[4])
    vline(img, 7, 20, 24, w[2])
    vline(img, 6, 25, 27, w[2])
    # Small brass door knob
    put(img, 8, 22, yl[5])
    put(img, 8, 23, yl[1])

    # --- STEP 2 (Middle stepped-down column: x=11..19) ---
    hline(img, 12, 18, 7, w[0])
    hline(img, 12, 17, 8, w[5])
    put(img, 18, 8, w[4])
    put(img, 19, 8, w[0])
    hline(img, 12, 18, 9, w[2])
    put(img, 19, 9, w[0])

    # Top ledge 2 surface (y=10..17)
    rect(draw, 12, 10, 18, 16, fill=w[4])
    vline(img, 12, 10, 16, w[2])  # Cast shadow from Step 1 cheek
    vline(img, 19, 10, 12, w[0])
    vline(img, 19, 13, 17, w[1])
    hline(img, 14, 17, 12, w[5])
    hline(img, 13, 18, 15, w[3])
    hline(img, 12, 17, 17, w[6])
    put(img, 18, 17, w[5])

    # Front molding of ledge 2
    hline(img, 12, 17, 18, w[4])
    put(img, 18, 18, w[3])
    put(img, 19, 18, w[0])
    hline(img, 12, 18, 19, w[1])
    put(img, 19, 19, w[1])

    # Front panel face of column 2 (y=20..30)
    rect(draw, 12, 20, 18, 30, fill=w[3])
    vline(img, 12, 20, 30, w[4])
    vline(img, 19, 20, 30, w[1])
    hline(img, 13, 17, 21, w[1])
    vline(img, 13, 21, 29, w[1])
    hline(img, 14, 17, 29, w[4])
    vline(img, 17, 22, 29, w[4])
    rect(draw, 14, 22, 16, 28, fill=w[3])
    vline(img, 15, 23, 27, w[2])
    vline(img, 14, 24, 26, w[4])

    # --- STEP 3 (Rightmost lowest column: x=19..28) ---
    hline(img, 20, 27, 12, w[0])
    hline(img, 20, 26, 13, w[5])
    put(img, 27, 13, w[3])
    put(img, 28, 13, w[0])
    hline(img, 20, 27, 14, w[2])
    put(img, 28, 14, w[0])

    # Top ledge 3 surface (y=15..22)
    rect(draw, 20, 15, 27, 21, fill=w[4])
    vline(img, 20, 15, 21, w[2])  # Cast shadow from Step 2 cheek
    vline(img, 27, 15, 21, w[3])
    vline(img, 28, 15, 22, w[0])
    hline(img, 22, 25, 17, w[5])
    hline(img, 21, 26, 20, w[3])
    hline(img, 20, 26, 22, w[6])
    put(img, 27, 22, w[4])

    # Front molding of ledge 3
    hline(img, 20, 26, 23, w[3])
    hline(img, 27, 28, 23, w[2])
    put(img, 29, 23, w[0])
    hline(img, 20, 27, 24, w[1])
    put(img, 28, 24, w[0])

    # Front panel face of column 3 (y=25..30)
    rect(draw, 20, 25, 27, 30, fill=w[2])
    vline(img, 20, 25, 30, w[3])
    vline(img, 28, 25, 30, w[0])
    hline(img, 21, 26, 26, w[1])
    vline(img, 21, 26, 29, w[1])
    hline(img, 22, 26, 29, w[3])
    rect(draw, 22, 27, 25, 28, fill=w[2])
    put(img, 23, 27, w[3])

    # --- THREE SQUARE COBALT INKWELLS ON SEPARATE LEDGES ---
    draw_square_cobalt_inkwell(img, 4, 5)
    draw_square_cobalt_inkwell(img, 13, 10)
    draw_square_cobalt_inkwell(img, 21, 15)

    # --- CONTINUOUS WAIST MOLDING & WIDE BOTTOM DRAWER (x=3..28, y=31..40) ---
    put(img, 2, 31, w[0])
    hline(img, 3, 19, 31, w[5])
    hline(img, 20, 28, 31, w[4])
    put(img, 29, 31, w[0])

    # Drawer housing
    rect(draw, 3, 32, 28, 40, fill=w[2], outline=w[0])
    hline(img, 4, 27, 32, w[1])

    # Wide bottom drawer front (x=4..27, y=33..39)
    rect(draw, 5, 34, 15, 38, fill=w[4])
    rect(draw, 16, 34, 26, 38, fill=w[3])
    hline(img, 4, 26, 33, w[5])
    put(img, 27, 33, w[3])
    vline(img, 4, 33, 38, w[5])
    vline(img, 27, 34, 39, w[2])
    hline(img, 4, 27, 39, w[1])

    # Walnut woodgrain across wide drawer
    hline(img, 6, 12, 35, w[5])
    hline(img, 12, 18, 37, w[3])
    hline(img, 18, 25, 36, w[2])
    hline(img, 7, 14, 38, w[3])

    # Two brass bail drawer pulls + central brass keyhole escutcheon
    for px, bright in [(8, True), (21, False)]:
        put(img, px, 35, yl[5] if bright else yl[4])
        put(img, px + 1, 35, yl[4] if bright else yl[3])
        put(img, px + 2, 35, yl[3] if bright else yl[2])
        put(img, px, 36, yl[3] if bright else yl[2])
        put(img, px + 1, 36, w[1])
        put(img, px + 2, 36, yl[2] if bright else yl[1])
        hline(img, px, px + 2, 37, w[1])

    put(img, 15, 35, yl[5])
    put(img, 16, 35, yl[3])
    put(img, 15, 36, dw[0])
    put(img, 16, 36, yl[2])
    put(img, 15, 37, yl[3])
    put(img, 16, 37, yl[1])

    # Bottom frame rail (y=40)
    put(img, 3, 40, w[0])
    hline(img, 4, 18, 40, w[3])
    hline(img, 19, 27, 40, w[2])
    put(img, 28, 40, w[0])

    # --- BRACKET FEET & ARCHED APRON (y=41..44) ---
    # Left foot
    rect(draw, 3, 41, 7, 44, fill=w[3], outline=w[0])
    vline(img, 4, 41, 43, w[4])
    hline(img, 4, 6, 41, w[3])
    put(img, 7, 41, w[2])
    # Right foot
    rect(draw, 24, 41, 28, 44, fill=w[2], outline=w[0])
    vline(img, 25, 41, 43, w[3])
    hline(img, 25, 27, 41, w[2])
    put(img, 24, 41, w[2])
    # Scalloped center apron
    hline(img, 8, 23, 41, w[2])
    put(img, 8, 42, w[0])
    hline(img, 9, 22, 42, w[0])
    put(img, 23, 42, w[0])

    return img


def query_ring_seat_voxel(x, yf, h):
    """3D solid model of the curved moss-green ring sofa with two flat-cut wooden ends."""
    if yf > 27.6 or h < 0.0:
        return None

    r2_in = ((x - 24.0) / 10.6) ** 2 + ((yf - 23.3) / 5.6) ** 2
    if r2_in < 1.0:
        return None

    r2_out = ((x - 24.0) / 21.6) ** 2 + ((yf - 21.3) / 10.3) ** 2
    if r2_out > 1.0:
        return None

    r2_mid = ((x - 24.0) / 17.5) ** 2 + ((yf - 21.9) / 8.5) ** 2
    ang = math.degrees(math.atan2((yf - 22.8) / 8.0, (x - 24.0) / 15.0))
    d_seam = min(abs(ang - (-128.0)), abs(ang - (-52.0)))

    # Two flat-cut wooden ends facing the viewer at the front slice
    if yf >= 25.65:
        h_max = 9.2 if r2_mid >= 1.0 else 5.35
        if h > h_max:
            return None
        if yf >= 27.22:
            surf = "wood_end_front"
        elif h >= h_max - 0.42:
            surf = "wood_end_top"
        elif r2_mid >= 1.0 and r2_mid <= 1.14 and h > 5.35:
            surf = "wood_end_step"
        elif r2_in <= 1.12:
            surf = "wood_end_inner"
        else:
            surf = "wood_end_outer"
        return ("wood", surf, x, yf, h, 0.5, ang, d_seam)

    # Low wooden base plinth along the bottom of the curved sofa
    if h <= 1.35:
        return ("wood", "wood_plinth", x, yf, h, 0.0, ang, d_seam)

    # Curved outer moss-green backrest
    if r2_mid >= 1.0:
        h_back = 8.95
        if h > h_back:
            return None
        if h >= h_back - 0.42:
            surf = "back_top"
        elif r2_mid <= 1.13:
            surf = "back_inner_wall"
        else:
            surf = "back_outer_wall"
        return ("moss", surf, x, yf, h, 1.0, ang, d_seam)

    # Three broad curved moss-green seat cushions
    d_in = math.sqrt(r2_in) - 1.0
    d_mid = 1.0 - math.sqrt(r2_mid)
    u = d_in / (d_in + d_mid + 1e-6)
    seam_dip = -0.35 * (1.0 - d_seam / 3.2) if d_seam < 3.2 else 0.0
    h_cush = 5.0 + 0.5 * math.sin(math.pi * max(0.0, min(1.0, u))) + seam_dip

    if h > h_cush:
        return None
    surf = "seat_top" if h >= h_cush - 0.42 else "seat_inner_wall"
    return ("moss", surf, x, yf, h, u, ang, d_seam)


def make_storytime_ring_seat():
    """48x32 low moss-green sofa curving around an open center, 3 broad cushions, 2 flat wooden ends."""
    w_px, h_px = 48, 32
    img = Image.new("RGBA", (w_px, h_px), (0, 0, 0, 0))
    moss = PAL["moss"]
    ced = PAL["cedar"]
    ku = PAL["kuro"]
    asp = PAL["asphalt"]

    hits = [[None for _ in range(w_px)] for _ in range(h_px)]

    # Orthographic 3/4 raycast (y_screen = y_floor - h)
    for py in range(h_px):
        py_c = py + 0.5
        for px in range(w_px):
            x_c = px + 0.5
            h = 9.5
            while h >= 0.0:
                res = query_ring_seat_voxel(x_c, py_c + h, h)
                if res is not None:
                    hits[py][px] = res
                    break
                h -= 0.05

    # Shade materials with top-left directional lighting
    for py in range(h_px):
        for px in range(w_px):
            cell = hits[py][px]
            if cell is None:
                continue
            mat, surf, x, yf, h, u, ang, d_seam = cell

            # Check 4-connected silhouette boundary
            is_outer_edge = False
            for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                if not (0 <= nx < w_px and 0 <= ny < h_px) or hits[ny][nx] is None:
                    is_outer_edge = True
                    break

            if is_outer_edge:
                put(img, px, py, moss[0] if mat == "moss" else ced[0])
                continue

            if mat == "wood":
                is_left_end = px < 24
                if surf == "wood_end_top":
                    col = ced[6] if is_left_end else ced[5]
                elif surf == "wood_end_front":
                    base_idx = 4 if is_left_end else 3
                    # Flat-cut horizontal board woodgrain & top highlight bevel
                    up = hits[py - 1][px]
                    if up is not None and up[1] == "wood_end_top":
                        col = ced[5] if is_left_end else ced[4]
                    elif (py + (0 if is_left_end else 1)) % 3 == 0:
                        col = ced[base_idx - 1]
                    elif (px + py) % 7 == 0:
                        col = ced[base_idx + 1]
                    else:
                        col = ced[base_idx]
                    # Border outline between upper backrest post step and lower seat deck
                    left_c = hits[py][px - 1]
                    right_c = hits[py][px + 1]
                    if is_left_end and right_c is not None and right_c[0] == "moss":
                        col = ced[1]
                    elif (not is_left_end) and left_c is not None and left_c[0] == "moss":
                        col = ced[1]
                elif surf in ("wood_end_step", "wood_end_inner"):
                    col = ced[2] if is_left_end else ced[4]
                elif surf == "wood_end_outer":
                    col = ced[4] if is_left_end else ced[1]
                else:  # wood_plinth
                    up = hits[py - 1][px]
                    if up is not None and up[0] == "moss":
                        col = ced[1]
                    else:
                        col = ced[3] if px < 25 else ced[2]
                put(img, px, py, col)
            else:
                # Moss-green upholstery
                light_bias = (24.0 - x) / 22.0 + (18.0 - yf) / 16.0
                if surf == "back_top":
                    idx = 5 if light_bias > 0.15 else (4 if light_bias > -0.45 else 3)
                    col = moss[idx]
                elif surf == "back_inner_wall":
                    down = hits[py + 1][px]
                    if down is not None and down[1] == "seat_top":
                        col = moss[1]  # Deep tuck crease behind cushions
                    elif d_seam < 1.9:
                        col = moss[1]  # Backrest vertical seam alignment
                    else:
                        idx = 2 if x < 20 else (3 if x < 31 else 4)
                        col = moss[idx]
                elif surf == "back_outer_wall":
                    idx = 3 if px < 16 else (2 if px < 32 else 1)
                    col = moss[idx]
                elif surf == "seat_top":
                    down = hits[py + 1][px]
                    # Crease where cushion meets flat-cut wooden end cap
                    if down is not None and down[0] == "wood" and down[1].startswith("wood_end"):
                        col = moss[1]
                    elif d_seam < 1.8:
                        col = moss[1]  # Crisp division between the 3 broad seat cushions
                    elif d_seam < 5.2:
                        # Plump rounded cushion shoulder highlight beside seam
                        col = moss[5] if light_bias > -0.3 else moss[4]
                    else:
                        idx = 4
                        if u > 0.25 and u < 0.80 and light_bias > 0.1:
                            idx = 5
                        elif light_bias < -0.55:
                            idx = 3
                        col = moss[idx]
                else:  # seat_inner_wall (front vertical bullnose facing open center)
                    if d_seam < 2.0:
                        col = moss[0]
                    else:
                        idx = 3 if (px > 26 and py < 19) else 2
                        if py >= 18 and (px < 18 or px > 30):
                            idx = 1
                        col = moss[idx]
                put(img, px, py, col)

    # Crisp wooden end joinery details (dowel pegs & clean inner L-frame outline)
    for peg_x, peg_y in [(8, 21), (8, 25), (14, 25)]:
        if hits[peg_y][peg_x] is not None:
            put(img, peg_x, peg_y, ced[1])
            put(img, peg_x, peg_y - 1, ced[5])
    for peg_x, peg_y in [(39, 21), (39, 25), (33, 25)]:
        if hits[peg_y][peg_x] is not None:
            put(img, peg_x, peg_y, ced[1])
            put(img, peg_x, peg_y - 1, ced[4])

    # Subtle cushion button tufts centered on each of the 3 broad seat cushions
    for tx, ty in [(9, 16), (24, 11), (38, 16)]:
        put(img, tx, ty, moss[2])
        put(img, tx - 1, ty, moss[5] if tx <= 24 else moss[4])

    # Soft opaque contact shadow strictly under resting floor edges (preserving wide open center)
    for px in range(2, 46):
        # Find bottom-most solid pixel in outer flanks and flat wooden ends
        for py in range(h_px - 2, 14, -1):
            if hits[py][px] is not None and hits[py + 1][px] is None:
                # Only place ground shadow under outer base & two wooden ends, not floating inside back hole
                if py >= 26 or px <= 13 or px >= 34:
                    put(img, px, py + 1, ku[0] if (7 <= px <= 16 or 31 <= px <= 40) else asp[0])
                    if py + 2 < h_px and (8 <= px <= 15 or 32 <= px <= 39):
                        put(img, px, py + 2, asp[0])
                break

    return img


def make_manuscript_drum_case():
    """32x32 round burgundy manuscript case on two flat feet, circular front lid swung aside, cream books."""
    w_px, h_px = 32, 32
    img = Image.new("RGBA", (w_px, h_px), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    mp = PAL["maple"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    yl = PAL["yellow"]
    nv = PAL["navy"]
    tl = PAL["teal"]
    ms = PAL["moss"]
    ku = PAL["kuro"]
    asp = PAL["asphalt"]

    # Ground contact shadow under the two flat feet and drum belly (y=29..30)
    hline(img, 2, 18, 30, asp[0])
    hline(img, 3, 7, 30, ku[0])
    hline(img, 13, 17, 30, ku[0])
    hline(img, 8, 12, 29, ku[0])
    put(img, 19, 29, asp[0])

    # --- TWO FLAT WOODEN FEET (drawn before drum front rim so drum cradles onto them) ---
    # Left flat foot (x=2..7, y=25..29)
    rect(draw, 2, 26, 7, 29, fill=wd[3], outline=wd[0])
    hline(img, 3, 5, 26, wd[5])  # Visible 3/4 flat top step
    hline(img, 3, 5, 27, wd[5])
    put(img, 6, 27, wd[4])
    hline(img, 3, 4, 28, wd[4])
    hline(img, 5, 6, 28, wd[3])

    # Right flat foot (x=13..18, y=25..29)
    rect(draw, 13, 26, 18, 29, fill=wd[2], outline=wd[0])
    hline(img, 15, 17, 26, wd[4])  # Visible 3/4 flat top step
    hline(img, 15, 17, 27, wd[3])
    put(img, 14, 27, wd[3])
    hline(img, 14, 15, 28, wd[3])
    hline(img, 16, 17, 28, wd[2])

    # --- ROUND BURGUNDY DRUM BODY (3/4 top cylinder barrel + circular front rim) ---
    cx, cy_front, cy_back = 10.0, 18.0, 10.2
    r_out = 8.4
    r_in = 6.5

    drum_mask = [[False for _ in range(w_px)] for _ in range(h_px)]
    drum_zone = [[None for _ in range(w_px)] for _ in range(h_px)]

    for py in range(h_px):
        yc = py + 0.5
        for px in range(w_px):
            xc = px + 0.5
            dx = xc - cx
            if abs(dx) > r_out:
                continue
            d_front = math.hypot(dx, yc - cy_front)
            y_top_back = cy_back - math.sqrt(max(0.0, r_out * r_out - dx * dx))

            if d_front <= r_out:
                drum_mask[py][px] = True
                drum_zone[py][px] = "cavity" if d_front <= r_in else "front_rim"
            elif y_top_back <= yc <= cy_front:
                drum_mask[py][px] = True
                drum_zone[py][px] = "barrel_top"

    for py in range(h_px):
        yc = py + 0.5
        for px in range(w_px):
            if not drum_mask[py][px]:
                continue
            xc = px + 0.5
            dx = xc - cx
            zone = drum_zone[py][px]

            # Outer silhouette self-outline in dark burgundy maple[0]
            is_edge = False
            for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                if not (0 <= nx < w_px and 0 <= ny < h_px) or not drum_mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put(img, px, py, mp[0])
                continue

            if zone == "barrel_top":
                # Cylindrical top-left shading across curved top plane
                nx_norm = dx / r_out
                y_arc_back = cy_back - math.sqrt(max(0.0, r_out * r_out - dx * dx))
                y_arc_front = cy_front - math.sqrt(max(0.0, r_out * r_out - dx * dx))
                band_pos = yc - y_arc_back

                if nx_norm < -0.45:
                    col = mp[4]
                elif nx_norm < -0.05:
                    col = mp[5] if (2.0 < band_pos < 5.5) else mp[4]
                elif nx_norm < 0.38:
                    col = mp[3]
                elif nx_norm < 0.72:
                    col = mp[2]
                else:
                    col = mp[1]

                # Two embossed decorative leather/hoop ribs curving over the drum
                if abs(band_pos - 1.6) < 0.55 or abs(yc - (y_arc_front - 1.2)) < 0.55:
                    col = mp[5] if nx_norm < 0.1 else (mp[3] if nx_norm < 0.6 else mp[2])
                elif abs(band_pos - 2.4) < 0.45:
                    col = mp[2] if nx_norm < 0.2 else mp[1]
                put(img, px, py, col)

            elif zone == "front_rim":
                d_front = math.hypot(dx, yc - cy_front)
                light = (-dx - (yc - cy_front)) / (1.414 * r_out)
                if d_front <= r_in + 0.85:
                    # Crisp inner bezel around book cavity
                    col = mp[0] if light > -0.1 else mp[3]
                elif d_front >= r_out - 1.1 and yc < cy_front - 2.0:
                    # Upper front rim crest separating 3/4 barrel top from front face
                    col = mp[5] if dx < 1.5 else mp[4]
                else:
                    col = mp[4] if light > 0.35 else (mp[3] if light > -0.2 else mp[2])
                put(img, px, py, col)

            else:  # Dark recessed drum interior cavity
                col = dw[0] if (dx < 2.0 or yc < 17.0) else dw[1]
                put(img, px, py, col)

    # Small brass carrying ring plate on top center of the drum barrel
    hline(img, 9, 11, 4, yl[4])
    put(img, 9, 5, yl[5])
    put(img, 10, 5, mp[1])
    put(img, 11, 5, yl[2])

    # Left brass latch catch on drum rim (matches clasp on swung-open lid)
    put(img, 1, 17, yl[0])
    put(img, 1, 18, yl[5])
    put(img, 2, 18, yl[3])
    put(img, 1, 19, yl[0])

    # --- TIGHT STACK OF FOUR CREAM-EDGED BOOKS INSIDE THE OPEN DRUM (y=13..24) ---
    # Book 1 (top book: x=6..14, y=13..15 — visible 3/4 teal leather top cover + cream pages)
    hline(img, 6, 11, 13, tl[3])
    hline(img, 12, 14, 13, tl[2])
    put(img, 6, 14, tl[1])
    hline(img, 7, 11, 14, cr[6])
    hline(img, 12, 13, 14, cr[4])
    put(img, 14, 14, tl[1])
    put(img, 6, 15, tl[0])
    hline(img, 7, 10, 15, cr[5])
    hline(img, 11, 13, 15, cr[3])
    put(img, 14, 15, tl[0])

    # Book 2 (upper-middle wide book: x=5..15, y=16..18 — walnut cover + gold clasp + cream pages)
    hline(img, 5, 11, 16, wd[4])
    hline(img, 12, 15, 16, wd[2])
    put(img, 10, 16, yl[5])  # Tiny brass book clasp
    put(img, 5, 17, wd[2])
    hline(img, 6, 11, 17, cr[6])
    hline(img, 12, 14, 17, cr[4])
    put(img, 15, 17, wd[1])
    put(img, 5, 18, wd[1])
    hline(img, 6, 10, 18, cr[5])
    hline(img, 11, 14, 18, cr[3])
    put(img, 15, 18, wd[1])

    # Book 3 (lower-middle wide book: x=5..15, y=19..21 — navy cover + cream pages)
    hline(img, 5, 11, 19, nv[3])
    hline(img, 12, 15, 19, nv[1])
    put(img, 5, 20, nv[2])
    hline(img, 6, 11, 20, cr[6])
    hline(img, 12, 14, 20, cr[4])
    put(img, 15, 20, nv[1])
    put(img, 5, 21, nv[0])
    hline(img, 6, 10, 21, cr[4])
    hline(img, 11, 14, 21, cr[3])
    put(img, 15, 21, nv[0])

    # Book 4 (bottom book: x=6..14, y=22..24 — moss-leather cover + cream pages)
    hline(img, 6, 11, 22, ms[2])
    hline(img, 12, 14, 22, ms[1])
    put(img, 6, 23, ms[1])
    hline(img, 7, 11, 23, cr[5])
    hline(img, 12, 13, 23, cr[3])
    put(img, 14, 23, ms[0])
    hline(img, 7, 10, 24, cr[3])
    hline(img, 11, 12, 24, cr[2])

    # --- SWUNG-ASIDE CIRCULAR FRONT LID (x=19..30, y=9..26) ---
    cx_lf, cy_lf, rx_lf, ry_lf = 24.0, 18.2, 5.0, 7.9
    cx_lb, cy_lb, rx_lb, ry_lb = 25.1, 17.0, 5.0, 7.9

    lid_mask = [[False for _ in range(w_px)] for _ in range(h_px)]
    lid_zone = [[None for _ in range(w_px)] for _ in range(h_px)]

    for py in range(h_px):
        yc = py + 0.5
        for px in range(19, w_px):
            xc = px + 0.5
            df = ((xc - cx_lf) / rx_lf) ** 2 + ((yc - cy_lf) / ry_lf) ** 2
            db = ((xc - cx_lb) / rx_lb) ** 2 + ((yc - cy_lb) / ry_lb) ** 2
            # Interpolated sweep between front lip and back cap shell for 3/4 lid depth
            dm = ((xc - 24.55) / rx_lf) ** 2 + ((yc - 17.6) / ry_lf) ** 2
            if df <= 1.0:
                lid_mask[py][px] = True
                d_inner = ((xc - 23.85) / 3.3) ** 2 + ((yc - 18.2) / 5.9) ** 2
                lid_zone[py][px] = "lid_cavity" if d_inner <= 1.0 else "lid_rim"
            elif db <= 1.0 or dm <= 1.0:
                lid_mask[py][px] = True
                lid_zone[py][px] = "lid_side"

    for py in range(h_px):
        yc = py + 0.5
        for px in range(19, w_px):
            if not lid_mask[py][px]:
                continue
            xc = px + 0.5
            is_edge = False
            for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                if not (0 <= nx < w_px and 0 <= ny < h_px) or not lid_mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put(img, px, py, mp[0])
                continue

            lz = lid_zone[py][px]
            if lz == "lid_side":
                # 3/4 outer thickness of the swung-open round cap lid
                col = mp[5] if yc < 13.0 else (mp[4] if yc < 17.5 else mp[2])
                put(img, px, py, col)
            elif lz == "lid_rim":
                col = mp[4] if (yc < 16.5 or xc < 22.5) else mp[3]
                put(img, px, py, col)
            else:  # lid_cavity (recessed circular inner lining of lid)
                if xc < 22.3 or yc < 14.0:
                    col = mp[0]
                elif xc > 25.3 and yc > 20.0:
                    col = mp[2]
                else:
                    col = mp[1]
                put(img, px, py, col)

    # Decorative inner brass keeper rivet inside the circular lid
    put(img, 24, 18, yl[4])
    put(img, 24, 19, yl[1])

    # Two brass hinges joining the drum's right circular rim to the swung-aside lid
    for hy in (14, 21):
        put(img, 18, hy, yl[5])
        put(img, 19, hy, yl[4])
        put(img, 18, hy + 1, yl[2])
        put(img, 19, hy + 1, yl[0])

    # Protruding brass latch hasp on the outer right rim of the swung lid
    put(img, 30, 17, yl[0])
    put(img, 29, 18, yl[4])
    put(img, 30, 18, yl[5])
    put(img, 30, 19, yl[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tilted-ink-cabinet", (32, 48), make_tilted_ink_cabinet()),
        ("fa-storytime-ring-seat", (48, 32), make_storytime_ring_seat()),
        ("fa-manuscript-drum-case", (32, 32), make_manuscript_drum_case()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()