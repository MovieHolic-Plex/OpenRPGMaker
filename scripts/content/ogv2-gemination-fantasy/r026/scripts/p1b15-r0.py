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

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
VALID_RGBS: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def bresenham(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    pts: list[tuple[int, int]] = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


def polyline_pixels(points: list[tuple[int, int]]) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for i in range(len(points) - 1):
        seg = bresenham(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1])
        if out and seg:
            out.extend(seg[1:])
        else:
            out.extend(seg)
    return out


def composite(dst: Image.Image, src: Image.Image) -> None:
    w, h = dst.size
    for y in range(h):
        for x in range(w):
            c = src.getpixel((x, y))
            if c[3] == 255:
                dst.putpixel((x, y), c)


def make_leaf_layer(
    size: tuple[int, int],
    poly: list[tuple[int, int]],
    cutouts: list[list[tuple[int, int]]],
    midrib: list[tuple[int, int]],
    shade_fn,
    vein_Offsets: list[tuple[tuple[int, int], tuple[int, int], tuple[int, int, int, int]]],
    midrib_colors: list[tuple[int, int, int, int]],
    outline_color: tuple[int, int, int, int],
) -> Image.Image:
    w, h = size
    mask_img = Image.new("RGBA", size, TRANSPARENT)
    mdraw = ImageDraw.Draw(mask_img)
    mdraw.polygon(poly, fill=(255, 255, 255, 255))
    for cut in cutouts:
        mdraw.polygon(cut, fill=TRANSPARENT)

    inside: set[tuple[int, int]] = set()
    for y in range(h):
        for x in range(w):
            if mask_img.getpixel((x, y))[3] == 255:
                inside.add((x, y))

    border: set[tuple[int, int]] = set()
    for (x, y) in inside:
        if (
            x == 0
            or x == w - 1
            or y == 0
            or y == h - 1
            or (x - 1, y) not in inside
            or (x + 1, y) not in inside
            or (x, y - 1) not in inside
            or (x, y + 1) not in inside
        ):
            border.add((x, y))

    interior = inside - border
    layer = Image.new("RGBA", size, TRANSPARENT)

    for (x, y) in interior:
        layer.putpixel((x, y), shade_fn(x, y))

    for p0, p1, vcol in vein_Offsets:
        for (vx, vy) in bresenham(p0[0], p0[1], p1[0], p1[1]):
            if (vx, vy) in interior:
                layer.putpixel((vx, vy), vcol)

    rib_pts = polyline_pixels(midrib)
    n_rib = max(1, len(rib_pts))
    for idx, (rx, ry) in enumerate(rib_pts):
        if (rx, ry) in interior:
            c_idx = min(len(midrib_colors) - 1, (idx * len(midrib_colors)) // n_rib)
            layer.putpixel((rx, ry), midrib_colors[c_idx])

    for (x, y) in border:
        layer.putpixel((x, y), outline_color)

    return layer


def draw_wild_banana_sucker() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    fol = PAL["foliage"]
    straw = PAL["straw"]
    moss = PAL["moss"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    soil = PAL["soil"]

    # 1. Soft opaque contact shadow under pseudostem and drooping right blade
    hspan(img, 11, 19, 42, fol[0])
    hspan(img, 9, 21, 43, fol[0])
    hspan(img, 11, 19, 43, soil[0])
    hspan(img, 8, 22, 44, fol[0])
    hspan(img, 10, 19, 44, soil[0])
    hspan(img, 10, 20, 45, fol[0])
    hspan(img, 12, 17, 45, soil[0])
    # Contact shadow under low drooping split leaf tip
    hspan(img, 23, 28, 44, fol[0])
    hspan(img, 24, 27, 45, fol[0])

    # 2. Back-left broad banana leaf (3/4 arched top plane)
    bl_poly = [
        (15, 24), (14, 18), (11, 12), (8, 9), (4, 8),
        (1, 11), (1, 16), (4, 19), (8, 20), (11, 22), (14, 25),
    ]
    bl_cut = [[(6, 20), (7, 17), (8, 20)]]
    bl_rib = [(14, 23), (11, 18), (8, 14), (5, 12), (2, 13)]

    def shade_bl(x: int, y: int) -> tuple[int, int, int, int]:
        rib_y = 12 + max(0, (x - 4)) * 0.9
        if y < rib_y - 1.2:
            if x <= 9 and y <= 11:
                return fol[6]
            return fol[5]
        if y <= rib_y + 0.8:
            return fol[4]
        if x >= 10 or y >= 18:
            return fol[2]
        return fol[3]

    bl_veins = [
        ((10, 17), (11, 13), fol[6]),
        ((8, 14), (9, 10), fol[6]),
        ((5, 12), (6, 9), fol[6]),
        ((9, 16), (7, 18), fol[2]),
        ((6, 13), (4, 17), fol[2]),
    ]
    composite(
        img,
        make_leaf_layer(
            (w, h), bl_poly, bl_cut, bl_rib, shade_bl,
            bl_veins, [straw[4], fol[6], fol[5]], fol[0]
        ),
    )

    # 3. Back-right broad banana leaf
    br_poly = [
        (16, 24), (18, 17), (21, 12), (25, 8), (28, 8),
        (30, 11), (30, 17), (27, 20), (23, 21), (19, 23), (17, 25),
    ]
    br_cut = [[(24, 21), (25, 17), (26, 21)]]
    br_rib = [(17, 23), (20, 18), (23, 14), (26, 12), (29, 13)]

    def shade_br(x: int, y: int) -> tuple[int, int, int, int]:
        rib_y = 12 + max(0, (26 - x)) * 1.0
        if y < rib_y - 1.0:
            if 20 <= x <= 26 and y <= 11:
                return fol[5]
            return fol[4]
        if y <= rib_y + 0.8:
            return fol[3]
        if x >= 26 or y >= 18:
            return fol[1]
        return fol[2]

    br_veins = [
        ((20, 17), (19, 14), fol[5]),
        ((23, 14), (22, 10), fol[5]),
        ((26, 12), (25, 9), fol[5]),
        ((22, 16), (23, 19), fol[1]),
        ((26, 13), (28, 17), fol[1]),
    ]
    composite(
        img,
        make_leaf_layer(
            (w, h), br_poly, br_cut, br_rib, shade_br,
            br_veins, [straw[3], fol[5], fol[4]], fol[0]
        ),
    )

    # 4. Upright rolled leaf ("cigar leaf") rising from the crown
    px(img, 15, 1, fol[0])
    for y in range(2, 4):
        px(img, 14, y, fol[0])
        px(img, 15, y, fol[6])
        px(img, 16, y, fol[0])
    for y in range(4, 8):
        px(img, 14, y, fol[0])
        px(img, 15, y, fol[6])
        px(img, 16, y, fol[4])
        px(img, 17, y, fol[0])
    for y in range(8, 17):
        px(img, 13, y, fol[0])
        px(img, 14, y, fol[6])
        px(img, 15, y, fol[5])
        px(img, 16, y, fol[3])
        px(img, 17, y, fol[0])
    for y in range(17, 26):
        px(img, 14, y, fol[0])
        px(img, 15, y, fol[5])
        px(img, 16, y, fol[4])
        px(img, 17, y, fol[2])
        px(img, 18, y, fol[0])
    # Spiral furl seam along the rolled leaf
    for sx, sy in [(15, 6), (16, 7), (14, 11), (15, 12), (16, 13), (15, 18), (16, 19), (17, 20)]:
        px(img, sx, sy, fol[2])

    # 5. Short layered trunk (pseudostem) with overlapping leaf sheaths
    for y in range(25, 44):
        if y <= 29:
            x_l, x_r = 13, 18
        elif y <= 37:
            x_l, x_r = 12, 18
        else:
            x_l, x_r = 11, 19

        out_c = moss[0] if y <= 31 else (straw[0] if y <= 37 else wood[0])
        px(img, x_l, y, out_c)
        px(img, x_r, y, out_c)

        for x in range(x_l + 1, x_r):
            rel = (x - (x_l + 1)) / max(1, (x_r - x_l - 2))
            if y <= 30:
                c = moss[4] if rel < 0.35 else (moss[3] if rel < 0.7 else moss[2])
            elif y <= 37:
                c = straw[4] if rel < 0.3 else (straw[3] if rel < 0.65 else straw[1])
            else:
                c = cedar[4] if rel < 0.3 else (wood[4] if rel < 0.6 else wood[2])
            px(img, x, y, c)

    # Bottom outline and rootlet toes of trunk
    hspan(img, 12, 18, 43, wood[0])
    for rx, ry, rc in [
        (11, 42, wood[3]), (12, 42, cedar[3]), (17, 42, wood[1]), (18, 42, wood[1]),
        (10, 43, wood[0]), (11, 43, wood[2]), (19, 43, wood[0]), (14, 44, wood[0]),
    ]:
        px(img, rx, ry, rc)

    # Diagonal overlapping V-sheath clasp lines on pseudostem
    for sx, sy, sc in [
        (14, 28, moss[1]), (15, 29, moss[1]), (16, 30, moss[0]), (17, 29, moss[1]),
        (13, 32, straw[1]), (14, 33, straw[1]), (15, 34, straw[0]), (16, 33, straw[1]), (17, 32, straw[0]),
        (13, 37, wood[2]), (14, 38, wood[2]), (15, 39, wood[1]), (16, 38, wood[1]), (17, 37, wood[0]),
        (12, 40, wood[3]), (13, 41, wood[2]), (16, 41, wood[1]),
    ]:
        px(img, sx, sy, sc)

    # 6. Front-left broad banana leaf arching out and downward
    fl_poly = [
        (15, 25), (11, 22), (6, 22), (2, 25), (1, 30),
        (2, 36), (5, 35), (8, 32), (11, 29), (14, 28),
    ]
    fl_rib = [(14, 26), (10, 25), (6, 26), (4, 29), (3, 34)]

    def shade_fl(x: int, y: int) -> tuple[int, int, int, int]:
        if y <= 25 and x >= 5:
            return fol[6]
        if y <= 27 and x >= 3:
            return fol[5]
        if y <= 30:
            return fol[4] if x <= 8 else fol[3]
        if y <= 33:
            return fol[3]
        return fol[2]

    fl_veins = [
        ((10, 24), (9, 23), fol[6]),
        ((7, 25), (5, 23), fol[6]),
        ((5, 28), (2, 27), fol[5]),
        ((9, 26), (10, 28), fol[2]),
        ((6, 27), (7, 31), fol[2]),
        ((4, 30), (5, 33), fol[1]),
    ]
    composite(
        img,
        make_leaf_layer(
            (w, h), fl_poly, [], fl_rib, shade_fl,
            fl_veins, [straw[4], fol[6], fol[5], fol[4]], fol[0]
        ),
    )

    # 7. Drooping front blade with a deep V-split cutting to the midrib
    fr_poly = [
        (16, 25), (20, 23), (25, 24), (29, 28), (30, 34),
        (29, 40), (26, 43), (22, 42), (19, 38), (17, 32), (16, 28),
    ]
    # Deep triangular split tearing from lower-left front margin right up to near the midrib
    fr_split = [[(16, 35), (24, 32), (20, 40), (16, 38)]]
    fr_rib = [(17, 26), (20, 26), (23, 28), (25, 32), (26, 37), (26, 41)]

    def shade_fr(x: int, y: int) -> tuple[int, int, int, int]:
        if y <= 26 and x <= 24:
            return fol[6]
        if y <= 29:
            return fol[5] if x <= 25 else fol[4]
        if y <= 34:
            return fol[4] if x <= 25 else fol[3]
        if y <= 39:
            return fol[3] if x <= 25 else fol[2]
        return fol[2] if x <= 25 else fol[1]

    fr_veins = [
        ((21, 25), (23, 24), fol[6]),
        ((24, 28), (27, 27), fol[5]),
        ((26, 32), (29, 32), fol[4]),
        ((27, 36), (29, 37), fol[2]),
        ((21, 27), (18, 30), fol[3]),
        ((23, 30), (19, 33), fol[3]),
        ((25, 36), (22, 39), fol[2]),
    ]
    composite(
        img,
        make_leaf_layer(
            (w, h), fr_poly, fr_split, fr_rib, shade_fr,
            fr_veins, [straw[4], fol[6], fol[5], fol[4]], fol[0]
        ),
    )

    return img


def draw_wild_acorn_sprout() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    dw = PAL["darkwood"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    fw = PAL["floorwood"]
    straw = PAL["straw"]
    soil = PAL["soil"]
    fol = PAL["foliage"]

    # 1. Ground contact shadow
    hspan(img, 3, 17, 13, dw[0])
    hspan(img, 4, 16, 14, dw[0])
    hspan(img, 17, 22, 14, soil[0])
    hspan(img, 23, 28, 14, fol[0])

    # 2. Chestnut-brown acorn nut lying on its side (3/4 top-down volume)
    nut_spans = {
        4: (9, 14),
        5: (8, 16),
        6: (8, 17),
        7: (8, 18),
        8: (8, 19),
        9: (8, 19),
        10: (8, 18),
        11: (8, 17),
        12: (8, 16),
        13: (9, 14),
    }
    for y, (xl, xr) in nut_spans.items():
        for x in range(xl, xr + 1):
            is_border = (
                y in (4, 13)
                or x == xl
                or x == xr
                or (y - 1 in nut_spans and (x < nut_spans[y - 1][0] or x > nut_spans[y - 1][1]))
                or (y + 1 in nut_spans and (x < nut_spans[y + 1][0] or x > nut_spans[y + 1][1]))
            )
            if is_border:
                px(img, x, y, wood[0])
            else:
                if y == 5:
                    c = fw[4] if x <= 14 else fw[3]
                elif y == 6:
                    c = fw[5] if 10 <= x <= 14 else fw[4]
                elif y == 7:
                    c = fw[4] if x <= 13 else fw[3]
                elif y == 8:
                    c = fw[3] if x <= 15 else straw[4]
                elif y == 9:
                    c = fw[2] if x <= 15 else straw[3]
                elif y == 10:
                    c = fw[2] if x <= 12 else fw[1]
                elif y == 11:
                    c = fw[1] if x <= 13 else wood[1]
                else:
                    c = wood[1]
                px(img, x, y, c)

    # Longitudinal wood-grain subtle highlight & split crack at the acorn apex
    px(img, 11, 5, cedar[5])
    px(img, 12, 5, cedar[5])
    for cx, cy in [(15, 8), (16, 8), (17, 7), (16, 9), (17, 10)]:
        px(img, cx, cy, wood[0])
    px(img, 17, 8, straw[4])
    px(img, 18, 8, straw[4])
    px(img, 17, 9, straw[3])

    # 3. Rough scaly cap (cupule) still attached on the left with short stem stub
    for sx, sy, sc in [
        (1, 7, dw[0]), (2, 7, dw[0]),
        (1, 8, dw[0]), (2, 8, wood[3]),
        (1, 9, dw[0]), (2, 9, dw[0]),
    ]:
        px(img, sx, sy, sc)

    cap_spans = {
        3: (5, 8),
        4: (4, 9),
        5: (3, 9),
        6: (3, 10),
        7: (3, 10),
        8: (3, 10),
        9: (3, 10),
        10: (3, 10),
        11: (3, 9),
        12: (4, 9),
        13: (5, 8),
    }
    for y, (xl, xr) in cap_spans.items():
        for x in range(xl, xr + 1):
            is_border = (
                y in (3, 13)
                or x == xl
                or x == xr
                or (y - 1 in cap_spans and (x < cap_spans[y - 1][0] or x > cap_spans[y - 1][1]))
                or (y + 1 in cap_spans and (x < cap_spans[y + 1][0] or x > cap_spans[y + 1][1]))
            )
            if is_border:
                px(img, x, y, dw[0])
            else:
                # Bumpy cross-hatched scale texture lit from top-left
                checker = (x + y) % 2 == 0
                if y <= 6:
                    c = cedar[4] if checker else wood[3]
                elif y <= 9:
                    c = wood[4] if checker else dw[3]
                else:
                    c = wood[2] if checker else dw[1]
                px(img, x, y, c)

    # Cast shadow of cap rim onto nut shoulder
    for y in range(6, 11):
        px(img, 11, y, fw[2] if y <= 7 else fw[1])

    # 4. Short emerging sprout: taproot dipping into ground + tender green stem
    for rx, ry, rc in [
        (18, 10, soil[0]), (19, 10, straw[3]), (20, 10, soil[0]),
        (18, 11, soil[0]), (19, 11, straw[3]), (20, 11, straw[2]), (21, 11, soil[0]),
        (19, 12, soil[0]), (20, 12, straw[2]), (21, 12, soil[0]),
        (19, 13, soil[0]), (20, 13, soil[3]), (21, 13, soil[0]),
    ]:
        px(img, rx, ry, rc)

    # Young shoot stem rising to bear the two oak leaves
    for sx, sy, sc in [
        (18, 7, fol[0]), (19, 7, fol[6]), (20, 7, fol[4]),
        (18, 8, straw[4]), (19, 8, fol[5]), (20, 8, fol[4]),
        (18, 9, straw[3]), (19, 9, fol[3]), (20, 9, fol[0]),
        (19, 6, fol[0]), (20, 6, fol[5]), (21, 6, fol[0]),
    ]:
        px(img, sx, sy, sc)

    # 5. Upper lobed oak leaf (explicit pixel grid for crisp scalloped lobes at 1x)
    # Legend: '0'=fol[0], '2'=fol[2], '3'=fol[3], '4'=fol[4], '5'=fol[5], '6'=fol[6]
    leaf1_x0, leaf1_y0 = 17, 0
    leaf1_rows = [
        "....000.00.",
        ".00.0600060",
        "05505655650",
        "0565656640.",
        ".046544540.",
        "..04400330.",
        "...00..00..",
    ]
    cmap = {"0": fol[0], "2": fol[2], "3": fol[3], "4": fol[4], "5": fol[5], "6": fol[6]}
    for dy, row in enumerate(leaf1_rows):
        for dx, ch in enumerate(row):
            if ch in cmap:
                px(img, leaf1_x0 + dx, leaf1_y0 + dy, cmap[ch])

    # 6. Lower-right lobed oak leaf (distinct scalloped oak lobes in 3/4 view)
    leaf2_x0, leaf2_y0 = 20, 6
    leaf2_rows = [
        "..00.000...",
        ".05500550..",
        "0554555400.",
        "06654544550",
        ".0466446650",
        ".044343340.",
        ".03303330..",
        "..00.000...",
    ]
    for dy, row in enumerate(leaf2_rows):
        for dx, ch in enumerate(row):
            if ch in cmap:
                px(img, leaf2_x0 + dx, leaf2_y0 + dy, cmap[ch])

    return img


def draw_fallen_paper_nest() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    ib = PAL["ibushi"]
    stone = PAL["stone"]
    fol = PAL["foliage"]
    lawn = PAL["lawn"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    cream = PAL["cream"]
    wood = PAL["wood"]

    # 1. Grass bed and grounded contact shadow under the fallen nest
    hspan(img, 3, 28, 13, fol[0])
    hspan(img, 5, 26, 13, ib[0])
    hspan(img, 2, 29, 14, fol[0])
    hspan(img, 6, 25, 14, ib[0])

    # Back/side grass blades framing the nest on the lawn
    left_grass = [
        (1, 9, fol[0]), (2, 9, fol[6]), (3, 9, fol[0]),
        (1, 10, fol[0]), (2, 10, lawn[5]), (3, 10, fol[0]), (4, 8, fol[0]), (4, 9, lawn[5]),
        (2, 11, fol[0]), (3, 11, lawn[3]), (4, 10, lawn[4]), (5, 10, fol[0]),
        (2, 12, fol[0]), (3, 12, lawn[2]), (4, 11, lawn[3]), (4, 12, fol[2]),
        (1, 13, fol[0]), (2, 13, lawn[3]), (3, 13, fol[2]),
        (7, 2, fol[0]), (7, 3, lawn[5]), (8, 3, fol[0]),
        (9, 1, fol[0]), (9, 2, fol[6]), (9, 3, lawn[3]), (10, 2, fol[0]),
    ]
    right_grass = [
        (30, 7, fol[0]), (29, 8, fol[0]), (30, 8, fol[6]),
        (28, 9, fol[0]), (29, 9, lawn[5]), (30, 9, fol[0]),
        (28, 10, lawn[4]), (29, 10, lawn[3]), (30, 10, fol[0]),
        (27, 11, lawn[3]), (28, 11, fol[2]), (29, 11, lawn[5]), (30, 11, fol[0]),
        (27, 12, fol[2]), (28, 12, lawn[3]), (29, 12, lawn[2]), (30, 12, fol[0]),
        (28, 13, fol[2]), (29, 13, fol[0]),
    ]
    for gx, gy, gc in left_grass + right_grass:
        px(img, gx, gy, gc)

    # 2. Pear-shaped grey paper nest lying on its side (narrow neck left, plump bulb right)
    # Broken stalk stub at narrow left apex
    for sx, sy, sc in [
        (2, 7, wood[0]), (3, 7, wood[0]),
        (2, 8, wood[0]), (3, 8, wood[4]),
        (3, 9, wood[0]),
    ]:
        px(img, sx, sy, sc)

    pear_cols: dict[int, tuple[int, int]] = {
        4: (6, 10),
        5: (5, 11),
        6: (5, 11),
        7: (5, 11),
        8: (4, 12),
        9: (4, 12),
        10: (3, 12),
        11: (3, 13),
        12: (2, 13),
        13: (2, 13),
        14: (1, 14),
        15: (1, 14),
        16: (1, 14),
        17: (1, 14),
        18: (1, 14),
        19: (1, 14),
        20: (1, 14),
        21: (1, 14),
        22: (1, 14),
        23: (2, 13),
        24: (2, 13),
        25: (2, 13),
        26: (3, 12),
        27: (5, 10),
    }

    # Wavy horizontal phase offset by y to form broad scalloped paper-pulp bands
    wave_shift = {
        1: 2, 2: 1, 3: 0, 4: -1, 5: -1, 6: 0, 7: 1,
        8: 2, 9: 2, 10: 1, 11: 0, 12: -1, 13: -1, 14: 0,
    }

    for x, (yt, yb) in pear_cols.items():
        col_h = max(1, yb - yt)
        for y in range(yt, yb + 1):
            is_outline = (
                y == yt
                or y == yb
                or x == 4
                or x == 27
                or (x - 1 in pear_cols and (y < pear_cols[x - 1][0] or y > pear_cols[x - 1][1]))
                or (x + 1 in pear_cols and (y < pear_cols[x + 1][0] or y > pear_cols[x + 1][1]))
            )
            if is_outline:
                px(img, x, y, ib[0])
                continue

            # Broad 3-4px wavy bands wrapping across the 3/4 top-down pear shell
            bx = x + wave_shift.get(y, 0)
            band_mod = bx % 6
            is_seam = (band_mod == 0)
            is_light_band = (band_mod in (1, 2, 3))

            v_ratio = (y - yt) / col_h
            right_falloff = 1 if x >= 24 else 0

            if v_ratio <= 0.36 and not right_falloff:
                # Clearly visible lit top plane
                if is_seam:
                    c = ib[4]
                elif is_light_band:
                    c = ib[7] if (v_ratio <= 0.22 and x <= 21) else ib[6]
                else:
                    c = stone[5]
            elif v_ratio <= 0.68 and x <= 25:
                # Mid curving front face
                if is_seam:
                    c = ib[3]
                elif is_light_band:
                    c = ib[5]
                else:
                    c = stone[4] if (x + y) % 2 == 0 else ib[4]
            else:
                # Shaded lower/right curvature
                if is_seam:
                    c = ib[1]
                elif is_light_band:
                    c = ib[3]
                else:
                    c = ib[2]

            px(img, x, y, c)

    # 3. Torn lower edge exposing a patch of ochre hexagonal comb
    tear_top: dict[int, int] = {
        12: 10,
        13: 9,
        14: 8,
        15: 9,
        16: 8,
        17: 7,
        18: 8,
        19: 7,
        20: 8,
        21: 8,
        22: 7,
        23: 9,
        24: 10,
    }
    comb_bot: dict[int, int] = {
        12: 12,
        13: 13,
        14: 13,
        15: 14,
        16: 14,
        17: 14,
        18: 14,
        19: 14,
        20: 14,
        21: 14,
        22: 13,
        23: 13,
        24: 12,
    }

    for x, ty in tear_top.items():
        by = comb_bot[x]
        # Bright ragged torn paper rim overhanging the breach
        px(img, x, ty - 1, ib[7] if x <= 19 else ib[6])
        # Dark recessed shadow directly beneath the torn paper overhang
        px(img, x, ty, yel[0])
        # Bottom dark outline of the exposed ochre comb
        px(img, x, by, yel[0])

        for y in range(ty + 1, by):
            if y <= ty + 1 and x <= 21:
                px(img, x, y, yel[4])
            elif x <= 20 and y <= 11:
                px(img, x, y, yel[3])
            else:
                px(img, x, y, org[3] if (x + y) % 2 == 0 else yel[2])

    # Staggered dark honeycomb cell pits + bright ochre cell walls + capped brood cells
    comb_pits = [
        (14, 9), (17, 9), (20, 9), (22, 9),
        (13, 11), (15, 11), (18, 11), (21, 11), (23, 11),
        (16, 12), (19, 12), (21, 12),
    ]
    for cx, cy in comb_pits:
        px(img, cx, cy, yel[0])
        if cy - 1 > tear_top.get(cx, 99):
            px(img, cx, cy - 1, yel[4])
    # Pale capped brood cells inside the ochre comb
    px(img, 16, 10, cream[5])
    px(img, 19, 10, cream[5])

    # Ragged lower paper curl tags flanking the torn opening
    for rx, ry, rc in [
        (11, 11, ib[5]), (11, 12, ib[3]), (12, 12, ib[0]),
        (24, 11, ib[4]), (25, 11, ib[4]), (25, 12, ib[0]),
    ]:
        px(img, rx, ry, rc)

    # 4. Small foreground grass tufts tucking beside the nest without blocking the comb
    fg_grass = [
        (6, 14, fol[0]), (7, 13, lawn[4]), (7, 14, fol[2]),
        (8, 12, fol[0]), (8, 13, lawn[5]), (8, 14, lawn[2]), (9, 13, fol[0]),
        (25, 13, fol[0]), (26, 12, fol[0]), (26, 13, lawn[4]), (26, 14, fol[2]),
        (27, 13, lawn[2]), (27, 14, fol[0]),
    ]
    for gx, gy, gc in fg_grass:
        px(img, gx, gy, gc)

    return img


def validate_sprite(
    img: Image.Image,
    expected_size: tuple[int, int],
    valid_rgbs: set[tuple[int, int, int]],
    sprite_id: str,
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-wild-banana-sucker", (32, 48), draw_wild_banana_sucker()),
        ("fa-wild-acorn-sprout", (32, 16), draw_wild_acorn_sprout()),
        ("fa-fallen-paper-nest", (32, 16), draw_fallen_paper_nest()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, VALID_RGBS, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()