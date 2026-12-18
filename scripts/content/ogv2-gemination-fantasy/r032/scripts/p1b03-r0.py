import math
import os
import random
import sys
from PIL import Image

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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        set_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        set_px(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            set_px(img, x, y, color)


def verify_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % expected_w, idx // expected_w
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            x, y = idx % expected_w, idx // expected_w
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_biscuit_slab():
    """fa-camp-trail-biscuit-slab: 32x16 px.
    Thick golden biscuit slab on dark linen, square snapped from corner, deep scoring on top.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    linen = PAL["asphalt"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    crm = PAL["cream"]

    # 1. Soft opaque contact shadow under dark linen cloth
    hline(img, 4, 27, 15, ink[0])
    set_px(img, 3, 15, ink[1])
    set_px(img, 28, 15, ink[1])
    set_px(img, 2, 14, ink[0])
    set_px(img, 29, 14, ink[0])

    # 2. Dark linen cloth resting flat/folded on ground (x=1..30, y=2..14)
    cloth_spans = {
        2: (3, 27),
        3: (2, 28),
        4: (2, 29),
        5: (1, 29),
        6: (1, 30),
        7: (1, 30),
        8: (1, 30),
        9: (1, 30),
        10: (1, 30),
        11: (1, 30),
        12: (2, 29),
        13: (2, 29),
        14: (3, 28),
    }
    for y, (x0, x1) in cloth_spans.items():
        for x in range(x0, x1 + 1):
            is_border = (
                y in (2, 14)
                or x == x0
                or x == x1
                or (y == 3 and (x < cloth_spans[2][0] or x > cloth_spans[2][1]))
                or (y == 13 and (x < cloth_spans[14][0] or x > cloth_spans[14][1]))
            )
            if is_border:
                set_px(img, x, y, linen[0])
            elif y == 13:
                # Folded front thickness / stitched hem of dark linen
                if x < 16:
                    col = linen[3] if x % 3 == 1 else linen[2]
                else:
                    col = linen[2] if x % 3 == 1 else linen[1]
                set_px(img, x, y, col)
            else:
                # Top surface of dark linen with subtle cross-weave & folds
                d = x + y
                if d < 15:
                    base = linen[4] if (x + y) % 2 == 0 else linen[3]
                elif d < 29:
                    base = linen[3] if (x + y) % 2 == 0 else linen[2]
                else:
                    base = linen[2] if (x + y) % 2 == 0 else linen[1]
                set_px(img, x, y, base)

    # Diagonal cloth fold highlights on left margin and exposed right corner
    set_px(img, 2, 6, linen[5])
    set_px(img, 3, 5, linen[4])
    set_px(img, 2, 7, linen[4])
    for i in range(6):
        set_px(img, 22 + i, 8 + (i // 2), linen[4] if i < 3 else linen[3])
        set_px(img, 22 + i, 9 + (i // 2), linen[1])

    # Cast shadow from thick biscuit slab onto the dark linen
    hline(img, 5, 16, 12, linen[0])
    hline(img, 17, 19, 12, linen[1])
    vline(img, 19, 9, 11, linen[0])
    vline(img, 20, 9, 11, linen[1])
    hline(img, 20, 24, 9, linen[0])
    set_px(img, 25, 9, linen[1])
    vline(img, 26, 4, 8, linen[1])

    # 3. Thick Golden Biscuit Slab (3x2 grid of squares, front-right square snapped off)
    # Top plane: y=2..6 (5px), Front baked thickness: y=7..10 (4px), Outlines: y=1, y=11 -> 11px tall (~45% top plane)
    # Outlines (yellow[0] #4a3020)
    hline(img, 5, 24, 1, yel[0])       # top outline
    vline(img, 4, 2, 10, yel[0])       # left outline
    hline(img, 5, 18, 11, yel[0])      # bottom outline of Cols 1 & 2
    vline(img, 25, 2, 7, yel[0])       # right outline of Col 3 (Row 1)
    hline(img, 19, 24, 8, yel[0])      # bottom outline of Col 3 broken front wall
    vline(img, 19, 9, 10, yel[0])      # right outline of Col 2 broken side wall

    # Row 1 top squares: Col 1 (x=5..10), Col 2 (x=12..17), Col 3 (x=19..24), y=2..3
    row1_cols = [
        (5, [yel[5], yel[5], yel[4], yel[4], yel[4], yel[3]], [yel[4], yel[3], yel[1], yel[4], yel[3], yel[3]]),
        (12, [yel[5], yel[4], yel[4], yel[4], yel[3], yel[3]], [yel[4], yel[3], yel[1], yel[4], yel[3], yel[3]]),
        (19, [yel[4], yel[4], yel[4], yel[3], yel[3], yel[3]], [yel[4], yel[3], yel[1], yel[3], yel[3], yel[2]]),
    ]
    for x_start, r_top, r_bot in row1_cols:
        for dx in range(6):
            set_px(img, x_start + dx, 2, r_top[dx])
            set_px(img, x_start + dx, 3, r_bot[dx])

    # Row 2 top squares: Col 1 (x=5..10), Col 2 (x=12..17), y=5..6 (Col 3 Row 2 is snapped off!)
    row2_cols = [
        (5, [yel[5], yel[4], yel[4], yel[4], yel[3], yel[3]], [yel[4], yel[3], yel[1], yel[4], yel[3], yel[3]]),
        (12, [yel[4], yel[4], yel[4], yel[3], yel[3], yel[3]], [yel[4], yel[3], yel[1], yel[3], yel[3], yel[2]]),
    ]
    for x_start, r_top, r_bot in row2_cols:
        for dx in range(6):
            set_px(img, x_start + dx, 5, r_top[dx])
            set_px(img, x_start + dx, 6, r_bot[dx])

    # Deep scoring channels across the top
    # Vertical score 1 (x=11) & Vertical score 2 (x=18)
    vline(img, 11, 2, 6, yel[1])
    vline(img, 18, 2, 3, yel[1])
    # Horizontal score (y=4 across Cols 1 & 2)
    for x in range(5, 18):
        set_px(img, x, 4, yel[1] if x % 2 == 1 else org[2])
    set_px(img, 5, 4, yel[0])
    set_px(img, 11, 4, yel[0])
    set_px(img, 18, 4, yel[0])

    # Front baked crust face of Cols 1 & 2 (x=5..17, y=7..10)
    for x in range(5, 18):
        # Upper front crust shoulder (y=7)
        if x < 9:
            c7 = yel[4]
        elif x < 16:
            c7 = yel[3]
        else:
            c7 = yel[2]
        set_px(img, x, 7, c7)

        # Mid-upper toasted crust (y=8)
        c8 = yel[3] if x < 7 else (org[3] if x < 16 else yel[2])
        set_px(img, x, 8, c8)

        # Mid-lower flaky laminated side (y=9)
        if x in (6, 9, 13, 15):
            c9 = crm[3]
        elif x < 15:
            c9 = org[3]
        else:
            c9 = yel[2]
        set_px(img, x, 9, c9)

        # Lower browned base crust (y=10)
        c10 = org[2] if (x % 2 == 0 and x < 14) else yel[1]
        set_px(img, x, 10, c10)

    # Vertical V-notch of deep score continuing onto front edge at x=11
    set_px(img, 11, 7, yel[0])
    set_px(img, 11, 8, yel[1])
    set_px(img, 11, 9, org[2])

    # Snapped inner biscuit crumb surfaces (exposed porous flaky interior)
    # 1) Col 3 front-facing broken crumb cross-section (x=19..24, y=4..7)
    snap_y4 = [yel[1], crm[5], org[2], crm[5], yel[1], yel[2]]
    snap_y5 = [crm[4], crm[5], crm[4], crm[5], crm[4], crm[3]]
    snap_y6 = [crm[3], crm[4], yel[2], crm[4], crm[3], yel[2]]
    snap_y7 = [crm[2], crm[3], crm[3], crm[2], crm[3], crm[2]]
    for dx in range(6):
        set_px(img, 19 + dx, 4, snap_y4[dx])
        set_px(img, 19 + dx, 5, snap_y5[dx])
        set_px(img, 19 + dx, 6, snap_y6[dx])
        set_px(img, 19 + dx, 7, snap_y7[dx])

    # 2) Col 2 right-facing shaded broken crumb wall (x=18, y=5..10)
    right_break = [crm[3], crm[2], yel[2], crm[3], crm[2], yel[1]]
    for dy, col in enumerate(right_break):
        set_px(img, 18, 5 + dy, col)

    # Tiny snapped biscuit crumbs resting on the dark linen inside the missing corner
    set_px(img, 22, 10, crm[4])
    set_px(img, 22, 11, yel[0])
    set_px(img, 25, 11, yel[4])
    set_px(img, 26, 11, yel[1])

    return img


def draw_copper_bedwarmer():
    """fa-camp-copper-bedwarmer: 48x16 px.
    Broad copper warming pan on ground, domed perforated lid at one end, stout red wooden handle at other.
    """
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    cop = PAL["orange"]
    rw = PAL["maple"]
    red = PAL["red"]

    # 1. Soft opaque contact shadow on ground beneath pan basin and resting handle
    hline(img, 6, 17, 15, ink[0])
    set_px(img, 5, 15, ink[1])
    set_px(img, 18, 15, ink[1])
    hline(img, 4, 5, 14, ink[0])
    hline(img, 18, 19, 14, ink[0])
    set_px(img, 3, 14, ink[1])
    set_px(img, 20, 14, ink[1])

    hline(img, 23, 29, 12, ink[1])
    set_px(img, 30, 13, ink[1])
    hline(img, 31, 39, 13, ink[0])
    hline(img, 40, 41, 13, ink[1])
    hline(img, 42, 45, 13, ink[0])
    set_px(img, 46, 13, ink[1])

    # 2. Lower Copper Ember Basin / Deep Pan Wall (y=10..14, x=2..21)
    bowl_spans = {
        10: (2, 21),
        11: (2, 21),
        12: (3, 20),
        13: (5, 18),
        14: (6, 17),
    }
    for y, (x0, x1) in bowl_spans.items():
        for x in range(x0, x1 + 1):
            if y == 14 or x == x0 or x == x1 or (y == 13 and x in (5, 18)) or (y == 12 and x in (3, 4, 19, 20)):
                set_px(img, x, y, cop[0])
            elif y == 10:
                set_px(img, x, y, cop[2] if x < 7 else cop[1])
            elif y == 11:
                if x < 5:
                    c = cop[3]
                elif x == 5:
                    c = cop[4]
                elif x <= 8:
                    c = cop[5]
                elif x <= 11:
                    c = cop[4]
                elif x <= 14:
                    c = cop[3]
                elif x <= 17:
                    c = cop[2]
                else:
                    c = cop[1]
                set_px(img, x, y, c)
            elif y == 12:
                if x <= 5:
                    c = cop[2]
                elif x <= 9:
                    c = cop[4]
                elif x <= 13:
                    c = cop[3]
                elif x <= 16:
                    c = cop[2]
                else:
                    c = cop[1]
                set_px(img, x, y, c)
            elif y == 13:
                set_px(img, x, y, cop[2] if x <= 11 else cop[1])

    # 3. Broad Rolled Pan Rim / Flange (x=1..22, y=5..10)
    rim_spans = {
        5: (2, 21),
        6: (1, 22),
        7: (1, 22),
        8: (2, 21),
        9: (4, 19),
        10: (7, 16),
    }
    for y, (x0, x1) in rim_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or (y == 5 and x in (2, 3, 20, 21)):
                set_px(img, x, y, cop[0])
            elif y == 10:
                # Overhanging rim underside crease above copper bowl
                set_px(img, x, y, cop[1] if x <= 11 else cop[0])
            elif y == 9 and x in (4, 5, 6, 17, 18, 19):
                set_px(img, x, y, cop[1] if x < 10 else cop[0])
            elif y == 8 and x in (2, 3, 20, 21):
                set_px(img, x, y, cop[0])
            else:
                # Polished rolled copper rim surface lit from top-left
                if x <= 11:
                    set_px(img, x, y, cop[5] if x >= 4 else cop[4])
                elif x <= 15:
                    set_px(img, x, y, cop[4])
                elif x <= 18:
                    set_px(img, x, y, cop[3])
                else:
                    set_px(img, x, y, cop[2])

    # 4. Domed Perforated Copper Lid (x=3..20, y=1..8)
    dome_spans = {
        1: (8, 15),
        2: (6, 17),
        3: (4, 19),
        4: (3, 20),
        5: (3, 20),
        6: (4, 19),
        7: (6, 17),
        8: (8, 15),
    }
    for y, (x0, x1) in dome_spans.items():
        for x in range(x0, x1 + 1):
            is_top_outline = (
                y == 1
                or (y == 2 and x in (6, 7, 16, 17))
                or (y == 3 and x in (4, 5, 18, 19))
                or (y in (4, 5) and x in (3, 20))
            )
            is_base_seam = (
                y == 8
                or (y == 7 and x in (6, 7, 16, 17))
                or (y == 6 and x in (4, 5, 18, 19))
            )
            if is_top_outline:
                set_px(img, x, y, cop[0])
            elif is_base_seam:
                set_px(img, x, y, cop[1] if x < 13 else cop[0])
            else:
                # Smooth radial 3D dome shading with top-left specular gleam
                dist = math.hypot((x - 8.2) / 1.45, (y - 3.3) / 1.0)
                if dist < 2.2:
                    c = cop[5]
                elif dist < 4.5:
                    c = cop[4]
                elif dist < 6.8:
                    c = cop[3]
                elif dist < 8.8:
                    c = cop[2]
                else:
                    c = cop[1]
                set_px(img, x, y, c)

    # Central raised copper lid finial knob
    set_px(img, 11, 4, cop[5])
    set_px(img, 12, 4, cop[3])
    set_px(img, 12, 5, cop[1])

    # Crisp punched perforation vents across the domed lid
    perforations = [
        (10, 2), (13, 2),
        (7, 3), (16, 3),
        (6, 5), (17, 5),
        (9, 6), (14, 6),
    ]
    for px, py in perforations:
        set_px(img, px, py, cop[0])

    # 5. Lid Hinge & Riveted Copper Socket Collar (x=20..26, y=5..11)
    # Hinge strap on right shoulder of lid
    hline(img, 20, 22, 5, cop[0])
    set_px(img, 20, 6, cop[5])
    set_px(img, 21, 6, cop[4])
    set_px(img, 22, 6, cop[3])

    # Cylindrical copper socket ferrule (x=22..26, y=6..11)
    hline(img, 23, 26, 6, cop[0])
    hline(img, 22, 26, 11, cop[0])
    for x in range(22, 27):
        if x == 26:
            # Raised collar ring at end of copper ferrule
            set_px(img, x, 7, cop[5])
            set_px(img, x, 8, cop[4])
            set_px(img, x, 9, cop[3])
            set_px(img, x, 10, cop[1])
        else:
            set_px(img, x, 7, cop[5] if x < 25 else cop[4])
            set_px(img, x, 8, cop[4] if x < 24 else cop[3])
            set_px(img, x, 9, cop[3] if x < 24 else cop[2])
            set_px(img, x, 10, cop[1])
    set_px(img, 24, 8, cop[0])  # socket rivet

    # 6. Stout Turned Red Wooden Handle (x=27..46, y=5..12)
    for x in range(27, 47):
        if x == 46:
            # Rounded tip outline of end pommel
            vline(img, 46, 7, 10, rw[0])
            continue

        if x in (27, 28, 29, 31, 39, 41, 42, 45):
            # 6px stout neck / shoulder segments (y=6..11)
            set_px(img, x, 6, rw[0])
            set_px(img, x, 7, red[4] if x not in (39, 45) else rw[4])
            set_px(img, x, 8, rw[4] if x not in (45,) else rw[3])
            set_px(img, x, 9, rw[2])
            set_px(img, x, 10, rw[1])
            set_px(img, x, 11, rw[0])
        elif x in (30, 40):
            # Turned decorative lathe grooves (y=6..11)
            set_px(img, x, 6, rw[0])
            set_px(img, x, 7, rw[3])
            set_px(img, x, 8, rw[2])
            set_px(img, x, 9, rw[1])
            set_px(img, x, 10, rw[1])
            set_px(img, x, 11, rw[0])
        elif 32 <= x <= 38:
            # Stout swelled central barrel grip (8px tall: y=5..12)
            set_px(img, x, 5, rw[0])
            set_px(img, x, 6, red[4] if 33 <= x <= 36 else rw[4])
            set_px(img, x, 7, rw[5] if 33 <= x <= 36 else red[4])
            set_px(img, x, 8, rw[4] if x in (33, 35) else rw[3])
            set_px(img, x, 9, rw[2])
            set_px(img, x, 10, rw[2] if x in (34, 35) else rw[1])
            set_px(img, x, 11, rw[1])
            set_px(img, x, 12, rw[0])
        elif x in (43, 44):
            # Bulbous rounded end pommel resting near ground (8px tall: y=5..12)
            set_px(img, x, 5, rw[0])
            set_px(img, x, 6, red[4] if x == 43 else rw[4])
            set_px(img, x, 7, rw[5] if x == 43 else red[4])
            set_px(img, x, 8, rw[4])
            set_px(img, x, 9, rw[3])
            set_px(img, x, 10, rw[2])
            set_px(img, x, 11, rw[1])
            set_px(img, x, 12, rw[0])

    return img


def paint_fern_frond(img, x0, y0, x1, y1, max_hw, arch_y, mode):
    """Paints one broad pinnate bracken fern frond radiating from the cinched waist."""
    fol = PAL["foliage"]
    moss = PAL["moss"]

    if mode == "bottom_bed":
        c_edge, c_dark, c_mid, c_lit, c_stem = fol[0], fol[1], fol[2], fol[3], fol[3]
    elif mode == "front_lower":
        c_edge, c_dark, c_mid, c_lit, c_stem = fol[0], fol[1], fol[2], fol[4], fol[4]
    elif mode == "front_mid":
        c_edge, c_dark, c_mid, c_lit, c_stem = fol[0], fol[2], fol[3], fol[5], moss[3]
    elif mode == "top_back":
        c_edge, c_dark, c_mid, c_lit, c_stem = fol[1], fol[3], fol[4], fol[6], moss[4]
    elif mode == "top_hero":
        c_edge, c_dark, c_mid, c_lit, c_stem = fol[1], fol[3], fol[5], fol[6], moss[4]
    else:  # shoulder_hero
        c_edge, c_dark, c_mid, c_lit, c_stem = fol[0], fol[2], fol[4], fol[6], moss[4]

    dx = x1 - x0
    dy = y1 - y0
    length = max(1.0, math.hypot(dx, dy))
    nx = -dy / length
    ny = dx / length
    # Ensure normal (nx, ny) points toward upper-left (-y) for top-left light orientation
    if ny > 0:
        nx, ny = -nx, -ny

    steps = int(length * 3.5) + 1
    spine_pts = []
    for s in range(steps + 1):
        t = s / steps
        sx = x0 + dx * t
        sy = y0 + dy * t + arch_y * math.sin(math.pi * t)
        spine_pts.append((t, sx, sy))

        # Broad frond envelope: flares out quickly past binding, tapers cleanly to pointed tip
        if t < 0.25:
            env = 0.45 + 0.55 * (t / 0.25)
        else:
            env = max(0.0, 1.0 - ((t - 0.25) / 0.75) ** 1.15)

        # Serrated pinnate fern leaflets every ~2.8 px along frond length
        dist_along = t * length
        tooth = 0.5 * (1.0 + math.cos(2.0 * math.pi * dist_along / 2.9))
        serr = 0.68 + 0.32 * tooth
        hw = max(1.15 * (1.0 - t * 0.7), max_hw * env * serr)
        if t > 0.92:
            hw = 0.8

        ihw = int(math.ceil(hw)) + 1
        for k in range(-ihw * 2, ihw * 2 + 1):
            off = k * 0.5
            if abs(off) > hw:
                continue
            px = int(round(sx + nx * off))
            py = int(round(sy + ny * off))
            if px < 12 or px >= 31 or py < 1 or py >= 30:
                continue

            # Drop-shadow / dark outer rim on the lower side of overlapping fronds
            if off < -hw + 0.75:
                col = c_edge
            elif off > 0.45:
                # Upper-left side of frond catches top-left light; ridges of pinnae brighter
                col = c_lit if tooth > 0.45 else c_mid
            elif off < -0.45:
                # Lower-right side of frond shaded darker; notches between pinnae deepest
                col = c_mid if tooth > 0.6 else c_dark
            else:
                col = c_mid
            set_px(img, px, py, col)

    # Central frond rachis (midrib stem)
    for t, sx, sy in spine_pts:
        if 0.04 <= t <= 0.88:
            px, py = int(round(sx)), int(round(sy))
            if 13 <= px <= 29 and 2 <= py <= 28:
                set_px(img, px, py, c_stem)


def draw_bracken_bale():
    """fa-camp-bracken-bale: 32x32 px.
    Thick sheaf of cut green bracken on its side, cinched at stalks so broad fronds fan out beyond brown binding.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    fol = PAL["foliage"]
    moss = PAL["moss"]
    straw = PAL["straw"]
    wood = PAL["wood"]

    # 1. Soft opaque contact shadow on ground beneath stalks, binding waist, and fanned fronds
    hline(img, 3, 9, 24, ink[0])
    hline(img, 4, 8, 25, ink[1])
    hline(img, 9, 13, 23, ink[0])
    hline(img, 9, 13, 24, ink[1])
    hline(img, 13, 17, 25, ink[0])
    hline(img, 14, 17, 26, ink[1])
    hline(img, 16, 20, 27, ink[0])
    hline(img, 18, 26, 28, ink[0])
    hline(img, 17, 27, 29, ink[1])
    hline(img, 20, 25, 30, ink[1])

    # 2. Dense inner 3D core of the fanned bracken sheaf (x=13..25, y=5..26) so zero gaps appear inside
    for x in range(13, 26):
        t = (x - 13) / 12.0
        y_top = int(round(8 - 3.5 * math.sin(math.pi * min(1.0, t * 1.1))))
        y_bot = int(round(22 + 4.5 * math.sin(math.pi * min(1.0, t * 1.05))))
        y_shoulder = int(round(13 + 1.0 * t))
        for y in range(y_top, y_bot + 1):
            if y <= y_shoulder:
                c = fol[4] if (x + y) % 2 == 0 else fol[3]
            elif y <= y_shoulder + 5:
                c = fol[2]
            else:
                c = fol[1]
            set_px(img, x, y, c)

    # 3. Broad layered pinnate bracken fronds fanning out beyond the brown binding (back/bottom to top/hero)
    # Lower front ground-resting fronds (shaded front vertical thickness of sheaf)
    paint_fern_frond(img, 13, 21, 24, 28, 3.2, 0.8, "bottom_bed")
    paint_fern_frond(img, 13, 19, 28, 25, 3.6, 0.9, "front_lower")
    paint_fern_frond(img, 13, 17, 30, 20, 3.8, 0.5, "front_mid")

    # Upper-back fanning fronds (flaring upward well beyond the cinched waist)
    paint_fern_frond(img, 13, 10, 24, 3, 3.4, -0.9, "top_back")
    paint_fern_frond(img, 13, 11, 28, 7, 3.8, -0.7, "top_hero")

    # Hero 3/4 shoulder frond bridging sunlit top plane (y=3..14) and shaded front face (y=15..28)
    paint_fern_frond(img, 13, 14, 30, 14, 4.1, -0.4, "shoulder_hero")
    # Secondary upper-left splayed frond tuft right past the binding
    paint_fern_frond(img, 13, 12, 22, 10, 3.0, -0.5, "top_hero")

    # Guarantee crisp material outline (foliage[0]) around the entire green frond silhouette
    frond_pixels = []
    for y in range(1, 31):
        for x in range(13, 31):
            if img.getpixel((x, y))[3] == 255 and img.getpixel((x, y)) not in (ink[0], ink[1]):
                touches_empty = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if nx < 0 or nx >= 32 or ny < 0 or ny >= 32:
                        touches_empty = True
                    else:
                        np = img.getpixel((nx, ny))
                        if np[3] == 0 or np in (ink[0], ink[1]):
                            touches_empty = True
                if touches_empty and x > 13:
                    frond_pixels.append((x, y))
    for x, y in frond_pixels:
        set_px(img, x, y, fol[0])

    # Deep cinch shadow where fronds emerge from beneath the tight binding
    for y in range(9, 22):
        if img.getpixel((13, y))[3] == 255 and y not in (9, 21):
            set_px(img, 13, y, fol[1] if y < 14 else fol[0])

    # 4. Thick Bundled Cut Bracken Stalks on Left (x=1..9, y=7..23)
    # 8 stacked fibrous olive-green stalks with staggered pale cut pith butts on left end
    stalk_defs = [
        # (y_top, x_start, butt_hi, butt_lo, stem_hi, stem_lo)
        (8, 3, straw[4], straw[3], moss[5], moss[3]),   # top plane
        (10, 2, straw[4], straw[3], moss[5], moss[2]),  # top plane
        (12, 2, straw[4], straw[2], moss[4], moss[2]),  # top plane
        (14, 1, straw[4], straw[3], moss[5], moss[1]),  # 3/4 shoulder ridge
        (16, 2, straw[3], straw[2], moss[3], moss[1]),  # front shaded face
        (18, 2, straw[3], moss[2], moss[3], moss[1]),   # front shaded face
        (20, 2, straw[2], moss[1], moss[2], moss[1]),   # lower front face
        (22, 3, straw[2], moss[0], moss[1], moss[0]),   # bottom tucked stalk
    ]
    hline(img, 3, 8, 7, moss[0])   # top stalk bundle outline
    hline(img, 3, 8, 23, moss[0])  # bottom stalk bundle outline

    for y_st, xs, b_hi, b_lo, s_hi, s_lo in stalk_defs:
        # Left outline cap of individual cut stalk
        set_px(img, xs - 1, y_st, moss[0])
        if y_st < 22:
            set_px(img, xs - 1, y_st + 1, moss[0])
        # Exposed cut stalk cross-section (pithy straw core + dark ring)
        set_px(img, xs, y_st, b_hi)
        if y_st < 22:
            set_px(img, xs, y_st + 1, b_lo)
        set_px(img, xs + 1, y_st, b_lo if y_st >= 16 else straw[3])
        if y_st < 22:
            set_px(img, xs + 1, y_st + 1, moss[1])

        # Parallel ridged stalk running right into the pinched binding at x=8..9
        for x in range(xs + 2, 9):
            pinch_shade = (x == 8)
            c_top = moss[3] if (pinch_shade and y_st < 15) else (moss[2] if pinch_shade else s_hi)
            set_px(img, x, y_st, c_top)
            if y_st < 22:
                set_px(img, x, y_st + 1, s_lo)

    # Pinch taper at x=8 entering binding
    set_px(img, 8, 8, moss[0])
    set_px(img, 8, 22, moss[0])

    # 5. Tight Brown Binding Cinching the Sheaf Waist (x=9..12, y=8..22 + knot at x=10..13)
    hline(img, 9, 12, 8, wood[0])   # top binding outline
    hline(img, 9, 12, 22, wood[0])  # bottom binding outline

    for y in range(9, 22):
        # Two thick twisted rope coils (x=9..10 and x=11..12) shaded in 3/4 cylindrical lighting
        if y <= 10:
            c_rope, c_groove = wood[6], wood[3]
        elif y <= 13:
            c_rope, c_groove = wood[5], wood[2]
        elif y <= 16:
            c_rope, c_groove = wood[4], wood[2]
        elif y <= 19:
            c_rope, c_groove = wood[3], wood[1]
        else:
            c_rope, c_groove = wood[2], wood[1]

        # Diagonal rope twist highlights and dark material border edges
        set_px(img, 9, y, wood[1] if y > 14 else wood[2])
        set_px(img, 10, y, c_rope if y % 2 == 1 else c_groove)
        set_px(img, 11, y, c_groove if y % 2 == 1 else c_rope)
        set_px(img, 12, y, wood[1] if y < 14 else wood[0])

    # Chunky tied binding knot & short cord ends on upper-front of waist (x=10..13, y=12..17)
    set_px(img, 10, 12, wood[6])
    set_px(img, 11, 12, wood[6])
    set_px(img, 12, 12, wood[4])
    set_px(img, 13, 12, wood[0])

    set_px(img, 10, 13, wood[5])
    set_px(img, 11, 13, wood[6])
    set_px(img, 12, 13, wood[4])
    set_px(img, 13, 13, wood[0])

    set_px(img, 10, 14, wood[3])
    set_px(img, 11, 14, wood[4])
    set_px(img, 12, 14, wood[2])
    set_px(img, 13, 14, wood[0])

    # Two short hanging rope tail tips below the knot
    set_px(img, 10, 15, wood[4])
    set_px(img, 10, 16, wood[3])
    set_px(img, 10, 17, wood[0])
    set_px(img, 12, 15, wood[4])
    set_px(img, 12, 16, wood[2])
    set_px(img, 13, 15, wood[0])
    set_px(img, 13, 16, wood[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-trail-biscuit-slab", 32, 16, draw_biscuit_slab),
        ("fa-camp-copper-bedwarmer", 48, 16, draw_copper_bedwarmer),
        ("fa-camp-bracken-bale", 32, 32, draw_bracken_bale),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        verify_sprite(img, w, h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()