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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def put(px, w: int, h: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hspan(px, w: int, h: int, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, color)


def draw_dripping_pigment_pan() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ink = PAL["ink"]
    pav = PAL["pavement"]
    cop = PAL["aka"]
    blu = PAL["blue"]

    # 1. Soft opaque contact shadow under the pan base (shifted slightly bottom-right)
    for y in range(20, 29):
        for x in range(5, 28):
            d = ((x - 16.2) / 9.5) ** 2 + ((y - 22.9) / 4.6) ** 2
            if d <= 0.76:
                put(px, w, h, x, y, ink[0])
            elif d <= 1.0:
                put(px, w, h, x, y, pav[0])

    # 2. Two flanking copper slab handles in 3/4 view (top plane + front thickness)
    # Left slab handle (x = 1..6, y = 7..13)
    hspan(px, w, h, 2, 5, 7, cop[0])
    for y in range(8, 13):
        put(px, w, h, 1, y, cop[0])
    put(px, w, h, 2, 8, cop[7])
    put(px, w, h, 3, 8, cop[7])
    put(px, w, h, 4, 8, cop[6])
    put(px, w, h, 5, 8, cop[6])

    put(px, w, h, 2, 9, cop[6])
    put(px, w, h, 3, 9, cop[5])
    put(px, w, h, 4, 9, cop[7])  # rivet glint
    put(px, w, h, 5, 9, cop[2])  # rivet shadow

    hspan(px, w, h, 2, 5, 10, cop[5])
    hspan(px, w, h, 2, 5, 11, cop[3])  # slab front face upper
    hspan(px, w, h, 2, 5, 12, cop[2])  # slab front face lower
    hspan(px, w, h, 2, 5, 13, cop[0])

    # Right slab handle (x = 25..30, y = 7..13)
    hspan(px, w, h, 26, 29, 7, cop[0])
    for y in range(8, 13):
        put(px, w, h, 30, y, cop[0])
    put(px, w, h, 26, 8, cop[5])
    put(px, w, h, 27, 8, cop[5])
    put(px, w, h, 28, 8, cop[4])
    put(px, w, h, 29, 8, cop[4])

    put(px, w, h, 26, 9, cop[1])  # rivet shadow
    put(px, w, h, 27, 9, cop[6])  # rivet glint
    put(px, w, h, 28, 9, cop[4])
    put(px, w, h, 29, 9, cop[3])

    hspan(px, w, h, 26, 29, 10, cop[3])
    hspan(px, w, h, 26, 29, 11, cop[2])  # slab front face upper
    hspan(px, w, h, 26, 29, 12, cop[1])  # slab front face lower
    hspan(px, w, h, 26, 29, 13, cop[0])

    # 3. Shallow tapered copper pan frustum (union of 3/4 cross-sections)
    cx = 15.5
    cy0, rx0, ry0 = 8.8, 10.5, 4.85
    cy1, rx1, ry1 = 20.3, 8.8, 4.35

    body_mask = set()
    top_mask = set()
    steps = 48
    for y in range(3, 27):
        for x in range(4, 28):
            d_top = ((x - cx) / rx0) ** 2 + ((y - cy0) / ry0) ** 2
            if d_top <= 1.0:
                top_mask.add((x, y))
                body_mask.add((x, y))
                continue
            for s in range(1, steps + 1):
                t = s / steps
                cyt = cy0 + t * (cy1 - cy0)
                rxt = rx0 + t * (rx1 - rx0)
                ryt = ry0 + t * (ry1 - ry0)
                if ((x - cx) / rxt) ** 2 + ((y - cyt) / ryt) ** 2 <= 1.0:
                    body_mask.add((x, y))
                    break

    # Shade outer front copper wall & dark copper outline
    for (x, y) in body_mask:
        if (x, y) in top_mask:
            continue
        is_edge = any(
            (x + dx, y + dy) not in body_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(px, w, h, x, y, cop[0])
            continue

        # Normalized horizontal position along local pan width
        t_approx = max(0.0, min(1.0, (y - 11.0) / 12.0))
        local_rx = rx0 + t_approx * (rx1 - rx0)
        nx = (x - cx) / local_rx

        # Front rim y at this x
        ux = (x - cx) / rx0
        front_rim_y = cy0 + ry0 * math.sqrt(max(0.0, 1.0 - ux * ux))
        dy_rim = y - front_rim_y
        near_bottom = (x, y + 1) not in body_mask or (x, y + 2) not in body_mask

        if dy_rim <= 1.25:
            # Rolled rim undercut shadow
            col = cop[2] if nx < -0.1 else cop[1]
        elif near_bottom and (x, y + 1) in body_mask:
            # Subtle base bevel ring
            col = cop[3] if nx < -0.2 else (cop[2] if nx < 0.35 else cop[1])
        else:
            if nx < -0.80:
                col = cop[3]
            elif nx < -0.60:
                col = cop[5]
            elif nx < -0.34:
                if -0.52 <= nx <= -0.38 and 2.4 <= dy_rim <= 7.5:
                    col = cop[7]
                else:
                    col = cop[6]
            elif nx < 0.02:
                col = cop[5] if dy_rim < 5.5 else cop[4]
            elif nx < 0.36:
                col = cop[4] if dy_rim < 5.0 else cop[3]
            elif nx < 0.68:
                col = cop[2]
            elif nx < 0.85:
                col = cop[1]
            else:
                col = cop[2]  # subtle metallic bounce light inside right outline
        put(px, w, h, x, y, col)

    # Subtle hammered copper dimples on clean copper areas
    put(px, w, h, 8, 17, cop[4])
    put(px, w, h, 8, 18, cop[6])
    put(px, w, h, 16, 18, cop[3])
    put(px, w, h, 16, 19, cop[5])
    put(px, w, h, 17, 21, cop[2])
    put(px, w, h, 17, 22, cop[4])

    # 4. Top plane: rolled copper rim + hollow inner wall + dried blue pigment
    inner_mask = set()
    for (x, y) in top_mask:
        d_in = ((x - cx) / 8.7) ** 2 + ((y - 9.0) / 3.45) ** 2
        if d_in <= 1.0:
            inner_mask.add((x, y))

    for (x, y) in top_mask:
        if (x, y) in inner_mask:
            # Inner copper pan wall (hollow lighting: left in rim shadow, right lit)
            nx_in = (x - cx) / 8.7
            if (x, y - 1) not in inner_mask:
                col = cop[1] if nx_in < 0.1 else cop[2]
            elif nx_in < -0.35:
                col = cop[1]
            elif nx_in < 0.15:
                col = cop[2]
            elif nx_in < 0.55:
                col = cop[4]
            else:
                col = cop[5]
            put(px, w, h, x, y, col)
        else:
            # Rolled copper rim
            outer_back_edge = any(
                (x + dx, y + dy) not in body_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            # Weld smoothly into left/right slab handles at y = 8..10
            if (x == 5 or x == 26) and 8 <= y <= 10:
                put(px, w, h, x, y, cop[5] if x == 5 else cop[4])
            elif outer_back_edge and y <= 10:
                put(px, w, h, x, y, cop[0])
            else:
                if x < 13 and y <= 7:
                    col = cop[7] if (8 <= x <= 11 and y <= 6) else cop[6]
                elif x < 15 and y >= 11:
                    col = cop[7] if (9 <= x <= 12 and y == 13) else cop[6]
                elif x < 16:
                    col = cop[5]
                elif x > 22 and 8 <= y <= 10:
                    col = cop[4]
                else:
                    col = cop[5]
                put(px, w, h, x, y, col)

    # 5. Bright blue dried pigment filling the pan interior (leaving 1px back copper wall peeking)
    pigment_mask = set()
    for (x, y) in inner_mask:
        d_pig = ((x - cx) / 8.6) ** 2 + ((y - 9.75) / 2.95) ** 2
        if d_pig <= 1.0:
            pigment_mask.add((x, y))

    for (x, y) in pigment_mask:
        near_back_wall = (x, y - 1) not in pigment_mask and y <= 8
        near_side_wall = (x - 1, y) not in pigment_mask or (x + 1, y) not in pigment_mask
        if near_back_wall:
            col = blu[0] if x < 13 else blu[1]
        elif near_side_wall and y <= 9:
            col = blu[1] if x < 15 else blu[2]
        else:
            # Caked dried pigment mounds with top-left chalky blue highlights
            if (x - 11.5) ** 2 / 9.0 + (y - 9.4) ** 2 / 2.6 <= 1.0:
                col = blu[4]
            elif (x - 19.0) ** 2 / 7.5 + (y - 9.7) ** 2 / 2.2 <= 1.0:
                col = blu[4] if y <= 10 else blu[3]
            else:
                col = blu[3]
        put(px, w, h, x, y, col)

    # Chalky highlights & dried caked shrinkage crack inside blue pigment
    for hx, hy in ((10, 9), (11, 9), (12, 8), (11, 10), (18, 9), (19, 9)):
        if (hx, hy) in pigment_mask:
            put(px, w, h, hx, hy, blu[5])
    for cx_p, cy_p, c_idx in ((14, 9, 1), (15, 9, 2), (15, 10, 1), (16, 10, 1), (16, 11, 2), (9, 10, 2)):
        if (cx_p, cy_p) in pigment_mask:
            put(px, w, h, cx_p, cy_p, blu[c_idx])

    # 6. Blue paint drips spilling over the near rim and running down the outer copper side
    # Drip Cluster 1 (front-left-center: x = 11..14)
    put(px, w, h, 11, 12, blu[4])
    put(px, w, h, 12, 12, blu[4])
    put(px, w, h, 13, 12, blu[3])

    put(px, w, h, 11, 13, blu[5])  # rim bend highlight
    put(px, w, h, 12, 13, blu[4])
    put(px, w, h, 13, 13, blu[3])
    put(px, w, h, 14, 13, blu[3])

    # Long drip at x = 11..12 down to y = 22
    for dy_y in range(14, 21):
        put(px, w, h, 11, dy_y, blu[4])
        put(px, w, h, 12, dy_y, blu[3] if dy_y <= 17 else blu[2])
        put(px, w, h, 13, dy_y + 1, cop[1])  # crisp relief shadow on copper
    put(px, w, h, 11, 20, blu[5])  # droplet highlight
    put(px, w, h, 11, 21, blu[4])
    put(px, w, h, 12, 21, blu[1])
    put(px, w, h, 11, 22, blu[1])
    put(px, w, h, 12, 22, blu[0])
    put(px, w, h, 11, 23, cop[1])

    # Companion shorter drip at x = 14 down to y = 17
    put(px, w, h, 14, 14, blu[4])
    put(px, w, h, 14, 15, blu[3])
    put(px, w, h, 14, 16, blu[4])
    put(px, w, h, 14, 17, blu[1])
    put(px, w, h, 15, 15, cop[2])
    put(px, w, h, 15, 16, cop[1])
    put(px, w, h, 15, 17, cop[1])

    # Drip Cluster 2 (front-right: x = 19..22)
    put(px, w, h, 19, 12, blu[4])
    put(px, w, h, 20, 12, blu[3])
    put(px, w, h, 21, 12, blu[2])

    put(px, w, h, 19, 13, blu[4])
    put(px, w, h, 20, 13, blu[3])
    put(px, w, h, 21, 13, blu[2])
    put(px, w, h, 22, 13, blu[2])

    # Medium drip at x = 19..20 down to y = 20
    for dy_y in range(14, 19):
        put(px, w, h, 19, dy_y, blu[3])
        put(px, w, h, 20, dy_y, blu[2] if dy_y <= 16 else blu[1])
        put(px, w, h, 21, dy_y + 1, cop[0])
    put(px, w, h, 19, 19, blu[4])  # droplet bead glint
    put(px, w, h, 20, 19, blu[1])
    put(px, w, h, 19, 20, blu[1])
    put(px, w, h, 20, 20, blu[0])

    # Small side bead drip at x = 22 down to y = 16
    put(px, w, h, 22, 14, blu[3])
    put(px, w, h, 22, 15, blu[2])
    put(px, w, h, 22, 16, blu[0])

    return img


def draw_stacked_peel_pressings() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ink = PAL["ink"]
    pav = PAL["pavement"]
    wod = PAL["wood"]
    dwd = PAL["darkwood"]
    org = PAL["orange"]
    yel = PAL["yellow"]
    crm = PAL["cream"]

    # 1. Ground contact shadow under wooden press tray (y = 15 and x = 30)
    put(px, w, h, 3, 15, pav[0])
    hspan(px, w, h, 4, 28, 15, ink[0])
    put(px, w, h, 29, 15, pav[0])
    for sy in range(7, 15):
        put(px, w, h, 30, sy, pav[0] if sy < 10 else ink[0])

    # 2. Small wooden press tray in strict 3/4 top-down view (x = 1..29, y = 4..14)
    # Back outline & top surface of back wooden rim
    hspan(px, w, h, 2, 28, 4, wod[0])
    for sy in range(5, 14):
        put(px, w, h, 1, sy, wod[0])
        put(px, w, h, 29, sy, wod[0])
    put(px, w, h, 29, 14, ink[0])
    hspan(px, w, h, 2, 28, 14, wod[0])

    # Top surface of back rim (y = 5)
    hspan(px, w, h, 2, 9, 5, wod[6])
    hspan(px, w, h, 10, 20, 5, wod[5])
    hspan(px, w, h, 21, 28, 5, wod[4])

    # Left & right raised press tray side walls (top planes)
    for sy in range(6, 11):
        put(px, w, h, 2, sy, wod[6] if sy < 9 else wod[5])
        put(px, w, h, 3, sy, wod[5] if sy < 9 else wod[4])
        put(px, w, h, 27, sy, wod[4])
        put(px, w, h, 28, sy, wod[3])

    # Recessed dark walnut press bed (x = 4..26, y = 6..10) for high contrast
    for sy in range(6, 11):
        for sx in range(4, 27):
            if sy == 6 or sx == 4:
                col = dwd[1]
            elif sy in (8, 10):
                col = dwd[1]  # press drainage slat grooves
            else:
                col = dwd[2] if sx < 19 else wod[2]
            put(px, w, h, sx, sy, col)

    # Front rim top plane (y = 11) with corner post highlights
    put(px, w, h, 2, 11, wod[6])
    put(px, w, h, 3, 11, wod[6])
    hspan(px, w, h, 4, 8, 11, wod[6])
    hspan(px, w, h, 9, 19, 11, wod[5])
    hspan(px, w, h, 20, 26, 11, wod[4])
    put(px, w, h, 27, 11, wod[4])
    put(px, w, h, 28, 11, wod[4])

    # Front face of wooden press tray showing depth & corner joinery (y = 12..13)
    put(px, w, h, 2, 12, wod[4])
    put(px, w, h, 3, 12, wod[4])
    put(px, w, h, 4, 12, wod[1])  # left joinery seam
    hspan(px, w, h, 5, 17, 12, wod[3])
    hspan(px, w, h, 18, 25, 12, wod[2])
    put(px, w, h, 26, 12, wod[1])  # right joinery seam
    put(px, w, h, 27, 12, wod[2])
    put(px, w, h, 28, 12, wod[2])

    put(px, w, h, 2, 13, wod[3])
    put(px, w, h, 3, 13, wod[2])
    put(px, w, h, 4, 13, wod[1])
    hspan(px, w, h, 5, 15, 13, wod[2])
    hspan(px, w, h, 16, 25, 13, wod[1])
    put(px, w, h, 26, 13, dwd[1])
    put(px, w, h, 27, 13, wod[1])
    put(px, w, h, 28, 13, wod[1])

    # 3. Neat vertical stack of 4 flat dried orange peel discs (x = 5..15, y = 0..10)
    # Cast shadow of the stack onto the press tray bed
    for sy in range(6, 11):
        put(px, w, h, 16, sy, dwd[0])

    # y = 0: top disc back outline
    hspan(px, w, h, 8, 10, 0, org[1])
    hspan(px, w, h, 11, 12, 0, org[0])

    # y = 1: top disc back orange rind arc
    put(px, w, h, 6, 1, org[1])
    put(px, w, h, 7, 1, org[1])
    for sx, col in ((8, org[5]), (9, org[5]), (10, org[4]), (11, org[4]), (12, org[3])):
        put(px, w, h, sx, 1, col)
    put(px, w, h, 13, 1, org[0])
    put(px, w, h, 14, 1, org[0])

    # y = 2: top disc outer orange peel ring + dried pale pith interior
    for sx, col in (
        (5, org[1]),
        (6, org[5]), (7, org[4]),
        (8, crm[6]), (9, crm[5]), (10, yel[4]), (11, crm[5]), (12, crm[4]),
        (13, org[3]), (14, org[2]),
        (15, org[0]),
    ):
        put(px, w, h, sx, 2, col)

    # y = 3: top disc lower pith + central orange navel star pip
    for sx, col in (
        (5, org[1]),
        (6, org[5]), (7, org[4]),
        (8, crm[5]), (9, yel[4]), (10, org[3]), (11, yel[4]), (12, crm[4]),
        (13, org[3]), (14, org[2]),
        (15, org[0]),
    ):
        put(px, w, h, sx, 3, col)

    # y = 4: Disc #4 curved front rind edge + side creases
    for sx, col in (
        (5, org[0]),
        (6, org[1]), (7, org[1]),
        (8, org[5]), (9, org[4]), (10, org[4]), (11, org[3]), (12, org[3]),
        (13, org[0]), (14, org[0]),
        (15, org[0]),
    ):
        put(px, w, h, sx, 4, col)

    # y = 5..10: Discs #3, #2, #1 with 1px elliptical curvature & crisp separation creases
    # y = 5: Disc #3 side rims + center crease below Disc #4
    for sx, col in (
        (5, org[0]),
        (6, org[5]), (7, org[4]),
        (8, org[1]), (9, org[1]), (10, org[1]), (11, org[0]), (12, org[0]),
        (13, org[3]), (14, org[2]),
        (15, org[0]),
    ):
        put(px, w, h, sx, 5, col)

    # y = 6: Disc #3 center front rind + side creases
    for sx, col in (
        (5, org[0]),
        (6, org[1]), (7, org[1]),
        (8, org[5]), (9, org[4]), (10, org[4]), (11, org[3]), (12, org[3]),
        (13, org[0]), (14, org[0]),
        (15, org[0]),
    ):
        put(px, w, h, sx, 6, col)

    # y = 7: Disc #2 side rims + center crease below Disc #3
    for sx, col in (
        (5, org[0]),
        (6, org[5]), (7, org[4]),
        (8, org[1]), (9, org[1]), (10, org[1]), (11, org[0]), (12, org[0]),
        (13, org[3]), (14, org[2]),
        (15, org[0]),
    ):
        put(px, w, h, sx, 7, col)

    # y = 8: Disc #2 center front rind + side creases
    for sx, col in (
        (5, org[0]),
        (6, org[1]), (7, org[1]),
        (8, org[5]), (9, org[4]), (10, org[4]), (11, org[3]), (12, org[2]),
        (13, org[0]), (14, org[0]),
        (15, org[0]),
    ):
        put(px, w, h, sx, 8, col)

    # y = 9: Disc #1 side rims + center crease below Disc #2
    for sx, col in (
        (5, org[0]),
        (6, org[4]), (7, org[4]),
        (8, org[1]), (9, org[1]), (10, org[0]), (11, org[0]), (12, org[0]),
        (13, org[2]), (14, org[2]),
        (15, org[0]),
    ):
        put(px, w, h, sx, 9, col)

    # y = 10: Bottom Disc #1 front rind resting in the tray
    for sx, col in (
        (6, org[0]), (7, org[0]),
        (8, org[4]), (9, org[4]), (10, org[3]), (11, org[3]), (12, org[2]),
        (13, org[0]), (14, org[0]), (15, org[0]),
    ):
        put(px, w, h, sx, 10, col)

    # 4. Three curled dried orange peels beside the stack on the right half of the tray
    # Curl A (upper-mid right: x = 17..20, y = 5..8, C-curl showing rind + pale pith)
    put(px, w, h, 18, 5, org[5])
    put(px, w, h, 19, 5, org[4])
    put(px, w, h, 20, 5, org[3])

    put(px, w, h, 17, 6, org[4])
    put(px, w, h, 18, 6, crm[5])  # inner pith
    put(px, w, h, 19, 6, crm[4])  # inner pith
    put(px, w, h, 20, 6, org[2])

    put(px, w, h, 17, 7, org[3])
    put(px, w, h, 18, 7, org[4])
    put(px, w, h, 19, 7, org[3])
    put(px, w, h, 20, 7, org[0])

    put(px, w, h, 17, 8, org[0])
    put(px, w, h, 18, 8, org[0])
    put(px, w, h, 19, 8, dwd[0])

    # Curl B (far right: x = 22..26, y = 7..10, larger curled peel strip)
    put(px, w, h, 23, 7, org[5])
    put(px, w, h, 24, 7, org[4])
    put(px, w, h, 25, 7, org[3])

    put(px, w, h, 22, 8, org[4])
    put(px, w, h, 23, 8, crm[6])  # bright inner pith curl
    put(px, w, h, 24, 8, crm[5])
    put(px, w, h, 25, 8, org[4])
    put(px, w, h, 26, 8, org[2])

    put(px, w, h, 22, 9, org[0])
    put(px, w, h, 23, 9, org[4])
    put(px, w, h, 24, 9, org[3])
    put(px, w, h, 25, 9, org[2])
    put(px, w, h, 26, 9, org[0])

    put(px, w, h, 23, 10, org[0])
    put(px, w, h, 24, 10, org[0])
    put(px, w, h, 25, 10, dwd[0])

    # Curl C (front-mid right: x = 17..21, y = 9..10, small twisted peel curl)
    put(px, w, h, 18, 9, org[5])
    put(px, w, h, 19, 9, crm[5])
    put(px, w, h, 20, 9, org[4])

    put(px, w, h, 17, 10, org[0])
    put(px, w, h, 18, 10, org[4])
    put(px, w, h, 19, 10, org[3])
    put(px, w, h, 20, 10, org[2])
    put(px, w, h, 21, 10, org[0])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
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
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dripping-pigment-pan", (32, 32), draw_dripping_pigment_pan()),
        ("fa-stacked-peel-pressings", (32, 16), draw_stacked_peel_pressings()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()