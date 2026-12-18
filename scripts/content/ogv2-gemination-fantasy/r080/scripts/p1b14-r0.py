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


def build_palette():
    pal = {}
    allowed_rgb = set()
    for name, shades in PALETTE_HEX.items():
        rgba_list = [hex_to_rgba(s) for s in shades]
        pal[name] = rgba_list
        for r, g, b, _ in rgba_list:
            allowed_rgb.add((r, g, b))
    return pal, allowed_rgb


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)


def stamp_grid(img, ox, oy, rows, legend):
    for dy, row in enumerate(rows):
        tokens = row.split()
        for dx, tok in enumerate(tokens):
            if tok != "." and tok in legend:
                put(img, ox + dx, oy + dy, legend[tok])


def is_border_in_mask(mask, x, y):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def validate_sprite(img, expected_w, expected_h, allowed_rgb, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_fiddle_scroll_coat_stand(pal):
    w_px, h_px = 32, 48
    img = Image.new("RGBA", (w_px, h_px), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    w = pal["wood"]
    fw = pal["floorwood"]
    dw = pal["darkwood"]
    cd = pal["cedar"]
    yl = pal["yellow"]
    ink0 = pal["ink"][0]
    asp1 = pal["asphalt"][1]

    # 1. Soft opaque contact shadow beneath broad wooden foot and hanging cloak
    fill_ellipse(img, 15.3, 43.8, 12.6, 2.7, asp1)
    fill_ellipse(img, 24.0, 42.4, 5.2, 2.2, asp1)
    fill_ellipse(img, 15.3, 43.6, 11.0, 2.0, ink0)
    fill_ellipse(img, 23.5, 42.3, 3.8, 1.5, ink0)

    # 2. Broad wooden foot (3/4 oval top plane + sculpted vertical front plinth)
    foot_mask = set()
    for y in range(34, 46):
        for x in range(2, 29):
            d_top = ((x - 15.0) / 12.0) ** 2 + ((y - 38.2) / 3.4) ** 2
            d_bot = ((x - 15.0) / 12.0) ** 2 + ((y - 41.2) / 3.4) ** 2
            in_bridge = (38.2 <= y <= 41.2) and (abs(x - 15.0) <= 12.0)
            if d_top <= 1.0 or d_bot <= 1.0 or in_bridge:
                foot_mask.add((x, y))

    for (x, y) in foot_mask:
        if is_border_in_mask(foot_mask, x, y):
            put(img, x, y, w[0])
            continue
        d_top = ((x - 15.0) / 12.0) ** 2 + ((y - 38.2) / 3.4) ** 2
        if d_top <= 1.0:
            # 3/4 top plane of the broad wooden foot
            if d_top > 0.75 and y >= 39:
                if x <= 15:
                    put(img, x, y, w[6])
                elif x <= 20:
                    put(img, x, y, w[5])
                else:
                    put(img, x, y, w[3])
            else:
                if x >= 20 and y >= 37:
                    put(img, x, y, w[2] if x >= 22 else w[3])
                elif x + (y - 35) * 1.4 < 15.5:
                    put(img, x, y, w[5] if (y == 37 and x % 3 == 0) else w[6])
                elif x < 19:
                    put(img, x, y, w[4] if (y % 2 == 0) else w[5])
                else:
                    put(img, x, y, w[3])
        else:
            # Front thickness / molded rim of foot
            if x < 10:
                put(img, x, y, w[4])
            elif x <= 17:
                put(img, x, y, w[2] if y >= 43 else w[3])
            else:
                put(img, x, y, w[1] if (x >= 22 or y >= 43) else w[2])

    # Turned wooden collar socket around neck root
    collar_mask = set()
    for y in range(33, 40):
        for x in range(9, 22):
            dt = ((x - 15.0) / 5.0) ** 2 + ((y - 35.6) / 1.7) ** 2
            db = ((x - 15.0) / 5.4) ** 2 + ((y - 37.0) / 1.9) ** 2
            if dt <= 1.0 or db <= 1.0:
                collar_mask.add((x, y))

    for (x, y) in collar_mask:
        if is_border_in_mask(collar_mask, x, y):
            put(img, x, y, w[0] if y <= 35 else w[1])
        else:
            dt = ((x - 15.0) / 5.0) ** 2 + ((y - 35.6) / 1.7) ** 2
            if dt <= 1.0:
                put(img, x, y, w[6] if x <= 14 else (w[5] if x <= 16 else w[3]))
            else:
                put(img, x, y, w[4] if x <= 14 else (w[3] if x <= 16 else w[2]))

    # 3. Fiddle neck and dark ebony fingerboard rising from collar
    for y in range(21, 36):
        if y <= 32:
            xl, xr = 12, 18
        elif y == 33:
            xl, xr = 12, 18
        else:
            xl, xr = 11, 19
        put(img, xl, y, w[0])
        put(img, xr, y, w[0])
        for x in range(xl + 1, xr):
            if x <= 13:
                put(img, x, y, fw[4] if y < 29 else w[5])
            elif x >= 17:
                put(img, x, y, w[2] if x == 18 else w[3])
            else:
                put(img, x, y, w[4] if x == 14 else w[3])

    # Ebony fingerboard + boxwood nut on front of neck
    put(img, 14, 21, cd[6])
    put(img, 15, 21, cd[5])
    put(img, 16, 21, cd[3])
    for y in range(22, 33):
        put(img, 14, y, dw[4] if y <= 27 else dw[3])
        put(img, 15, y, dw[3] if y in (24, 28, 31) else dw[2])
        put(img, 16, y, dw[1])
    hline(img, 14, 16, 33, dw[0])

    # 4. Pegbox with hollow recessed trough
    for y in range(11, 21):
        put(img, 11, y, w[0])
        put(img, 12, y, fw[5] if y <= 15 else fw[4])
        put(img, 13, y, fw[3] if y <= 16 else w[4])
        put(img, 14, y, dw[0])
        put(img, 15, y, dw[1])
        put(img, 16, y, dw[2])
        put(img, 17, y, w[3])
        put(img, 18, y, w[2])
        put(img, 19, y, w[0])
    # Internal peg shafts crossing pegbox slot
    for sy in (12, 13, 18, 19):
        put(img, 14, sy, cd[1])
        put(img, 15, sy, cd[3] if sy in (12, 18) else cd[2])
        put(img, 16, sy, cd[2] if sy in (12, 18) else cd[1])

    # Four projecting wooden tuning pegs (2 left, 2 right)
    left_peg_rows = [
        ". . 0 0 0 . . .",
        ". 0 6 6 5 0 0 0",
        "0 5 5 3 4 4 5 4",
        ". 0 2 2 2 0 0 0",
        ". . 0 0 0 . . .",
    ]
    right_peg_rows = [
        ". . . 0 0 0 . .",
        "0 0 0 5 5 4 0 .",
        "4 3 4 4 2 3 2 0",
        "0 0 0 1 1 1 0 .",
        ". . . 0 0 0 . .",
    ]
    right_peg4_rows = [
        ". . . . 0 0 0 . . .",
        "0 0 0 0 5 5 4 0 0 .",
        "5 4 4 4 4 2 4 5 3 0",
        "0 0 0 0 1 1 1 0 0 .",
        ". . . . 0 0 0 . . .",
    ]
    peg_legend = {
        "0": cd[0],
        "1": cd[1],
        "2": cd[2],
        "3": cd[3],
        "4": cd[4],
        "5": cd[5],
        "6": cd[6],
    }
    # Peg 1 (upper-left) and Peg 2 (lower-left)
    stamp_grid(img, 3, 11, left_peg_rows, peg_legend)
    stamp_grid(img, 3, 17, left_peg_rows, peg_legend)
    # Peg 3 (upper-right) and Peg 4 (lower-right, under cloak)
    stamp_grid(img, 20, 10, right_peg_rows, peg_legend)
    stamp_grid(img, 20, 16, right_peg4_rows, peg_legend)

    # 5. Chunky 3/4 spiral scroll at top (vaulted top dome + continuous front volute)
    scroll_rows = [
        ". . . 0 0 0 0 0 0 0 . . .",
        ". . 0 6 6 6 6 6 5 5 0 . .",
        ". 0 6 6 5 5 5 6 5 4 3 0 .",
        "0 6 5 4 1 1 1 1 1 5 4 2 0",
        "0 6 5 1 6 6 6 5 2 1 4 3 0",
        "0 5 4 1 6 1 1 6 4 1 4 2 0",
        "0 5 4 1 5 1 6 6 3 1 3 2 0",
        ". 0 5 1 5 4 1 1 1 4 3 0 .",
        ". 0 5 4 1 5 5 4 3 2 0 . .",
        ". . 0 5 4 3 4 3 2 0 . . .",
        ". . 0 5 4 0 0 3 3 2 0 . .",
    ]
    scroll_legend = {
        "0": w[0],
        "1": w[1],
        "2": w[2],
        "3": w[3],
        "4": w[4],
        "5": fw[4],
        "6": fw[5],
    }
    stamp_grid(img, 9, 1, scroll_rows, scroll_legend)

    # 6. Ochre cloak draped over Peg 4 (leaving peg shaft x=20 and tip x=27..29 visible)
    cloak_rows = [
        ". . . . . 0 0 0 0 . . . . .",
        ". . . . 0 4 4 4 3 0 . . . .",
        ". . . . 0 4 4 3 3 0 . . . .",
        ". . . . 0 3 4 2 1 0 . . . .",
        ". . . 0 3 3 4 3 2 2 0 . . .",
        ". . 0 3 4 3 2 3 3 2 1 0 . .",
        ". . 0 3 4 3 2 3 3 2 1 0 . .",
        ". . 0 3 4 2 1 3 3 2 2 1 0 .",
        ". . 0 3 3 2 1 3 4 3 2 1 0 .",
        ". 0 3 4 3 2 1 3 4 3 2 1 0 .",
        ". 0 3 4 3 2 1 2 4 3 2 2 1 0",
        ". 0 3 4 3 2 1 2 4 3 2 2 1 0",
        ". 0 3 4 2 1 1 2 3 4 3 2 1 0",
        ". 0 3 3 2 1 1 2 3 4 3 2 1 0",
        ". 0 3 3 2 1 1 2 3 3 3 2 1 0",
        "0 3 4 3 2 1 1 2 3 3 2 2 1 0",
        "0 3 4 3 2 1 1 2 3 3 2 2 1 0",
        "0 3 4 3 2 1 0 2 3 3 2 1 1 0",
        "0 3 3 2 2 1 0 2 3 3 2 1 1 0",
        "0 3 3 2 1 1 0 2 3 3 2 2 1 0",
        "0 3 3 2 1 1 0 1 3 3 2 2 1 0",
        "0 2 3 2 1 0 0 1 3 3 2 2 1 0",
        "0 2 3 2 1 0 . 0 2 3 2 1 1 0",
        ". 0 2 2 1 0 . 0 2 3 2 1 0 .",
        ". 0 2 1 0 . . 0 2 2 1 0 . .",
        ". . 0 0 . . . . 0 0 0 . . .",
    ]
    cloak_legend = {
        "0": yl[0],
        "1": yl[1],
        "2": yl[2],
        "3": yl[3],
        "4": yl[4],
    }
    stamp_grid(img, 17, 16, cloak_rows, cloak_legend)

    # Subtle draw touch to keep ImageDraw actively exercised without anti-aliasing
    draw.point((15, 7), fill=fw[5])
    return img


def draw_round_bun_foot_warmer(pal):
    w_px, h_px = 32, 16
    img = Image.new("RGBA", (w_px, h_px), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ak = pal["aka"]
    ink0 = pal["ink"][0]
    asp1 = pal["asphalt"][1]

    # 1. Soft opaque ground contact shadow under low loaf
    hline(img, 3, 28, 14, asp1)
    hline(img, 6, 25, 14, ink0)
    hline(img, 5, 26, 15, asp1)
    hline(img, 9, 22, 15, ink0)

    # 2. Plump round terracotta loaf mask
    row_spans = {
        1: (9, 22),
        2: (6, 25),
        3: (4, 27),
        4: (3, 28),
        5: (2, 29),
        6: (2, 29),
        7: (2, 29),
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (3, 28),
        13: (4, 27),
        14: (6, 25),
    }
    loaf_mask = set()
    for y, (xl, xr) in row_spans.items():
        for x in range(xl, xr + 1):
            loaf_mask.add((x, y))

    for (x, y) in loaf_mask:
        if is_border_in_mask(loaf_mask, x, y):
            put(img, x, y, ak[0])
            continue

        # Curved front horizon of the glazed top dome (~44% of height)
        y_rim = int(round(5.4 + 1.7 * math.cos(((x - 15.5) / 13.5) * (math.pi / 2.0))))

        if y <= y_rim:
            # Glazed top plane
            dist_tl = math.hypot((x - 9.5) / 7.5, (y - 3.0) / 3.0)
            if dist_tl < 0.85:
                put(img, x, y, ak[6])
            elif x <= 22:
                put(img, x, y, ak[5])
            else:
                put(img, x, y, ak[4])
            if y == y_rim and 6 <= x <= 24:
                put(img, x, y, ak[6] if x <= 16 else ak[5])
        else:
            # Terracotta front belly
            if y == 13:
                put(img, x, y, ak[4] if x <= 12 else (ak[3] if x <= 20 else ak[2]))
            elif x <= 6:
                put(img, x, y, ak[5] if y <= 9 else ak[4])
            elif x <= 17:
                put(img, x, y, ak[5] if x <= 14 and y <= 10 else (ak[4] if y <= 11 else ak[3]))
            elif x <= 24:
                put(img, x, y, ak[3] if y <= 11 else ak[2])
            else:
                put(img, x, y, ak[2] if y <= 10 else ak[1])

    # Glossy glaze specular highlights on top-left crown
    for gx, gy in ((7, 3), (8, 3), (7, 4), (12, 2), (13, 2)):
        put(img, gx, gy, ak[7])

    # 3. Three scored ridges across the glazed top dome
    scores = [
        # Left score
        ([(10, 2, ak[2]), (9, 3, ak[1]), (9, 4, ak[1]), (9, 5, ak[2]), (10, 6, ak[2])],
         [(11, 2, ak[7]), (10, 3, ak[7]), (10, 4, ak[6]), (10, 5, ak[6]), (11, 6, ak[5])]),
        # Center score
        ([(16, 2, ak[2]), (15, 3, ak[1]), (15, 4, ak[1]), (15, 5, ak[1]), (16, 6, ak[2])],
         [(17, 2, ak[7]), (16, 3, ak[7]), (16, 4, ak[6]), (16, 5, ak[6]), (17, 6, ak[5])]),
        # Right score
        ([(21, 2, ak[2]), (21, 3, ak[1]), (21, 4, ak[1]), (22, 5, ak[2]), (22, 6, ak[2])],
         [(22, 2, ak[6]), (22, 3, ak[6]), (22, 4, ak[5]), (23, 5, ak[5])]),
    ]
    for groove, highlight in scores:
        for sx, sy, col in groove:
            put(img, sx, sy, col)
        for sx, sy, col in highlight:
            put(img, sx, sy, col)

    # 4. Two slipper-sized arched openings across the front (x=6..13 and x=18..25)
    def carve_opening(ox, is_left):
        brow_hi = ak[6] if is_left else ak[5]
        brow_mid = ak[5] if is_left else ak[4]
        sill_hi = ak[5] if is_left else ak[4]
        sill_mid = ak[4] if is_left else ak[3]

        # Molded arch rim
        hline(img, ox + 2, ox + 5, 7, brow_hi)
        put(img, ox + 1, 8, brow_mid)
        put(img, ox + 6, 8, ak[3])

        # Hollow dark interior receding to warm terracotta sole
        hline(img, ox + 2, ox + 5, 8, ak[0])
        hline(img, ox + 1, ox + 5, 9, ak[0])
        put(img, ox + 6, 9, ak[1])

        hline(img, ox, ox + 3, 10, ak[0])
        hline(img, ox + 4, ox + 6, 10, ak[1])
        put(img, ox + 7, 10, ak[2])

        hline(img, ox, ox + 2, 11, ak[1])
        hline(img, ox + 3, ox + 6, 11, ak[2])
        put(img, ox + 7, 11, ak[1])

        # Visible 3/4 bottom threshold sill where slippers slide in
        put(img, ox, 12, ak[2])
        hline(img, ox + 1, ox + 3, 12, sill_hi)
        hline(img, ox + 4, ox + 5, 12, sill_mid)
        hline(img, ox + 6, ox + 7, 12, ak[2])

    carve_opening(6, True)
    carve_opening(18, False)

    draw.point((8, 3), fill=ak[7])
    return img


def draw_soup_pot_serving_sled(pal):
    w_px, h_px = 48, 32
    img = Image.new("RGBA", (w_px, h_px), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    rd = pal["red"]
    orng = pal["orange"]
    cr = pal["cream"]
    fol = pal["foliage"]
    cd = pal["cedar"]
    w = pal["wood"]
    st = pal["straw"]
    stl = pal["steel"]
    ink0 = pal["ink"][0]
    asp1 = pal["asphalt"][1]

    # 1. Opaque ground contact shadow under runners, sled cradle, and front tow loop
    fill_ellipse(img, 8.0, 26.5, 4.5, 1.8, asp1)
    fill_ellipse(img, 39.5, 26.5, 4.5, 1.8, asp1)
    fill_ellipse(img, 23.5, 26.6, 16.5, 2.5, asp1)
    fill_ellipse(img, 23.5, 28.4, 10.2, 1.8, asp1)

    fill_ellipse(img, 8.0, 26.4, 3.2, 1.2, ink0)
    fill_ellipse(img, 39.5, 26.4, 3.2, 1.2, ink0)
    fill_ellipse(img, 23.5, 26.4, 14.5, 1.8, ink0)
    fill_ellipse(img, 23.5, 28.2, 8.5, 1.2, ink0)

    # 2. Rear runner blades receding in 3/4 view + wooden sled cross-slats
    for y in range(8, 20):
        lx = 7 - (y - 8) // 5
        put(img, lx, y, cd[0])
        put(img, lx + 1, y, cd[5])
        put(img, lx + 2, y, cd[4])
        put(img, lx + 3, y, cd[0])

        rx = 37 + (y - 8) // 5
        put(img, rx, y, cd[0])
        put(img, rx + 1, y, cd[4])
        put(img, rx + 2, y, cd[2])
        put(img, rx + 3, y, cd[0])

    # Mid cross-slat bridging runners behind pot
    hline(img, 7, 40, 15, w[0])
    hline(img, 7, 40, 16, w[5])
    hline(img, 7, 40, 17, w[3])
    hline(img, 7, 40, 18, w[0])

    # Front sled crossbeam / wooden cradle platform
    hline(img, 7, 40, 20, w[0])
    for x in range(7, 41):
        put(img, x, 21, w[6] if x < 15 else (w[2] if x <= 32 else w[4]))
        put(img, x, 22, w[5] if x < 15 else (w[2] if x <= 32 else w[3]))
        put(img, x, 23, w[4] if x < 16 else (w[3] if x <= 31 else w[2]))
        put(img, x, 24, w[3] if x < 16 else (w[2] if x <= 31 else w[1]))
    for gx in (12, 23, 35):
        vline(img, gx, 23, 24, w[1])
    hline(img, 7, 40, 25, w[0])

    # 3. Broad red soup pot sitting between the runners
    # Side ear handles
    left_ear = [
        ". 0 0 0",
        "0 5 4 4",
        "0 4 . 0",
        "0 3 . 0",
        "0 2 2 2",
        ". 0 0 0",
    ]
    right_ear = [
        "0 0 0 .",
        "3 3 4 0",
        "0 . 2 0",
        "0 . 2 0",
        "1 1 1 0",
        "0 0 0 .",
    ]
    ear_legend = {"0": rd[0], "1": rd[1], "2": rd[2], "3": rd[3], "4": rd[4], "5": rd[5]}
    stamp_grid(img, 7, 9, left_ear, ear_legend)
    stamp_grid(img, 37, 9, right_ear, ear_legend)

    # Broad pot body mask
    pot_mask = set()
    for y in range(1, 24):
        for x in range(10, 38):
            d_rim = ((x - 23.5) / 13.6) ** 2 + ((y - 7.0) / 5.6) ** 2
            d_base = ((x - 23.5) / 11.8) ** 2 + ((y - 19.2) / 4.2) ** 2
            in_belly = False
            if 7 <= y <= 19:
                rx_y = 13.6 if y <= 11 else 13.6 - 1.8 * (((y - 11.0) / 8.0) ** 2)
                if abs(x - 23.5) <= rx_y:
                    in_belly = True
            if d_rim <= 1.0 or d_base <= 1.0 or in_belly:
                pot_mask.add((x, y))

    for (x, y) in pot_mask:
        if is_border_in_mask(pot_mask, x, y):
            put(img, x, y, rd[0])
            continue
        d_rim = ((x - 23.5) / 13.6) ** 2 + ((y - 7.0) / 5.6) ** 2
        if d_rim <= 1.0:
            # Rolled top pot rim
            if x + y < 27:
                put(img, x, y, rd[5])
            elif x + y < 35:
                put(img, x, y, rd[4])
            elif x < 33:
                put(img, x, y, rd[3])
            else:
                put(img, x, y, rd[2])
        else:
            # Broad curved pot belly
            nx = (x - 23.5) / 13.5
            ny = (y - 11.5) / 11.5
            if d_rim <= 1.22 and y >= 11:
                put(img, x, y, rd[2] if nx < -0.2 else rd[1])
            elif -0.75 <= nx <= -0.46 and 0.16 <= ny <= 0.56:
                put(img, x, y, rd[5])
            elif -0.88 <= nx <= -0.20 and ny < 0.78:
                put(img, x, y, rd[4])
            elif -0.95 <= nx <= 0.26 and ny < 0.86:
                put(img, x, y, rd[3])
            elif nx <= 0.66 and ny < 0.93:
                put(img, x, y, rd[2])
            else:
                put(img, x, y, rd[1])

    # 4. Open top interior: inner pot wall, savory broth, and pale dumplings
    inner_mask = set()
    for y in range(3, 12):
        for x in range(12, 36):
            d_in = ((x - 23.5) / 11.2) ** 2 + ((y - 7.2) / 4.0) ** 2
            if d_in <= 1.0:
                inner_mask.add((x, y))

    for (x, y) in inner_mask:
        d_broth = ((x - 23.5) / 10.6) ** 2 + ((y - 7.9) / 3.3) ** 2
        if is_border_in_mask(inner_mask, x, y) and y <= 5:
            put(img, x, y, rd[0] if x < 22 else rd[1])
        elif d_broth > 1.0 and y <= 7:
            # Inner pot wall above broth level (shadowed left, illuminated right)
            if x < 18:
                put(img, x, y, rd[0])
            elif x < 24:
                put(img, x, y, rd[1])
            elif x < 30:
                put(img, x, y, rd[2])
            else:
                put(img, x, y, rd[3])
        else:
            # Rich golden soup broth
            if x < 16 or y <= 5:
                put(img, x, y, orng[2])
            elif (x + y) % 5 == 0:
                put(img, x, y, orng[4])
            else:
                put(img, x, y, orng[3])

    # Five plump pale dumplings bobbing inside the open soup pot
    def draw_dumpling(cx, cy, wide=False):
        w_half = 3 if wide else 2
        # Broth meniscus ring
        for bx in range(cx - w_half, cx + w_half + 1):
            if (bx, cy + 1) in inner_mask:
                put(img, bx, cy + 1, orng[2])
        # Top crown of steamed dumpling
        for dx in range(-w_half + 1, w_half):
            px, py = cx + dx, cy - 1
            if (px, py) in inner_mask:
                col = cr[6] if dx <= 0 else cr[5]
                put(img, px, py, col)
        # Plump middle body + pinched pleat dot
        for dx in range(-w_half, w_half + 1):
            px, py = cx + dx, cy
            if (px, py) in inner_mask:
                if dx == -w_half:
                    col = cr[5]
                elif dx == -1:
                    col = cr[6]
                elif dx == 0:
                    col = cr[3]
                elif dx < w_half:
                    col = cr[4]
                else:
                    col = cr[3]
                put(img, px, py, col)
        # Submerged lower edge
        for dx in range(-w_half + 1, w_half):
            px, py = cx + dx, cy + 1
            if (px, py) in inner_mask:
                put(img, px, py, cr[3] if dx < 0 else cr[2])

    draw_dumpling(18, 6, False)
    draw_dumpling(27, 6, False)
    draw_dumpling(16, 9, False)
    draw_dumpling(30, 8, False)
    draw_dumpling(23, 9, True)

    # Tiny green scallion garnish specks in broth pockets
    for hx, hy, hcol in ((22, 6, fol[5]), (20, 8, fol[4]), (27, 9, fol[5]), (33, 8, fol[4])):
        if (hx, hy) in inner_mask:
            put(img, hx, hy, hcol)

    # Crisp inner front rim edge overlapping broth/dumplings
    for x in range(13, 35):
        for y in range(9, 13):
            if (x, y) not in inner_mask and (x, y) in pot_mask:
                if (x, y - 1) in inner_mask:
                    put(img, x, y, rd[4] if x < 23 else rd[3])

    # 5. Upturned wooden runners (scrolled front prows flanking the pot)
    left_runner_prow = [
        ". . 0 0 0 0 . . .",
        ". 0 6 6 5 5 0 . .",
        "0 6 5 4 0 4 3 0 .",
        "0 6 4 0 . 0 2 0 .",
        "0 6 4 0 . . 0 . .",
        "0 5 5 4 0 . . . .",
        ". 0 5 5 4 0 . . .",
        ". 0 5 4 4 3 0 . .",
        ". . 0 5 4 3 3 0 .",
        ". . 0 5 4 3 2 2 0",
        ". . . 0 5 4 3 2 0",
        ". . . 0 4 4 3 2 1",
        ". . . . 0 4 3 2 1",
        ". . . . . 0 0 0 0",
    ]
    left_runner_legend = {
        "0": cd[0],
        "1": cd[1],
        "2": cd[2],
        "3": cd[3],
        "4": cd[4],
        "5": cd[5],
        "6": cd[6],
    }
    right_runner_prow = [
        " ".join(reversed(row.split())) for row in left_runner_prow
    ]
    right_runner_legend = {
        "0": cd[0],
        "1": cd[1],
        "2": cd[1],
        "3": cd[2],
        "4": cd[3],
        "5": cd[4],
        "6": cd[5],
    }
    stamp_grid(img, 2, 13, left_runner_prow, left_runner_legend)
    stamp_grid(img, 37, 13, right_runner_prow, right_runner_legend)

    # 6. Thick braided tow loop tucked against the front crossbeam
    tow_loop_rows = [
        ". R M R . . . . . . . . . . . . . . R M R .",
        "0 5 4 0 . . . . . . . . . . . . . . 0 4 3 0",
        "0 4 5 3 0 D D D D D D D D D D D D 0 3 4 2 0",
        ". 0 4 5 3 0 0 0 0 0 0 0 0 0 0 0 0 3 4 2 0 .",
        ". . 0 4 5 4 3 5 4 2 5 4 2 5 4 2 4 3 2 0 . .",
        ". . . 0 2 3 2 1 3 4 1 3 4 1 3 4 2 1 0 . . .",
        ". . . . 0 0 0 0 0 0 0 0 0 0 0 0 0 0 . . . .",
    ]
    tow_legend = {
        "R": stl[1],
        "M": stl[4],
        "D": w[1],
        "0": st[0],
        "1": st[1],
        "2": st[2],
        "3": st[3],
        "4": st[4],
        "5": st[5],
    }
    stamp_grid(img, 13, 22, tow_loop_rows, tow_legend)

    draw.point((22, 9), fill=cr[6])
    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = str(pathlib.Path(sys.argv[1]))
    os.makedirs(out_dir, exist_ok=True)

    pal, allowed_rgb = build_palette()

    sprites = [
        ("fa-fiddle-scroll-coat-stand", 32, 48, draw_fiddle_scroll_coat_stand(pal)),
        ("fa-round-bun-foot-warmer", 32, 16, draw_round_bun_foot_warmer(pal)),
        ("fa-soup-pot-serving-sled", 48, 32, draw_soup_pot_serving_sled(pal)),
    ]

    for sprite_id, exp_w, exp_h, img in sprites:
        validate_sprite(img, exp_w, exp_h, allowed_rgb, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()