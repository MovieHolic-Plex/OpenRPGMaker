import math
import os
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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def bline(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def stamp_layer_outlined(img, layer_map, outline_color):
    """Stamps a dict of (x, y) -> rgba onto img, converting 4-boundary pixels to outline_color."""
    w, h = img.size
    coords = set(layer_map.keys())
    for (x, y), col in layer_map.items():
        if not (0 <= x < w and 0 <= y < h):
            continue
        is_border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in coords:
                is_border = True
                break
        img.putpixel((x, y), outline_color if is_border else col)


def poly_to_mask(size, pts):
    tmp = Image.new("L", size, 0)
    ImageDraw.Draw(tmp).polygon(pts, fill=255, outline=255)
    w, h = size
    pix = tmp.load()
    out = set()
    for y in range(h):
        for x in range(w):
            if pix[x, y] > 0:
                out.add((x, y))
    return out


# ==============================================================================
# SPRITE 1: fa-garden-sunflower-head (32x16)
# ==============================================================================
def draw_sunflower_head():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    yel = PAL["yellow"]
    org = PAL["orange"]
    wod = PAL["wood"]
    ced = PAL["cedar"]
    fol = PAL["foliage"]
    mos = PAL["moss"]
    soi = PAL["soil"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under left stem stub and tilted flower head
    hline(img, 3, 8, 12, soi[0])
    hline(img, 4, 7, 13, soi[0])
    hline(img, 8, 28, 13, soi[0])
    hline(img, 9, 27, 14, soi[0])
    hline(img, 13, 24, 15, soi[0])
    hline(img, 4, 7, 12, ink[0])
    hline(img, 11, 25, 13, ink[0])
    hline(img, 12, 24, 14, ink[0])

    # 2. Thick stem stub on left-back & fleshy green sepal receptacle propping head at a tilt
    stem_pts = [(1, 8), (3, 6), (9, 6), (15, 9), (15, 13), (8, 12), (2, 11), (1, 10)]
    stem_mask = poly_to_mask((w, h), stem_pts)
    stem_layer = {}
    for (x, y) in stem_mask:
        if y <= 7:
            col = fol[4]
        elif y == 8:
            col = fol[5] if x <= 7 else fol[3]
        elif y == 9:
            col = fol[3]
        elif y == 10:
            col = fol[2]
        else:
            col = fol[1]
        stem_layer[(x, y)] = col
    stamp_layer_outlined(img, stem_layer, fol[0])

    # Cut stem cross-section (pithy olive-green face on left stub end)
    px(img, 2, 8, mos[5])
    px(img, 2, 9, mos[4])
    px(img, 2, 10, mos[3])
    px(img, 3, 8, mos[4])
    px(img, 3, 9, mos[3])
    px(img, 4, 7, fol[5])
    px(img, 5, 7, fol[5])
    px(img, 6, 7, fol[4])
    # Pointed calyx bracts peeking under the flower base
    px(img, 8, 11, fol[3])
    px(img, 9, 11, fol[2])
    px(img, 11, 12, fol[2])
    px(img, 12, 12, fol[1])

    # Helper to draw an individual folded petal polygon with its own yellow[0] outline
    def draw_petal(pts, lit_bias=0):
        mask = poly_to_mask((w, h), pts)
        if not mask:
            return
        xs = [p[0] for p in mask]
        ys = [p[1] for p in mask]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        layer = {}
        for (x, y) in mask:
            rx = (x - min_x) / max(1, (max_x - min_x))
            ry = (y - min_y) / max(1, (max_y - min_y))
            score = (1.0 - rx) * 0.55 + (1.0 - ry) * 0.45 + lit_bias
            if score > 0.78:
                col = yel[5]
            elif score > 0.56:
                col = yel[4]
            elif score > 0.36:
                col = yel[3]
            elif score > 0.20:
                col = org[3]
            else:
                col = yel[2]
            layer[(x, y)] = col
        stamp_layer_outlined(img, layer, yel[0])

    # 3. Back and side ragged folded petals (tilted plane: higher on left, lower on right)
    back_petals = [
        ([(5, 4), (7, 2), (10, 3), (9, 6), (6, 6)], 0.20),
        ([(8, 2), (10, 1), (12, 1), (12, 4), (9, 4)], 0.22),
        ([(12, 2), (14, 0), (16, 1), (16, 4), (13, 4)], 0.18),
        ([(16, 2), (18, 1), (20, 1), (20, 4), (16, 4)], 0.12),
        ([(20, 2), (22, 1), (24, 2), (23, 5), (20, 5)], 0.05),
        ([(23, 3), (26, 2), (28, 3), (26, 6), (23, 6)], 0.00),
        ([(25, 5), (29, 4), (30, 6), (28, 8), (24, 7)], -0.05),
        ([(25, 7), (30, 8), (30, 10), (27, 11), (24, 9)], -0.10),
        ([(5, 6), (8, 5), (10, 7), (9, 9), (5, 8)], 0.12),
    ]
    for pts, bias in back_petals:
        draw_petal(pts, bias)

    # Extra curled highlight tips on upper-left folded petals
    px(img, 10, 2, yel[5])
    px(img, 14, 1, yel[5])
    px(img, 14, 2, yel[5])
    px(img, 18, 2, yel[4])
    px(img, 7, 4, yel[5])
    px(img, 28, 6, yel[4])
    px(img, 28, 9, yel[3])

    # 4. Broad brown seed disc (tilted down toward right: cy shifts +0.14*(x - 17.5))
    disc_cx = 17.6
    disc_rx = 7.6
    disc_ry = 3.5
    disc_layer = {}
    for y in range(2, 13):
        for x in range(9, 27):
            cy_local = 6.6 + 0.15 * (x - disc_cx)
            dx = (x - disc_cx) / disc_rx
            dy = (y - cy_local) / disc_ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                d = math.sqrt(d2)
                checker = (x + y) % 2
                if d > 0.80:
                    # Outer floret ring
                    col = org[2] if (checker == 0 and dy < 0.2) else wod[1]
                elif d < 0.26:
                    # Subtle central seed depression
                    col = wod[2] if checker == 0 else wod[1]
                else:
                    # Domed mature seed bed with top-left illumination & seed stipple
                    light = -dx * 0.55 - dy * 0.65
                    if light > 0.25:
                        col = ced[5] if checker == 0 else wod[4]
                    elif light > -0.10:
                        col = wod[5] if checker == 0 else wod[3]
                    elif light > -0.40:
                        col = wod[4] if checker == 0 else wod[2]
                    else:
                        col = wod[3] if checker == 0 else wod[1]
                disc_layer[(x, y)] = col
    stamp_layer_outlined(img, disc_layer, wod[0])

    # 5. Front ragged & folded gold petals draping and curling over front rim
    front_petals = [
        ([(6, 8), (10, 8), (10, 11), (8, 12), (6, 10)], 0.08),
        ([(10, 9), (14, 9), (14, 12), (12, 13), (10, 12)], 0.04),
        ([(14, 9), (18, 9), (19, 13), (16, 14), (14, 12)], 0.00),
        ([(18, 10), (22, 9), (22, 13), (20, 14), (18, 12)], -0.06),
        ([(22, 9), (26, 9), (27, 12), (24, 13), (22, 11)], -0.10),
    ]
    for pts, bias in front_petals:
        draw_petal(pts, bias)

    # Folded-up petal lips & ragged notches along front fringe
    px(img, 8, 10, yel[5])
    px(img, 9, 9, org[2])
    px(img, 12, 11, yel[5])
    px(img, 11, 10, org[3])
    px(img, 12, 10, org[2])
    px(img, 16, 12, yel[4])
    px(img, 17, 12, yel[4])
    px(img, 16, 10, org[2])
    px(img, 17, 11, org[3])
    px(img, 20, 12, yel[4])
    px(img, 20, 11, org[2])
    px(img, 24, 11, yel[3])
    px(img, 25, 11, org[3])

    # Crisp ragged notch accents at petal gaps
    px(img, 14, 13, soi[0])
    px(img, 10, 12, fol[0])

    return img


# ==============================================================================
# SPRITE 2: fa-garden-red-chard (32x32)
# ==============================================================================
def draw_red_chard():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    fol = PAL["foliage"]
    red = PAL["red"]
    mapl = PAL["maple"]
    soi = PAL["soil"]
    ink = PAL["ink"]

    # 1. Contact shadow & compact earthy root base under the single crown
    hline(img, 10, 21, 29, soi[0])
    hline(img, 11, 20, 30, ink[0])
    hline(img, 9, 10, 30, soi[0])
    hline(img, 21, 22, 30, soi[0])
    for x, col in ((11, soi[1]), (12, soi[3]), (13, soi[2]), (18, soi[2]), (19, soi[1]), (20, soi[1])):
        px(img, x, 28, col)
    px(img, 10, 28, soi[0])
    px(img, 21, 28, soi[0])

    # Helper to sculpt a broad crinkled chard leaf out of overlapping ruffled circles
    def draw_chard_leaf(blobs, rib_pts, veins, light_shift=0.0):
        mask = set()
        for cx, cy, rx, ry in blobs:
            for y in range(int(cy - ry - 1), int(cy + ry + 2)):
                for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                    if 0 <= x < w and 0 <= y < h:
                        dx = (x - cx) / rx
                        dy = (y - cy) / ry
                        if dx * dx + dy * dy <= 1.0:
                            mask.add((x, y))
        if not mask:
            return
        xs = [p[0] for p in mask]
        ys = [p[1] for p in mask]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)

        layer = {}
        for (x, y) in mask:
            nx = (x - min_x) / max(1, max_x - min_x)
            ny = (y - min_y) / max(1, max_y - min_y)
            # 3/4 top plane brightness (upper arch of leaf) + top-left directional light
            base_light = (1.0 - ny) * 0.55 + (1.0 - nx) * 0.35 + light_shift
            # Savoyed crinkle pillow modulation (puckered chard texture)
            pucker = math.sin(x * 1.45 + y * 0.85) * 0.14 + math.cos(y * 1.6 - x * 0.6) * 0.10
            val = base_light + pucker
            if val > 0.84:
                col = fol[6]
            elif val > 0.66:
                col = fol[5]
            elif val > 0.48:
                col = fol[4]
            elif val > 0.30:
                col = fol[3]
            elif val > 0.15:
                col = fol[2]
            else:
                col = fol[1]
            layer[(x, y)] = col

        stamp_layer_outlined(img, layer, fol[0])

        # Lateral scarlet sub-veins inside leaf interior
        interior = {
            p for p in mask
            if all((p[0] + dx, p[1] + dy) in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        }
        for vx0, vy0, vx1, vy1 in veins:
            dx = abs(vx1 - vx0)
            dy = -abs(vy1 - vy0)
            sx = 1 if vx0 < vx1 else -1
            sy = 1 if vy0 < vy1 else -1
            err = dx + dy
            cx_v, cy_v = vx0, vy0
            while True:
                if (cx_v, cy_v) in interior:
                    px(img, cx_v, cy_v, red[3] if cx_v <= (min_x + max_x) // 2 else mapl[3])
                    # Dark crinkle crease directly under lateral vein
                    if (cx_v, cy_v + 1) in interior:
                        px(img, cx_v, cy_v + 1, fol[1])
                if cx_v == vx1 and cy_v == vy1:
                    break
                e2 = 2 * err
                if e2 >= dy:
                    err += dy
                    cx_v += sx
                if e2 <= dx:
                    err += dx
                    cy_v += sy

        # Thick scarlet midrib tapering from base of blade toward tip
        n_rib = len(rib_pts)
        for idx, (rx_p, ry_p, thick) in enumerate(rib_pts):
            if thick >= 2:
                if (rx_p - 1, ry_p) in interior or ry_p >= max_y - 1:
                    px(img, rx_p - 1, ry_p, red[5] if idx > n_rib // 3 else red[4])
                px(img, rx_p, ry_p, red[3])
                if thick >= 3 and ((rx_p + 1, ry_p) in interior or ry_p >= max_y - 1):
                    px(img, rx_p + 1, ry_p, red[1])
            else:
                if (rx_p, ry_p) in interior:
                    px(img, rx_p, ry_p, red[4])

    # 2. Five broad crinkled leaves arranged in 3/4 view around the crown:

    # Leaf 1: Back-left flaring leaf (x: 2..12, y: 3..18)
    draw_chard_leaf(
        blobs=[
            (6.0, 6.0, 3.3, 2.8),
            (7.5, 9.0, 4.2, 3.2),
            (5.5, 10.5, 3.2, 2.8),
            (8.5, 13.0, 3.6, 3.0),
            (9.5, 16.0, 2.6, 2.3),
        ],
        rib_pts=[
            (10, 17, 2), (9, 16, 2), (9, 15, 2), (8, 14, 2), (8, 13, 2),
            (8, 12, 2), (7, 11, 2), (7, 10, 2), (7, 9, 1), (6, 8, 1), (6, 7, 1), (5, 6, 1),
        ],
        veins=[(7, 13, 4, 11), (8, 12, 10, 9), (7, 10, 4, 8), (6, 8, 8, 6)],
        light_shift=0.06,
    )

    # Leaf 2: Back-right flaring leaf (x: 19..29, y: 3..18)
    draw_chard_leaf(
        blobs=[
            (25.0, 6.0, 3.3, 2.8),
            (23.5, 9.0, 4.2, 3.2),
            (25.5, 10.5, 3.2, 2.8),
            (22.5, 13.0, 3.6, 3.0),
            (21.5, 16.0, 2.6, 2.3),
        ],
        rib_pts=[
            (21, 17, 2), (22, 16, 2), (22, 15, 2), (23, 14, 2), (23, 13, 2),
            (23, 12, 2), (24, 11, 2), (24, 10, 2), (24, 9, 1), (25, 8, 1), (25, 7, 1), (26, 6, 1),
        ],
        veins=[(23, 13, 27, 11), (23, 12, 21, 9), (24, 10, 27, 8), (25, 8, 23, 6)],
        light_shift=-0.06,
    )

    # Leaf 3: Tall center-top leaf arching slightly forward (x: 11..20, y: 1..18)
    draw_chard_leaf(
        blobs=[
            (15.5, 4.0, 3.6, 2.8),
            (13.8, 7.0, 3.2, 3.0),
            (17.2, 7.0, 3.2, 3.0),
            (15.5, 10.5, 4.3, 3.4),
            (15.5, 14.5, 3.2, 2.8),
            (15.5, 17.0, 2.2, 1.8),
        ],
        rib_pts=[
            (16, 17, 3), (16, 16, 3), (16, 15, 2), (16, 14, 2), (16, 13, 2),
            (16, 12, 2), (16, 11, 2), (16, 10, 2), (16, 9, 2), (15, 8, 1),
            (15, 7, 1), (15, 6, 1), (15, 5, 1), (15, 4, 1),
        ],
        veins=[(15, 13, 12, 11), (16, 13, 19, 11), (15, 10, 12, 7), (16, 10, 19, 7), (15, 7, 13, 4)],
        light_shift=0.05,
    )

    # Leaf 4: Front-left broad outward-arching leaf (x: 1..11, y: 12..23)
    draw_chard_leaf(
        blobs=[
            (3.8, 15.0, 2.8, 2.5),
            (5.5, 17.5, 4.0, 3.0),
            (3.5, 19.0, 2.6, 2.3),
            (7.8, 19.5, 3.2, 2.6),
            (9.5, 21.0, 2.2, 1.8),
        ],
        rib_pts=[
            (10, 21, 2), (9, 20, 2), (8, 19, 2), (7, 18, 2),
            (6, 17, 2), (5, 16, 1), (4, 15, 1), (3, 15, 1),
        ],
        veins=[(8, 19, 6, 21), (7, 18, 8, 15), (6, 17, 3, 18), (5, 16, 5, 14)],
        light_shift=0.02,
    )

    # Leaf 5: Front-right broad outward-arching leaf (x: 20..30, y: 12..23)
    draw_chard_leaf(
        blobs=[
            (27.2, 15.0, 2.8, 2.5),
            (25.5, 17.5, 4.0, 3.0),
            (27.5, 19.0, 2.6, 2.3),
            (23.2, 19.5, 3.2, 2.6),
            (21.5, 21.0, 2.2, 1.8),
        ],
        rib_pts=[
            (22, 21, 2), (23, 20, 2), (24, 19, 2), (25, 18, 2),
            (25, 17, 2), (26, 16, 1), (27, 15, 1), (28, 15, 1),
        ],
        veins=[(23, 19, 25, 21), (24, 18, 23, 15), (25, 17, 28, 18), (26, 16, 26, 14)],
        light_shift=-0.08,
    )

    # 3. Five exposed thick red stalks converging cleanly into one basal crown (y: 17..28)
    def draw_stalk_band(points_center):
        for (cx_s, y_s) in points_center:
            px(img, cx_s - 2, y_s, mapl[0])
            px(img, cx_s - 1, y_s, red[5] if y_s < 25 else red[4])
            px(img, cx_s, y_s, red[3])
            px(img, cx_s + 1, y_s, red[1])
            px(img, cx_s + 2, y_s, mapl[0])

    # Back-left stalk (Leaf 1) -> crown
    draw_stalk_band([(10, 18), (11, 19), (11, 20), (12, 21), (12, 22), (13, 23), (13, 24), (14, 25), (14, 26)])
    # Back-right stalk (Leaf 2) -> crown
    draw_stalk_band([(21, 18), (20, 19), (20, 20), (19, 21), (19, 22), (18, 23), (18, 24), (17, 25), (17, 26)])
    # Center stalk (Leaf 3) -> straight down middle of crown
    draw_stalk_band([(16, 18), (16, 19), (16, 20), (16, 21), (16, 22), (16, 23), (16, 24), (16, 25), (16, 26), (16, 27)])
    # Front-left outer stalk (Leaf 4) curving into left of crown
    for cx_s, y_s in [(10, 21), (10, 22), (11, 23), (11, 24), (12, 25), (13, 26), (13, 27), (14, 28)]:
        px(img, cx_s - 1, y_s, mapl[0])
        px(img, cx_s, y_s, red[5] if y_s < 26 else red[4])
        px(img, cx_s + 1, y_s, red[3])
        px(img, cx_s + 2, y_s, mapl[1])
    # Front-right outer stalk (Leaf 5) curving into right of crown
    for cx_s, y_s in [(21, 21), (21, 22), (20, 23), (20, 24), (19, 25), (18, 26), (18, 27), (17, 28)]:
        px(img, cx_s - 2, y_s, mapl[1])
        px(img, cx_s - 1, y_s, red[3])
        px(img, cx_s, y_s, red[2])
        px(img, cx_s + 1, y_s, mapl[0])

    # Unified basal crown collar at y=27..29
    hline(img, 12, 19, 28, red[2])
    px(img, 12, 28, mapl[0])
    px(img, 19, 28, mapl[0])
    px(img, 13, 28, red[4])
    px(img, 15, 28, red[4])
    px(img, 16, 28, red[3])
    px(img, 17, 28, red[1])
    hline(img, 13, 18, 29, mapl[0])

    return img


# ==============================================================================
# SPRITE 3: fa-garden-pattypan-squash (32x32)
# ==============================================================================
def draw_pattypan_squash():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    yel = PAL["yellow"]
    org = PAL["orange"]
    fol = PAL["foliage"]
    mos = PAL["moss"]
    soi = PAL["soil"]
    ink = PAL["ink"]

    # 1. Ground soil patch in center-bottom where short stems meet + squash contact shadows
    soil_layer = {}
    for y in range(20, 30):
        for x in range(10, 22):
            dx = (x - 15.5) / 5.8
            dy = (y - 24.8) / 4.2
            if dx * dx + dy * dy <= 1.0:
                checker = (x * 3 + y * 5) % 4
                if dy < -0.25:
                    col = soi[4] if checker == 0 else soi[3]
                elif dy < 0.25:
                    col = soi[3] if checker < 2 else soi[2]
                else:
                    col = soi[2] if checker == 0 else soi[1]
                soil_layer[(x, y)] = col
    stamp_layer_outlined(img, soil_layer, soi[0])

    # Contact shadows under left & right squash
    hline(img, 3, 13, 26, soi[0])
    hline(img, 5, 11, 27, ink[0])
    hline(img, 18, 29, 27, soi[0])
    hline(img, 20, 27, 28, ink[0])

    # 2. Central leaf stalk rising from the soil behind the stem junction
    for y in range(11, 23):
        px(img, 14, y, fol[0])
        px(img, 15, y, fol[4] if y < 18 else fol[3])
        px(img, 16, y, fol[2])
        px(img, 17, y, fol[0])

    # 3. Helper to draw a flattened yellow pattypan squash with 8 scalloped rim lobes in 3/4 view
    def draw_one_pattypan(cx, cy, rx, ry):
        n_lobes = 8
        lobe_centers = []
        for i in range(n_lobes):
            ang = i * (2.0 * math.pi / n_lobes)
            lx = cx + (rx - 2.1) * math.cos(ang)
            ly = cy + (ry - 1.5) * math.sin(ang)
            lobe_centers.append((lx, ly, ang))

        # Top scalloped saucer plane + 2px vertical front thickness skirt
        top_mask = set()
        skirt_mask = set()
        for y in range(int(cy - ry - 3), int(cy + ry + 5)):
            for x in range(int(cx - rx - 3), int(cx + rx + 4)):
                if not (0 <= x < w and 0 <= y < h):
                    continue
                # Core disc
                in_top = ((x - cx) / (rx - 1.2)) ** 2 + ((y - cy) / (ry - 0.8)) ** 2 <= 1.0
                if not in_top:
                    for lx, ly, _ in lobe_centers:
                        if ((x - lx) / 2.25) ** 2 + ((y - ly) / 1.55) ** 2 <= 1.0:
                            in_top = True
                            break
                if in_top:
                    top_mask.add((x, y))

        # Extrude front skirt 2px downward for flattened 3/4 saucer thickness
        for (x, y) in list(top_mask):
            if y >= cy - 0.5:
                skirt_mask.add((x, y + 1))
                if y >= cy + 0.5:
                    skirt_mask.add((x, y + 2))

        full_mask = top_mask | skirt_mask
        squash_layer = {}

        for (x, y) in full_mask:
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if (x, y) not in top_mask:
                # Front vertical scalloped edge face
                squash_layer[(x, y)] = yel[2] if dx < -0.15 else (org[2] if dx < 0.35 else yel[1])
            else:
                # Central domed cap vs flared scalloped outer skirt
                cap_d2 = ((x - cx) / 3.3) ** 2 + ((y - (cy - 0.6)) / 2.0) ** 2
                if cap_d2 <= 0.78:
                    light = -dx * 0.6 - (y - (cy - 0.6)) / 2.0 * 0.6
                    squash_layer[(x, y)] = yel[5] if light > 0.10 else (yel[4] if light > -0.35 else yel[3])
                elif cap_d2 <= 1.18:
                    # Ring furrow around central dome
                    squash_layer[(x, y)] = yel[3] if (dx + dy) < -0.2 else org[3]
                else:
                    light = -dx * 0.55 - dy * 0.55
                    if light > 0.25:
                        squash_layer[(x, y)] = yel[5]
                    elif light > -0.15:
                        squash_layer[(x, y)] = yel[4]
                    elif light > -0.45:
                        squash_layer[(x, y)] = yel[3]
                    else:
                        squash_layer[(x, y)] = org[3]

        stamp_layer_outlined(img, squash_layer, yel[0])

        # Carve radial scallop creases between the 8 lobes & vertical skirt grooves
        interior = {
            p for p in full_mask
            if all((p[0] + ox, p[1] + oy) in full_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        }
        for i in range(n_lobes):
            notch_ang = (i + 0.5) * (2.0 * math.pi / n_lobes)
            for step in (0.52, 0.72, 0.90):
                gx = int(round(cx + (rx - 0.8) * step * math.cos(notch_ang)))
                gy = int(round(cy + (ry - 0.4) * step * math.sin(notch_ang)))
                if (gx, gy) in interior:
                    px(img, gx, gy, org[3] if gx < cx else org[2])
            # Vertical scallop crease on front skirt below front notches
            if math.sin(notch_ang) > 0.25:
                nx_s = int(round(cx + (rx - 1.1) * math.cos(notch_ang)))
                ny_s = int(round(cy + (ry - 0.6) * math.sin(notch_ang)))
                for sy in range(ny_s, ny_s + 3):
                    if (nx_s, sy) in interior:
                        px(img, nx_s, sy, org[2] if nx_s < cx else yel[1])

    # Left flattened pattypan squash & Right flattened pattypan squash
    draw_one_pattypan(7.5, 19.5, 6.6, 4.1)
    draw_one_pattypan(23.5, 20.5, 6.6, 4.2)

    # 4. Two short green stems arching from the two squash and meeting at the soil (15..16, 23)
    # Left squash calyx button & short stem -> (15, 23)
    px(img, 9, 18, fol[0])
    px(img, 10, 17, fol[0])
    px(img, 10, 18, mos[4])
    px(img, 10, 19, fol[2])
    left_stem = [(11, 18), (12, 19), (13, 20), (14, 21), (14, 22), (15, 23)]
    for sx, sy in left_stem:
        px(img, sx, sy - 1, fol[0])
        px(img, sx, sy, mos[4] if sx < 14 else fol[4])
        px(img, sx - 1, sy + 1, fol[0])
        px(img, sx, sy + 1, fol[2])

    # Right squash calyx button & short stem -> (16, 23) meeting left stem at soil
    px(img, 22, 19, fol[0])
    px(img, 21, 18, fol[0])
    px(img, 21, 19, mos[4])
    px(img, 21, 20, fol[2])
    right_stem = [(20, 19), (19, 20), (18, 21), (17, 22), (16, 23)]
    for sx, sy in right_stem:
        px(img, sx, sy - 1, fol[0])
        px(img, sx, sy, fol[4] if sx > 18 else fol[3])
        px(img, sx, sy + 1, fol[1])
        px(img, sx + 1, sy + 1, fol[0])

    # Stem meeting knot nestled directly into the soil patch
    px(img, 15, 23, fol[3])
    px(img, 16, 23, fol[2])
    px(img, 14, 23, fol[0])
    px(img, 17, 23, fol[0])
    px(img, 15, 24, soi[1])
    px(img, 16, 24, soi[1])
    px(img, 14, 24, soi[3])
    px(img, 17, 24, soi[2])

    # 5. Single broad green squash leaf arching overhead (x: 3..28, y: 1..16)
    # Cast shadow on back rim of both squash right beneath the overhanging leaf lobes
    for x in range(4, 12):
        for y in range(15, 17):
            if img.getpixel((x, y))[3] == 255 and img.getpixel((x, y)) != yel[0]:
                px(img, x, y, org[2])
    for x in range(20, 28):
        for y in range(16, 18):
            if img.getpixel((x, y))[3] == 255 and img.getpixel((x, y)) != yel[0]:
                px(img, x, y, org[1])

    leaf_blobs = [
        (15.5, 5.5, 6.2, 4.2),   # Broad upper central canopy dome
        (10.5, 7.0, 5.2, 4.0),   # Upper-left swell
        (20.5, 7.5, 5.2, 4.0),   # Upper-right swell
        (6.8, 10.8, 4.0, 3.6),   # Drooping front-left squash leaf lobe
        (24.2, 11.5, 4.0, 3.8),  # Drooping front-right squash leaf lobe
        (11.5, 10.5, 3.5, 2.8),  # Left-of-sinus bridge
        (19.5, 11.0, 3.5, 2.8),  # Right-of-sinus bridge
    ]
    leaf_mask = set()
    for lx, ly, lrx, lry in leaf_blobs:
        for y in range(1, 18):
            for x in range(2, 30):
                if ((x - lx) / lrx) ** 2 + ((y - ly) / lry) ** 2 <= 1.0:
                    leaf_mask.add((x, y))
    # Carve clean cordate sinus notch at bottom-center (15..16, 12..16) so stem junction below stays clear
    for y in range(12, 18):
        half_gap = (y - 11) * 0.9
        for x in range(int(15.5 - half_gap), int(15.5 + half_gap) + 1):
            leaf_mask.discard((x, y))

    leaf_layer = {}
    for (x, y) in leaf_mask:
        nx = (x - 3) / 25.0
        ny = (y - 1) / 15.0
        # Broad 3/4 top plane (upper 60% well-lit from top-left, drooping front lobes shaded)
        light = (1.0 - ny) * 0.60 + (1.0 - nx) * 0.40 + math.sin(x * 0.9 + y * 0.7) * 0.06
        if light > 0.78:
            col = fol[6]
        elif light > 0.60:
            col = fol[5]
        elif light > 0.42:
            col = fol[4]
        elif light > 0.25:
            col = fol[3]
        elif light > 0.12:
            col = fol[2]
        else:
            col = fol[1]
        leaf_layer[(x, y)] = col

    stamp_layer_outlined(img, leaf_layer, fol[0])

    # Palmate squash leaf veins radiating from sinus hub (15, 10)
    leaf_interior = {
        p for p in leaf_mask
        if all((p[0] + ox, p[1] + oy) in leaf_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
    }
    palmate_veins = [
        (15, 10, 15, 3, mos[5]),
        (15, 10, 9, 5, mos[4]),
        (15, 10, 6, 12, mos[4]),
        (16, 10, 22, 6, fol[5]),
        (16, 10, 25, 13, fol[4]),
        (11, 7, 7, 7, mos[4]),
        (20, 8, 24, 8, fol[4]),
    ]
    for x0, y0, x1, y1, vcol in palmate_veins:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        vx, vy = x0, y0
        while True:
            if (vx, vy) in leaf_interior:
                px(img, vx, vy, vcol)
                if (vx, vy + 1) in leaf_interior and vy > 4:
                    px(img, vx, vy + 1, fol[2])
            if vx == x1 and vy == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                vx += sx
            if e2 <= dx:
                err += dx
                vy += sy

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in locked palette")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely blank")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-sunflower-head", (32, 16), draw_sunflower_head()),
        ("fa-garden-red-chard", (32, 32), draw_red_chard()),
        ("fa-garden-pattypan-squash", (32, 32), draw_pattypan_squash()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()