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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {rgba[:3] for ramp in PAL.values() for rgba in ramp}
TRANSPARENT = (0, 0, 0, 0)


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put_px(img, x, y, color)


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


# (hw_outer, hw_inner) profile along snowshoe height (43 rows: bow -> belly -> tapered tail)
SNOWSHOE_PROFILE = [
    (2.5, 0.0),  # 0: top rounded bow outline
    (4.1, 0.0),  # 1: 3/4 top plane of steam-bent wooden bow
    (5.2, 0.0),  # 2: front thickness of upper bow
    (5.9, 2.7),  # 3: open lattice starts
    (6.4, 3.5),  # 4
    (6.7, 4.0),  # 5
    (6.9, 4.2),  # 6
    (7.1, 4.4),  # 7: upper wooden crossbar top
    (7.2, 4.5),  # 8: upper wooden crossbar front
    (7.3, 4.6),  # 9: toe-hole top
    (7.4, 4.7),  # 10: toe-hole mid
    (7.4, 4.7),  # 11: toe-hole bottom / cuff arch top
    (7.4, 4.7),  # 12: foot binding upper
    (7.4, 4.7),  # 13: foot binding strap top
    (7.3, 4.6),  # 14: foot binding strap mid
    (7.2, 4.5),  # 15: foot binding strap bottom
    (7.0, 4.3),  # 16: foot binding cuff lower
    (6.8, 4.1),  # 17: foot binding cuff bottom outline
    (6.5, 3.8),  # 18
    (6.2, 3.5),  # 19
    (5.8, 3.2),  # 20
    (5.4, 2.8),  # 21
    (5.0, 2.4),  # 22: lower wooden crossbar top
    (4.6, 2.0),  # 23: lower wooden crossbar front
    (4.2, 1.7),  # 24
    (3.8, 1.4),  # 25
    (3.4, 1.1),  # 26
    (3.0, 0.8),  # 27
    (2.6, 0.5),  # 28
    (2.2, 0.0),  # 29: frame rails converge into wooden tail
    (2.0, 0.0),  # 30
    (1.8, 0.0),  # 31: rawhide tail lashing top
    (1.8, 0.0),  # 32: rawhide tail lashing bottom
    (1.7, 0.0),  # 33
    (1.7, 0.0),  # 34
    (1.6, 0.0),  # 35
    (1.6, 0.0),  # 36
    (1.6, 0.0),  # 37
    (1.5, 0.0),  # 38: tail rivet
    (1.5, 0.0),  # 39
    (1.4, 0.0),  # 40
    (1.2, 0.0),  # 41
    (0.9, 0.0),  # 42: planted wooden tail tip
]


def render_single_snowshoe(img, y_top, num_rows, cx_top, cx_neck, cx_tip, buckle_dir):
    fw = PAL["floorwood"]
    st = PAL["straw"]
    wd = PAL["wood"]
    yl = PAL["yellow"]

    for dy in range(num_rows):
        y = y_top + dy
        prof_idx = min(dy, len(SNOWSHOE_PROFILE) - 1)
        hw_out, hw_in = SNOWSHOE_PROFILE[prof_idx]

        if dy <= 30:
            cx = cx_top + (cx_neck - cx_top) * (dy / 30.0)
        else:
            cx = cx_neck + (cx_tip - cx_neck) * ((dy - 30) / max(1.0, float(num_rows - 1 - 30)))

        x_l = int(round(cx - hw_out))
        x_r = int(round(cx + hw_out))

        has_hole = hw_in > 0.0
        xi_l = max(x_l + 2, int(round(cx - hw_in)))
        xi_r = min(x_r - 2, int(round(cx + hw_in)))
        if xi_l > xi_r:
            has_hole = False

        # Draw honey-colored wooden rim & tail
        for x in range(x_l, x_r + 1):
            if has_hole and xi_l <= x <= xi_r:
                continue

            if dy == 0 or dy == num_rows - 1 or x == x_l or x == x_r:
                col = fw[0]
            elif dy == 1:
                # Top-facing curved bow plane catching top-left light
                t = (x - x_l) / max(1.0, float(x_r - x_l))
                col = fw[5] if t < 0.45 else (fw[4] if t < 0.8 else fw[3])
            elif dy == 2:
                # 3/4 downward front thickness of upper bow
                next_in = SNOWSHOE_PROFILE[3][1]
                nx_l = max(x_l + 2, int(round(cx - next_in)))
                nx_r = min(x_r - 2, int(round(cx + next_in)))
                if nx_l <= x <= nx_r:
                    col = fw[1] if x >= cx else fw[2]
                else:
                    col = fw[4] if x < cx else fw[3]
            elif not has_hole:
                # Tapered double-rib wooden tail
                mid_x = int(round(cx))
                if dy in (31, 32):
                    # Rawhide tail lashing
                    if x == x_l + 1:
                        col = st[4] if dy == 31 else st[3]
                    elif x == x_r - 1:
                        col = st[1]
                    else:
                        col = st[3] if dy == 31 else st[2]
                elif dy == 38 and x == mid_x:
                    col = fw[5]  # Wooden/peg pin highlight
                elif x == mid_x and 30 <= dy <= 39:
                    col = fw[1]  # Center seam between joined wooden tail ends
                elif x < cx:
                    col = fw[4] if dy < 36 else fw[3]
                else:
                    col = fw[2] if dy < 37 else fw[1]
            else:
                # Left and right curved wooden hoop rails
                if x < xi_l:
                    # Left rail: outer-left lit, inner-right bevel shaded
                    if x == x_l + 1:
                        col = fw[5] if dy < 11 else fw[4]
                    elif x == xi_l - 1:
                        col = fw[2] if dy < 20 else fw[1]
                    else:
                        col = fw[4]
                else:
                    # Right rail: inner-left bevel catches light, outer-right shaded
                    if x == xi_r + 1:
                        col = fw[4] if dy < 15 else fw[3]
                    elif x == x_r - 1:
                        col = fw[2] if dy < 14 else fw[1]
                    else:
                        col = fw[3]
            put_px(img, x, y, col)

        # Draw open lattice center & wooden crossbars
        if has_hole:
            for x in range(xi_l, xi_r + 1):
                if dy in (7, 8):
                    # Upper mortised wooden crossbar
                    t = (x - xi_l) / max(1.0, float(xi_r - xi_l))
                    if dy == 7:
                        col = fw[4] if t < 0.6 else fw[3]
                    else:
                        col = fw[1] if t > 0.5 else fw[2]
                    put_px(img, x, y, col)
                elif dy in (22, 23):
                    # Lower mortised wooden crossbar
                    t = (x - xi_l) / max(1.0, float(xi_r - xi_l))
                    if dy == 22:
                        col = fw[4] if t < 0.55 else fw[3]
                    else:
                        col = fw[2] if t < 0.4 else fw[1]
                    put_px(img, x, y, col)
                elif dy in (9, 10, 11):
                    # Open toe-hole directly in front/above the binding, flanked by rawhide cords
                    dist = abs(x - cx)
                    if dist <= 1.65:
                        continue  # Genuine open toe-hole (alpha 0)
                    elif dist <= 2.65:
                        put_px(img, x, y, st[3] if x < cx else st[2])
                    else:
                        u = (x + y) % 3 == 0
                        v = (x - y) % 3 == 0
                        if u and v:
                            put_px(img, x, y, st[4])
                        elif v:
                            put_px(img, x, y, st[3])
                        elif u:
                            put_px(img, x, y, st[2])
                elif not (12 <= dy <= 16):
                    # Criss-cross rawhide lattice leaving genuine alpha=0 holes
                    u = (x + y) % 3 == 0
                    v = (x - y) % 3 == 0
                    if (x == xi_l or x == xi_r) and (y % 2 == 0):
                        put_px(img, x, y, st[1])
                    elif u and v:
                        put_px(img, x, y, st[5] if dy < 12 else st[4])
                    elif v:
                        put_px(img, x, y, st[4] if dy < 10 else st[3])
                    elif u:
                        put_px(img, x, y, st[2])

        # Draw wide brown leather foot binding across the front
        if 11 <= dy <= 17:
            c_int = int(round(cx))
            # Lateral leather harness straps wrapping across the honey rims (dy 13..15)
            if 13 <= dy <= 15:
                for x in range(x_l, x_r + 1):
                    if x == x_l or x == x_r:
                        col = wd[0]
                    elif dy == 13:
                        col = wd[5] if x < cx else wd[3]
                    elif dy == 14:
                        col = wd[4] if x < cx else wd[2]
                    else:
                        col = wd[1] if (x == x_l + 1 or x == x_r - 1) else wd[0]
                    put_px(img, x, y, col)

                # Small brass buckle accent on outer strap
                bx = c_int + buckle_dir * 4
                if dy == 14 and x_l < bx < x_r:
                    put_px(img, bx, y, yl[4])
                    put_px(img, bx - buckle_dir, y, yl[2])

            # Sculpted 3D wide brown foot cuff pocket in center (7px wide, arched for 3/4 view)
            cuff_l = c_int - 3
            cuff_r = c_int + 3
            for x in range(cuff_l, cuff_r + 1):
                dx = x - c_int
                if dy == 11:
                    if abs(dx) <= 2:
                        put_px(img, x, y, wd[0])
                elif dy == 12:
                    if abs(dx) == 3:
                        put_px(img, x, y, wd[0])
                    elif dx <= -1:
                        put_px(img, x, y, wd[6])
                    elif dx <= 1:
                        put_px(img, x, y, wd[5])
                    else:
                        put_px(img, x, y, wd[3])
                elif 13 <= dy <= 16:
                    if abs(dx) == 3:
                        put_px(img, x, y, wd[0])
                    elif dy == 13:
                        col = wd[6] if dx == -2 else (wd[5] if dx <= 0 else (wd[4] if dx == 1 else wd[2]))
                        put_px(img, x, y, col)
                    elif dy in (14, 15):
                        col = wd[5] if dx == -2 else (wd[4] if dx <= 0 else (wd[3] if dx == 1 else wd[2]))
                        put_px(img, x, y, col)
                    else:
                        col = wd[3] if dx <= -1 else (wd[2] if dx <= 1 else wd[1])
                        put_px(img, x, y, col)
                elif dy == 17:
                    if abs(dx) <= 1:
                        put_px(img, x, y, wd[1])
                    else:
                        put_px(img, x, y, wd[0])


def draw_trail_snowshoes():
    img = Image.new("RGBA", (32, 48), TRANSPARENT)
    asp = PAL["asphalt"]
    fw = PAL["floorwood"]

    # Ground contact shadows beneath both planted wooden tails
    hline(img, 4, 10, 43, asp[1])
    hline(img, 3, 12, 44, asp[1])
    hline(img, 4, 9, 44, asp[0])
    hline(img, 3, 11, 45, asp[1])
    hline(img, 4, 8, 45, asp[0])
    hline(img, 5, 8, 46, asp[1])

    hline(img, 21, 27, 43, asp[1])
    hline(img, 19, 28, 44, asp[1])
    hline(img, 22, 27, 44, asp[0])
    hline(img, 20, 28, 45, asp[1])
    hline(img, 23, 27, 45, asp[0])
    hline(img, 23, 26, 46, asp[1])

    # Subtle inner arch floor shadow connecting the A-frame lean
    hline(img, 13, 18, 44, asp[1])

    # Left snowshoe (y=3..44, leaning rightward at top)
    render_single_snowshoe(img, y_top=3, num_rows=42, cx_top=11.0, cx_neck=6.3, cx_tip=5.6, buckle_dir=-1)

    # Right snowshoe (y=2..44, leaning leftward against the left snowshoe at upper rim)
    render_single_snowshoe(img, y_top=2, num_rows=43, cx_top=20.0, cx_neck=24.7, cx_tip=25.4, buckle_dir=1)

    # Cast 1px contact shadow where right upper rim leans onto left inner rim
    for y in range(6, 17):
        for x in range(13, 16):
            if img.getpixel((x + 1, y)) == fw[0] and img.getpixel((x, y)) in (fw[3], fw[4]):
                put_px(img, x, y, fw[1])

    return img


def draw_camp_bedroll():
    img = Image.new("RGBA", (48, 16), TRANSPARENT)
    yl = PAL["yellow"]
    fl = PAL["foliage"]
    asp = PAL["asphalt"]

    # 1. Ground contact shadow (opaque dark pixels only)
    hline(img, 3, 45, 14, asp[0])
    put_px(img, 3, 14, asp[1])
    put_px(img, 44, 14, asp[1])
    put_px(img, 45, 14, asp[1])
    put_px(img, 3, 13, asp[1])
    put_px(img, 45, 13, asp[1])

    # 2. Half-unrolled flat thick ocher sleeping mat extending across floor (x=12..45, y=3..13)
    hline(img, 17, 43, 3, yl[0])
    put_px(img, 44, 4, yl[0])
    for y in range(5, 13):
        put_px(img, 45, y, yl[0])

    # Back visible ocher mat border (y=4)
    hline(img, 16, 29, 4, yl[4])
    hline(img, 30, 43, 4, yl[3])

    # Right end ocher mat border (x=43..44, y=5..10)
    for y in range(5, 11):
        put_px(img, 43, y, yl[3])
        put_px(img, 44, y, yl[2])

    # Front top-plane ocher mat bevel (y=11)
    hline(img, 14, 32, 11, yl[4])
    hline(img, 33, 43, 11, yl[3])
    put_px(img, 44, 11, yl[2])

    # Thick vertical front face of the ocher mat (y=12) + bottom outline (y=13)
    hline(img, 12, 19, 12, yl[3])
    hline(img, 20, 38, 12, yl[2])
    hline(img, 39, 44, 12, yl[1])
    for tx in (21, 27, 33):
        put_px(img, tx, 12, yl[3])
    for tx in (24, 30, 36, 41):
        put_px(img, tx, 12, yl[1])
    hline(img, 12, 44, 13, yl[0])

    # 3. Broad dark green wool panel spread flat in front on the unrolled mat (x=15..42, y=5..10)
    for y in range(5, 11):
        for x in range(15, 43):
            if x <= 16:
                col = fl[0]  # Deep tuck shadow emerging from under the bulky spiral
            elif x <= 18:
                col = fl[1]
            elif x == 42:
                # Stitched right wool hem
                col = fl[0] if y in (5, 7, 9, 10) else fl[2]
            elif y == 5:
                col = fl[1]  # Back wool seam
            elif y == 10:
                col = fl[3] if x < 33 else fl[2]  # Lit front wool edge
            else:
                # Woven wool twill texture shaded from top-left
                if x < 31 and ((x + y) % 4 == 0):
                    col = fl[3]
                elif x >= 35 and ((x - y) % 3 == 0):
                    col = fl[1]
                else:
                    col = fl[2]
            put_px(img, x, y, col)

    # Subtle lit wool weave highlights on upper-left flat expanse
    for wx, wy in ((21, 7), (24, 6), (26, 8), (29, 7)):
        put_px(img, wx, wy, fl[4])

    # 4. Bulky rolled cylinder top barrel receding at the back-left (x=5..17, y=1..9)
    hline(img, 7, 15, 1, yl[0])
    put_px(img, 5, 2, yl[0])
    put_px(img, 6, 2, yl[0])
    hline(img, 7, 11, 2, yl[5])
    hline(img, 12, 15, 2, yl[4])
    put_px(img, 16, 2, yl[0])

    hline(img, 11, 14, 3, yl[4])
    hline(img, 15, 16, 3, yl[3])
    put_px(img, 17, 3, yl[0])

    hline(img, 12, 16, 4, yl[3])
    put_px(img, 17, 4, yl[0])

    hline(img, 13, 15, 5, yl[3])
    put_px(img, 16, 5, yl[2])
    put_px(img, 17, 5, yl[0])

    hline(img, 14, 15, 6, yl[2])
    put_px(img, 16, 6, yl[1])
    put_px(img, 17, 6, yl[0])

    put_px(img, 14, 7, yl[2])
    hline(img, 15, 16, 7, yl[1])
    put_px(img, 17, 7, yl[0])

    hline(img, 14, 16, 8, yl[1])
    put_px(img, 17, 8, fl[0])

    hline(img, 14, 15, 9, yl[1])
    put_px(img, 16, 9, fl[0])

    # 5. Front-facing bulky spiral coil cross-section (x=2..14, y=2..13)
    spiral_map = {
        "0": yl[0],
        "1": yl[1],
        "2": yl[2],
        "3": yl[3],
        "4": yl[4],
        "5": yl[5],
        "c": yl[2],
        "d": yl[1],
        "g": fl[0],
        "G": fl[1],
        "w": fl[2],
    }
    spiral_rows = [
        "....00ccc....",  # y=2
        "..0045443c...",  # y=3
        ".044GGwGG33c.",  # y=4
        "043Gd4443G32c",  # y=5
        "04G43gGw32G2d",  # y=6
        "03G4g342g2G2d",  # y=7
        "03G3g2gg22G1d",  # y=8
        "032G32211G210",  # y=9
        ".032GGGGG2110",  # y=10
        ".023332221234",  # y=11: unwinds directly into flat mat bevel
        "..00222222333",  # y=12: unwinds directly into flat mat front thickness
        "....000000000",  # y=13: continuous bottom outline
    ]
    for r, row in enumerate(spiral_rows):
        y = 2 + r
        for c, ch in enumerate(row):
            if ch != ".":
                put_px(img, 2 + c, y, spiral_map[ch])

    return img


def draw_boot_pair():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ch = PAL["cha"]
    dw = PAL["darkwood"]
    yl = PAL["yellow"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadows on floor beneath both boots
    hline(img, 9, 13, 27, asp[0])
    put_px(img, 14, 27, asp[1])
    put_px(img, 2, 28, asp[1])
    hline(img, 3, 13, 28, asp[0])
    hline(img, 14, 16, 28, asp[1])
    put_px(img, 2, 29, asp[1])
    hline(img, 3, 10, 29, asp[0])
    put_px(img, 11, 29, asp[1])
    hline(img, 4, 8, 30, asp[1])

    put_px(img, 16, 26, asp[1])
    hline(img, 17, 29, 26, asp[0])
    put_px(img, 30, 26, asp[1])
    put_px(img, 16, 27, asp[1])
    hline(img, 17, 29, 27, asp[0])
    put_px(img, 30, 27, asp[1])
    hline(img, 18, 20, 28, asp[1])
    hline(img, 22, 29, 28, asp[0])
    put_px(img, 30, 28, asp[1])
    hline(img, 24, 28, 29, asp[1])

    boot_map = {
        "0": ch[0],  # Darkest chestnut outline
        "1": ch[1],  # Deep crease / cuff overhang shadow
        "2": ch[2],  # Chestnut dark shadow
        "3": ch[3],  # Chestnut mid-dark
        "4": ch[4],  # Chestnut mid
        "5": ch[5],  # Chestnut lit leather
        "6": ch[6],  # Chestnut polished highlight
        "d": dw[0],  # Sole outline & deepest cuff interior
        "e": dw[1],  # Sole shadow & cuff interior wall
        "f": dw[2],  # Sole mid-dark & lit right interior wall
        "g": dw[3],  # Lit left sole welt
        "b": yl[4],  # Brass buckle highlight
        "a": yl[2],  # Brass buckle base
    }

    # 2. Left chestnut riding boot (x=2..13, y=3..29): open folded cuff, broad toe pointing front-left
    left_rows = [
        "....000000..",  # y=3: back lip outline of open cuff
        "...04dddd30.",  # y=4: open top oval cavity
        "..05dddeef30",  # y=5: deep 3/4 view into open boot mouth
        "..056eeef420",  # y=6: inner cuff rim
        "..0566655420",  # y=7: bright front folded rim of open cuff
        "..0465443320",  # y=8: flared folded-over cuff collar
        "..0455443320",  # y=9
        "..0155443320",  # y=10: side split notch on folded cuff
        "..0045443200",  # y=11: curved lower cuff hem
        "...01000010.",  # y=12: bottom cuff edge
        "...02111110.",  # y=13: 1px cast shadow under folded cuff
        "...04544320.",  # y=14: tall knee-high cylindrical shaft
        "...04644320.",  # y=15
        "...04544320.",  # y=16
        "...04544320.",  # y=17
        "...04544320.",  # y=18
        "...04533220.",  # y=19: ankle flexion crease
        "...0ba11120.",  # y=20: ankle strap & brass buckle
        "..045544320.",  # y=21: instep widening forward-left
        ".0455544320.",  # y=22: broad vamp top plane
        "04555544320.",  # y=23: broad rounded toe box angled front-left
        "05665543220.",  # y=24: polished toe dome top highlight
        "04555443efd.",  # y=25: broad toe edge + stacked heel side
        "03444332ded.",  # y=26: vertical front wall of broad toe + heel
        "d333221dddd.",  # y=27: lower toe welt + heel bottom
        "dggfffed....",  # y=28: thick broad fore-sole + open arch notch on right
        ".dddddd.....",  # y=29: broad rounded sole outline
    ]
    for r, row in enumerate(left_rows):
        y = 3 + r
        for c, ch_code in enumerate(row):
            if ch_code != ".":
                put_px(img, 2 + c, y, boot_map[ch_code])

    # 3. Right chestnut riding boot (x=16..30, y=2..28): open folded cuff, broad toe turned outward front-right
    right_rows = [
        "..000000.......",  # y=2: back lip outline of open cuff
        ".04dddd30......",  # y=3: open top oval cavity
        "05dddeef30.....",  # y=4: deep 3/4 view into open boot mouth
        "056eeef420.....",  # y=5: inner cuff rim
        "0566655420.....",  # y=6: bright front folded rim of open cuff
        "0465443320.....",  # y=7: flared folded-over cuff collar
        "0455443320.....",  # y=8
        "0455443310.....",  # y=9: outer-right cuff split notch
        "0045443200.....",  # y=10: curved lower cuff hem
        ".01000010......",  # y=11: bottom cuff edge
        ".02111110......",  # y=12: 1px cast shadow under folded cuff
        ".04544320......",  # y=13: tall knee-high cylindrical shaft
        ".04644320......",  # y=14
        ".04544320......",  # y=15
        ".04544320......",  # y=16
        ".04544320......",  # y=17
        ".04533220......",  # y=18: ankle flexion crease
        ".02111ab0......",  # y=19: ankle strap & outer brass buckle
        ".035544330.....",  # y=20: instep swinging outward right
        ".03455554430...",  # y=21: vamp top expanding right
        ".0344455555440.",  # y=22: broad rounded toe box pointing front-right
        ".02334455665530",  # y=23: polished shine on right broad toe dome
        ".dgfe2355554420",  # y=24: stacked heel block on left + broad toe top
        ".dfedd244433320",  # y=25: heel + arch underside + vertical front toe wall
        ".dddd.d3322211d",  # y=26: heel base + distinct open arch gap + lower toe
        "......dgggfffed",  # y=27: thick broad fore-sole welt
        ".......ddddddd.",  # y=28: broad rounded sole outline
    ]
    for r, row in enumerate(right_rows):
        y = 2 + r
        for c, ch_code in enumerate(row):
            if ch_code != ".":
                put_px(img, 16 + c, y, boot_map[ch_code])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-trail-snowshoes", (32, 48), draw_trail_snowshoes()),
        ("fa-camp-bedroll", (48, 16), draw_camp_bedroll()),
        ("fa-boot-pair", (32, 32), draw_boot_pair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()