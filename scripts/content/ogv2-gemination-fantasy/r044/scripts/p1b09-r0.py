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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(r, g, b) for ramp in P.values() for (r, g, b, _) in ramp}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(img, x, y, color)


def draw_hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        set_px(img, x, y, color)


def draw_vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        set_px(img, x, y, color)


def draw_line_pts(img: Image.Image, pts: list[tuple[int, int]], color: tuple[int, int, int, int]) -> None:
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            set_px(img, x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


def fill_poly_mask(w: int, h: int, poly: list[tuple[int, int]]) -> Image.Image:
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    return mask


def render_palm_leaf(
    target: Image.Image,
    blade_poly: list[tuple[int, int]],
    lit_poly: list[tuple[int, int]],
    notches: list[tuple[int, int]],
    rib_pts: list[tuple[int, int]],
    vein_pts_list: list[list[tuple[int, int]]],
    c_out: tuple[int, int, int, int],
    c_dark: tuple[int, int, int, int],
    c_lit: tuple[int, int, int, int],
    c_rib: tuple[int, int, int, int],
    c_vein: tuple[int, int, int, int],
) -> None:
    w, h = target.size
    layer = Image.new("RGBA", (w, h), TRANSPARENT)
    m_blade = fill_poly_mask(w, h, blade_poly)
    m_lit = fill_poly_mask(w, h, lit_poly)
    mb_px = m_blade.load()
    ml_px = m_lit.load()

    for y in range(h):
        for x in range(w):
            if mb_px[x, y] > 127:
                set_px(layer, x, y, c_lit if ml_px[x, y] > 127 else c_dark)

    for nx, ny in notches:
        set_px(layer, nx, ny, TRANSPARENT)

    for vpts in vein_pts_list:
        for i in range(len(vpts) - 1):
            x0, y0 = vpts[i]
            x1, y1 = vpts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                vx = round(x0 + (x1 - x0) * s / steps)
                vy = round(y0 + (y1 - y0) * s / steps)
                if 0 <= vx < w and 0 <= vy < h and layer.getpixel((vx, vy))[3] == 255:
                    set_px(layer, vx, vy, c_vein)

    draw_line_pts(layer, rib_pts, c_rib)

    # Outline opaque border pixels with foliage[0]
    lpx = layer.load()
    border = []
    for y in range(h):
        for x in range(w):
            if lpx[x, y][3] == 255:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < w and 0 <= ny < h) or lpx[nx, ny][3] == 0:
                        border.append((x, y))
                        break
    for bx, by in border:
        lpx[bx, by] = c_out

    tpx = target.load()
    for y in range(h):
        for x in range(w):
            if lpx[x, y][3] == 255:
                tpx[x, y] = lpx[x, y]


def draw_barnacle(img: Image.Image, cx: int, cy: int, size: int) -> None:
    # Conical crustacean shell with lit top-left ridge and dark center aperture
    if size == 4:
        # 4x4 footprint anchored at (cx, cy) top-left
        coords = [
            (1, 0, P["concrete"][1]), (2, 0, P["concrete"][1]),
            (0, 1, P["concrete"][1]), (1, 1, P["cream"][5]), (2, 1, P["concrete"][5]), (3, 1, P["concrete"][0]),
            (0, 2, P["concrete"][2]), (1, 2, P["cream"][4]), (2, 2, P["ink"][0]), (3, 2, P["concrete"][2]),
            (1, 3, P["concrete"][0]), (2, 3, P["concrete"][0]), (3, 3, P["concrete"][0]),
        ]
        set_px(img, cx + 1, cy + 1, P["cream"][6])
        for dx, dy, col in coords:
            set_px(img, cx + dx, cy + dy, col)
    else:
        # 3x3 small barnacle anchored at (cx, cy)
        coords = [
            (1, 0, P["concrete"][1]),
            (0, 0, P["concrete"][2]), (2, 0, P["concrete"][0]),
            (0, 1, P["cream"][5]), (1, 1, P["ink"][0]), (2, 1, P["concrete"][3]),
            (0, 2, P["concrete"][1]), (1, 2, P["concrete"][2]), (2, 2, P["concrete"][0]),
        ]
        for dx, dy, col in coords:
            set_px(img, cx + dx, cy + dy, col)


def make_salvaged_bathtub_planter() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)

    # 1. Soft opaque contact shadow on ground
    draw_hline(img, 9, 38, 30, P["kuro"][1])
    draw_hline(img, 7, 40, 29, P["kuro"][0])
    draw_hline(img, 8, 39, 28, P["kuro"][0])
    set_px(img, 6, 29, P["asphalt"][0])
    set_px(img, 41, 29, P["asphalt"][0])

    # 2. Back two brass feet peeking out at outer rear edges
    # Back-left brass foot
    fill_rect(img, 6, 24, 8, 27, P["yellow"][0])
    set_px(img, 7, 25, P["yellow"][3])
    set_px(img, 7, 26, P["yellow"][2])
    set_px(img, 6, 26, P["yellow"][2])
    # Back-right brass foot
    fill_rect(img, 39, 24, 41, 27, P["yellow"][0])
    set_px(img, 40, 25, P["yellow"][2])
    set_px(img, 40, 26, P["yellow"][1])

    # 3. Squat copper bathtub basin (front face y=17..27)
    basin_spans = {
        17: (6, 41),
        18: (6, 41),
        19: (6, 41),
        20: (6, 41),
        21: (6, 41),
        22: (6, 41),
        23: (7, 40),
        24: (7, 40),
        25: (8, 39),
        26: (9, 38),
        27: (11, 36),
    }
    for y, (x0, x1) in basin_spans.items():
        for x in range(x0, x1 + 1):
            if y == 27 or x == x0 or x == x1:
                col = P["orange"][0]
            elif (y + 1 in basin_spans) and (x < basin_spans[y + 1][0] or x > basin_spans[y + 1][1]):
                col = P["orange"][0]
            else:
                # Top-left lit cylinder shading across squat copper belly
                if x <= 9:
                    shade = 2
                elif x <= 16:
                    shade = 4
                elif x <= 25:
                    shade = 3
                elif x <= 33:
                    shade = 2
                else:
                    shade = 1

                # Under-rim shadow and lower belly curvature
                if y <= 19:
                    shade = max(1, shade - 2)
                elif y == 20 and x > 22:
                    shade = max(1, shade - 1)
                elif y >= 25:
                    shade = max(1, shade - 1)

                col = P["orange"][shade]
            set_px(img, x, y, col)

    # Specular copper sheen on front-left bulge + hammered copper seam rivets
    fill_rect(img, 12, 21, 14, 23, P["orange"][5])
    set_px(img, 11, 22, P["orange"][5])
    set_px(img, 15, 21, P["orange"][4])
    for rx in (10, 16, 22, 28):
        set_px(img, rx, 23, P["orange"][1])
        set_px(img, rx, 22, P["orange"][4] if rx < 24 else P["orange"][3])

    # Subtle turquoise patina drips below rim chips
    set_px(img, 15, 20, P["teal"][2])
    set_px(img, 15, 21, P["teal"][1])
    set_px(img, 26, 20, P["teal"][1])

    # 4. Rolled turquoise top rim (3/4 top plane y=11..19) + dark soil basin
    rim_spans = {
        11: (11, 36),
        12: (8, 39),
        13: (6, 41),
        14: (5, 42),
        15: (5, 42),
        16: (5, 42),
        17: (6, 41),
        18: (8, 39),
        19: (11, 36),
    }
    for y, (x0, x1) in rim_spans.items():
        for x in range(x0, x1 + 1):
            is_outer = (
                y == 11
                or y == 19
                or x == x0
                or x == x1
                or (x < rim_spans.get(y - 1, (x0, x1))[0])
                or (x > rim_spans.get(y - 1, (x0, x1))[1])
                or (x < rim_spans.get(y + 1, (x0, x1))[0])
                or (x > rim_spans.get(y + 1, (x0, x1))[1])
            )
            if is_outer:
                set_px(img, x, y, P["teal"][0])
            else:
                if x <= 20 and y in (12, 14, 15, 17):
                    col = P["teal"][4]
                elif x <= 27:
                    col = P["teal"][3]
                elif x <= 35:
                    col = P["teal"][2]
                else:
                    col = P["teal"][1]
                if y == 18 and x > 26:
                    col = P["teal"][2]
                set_px(img, x, y, col)

    # Specular glaze highlights along top-left & front-left turquoise roll
    draw_hline(img, 10, 19, 17, P["teal"][5])
    set_px(img, 6, 14, P["teal"][5])
    set_px(img, 6, 15, P["teal"][5])
    draw_hline(img, 12, 20, 12, P["teal"][4])

    # Inner potting soil cavity (y=13..16)
    soil_spans = {
        13: (11, 36),
        14: (9, 38),
        15: (9, 38),
        16: (11, 36),
    }
    rng = random.Random(101)
    for y, (x0, x1) in soil_spans.items():
        for x in range(x0, x1 + 1):
            if y == 13 or y == 16 or x == x0 or x == x1:
                set_px(img, x, y, P["teal"][0])
            else:
                s_idx = 1 if (y == 14 and x < 16) else rng.choice([0, 1, 2, 2, 3])
                set_px(img, x, y, P["soil"][s_idx])
    set_px(img, 15, 15, P["soil"][4])
    set_px(img, 31, 15, P["soil"][3])

    # 5. Spray of broad palm leaves emerging from the soil
    # Back-left broad fan frond
    render_palm_leaf(
        img,
        blade_poly=[(21, 14), (16, 13), (9, 10), (5, 6), (6, 2), (12, 2), (17, 5), (21, 10)],
        lit_poly=[(21, 14), (17, 10), (6, 2), (12, 2), (17, 5), (21, 10)],
        notches=[(5, 4), (9, 2), (10, 10), (14, 3)],
        rib_pts=[(20, 14), (15, 9), (10, 5), (7, 3)],
        vein_pts_list=[[(15, 9), (13, 4)], [(12, 7), (7, 6)]],
        c_out=P["foliage"][0],
        c_dark=P["foliage"][2],
        c_lit=P["foliage"][3],
        c_rib=P["foliage"][5],
        c_vein=P["foliage"][4],
    )

    # Back-right broad fan frond
    render_palm_leaf(
        img,
        blade_poly=[(27, 14), (27, 10), (31, 5), (36, 2), (42, 3), (43, 7), (38, 11), (32, 13)],
        lit_poly=[(27, 14), (27, 10), (31, 5), (36, 2), (41, 3), (34, 9)],
        notches=[(39, 2), (43, 5), (38, 11), (34, 3)],
        rib_pts=[(28, 14), (33, 9), (38, 5), (41, 4)],
        vein_pts_list=[[(33, 9), (35, 4)], [(36, 7), (41, 7)]],
        c_out=P["foliage"][0],
        c_dark=P["foliage"][1],
        c_lit=P["foliage"][3],
        c_rib=P["foliage"][4],
        c_vein=P["green"][2],
    )

    # Center-back tall broad palmate fan leaf
    render_palm_leaf(
        img,
        blade_poly=[(23, 14), (19, 10), (16, 5), (19, 1), (24, 1), (29, 1), (32, 5), (29, 10), (25, 14)],
        lit_poly=[(24, 14), (19, 10), (16, 5), (19, 1), (25, 1), (25, 9)],
        notches=[(21, 1), (21, 2), (27, 1), (27, 2), (16, 4), (32, 4)],
        rib_pts=[(24, 14), (24, 8), (24, 2)],
        vein_pts_list=[[(24, 10), (19, 3)], [(24, 10), (29, 3)], [(24, 11), (18, 6)], [(24, 11), (30, 6)]],
        c_out=P["foliage"][0],
        c_dark=P["foliage"][3],
        c_lit=P["foliage"][4],
        c_rib=P["foliage"][6],
        c_vein=P["foliage"][5],
    )

    # Left sweeping foreground broad palm leaf draping over left rim
    render_palm_leaf(
        img,
        blade_poly=[(21, 15), (14, 15), (7, 15), (1, 13), (2, 9), (8, 6), (15, 7), (20, 11)],
        lit_poly=[(21, 14), (12, 11), (2, 11), (2, 9), (8, 6), (15, 7), (20, 11)],
        notches=[(1, 11), (8, 6), (12, 6), (8, 15), (13, 15)],
        rib_pts=[(20, 14), (14, 11), (8, 10), (3, 11)],
        vein_pts_list=[[(14, 11), (10, 8)], [(11, 10), (6, 13)], [(15, 12), (11, 14)]],
        c_out=P["foliage"][0],
        c_dark=P["foliage"][3],
        c_lit=P["foliage"][5],
        c_rib=P["foliage"][6],
        c_vein=P["green"][4],
    )

    # Right sweeping foreground broad palm leaf draping over right rim
    render_palm_leaf(
        img,
        blade_poly=[(27, 15), (28, 11), (33, 7), (40, 6), (46, 9), (46, 13), (40, 15), (33, 15)],
        lit_poly=[(27, 14), (28, 11), (33, 7), (40, 6), (45, 9), (36, 11)],
        notches=[(46, 11), (39, 6), (35, 6), (39, 15), (34, 15)],
        rib_pts=[(28, 14), (34, 11), (40, 10), (44, 11)],
        vein_pts_list=[[(34, 11), (38, 8)], [(37, 10), (41, 13)], [(33, 12), (36, 14)]],
        c_out=P["foliage"][0],
        c_dark=P["foliage"][2],
        c_lit=P["foliage"][4],
        c_rib=P["foliage"][5],
        c_vein=P["foliage"][3],
    )

    # Front-center short broad leaf spilling forward over the front rim
    render_palm_leaf(
        img,
        blade_poly=[(23, 14), (19, 16), (19, 19), (23, 20), (27, 19), (28, 16), (25, 14)],
        lit_poly=[(24, 14), (19, 16), (19, 19), (23, 20), (24, 17)],
        notches=[(21, 20), (26, 19)],
        rib_pts=[(24, 14), (23, 17), (23, 19)],
        vein_pts_list=[[(23, 16), (20, 18)], [(24, 16), (26, 18)]],
        c_out=P["foliage"][0],
        c_dark=P["foliage"][3],
        c_lit=P["foliage"][5],
        c_rib=P["foliage"][6],
        c_vein=P["foliage"][4],
    )
    # Cast shadow under front leaf onto copper front
    draw_hline(img, 20, 26, 21, P["orange"][1])
    set_px(img, 23, 21, P["orange"][0])

    # 6. Deliberate enamel chips on the turquoise rim exposing copper beneath
    # Chip 1: Front-left rim chip (x=13..16, y=17..19)
    set_px(img, 12, 17, P["teal"][5])
    set_px(img, 17, 17, P["teal"][5])
    fill_rect(img, 13, 17, 16, 18, P["orange"][2])
    set_px(img, 14, 17, P["orange"][3])
    set_px(img, 15, 17, P["orange"][4])
    set_px(img, 13, 18, P["orange"][1])
    set_px(img, 16, 18, P["teal"][0])
    draw_hline(img, 13, 15, 19, P["orange"][0])

    # Chip 2: Front-right rim chip (x=29..31, y=17..18)
    set_px(img, 28, 17, P["teal"][4])
    set_px(img, 29, 17, P["orange"][3])
    set_px(img, 30, 17, P["orange"][2])
    set_px(img, 31, 17, P["teal"][0])
    set_px(img, 29, 18, P["orange"][1])
    set_px(img, 30, 18, P["orange"][1])

    # Chip 3: Left side rim chip (x=5..7, y=15..16)
    set_px(img, 5, 15, P["orange"][0])
    set_px(img, 6, 15, P["orange"][3])
    set_px(img, 7, 15, P["teal"][4])
    set_px(img, 6, 16, P["orange"][2])

    # 7. Cluster of crusty barnacles on the front-right corner of the tub
    draw_barnacle(img, 34, 19, 4)
    draw_barnacle(img, 30, 21, 4)
    draw_barnacle(img, 37, 21, 4)
    draw_barnacle(img, 33, 22, 3)
    draw_barnacle(img, 27, 23, 3)
    draw_barnacle(img, 38, 23, 3)

    # 8. Front two brass claw-and-ball feet
    # Front-left brass foot (x=10..14, y=25..29)
    fill_rect(img, 10, 26, 14, 29, P["yellow"][0])
    draw_hline(img, 11, 13, 25, P["yellow"][0])
    set_px(img, 11, 26, P["yellow"][5])
    set_px(img, 12, 26, P["yellow"][4])
    set_px(img, 13, 26, P["yellow"][3])
    set_px(img, 11, 27, P["yellow"][4])
    set_px(img, 12, 27, P["yellow"][3])
    set_px(img, 13, 27, P["yellow"][2])
    set_px(img, 10, 28, P["yellow"][3])
    set_px(img, 11, 28, P["yellow"][4])
    set_px(img, 12, 28, P["yellow"][2])
    set_px(img, 13, 28, P["yellow"][3])

    # Front-right brass foot (x=33..37, y=25..29)
    fill_rect(img, 33, 26, 37, 29, P["yellow"][0])
    draw_hline(img, 34, 36, 25, P["yellow"][0])
    set_px(img, 34, 26, P["yellow"][4])
    set_px(img, 35, 26, P["yellow"][3])
    set_px(img, 36, 26, P["yellow"][2])
    set_px(img, 34, 27, P["yellow"][3])
    set_px(img, 35, 27, P["yellow"][2])
    set_px(img, 36, 27, P["yellow"][1])
    set_px(img, 33, 28, P["yellow"][2])
    set_px(img, 34, 28, P["yellow"][3])
    set_px(img, 35, 28, P["yellow"][1])
    set_px(img, 36, 28, P["yellow"][2])

    return img


def draw_domino_tile(
    img: Image.Image,
    x0: int,
    y_top: int,
    y_bottom: int,
    bar_y: int,
    top_pips: list[tuple[int, int]],
    bot_pips: list[tuple[int, int]],
) -> None:
    # 8px total width: x0 outline, x0+1..x0+5 5px front face, x0+6 right thickness, x0+7 right outline
    # Top outline
    draw_hline(img, x0, x0 + 6, y_top, P["cream"][0])
    set_px(img, x0 + 7, y_top + 1, P["cream"][0])

    # 2px thick top plane (leaning back so bright ivory top edge is clearly visible)
    draw_hline(img, x0 + 1, x0 + 5, y_top + 1, P["cream"][6])
    draw_hline(img, x0 + 1, x0 + 5, y_top + 2, P["cream"][6])
    set_px(img, x0 + 6, y_top + 1, P["cream"][4])
    set_px(img, x0 + 6, y_top + 2, P["cream"][3])

    # Left & right vertical outlines
    draw_vline(img, x0, y_top + 1, y_bottom, P["cream"][0])
    draw_vline(img, x0 + 7, y_top + 2, y_bottom, P["cream"][0])

    # Right 3D thickness plane
    draw_vline(img, x0 + 6, y_top + 3, y_bottom, P["cream"][2])
    set_px(img, x0 + 6, bar_y, P["cream"][1])

    # Front ivory face (5px wide: x0+1..x0+5)
    for y in range(y_top + 3, y_bottom + 1):
        for dx in range(1, 6):
            if y == y_bottom:
                col = P["cream"][3]
            elif dx == 1 or y == y_top + 3:
                col = P["cream"][5]
            else:
                col = P["cream"][4]
            set_px(img, x0 + dx, y, col)

    # Center divider bar + tiny brass spinner rivet
    draw_hline(img, x0 + 1, x0 + 5, bar_y, P["cream"][0])
    set_px(img, x0 + 3, bar_y, P["yellow"][3])

    # Crisp black pips
    for px_off, py in top_pips + bot_pips:
        set_px(img, x0 + px_off, py, P["kuro"][0])


def make_deck_domino_box() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)

    # 1. Soft opaque contact shadow under shallow teak box
    draw_hline(img, 3, 28, 29, P["kuro"][1])
    draw_hline(img, 2, 29, 28, P["kuro"][0])
    set_px(img, 1, 28, P["asphalt"][0])
    set_px(img, 30, 28, P["asphalt"][0])

    # 2. Open shallow teak box back & side top planes + dark recessed interior (y=12..20, x=1..30)
    fill_rect(img, 1, 12, 30, 20, P["wood"][0])

    # Back teak rim top surface (y=13) & inner back wall face (y=14)
    draw_hline(img, 2, 29, 13, P["floorwood"][4])
    draw_hline(img, 3, 28, 14, P["wood"][2])

    # Left & right teak rim top surfaces
    draw_vline(img, 2, 13, 20, P["floorwood"][5])
    draw_vline(img, 3, 14, 19, P["wood"][1])
    draw_vline(img, 28, 14, 19, P["wood"][1])
    draw_vline(img, 29, 13, 20, P["floorwood"][3])

    # Deep open interior cavity (x=3..28, y=15..18)
    fill_rect(img, 3, 15, 28, 18, P["darkwood"][0])
    draw_vline(img, 3, 15, 18, P["darkwood"][2])
    draw_vline(img, 4, 15, 18, P["darkwood"][1])
    draw_vline(img, 28, 15, 18, P["darkwood"][1])

    # Back brass corner mounts on top rim
    # Back-left
    fill_rect(img, 1, 12, 5, 14, P["yellow"][0])
    draw_hline(img, 2, 4, 13, P["yellow"][4])
    set_px(img, 2, 13, P["yellow"][5])
    set_px(img, 2, 14, P["yellow"][4])
    # Back-right
    fill_rect(img, 26, 12, 30, 14, P["yellow"][0])
    draw_hline(img, 27, 29, 13, P["yellow"][3])
    set_px(img, 29, 14, P["yellow"][2])

    # 3. Three thick ivory dominoes leaning above the open rim (drawn inside cavity y=2..18)
    # Left domino (x=5..12, y=4..18): 2 over 3 pips
    draw_domino_tile(
        img,
        x0=5,
        y_top=4,
        y_bottom=18,
        bar_y=12,
        top_pips=[(2, 8), (4, 10)],
        bot_pips=[(2, 14), (3, 15), (4, 16)],
    )

    # Right domino (x=19..26, y=5..18): 3 over 2 pips
    draw_domino_tile(
        img,
        x0=19,
        y_top=5,
        y_bottom=18,
        bar_y=13,
        top_pips=[(2, 9), (3, 10), (4, 11)],
        bot_pips=[(2, 15), (4, 17)],
    )

    # Center hero domino slightly proudest/forward (x=12..19, y=2..18): 5 over 4 pips
    draw_domino_tile(
        img,
        x0=12,
        y_top=2,
        y_bottom=18,
        bar_y=12,
        top_pips=[(2, 6), (4, 6), (3, 8), (2, 10), (4, 10)],
        bot_pips=[(2, 14), (4, 14), (2, 16), (4, 16)],
    )

    # 4. Front teak rim & brass-bound front face (y=19..27, x=1..30) overlapping base of dominoes
    # Inner lip of front teak rim (y=19) & lit top bevel of front teak rim (y=20)
    draw_hline(img, 2, 29, 19, P["wood"][0])
    for x in range(2, 30):
        set_px(img, x, 20, P["floorwood"][5] if x < 18 else P["floorwood"][4])

    # Shallow teak front panel (y=21..27)
    fill_rect(img, 1, 21, 30, 27, P["wood"][0])
    for y in range(21, 27):
        for x in range(2, 30):
            if y == 26:
                col = P["wood"][2] if x > 18 else P["floorwood"][1]
            elif x < 14:
                col = P["floorwood"][3]
            elif x < 23:
                col = P["floorwood"][2]
            else:
                col = P["floorwood"][1]
            set_px(img, x, y, col)

    # Subtle horizontal teak wood grain highlights
    draw_hline(img, 8, 12, 22, P["floorwood"][4])
    draw_hline(img, 19, 23, 24, P["floorwood"][3])
    draw_hline(img, 7, 11, 25, P["floorwood"][2])

    # Brass-bound front hardware: heavy brass corner bindings + straps + keyhole plate
    # Front-left brass binding (x=1..7, y=19..27)
    fill_rect(img, 1, 19, 6, 20, P["yellow"][0])
    draw_hline(img, 2, 5, 20, P["yellow"][5])
    fill_rect(img, 1, 21, 4, 27, P["yellow"][0])
    fill_rect(img, 2, 21, 3, 26, P["yellow"][4])
    set_px(img, 2, 21, P["yellow"][5])
    # Brass straps extending right from front-left corner
    draw_hline(img, 4, 7, 21, P["yellow"][4])
    draw_hline(img, 4, 7, 22, P["yellow"][0])
    draw_hline(img, 4, 7, 25, P["yellow"][0])
    draw_hline(img, 4, 7, 26, P["yellow"][3])
    set_px(img, 6, 21, P["yellow"][5])
    set_px(img, 6, 26, P["yellow"][4])

    # Front-right brass binding (x=24..30, y=19..27)
    fill_rect(img, 25, 19, 30, 20, P["yellow"][0])
    draw_hline(img, 26, 29, 20, P["yellow"][4])
    fill_rect(img, 27, 21, 30, 27, P["yellow"][0])
    fill_rect(img, 28, 21, 29, 26, P["yellow"][2])
    draw_vline(img, 28, 21, 25, P["yellow"][3])
    # Brass straps extending left from front-right corner
    draw_hline(img, 24, 27, 21, P["yellow"][3])
    draw_hline(img, 24, 27, 22, P["yellow"][0])
    draw_hline(img, 24, 27, 25, P["yellow"][0])
    draw_hline(img, 24, 27, 26, P["yellow"][2])
    set_px(img, 25, 21, P["yellow"][4])
    set_px(img, 25, 26, P["yellow"][3])

    # Brass bottom trim rail connecting the bindings along front face
    draw_hline(img, 8, 23, 26, P["yellow"][2])
    draw_hline(img, 8, 15, 26, P["yellow"][3])

    # Center brass lock escutcheon & latch notch
    set_px(img, 15, 20, P["yellow"][5])
    set_px(img, 16, 20, P["yellow"][4])
    fill_rect(img, 13, 21, 18, 25, P["yellow"][0])
    fill_rect(img, 14, 21, 17, 24, P["yellow"][3])
    draw_hline(img, 14, 16, 21, P["yellow"][4])
    set_px(img, 14, 21, P["yellow"][5])
    set_px(img, 15, 22, P["kuro"][0])
    set_px(img, 15, 23, P["kuro"][0])
    set_px(img, 16, 22, P["yellow"][2])

    return img


def draw_sea_boot(img: Image.Image, side: str) -> None:
    # Left boot at x=1..18 (toe pointing out left); Right boot at x=29..46 (toe pointing out right)
    is_left = side == "left"

    def bx(local_x: int) -> int:
        # local_x defined for left boot in 1..18 (0 = far toe tip side, 17 = inner heel side)
        return 1 + local_x if is_left else 46 - local_x

    # 1. Wide folded captain's bucket cuff (y=15..18, local_x=6..17)
    for y in range(15, 19):
        for lx in range(6, 18):
            x = bx(lx)
            if lx == 6 or lx == 17 or y == 15 or y == 18:
                col = P["kuro"][0]
            else:
                # Top-left directional lighting (actual screen x smaller = brighter)
                if is_left:
                    col = P["kuro"][4] if lx <= 9 else (P["kuro"][2] if lx <= 14 else P["kuro"][1])
                else:
                    col = P["kuro"][3] if lx >= 14 else (P["kuro"][2] if lx >= 9 else P["kuro"][1])
            set_px(img, x, y, col)
    # Soft cuff fold highlight on y=16
    if is_left:
        draw_hline(img, bx(7), bx(10), 16, P["kuro"][5])
    else:
        draw_hline(img, bx(16), bx(13), 16, P["kuro"][4])

    # 2. Boot ankle/shaft (y=19..23, local_x=7..16)
    for y in range(19, 24):
        for lx in range(7, 17):
            x = bx(lx)
            if lx == 7 or lx == 16:
                col = P["kuro"][0]
            else:
                if is_left:
                    col = P["kuro"][3] if lx <= 10 else (P["kuro"][2] if lx <= 13 else P["kuro"][1])
                else:
                    col = P["kuro"][3] if lx >= 13 else (P["kuro"][2] if lx >= 10 else P["kuro"][1])
            set_px(img, x, y, col)

    # 3. Foot vamp & upturned toe pointing outward (local_x=0..16, y=19..26)
    toe_rows = {
        19: (1, 2),
        20: (0, 3),
        21: (0, 4),
        22: (0, 16),
        23: (0, 16),
        24: (1, 16),
        25: (2, 16),
        26: (3, 16),
    }
    for y, (lx0, lx1) in toe_rows.items():
        for lx in range(lx0, lx1 + 1):
            x = bx(lx)
            # Valley dip between upturned toe tip and ankle front at y=22, lx=4..6
            if y == 22 and lx in (5, 6):
                set_px(img, x, y, P["kuro"][0])
                continue
            is_edge = (
                lx == lx0
                or lx == lx1
                or (y == 19)
                or (y == 20 and lx in (0, 3))
                or (y == 21 and lx in (0, 4))
                or (y == 22 and lx in (0, 4))
                or (y >= 24 and lx == lx0)
            )
            if is_edge:
                set_px(img, x, y, P["kuro"][0])
            else:
                if is_left:
                    if y in (20, 21) and lx in (1, 2):
                        col = P["kuro"][5]
                    elif y in (22, 23) and lx <= 6:
                        col = P["kuro"][3]
                    elif lx <= 9 and y < 25:
                        col = P["kuro"][2]
                    else:
                        col = P["kuro"][1]
                else:
                    if y in (20, 21) and lx in (2, 3):
                        col = P["kuro"][4]
                    elif y in (22, 23) and 2 <= lx <= 7:
                        col = P["kuro"][3]
                    elif lx >= 12 and y < 25:
                        col = P["kuro"][2]
                    else:
                        col = P["kuro"][1]
                set_px(img, x, y, col)

    # Slick tar-black specular gleam on upturned toe curl
    if is_left:
        set_px(img, bx(1), 20, P["kuro"][6])
        set_px(img, bx(2), 21, P["kuro"][5])
        set_px(img, bx(3), 23, P["kuro"][4])
    else:
        set_px(img, bx(2), 20, P["kuro"][5])
        set_px(img, bx(3), 21, P["kuro"][4])
        set_px(img, bx(6), 23, P["kuro"][4])

    # 4. Chunky heel & forefoot sole with distinct arch gap (y=26..28)
    # Welt seam on y=26
    for lx in range(4, 10):
        set_px(img, bx(lx), 26, P["darkwood"][2] if is_left else P["darkwood"][1])
    for lx in range(12, 16):
        set_px(img, bx(lx), 26, P["darkwood"][1])
    set_px(img, bx(10), 26, P["kuro"][0])
    set_px(img, bx(11), 26, P["kuro"][0])

    # Forefoot sole (lx=4..9, y=27..28) & heel block (lx=12..16, y=27..28)
    for lx in range(4, 10):
        set_px(img, bx(lx), 27, P["kuro"][0] if lx in (4, 9) else P["darkwood"][0])
        set_px(img, bx(lx), 28, P["kuro"][0])
    for lx in range(12, 17):
        set_px(img, bx(lx), 27, P["kuro"][0] if lx in (12, 16) else P["darkwood"][0])
        set_px(img, bx(lx), 28, P["kuro"][0])

    # 5. Broad brass buckle facing squarely forward on ankle/instep
    # Horizontal black strap across shaft (lx=7..16, y=19..21)
    for lx in range(8, 16):
        set_px(img, bx(lx), 20, P["kuro"][1])

    # Buckle centered on ankle shaft: screen x=[9..15] on left boot, x=[32..38] on right boot
    b_x0 = 9 if is_left else 32
    fill_rect(img, b_x0, 18, b_x0 + 6, 22, P["yellow"][0])
    # Corner bevels
    set_px(img, b_x0, 18, P["kuro"][1])
    set_px(img, b_x0 + 6, 18, P["kuro"][1])
    # Bright 5x3 / 5x4 broad brass frame (b_x0+1..b_x0+5, y=18..22)
    draw_hline(img, b_x0 + 1, b_x0 + 5, 18, P["yellow"][4])
    set_px(img, b_x0 + 1, 18, P["yellow"][5])
    set_px(img, b_x0 + 2, 18, P["yellow"][5])
    draw_hline(img, b_x0 + 1, b_x0 + 5, 22, P["yellow"][2])
    set_px(img, b_x0 + 1, 22, P["yellow"][3])
    draw_vline(img, b_x0 + 1, 19, 21, P["yellow"][4])
    draw_vline(img, b_x0 + 5, 19, 21, P["yellow"][2])
    # Dark tar leather window inside buckle + central brass prong
    fill_rect(img, b_x0 + 2, 19, b_x0 + 4, 21, P["kuro"][0])
    set_px(img, b_x0 + 2, 20, P["kuro"][1])
    set_px(img, b_x0 + 4, 20, P["kuro"][1])
    set_px(img, b_x0 + 3, 20, P["yellow"][5])
    set_px(img, b_x0 + 3, 21, P["yellow"][3])
    # Bottom drop shadow of broad buckle on boot instep
    draw_hline(img, b_x0 + 1, b_x0 + 5, 23, P["kuro"][0])


def make_captains_boot_bench() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)

    # 1. Soft opaque contact shadows grounded separately under each sea boot
    # Left boot ground shadow
    draw_hline(img, 4, 17, 30, P["kuro"][1])
    draw_hline(img, 3, 18, 29, P["kuro"][0])
    set_px(img, 2, 29, P["asphalt"][0])
    draw_hline(img, 11, 12, 28, P["kuro"][1])

    # Right boot ground shadow
    draw_hline(img, 30, 43, 30, P["kuro"][1])
    draw_hline(img, 29, 44, 29, P["kuro"][0])
    set_px(img, 45, 29, P["asphalt"][0])
    draw_hline(img, 35, 36, 28, P["kuro"][1])

    # 2. Oversized tar-black sea boots on left and right ends
    draw_sea_boot(img, "left")
    draw_sea_boot(img, "right")

    # 3. Sturdy red plank seat across top of boots (x=5..42, y=5..14)
    # 3/4 top plane (y=5..11) + front thickness face (y=12..14)
    fill_rect(img, 5, 5, 42, 14, P["maple"][0])
    # Chamfer outer 4 corners for thick timber plank silhouette
    set_px(img, 5, 5, TRANSPARENT)
    set_px(img, 42, 5, TRANSPARENT)
    set_px(img, 5, 14, TRANSPARENT)
    set_px(img, 42, 14, TRANSPARENT)
    set_px(img, 6, 5, P["maple"][0])
    set_px(img, 41, 5, P["maple"][0])

    # Top plane fill (y=6..11, x=6..41)
    for y in range(6, 12):
        for x in range(6, 42):
            if y == 6 or x == 6:
                col = P["red"][5] if x < 34 else P["red"][4]
            elif y == 8:
                # Longitudinal seam between two ship-deck planks
                col = P["maple"][1] if x > 24 else P["red"][1]
            elif y == 9:
                col = P["red"][4] if x < 30 else P["red"][3]
            else:
                col = P["red"][3] if x < 31 else P["red"][2]
            set_px(img, x, y, col)

    # Weathered wood-grain streaks across red top plane
    draw_hline(img, 9, 16, 7, P["red"][4])
    draw_hline(img, 21, 28, 7, P["maple"][3])
    draw_hline(img, 15, 23, 10, P["red"][4])
    draw_hline(img, 27, 35, 10, P["maple"][2])
    draw_hline(img, 8, 13, 11, P["maple"][3])
    draw_hline(img, 33, 39, 11, P["red"][1])

    # Countersunk brass deck bolts fastening the plank into the boot tops
    for bx_pos, by_pos in ((11, 7), (14, 10), (33, 7), (36, 10)):
        set_px(img, bx_pos, by_pos, P["yellow"][4])
        set_px(img, bx_pos + 1, by_pos, P["yellow"][1])

    # Front thickness edge of red plank seat (y=12..13, x=6..41)
    for x in range(6, 42):
        set_px(img, x, 12, P["red"][4] if x < 20 else (P["red"][3] if x < 34 else P["red"][2]))
        set_px(img, x, 13, P["red"][2] if x < 26 else P["red"][1])
    # Subtle timber grain checks on front edge
    draw_hline(img, 17, 21, 13, P["maple"][1])
    set_px(img, 29, 12, P["maple"][2])
    draw_hline(img, 6, 41, 14, P["maple"][0])

    return img


def validate_sprite(
    img: Image.Image,
    expected_size: tuple[int, int],
    valid_rgb: set[tuple[int, int, int]],
    sprite_id: str,
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgb:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in locked palette")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-salvaged-bathtub-planter", (48, 32), make_salvaged_bathtub_planter()),
        ("fa-deck-domino-box", (32, 32), make_deck_domino_box()),
        ("fa-captains-boot-bench", (48, 32), make_captains_boot_bench()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, VALID_RGB, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()