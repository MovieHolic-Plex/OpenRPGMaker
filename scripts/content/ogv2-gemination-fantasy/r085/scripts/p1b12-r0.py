import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def px_if_empty(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        if img.getpixel((x, y))[3] == 0:
            img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, col)


def hline_if_empty(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px_if_empty(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: pure black #000000 forbidden at ({x},{y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})")


def draw_bread_slice_end(img, x0, is_right=False):
    """Draws an oversized 3/4 bread-slice bookend panel with overhanging rounded top crust."""
    fw = PAL["floorwood"]
    cr = PAL["cream"]

    # x0 is the leftmost pixel of the 9px crust ear overhang (width 9: x0..x0+8)
    # Lower loaf body is 7px wide: x0+1..x0+7
    # 1) 3/4 Top plane of the rounded crust (y=6..8)
    hline(img, x0 + 2, x0 + 6, 6, fw[0])
    for x in range(x0 + 1, x0 + 8):
        if x == x0 + 1 or x == x0 + 7:
            px(img, x, 7, fw[0])
        else:
            shade = fw[5] if (not is_right and x <= x0 + 4) else (fw[4] if x <= x0 + 5 else fw[3])
            px(img, x, 7, shade)

    px(img, x0, 8, fw[0])
    px(img, x0 + 8, 8, fw[0])
    for x in range(x0 + 1, x0 + 8):
        shade = fw[4] if x <= x0 + 4 else fw[3]
        if is_right and x >= x0 + 5:
            shade = fw[2]
        px(img, x, 8, shade)

    # 2) Upper overhanging crust ears & arched upper crumb (y=9..13, width 9: x0..x0+8)
    for y in range(9, 14):
        for x in range(x0, x0 + 9):
            if x == x0:
                col = fw[0] if y in (9, 13) else (fw[1] if is_right else fw[2])
                if not is_right:
                    col = fw[0]  # outer silhouette outline
            elif x == x0 + 8:
                col = fw[0]
            elif y == 9:
                col = fw[3] if x <= x0 + 4 else fw[2]
            elif y == 13 and (x == x0 + 1 or x == x0 + 7):
                # Under-ear crust notch
                col = fw[1] if x == x0 + 7 else fw[2]
            elif y == 10 and (x == x0 + 1 or x == x0 + 7):
                col = fw[2] if x == x0 + 7 else fw[3]
            else:
                # Pale golden bread crumb inside the wide upper crown
                if is_right:
                    col = cr[5] if (x <= x0 + 4 and y <= 11) else cr[4]
                else:
                    col = cr[6] if (x <= x0 + 4 and y <= 11) else cr[5]
            px(img, x, y, col)
        # Keep outer crust edges outlined cleanly
        px(img, x0, y, fw[0])
        px(img, x0 + 8, y, fw[0])

    # 3) Lower vertical bread slice body (y=14..27, width 7: x0+1..x0+7)
    for y in range(14, 27):
        px(img, x0 + 1, y, fw[0])
        px(img, x0 + 7, y, fw[0])
        # Inner toasted crust transition along left/right edges
        for x in range(x0 + 2, x0 + 7):
            if x == x0 + 6 and is_right:
                col = cr[3]
            elif y >= 24:
                col = cr[3] if x >= x0 + 4 else cr[4]
            elif y <= 17 and x <= x0 + 4:
                col = cr[5] if is_right else cr[6]
            else:
                col = cr[4] if is_right else cr[5]
            px(img, x, y, col)

        # Warm golden inner crust bevel just inside the dark crust outline
        if y == 26:
            for x in range(x0 + 2, x0 + 7):
                px(img, x, y, fw[2] if x <= x0 + 4 else fw[1])

    # Bottom crust outline
    hline(img, x0 + 1, x0 + 7, 27, fw[0])

    # Subtle baked crumb air-pores so the slice texture reads at 1x
    pores = [(x0 + 3, 12), (x0 + 6, 11), (x0 + 5, 16), (x0 + 3, 19), (x0 + 5, 22), (x0 + 3, 24)]
    for px_x, px_y in pores:
        px(img, px_x, px_y, cr[2])


def draw_bread_slice_songbox():
    """fa-bread-slice-songbox: 32x32 deep oak songbook box with two oversized bread-slice ends and three burgundy book spines."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    mp = PAL["maple"]
    yl = PAL["yellow"]
    cr = PAL["cream"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Soft contact shadow beneath the box and bread-slice ends
    hline(img, 3, 28, 28, ink[0])
    px(img, 2, 28, pav[0])
    px(img, 29, 28, pav[0])
    hline(img, 5, 26, 29, pav[0])
    hline(img, 8, 23, 29, ink[0])

    # Deep oak songbook box back wall & interior cavity (x=9..22, y=6..15)
    hline(img, 9, 22, 6, dw[0])
    hline(img, 9, 22, 7, wd[3])
    rect(img, 9, 8, 22, 15, dw[0])
    vline(img, 9, 7, 15, dw[2])
    vline(img, 22, 7, 15, dw[1])

    # Three burgundy songbook spines rising between the rounded bread crusts (x=10..21)
    books = [
        # (x_start, top_y, gold_rows, is_bright)
        (10, 4, (9, 13), True),
        (14, 3, (8, 12), True),
        (18, 5, (10, 13), False),
    ]
    for bx, ty, golds, bright in books:
        # Back cover top edge
        px(img, bx, ty, mp[0])
        px(img, bx + 1, ty, mp[3] if bright else mp[2])
        px(img, bx + 2, ty, mp[2] if bright else mp[1])
        px(img, bx + 3, ty, mp[0])

        # 3/4 Top page block (2px deep visible top plane)
        for py in (ty + 1, ty + 2):
            px(img, bx, py, mp[1])
            px(img, bx + 1, py, cr[5] if bright else cr[4])
            px(img, bx + 2, py, cr[4] if bright else cr[3])
            px(img, bx + 3, py, mp[0])

        # Rounded front spine crown
        cy = ty + 3
        px(img, bx, cy, mp[1])
        px(img, bx + 1, cy, mp[4] if bright else mp[3])
        px(img, bx + 2, cy, mp[3] if bright else mp[2])
        px(img, bx + 3, cy, mp[0])

        # Vertical burgundy spine face down into the oak box well
        for sy in range(ty + 4, 15):
            if sy in golds:
                px(img, bx, sy, mp[1])
                px(img, bx + 1, sy, yl[4] if bright else yl[3])
                px(img, bx + 2, sy, yl[2])
                px(img, bx + 3, sy, mp[0])
            else:
                px(img, bx, sy, mp[1])
                px(img, bx + 1, sy, mp[4] if (bright and sy <= ty + 7) else mp[3])
                px(img, bx + 2, sy, mp[2] if bright else mp[1])
                px(img, bx + 3, sy, mp[0])

        # Small gold songbook emblem dot on tallest middle spine
        if bx == 14:
            px(img, bx + 1, 10, yl[3])

        # Deep pocket shadow where spines sink behind front oak rail
        hline(img, bx, bx + 3, 14, mp[1])
        px(img, bx + 3, 14, mp[0])

    # Front wall of the deep oak songbook box (x=9..22, y=15..27)
    hline(img, 9, 22, 15, dw[0])
    # 3/4 Top lip thickness of the front oak wall (y=16..17)
    for x in range(9, 23):
        if x in (9, 22):
            px(img, x, 16, dw[0])
            px(img, x, 17, dw[1])
        else:
            px(img, x, 16, wd[5] if x <= 16 else wd[4])
            px(img, x, 17, wd[4] if x <= 15 else wd[3])

    # Front face of the deep oak box with recessed carved oak panel (y=18..27)
    hline(img, 9, 22, 18, dw[2])
    for y in range(19, 27):
        px(img, 9, y, dw[1])
        px(img, 10, y, wd[3])
        px(img, 21, y, wd[2])
        px(img, 22, y, dw[0])
        for x in range(11, 21):
            if y == 19:
                col = dw[0]  # recessed panel top shadow
            elif y == 25:
                col = wd[4] if x <= 16 else wd[3]  # lower panel bevel catch-light
            elif y == 26:
                col = wd[2] if x <= 16 else wd[1]  # bottom oak rail
            elif x == 11:
                col = dw[1]  # left panel inset shadow
            elif x == 20:
                col = wd[3]  # right panel inset catch-light
            else:
                # Deep oak horizontal wood grain inside panel
                if (y == 21 and x in (13, 14, 15)) or (y == 23 and x in (16, 17, 18)):
                    col = wd[2]
                elif y <= 22 and x <= 16:
                    col = wd[3]
                else:
                    col = dw[4]
            px(img, x, y, col)

    hline(img, 9, 22, 27, dw[0])

    # Two oversized bread-slice ends flanking the deep oak box
    draw_bread_slice_end(img, 1, is_right=False)
    draw_bread_slice_end(img, 22, is_right=True)

    return img


def draw_cider_apple_foot_pump():
    """fa-cider-apple-foot-pump: 32x32 brass pump on broad red apple-shaped foot pedal with arched outlet over front wooden drip bowl."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rd = PAL["red"]
    mp = PAL["maple"]
    yl = PAL["yellow"]
    orng = PAL["orange"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    fl = PAL["foliage"]
    st = PAL["steel"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Broad red apple-shaped foot pedal top-plane spans by row (y=8..19)
    # Double-lobed apple crown at y=8..9 with distinct top cleft at x=17..18
    apple_rows = {
        8: [(8, 14), (21, 25)],
        9: [(6, 16), (19, 27)],
        10: [(4, 28)],
        11: [(3, 28)],
        12: [(3, 29)],
        13: [(3, 29)],
        14: [(3, 29)],
        15: [(3, 29)],
        16: [(4, 29)],
        17: [(5, 28)],
        18: [(7, 27)],
        19: [(9, 25)],
    }

    top_mask = set()
    for y, spans in apple_rows.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                top_mask.add((x, y))

    # 1) Contact shadow beneath the broad apple foot pedal
    for x, y in top_mask:
        for dy in (4,):
            col = ink[0] if 7 <= x <= 25 else pav[0]
            px(img, x, y + dy, col)

    # 2) Coiled steel pedal spring visible under the raised right side of the foot pedal
    for sy in range(19, 23):
        px(img, 24, sy, st[0])
        px(img, 25, sy, st[4] if sy % 2 == 0 else st[1])
        px(img, 26, sy, st[2] if sy % 2 == 0 else st[0])
        px(img, 27, sy, st[0])

    # 3) 3D Front/bottom vertical thickness of the broad red apple foot pedal (3px thick)
    side_mask = set()
    for dy in (1, 2, 3):
        for x, y in top_mask:
            if (x, y + dy) not in top_mask:
                side_mask.add((x, y + dy))

    for x, y in side_mask:
        is_bottom_edge = (x, y + 1) not in side_mask and (x, y + 1) not in top_mask
        is_outer_side = (x - 1, y) not in side_mask and (x - 1, y) not in top_mask or (
            (x + 1, y) not in side_mask and (x + 1, y) not in top_mask
        )
        if is_bottom_edge or is_outer_side:
            px(img, x, y, mp[0])
        else:
            px(img, x, y, rd[2] if x <= 11 else rd[1])

    # 4) Top plane of the broad red apple-shaped foot pedal
    for x, y in top_mask:
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        is_border = any(n not in top_mask for n in neighbors)
        if is_border:
            # Dark red material outline around the apple top silhouette
            col = rd[0] if y <= 14 else mp[0]
        else:
            # Top-left glossy apple lighting across broad flat pedal surface
            if y <= 10 and (7 <= x <= 14 or 20 <= x <= 24):
                col = rd[5] if x <= 12 else rd[4]
            elif y <= 13 and x <= 15:
                col = rd[4]
            elif x >= 25 or y >= 17:
                col = rd[2]
            else:
                col = rd[3]
        px(img, x, y, col)

    # Glossy apple highlight curve on left & right shoulders
    hline(img, 8, 12, 9, rd[5])
    hline(img, 21, 24, 9, rd[4])
    px(img, 6, 11, rd[5])
    px(img, 5, 12, rd[4])

    # Embossed anti-slip foot-pedal grip treads on the broad right stepping lobe
    for ty in (12, 14, 16):
        hline(img, 20, 26, ty, rd[1])
        hline(img, 20, 25, ty + 1, rd[4] if ty == 12 else rd[3])

    # Apple stem lug & tiny green leaf detail tucked into the top apple cleft (x=17..22)
    px(img, 17, 7, wd[0])
    px(img, 18, 7, wd[4])
    px(img, 17, 8, wd[0])
    px(img, 18, 8, wd[3])
    px(img, 17, 9, wd[2])
    px(img, 18, 9, wd[1])
    px(img, 18, 10, wd[0])
    # Small green leaf extending right from stem
    px(img, 19, 8, fl[1])
    px(img, 20, 7, fl[1])
    px(img, 21, 7, fl[0])
    px(img, 20, 8, fl[5])
    px(img, 21, 8, fl[4])
    px(img, 22, 8, fl[0])
    px(img, 19, 9, fl[0])
    px(img, 20, 9, fl[3])
    px(img, 21, 9, fl[1])

    # 5) Shallow wooden drip bowl at the front (x=7..22, y=20..29)
    bowl_spans = {
        20: (10, 19),
        21: (8, 21),
        22: (7, 22),
        23: (7, 22),
        24: (7, 22),
        25: (7, 22),
        26: (7, 22),
        27: (8, 21),
        28: (10, 19),
        29: (12, 17),
    }
    # Soft contact shadow beneath the front drip bowl
    hline(img, 10, 19, 30, ink[0])
    px(img, 9, 30, pav[0])
    px(img, 20, 30, pav[0])
    px(img, 10, 29, ink[0])
    px(img, 19, 29, ink[0])

    # Exterior curved front wall of the shallow wooden bowl (y=25..29)
    for y in range(25, 30):
        x1, x2 = bowl_spans[y]
        for x in range(x1, x2 + 1):
            if y == 29 or x == x1 or x == x2:
                col = wd[0]
            elif y == 28 and (x <= x1 + 1 or x >= x2 - 1):
                col = wd[0]
            elif y == 27 and (x == x1 + 1 or x == x2 - 1) and False:
                col = wd[0]
            else:
                if x <= 11:
                    col = cd[3] if y <= 26 else wd[4]
                elif x <= 15:
                    col = wd[4] if y <= 26 else wd[3]
                elif x <= 18:
                    col = wd[3] if y <= 26 else wd[2]
                else:
                    col = wd[1]
            px(img, x, y, col)

    # Open 3/4 elliptical top rim & concave interior of the shallow wooden drip bowl (y=20..25)
    top_bowl = {20: (10, 19), 21: (8, 21), 22: (7, 22), 23: (7, 22), 24: (8, 21), 25: (10, 19)}
    for y, (x1, x2) in top_bowl.items():
        for x in range(x1, x2 + 1):
            is_outer = (
                y == 20
                or (y == 21 and (x <= 9 or x >= 20))
                or (y in (22, 23) and (x == 7 or x == 22))
                or (y == 24 and (x == 8 or x == 21))
            )
            is_rim = (
                (y == 21 and 10 <= x <= 19)
                or (y in (22, 23) and (x == 8 or x == 21))
                or (y == 24 and (x in (9, 10) or x in (19, 20)))
                or (y == 25 and 10 <= x <= 19)
            )
            if is_outer:
                col = wd[0]
            elif is_rim:
                col = cd[5] if (x <= 14 and y <= 22) else (cd[4] if x <= 16 else cd[2])
            else:
                # Recessed interior wood floor + inner top-left cast shadow
                if y == 22 and x <= 15:
                    col = wd[1]
                elif y == 22:
                    col = wd[2]
                else:
                    col = wd[3] if x <= 14 else cd[2]
            px(img, x, y, col)

    # Clean front lip outline separating inner bowl hollow from outer wooden front wall
    hline(img, 10, 19, 25, cd[4])
    hline(img, 15, 19, 25, cd[3])
    # Shimmering amber cider puddle inside the shallow drip bowl directly under the spout
    hline(img, 12, 16, 23, orng[2])
    hline(img, 13, 16, 24, orng[3])
    px(img, 13, 23, yl[4])

    # 6) Brass pump standing on the broad left lobe of the red apple pedal
    # Bolted brass mounting flange (x=5..12, y=14..17)
    hline(img, 6, 11, 14, yl[0])
    hline(img, 5, 12, 15, yl[3])
    px(img, 5, 15, yl[0])
    px(img, 12, 15, yl[0])
    hline(img, 5, 12, 16, yl[2])
    px(img, 5, 16, yl[0])
    px(img, 12, 16, yl[0])
    px(img, 7, 15, yl[5])
    px(img, 6, 16, yl[4])  # left brass bolt glint
    px(img, 11, 16, yl[1])  # right brass bolt
    hline(img, 6, 11, 17, yl[0])

    # Vertical cylindrical brass pump barrel (x=6..11, y=5..14)
    for y in range(5, 15):
        px(img, 6, y, yl[0])
        px(img, 7, y, yl[3])
        px(img, 8, y, yl[5] if y <= 10 else yl[4])
        px(img, 9, y, yl[3])
        px(img, 10, y, yl[1])
        px(img, 11, y, yl[0])

    # Raised machined brass collars on the pump cylinder (y=6 and y=11)
    for cy in (6, 11):
        px(img, 5, cy, yl[0])
        px(img, 6, cy, yl[3])
        px(img, 7, cy, yl[5])
        px(img, 8, cy, yl[5])
        px(img, 9, cy, yl[4])
        px(img, 10, cy, yl[2])
        px(img, 11, cy, yl[1])
        px(img, 12, cy, yl[0])

    # Domed brass top cap (x=6..11, y=4..5)
    hline(img, 7, 10, 4, yl[0])
    px(img, 7, 5, yl[4])
    px(img, 8, 5, yl[5])
    px(img, 9, 5, yl[3])
    px(img, 10, 5, yl[2])

    # 7) Arched brass outlet rising from pump crown (x=8..10, y=2..4), arching across (y=1..3),
    # and curving forward/down (x=13..15, y=3..17) directly over the front wooden drip bowl
    # Ascending neck
    px(img, 7, 3, yl[0])
    px(img, 8, 3, yl[4])
    px(img, 9, 3, yl[3])
    px(img, 10, 3, yl[0])
    px(img, 8, 4, yl[4])
    px(img, 9, 4, yl[3])

    # High gooseneck arch peak (y=1..3, x=8..15)
    hline(img, 9, 13, 1, yl[0])
    px(img, 8, 2, yl[0])
    px(img, 9, 2, yl[5])
    px(img, 10, 2, yl[5])
    px(img, 11, 2, yl[4])
    px(img, 12, 2, yl[4])
    px(img, 13, 2, yl[3])
    px(img, 14, 2, yl[0])

    px(img, 10, 3, yl[2])
    px(img, 11, 3, yl[0])
    px(img, 12, 3, yl[0])
    px(img, 13, 3, yl[4])
    px(img, 14, 3, yl[3])
    px(img, 15, 3, yl[0])

    # Descending outlet pipe (x=13..15, y=4..16)
    for y in range(4, 17):
        px(img, 13, y, yl[0])
        px(img, 14, y, yl[5] if y <= 9 else yl[4])
        px(img, 15, y, yl[0] if y >= 11 else yl[1])
        if y < 11:
            px(img, 15, y, yl[2])
            px(img, 16, y, yl[0])
        else:
            px(img, 15, y, yl[2])
            px(img, 16, y, yl[0])

    # Flared brass nozzle tip suspended cleanly over the drip bowl (y=17..18)
    px(img, 12, 17, yl[0])
    px(img, 13, 17, yl[4])
    px(img, 14, 17, yl[5])
    px(img, 15, 17, yl[3])
    px(img, 16, 17, yl[0])
    hline(img, 13, 15, 18, yl[0])
    px(img, 14, 18, yl[3])

    return img


def draw_loaf_end(img, x1, x2, is_right=False):
    """Draws the plump rounded 3/4 end of a crusty brown loaf protruding from the mitt cuff."""
    fw = PAL["floorwood"]
    dw = PAL["darkwood"]
    cd = PAL["cedar"]

    # Loaf occupies x1..x2 (width 9), y=16..28
    loaf_rows = {
        16: (x1 + 1, x2 - 1),
        17: (x1, x2),
        18: (x1, x2),
        19: (x1, x2),
        20: (x1, x2),
        21: (x1, x2),
        22: (x1, x2),
        23: (x1, x2),
        24: (x1, x2),
        25: (x1, x2),
        26: (x1, x2),
        27: (x1 + 1, x2 - 1),
        28: (x1 + 2, x2 - 2),
    }

    mask = set()
    for y, (lx, rx) in loaf_rows.items():
        for x in range(lx, rx + 1):
            mask.add((x, y))

    cx = (x1 + x2) / 2.0
    for x, y in mask:
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        is_border = any(n not in mask for n in neighbors)
        if is_border:
            col = dw[0] if (y >= 26 or x == x2) else fw[0]
        else:
            # 3/4 Top crust plane (y=17..21) transitioning into plump rounded front end (y=22..27)
            if y <= 17:
                col = fw[1]  # tucked under cuff overhang shadow
            elif y <= 21:
                if x <= cx:
                    col = fw[4] if not is_right else fw[3]
                else:
                    col = fw[3] if not is_right else fw[2]
            else:
                # Plump rounded front end of the brown loaf
                dx = x - (cx - 1.0)
                dy = y - 22.5
                dist = math.hypot(dx, dy)
                if dist < 2.1 and not is_right:
                    col = fw[4]
                elif dist < 2.4:
                    col = fw[3]
                elif x >= x2 - 1 or y >= 26:
                    col = fw[1]
                else:
                    col = fw[2]
        px(img, x, y, col)

    # Diagonal golden baker's score slash across the rounded upper crust
    sx = x1 + 2
    px(img, sx, 20, cd[5])
    px(img, sx + 1, 19, cd[6])
    px(img, sx + 2, 19, cd[5])
    px(img, sx + 3, 18, cd[4])
    px(img, sx + 1, 20, fw[4])


def draw_bakers_mitten_bread_bin():
    """fa-bakers-mitten-bread-bin: 32x32 giant woven oven mitt lying thumb-out, stiff checked cuff held open by two brown loaves."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    sw = PAL["straw"]
    cr = PAL["cream"]
    bl = PAL["blue"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    dw = PAL["darkwood"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1) Giant woven oven mitt dome (back/top) + thumb lying out to the left
    # Distinct V-crotch notch at x=7..8, y=8..9 makes the thumb-out oven mitt silhouette unmistakable
    mitt_rows = {
        2: [(14, 22)],
        3: [(12, 24)],
        4: [(11, 25)],
        5: [(10, 26)],
        6: [(9, 27)],
        7: [(9, 27)],
        8: [(3, 6), (9, 27)],
        9: [(2, 7), (9, 27)],
        10: [(1, 27)],
        11: [(1, 27)],
        12: [(1, 27)],
        13: [(1, 27)],
        14: [(1, 27)],
        15: [(1, 10)],
        16: [(1, 9)],
        17: [(2, 9)],
        18: [(3, 8)],
    }

    mitt_mask = set()
    for y, spans in mitt_rows.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                mitt_mask.add((x, y))

    # Contact shadow under the floor-lying thumb
    hline(img, 3, 8, 19, ink[0])
    px(img, 2, 18, pav[0])
    px(img, 2, 19, pav[0])

    # Render woven basketweave texture across 3/4 mitt dome and thumb
    for x, y in mitt_mask:
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        is_border = any(n not in mitt_mask for n in neighbors)
        weave = (x + y) % 2  # alternating warp & weft woven threads

        if is_border:
            col = sw[0]
        elif x <= 9 and y >= 15:
            # Front vertical thickness face of the floor-lying thumb
            base = 2 if (x <= 5 and y == 15) else 1
            col = sw[base + weave] if base + weave <= 2 else sw[2]
        elif x <= 8:
            # 3/4 Top plane of the protruding thumb
            base = 4 if (y <= 12 and x <= 6) else 3
            col = sw[base + weave] if base + weave <= 5 else cr[5]
        else:
            # Plump main woven oven mitt hand dome
            if y <= 7 and 11 <= x <= 19:
                col = cr[5] if weave == 0 and y <= 5 and x <= 16 else sw[4 + weave]
            elif x >= 24 or y >= 13:
                col = sw[1 + weave]
            elif x >= 21:
                col = sw[2 + weave]
            else:
                col = sw[3 + weave]
        px(img, x, y, col)

    # Thumb-to-palm stitched crease continuing down from the V-crotch
    px(img, 8, 10, sw[0])
    px(img, 9, 11, sw[1])
    px(img, 9, 12, sw[2])
    # Subtle quilted seam curve across the woven mitt back
    for qx in range(11, 25):
        qy = 7 if 14 <= qx <= 21 else 8
        px(img, qx, qy, sw[2] if qx <= 19 else sw[1])

    # 2) Hollow interior & floor-resting bottom rim of the stiff checked cuff (x=8..29, y=14..28)
    rect(img, 9, 14, 28, 26, dw[0])
    for x in range(9, 29):
        chk = ((x // 2) + (27 // 2)) % 2
        px(img, x, 27, cw[2] if chk == 0 else bl[1])
        px(img, x, 28, bl[0])

    # 3) Rounded ends of two crusty brown loaves side-by-side holding the cuff wide open
    draw_loaf_end(img, 10, 18, is_right=False)
    draw_loaf_end(img, 19, 27, is_right=True)

    # 4) Stiff checked cuff (2x2 gingham check) arching taut over & around the two brown loaves
    cuff_pixels = set()
    # Upper overarching stiff cuff hood (x=8..29)
    for x in range(8, 30):
        # Back seam curve joining the woven mitt
        if 14 <= x <= 23:
            y_top = 11
        elif 11 <= x <= 26:
            y_top = 12
        else:
            y_top = 13

        # Front taut arch held open by the two rounded loaves
        if 12 <= x <= 17 or 20 <= x <= 25:
            y_bot = 16
        elif x in (18, 19):
            y_bot = 17  # slight dip into the valley between the two rounded loaf tops
        else:
            y_bot = 17

        for y in range(y_top, y_bot + 1):
            cuff_pixels.add((x, y))

    # Stiff vertical checked cuff side cheeks holding the open mouth on left (x=8..10) & right (x=27..29)
    for y in range(14, 27):
        for x in (8, 9, 10):
            if x < 10 or y <= 18 or y >= 26:
                cuff_pixels.add((x, y))
        for x in (27, 28, 29):
            if x > 27 or y <= 18 or y >= 26:
                cuff_pixels.add((x, y))

    for x, y in cuff_pixels:
        # Determine cuff outlines (back seam, open front arch lip, outer side edges)
        is_top_seam = (x, y - 1) not in cuff_pixels
        is_bot_lip = (x, y + 1) not in cuff_pixels
        is_left_edge = (x - 1, y) not in cuff_pixels
        is_right_edge = (x + 1, y) not in cuff_pixels

        if is_top_seam or is_bot_lip or (x == 8 and is_left_edge) or (x == 29 and is_right_edge):
            col = bl[0]
        elif (x == 10 and is_right_edge and 17 <= y <= 26) or (x == 27 and is_left_edge and 17 <= y <= 26):
            col = bl[0]
        else:
            # Crisp 2x2 gingham check shaded in 3/4 volume (top-left bright, right wall shaded)
            chk = ((x // 2) + (y // 2)) % 2
            if y <= 16 and x <= 19:
                col = wh[6] if chk == 0 else bl[3]
            elif y <= 16:
                col = wh[5] if chk == 0 else bl[2]
            elif x <= 10:
                col = wh[4] if chk == 0 else bl[2]
            else:
                col = cw[2] if chk == 0 else bl[1]
        px(img, x, y, col)

    # Bottom corner outlines of stiff cuff walls
    hline(img, 8, 10, 27, bl[0])
    hline(img, 27, 29, 27, bl[0])

    # 5) Floor contact shadow under cuff walls and the two protruding brown loaves
    hline_if_empty(img, 8, 29, 28, ink[0])
    hline_if_empty(img, 9, 28, 29, ink[0])
    px_if_empty(img, 7, 28, pav[0])
    px_if_empty(img, 30, 28, pav[0])
    px_if_empty(img, 8, 29, pav[0])
    px_if_empty(img, 29, 29, pav[0])
    hline_if_empty(img, 11, 17, 29, ink[0])
    hline_if_empty(img, 20, 26, 29, ink[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-bread-slice-songbox": draw_bread_slice_songbox(),
        "fa-cider-apple-foot-pump": draw_cider_apple_foot_pump(),
        "fa-bakers-mitten-bread-bin": draw_bakers_mitten_bread_bin(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()