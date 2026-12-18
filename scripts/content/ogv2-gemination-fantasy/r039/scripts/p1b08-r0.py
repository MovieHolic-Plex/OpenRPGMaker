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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_span(img, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_bicorne_sea_chest():
    """32x32: Black sea chest with broad upturned-end bicorne hat lid and brass clasp on red front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    red = PAL["red"]
    yel = PAL["yellow"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the chest
    fill_span(img, 4, 27, 28, pav[0])
    fill_span(img, 4, 27, 29, pav[0])
    fill_span(img, 6, 25, 30, pav[0])
    fill_span(img, 6, 25, 28, ink[0])
    fill_span(img, 6, 25, 29, ink[0])
    fill_span(img, 9, 22, 30, ink[0])

    # 2. Black corner feet (y=27..28)
    fill_span(img, 5, 8, 28, kuro[0])
    put_px(img, 5, 27, kuro[0])
    put_px(img, 6, 27, kuro[3])
    put_px(img, 7, 27, kuro[2])
    put_px(img, 8, 27, kuro[0])

    fill_span(img, 23, 26, 28, kuro[0])
    put_px(img, 23, 27, kuro[0])
    put_px(img, 24, 27, kuro[2])
    put_px(img, 25, 27, kuro[1])
    put_px(img, 26, 27, kuro[0])

    # 3. Black sea chest outer iron/wood frame (x=5..26, y=16..26)
    draw.rectangle([5, 16, 26, 26], fill=kuro[0])
    for y in range(16, 26):
        put_px(img, 6, y, kuro[3] if 17 <= y <= 23 else kuro[2])
        put_px(img, 25, y, kuro[2] if 17 <= y <= 22 else kuro[1])
    # Corner rivets on black iron straps
    put_px(img, 6, 18, kuro[5])
    put_px(img, 6, 23, kuro[5])
    put_px(img, 25, 18, kuro[4])
    put_px(img, 25, 23, kuro[3])
    # Bottom black frame rail (y=25)
    for x in range(6, 26):
        put_px(img, x, 25, kuro[2] if x <= 15 else kuro[1])

    # 4. Red chest front face (x=7..24, y=16..24) outlined in red[0]
    draw.rectangle([7, 16, 24, 24], fill=red[0])
    for y in range(17, 24):
        for x in range(8, 24):
            if y == 17:
                col = red[2] if x <= 12 else red[1]
            elif y <= 20:
                if x <= 11:
                    col = red[4]
                elif x <= 19:
                    col = red[3]
                else:
                    col = red[2]
            elif y <= 22:
                if x <= 12:
                    col = red[3]
                elif x <= 19:
                    col = red[2]
                else:
                    col = red[1]
            else:
                col = red[2] if x <= 11 else red[1]
            put_px(img, x, y, col)

    # Recessed crimson coffer moldings on left (x=9..11) and right (x=20..22)
    for y in range(18, 22):
        put_px(img, 9, y, red[2])
        put_px(img, 20, y, red[1])
    put_px(img, 10, 18, red[2])
    put_px(img, 11, 18, red[2])
    put_px(img, 10, 22, red[4])
    put_px(img, 11, 22, red[5])
    put_px(img, 21, 18, red[1])
    put_px(img, 22, 18, red[1])
    put_px(img, 21, 22, red[3])
    put_px(img, 22, 22, red[3])

    # 5. Broad black bicorne hat lid with two upturned ends (x=1..30, y=3..16)
    # Per-column (y_top, y_bot) indexed by dx = min(x, 31 - x) for dx = 1..15
    lid_spans = {
        1: (4, 6),
        2: (5, 8),
        3: (6, 10),
        4: (7, 11),
        5: (7, 13),
        6: (6, 14),
        7: (5, 15),
        8: (4, 15),
        9: (4, 16),
        10: (3, 16),
        11: (3, 16),
        12: (3, 16),
        13: (3, 16),
        14: (3, 16),
        15: (3, 16),
    }
    # Crease y separating 3/4 top crown dome from front upturned brim
    crease_map = {
        6: 9,
        7: 10,
        8: 10,
        9: 10,
        10: 9,
        11: 9,
        12: 9,
        13: 8,
        14: 8,
        15: 8,
    }
    # Rolled front-brim top highlight y out into the two upturned horn tips
    wing_ridge = {2: 6, 3: 7, 4: 8, 5: 8}

    lid_mask = set()
    for x in range(1, 31):
        dx = min(x, 31 - x)
        yt, yb = lid_spans[dx]
        for y in range(yt, yb + 1):
            lid_mask.add((x, y))

    for x, y in lid_mask:
        dx = min(x, 31 - x)
        yt, yb = lid_spans[dx]
        is_border = any(
            (nx, ny) not in lid_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            put_px(img, x, y, kuro[0])
            continue

        if dx >= 6:
            yc = crease_map[dx]
            if y < yc:
                # 3/4 Top crown dome plane of the bicorne lid
                if 10 <= x <= 14 and y <= 5:
                    col = kuro[6] if (11 <= x <= 13 and y == 4) else kuro[5]
                elif x <= 16 and y <= 6:
                    col = kuro[4]
                elif x <= 20:
                    col = kuro[3]
                else:
                    col = kuro[2]
            elif y == yc:
                # Deep crease between crown dome and front upturned brim
                col = kuro[1] if x <= 18 else kuro[0]
            elif y == yc + 1:
                # Rolled top edge of front upturned brim
                if 10 <= x <= 14:
                    col = kuro[6]
                elif x <= 17:
                    col = kuro[5]
                elif x <= 22:
                    col = kuro[4]
                else:
                    col = kuro[3]
            else:
                # Front face of upturned bicorne brim
                if x <= 11:
                    col = kuro[3] if y <= yc + 3 else kuro[2]
                elif x <= 19:
                    col = kuro[2] if y <= yc + 4 else kuro[1]
                else:
                    col = kuro[1]
        else:
            # Sweeping upturned left & right bicorne horn ends
            yr = wing_ridge.get(dx, yt + 1)
            if y == yr:
                if x < 16:
                    col = kuro[6] if dx == 3 else kuro[5]
                else:
                    col = kuro[3]
            else:
                if x < 16:
                    col = kuro[3] if y < yr + 2 else kuro[2]
                else:
                    col = kuro[2] if y == yr + 1 else kuro[1]
        put_px(img, x, y, col)

    # Subtle cockade / black ribbon fold accent on left-front of bicorne brim
    put_px(img, 8, 12, kuro[4])
    put_px(img, 9, 12, kuro[4])
    put_px(img, 8, 13, kuro[3])

    # 6. Centered ornate brass clasp / shield lockplate (x=13..18, y=14..22)
    # Cast shadow of clasp onto red front
    put_px(img, 18, 21, red[0])
    put_px(img, 17, 22, red[0])
    put_px(img, 15, 23, red[0])
    put_px(img, 16, 23, red[0])

    fill_span(img, 14, 17, 14, yel[0])
    for y in range(15, 21):
        put_px(img, 13, y, yel[0])
        put_px(img, 18, y, yel[0])
    put_px(img, 14, 21, yel[0])
    put_px(img, 17, 21, yel[0])
    put_px(img, 15, 22, yel[0])
    put_px(img, 16, 22, yel[0])

    # Upper hinged hasp on lid front (y=15..16)
    put_px(img, 14, 15, yel[5])
    put_px(img, 15, 15, yel[4])
    put_px(img, 16, 15, yel[4])
    put_px(img, 17, 15, yel[3])
    put_px(img, 14, 16, yel[2])
    put_px(img, 15, 16, yel[2])
    put_px(img, 16, 16, yel[1])
    put_px(img, 17, 16, yel[1])

    # Lower brass shield plate on red front (y=17..21)
    put_px(img, 14, 17, yel[5])
    put_px(img, 15, 17, yel[4])
    put_px(img, 16, 17, yel[4])
    put_px(img, 17, 17, yel[2])

    put_px(img, 14, 18, yel[4])
    put_px(img, 15, 18, kuro[0])  # keyhole top
    put_px(img, 16, 18, kuro[0])
    put_px(img, 17, 18, yel[2])

    put_px(img, 14, 19, yel[3])
    put_px(img, 15, 19, kuro[0])  # keyhole slot
    put_px(img, 16, 19, yel[1])
    put_px(img, 17, 19, yel[1])

    put_px(img, 14, 20, yel[3])
    put_px(img, 15, 20, yel[2])
    put_px(img, 16, 20, yel[2])
    put_px(img, 17, 20, yel[1])

    put_px(img, 15, 21, yel[2])
    put_px(img, 16, 21, yel[1])

    return img


def draw_parrot_feather_screen():
    """48x32: Three folded teak panels on splayed feet, each crowned with a broad scarlet->gold->blue carved feather."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    cha = PAL["cha"]
    red = PAL["red"]
    yel = PAL["yellow"]
    blu = PAL["blue"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Convex 3/4 bay fold: outer wings recede by 2px, center panel stands forward
    def panel_y_off(x):
        if x <= 6:
            return 0
        if x <= 10:
            return 1
        if x <= 36:
            return 2
        if x <= 40:
            return 1
        return 0

    # 1. Soft opaque contact shadow following the 3-panel folded footprint and splayed feet
    for x in range(2, 46):
        yo = panel_y_off(x)
        put_px(img, x, 26 + yo, pav[0])
        put_px(img, x, 27 + yo, ink[0])
        put_px(img, x, 28 + yo, pav[0])

    # Extra shadow pad under forward-jutting splayed feet
    foot_ranges = [(2, 5), (12, 15), (17, 20), (27, 30), (32, 35), (42, 45)]
    for fx0, fx1 in foot_ranges:
        for x in range(fx0, fx1 + 1):
            yo = panel_y_off(min(max(x, 3), 44))
            put_px(img, x, 28 + yo, ink[0])
            put_px(img, x, 29 + yo, pav[0])

    # Helper to draw one teak panel + splayed feet + broad carved parrot feather crown
    # lighting_bias: +1 (left panel, faces top-left light), 0 (center orthogonal), -1 (right panel, shaded)
    def draw_panel(x_start, width, lighting_bias, splay_outer_left=False, splay_outer_right=False):
        def c_idx(idx):
            return max(1, min(7, idx + lighting_bias))

        # --- A. Teak Panel Frame, Top Cornice Shelf, Carved Louvers (dy = 11..24) ---
        for dx in range(width):
            x = x_start + dx
            yo = panel_y_off(x)

            # Top rail 3/4 shelf & cornice (dy=11..13)
            put_px(img, x, 11 + yo, cha[0])
            if dx == 0 or dx == width - 1:
                put_px(img, x, 12 + yo, cha[0])
                put_px(img, x, 13 + yo, cha[0])
            else:
                # Visible 3/4 top plane of teak rail at dy=12, front molding at dy=13
                top_sh = c_idx(6 if dx < width // 2 else 5)
                frt_sh = c_idx(4 if dx < width // 2 else 3)
                put_px(img, x, 12 + yo, cha[top_sh])
                put_px(img, x, 13 + yo, cha[frt_sh])

            # Panel body: vertical stiles + recessed horizontal teak louvers (dy=14..22)
            for dy in range(14, 23):
                y = dy + yo
                if dx == 0 or dx == width - 1:
                    col = cha[0]
                elif dx in (1, 2):
                    col = cha[c_idx(5 if dx == 1 else 4)]
                elif dx in (width - 3, width - 2):
                    col = cha[c_idx(4 if dx == width - 3 else 3)]
                else:
                    # Recessed carved louver interior showing lit 3/4 louver tops
                    if dy == 14:
                        col = cha[1]
                    elif dy in (17, 20):
                        # Lit 3/4 top edge of each horizontal teak louver slat
                        col = cha[c_idx(5 if dx < width - 4 else 4)]
                    elif dy in (18, 21):
                        col = cha[c_idx(3 if dx < width - 4 else 2)]
                    elif dy in (16, 19, 22):
                        col = cha[c_idx(1) if lighting_bias <= 0 else 2]
                    else:
                        col = cha[c_idx(3 if dx > 3 else 2)]
                put_px(img, x, y, col)

            # Bottom teak rail with visible 3/4 inner sill (dy=23..25)
            if dx == 0 or dx == width - 1:
                put_px(img, x, 23 + yo, cha[0])
                put_px(img, x, 24 + yo, cha[0])
            elif 3 <= dx <= width - 4:
                put_px(img, x, 23 + yo, cha[c_idx(5 if dx < width // 2 else 4)])
                put_px(img, x, 24 + yo, cha[c_idx(3 if dx < width // 2 else 2)])
                put_px(img, x, 25 + yo, cha[0])
            else:
                put_px(img, x, 23 + yo, cha[c_idx(4 if dx < width // 2 else 3)])
                put_px(img, x, 24 + yo, cha[c_idx(3 if dx < width // 2 else 2)])

        # --- B. Splayed Teak Feet in 3/4 Depth (dy = 25..28) ---
        # Rear heel blocks peeking behind the arch
        for rdx in (3, width - 4):
            rx = x_start + rdx
            ryo = panel_y_off(rx)
            put_px(img, rx, 25 + ryo, cha[1])
            put_px(img, rx, 26 + ryo, cha[0])

        # Left splayed foot of this panel
        lf_x0 = x_start - 1 if splay_outer_left else x_start
        lf_x1 = lf_x0 + 3
        for idx_f, fx in enumerate(range(lf_x0, lf_x1 + 1)):
            fyo = panel_y_off(min(max(fx, 3), 44))
            if idx_f == 0:
                if not splay_outer_left:
                    put_px(img, fx, 25 + fyo, cha[0])
                put_px(img, fx, 26 + fyo, cha[0])
                put_px(img, fx, 27 + fyo, cha[0])
                put_px(img, fx, 28 + fyo, cha[0])
            elif idx_f == 3:
                put_px(img, fx, 25 + fyo, cha[0])
                put_px(img, fx, 26 + fyo, cha[0])
                put_px(img, fx, 27 + fyo, cha[0])
                put_px(img, fx, 28 + fyo, cha[0])
            else:
                # 3/4 top toe surface at dy=25..26, front toe at dy=27, outline at dy=28
                put_px(img, fx, 25 + fyo, cha[c_idx(5 if idx_f == 1 else 4)])
                put_px(img, fx, 26 + fyo, cha[c_idx(6 if idx_f == 1 else 5)])
                put_px(img, fx, 27 + fyo, cha[c_idx(4 if idx_f == 1 else 3)])
                put_px(img, fx, 28 + fyo, cha[0])
        if splay_outer_left:
            put_px(img, x_start, 25 + panel_y_off(x_start), cha[0])

        # Right splayed foot of this panel
        rf_x1 = x_start + width if splay_outer_right else x_start + width - 1
        rf_x0 = rf_x1 - 3
        for idx_f, fx in enumerate(range(rf_x0, rf_x1 + 1)):
            fyo = panel_y_off(min(max(fx, 3), 44))
            if idx_f == 0:
                put_px(img, fx, 25 + fyo, cha[0])
                put_px(img, fx, 26 + fyo, cha[0])
                put_px(img, fx, 27 + fyo, cha[0])
                put_px(img, fx, 28 + fyo, cha[0])
            elif idx_f == 3:
                if not splay_outer_right:
                    put_px(img, fx, 25 + fyo, cha[0])
                put_px(img, fx, 26 + fyo, cha[0])
                put_px(img, fx, 27 + fyo, cha[0])
                put_px(img, fx, 28 + fyo, cha[0])
            else:
                put_px(img, fx, 25 + fyo, cha[c_idx(4 if idx_f == 1 else 3)])
                put_px(img, fx, 26 + fyo, cha[c_idx(5 if idx_f == 1 else 4)])
                put_px(img, fx, 27 + fyo, cha[c_idx(3 if idx_f == 1 else 2)])
                put_px(img, fx, 28 + fyo, cha[0])
        if splay_outer_right:
            put_px(img, x_start + width - 1, 25 + panel_y_off(x_start + width - 1), cha[0])

        # --- C. Broad Carved Feather Crown (Scarlet -> Gold -> Blue, dy = 1..11) ---
        center_dx = (width - 1) / 2.0
        max_u_by_dy = {
            1: 2.6,
            2: 4.6,
            3: 5.6,
            4: 6.6,
            5: 5.6,  # Carved feather barb V-notch
            6: 6.6,  # Lower broad barb flare
            7: 6.6,
            8: 5.6,
            9: 5.6,
            10: 4.6,
            11: 3.6,
        }

        feather_zones = {}
        col_top_by_zone = {}
        for dx in range(width):
            u = abs(dx - center_dx)
            x = x_start + dx
            yo = panel_y_off(x)
            for dy in range(1, 12):
                if u <= max_u_by_dy[dy]:
                    # Upward-fanning chevron bands from base to crown: scarlet -> gold -> blue
                    v = dy - int(u * 0.45)
                    if v <= 3:
                        zone = "blue"
                    elif v <= 6:
                        zone = "gold"
                    else:
                        zone = "scarlet"
                    y = dy + yo
                    feather_zones[(x, y)] = (zone, dx, dy, u)
                    key = (dx, zone)
                    if key not in col_top_by_zone or dy < col_top_by_zone[key]:
                        col_top_by_zone[key] = dy

        ramp_for_zone = {"blue": blu, "gold": yel, "scarlet": red}
        quill_left = (width - 1) // 2
        quill_right = width // 2

        for (x, y), (zone, dx, dy, u) in feather_zones.items():
            ramp = ramp_for_zone[zone]
            # Check if on exterior silhouette bordering transparent background
            touches_empty = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in feather_zones:
                    if 0 <= nx < 48 and 0 <= ny < 32 and img.getpixel((nx, ny))[3] == 255:
                        continue
                    touches_empty = True
                    break

            if touches_empty:
                put_px(img, x, y, ramp[0])
                continue

            z_top = col_top_by_zone[(dx, zone)]
            is_left_half = dx <= center_dx

            # Base junction seating into the lit 3/4 teak top shelf
            if dy == 11 and zone == "scarlet" and u >= 2.5:
                put_px(img, x, y, ramp[0])
                continue

            if zone == "blue":
                # 3/4 Top thickness plane across the upper carved blue crown
                if dy == z_top or (dy == z_top + 1 and u <= 3.6):
                    shade = 5 if is_left_half else 4
                else:
                    shade = 3 if is_left_half else (2 if u < 4.5 else 1)
            elif zone == "gold":
                # Stepped relief top bevel on gold tier
                if dy == z_top:
                    shade = 5 if is_left_half else 4
                elif dy == z_top + 1:
                    shade = 4 if is_left_half else 3
                else:
                    shade = 2 if is_left_half else 1
            else:
                # Scarlet inner/base feather tier with 3/4 top relief bevel
                if dy == z_top:
                    shade = 5 if is_left_half else 4
                elif dy <= z_top + 2:
                    shade = 4 if (is_left_half and u < 2.6) else (3 if is_left_half else 2)
                else:
                    shade = 2 if is_left_half else 1

            # Central carved quill / rachis highlight & shadow rib
            if dy >= 3 and dy <= 10:
                if dx == quill_left:
                    shade = min(5, shade + 1)
                elif dx == quill_right and quill_right != quill_left:
                    shade = max(1, shade - 1)

            shade = max(1, min(5, shade + (0 if lighting_bias >= 0 else -1 if shade > 2 else 0)))
            put_px(img, x, y, ramp[shade])

    # Draw the three teak panels
    draw_panel(3, 13, lighting_bias=1, splay_outer_left=True, splay_outer_right=False)
    draw_panel(17, 14, lighting_bias=0, splay_outer_left=False, splay_outer_right=False)
    draw_panel(32, 13, lighting_bias=-1, splay_outer_left=False, splay_outer_right=True)

    # 2. Brass hinges & dark fold seam columns between panels (x=16 and x=31)
    for hx in (16, 31):
        yo = panel_y_off(hx)
        for dy in range(12, 25):
            put_px(img, hx, dy + yo, cha[0])
        # Upper and lower brass barrel hinges
        for hdy in (15, 21):
            put_px(img, hx, hdy + yo - 1, yel[0])
            put_px(img, hx, hdy + yo, yel[4] if hx == 16 else yel[3])
            put_px(img, hx, hdy + yo + 1, yel[2])
            put_px(img, hx, hdy + yo + 2, yel[0])

    return img


def draw_anchor_fluke_table():
    """32x32: Round teak tabletop resting on an iron anchor with two broad upturned flukes on a flat wooden foot."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cha = PAL["cha"]
    stl = PAL["steel"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque oval contact shadow on floor (y=26..30)
    for y in range(26, 31):
        for x in range(5, 27):
            nx = (x - 15.5) / 10.6
            ny = (y - 28.0) / 2.5
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                put_px(img, x, y, ink[0] if d2 <= 0.62 else pav[0])

    # 2. Flat wooden foot in 3/4 perspective (x=6..25, y=24..29)
    foot_spans = {
        6: (26, 26, 27),
        7: (25, 26, 28),
        8: (25, 27, 28),
        9: (25, 27, 28),
        10: (24, 27, 29),
        11: (24, 27, 29),
        12: (24, 27, 29),
        13: (24, 27, 29),
        14: (24, 27, 29),
        15: (24, 27, 29),
    }
    foot_mask = set()
    for x in range(6, 26):
        dx = min(x, 31 - x)
        yt, _, yb = foot_spans[dx]
        for y in range(yt, yb + 1):
            foot_mask.add((x, y))

    for x, y in foot_mask:
        dx = min(x, 31 - x)
        yt, yrim, yb = foot_spans[dx]
        is_border = any(
            (nx, ny) not in foot_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            put_px(img, x, y, cha[0])
        elif y <= yrim:
            # 3/4 flat top surface of wooden foot
            if 12 <= x <= 19 and y >= 26:
                col = cha[2]  # cast shadow around anchor base
            elif x <= 12 and y == 25:
                col = cha[6]
            elif x <= 15:
                col = cha[5]
            else:
                col = cha[4]
            put_px(img, x, y, col)
        else:
            # Front vertical thickness edge of flat wooden foot
            if x <= 12:
                col = cha[3]
            elif x <= 19:
                col = cha[2]
            else:
                col = cha[1]
            put_px(img, x, y, col)

    # 3. Iron Anchor Pedestal: central leg + two broad upturned curling flukes
    # Explicit pixel map for iron anchor shades (0..5 indices into steel ramp)
    anchor_px = {}

    def set_a(x, y, s):
        anchor_px[(x, y)] = stl[s]

    # Central vertical leg / anchor shank (x=14..17, y=15..26)
    for y in range(15, 27):
        set_a(14, y, 0)
        set_a(17, y, 0)
        if y <= 17:
            set_a(15, y, 2)
            set_a(16, y, 1)
        else:
            set_a(15, y, 4)
            set_a(16, y, 2)

    # Top mounting collar under tabletop (y=15..16, x=12..19)
    for x, s in ((12, 0), (13, 2), (14, 2), (15, 2), (16, 1), (17, 1), (18, 1), (19, 0)):
        set_a(x, 15, s)
    for x, s in ((12, 0), (13, 3), (14, 3), (15, 2), (16, 2), (17, 1), (18, 1), (19, 0)):
        set_a(x, 16, s)
    set_a(13, 17, 0)
    set_a(18, 17, 0)

    # Bottom bolted crown resting on flat wooden foot (y=25..27, x=12..19)
    for x, s in ((13, 4), (14, 4), (15, 4), (16, 2), (17, 2), (18, 1)):
        set_a(x, 25, s)
    for x, s in ((12, 0), (13, 5), (14, 4), (15, 3), (16, 2), (17, 1), (18, 1), (19, 0)):
        set_a(x, 26, s)
    for x in range(13, 19):
        set_a(x, 27, 0)

    # Left sweeping curved arm (y=22..26)
    for x, s in ((9, 0), (10, 1), (11, 1), (12, 0)):
        set_a(x, 26, s)
    for x, s in ((7, 0), (8, 3), (9, 2), (10, 2), (11, 2), (12, 3), (13, 4)):
        set_a(x, 25, s)
    for x, s in ((6, 0), (7, 4), (8, 3), (9, 3), (10, 4), (11, 4), (12, 0), (13, 0)):
        set_a(x, 24, s)
    for x, s in ((5, 0), (6, 4), (7, 3), (8, 2), (9, 0)):
        set_a(x, 23, s)
    for x, s in ((5, 0), (6, 4), (7, 2), (8, 0)):
        set_a(x, 22, s)

    # Left broad anchor fluke / palm curling up beside central leg (y=16..21, x=3..10)
    for x, s in ((3, 0), (4, 3), (5, 3), (6, 3), (7, 2), (8, 1), (9, 0)):
        set_a(x, 21, s)
    for x, s in ((3, 0), (4, 5), (5, 4), (6, 4), (7, 2), (8, 2), (9, 1), (10, 0)):
        set_a(x, 20, s)
    for x, s in ((3, 0), (4, 5), (5, 5), (6, 4), (7, 2), (8, 2), (9, 0)):
        set_a(x, 19, s)
    for x, s in ((4, 0), (5, 5), (6, 4), (7, 3), (8, 0)):
        set_a(x, 18, s)
    for x, s in ((4, 0), (5, 4), (6, 3), (7, 0)):
        set_a(x, 17, s)
    set_a(5, 16, 0)
    set_a(6, 16, 0)

    # Right sweeping curved arm (y=22..26, mirror geometry with right-side shading)
    for x, s in ((19, 0), (20, 1), (21, 1), (22, 0)):
        set_a(x, 26, s)
    for x, s in ((18, 2), (19, 2), (20, 1), (21, 1), (22, 1), (23, 2), (24, 0)):
        set_a(x, 25, s)
    for x, s in ((18, 0), (19, 0), (20, 3), (21, 3), (22, 2), (23, 2), (24, 1), (25, 0)):
        set_a(x, 24, s)
    for x, s in ((22, 0), (23, 3), (24, 2), (25, 1), (26, 0)):
        set_a(x, 23, s)
    for x, s in ((23, 0), (24, 3), (25, 1), (26, 0)):
        set_a(x, 22, s)

    # Right broad anchor fluke / palm curling up beside central leg (y=16..21, x=21..28)
    for x, s in ((22, 0), (23, 3), (24, 2), (25, 2), (26, 1), (27, 1), (28, 0)):
        set_a(x, 21, s)
    for x, s in ((21, 0), (22, 4), (23, 4), (24, 3), (25, 2), (26, 1), (27, 1), (28, 0)):
        set_a(x, 20, s)
    for x, s in ((22, 0), (23, 4), (24, 4), (25, 3), (26, 1), (27, 1), (28, 0)):
        set_a(x, 19, s)
    for x, s in ((23, 0), (24, 4), (25, 2), (26, 2), (27, 0)):
        set_a(x, 18, s)
    for x, s in ((24, 0), (25, 3), (26, 2), (27, 0)):
        set_a(x, 17, s)
    set_a(25, 16, 0)
    set_a(26, 16, 0)

    for (ax, ay), acol in anchor_px.items():
        put_px(img, ax, ay, acol)

    # 4. Round Teak Tabletop in 3/4 perspective (x=2..29, y=2..15)
    # Per-column (y_top, y_rim, y_bot) indexed by dx = min(x, 31 - x) for dx = 2..15
    table_spans = {
        2: (7, 8, 10),
        3: (5, 9, 11),
        4: (4, 10, 12),
        5: (4, 11, 13),
        6: (3, 11, 13),
        7: (3, 11, 14),
        8: (3, 12, 14),
        9: (3, 12, 14),
        10: (2, 12, 15),
        11: (2, 13, 15),
        12: (2, 13, 15),
        13: (2, 13, 15),
        14: (2, 13, 15),
        15: (2, 13, 15),
    }

    table_mask = set()
    for x in range(2, 30):
        dx = min(x, 31 - x)
        yt, _, yb = table_spans[dx]
        for y in range(yt, yb + 1):
            table_mask.add((x, y))

    for x, y in table_mask:
        dx = min(x, 31 - x)
        yt, yrim, yb = table_spans[dx]
        is_border = any(
            (nx, ny) not in table_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            put_px(img, x, y, cha[0])
            continue

        if y < yrim:
            # 3/4 Round teak tabletop top plane
            if y == yt + 1 and x <= 19:
                col = cha[7] if 7 <= x <= 14 else cha[6]
            elif x <= 5 and y <= 8:
                col = cha[6]
            elif y in (6, 9) and 4 < x < 27:
                # Subtle horizontal teak plank seam lines
                col = cha[4] if x <= 16 else cha[3]
            elif (y == 7 and 6 <= x <= 13) or (y == 10 and 8 <= x <= 15):
                # Warm wood grain highlight along plank edges
                col = cha[6]
            else:
                if x + y * 1.35 < 26.5:
                    col = cha[5]
                elif x + y * 1.35 < 33.5:
                    col = cha[4]
                else:
                    col = cha[3]
            put_px(img, x, y, col)
        elif y == yrim:
            # Crisp front bevel ridge separating top plane from cylindrical apron
            if x <= 14:
                col = cha[6]
            elif x <= 21:
                col = cha[5]
            else:
                col = cha[4]
            put_px(img, x, y, col)
        else:
            # Cylindrical vertical teak rim thickness shaded left-to-right
            if x <= 8:
                col = cha[4]
            elif x <= 14:
                col = cha[3]
            elif x <= 21:
                col = cha[2]
            else:
                col = cha[1]
            put_px(img, x, y, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bicorne-sea-chest", (32, 32), draw_bicorne_sea_chest()),
        ("fa-parrot-feather-screen", (48, 32), draw_parrot_feather_screen()),
        ("fa-anchor-fluke-table", (32, 32), draw_anchor_fluke_table()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()