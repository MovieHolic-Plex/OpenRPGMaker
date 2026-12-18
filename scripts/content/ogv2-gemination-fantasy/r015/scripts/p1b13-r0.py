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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def fill_rect(px, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = col


def hline(px, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px[x, y] = col


def vline(px, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px[x, y] = col


def draw_tavern_settle() -> Image.Image:
    """48x32 dark oak settle with tall solid plank back, long red cushion, and enclosed box sides to floor."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    px = img.load()
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    rd = PAL["red"]
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadow on floor
    hline(px, 3, 45, 30, sh[1])
    hline(px, 5, 44, 30, sh[0])
    px[2, 29] = sh[1]
    px[45, 28] = sh[1]
    px[45, 29] = sh[0]
    px[46, 29] = sh[1]

    # 2. Tall backrest top plane & corner post finials (y = 1..4, x = 4..43)
    # Left & right post caps slightly raised at y = 1
    hline(px, 5, 8, 1, dw[0])
    hline(px, 39, 42, 1, dw[0])
    hline(px, 9, 38, 1, dw[0])
    vline(px, 4, 2, 8, dw[0])
    vline(px, 43, 2, 8, dw[0])

    # Top plane of tall plank backrest (3/4 depth y = 2..4)
    hline(px, 5, 33, 2, dw[5])
    hline(px, 34, 42, 2, dw[4])
    px[5, 2] = wd[4]
    px[6, 2] = wd[4]
    hline(px, 5, 35, 3, dw[4])
    hline(px, 36, 42, 3, dw[3])
    hline(px, 5, 28, 4, dw[5])
    hline(px, 29, 42, 4, dw[4])
    # Post seam lines on top rail
    vline(px, 8, 2, 4, dw[2])
    vline(px, 39, 2, 4, dw[1])

    # 3. Tall solid vertical plank back (front face y = 5..13, x = 4..43)
    # Left & right upper back stiles (x = 5..8, x = 39..42, y = 5..8)
    fill_rect(px, 5, 5, 7, 8, dw[3])
    vline(px, 5, 5, 8, dw[4])
    vline(px, 8, 5, 8, dw[1])
    fill_rect(px, 40, 5, 42, 8, dw[2])
    vline(px, 39, 5, 8, dw[1])
    vline(px, 42, 5, 8, dw[1])

    # 5 vertical oak planks across x = 9..38, y = 5..13
    plank_ranges = [(9, 14), (15, 20), (21, 26), (27, 32), (33, 38)]
    for idx, (px0, px1) in enumerate(plank_ranges):
        for x in range(px0, px1 + 1):
            for y in range(5, 14):
                if y == 5:
                    col = dw[1]  # cornice overhang shadow
                elif x == px1 and idx < 4:
                    col = dw[1]  # vertical plank groove
                else:
                    # Top-left to bottom-right lighting + individual plank bevel
                    rel_x = x - px0
                    if idx <= 1:
                        col = dw[4] if (rel_x == 0 and y < 11) else dw[3]
                    elif idx == 2:
                        col = dw[4] if (rel_x == 0 and y < 9) else (dw[3] if rel_x < 4 else dw[2])
                    else:
                        col = dw[3] if (rel_x == 0 and y < 10) else dw[2]
                    if y >= 12 and col == dw[3]:
                        col = dw[2]
                px[x, y] = col
        # Subtle wood grain & oak dowel pegs
        px[px0 + 1, 7] = dw[1]
        px[px0 + 3, 7] = dw[1]
        if idx < 3:
            vline(px, px0 + 2, 8, 10, dw[4])
        else:
            vline(px, px0 + 2, 9, 11, dw[1])

    # Cast shadow from left wing/post onto leftmost plank
    vline(px, 9, 6, 13, dw[1])
    vline(px, 10, 8, 13, dw[2])

    # 4. Enclosed box sides reaching all the way to the floor (x = 3..9 and x = 38..44, y = 9..29)
    # Left enclosed box side: 3/4 armrest top plane (y = 9..18) + front enclosed panel to floor (y = 19..29)
    hline(px, 3, 9, 9, dw[0])
    vline(px, 3, 9, 29, dw[0])
    vline(px, 9, 9, 29, dw[0])
    hline(px, 3, 9, 29, dw[0])

    # Left armrest top plane (y = 10..18, x = 4..8)
    fill_rect(px, 4, 10, 8, 17, dw[4])
    vline(px, 4, 10, 17, dw[5])
    vline(px, 5, 11, 16, dw[5])
    px[4, 17] = wd[4]
    px[5, 17] = wd[4]
    vline(px, 8, 10, 17, dw[3])
    # Armrest front bullnose (y = 18) & under-lip shadow (y = 19)
    hline(px, 4, 7, 18, dw[5])
    px[8, 18] = dw[4]
    hline(px, 4, 8, 19, dw[1])

    # Left enclosed box front face reaching floor (y = 20..28, x = 4..8)
    fill_rect(px, 4, 20, 8, 28, dw[3])
    vline(px, 4, 20, 27, dw[4])
    # Recessed box side front moulding
    fill_rect(px, 5, 21, 7, 26, dw[2])
    hline(px, 5, 7, 21, dw[1])
    hline(px, 5, 7, 26, dw[3])
    hline(px, 4, 8, 28, dw[2])  # floor plinth

    # Right enclosed box side (x = 38..44, y = 9..29), shaded darker for top-left light
    hline(px, 38, 44, 9, dw[0])
    vline(px, 38, 9, 29, dw[0])
    vline(px, 44, 9, 29, dw[0])
    hline(px, 38, 44, 29, dw[0])

    # Right armrest top plane (y = 10..18, x = 39..43)
    fill_rect(px, 39, 10, 43, 17, dw[3])
    vline(px, 39, 10, 17, dw[4])
    vline(px, 40, 11, 16, dw[4])
    vline(px, 43, 10, 17, dw[2])
    hline(px, 39, 42, 18, dw[4])
    px[43, 18] = dw[3]
    hline(px, 39, 43, 19, dw[1])

    # Right enclosed box front face reaching floor (y = 20..28, x = 39..43)
    fill_rect(px, 39, 20, 43, 28, dw[2])
    fill_rect(px, 40, 21, 42, 26, dw[1])
    hline(px, 40, 42, 26, dw[2])
    hline(px, 39, 43, 28, dw[1])

    # 5. Long red cushion (x = 10..37, y = 13..22: 3/4 top plane y = 13..19 + plush front bolster y = 20..22)
    hline(px, 10, 37, 13, rd[0])
    hline(px, 10, 37, 22, rd[0])

    # Cushion top surface (y = 14..19)
    for y in range(14, 20):
        for x in range(10, 38):
            if x == 10:
                col = rd[1]  # cast shadow from left box side
            elif x == 11:
                col = rd[2]
            elif y == 14:
                col = rd[2] if x > 31 else rd[3]
            elif x >= 35:
                col = rd[2]
            elif x >= 30:
                col = rd[3]
            else:
                col = rd[4] if y >= 15 else rd[3]
            px[x, y] = col

    # Front rounded crown of cushion (y = 19) & vertical front roll (y = 20..21)
    hline(px, 12, 29, 19, rd[4])
    hline(px, 13, 24, 19, rd[5])
    hline(px, 30, 36, 19, rd[3])
    px[37, 19] = rd[2]

    for x in range(10, 38):
        px[x, 20] = rd[2] if (x <= 11 or x >= 34) else rd[3]
        px[x, 21] = rd[1] if (x <= 11 or x >= 32) else rd[2]

    # Button tufts & fabric creases across long cushion
    for tx in (16, 23, 30):
        px[tx, 16] = rd[1]
        px[tx + 1, 16] = rd[2]
        px[tx, 17] = rd[2]
        px[tx - 1, 15] = rd[5]
        px[tx - 1, 19] = rd[4]
        px[tx, 19] = rd[3]
        px[tx, 20] = rd[2]
        px[tx, 21] = rd[1]

    # 6. Enclosed oak box base under cushion reaching all the way to the floor (x = 10..37, y = 23..29)
    hline(px, 10, 37, 23, dw[1])  # cushion overhang shadow
    fill_rect(px, 10, 24, 37, 27, dw[3])
    fill_rect(px, 29, 24, 37, 27, dw[2])

    # Three recessed oak chest panels on the enclosed base
    for bx0, bx1, is_right in ((12, 18, False), (21, 27, False), (30, 35, True)):
        fill_rect(px, bx0, 25, bx1, 26, dw[1] if is_right else dw[2])
        hline(px, bx0, bx1, 25, dw[1])
        hline(px, bx0, bx1, 27, dw[2] if is_right else dw[4])

    # Continuous bottom plinth & floor outline connecting seamlessly with enclosed sides
    hline(px, 10, 27, 28, dw[2])
    hline(px, 28, 37, 28, dw[1])
    hline(px, 10, 37, 29, dw[0])

    return img


def draw_red_leg(px, x0: int, y0: int, y1: int, splay_dir: int, right_side: bool) -> None:
    """Draw one 4px-wide red stool leg with top-left lighting and slight lower splay."""
    rd = PAL["red"]
    mid_y = (y0 + y1) // 2 + 1
    for y in range(y0, y1 + 1):
        shift = splay_dir if y >= mid_y else 0
        lx = x0 + shift
        if y == y0:
            # Top mount crease against pine seat
            px[lx, y] = rd[0]
            px[lx + 1, y] = rd[2] if right_side else rd[3]
            px[lx + 2, y] = rd[1] if right_side else rd[2]
            px[lx + 3, y] = rd[0]
        elif y == y1:
            # Crisp squared foot bottom outline
            hline(px, lx, lx + 3, y, rd[0])
        else:
            px[lx, y] = rd[0]
            if right_side:
                c_left = rd[4] if y == y0 + 1 else rd[3]
                c_right = rd[2] if y == y1 - 1 else rd[1]
            else:
                c_left = rd[5] if y == y0 + 1 else rd[4]
                c_right = rd[3] if y == y1 - 1 else rd[2]
            px[lx + 1, y] = c_left
            px[lx + 2, y] = c_right
            px[lx + 3, y] = rd[0]


def draw_nesting_stools() -> Image.Image:
    """32x32 three square pine stools nested in a tapering stack with pale worn top and staggered red front legs."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    cd = PAL["cedar"]
    cr = PAL["cream"]
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadows under the floor-standing feet
    hline(px, 2, 7, 30, sh[1])
    hline(px, 3, 6, 30, sh[0])
    px[7, 29] = sh[1]
    hline(px, 24, 29, 30, sh[1])
    hline(px, 25, 28, 30, sh[0])
    px[29, 29] = sh[1]

    # 2. Bottom square pine stool seat (widest tier in tapering stack: x = 4..27, y = 13..19)
    # 3/4 side top ledges peeking out (y = 13..16)
    hline(px, 5, 26, 13, cd[0])
    for y in range(14, 17):
        x_l = 5 if y == 14 else 4
        x_r = 26 if y == 14 else 27
        px[x_l, y] = cd[0]
        px[x_l + 1, y] = cd[4]
        px[x_r - 1, y] = cd[2]
        px[x_r, y] = cd[0]
    # Bottom seat front pine rim (y = 17..19, x = 4..27)
    for x in range(4, 28):
        if x in (4, 27):
            vline(px, x, 17, 19, cd[0])
        else:
            px[x, 16] = cd[1]  # shadow under middle stool
            px[x, 17] = cd[4] if x < 18 else cd[3]
            px[x, 18] = cd[3] if x < 18 else cd[2]
            px[x, 19] = cd[0]
    # Dark under-seat shadow rail visible in center gap
    hline(px, 14, 17, 20, cd[1])

    # Bottom pair of front red legs reaching the floor (y = 19..29)
    draw_red_leg(px, 4, 19, 29, splay_dir=-1, right_side=False)
    draw_red_leg(px, 24, 19, 29, splay_dir=1, right_side=True)

    # 3. Middle square pine stool seat (middle tier in tapering stack: x = 6..25, y = 8..15)
    hline(px, 7, 24, 8, cd[0])
    for y in range(9, 13):
        x_l = 7 if y <= 9 else 6
        x_r = 24 if y <= 9 else 25
        px[x_l, y] = cd[0]
        px[x_l + 1, y] = cd[5] if y < 11 else cd[4]
        px[x_r - 1, y] = cd[3] if y < 11 else cd[2]
        px[x_r, y] = cd[0]
    # Middle seat front pine rim (y = 13..15, x = 6..25)
    for x in range(6, 26):
        if x in (6, 25):
            vline(px, x, 13, 15, cd[0])
        else:
            px[x, 12] = cd[1]
            px[x, 13] = cd[5] if x < 17 else cd[4]
            px[x, 14] = cd[3] if x < 17 else cd[2]
            px[x, 15] = cd[0]

    # Middle pair of staggered front red legs (y = 15..25)
    draw_red_leg(px, 7, 15, 25, splay_dir=0, right_side=False)
    draw_red_leg(px, 21, 15, 25, splay_dir=0, right_side=True)

    # 4. Top square pine stool seat with pale worn 3/4 top plane (x = 8..23, y = 2..11)
    hline(px, 9, 22, 2, cd[0])
    for y in range(3, 9):
        x_l = 9 if y <= 4 else 8
        x_r = 22 if y <= 4 else 23
        px[x_l, y] = cd[0]
        px[x_r, y] = cd[0]
        for x in range(x_l + 1, x_r):
            # Base warm pale pine top with subtle top-left lighting
            dist = math.hypot((x - 14.5) / 4.8, (y - 5.3) / 2.3)
            if dist < 0.72:
                col = cr[6]  # pale worn center core
            elif dist < 1.15:
                col = cr[5]  # worn pale ring
            elif x + y < 22:
                col = cd[6]
            elif x > 19 and y >= 6:
                col = cd[4]
            else:
                col = cd[5]
            px[x, y] = col

    # Subtle pine plank grain lines & top-left rim bevel on pale worn top
    hline(px, 10, 17, 3, cr[5])
    px[10, 5] = cd[4]
    px[11, 5] = cd[5]
    px[19, 5] = cd[4]
    px[20, 5] = cd[4]
    px[10, 7] = cd[4]
    px[20, 7] = cd[3]
    px[21, 7] = cd[3]

    # Top stool front pine slab thickness (y = 9..11, x = 8..23)
    for x in range(8, 24):
        if x in (8, 23):
            vline(px, x, 9, 11, cd[0])
        else:
            px[x, 9] = cr[5] if x < 15 else (cd[6] if x < 19 else cd[5])
            px[x, 10] = cd[4] if x < 16 else (cd[3] if x < 20 else cd[2])
            px[x, 11] = cd[0]

    # Top pair of staggered front red legs (y = 11..21)
    draw_red_leg(px, 10, 11, 21, splay_dir=0, right_side=False)
    draw_red_leg(px, 18, 11, 21, splay_dir=0, right_side=True)

    return img


def draw_skittle(px, x0: int, y0: int, back_tier: int = 0) -> None:
    """Draw one 9x17 stout 3/4 cream skittle with a curved red collar around its narrow neck."""
    cr = PAL["cream"]
    rd = PAL["red"]

    C0 = cr[0]
    # Slight ambient depth shading on back-row lower bellies so tightly grouped pins separate cleanly
    C1 = cr[1]
    C2 = cr[1] if back_tier == 2 else cr[2]
    C3 = cr[2] if back_tier == 2 else cr[3]
    C4 = cr[4]
    C5 = cr[5]
    C6 = cr[6]

    R0, R1, R2, R3, R4, R5 = rd[0], rd[1], rd[2], rd[3], rd[4], rd[5]
    _ = None

    rows = [
        # Knob head with bright 3/4 top-left cap (dy = 0..3)
        [_, _, C0, C0, C0, C0, C0, _, _],
        [_, C0, C5, C6, C6, C5, C3, C0, _],
        [_, C0, C6, C6, C5, C4, C2, C0, _],
        [_, C0, C4, C4, C3, C2, C1, C0, _],
        # Narrow neck wrapped in 3/4 curved red collar (dy = 4..6)
        [_, _, R0, R4, R3, R2, R0, _, _],
        [_, C0, R0, R5, R3, R1, R0, C0, _],
        [_, C0, C5, R0, R3, R0, C2, C0, _],
        # Broad 3/4 top-lit shoulder & stout cream belly (dy = 7..13)
        [C0, C5, C6, C6, C5, C4, C3, C2, C0],
        [C0, C5, C6, C5, C5, C4, C3, C1, C0],
        [C0, C4, C5, C5, C4, C3, C2, C1, C0],
        [C0, C4, C5, C4, C4, C3, C2, C1, C0],
        [C0, C3, C4, C4, C3, C2, C2, C1, C0],
        [C0, C3, C4, C3, C3, C2, C1, C1, C0],
        [C0, C2, C3, C3, C2, C2, C1, C1, C0],
        # Stout tapered base standing directly on floor (dy = 14..16)
        [_, C0, C3, C3, C2, C2, C1, C0, _],
        [_, C0, C2, C2, C2, C1, C1, C0, _],
        [_, _, C0, C0, C0, C0, C0, _, _],
    ]

    for dy, row in enumerate(rows):
        for dx, col in enumerate(row):
            if col is not None:
                px[x0 + dx, y0 + dy] = col


def draw_wooden_ball(px, x0: int, y0: int) -> None:
    """Draw a 9x9 dark wooden skittles ball with polished top-left wood grain."""
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    spans = {
        0: (2, 6),
        1: (1, 7),
        2: (0, 8),
        3: (0, 8),
        4: (0, 8),
        5: (0, 8),
        6: (0, 8),
        7: (1, 7),
        8: (2, 6),
    }
    for dy in range(9):
        sx0, sx1 = spans[dy]
        for dx in range(sx0, sx1 + 1):
            is_outline = (
                dy in (0, 8)
                or dx in (sx0, sx1)
                or (dy - 1 >= 0 and (dx < spans[dy - 1][0] or dx > spans[dy - 1][1]))
                or (dy + 1 <= 8 and (dx < spans[dy + 1][0] or dx > spans[dy + 1][1]))
            )
            if is_outline:
                col = dw[0]
            else:
                d = math.hypot(dx - 2.4, dy - 2.3)
                if dx == 2 and dy == 2:
                    col = wd[5]
                elif d < 1.35:
                    col = wd[4]
                elif d < 2.35:
                    col = dw[5]
                elif d < 3.45:
                    col = dw[4]
                elif d < 4.55:
                    col = dw[3]
                elif d < 5.55:
                    col = dw[2]
                else:
                    col = dw[1]
            px[x0 + dx, y0 + dy] = col
    # Subtle turned dark-wood grain arc
    px[x0 + 4, y0 + 2] = dw[4]
    px[x0 + 5, y0 + 3] = dw[3]
    px[x0 + 5, y0 + 5] = dw[2]


def draw_skittles_set() -> Image.Image:
    """32x32 tight 3-2-1 triangle of stout cream skittles with red neck collars and dark wooden ball in front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadows under the tight triangle of pins & wooden ball
    # Back row contact shadow hints
    hline(px, 4, 27, 17, sh[0])
    px[3, 17] = sh[1]
    px[28, 17] = sh[1]
    # Middle row contact shadows
    hline(px, 8, 23, 23, sh[0])
    px[7, 23] = sh[1]
    px[24, 23] = sh[1]
    # Front apex pin contact shadow (y = 28..29)
    hline(px, 11, 19, 28, sh[0])
    hline(px, 12, 19, 29, sh[1])
    hline(px, 13, 18, 29, sh[0])
    # Dark wooden ball contact shadow (y = 29..30, x = 19..28)
    hline(px, 19, 28, 29, sh[0])
    px[29, 29] = sh[1]
    hline(px, 20, 28, 30, sh[1])
    hline(px, 21, 26, 30, sh[0])

    # 2. Back row of 3 stout skittles (y0 = 1, tight shoulder-to-shoulder row)
    draw_skittle(px, 3, 1, back_tier=2)
    draw_skittle(px, 11, 1, back_tier=2)
    draw_skittle(px, 19, 1, back_tier=2)

    # 3. Middle row of 2 stout skittles nestled tightly into gaps (y0 = 7)
    draw_skittle(px, 7, 7, back_tier=1)
    draw_skittle(px, 15, 7, back_tier=1)

    # 4. Front apex stout skittle standing directly on floor (y0 = 12)
    draw_skittle(px, 11, 12, back_tier=0)

    # 5. Dark wooden ball resting on the floor in front (x = 19..27, y = 21..29)
    draw_wooden_ball(px, 19, 21)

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
                        f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tavern-settle", (48, 32), draw_tavern_settle()),
        ("fa-nesting-stools", (32, 32), draw_nesting_stools()),
        ("fa-skittles-set", (32, 32), draw_skittles_set()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()