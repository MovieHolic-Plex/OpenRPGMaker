import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

PALETTE = {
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


def hex_to_rgb(h: str):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h: str):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def px(img: Image.Image, x: int, y: int, color_hex: str):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), hex_to_rgba(color_hex))


def hline(img: Image.Image, x1: int, x2: int, y: int, color_hex: str):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color_hex)


def vline(img: Image.Image, x: int, y1: int, y2: int, color_hex: str):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color_hex)


def fill_ellipse(img: Image.Image, cx: float, cy: float, rx: float, ry: float, color_hex: str):
    w, h = img.size
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(w - 1, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(h - 1, int(math.ceil(cy + ry + 1)))
    rgba = hex_to_rgba(color_hex)
    for y in range(y_min, y_max + 1):
        dy = (y - cy) / ry
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), rgba)


def draw_ash_pole(img: Image.Image, x0: float, y0: int, x1: float, y1: int, y_clip_min: int = 0, y_clip_max: int = 99):
    cedar = PALETTE["cedar"]
    y_start = max(min(y0, y1), y_clip_min)
    y_end = min(max(y0, y1), y_clip_max)
    for y in range(y_start, y_end + 1):
        t = (y - y0) / float(y1 - y0) if y1 != y0 else 0.0
        xc = int(round(x0 + (x1 - x0) * t))
        lit = cedar[6] if y < (y0 + y1) * 0.45 else cedar[5]
        mid = cedar[4] if y < (y0 + y1) * 0.55 else cedar[3]
        px(img, xc - 1, y, cedar[0])
        px(img, xc, y, lit)
        px(img, xc + 1, y, mid)
        px(img, xc + 2, y, cedar[0])

    # Top cut end-grain cap if unclipped at top
    y_top = min(y0, y1)
    if y_clip_min <= y_top:
        xt = int(round(x0 if y0 <= y1 else x1))
        px(img, xt, y_top - 1, cedar[0])
        px(img, xt + 1, y_top - 1, cedar[0])
        px(img, xt, y_top, cedar[6])
        px(img, xt + 1, y_top, cedar[5])

    # Bottom foot cap if unclipped at bottom
    y_bot = max(y0, y1)
    if y_clip_max >= y_bot:
        xb = int(round(x1 if y1 >= y0 else x0))
        px(img, xb, y_bot, cedar[0])
        px(img, xb + 1, y_bot, cedar[0])


def make_leather_bath() -> Image.Image:
    # 48x32: Wide oval of blue water fills a russet hide bath with crossed ash legs at either end
    # and one deep fold down the sagging front.
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    asphalt = PALETTE["asphalt"]
    brick = PALETTE["brick"]
    blue = PALETTE["blue"]
    glass = PALETTE["glass"]
    wood = PALETTE["wood"]

    # 1. Opaque ground contact shadows under crossed legs and low sagging hide
    fill_ellipse(img, 6.2, 28.2, 5.2, 1.8, asphalt[1])
    fill_ellipse(img, 6.2, 28.2, 3.4, 1.0, asphalt[0])
    fill_ellipse(img, 41.0, 28.2, 5.2, 1.8, asphalt[1])
    fill_ellipse(img, 41.0, 28.2, 3.4, 1.0, asphalt[0])
    fill_ellipse(img, 23.5, 27.6, 13.5, 2.2, asphalt[1])
    fill_ellipse(img, 23.5, 27.6, 10.0, 1.3, asphalt[0])

    # 2. Back legs of each crossed ash X-frame (left end x=2..10, right end x=37..45)
    # Left back-inner leg: top-back (9, 3) -> bottom-front-left (3, 28)
    # Actually let the back-going leg (3, 6) -> (9, 26) sit behind at intersection,
    # and draw upper back tips (9, 3) and (38, 3) behind the leather basin first.
    draw_ash_pole(img, 9.0, 3, 3.0, 28, y_clip_min=2, y_clip_max=28)
    draw_ash_pole(img, 38.0, 3, 44.0, 28, y_clip_min=2, y_clip_max=28)

    # 3. Sagging russet hide front belly (x = 8..39, y = 10..27)
    cx, rx_outer = 23.5, 16.2
    for x in range(8, 40):
        u = (x - cx) / 15.8
        u_clamped = max(-1.0, min(1.0, u))
        arc = math.sqrt(max(0.0, 1.0 - u_clamped * u_clamped))
        y_rim = int(round(10.4 + 5.6 * arc))
        y_bot = int(round(14.6 + 12.3 * arc))

        # Silhouette tuck right at the deep central fold (x = 23)
        if x == 23:
            y_bot -= 1

        for y in range(10, y_bot + 1):
            if y == y_bot or x == 8 or x == 39:
                col = brick[0]
            else:
                denom = max(1, y_bot - y_rim)
                vt = (y - y_rim) / float(denom)
                # Base 3D lighting from top-left across sagging pouch
                if u < -0.15:
                    if vt < 0.16:
                        col = brick[2]
                    elif vt < 0.65:
                        col = brick[5] if u > -0.78 else brick[4]
                    elif vt < 0.85:
                        col = brick[4] if u > -0.7 else brick[3]
                    else:
                        col = brick[2]
                else:
                    if vt < 0.16:
                        col = brick[1] if u > 0.4 else brick[2]
                    elif vt < 0.62:
                        col = brick[3] if u < 0.45 else brick[2]
                    elif vt < 0.84:
                        col = brick[2] if u < 0.55 else brick[1]
                    else:
                        col = brick[1]

                # Specular leather sheen on upper-left rounded belly
                if 12 <= x <= 18 and 18 <= y <= 20 and (x + y) <= 37:
                    col = brick[6]

            px(img, x, y, col)

    # Carve ONE deep vertical/curved fold down the sagging front (around x = 22..25, y = 16..27)
    for y in range(16, 28):
        # Slight organic S-curve to the heavy water-filled hide crease
        if y <= 18:
            fx = 23
        elif y <= 23:
            fx = 22
        else:
            fx = 23

        # Left lobe rounding into the deep crease
        if y <= 25:
            px(img, fx - 2, y, brick[4] if 18 <= y <= 22 else brick[3])
            px(img, fx - 1, y, brick[2] if y <= 20 else brick[1])
        # Deep crease shadow channel
        if y <= 26:
            px(img, fx, y, brick[0] if 18 <= y <= 25 else brick[1])
        # Overlapping right fold edge catching top-left light along its ridge
        if y <= 26:
            px(img, fx + 1, y, brick[2] if y < 25 else brick[1])
        if 17 <= y <= 24:
            px(img, fx + 2, y, brick[5] if y <= 21 else brick[4])
            px(img, fx + 3, y, brick[4] if y <= 20 else brick[3])
        elif y == 25:
            px(img, fx + 2, y, brick[2])

    # Restore crisp bottom outline along the fold tuck
    px(img, 21, 27, brick[0])
    px(img, 22, 27, brick[0])
    px(img, 23, 26, brick[0])
    px(img, 24, 27, brick[0])
    px(img, 25, 27, brick[0])

    # 4. Top Plane: Rolled russet leather rim + wide oval of blue water (y = 4..16, ~45% height)
    rim_cx, rim_cy = 23.5, 10.2
    rim_rx, rim_ry = 16.8, 5.9
    in_cx, in_cy = 23.5, 10.4
    in_rx, in_ry = 14.3, 4.3
    wat_cx, wat_cy = 23.5, 10.9
    wat_rx, wat_ry = 13.9, 3.8

    for y in range(3, 18):
        for x in range(6, 42):
            d_out = ((x - rim_cx) / rim_rx) ** 2 + ((y - rim_cy) / rim_ry) ** 2
            if d_out <= 1.0:
                d_in = ((x - in_cx) / in_rx) ** 2 + ((y - in_cy) / in_ry) ** 2
                if d_in > 1.0:
                    # Rolled russet hide rim
                    d_edge = ((x - rim_cx) / (rim_rx - 1.0)) ** 2 + ((y - rim_cy) / (rim_ry - 0.9)) ** 2
                    if d_edge > 1.0:
                        # Outer 1px rim outline (darkest russet shade)
                        if y > rim_cy + 1.5:
                            # Crease separating rolled front lip from sagging belly
                            col = brick[1] if 11 <= x <= 35 else brick[0]
                        else:
                            col = brick[0]
                    else:
                        # Lit top-left & front rolled collar
                        if x < 26 and y < 15:
                            col = brick[6] if (x < 19 and y < 11) else brick[5]
                        elif y >= 14:
                            col = brick[5] if x < 24 else brick[4]
                        else:
                            col = brick[4] if x < 33 else brick[3]
                    px(img, x, y, col)
                else:
                    # Inside basin opening: wet inner leather wall above water + wide blue water oval
                    d_wat = ((x - wat_cx) / wat_rx) ** 2 + ((y - wat_cy) / wat_ry) ** 2
                    if d_wat > 1.0 or y <= 6:
                        # Inner damp hide wall peeking along back rim
                        col = brick[1] if x > 20 else brick[2]
                        px(img, x, y, col)
                    else:
                        # Wide oval of blue water
                        if y <= 7:
                            col = blue[1]
                        elif y == 8:
                            col = blue[2] if 14 <= x <= 33 else blue[1]
                        elif d_wat > 0.78:
                            col = blue[4] if (y >= 11 and x < 31) else blue[2]
                        else:
                            col = blue[4] if (x < 28 and y >= 10) else blue[3]
                        px(img, x, y, col)

    # Water surface ripples, meniscus shimmer, and top-left glints
    hline(img, 14, 21, 10, blue[5])
    hline(img, 16, 19, 10, glass[6])
    hline(img, 24, 30, 11, blue[5])
    px(img, 26, 11, glass[6])
    px(img, 27, 11, glass[6])
    hline(img, 13, 17, 12, blue[4])
    hline(img, 15, 25, 13, blue[5])
    px(img, 19, 13, glass[6])

    # 5. Front crossing ash legs at either end + dark cord lashings & leather corner straps
    draw_ash_pole(img, 3.0, 6, 9.0, 26, y_clip_min=5, y_clip_max=26)
    draw_ash_pole(img, 44.0, 6, 38.0, 26, y_clip_min=5, y_clip_max=26)

    # Dark rope lashings at X-crossings (left around (6,16), right around (41,16))
    for lx in (6, 41):
        hline(img, lx - 1, lx + 2, 15, wood[0])
        px(img, lx, 15, wood[3])
        px(img, lx + 1, 15, wood[2])
        hline(img, lx - 1, lx + 2, 16, wood[0])
        px(img, lx, 16, wood[4])
        px(img, lx + 1, 16, wood[2])
        hline(img, lx - 1, lx + 2, 17, wood[0])

    # Russet leather lashing straps tying the bath corners onto the ash pole tips
    for sx, sy in ((5, 8), (8, 5), (39, 5), (41, 8)):
        px(img, sx, sy, brick[0])
        px(img, sx + 1, sy, brick[4])
        px(img, sx, sy + 1, brick[2])
        px(img, sx + 1, sy + 1, brick[0])

    return img


def make_breakfast_bell() -> Image.Image:
    # 32x32: A thick open iron triangle hangs from the inward hook of a forked oak stake,
    # with clear space inside the triangle and a flat stone bracing the stake below.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    asphalt = PALETTE["asphalt"]
    wood = PALETTE["wood"]
    cedar = PALETTE["cedar"]
    stone = PALETTE["stone"]
    steel = PALETTE["steel"]

    # 1. Opaque ground contact shadows under bracing stone/stake and below hanging triangle
    fill_ellipse(img, 6.2, 28.5, 5.5, 1.6, asphalt[1])
    fill_ellipse(img, 6.2, 28.5, 3.8, 1.0, asphalt[0])
    hline(img, 17, 25, 29, asphalt[1])
    hline(img, 19, 23, 29, asphalt[0])
    hline(img, 18, 24, 28, asphalt[1])

    # 2. Forked oak stake (left vertical trunk x=3..7, left fork prong, right arm with inward hook)
    for y in range(9, 28):
        px(img, 3, y, wood[0])
        px(img, 4, y, wood[6] if y in (10, 11, 12, 18, 19) else wood[5])
        px(img, 5, y, wood[3] if y in (15, 16, 22) else wood[4])
        px(img, 6, y, wood[2])
        px(img, 7, y, wood[0])
    # Bark knot texture on trunk
    px(img, 5, 15, wood[1])
    px(img, 5, 16, wood[5])

    # Short left fork prong angling up-left with 3/4 top-down cut end-grain face
    prong_rows = {
        9: (2, 6),
        8: (2, 6),
        7: (1, 5),
        6: (1, 5),
        5: (1, 5),
    }
    for y, (x1, x2) in prong_rows.items():
        px(img, x1, y, wood[0])
        px(img, x1 + 1, y, wood[5])
        px(img, x1 + 2, y, wood[4])
        px(img, x1 + 3, y, wood[2])
        px(img, x2, y, wood[0])
    # 3/4 oval saw-cut top plane of left fork stub
    hline(img, 2, 4, 3, wood[0])
    px(img, 1, 4, wood[0])
    px(img, 2, 4, cedar[6])
    px(img, 3, 4, cedar[5])
    px(img, 4, 4, wood[5])
    px(img, 5, 4, wood[0])
    px(img, 2, 5, cedar[5])
    px(img, 3, 5, wood[5])

    # Right forked oak arm rising from crotch (y=6..10) and arching right (x=7..23, y=2..5)
    for x, y_top in ((6, 7), (7, 6), (8, 4), (9, 3)):
        px(img, x, y_top, wood[0])
        px(img, x, y_top + 1, wood[5])
        px(img, x, y_top + 2, wood[4])
        px(img, x, y_top + 3, wood[2])
        px(img, x, y_top + 4, wood[0])

    for x in range(10, 22):
        y_off = 0 if x < 19 else 1
        px(img, x, 2 + y_off, wood[0])
        px(img, x, 3 + y_off, wood[6] if x < 16 else wood[5])
        px(img, x, 4 + y_off, wood[4] if x < 17 else wood[3])
        px(img, x, 5 + y_off, wood[1] if x in (13, 14) else wood[0])

    # Fork end curving down on right (x=21..24, y=4..8) and hooking INWARD (left, to x=18, y=8)
    px(img, 22, 3, wood[0])
    px(img, 22, 4, wood[5])
    px(img, 23, 4, wood[0])

    px(img, 21, 5, wood[3])
    px(img, 22, 5, wood[4])
    px(img, 23, 5, wood[2])
    px(img, 24, 5, wood[0])

    px(img, 21, 6, wood[0])
    px(img, 22, 6, wood[4])
    px(img, 23, 6, wood[2])
    px(img, 24, 6, wood[0])

    # Inward-pointing hook tip cradling x=20
    hline(img, 18, 20, 7, wood[0])
    px(img, 21, 7, wood[3])
    px(img, 22, 7, wood[3])
    px(img, 23, 7, wood[1])
    px(img, 24, 7, wood[0])

    px(img, 17, 8, wood[0])
    px(img, 18, 8, cedar[5])  # 3/4 tapered tip of inward hook
    px(img, 19, 8, wood[5])
    px(img, 20, 8, wood[4])
    px(img, 21, 8, wood[3])
    px(img, 22, 8, wood[2])
    px(img, 23, 8, wood[0])
    hline(img, 18, 22, 9, wood[0])

    # 3. Flat stone bracing the stake below (x=1..11, y=21..28) in 3/4 top-down view
    # Wedged snugly around the stake base (stake rises from back-left notch x=3..7)
    # Back-right shoulder of flat stone behind/beside stake
    hline(img, 7, 10, 21, stone[0])
    px(img, 7, 22, stone[0])
    px(img, 8, 22, stone[5])
    px(img, 9, 22, stone[5])
    px(img, 10, 22, stone[4])
    px(img, 11, 22, stone[0])

    px(img, 2, 23, stone[0])
    px(img, 7, 23, stone[1])  # snug contact crease against oak stake
    px(img, 8, 23, stone[6])
    px(img, 9, 23, stone[5])
    px(img, 10, 23, stone[4])
    px(img, 11, 23, stone[0])

    # Broad flat top plane wrapping across front of stake base (y=24..25)
    px(img, 1, 24, stone[0])
    px(img, 2, 24, stone[6])
    hline(img, 3, 7, 24, stone[1])  # stake-to-stone contact seam
    px(img, 8, 24, stone[5])
    px(img, 9, 24, stone[5])
    px(img, 10, 24, stone[4])
    px(img, 11, 24, stone[0])

    px(img, 1, 25, stone[0])
    px(img, 2, 25, stone[6])
    px(img, 3, 25, stone[6])
    px(img, 4, 25, stone[5])
    px(img, 5, 25, stone[5])
    px(img, 6, 25, stone[5])
    px(img, 7, 25, stone[4])
    px(img, 8, 25, stone[4])
    px(img, 9, 25, stone[4])
    px(img, 10, 25, stone[3])
    px(img, 11, 25, stone[0])

    # Front vertical slab edge of flat stone (y=26..28)
    px(img, 1, 26, stone[0])
    px(img, 2, 26, stone[3])
    px(img, 3, 26, stone[3])
    px(img, 4, 26, stone[2])
    px(img, 5, 26, stone[2])
    px(img, 6, 26, stone[3])
    px(img, 7, 26, stone[2])
    px(img, 8, 26, stone[2])
    px(img, 9, 26, stone[1])
    px(img, 10, 26, stone[1])
    px(img, 11, 26, stone[0])

    px(img, 1, 27, stone[0])
    px(img, 2, 27, stone[2])
    px(img, 3, 27, stone[2])
    px(img, 4, 27, stone[1])
    px(img, 5, 27, stone[2])
    px(img, 6, 27, stone[1])
    px(img, 7, 27, stone[1])
    px(img, 8, 27, stone[1])
    px(img, 9, 27, stone[1])
    px(img, 10, 27, stone[0])
    hline(img, 2, 9, 28, stone[0])

    # 4. Thick open iron triangle hanging from the inward hook (x=13..30, y=6..25)
    # Iron hanging loop hooked over the inward wooden hook at x=20
    px(img, 19, 6, steel[0])
    px(img, 20, 6, steel[5])
    px(img, 21, 6, steel[0])
    px(img, 19, 7, steel[0])
    px(img, 20, 7, steel[6])
    px(img, 21, 7, steel[0])
    # Emerges below wooden hook at y=9..10
    px(img, 20, 9, steel[4])
    px(img, 21, 9, steel[0])

    # Apex of thick forged iron triangle (y=10..13)
    row_specs = {
        10: [(20, [0, 5, 0])],
        11: [(19, [0, 6, 4, 2, 0])],
        12: [(18, [0, 6, 4, 2, 3, 2, 0])],
        13: [(18, [0, 5, 3, 0, 4, 2, 0])],
        # Hollow center opens wide from y=14..21 (completely clear alpha=0 space inside!)
        14: [(17, [0, 6, 3, 0]), (22, [0, 5, 2, 0])],
        15: [(16, [0, 6, 3, 0]), (23, [0, 5, 2, 0])],
        16: [(16, [0, 5, 3, 0]), (23, [0, 4, 2, 0])],
        17: [(15, [0, 6, 3, 0]), (24, [0, 5, 2, 0])],
        18: [(15, [0, 5, 3, 0]), (25, [0, 4, 2, 0])],
        19: [(14, [0, 6, 3, 0]), (25, [0, 5, 2, 0])],
        20: [(13, [0, 5, 3, 0]), (26, [0, 4, 5, 2, 0])],
        21: [(13, [0, 5, 3, 0]), (27, [0, 0, 0, 0])],
        # Bottom horizontal bar (y=22..25) stops at x=24, leaving x=25..30 WIDE OPEN corner gap!
        22: [(13, [0, 5, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0])],
        23: [(13, [0, 6, 6, 6, 6, 5, 5, 5, 5, 5, 4, 0])],
        24: [(13, [0, 3, 3, 2, 2, 2, 2, 2, 2, 2, 1, 0])],
        25: [(14, [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])],
    }
    for y, segments in row_specs.items():
        for x_start, idxs in segments:
            for i, s_idx in enumerate(idxs):
                px(img, x_start + i, y, steel[s_idx])

    return img


def draw_golden_roll(img: Image.Image, cx: int, cy: int):
    orange = PALETTE["orange"]
    yellow = PALETTE["yellow"]
    # 5x4 plump golden baked roll in 3/4 view with dark toasted separation outline
    hline(img, cx - 1, cx + 1, cy - 2, orange[0])
    hline(img, cx - 1, cx + 1, cy + 2, orange[0])
    vline(img, cx - 2, cy - 1, cy + 1, orange[0])
    vline(img, cx + 2, cy - 1, cy + 1, orange[0])

    # Top-left glossy golden crust & warm shaded right/bottom base
    px(img, cx - 1, cy - 1, yellow[5])
    px(img, cx, cy - 1, orange[5])
    px(img, cx + 1, cy - 1, orange[4])

    px(img, cx - 1, cy, orange[4])
    px(img, cx, cy, yellow[4])
    px(img, cx + 1, cy, orange[3])

    px(img, cx - 1, cy + 1, orange[3])
    px(img, cx, cy + 1, orange[2])
    px(img, cx + 1, cy + 1, orange[1])


def make_reflector_oven() -> Image.Image:
    # 32x32: A bright tin reflector folds around a shelf of golden rolls,
    # its sloping upper and lower panels making a wide sideways V above two black feet.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    asphalt = PALETTE["asphalt"]
    kuro = PALETTE["kuro"]
    steel = PALETTE["steel"]
    coolwhite = PALETTE["coolwhite"]
    white = PALETTE["white"]
    cream = PALETTE["cream"]
    orange = PALETTE["orange"]

    # 1. Opaque ground contact shadows under the two black feet
    fill_ellipse(img, 7.0, 28.4, 3.8, 1.3, asphalt[1])
    hline(img, 5, 9, 28, asphalt[0])
    fill_ellipse(img, 22.2, 29.0, 3.8, 1.3, asphalt[1])
    hline(img, 20, 24, 29, asphalt[0])
    hline(img, 11, 18, 28, asphalt[1])

    # 2. Two black wrought-iron feet (kuro ramp, never #000000)
    # Left black foot (x=4..10, y=18..28) supporting left/fold end of lower panel
    for y in range(18, 27):
        px(img, 6, y, kuro[0])
        px(img, 7, y, kuro[3] if y < 24 else kuro[4])
        px(img, 8, y, kuro[1])
        px(img, 9, y, kuro[0])
    # Flared 3/4 foot pad on left
    px(img, 5, 26, kuro[0])
    px(img, 6, 26, kuro[4])
    px(img, 7, 26, kuro[3])
    px(img, 8, 26, kuro[2])
    px(img, 9, 26, kuro[0])
    px(img, 4, 27, kuro[0])
    px(img, 5, 27, kuro[3])
    px(img, 6, 27, kuro[2])
    px(img, 7, 27, kuro[1])
    px(img, 8, 27, kuro[1])
    px(img, 9, 27, kuro[2])
    px(img, 10, 27, kuro[0])
    hline(img, 4, 10, 28, kuro[0])

    # Right black foot (x=19..25, y=22..29) supporting front-right end of lower panel
    for y in range(22, 28):
        px(img, 21, y, kuro[0])
        px(img, 22, y, kuro[3])
        px(img, 23, y, kuro[1])
        px(img, 24, y, kuro[0])
    px(img, 20, 27, kuro[0])
    px(img, 21, 27, kuro[4])
    px(img, 22, 27, kuro[2])
    px(img, 23, 27, kuro[1])
    px(img, 24, 27, kuro[2])
    px(img, 25, 27, kuro[0])
    px(img, 19, 28, kuro[0])
    px(img, 20, 28, kuro[3])
    px(img, 21, 28, kuro[2])
    px(img, 22, 28, kuro[1])
    px(img, 23, 28, kuro[1])
    px(img, 24, 28, kuro[2])
    px(img, 25, 28, kuro[0])
    hline(img, 19, 25, 29, kuro[0])

    # Sideways V edge geometry helper functions (fold on left x=3..6, open mouth right x=27..30)
    def y_up_front(x: int) -> int:
        return int(round(15.0 - 7.0 * (x - 3) / 24.0))

    def y_up_back(x: int) -> int:
        return int(round(9.0 - 7.0 * (x - 6) / 24.0))

    def y_lo_front(x: int) -> int:
        return int(round(16.0 + 8.0 * (x - 3) / 24.0))

    def y_lo_back(x: int) -> int:
        return int(round(10.0 + 8.0 * (x - 6) / 24.0))

    # 3. Far/back side panel & shaded interior cavity inside the sideways V
    draw = ImageDraw.Draw(img)
    draw.polygon([(6, 9), (30, 2), (30, 18), (6, 10)], fill=hex_to_rgba(steel[2]))
    draw.polygon([(3, 15), (27, 8), (30, 2), (30, 18), (27, 24), (3, 16)], fill=hex_to_rgba(steel[2]))

    # Shade interior V throat darker on left, brighter tin bounce toward right mouth
    for x in range(4, 31):
        yf_top = y_up_front(min(27, max(3, x))) if x <= 27 else int(round(8 - 6 * (x - 27) / 3.0))
        yb_top = y_up_back(max(6, x)) if x >= 6 else int(round(15 - 6 * (x - 3) / 3.0))
        y_ceil = min(yf_top, yb_top)
        y_floor = y_lo_front(min(27, max(3, x))) if x <= 27 else int(round(24 - 6 * (x - 27) / 3.0))
        for y in range(max(2, y_ceil), min(25, y_floor)):
            if x == 30:
                px(img, x, y, steel[0])
            elif x == 29:
                px(img, x, y, steel[4] if y < 14 else steel[3])
            elif x < 11:
                px(img, x, y, steel[1])
            elif x < 20:
                px(img, x, y, steel[2])
            else:
                px(img, x, y, steel[3])

    # 4. Lower sloping tin panel (3/4 inner top reflective surface + crisp lower V-arm front edge)
    # Polygon: (3,16) -> (27,24) -> (30,18) -> (6,10)
    for x in range(3, 31):
        if x <= 6:
            y_top_lo = int(round(16.0 - 6.0 * (x - 3) / 3.0))
        else:
            y_top_lo = y_lo_back(x)
        if x <= 27:
            y_bot_lo = y_lo_front(x)
        else:
            y_bot_lo = int(round(24.0 - 6.0 * (x - 27) / 3.0))

        for y in range(y_top_lo, y_bot_lo + 1):
            # Metallic sheen bands + warm golden roll reflection on inner lower tin sheet
            band = x + y
            if 11 <= x <= 24 and 18 <= y <= 20:
                col = cream[5] if (band % 5 in (0, 1)) else coolwhite[4]
            elif band % 7 in (0, 1):
                col = coolwhite[5]
            elif band % 7 in (2, 3):
                col = steel[6]
            elif band % 7 == 4:
                col = steel[4]
            else:
                col = steel[5]
            px(img, x, y, col)

        # Right-mouth edge of lower panel (x = 27..30)
        if x >= 27:
            px(img, x, y_bot_lo, steel[0])
            px(img, x, y_bot_lo - 1, coolwhite[5])

    # Crisp 2px rolled front lip along the lower arm of the wide sideways V: (3,16) -> (27,24)
    for x in range(3, 28):
        yl = y_lo_front(x)
        px(img, x, yl - 1, white[6] if x < 18 else coolwhite[5])
        px(img, x, yl, steel[4] if x < 16 else steel[3])
        px(img, x, yl + 1, steel[0])

    # 5. Horizontal metal baking shelf/rack inside the sideways V (y = 12..17)
    draw.polygon([(7, 17), (26, 17), (29, 12), (10, 12)], fill=hex_to_rgba(steel[3]))
    # Cast shadow directly under the shelf onto the lower reflector
    hline(img, 8, 25, 18, steel[2])
    # Wire grate bars & toasted baking tray detail
    for gx in range(10, 27, 3):
        px(img, gx, 16, steel[1])
        px(img, gx + 1, 15, steel[2])
    # Crisp front shelf bar
    hline(img, 7, 26, 17, steel[5])
    px(img, 26, 17, steel[0])
    # Thin dark iron side support strut at mouth holding shelf level without blocking rolls
    vline(img, 27, 9, 23, steel[0])
    vline(img, 26, 18, 22, steel[2])

    # 6. Golden rolls on the shelf (2 rows in 3/4 depth: 3 back rolls, 3 front rolls)
    draw_golden_roll(img, 14, 13)
    draw_golden_roll(img, 19, 13)
    draw_golden_roll(img, 24, 13)

    draw_golden_roll(img, 12, 15)
    draw_golden_roll(img, 17, 15)
    draw_golden_roll(img, 22, 15)
    # Restore crisp front shelf wire lip right along the bottom of the front rolls
    hline(img, 8, 26, 17, steel[5])
    for rx in (11, 12, 13, 16, 17, 18, 21, 22, 23):
        px(img, rx, 17, orange[0])
    hline(img, 8, 26, 18, steel[1])

    # 7. Upper sloping tin panel (broad 3/4 top surface + crisp upper V-arm front edge)
    # Polygon: front-left (3,15) -> front-right (27,8) -> back-right (30,2) -> back-left (6,9)
    for x in range(3, 31):
        if x < 6:
            yt = int(round(15.0 - 6.0 * (x - 3) / 3.0))
        else:
            yt = y_up_back(x)

        if x <= 27:
            yb = y_up_front(x)
        else:
            yb = int(round(8.0 - 6.0 * (x - 27) / 3.0))

        for y in range(yt, yb + 1):
            # Bright polished tin roof catching direct top-left light with diagonal specular bands
            sheen = x * 2 + y * 3
            if y == yt:
                col = steel[0]
            elif x <= 5 and y == yt + 1:
                col = white[6]
            elif 10 <= sheen % 19 <= 13:
                col = white[6]
            elif 7 <= sheen % 19 <= 9 or 14 <= sheen % 19 <= 15:
                col = coolwhite[5]
            elif sheen % 19 in (0, 1):
                col = steel[4]
            elif sheen % 19 in (2, 3, 18):
                col = steel[5]
            else:
                col = steel[6]
            px(img, x, y, col)

        # Right edge of upper sloping roof (x = 27..30)
        if x >= 27:
            px(img, x, yb, steel[0])
            if yb - 1 > yt:
                px(img, x, yb - 1, coolwhite[5])

    # Crisp 2px rolled front lip along the upper arm of the wide sideways V: (3,15) -> (27,8)
    for x in range(3, 28):
        yu = y_up_front(x)
        px(img, x, yu - 1, white[6] if x < 21 else coolwhite[5])
        px(img, x, yu, steel[0])

    # Left folded tin spine/hinge rounding smoothly between upper and lower V panels (x=2..6)
    px(img, 2, 14, steel[0])
    px(img, 2, 15, steel[0])
    px(img, 2, 16, steel[0])
    px(img, 3, 15, white[6])
    px(img, 3, 16, coolwhite[5])
    px(img, 4, 15, steel[5])
    px(img, 3, 17, steel[0])

    return img


def validate_sprite(img: Image.Image, expected_w: int, expected_h: int, sprite_id: str):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")

    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-leather-bath", 48, 32, make_leather_bath()),
        ("fa-camp-breakfast-bell", 32, 32, make_breakfast_bell()),
        ("fa-camp-reflector-oven", 32, 32, make_reflector_oven()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()