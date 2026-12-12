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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_iron_screw_pair():
    """32x16 px: Two forearm-thick iron screws lying head to tail with broad square heads
    at opposite ends and three deep diagonal ridges across each shaft."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    st = PAL["steel"]
    sh = PAL["asphalt"]

    # --- Ground contact shadows (opaque dark ramp shades) ---
    # Shadow under back screw left square head & shaft gap
    for x in range(2, 8):
        set_px(img, x, 8, sh[0])
    set_px(img, 1, 8, sh[1])
    for x in range(8, 24):
        set_px(img, x, 7, sh[0])
    # Shadow under front screw tip, shaft, and right square head
    set_px(img, 3, 13, sh[1])
    for x in range(4, 6):
        set_px(img, x, 13, sh[0])
    for x in range(6, 24):
        set_px(img, x, 14, sh[0])
    set_px(img, 6, 14, sh[1])
    for x in range(25, 30):
        set_px(img, x, 15, sh[0])
    set_px(img, 24, 15, sh[1])
    set_px(img, 30, 15, sh[1])

    # =========================================================
    # BACK SCREW (Top row: Broad Square Head on LEFT x=1..7, y=0..7;
    # Shaft + Tip going RIGHT x=8..29, y=1..6)
    # =========================================================
    # 1. Broad Square Head (x=1..7, y=0..7)
    fill_rect(img, 1, 0, 7, 7, st[0])  # crisp 90-deg square block outline
    # Top plane of square head (y=1..3 -> 3px visible top plane above 3px front plane)
    fill_rect(img, 2, 1, 6, 2, st[5])
    for x in range(2, 5):
        set_px(img, x, 1, st[6])  # top-left light
    set_px(img, 2, 2, st[6])
    set_px(img, 6, 2, st[4])
    set_px(img, 5, 2, st[4])  # subtle iron pit detail
    # Front-top crisp 90-degree edge of square head (y=3)
    for x in range(2, 6):
        set_px(img, x, 3, st[6] if x <= 3 else st[5])
    set_px(img, 6, 3, st[4])
    # Front vertical face of square head (y=4..6)
    fill_rect(img, 2, 4, 6, 5, st[3])
    set_px(img, 2, 4, st[4])
    fill_rect(img, 5, 4, 6, 5, st[2])
    fill_rect(img, 2, 6, 6, 6, st[1])
    set_px(img, 2, 6, st[2])
    # Right shoulder transition into round shaft at x=7, y=2..5
    for y, c in [(2, st[2]), (3, st[3]), (4, st[1]), (5, st[0])]:
        set_px(img, 7, y, c)

    # 2. Back Screw Shaft (x=8..23, y=1..6) & Tapered Point (x=24..29)
    for x in range(8, 24):
        set_px(img, x, 1, st[0])  # top outline
        set_px(img, x, 2, st[5])  # top lit plane
        set_px(img, x, 3, st[4])  # upper-mid plane
        set_px(img, x, 4, st[3])  # front plane
        set_px(img, x, 5, st[2])  # lower shaded cylinder
        set_px(img, x, 6, st[0])  # bottom outline
    # Slight collar shadow right next to square head at x=8
    set_px(img, 8, 2, st[3])
    set_px(img, 8, 3, st[2])
    set_px(img, 8, 4, st[1])
    set_px(img, 8, 5, st[1])

    # Tapered tip of back screw (x=24..29, behind/above front screw's head)
    for x in (24, 25):
        set_px(img, x, 2, st[0])
        set_px(img, x, 3, st[5] if x == 24 else st[4])
        set_px(img, x, 4, st[3])
        set_px(img, x, 5, st[1])
        set_px(img, x, 6, st[0])
    for x in (26, 27):
        set_px(img, x, 2, st[0])
        set_px(img, x, 3, st[4])
        set_px(img, x, 4, st[2])
        set_px(img, x, 5, st[0])
    set_px(img, 28, 3, st[0])
    set_px(img, 28, 4, st[3])
    set_px(img, 28, 5, st[0])
    set_px(img, 29, 4, st[0])

    # 3. Three Deep Diagonal Ridges across Back Shaft (centers around x=11, 16, 21)
    for rx in (10, 15, 20):
        # Deep carved diagonal groove immediately left/right of crest
        set_px(img, rx - 1, 2, st[1])
        set_px(img, rx - 1, 3, st[1])
        set_px(img, rx, 3, st[0])
        set_px(img, rx, 4, st[0])
        set_px(img, rx + 1, 4, st[1])
        set_px(img, rx + 1, 5, st[0])

        # Protruding diagonal ridge crest (slopes top-left to bottom-right)
        # Top tooth protrusion
        set_px(img, rx, 0, st[0])
        set_px(img, rx + 1, 0, st[0])
        set_px(img, rx, 1, st[5])
        set_px(img, rx + 1, 1, st[6])
        # Gleaming diagonal crest across shaft body
        set_px(img, rx + 1, 2, st[6])
        set_px(img, rx + 2, 2, st[5])
        set_px(img, rx + 1, 3, st[5])
        set_px(img, rx + 2, 3, st[5])
        set_px(img, rx + 2, 4, st[4])
        set_px(img, rx + 2, 5, st[3])
        # Bottom tooth protrusion (interlocks cleanly in y=7 without hitting front teeth)
        set_px(img, rx + 2, 6, st[2])
        set_px(img, rx + 2, 7, st[0])

        # Trailing deep shadow groove on right side of ridge
        if rx + 3 <= 23:
            set_px(img, rx + 3, 2, st[2])
            set_px(img, rx + 3, 3, st[1])
            set_px(img, rx + 3, 4, st[1])
            set_px(img, rx + 3, 5, st[1])

    # =========================================================
    # FRONT SCREW (Bottom row: Tip on LEFT x=2..7, Shaft x=8..23, y=8..13;
    # Broad Square Head on RIGHT x=24..30, y=7..14)
    # =========================================================
    # 1. Tapered Tip on LEFT (x=2..7)
    set_px(img, 2, 10, st[0])
    set_px(img, 2, 11, st[0])

    set_px(img, 3, 9, st[0])
    set_px(img, 3, 10, st[5])
    set_px(img, 3, 11, st[2])
    set_px(img, 3, 12, st[0])

    for x in (4, 5):
        set_px(img, x, 9, st[0])
        set_px(img, x, 10, st[5])
        set_px(img, x, 11, st[3] if x == 5 else st[2])
        set_px(img, x, 12, st[0])

    for x in (6, 7):
        set_px(img, x, 8, st[0])
        set_px(img, x, 9, st[5])
        set_px(img, x, 10, st[4])
        set_px(img, x, 11, st[3])
        set_px(img, x, 12, st[1])
        set_px(img, x, 13, st[0])

    # 2. Front Screw Shaft (x=8..23, y=8..13)
    for x in range(8, 24):
        set_px(img, x, 8, st[0])   # top outline
        set_px(img, x, 9, st[5])   # top lit plane
        set_px(img, x, 10, st[4])  # upper-mid plane
        set_px(img, x, 11, st[3])  # front plane
        set_px(img, x, 12, st[2])  # lower shaded cylinder
        set_px(img, x, 13, st[0])  # bottom outline

    # 3. Three Deep Diagonal Ridges across Front Shaft (offset so teeth interlock)
    for rx in (8, 13, 18):
        # Deep dark diagonal groove
        set_px(img, rx, 9, st[1])
        set_px(img, rx, 10, st[0])
        set_px(img, rx + 1, 10, st[0])
        set_px(img, rx + 1, 11, st[0])
        set_px(img, rx + 2, 11, st[1])
        set_px(img, rx + 2, 12, st[0])

        # Protruding diagonal ridge crest
        set_px(img, rx + 1, 7, st[0])
        set_px(img, rx + 1, 8, st[6])
        set_px(img, rx + 2, 8, st[5])
        set_px(img, rx + 1, 9, st[6])
        set_px(img, rx + 2, 9, st[6])
        set_px(img, rx + 2, 10, st[5])
        set_px(img, rx + 3, 10, st[5])
        set_px(img, rx + 3, 11, st[4])
        set_px(img, rx + 3, 12, st[3])
        # Bottom tooth protrusion
        set_px(img, rx + 3, 13, st[2])
        set_px(img, rx + 3, 14, st[0])
        set_px(img, rx + 3, 15, sh[0])

        # Trailing groove shadow
        if rx + 4 <= 23:
            set_px(img, rx + 4, 9, st[2])
            set_px(img, rx + 4, 10, st[1])
            set_px(img, rx + 4, 11, st[1])
            set_px(img, rx + 4, 12, st[1])

    # Collar shadow right next to right square head at x=23
    set_px(img, 23, 9, st[3])
    set_px(img, 23, 10, st[2])
    set_px(img, 23, 11, st[1])
    set_px(img, 23, 12, st[1])

    # 4. Front Screw Broad Square Head on RIGHT (x=24..30, y=7..14)
    fill_rect(img, 24, 7, 30, 14, st[0])
    # Top plane of right square head (y=8..10 -> 3px visible top plane)
    fill_rect(img, 25, 8, 29, 9, st[5])
    for x in range(25, 28):
        set_px(img, x, 8, st[6])
    set_px(img, 25, 9, st[6])
    set_px(img, 29, 8, st[4])
    set_px(img, 29, 9, st[4])
    set_px(img, 28, 9, st[4])
    # Crisp 90-degree front-top edge (y=10)
    for x in range(25, 29):
        set_px(img, x, 10, st[6] if x <= 26 else st[5])
    set_px(img, 29, 10, st[4])
    # Front vertical face of right square head (y=11..13)
    fill_rect(img, 25, 11, 29, 12, st[3])
    set_px(img, 25, 11, st[4])
    fill_rect(img, 28, 11, 29, 12, st[2])
    fill_rect(img, 25, 13, 29, 13, st[1])
    set_px(img, 25, 13, st[2])
    # Left shoulder seam where shaft joins square head (x=24, y=9..12)
    for y, c in [(9, st[2]), (10, st[3]), (11, st[1]), (12, st[0])]:
        set_px(img, 24, y, c)

    return img


def draw_copper_bathtub_plug():
    """32x32 px: Giant tapered copper bath plug sitting flat on its narrow end,
    with a thick upright pull ring and a dark rubber band around its sloping front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cu = PAL["aka"]      # 8 copper shades: dark plum-copper #2b1430 -> bright peach-copper #f0cc9c
    rb = PAL["asphalt"]  # 6 dark rubber & shadow shades

    cx = 15.5
    # Top circular plane: center (15.5, 12.5), rx=11.8, ry=4.6 (y=8..17)
    # Bottom flat narrow end: center (15.5, 26.5), rx=7.4, ry=2.6 (y=24..29)
    yc_top, rx_top, ry_top = 12.5, 11.8, 4.6
    yc_bot, rx_bot, ry_bot = 26.5, 7.4, 2.6

    # 1. Soft Ground Contact Shadow beneath narrow bottom base
    for y in range(26, 31):
        for x in range(5, 27):
            d = ((x - cx) / 9.4) ** 2 + ((y - 28.2) / 2.5) ** 2
            if d <= 1.0:
                set_px(img, x, y, rb[0] if d < 0.68 else rb[1])

    # 2. Tapered Copper Frustum Body (sloping front & narrow bottom base)
    body_mask = set()
    t_map = {}
    nx_map = {}
    for y in range(8, 30):
        for x in range(3, 29):
            # Test across slices t in [0, 1] from top disc to flat narrow bottom
            best_d = 999.0
            best_t = 0.0
            for step in range(81):
                t = step / 80.0
                yc = yc_top + t * (yc_bot - yc_top)
                rx = rx_top + t * (rx_bot - rx_top)
                ry = ry_top + t * (ry_bot - ry_top)
                d = ((x - cx) / rx) ** 2 + ((y - yc) / ry) ** 2
                if d < best_d:
                    best_d = d
                    best_t = t
            if best_d <= 1.0:
                body_mask.add((x, y))
                rx_here = rx_top + best_t * (rx_bot - rx_top)
                t_map[(x, y)] = best_t
                nx_map[(x, y)] = max(-1.0, min(1.0, (x - cx) / rx_here))

    # Shade sloping copper walls
    for (x, y) in body_mask:
        is_edge = any((x + dx, y + dy) not in body_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            set_px(img, x, y, cu[0])
        else:
            nx = nx_map[(x, y)]
            # Classic cylindrical/conical metallic reflection with top-left light
            if nx < -0.76:
                col = cu[3]  # left Fresnel rim
            elif nx < -0.56:
                col = cu[5]
            elif nx < -0.34:
                col = cu[7] if y < 21 else cu[6]  # specular vertical-tapered sheen
            elif nx < -0.12:
                col = cu[6] if y < 21 else cu[5]
            elif nx < 0.18:
                col = cu[4]
            elif nx < 0.48:
                col = cu[3]
            elif nx < 0.76:
                col = cu[2]
            else:
                col = cu[1]
            # Subtle hammered facet accents
            if (x + y * 2) % 11 == 0 and -0.1 < nx < 0.5 and 18 <= y <= 27:
                col = cu[3] if col == cu[4] else col
            set_px(img, x, y, col)

    # 3. Dark Rubber Band wrapping around the sloping front (protrudes 1px on sloping sides)
    t1, t2 = 0.34, 0.66
    band_mask = set()
    band_nx = {}
    band_v = {}
    for y in range(15, 27):
        for x in range(3, 29):
            # Front surface band span between slice t1 and slice t2 with +0.75px radial bulge
            rx1 = (rx_top + t1 * (rx_bot - rx_top)) + 0.75
            ry1 = (ry_top + t1 * (ry_bot - ry_top)) + 0.25
            yc1 = yc_top + t1 * (yc_bot - yc_top)

            rx2 = (rx_top + t2 * (rx_bot - rx_top)) + 0.75
            ry2 = (ry_top + t2 * (ry_bot - ry_top)) + 0.25
            yc2 = yc_top + t2 * (yc_bot - yc_top)

            # Interpolate maximum band width at this y
            best_in = False
            u_norm = 0.0
            v_norm = 0.5
            for step in range(33):
                s = step / 32.0
                t = t1 + s * (t2 - t1)
                yc = yc_top + t * (yc_bot - yc_top)
                rx = (rx_top + t * (rx_bot - rx_top)) + 0.75
                ry = (ry_top + t * (ry_bot - ry_top)) + 0.25
                if abs(x - cx) <= rx:
                    u = (x - cx) / rx
                    y_front = yc + ry * math.sqrt(max(0.0, 1.0 - u * u))
                    if abs(y - y_front) <= 0.72:
                        best_in = True
                        u_norm = u
                        v_norm = s
                        break
            # Also fill strictly between y_front(t1) and y_front(t2) so no gaps appear
            if not best_in and abs(x - cx) <= rx1:
                u1 = (x - cx) / rx1
                yf1 = yc1 + ry1 * math.sqrt(max(0.0, 1.0 - u1 * u1))
                if abs(x - cx) <= rx2:
                    u2 = (x - cx) / rx2
                    yf2 = yc2 + ry2 * math.sqrt(max(0.0, 1.0 - u2 * u2))
                    if yf1 - 0.35 <= y <= yf2 + 0.35:
                        best_in = True
                        u_norm = 0.5 * (u1 + u2)
                        v_norm = (y - yf1) / max(1.0, (yf2 - yf1))
            if best_in:
                band_mask.add((x, y))
                band_nx[(x, y)] = u_norm
                band_v[(x, y)] = v_norm

    for (x, y) in band_mask:
        is_edge = any((x + dx, y + dy) not in band_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            set_px(img, x, y, rb[0])  # own dark rubber outline (#1c1a2c)
        else:
            nx = band_nx[(x, y)]
            v = band_v[(x, y)]
            if nx < -0.25 and v < 0.55:
                col = rb[4]  # matte rubber top-left sheen
            elif nx < 0.15 and v < 0.65:
                col = rb[3]
            elif nx < 0.50:
                col = rb[2]
            else:
                col = rb[1]
            set_px(img, x, y, col)

    # 4. Wide Circular Top Plane of the Copper Plug (3/4 ellipse centered at (15.5, 12.5))
    top_mask = set()
    for y in range(7, 19):
        for x in range(3, 29):
            d = ((x - cx) / rx_top) ** 2 + ((y - yc_top) / ry_top) ** 2
            if d <= 1.0:
                top_mask.add((x, y))

    for (x, y) in top_mask:
        dx_n = (x - cx) / rx_top
        dy_n = (y - yc_top) / ry_top
        r_sq = dx_n * dx_n + dy_n * dy_n
        is_outer_edge = any(
            (x + dx, y + dy) not in top_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer_edge:
            if y <= yc_top + 0.6:
                # Back & outer side outline of plug
                set_px(img, x, y, cu[0])
            else:
                # Crisp front bevel highlight separating top plane from sloping front wall
                if dx_n < -0.15:
                    set_px(img, x, y, cu[7])
                elif dx_n < 0.35:
                    set_px(img, x, y, cu[6])
                else:
                    set_px(img, x, y, cu[4])
        else:
            # Recessed inner bath-plug dish vs raised outer rim
            if r_sq > 0.60:
                # Raised flat rim around top plane
                lit = -0.65 * dx_n - 0.55 * dy_n
                if lit > 0.28:
                    col = cu[6]
                elif lit > -0.15:
                    col = cu[5]
                else:
                    col = cu[4]
            elif r_sq > 0.46:
                # Subtle inner recessed step ring (top-left inner wall in shadow, bottom-right catches light)
                step_lit = 0.6 * dx_n + 0.7 * dy_n
                col = cu[6] if step_lit > 0.2 else (cu[2] if step_lit < -0.1 else cu[3])
            else:
                # Flat inner copper disc
                lit = -0.6 * dx_n - 0.5 * dy_n
                if lit > 0.20:
                    col = cu[6]
                elif lit > -0.15:
                    col = cu[5]
                else:
                    col = cu[4]
            set_px(img, x, y, col)

    # Dark crease immediately below the bright front rim bevel for crisp plane separation
    for (x, y) in top_mask:
        if y > yc_top + 1.0 and (x, y + 1) not in top_mask and (x, y + 1) in body_mask:
            if 5 <= x <= 26:
                nx = (x - cx) / rx_top
                set_px(img, x, y + 1, cu[3] if nx < -0.1 else (cu[2] if nx < 0.4 else cu[1]))

    # 5. Center Staple Boss & Cast Shadow on Top Plane, plus Thick Upright Pull Ring
    # Cast shadow from upright ring/boss toward bottom-right on the copper top disc
    for (sx, sy, sc) in [
        (16, 13, cu[2]), (17, 13, cu[1]), (18, 13, cu[1]), (19, 13, cu[2]), (20, 13, cu[3]),
        (15, 14, cu[2]), (16, 14, cu[1]), (17, 14, cu[2]), (18, 14, cu[2]), (19, 14, cu[3]),
        (18, 12, cu[2]), (19, 12, cu[3]),
    ]:
        set_px(img, sx, sy, sc)

    # Thick upright pull ring: outer radius 5.6 centered at (15.5, 7.5) -> x=10..21, y=2..13
    # Inner hole radius 2.5 -> clear opening x=14..17, y=5..9
    rcx, rcy = 15.5, 7.5
    ring_mask = set()
    for y in range(1, 15):
        for x in range(9, 23):
            dist = math.hypot(x - rcx, y - rcy)
            if 2.35 <= dist <= 5.65:
                ring_mask.add((x, y))

    # Add central mounting staple base at y=12..14, x=13..18 anchoring ring to top plane
    staple_pixels = set()
    for x in range(13, 19):
        for y in range(12, 15):
            if y == 14 and x in (13, 18):
                continue
            staple_pixels.add((x, y))

    for (x, y) in ring_mask:
        is_edge = any((x + dx, y + dy) not in ring_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            set_px(img, x, y, cu[0])
        else:
            ang_x = (x - rcx) / 5.5
            ang_y = (y - rcy) / 5.5
            lit = -0.7 * ang_x - 0.7 * ang_y
            if lit > 0.45:
                col = cu[7]
            elif lit > 0.15:
                col = cu[6]
            elif lit > -0.15:
                col = cu[5]
            elif lit > -0.45:
                col = cu[3]
            else:
                col = cu[2]
            set_px(img, x, y, col)

    # Render mounting staple collar clamping the bottom of the upright ring onto the plug top
    for (x, y) in staple_pixels:
        if y == 14 or x in (13, 18):
            set_px(img, x, y, cu[0])
        elif y == 12:
            set_px(img, x, y, cu[6] if x <= 15 else cu[4])
        else:
            set_px(img, x, y, cu[5] if x <= 15 else cu[2])

    return img


def draw_brass_french_horn():
    """32x32 px: A dented brass horn lying on a folded gray pad, its tubing forming
    one broad loop beside a flared bell whose dark mouth faces forward."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pad = PAL["pavement"]  # 7 gray cloth shades
    br = PAL["yellow"]     # 6 brass shades (#4a3020 -> #f8eca0)
    dk = PAL["cha"]        # dark warm cavity shades (#24142a, #3d1f30) for deep bell mouth
    sh = PAL["asphalt"]    # ground contact shadow under pad

    # =========================================================
    # 1. FOLDED GRAY PAD IN 3/4 TOP-DOWN PERSPECTIVE
    # =========================================================
    # Soft opaque ground contact shadow under the folded pad
    for x in range(3, 29):
        set_px(img, x, 30, sh[0])
    set_px(img, 2, 29, sh[0])
    set_px(img, 29, 29, sh[0])
    for y in range(9, 29):
        set_px(img, 30, y, sh[1] if y < 14 else sh[0])

    # Top plane of folded pad (y=6..24, slightly wider toward front for 3/4 perspective)
    pad_interior = set()
    for y in range(6, 25):
        t = (y - 6) / 18.0
        x_left = int(round(3.4 - 2.2 * t))
        x_right = int(round(27.0 + 2.0 * t))
        if y == 6:
            for x in range(x_left + 1, x_right):
                set_px(img, x, y, pad[0])
        else:
            set_px(img, x_left, y, pad[0])
            set_px(img, x_right, y, pad[0])
            for x in range(x_left + 1, x_right):
                pad_interior.add((x, y))
                # Smooth top-left cloth lighting + subtle soft diagonal weave folds
                lit = -0.55 * ((x - 15.0) / 14.0) - 0.45 * ((y - 15.0) / 10.0)
                fold_wave = 0.08 * math.sin((x * 0.45) + (y * 0.55))
                val = lit + fold_wave
                if val > 0.36:
                    c = pad[6] if (x < 9 and y < 10) else pad[5]
                elif val > -0.08:
                    c = pad[4]
                else:
                    c = pad[3]
                set_px(img, x, y, c)

    # Thick 2-layer folded front edge of the gray pad (y=25..29)
    # Upper folded lip (y=25), horizontal fold seam (y=26), lower folded layer (y=27..28), bottom outline (y=29)
    for x in range(1, 30):
        if x == 1:
            # Left rounded U-fold spine connecting top layer into bottom layer
            for y in range(24, 28):
                set_px(img, 1, y, pad[0])
        elif x == 2:
            set_px(img, 2, 25, pad[5])
            set_px(img, 2, 26, pad[4])  # continuous U-turn cloth fold on left!
            set_px(img, 2, 27, pad[3])
            set_px(img, 2, 28, pad[0])
        elif x == 29:
            for y in range(25, 29):
                set_px(img, 29, y, pad[0])
        else:
            # y=25: front lip of top layer
            set_px(img, x, 25, pad[5] if x < 9 else (pad[4] if x < 21 else pad[3]))
            # y=26: deep horizontal fold seam between upper and lower cloth halves
            if x == 3:
                set_px(img, x, 26, pad[3])  # smooth inner turn of U-fold
            elif x == 28:
                set_px(img, x, 26, pad[0])  # tucked seam notch on right
            else:
                set_px(img, x, 26, pad[1] if x < 20 else pad[0])
            # y=27..28: lower folded cloth layer
            set_px(img, x, 27, pad[3] if x < 12 else (pad[2] if x < 24 else pad[1]))
            set_px(img, x, 28, pad[2] if x < 15 else pad[1])
            # y=29: bottom outline of pad
            set_px(img, x, 29, pad[0])

    # =========================================================
    # 2. CONTACT SHADOW OF BRASS HORN ON THE GRAY PAD
    # =========================================================
    def darken_pad(px, py, level=1):
        if (px, py) in pad_interior:
            set_px(img, px, py, pad[1] if level >= 2 else pad[2])

    # Shadow under broad loop (shifted +1x, +2y)
    lcx, lcy = 11.0, 15.2
    for y in range(8, 25):
        for x in range(3, 22):
            ro = ((x - (lcx + 0.8)) / 8.3) ** 2 + ((y - (lcy + 1.6)) / 6.8) ** 2
            ri = ((x - (lcx + 0.8)) / 3.9) ** 2 + ((y - (lcy + 1.6)) / 2.9) ** 2
            if ri >= 1.0 and ro <= 1.05:
                darken_pad(x, y, 2 if ro < 0.88 else 1)

    # Shadow under flared bell on right side of pad
    for y in range(12, 25):
        for x in range(16, 29):
            d_bell = ((x - 23.0) / 6.8) ** 2 + ((y - 22.8) / 4.8) ** 2
            if d_bell <= 1.05:
                darken_pad(x, y, 2 if d_bell < 0.8 else 1)

    # =========================================================
    # 3. BRASS HORN: LEADPIPE, BROAD LOOP & VALVE BRACE
    # =========================================================
    # Leadpipe & flared mouthpiece emerging at upper-left (x=2..7, y=4..10)
    lead_pts = set()
    for step in range(25):
        t = step / 24.0
        px = 2.5 + t * 4.5
        py = 5.2 + t * 4.8
        for y in range(3, 12):
            for x in range(1, 10):
                r_lim = 1.65 if t < 0.16 else 1.35
                if math.hypot(x - px, y - py) <= r_lim:
                    lead_pts.add((x, y))

    for (x, y) in lead_pts:
        is_edge = any((x + dx, y + dy) not in lead_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            set_px(img, x, y, br[0])
        else:
            set_px(img, x, y, br[5] if (x + y) <= 10 else br[3])
    # Tiny dark mouthpiece opening at tip (2, 5)
    set_px(img, 2, 4, br[0])
    set_px(img, 3, 4, br[0])
    set_px(img, 1, 5, br[0])
    set_px(img, 2, 5, br[5])
    set_px(img, 1, 6, br[0])

    # Broad Oval Loop of Tubing: center (11.0, 15.2), rx_mid=6.0, ry_mid=4.9, tube radius ~2.15 px
    loop_mask = set()
    loop_norm = {}
    for y in range(7, 24):
        for x in range(2, 21):
            # Dent 1 silhouette bite on outer-left arc (x=3, y=14..15 pushed inward!)
            if x <= 3 and y in (14, 15):
                continue
            # Find closest point on centerline ellipse (rx=6.0, ry=4.9)
            best_d = 999.0
            best_dx, best_dy = 0.0, 0.0
            for a_step in range(72):
                ang = (a_step / 72.0) * 2.0 * math.pi
                ex = lcx + 6.0 * math.cos(ang)
                ey = lcy + 4.9 * math.sin(ang)
                d = math.hypot(x - ex, y - ey)
                if d < best_d:
                    best_d = d
                    best_dx = x - ex
                    best_dy = y - ey
            if best_d <= 2.22:
                loop_mask.add((x, y))
                loop_norm[(x, y)] = (best_dx / 2.22, best_dy / 2.22)

    # Compact rotary valve cluster hugging inner-right of loop (leaving 5x5 open gray pad window!)
    valve_mask = set()
    for y in range(13, 18):
        for x in range(13, 17):
            if (x, y) not in ((13, 13), (13, 17)):
                valve_mask.add((x, y))

    for (x, y) in valve_mask:
        is_edge = any(
            (x + dx, y + dy) not in valve_mask and (x + dx, y + dy) not in loop_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            set_px(img, x, y, br[0])
        else:
            set_px(img, x, y, br[3])
    # Two bright rotary valve caps
    set_px(img, 14, 14, br[5])
    set_px(img, 15, 14, br[4])
    set_px(img, 14, 16, br[5])
    set_px(img, 15, 16, br[4])
    set_px(img, 14, 15, br[1])

    # Render Broad Loop with 3D cylindrical tube shading
    for (x, y) in loop_mask:
        is_edge = any((x + dx, y + dy) not in loop_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            set_px(img, x, y, br[0])
        else:
            nx, ny = loop_norm[(x, y)]
            # Top plane of tube (ny < 0) lit from top-left; front/lower face (ny > 0) shaded
            lit = -0.55 * nx - 0.75 * ny
            if lit > 0.38:
                c = br[5]
            elif lit > 0.08:
                c = br[4]
            elif lit > -0.22:
                c = br[3]
            elif lit > -0.52:
                c = br[2]
            else:
                c = br[1]
            set_px(img, x, y, c)

    # Sculpt Dent 1 on the left outer loop (reverse-lit concave ding + dented kink at x=4..6, y=13..16)
    set_px(img, 4, 14, br[0])
    set_px(img, 4, 15, br[0])
    set_px(img, 5, 13, br[2])
    set_px(img, 5, 14, br[0])  # deep concave dent shadow
    set_px(img, 5, 15, br[1])
    set_px(img, 6, 14, br[2])
    set_px(img, 6, 15, br[5])  # bright bottom-right dent rim catchlight
    set_px(img, 5, 16, br[5])

    # Small Dent 3 nick on lower front arc of loop (x=10..12, y=19..21)
    set_px(img, 10, 20, br[1])
    set_px(img, 11, 20, br[0])
    set_px(img, 11, 21, br[5])
    set_px(img, 12, 20, br[4])

    # =========================================================
    # 4. FLARED BELL HOOD & FORWARD-FACING DARK MOUTH (Right Side)
    # =========================================================
    # Smooth curved conical throat sweeping from top of loop (x~15, y~9.5) over to right
    # and flaring forward into the 14x9 forward-facing bell rim at (22.5, 21.8)!
    bell_hood_mask = set()
    bell_u = {}
    bell_s = {}
    for step in range(91):
        s = step / 90.0
        # Spine curves from top-right of loop (15.5, 9.6) -> shoulder (20.8, 11.5) -> bell front (22.5, 20.5)
        bx = (1 - s) ** 2 * 15.2 + 2 * (1 - s) * s * 21.8 + (s ** 2) * 22.5
        by = (1 - s) ** 2 * 9.8 + 2 * (1 - s) * s * 11.2 + (s ** 2) * 20.6
        # Exponential horn-bell flare radius
        rad_x = 1.9 + 1.3 * s + 3.4 * (s ** 2.6)
        rad_y = 1.7 + 0.8 * s + 1.2 * (s ** 2.2)
        for y in range(7, 25):
            for x in range(13, 30):
                d = ((x - bx) / rad_x) ** 2 + ((y - by) / rad_y) ** 2
                if d <= 1.0:
                    bell_hood_mask.add((x, y))
                    u = max(-1.0, min(1.0, (x - bx) / rad_x))
                    # Keep latest (most forward) parameterization
                    bell_u[(x, y)] = u
                    bell_s[(x, y)] = s

    for (x, y) in bell_hood_mask:
        is_edge = any((x + dx, y + dy) not in bell_hood_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            # Blend smoothly into top of broad loop without double dark seam across tube core
            if x <= 16 and 9 <= y <= 11 and (x, y) in loop_mask:
                set_px(img, x, y, br[4] if y <= 10 else br[3])
            else:
                set_px(img, x, y, br[0])
        else:
            u = bell_u[(x, y)]
            if u < -0.72:
                c = br[3]
            elif u < -0.45:
                c = br[4]
            elif u < -0.15:
                c = br[5]  # gleaming brass specular streak along left-top cone
            elif u < 0.18:
                c = br[4]
            elif u < 0.50:
                c = br[3]
            elif u < 0.78:
                c = br[2]
            else:
                c = br[1]
            set_px(img, x, y, c)

    # Sculpt Dent 2 on the broad top surface of the flared bell cone (x=21..24, y=14..16)
    set_px(img, 21, 14, br[1])
    set_px(img, 22, 14, br[1])
    set_px(img, 21, 15, br[1])
    set_px(img, 22, 15, br[0])  # deep dent crease pit
    set_px(img, 23, 15, br[5])  # sharp reverse-lit bottom-right dent rim
    set_px(img, 22, 16, br[5])
    set_px(img, 23, 16, br[5])

    # Forward-facing Flared Bell Rim & Deep Dark Mouth (ellipse centered at (22.5, 22.0))
    mcx, mcy = 22.5, 22.0
    mrx, mry = 6.5, 4.2
    mouth_mask = set()
    for y in range(17, 28):
        for x in range(15, 30):
            d = ((x - mcx) / mrx) ** 2 + ((y - mcy) / mry) ** 2
            if d <= 1.0:
                mouth_mask.add((x, y))

    for (x, y) in mouth_mask:
        dx_n = (x - mcx) / mrx
        dy_n = (y - mcy) / mry
        r = math.hypot(dx_n, dy_n)
        is_edge = any((x + dx, y + dy) not in mouth_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))

        if is_edge:
            # Outer outline of bell mouth; upper edge serves as crisp bright rolled brass lip
            if dy_n < -0.35 and not (x <= 17 or x >= 28):
                set_px(img, x, y, br[5] if dx_n < 0.25 else br[4])
            else:
                set_px(img, x, y, br[0])
        elif r >= 0.66:
            # Rolled flared brass rim framing the dark mouth
            if dy_n < -0.25:
                c = br[5] if dx_n < 0.2 else br[4]
            elif dx_n < -0.35:
                c = br[4]
            elif dy_n > 0.35:
                c = br[3] if dx_n < 0.2 else br[2]
            else:
                c = br[3] if dx_n < 0.4 else br[2]
            set_px(img, x, y, c)
        else:
            # Dark cavernous interior mouth facing forward!
            if dy_n < -0.05:
                c = dk[0]  # deepest overhanging bell throat shadow (#24142a)
            elif dy_n < 0.28:
                c = dk[1] if abs(dx_n) < 0.42 else br[0]
            else:
                # Subtle warm dark-brass bounce near lower inner wall
                c = br[1] if abs(dx_n) < 0.35 else br[0]
            set_px(img, x, y, c)

    # Dark subtle crease right above upper bright rolled bell lip so the flared rim pops forward
    for x in range(18, 28):
        for y in range(17, 20):
            if (x, y) not in mouth_mask and (x, y + 1) in mouth_mask and (x, y) in bell_hood_mask:
                u = (x - mcx) / mrx
                set_px(img, x, y, br[2] if u < 0.2 else br[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-iron-screw-pair", (32, 16), draw_iron_screw_pair()),
        ("fa-giants-copper-bathtub-plug", (32, 32), draw_copper_bathtub_plug()),
        ("fa-brass-french-horn", (32, 32), draw_brass_french_horn()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()