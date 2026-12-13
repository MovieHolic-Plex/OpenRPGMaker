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
CLEAR = (0, 0, 0, 0)


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)


def draw_loaf(img: Image.Image, x1: int, y1: int, x2: int, y2: int, slash_xs: list[int]) -> None:
    org = PAL["orange"]
    yel = PAL["yellow"]
    crm = PAL["cream"]
    cx = (x1 + x2) / 2.0
    rx = (x2 - x1) / 2.0
    cy = (y1 + y2) / 2.0
    ry = (y2 - y1) / 2.0

    inside = set()
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / (ry + 0.35)
            # Capsule-like rounded long loaf silhouette
            nx = max(0.0, abs(dx) - 0.58) / 0.42
            if nx * nx + dy * dy <= 1.05:
                inside.add((x, y))

    for x, y in inside:
        is_border = any((x + ox, y + oy) not in inside for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            px(img, x, y, org[0])
        else:
            rel_y = (y - y1) / max(1.0, (y2 - y1))
            rel_x = (x - x1) / max(1.0, (x2 - x1))
            light = (1.0 - rel_y) * 0.72 + (1.0 - rel_x) * 0.28
            if light > 0.74:
                col = org[4]
            elif light > 0.50:
                col = org[3]
            elif light > 0.28:
                col = org[2]
            else:
                col = org[1]
            px(img, x, y, col)

    # Glossy top-left baked highlight and floury diagonal score slashes
    for x in range(x1 + 3, x2 - 6):
        if (x, y1 + 1) in inside and (x, y1) in inside and x % 4 != 0:
            px(img, x, y1 + 1, yel[4] if x < cx else org[4])

    for sx in slash_xs:
        for step in range(3):
            lx = sx + step
            ly = y1 + 1 + (step // 1)
            if ly < y2 and (lx, ly) in inside:
                px(img, lx, ly, crm[4] if step == 1 else org[5])
            if ly + 1 < y2 and (lx + 1, ly) in inside and step < 2:
                px(img, lx + 1, ly, org[1])


def build_pretzel_rolling_cart() -> Image.Image:
    img = Image.new("RGBA", (48, 32), CLEAR)
    draw = ImageDraw.Draw(img)

    wd = PAL["wood"]
    cd = PAL["cedar"]
    fw = PAL["floorwood"]
    dw = PAL["darkwood"]
    st = PAL["steel"]
    cr = PAL["cream"]
    asp = PAL["asphalt"]

    # 1. Ground contact shadow (opaque dark ramp shades only)
    draw.ellipse([9, 26, 43, 29], fill=asp[1])
    draw.ellipse([11, 27, 41, 29], fill=asp[0])
    draw.ellipse([16, 27, 35, 30], fill=asp[1])
    draw.ellipse([18, 28, 33, 30], fill=asp[0])

    # 2. Stubby rear/side wooden resting legs
    for lx in (10, 38):
        rect(img, lx, 17, lx + 3, 27, wd[0])
        vline(img, lx + 1, 18, 25, wd[4] if lx == 10 else wd[3])
        vline(img, lx + 2, 18, 25, wd[2] if lx == 10 else wd[1])
        hline(img, lx + 1, lx + 2, 26, st[2])

    # 3. Left twin push-handles in 3/4 view
    # Upper/back handle
    rect(img, 3, 7, 8, 9, wd[0])
    hline(img, 4, 8, 8, wd[4])
    px(img, 3, 8, cd[4])
    # Cross grip bar
    rect(img, 2, 8, 4, 13, wd[0])
    vline(img, 3, 9, 12, cd[4])
    # Lower/front handle
    rect(img, 1, 11, 8, 14, wd[0])
    hline(img, 2, 8, 12, cd[5])
    hline(img, 2, 8, 13, wd[3])
    px(img, 2, 12, cd[6])

    # 4. Stubby wooden cart tray (3/4 top bed + front sideboard)
    # Top tray bed plane (y=5..12)
    rect(img, 8, 5, 43, 12, wd[0])
    rect(img, 9, 6, 42, 11, cd[3])
    hline(img, 9, 42, 6, cd[5])
    vline(img, 9, 6, 11, cd[5])
    vline(img, 42, 6, 11, cd[2])

    # Baker's linen cloth lining the tray bed
    rect(img, 10, 6, 41, 12, cr[3])
    hline(img, 10, 39, 7, cr[5])
    hline(img, 10, 41, 11, cr[4])

    # Front wooden sideboard of the stubby cart (y=12..16)
    rect(img, 7, 11, 44, 17, wd[0])
    for y in range(12, 17):
        for x in range(8, 44):
            if y == 12:
                col = cd[5] if x < 28 else cd[4]
            elif y == 14:
                col = wd[2]  # horizontal plank seam
            else:
                if x < 16:
                    col = cd[4]
                elif x < 34:
                    col = cd[3]
                else:
                    col = cd[2]
            px(img, x, y, col)

    # Draped baker's cloth corners hanging over left and right of front board
    for ox, shade_bias in ((10, 0), (36, -1)):
        for dy, span in enumerate((5, 4, 2)):
            y = 11 + dy
            for dx in range(span):
                x = ox + dx
                if dy == 0:
                    c = cr[5 + shade_bias]
                elif dx == 0:
                    c = cr[4 + shade_bias]
                else:
                    c = cr[3 + shade_bias]
                px(img, x, y, c)
        hline(img, ox, ox + 1, 14, cr[0])
        px(img, ox + 2, 13, cr[0])
        px(img, ox + 4, 12, cr[0])

    # Steel corner brackets on front cart corners
    for bx in (8, 41):
        rect(img, bx, 12, bx + 2, 16, st[0])
        vline(img, bx + 1, 12, 15, st[4] if bx == 8 else st[3])
        px(img, bx + 1, 13, st[6] if bx == 8 else st[5])
        px(img, bx + 1, 15, st[2])

    # 5. Two long baked loaves carried side-by-side in 3/4 depth
    draw_loaf(img, 11, 2, 41, 7, [16, 22, 28, 34])
    draw_loaf(img, 10, 6, 42, 12, [15, 21, 27, 33])

    # 6. Iron axle mounting brackets holding the broad wheel under the cart
    for ax in (14, 35):
        rect(img, ax, 15, ax + 2, 19, st[0])
        vline(img, ax + 1, 16, 18, st[4] if ax == 14 else st[2])

    # 7. Broad wooden wheel carved with the three openings of a pretzel
    # 3/4 thick barrel tread (shifted top-left from front wheel disk)
    back_cx, back_cy = 24.3, 20.1
    front_cx, front_cy = 26.0, 21.0
    rx, ry = 9.2, 8.1

    tread_pts = set()
    front_pts = set()
    for y in range(11, 30):
        for x in range(13, 37):
            bd = ((x - back_cx) / rx) ** 2 + ((y - back_cy) / ry) ** 2
            fd = ((x - front_cx) / rx) ** 2 + ((y - front_cy) / ry) ** 2
            if fd <= 1.0:
                front_pts.add((x, y))
            elif bd <= 1.0:
                tread_pts.add((x, y))

    all_wheel = tread_pts | front_pts

    # Render broad wooden barrel tread
    for x, y in tread_pts:
        is_outer = any((x + ox, y + oy) not in all_wheel for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            px(img, x, y, wd[0])
        else:
            ang = (x - back_cx) + (y - back_cy)
            if (x + y) % 4 == 0:
                px(img, x, y, wd[2])
            elif ang < -4:
                px(img, x, y, wd[6])
            elif ang < 1:
                px(img, x, y, wd[5])
            else:
                px(img, x, y, wd[3])

    # Three pretzel openings inside the front face (symmetric around x=26)
    hole_ul = {
        (21, 18), (22, 18), (23, 18),
        (21, 19), (22, 19), (23, 19),
        (21, 20), (22, 20),
    }
    hole_ur = {(52 - x, y) for (x, y) in hole_ul}
    hole_bot = {
        (24, 24), (25, 24), (26, 24), (27, 24), (28, 24),
        (24, 25), (25, 25), (26, 25), (27, 25), (28, 25),
    }
    pretzel_holes = hole_ul | hole_ur | hole_bot

    # Render front carved wooden pretzel wheel face
    for x, y in front_pts:
        if (x, y) in pretzel_holes:
            continue
        is_outer = any((x + ox, y + oy) not in front_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        near_hole = any((x + ox, y + oy) in pretzel_holes for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            # Dark outline on outer right/bottom; rich dark wood crease against 3/4 tread on top-left
            touches_tread = any((x + ox, y + oy) in tread_pts for ox, oy in ((-1, 0), (0, -1)))
            px(img, x, y, wd[1] if touches_tread else wd[0])
        elif near_hole:
            px(img, x, y, wd[0])
        else:
            fd = math.sqrt(((x - front_cx) / rx) ** 2 + ((y - front_cy) / ry) ** 2)
            light = (front_cx - x) * 0.08 + (front_cy - y) * 0.11
            if fd > 0.76:
                # Outer wheel rim ring with pretzel-brown sheen
                if light > 0.45:
                    col = fw[5]
                elif light > 0.0:
                    col = fw[4]
                elif light > -0.45:
                    col = fw[3]
                else:
                    col = fw[2]
            else:
                # Inner carved pretzel knot & twisted dough-arms
                if light > 0.30:
                    col = fw[5]
                elif light > -0.15:
                    col = fw[4]
                else:
                    col = fw[3]
            px(img, x, y, col)

    # Carved pretzel twist overlap grooves on the wooden knot & rim
    for gx, gy in ((25, 16), (27, 16), (24, 21), (28, 22), (21, 23), (31, 23)):
        if (gx, gy) in front_pts and (gx, gy) not in pretzel_holes:
            px(img, gx, gy, fw[1])
    for hx, hy in ((25, 17), (26, 17), (23, 22), (29, 21), (26, 15)):
        if (hx, hy) in front_pts and (hx, hy) not in pretzel_holes:
            px(img, hx, hy, fw[5])

    # Cut-through 3 pretzel openings: 1px 3D inner wheel wall bevel on top/left, transparent center
    for hx, hy in pretzel_holes:
        top_or_left_wall = ((hx - 1, hy) not in pretzel_holes) and ((hx, hy - 1) not in pretzel_holes)
        if top_or_left_wall or (hy in (18, 24) and (hx, hy - 1) not in pretzel_holes):
            px(img, hx, hy, dw[2])
        else:
            px(img, hx, hy, CLEAR)

    # Central iron axle hub pin right at the pretzel knot crossover
    px(img, 25, 21, st[5])
    px(img, 26, 21, st[3])
    px(img, 25, 22, st[2])
    px(img, 26, 22, st[0])

    return img


def build_pear_half_scoop_bin() -> Image.Image:
    img = Image.new("RGBA", (32, 32), CLEAR)
    draw = ImageDraw.Draw(img)
    rng = random.Random(42)

    fol = PAL["foliage"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    st = PAL["steel"]
    asp = PAL["asphalt"]

    # 1. Ground contact shadow
    draw.ellipse([7, 27, 24, 30], fill=asp[1])
    draw.ellipse([9, 28, 22, 30], fill=asp[0])

    # 2. Small wooden support chock feet cradling the tilted pear bin
    for fx in (8, 20):
        rect(img, fx, 25, fx + 3, 28, wd[0])
        px(img, fx + 1, 26, wd[4] if fx == 8 else wd[3])
        px(img, fx + 2, 26, wd[2] if fx == 8 else wd[1])
        hline(img, fx + 1, fx + 2, 27, wd[1])

    # 3. Lengthwise pear-half rim profile (tilted toward viewer in 3/4 view)
    # Maps y -> half-width (symmetric around x=15.5, so span is [16-hw .. 15+hw])
    rim_hw = {
        5: 3,
        6: 4,
        7: 4,
        8: 5,
        9: 5,
        10: 6,
        11: 7,
        12: 9,
        13: 10,
        14: 11,
        15: 12,
        16: 12,
        17: 12,
        18: 11,
        19: 10,
        20: 9,
        21: 7,
        22: 4,
    }

    # Lower 3/4 front/side exterior wooden hull dropping down from the belly
    hull_hw = {
        16: 12,
        17: 12,
        18: 12,
        19: 12,
        20: 11,
        21: 11,
        22: 10,
        23: 10,
        24: 9,
        25: 8,
        26: 6,
        27: 4,
    }

    hull_pts = set()
    for y, hw in hull_hw.items():
        for x in range(16 - hw, 16 + hw):
            hull_pts.add((x, y))

    rim_pts = set()
    for y, hw in rim_hw.items():
        for x in range(16 - hw, 16 + hw):
            rim_pts.add((x, y))

    body_pts = hull_pts | rim_pts

    # 4. Draw curved green wooden stave hull (front/side exterior below rim)
    stave_seams = {7, 11, 15, 19, 23}
    for x, y in hull_pts:
        if (x, y) in rim_pts:
            continue
        is_outer = any((x + ox, y + oy) not in body_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            px(img, x, y, fol[0])
        else:
            # Curved metal/wood hoop strap wrapping around lower hull
            hoop_y = 24 + (1 if 12 <= x <= 19 else (0 if 8 <= x <= 23 else -1))
            if y == hoop_y:
                if x in (10, 21):
                    px(img, x, y, st[4] if x == 10 else st[3])
                else:
                    px(img, x, y, wd[3] if x < 14 else (wd[2] if x < 20 else wd[1]))
            elif x in stave_seams:
                px(img, x, y, fol[1] if x < 18 else fol[0])
            else:
                if x < 9:
                    col = fol[4]
                elif x < 15:
                    col = fol[3]
                elif x < 21:
                    col = fol[2]
                else:
                    col = fol[1]
                # Bright plank catchlight right next to stave seam on lit left side
                if (x - 1) in stave_seams and x < 17:
                    col = fol[4] if x < 13 else fol[3]
                px(img, x, y, col)

    # 5. Draw tilted pear-half top rim and scooped interior cavity
    inner_pts = set()
    for y in range(7, 21):
        hw = rim_hw[y] - 2
        if hw >= 2:
            for x in range(16 - hw, 16 + hw):
                inner_pts.add((x, y))

    for x, y in rim_pts:
        if (x, y) in inner_pts:
            continue
        is_outer = any((x + ox, y + oy) not in body_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        is_front_lip = any((x + ox, y + oy) in (hull_pts - rim_pts) for ox, oy in ((0, 1), (-1, 0), (1, 0)))
        touches_inner = any((x + ox, y + oy) in inner_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            px(img, x, y, fol[0])
        elif touches_inner and y < 19:
            px(img, x, y, fol[1] if x < 16 else fol[2])
        elif is_front_lip and y >= 18:
            px(img, x, y, fol[2] if x > 17 else fol[3])
        else:
            light = (16.0 - x) * 0.6 + (14.0 - y) * 0.5
            if light > 5.0:
                col = fol[6]
            elif light > 1.5:
                col = fol[5]
            elif light > -3.0:
                col = fol[4]
            else:
                col = fol[3]
            px(img, x, y, col)

    # Scooped wooden hollow visible in upper narrow pear neck (inverted concave shading)
    for x, y in inner_pts:
        if x < 14:
            col = wd[2]
        elif x < 16:
            col = cd[2]
        elif x < 19:
            col = cd[3]
        else:
            col = cd[4]
        if y == 7:
            col = wd[1]
        px(img, x, y, col)

    # 6. Mound of golden grain filling the wide scooped pear belly (y=11..20)
    grain_pts = set()
    for x, y in inner_pts:
        top_arch = 11 + int(abs(x - 15.5) * 0.28)
        if y >= top_arch:
            grain_pts.add((x, y))

    for x, y in sorted(grain_pts):
        # Convex mound lit from top-left + grain kernel texture
        dx = (x - 13.5) / 9.0
        dy = (y - 14.0) / 6.0
        dist = math.sqrt(dx * dx + dy * dy)
        near_rim = any((x + ox, y + oy) not in inner_pts for ox, oy in ((-1, 0), (1, 0), (0, 1)))
        k = (x * 3 + y * 5 + rng.randint(0, 1)) % 5

        if near_rim and (x > 16 or y >= 19):
            col = yel[1] if x > 19 else yel[2]
        elif dist < 0.42:
            col = yel[5] if (x + y) % 3 == 0 else yel[4]
        elif dist < 0.78:
            if k == 0:
                col = yel[4]
            elif k == 1:
                col = org[4]
            else:
                col = yel[3]
        elif dist < 1.12:
            col = org[3] if k == 0 else yel[2]
        else:
            col = yel[1]
        px(img, x, y, col)

    # Crisp dark crease along upper grain edge against wooden neck scoop
    for x, y in grain_pts:
        if (x, y - 1) in inner_pts and (x, y - 1) not in grain_pts:
            px(img, x, y - 1, wd[1])

    # 7. Curved wooden pear stem at the top (y=1..6, curving gracefully right)
    stem_outline = [
        (14, 5), (15, 4), (15, 3), (16, 2), (17, 1), (18, 1), (19, 1), (20, 1), (21, 1),
        (22, 2), (22, 3), (21, 4), (20, 4), (19, 3), (18, 4), (17, 5), (17, 6), (14, 6),
    ]
    for sx, sy in stem_outline:
        px(img, sx, sy, wd[0])

    # Stem interior wood shading and bright cut twig tip
    for sx, sy in ((15, 5), (16, 4), (16, 3), (17, 2), (18, 2), (19, 2), (20, 2)):
        px(img, sx, sy, cd[4] if sy <= 3 else wd[5])
    for sx, sy in ((15, 6), (16, 5), (17, 4), (17, 3), (18, 3)):
        px(img, sx, sy, wd[3])
    px(img, 16, 6, wd[2])
    # Cut stem end face
    px(img, 21, 2, cd[5])
    px(img, 21, 3, cd[3])
    px(img, 20, 3, wd[2])

    return img


def build_layered_felt_crowns() -> Image.Image:
    img = Image.new("RGBA", (32, 32), CLEAR)
    draw = ImageDraw.Draw(img)

    yel = PAL["yellow"]
    org = PAL["orange"]
    blu = PAL["blue"]
    red = PAL["red"]
    crm = PAL["cream"]
    kin = PAL["kinari"]
    asp = PAL["asphalt"]

    # 1. Soft ground contact shadow under the low round pad
    draw.ellipse([3, 27, 28, 30], fill=asp[1])
    draw.ellipse([6, 28, 25, 30], fill=asp[0])

    # 2. Low round pad / market cushion (3/4 ellipse: x=2..29, y=18..28)
    pad_cx, pad_top_cy = 15.5, 21.5
    pad_rx, pad_ry = 13.6, 3.8
    pad_thick = 3

    pad_top = set()
    pad_side = set()
    for y in range(17, 29):
        for x in range(2, 30):
            d_top = ((x - pad_cx) / pad_rx) ** 2 + ((y - pad_top_cy) / pad_ry) ** 2
            d_bot = ((x - pad_cx) / pad_rx) ** 2 + ((y - (pad_top_cy + pad_thick)) / pad_ry) ** 2
            if d_top <= 1.0:
                pad_top.add((x, y))
            elif y > pad_top_cy and d_bot <= 1.0 and abs(x - pad_cx) <= pad_rx:
                # Connect vertical side walls between top and bottom ellipses
                max_y_top = pad_top_cy + pad_ry * math.sqrt(max(0.0, 1.0 - ((x - pad_cx) / pad_rx) ** 2))
                if y >= max_y_top - 0.5:
                    pad_side.add((x, y))

    all_pad = pad_top | pad_side
    for x, y in all_pad:
        is_outer = any((x + ox, y + oy) not in all_pad for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            px(img, x, y, crm[0])
        elif (x, y) in pad_top:
            is_front_crease = (x, y + 1) in pad_side
            if is_front_crease:
                px(img, x, y, crm[5] if x < 17 else crm[3])
            else:
                px(img, x, y, kin[5] if x < 12 else (crm[4] if x < 21 else crm[3]))
        else:
            # Plump pleated front edge of the low round pad
            if x in (7, 13, 19, 24):
                px(img, x, y, crm[1])
            elif x < 11:
                px(img, x, y, crm[4])
            elif x < 20:
                px(img, x, y, crm[3])
            else:
                px(img, x, y, crm[2])

    # Cast shadow of the nested crowns resting on the pad top
    for x in range(4, 28):
        cy_curve = int(round(3.0 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 12.2) ** 2))))
        sy = 20 + cy_curve
        if (x, sy + 1) in pad_top:
            px(img, x, sy + 1, crm[1])

    # 3. Open 3/4 cylindrical back wall of the top hollow crown (visible behind the 5 front points)
    # Spans x=6..25, back rim arch y=6..8 so all 5 front broad points (peaks y=3..5) rise cleanly above it
    for x in range(6, 26):
        arch_top = 6 + int(round(1.8 * (((x - 15.5) / 10.0) ** 2)))
        for y in range(arch_top, 13):
            if y == arch_top or x in (6, 25):
                px(img, x, y, yel[0])
            else:
                # Concave interior felt shading: left inner wall shaded, right inner wall catches top-left light
                if x < 13:
                    col = org[1]
                elif x < 18:
                    col = yel[1]
                else:
                    col = yel[2]
                # Subtle nested blue inner rim glimpse deep inside cavity
                if y >= arch_top + 3:
                    col = blu[1] if x < 16 else blu[2]
                px(img, x, y, col)

    # 4. Three nested soft felt crowns down the 3/4 cylindrical front (x=4..27)
    # Five broad points across 24px width:
    # P1: 4..7, V1: 8, P2: 9..12, V2: 13, P3: 14..17, V3: 18, P4: 19..22, V4: 23, P5: 24..27
    top_y_profile = {
        4: 6, 5: 5, 6: 5, 7: 6,
        8: 9,
        9: 5, 10: 3, 11: 3, 12: 5,
        13: 10,
        14: 5, 15: 4, 16: 4, 17: 5,
        18: 10,
        19: 5, 20: 3, 21: 3, 22: 5,
        23: 9,
        24: 6, 25: 5, 26: 5, 27: 6,
    }
    point_centers = (5.5, 10.5, 15.5, 20.5, 25.5)

    for x in range(4, 28):
        curve = int(round(3.0 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 12.2) ** 2))))
        # Subtle nested point scallop wave so middle blue and lower red crowns read as nested crowns
        nearest_pt = min(abs(x - pc) for pc in point_centers)
        scallop = -1 if nearest_pt <= 1.0 else 0

        y_top = top_y_profile[x]
        y_ochre_bot = 12 + curve + scallop
        y_blue_bot = 16 + curve + scallop
        y_red_bot = 20 + curve

        is_side_edge = x in (4, 27)
        # Cylindrical horizontal lighting (top-left light source)
        cyl_zone = 0 if x < 10 else (1 if x < 17 else (2 if x < 23 else 3))

        # --- Red bottom nested crown band ---
        for y in range(y_blue_bot, y_red_bot + 1):
            if is_side_edge or y == y_red_bot:
                col = red[0]
            elif y == y_blue_bot + 1:
                col = red[1] if cyl_zone >= 2 else red[2]  # soft overlap shadow under blue crown
            else:
                col = (red[4], red[3], red[2], red[1])[cyl_zone]
                # Decorative felt stitch dots
                if y == y_red_bot - 1 and x % 3 == 1:
                    col = red[5] if cyl_zone <= 1 else red[3]
            px(img, x, y, col)

        # --- Blue middle nested crown band ---
        for y in range(y_ochre_bot, y_blue_bot + 1):
            if is_side_edge or y == y_blue_bot:
                col = blu[0]
            elif y == y_ochre_bot + 1:
                col = blu[1] if cyl_zone >= 2 else blu[2]  # soft overlap shadow under ochre crown
            else:
                col = (blu[4], blu[3], blu[2], blu[1])[cyl_zone]
                if y == y_blue_bot - 1 and x % 3 == 0:
                    col = blu[5] if cyl_zone <= 1 else blu[3]
            px(img, x, y, col)

        # --- Ochre top nested crown with five broad points ---
        left_top = top_y_profile.get(x - 1, 99)
        right_top = top_y_profile.get(x + 1, 99)
        for y in range(y_top, y_ochre_bot + 1):
            is_point_outline = (
                is_side_edge
                or y == y_top
                or y == y_ochre_bot
                or y < left_top
                or y < right_top
            )
            if is_point_outline:
                col = yel[0]
            else:
                # Local bevel lighting on each broad felt point + global cylinder shading
                on_left_bevel = (x in (5, 9, 10, 14, 15, 19, 20, 24, 25)) and (y <= y_top + 3)
                if cyl_zone == 0:
                    col = yel[5] if (y == y_top + 1 and on_left_bevel) else yel[4]
                elif cyl_zone == 1:
                    col = yel[4] if on_left_bevel else yel[3]
                elif cyl_zone == 2:
                    col = yel[3] if on_left_bevel else yel[2]
                else:
                    col = yel[2] if y == y_top + 1 else yel[1]

                # Soft stitched felt accent near lower ochre band
                if y == y_ochre_bot - 1 and x % 3 == 2:
                    col = yel[4] if cyl_zone <= 1 else yel[3]
            px(img, x, y, col)

    return img


def validate_sprite(sprite_id: str, img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-pretzel-rolling-cart", (48, 32), build_pretzel_rolling_cart()),
        ("fa-market-pear-half-scoop-bin", (32, 32), build_pear_half_scoop_bin()),
        ("fa-market-layered-felt-crowns", (32, 32), build_layered_felt_crowns()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(sprite_id, img, size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()