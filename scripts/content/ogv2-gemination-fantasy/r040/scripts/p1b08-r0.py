import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB: set[tuple[int, int, int]] = set()
RAMP: dict[str, list[tuple[int, int, int, int]]] = {}
for ramp_name, hex_list in PALETTE.items():
    RAMP[ramp_name] = [hex_to_rgba(c) for c in hex_list]
    for c in hex_list:
        rgba = hex_to_rgba(c)
        ALLOWED_RGB.add((rgba[0], rgba[1], rgba[2]))


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        set_px(img, x, y, color)


def add_outline_4(layer: Image.Image, outline_color: tuple[int, int, int, int]) -> None:
    w, h = layer.size
    px = layer.load()
    to_outline = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] == 255:
                        to_outline.append((x, y))
                        break
    for x, y in to_outline:
        px[x, y] = outline_color


def composite_binary(dst: Image.Image, src: Image.Image) -> None:
    w, h = dst.size
    dpx = dst.load()
    spx = src.load()
    for y in range(h):
        for x in range(w):
            if spx[x, y][3] == 255:
                dpx[x, y] = spx[x, y]


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: pure black #000000 forbidden at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )


def draw_quill_rocking_cradle() -> Image.Image:
    w, h = 48, 32
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    sh0 = RAMP["asphalt"][0]
    sh1 = RAMP["pavement"][0]

    iv_out = RAMP["cream"][0]
    iv_dk = RAMP["cream"][1]
    iv_sh = RAMP["cream"][2]
    iv_md = RAMP["cream"][3]
    iv_lt = RAMP["cream"][4]
    iv_bri = RAMP["cream"][5]
    iv_hi = RAMP["cream"][6]

    v_out = RAMP["ink"][0]
    v_dk = RAMP["ink"][1]
    v_md1 = RAMP["ink"][2]
    v_plm = RAMP["rooftile"][1]
    v_md2 = RAMP["concrete"][1]
    v_lt1 = RAMP["white"][0]
    v_lt2 = RAMP["white"][1]
    v_hi = RAMP["white"][2]

    b_sh = RAMP["pink"][2]
    b_md = RAMP["pink"][3]
    b_lt = RAMP["pink"][4]

    p_sh = RAMP["white"][3]
    p_md = RAMP["white"][5]
    p_hi = RAMP["white"][6]

    # 1. Soft opaque contact shadow under the curved runners
    hline(canvas, 13, 31, 30, sh1)
    hline(canvas, 10, 34, 29, sh1)
    hline(canvas, 15, 29, 29, sh0)
    hline(canvas, 12, 32, 28, sh0)
    hline(canvas, 9, 12, 24, sh1)
    hline(canvas, 31, 35, 24, sh1)

    # 2. Back carved ivory quill runner (left pointed nib + right broad feather tip)
    back_quill = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    back_nib_cols = {
        5: (11, 11),
        6: (11, 12),
        7: (12, 14),
        8: (13, 15),
        9: (14, 16),
        10: (15, 17),
    }
    for x, (y0, y1) in back_nib_cols.items():
        for y in range(y0, y1 + 1):
            if y == y0:
                c = iv_bri
            elif y == y1:
                c = iv_sh
            else:
                c = iv_md
            set_px(back_quill, x, y, c)

    back_plume_rows = {
        3: (37, 38, 38),
        4: (35, 39, 38),
        5: (33, 40, 37),
        6: (32, 40, 37),
        7: (33, 39, 36),
        8: (31, 40, 36),
        9: (31, 40, 35),
        10: (31, 39, 35),
        11: (31, 37, 34),
        12: (31, 38, 34),
        13: (31, 37, 33),
        14: (31, 36, 33),
        15: (31, 35, 32),
    }
    for y, (x0, x1, xr) in back_plume_rows.items():
        for x in range(x0, x1 + 1):
            if x == xr:
                c = iv_bri
            elif x == xr + 1:
                c = iv_sh
            elif x < xr:
                if x == x0 or y <= 4:
                    c = iv_bri
                elif (x + y) % 3 == 0:
                    c = iv_md
                else:
                    c = iv_lt
            else:
                if (x + y) % 3 == 0:
                    c = iv_dk
                elif x >= x1 - 1:
                    c = iv_sh
                else:
                    c = iv_md
            set_px(back_quill, x, y, c)

    add_outline_4(back_quill, iv_out)
    set_px(back_quill, 4, 10, iv_out)
    set_px(back_quill, 6, 12, iv_out)  # carved nib slit
    composite_binary(canvas, back_quill)

    # 3. Hoodless violet cradle body (3/4 top-down open bed + carved violet front)
    cradle = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(cradle)

    # Back rail top plane and corner post finials
    cdraw.rectangle([10, 9, 31, 10], fill=v_lt1)
    hline(cradle, 11, 26, 9, v_lt2)
    set_px(cradle, 10, 8, v_hi)
    set_px(cradle, 11, 8, v_lt2)
    set_px(cradle, 30, 8, v_lt1)
    set_px(cradle, 31, 8, v_md2)

    # Slanted 3/4 left footboard and right headboard top planes
    for i in range(6):
        y = 9 + i
        xl = 10 - (i // 2)
        hline(cradle, xl, xl + 2, y, v_hi if i < 3 else v_lt2)
        xr = 30 + (i // 2)
        hline(cradle, xr, xr + 2, y, v_lt1 if i < 3 else v_md2)

    # Open hoodless bed interior: quilted blanket + plump pillow
    hline(cradle, 11, 25, 11, v_dk)
    for y in range(12, 15):
        for x in range(11, 25):
            if (x + y) % 4 == 0:
                c = b_sh
            elif y == 12 and x < 21:
                c = b_lt
            else:
                c = b_md
            set_px(cradle, x, y, c)
    vline(cradle, 25, 11, 14, p_sh)
    for y in range(11, 15):
        for x in range(26, 31):
            if y == 11 or (y == 12 and x <= 28):
                c = p_hi
            elif y == 14 or x == 30:
                c = p_sh
            else:
                c = p_md
            set_px(cradle, x, y, c)

    # Front rail 3/4 top surface + front corner finials
    set_px(cradle, 8, 14, v_hi)
    set_px(cradle, 9, 14, v_lt2)
    set_px(cradle, 32, 14, v_lt2)
    set_px(cradle, 33, 14, v_lt1)
    hline(cradle, 10, 31, 14, v_out)
    hline(cradle, 8, 22, 15, v_hi)
    hline(cradle, 23, 33, 15, v_lt2)
    hline(cradle, 8, 23, 16, v_lt1)
    hline(cradle, 24, 33, 16, v_md2)

    # Front face of violet cradle tub with 3 recessed carved plum-violet panels
    hline(cradle, 9, 32, 17, v_dk)
    for y in range(17, 23):
        set_px(cradle, 8, y, v_lt1 if y < 20 else v_md2)
        set_px(cradle, 9, y, v_md2 if y < 21 else v_md1)
        set_px(cradle, 32, y, v_md1)
        set_px(cradle, 33, y, v_dk)

    for y in range(18, 23):
        for x in range(10, 32):
            if x in (15, 16, 24, 25):
                c = v_lt1 if x in (15, 24) and y < 21 else v_md2
            else:
                is_left_edge = x in (10, 17, 26)
                if y == 18 or is_left_edge:
                    c = v_dk
                elif y == 22:
                    c = v_md1
                else:
                    c = v_plm if (x + y) % 2 == 0 else v_md1
            set_px(cradle, x, y, c)

    hline(cradle, 10, 31, 23, v_dk)
    hline(cradle, 13, 28, 23, v_md1)

    # Rocker mounting struts connecting violet cradle to front ivory quill
    cdraw.rectangle([13, 24, 14, 25], fill=v_md1)
    cdraw.rectangle([27, 24, 28, 25], fill=v_dk)

    add_outline_4(cradle, v_out)
    composite_binary(canvas, cradle)

    # 4. Front carved ivory quill runner & broad rising feather tip
    front_quill = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rocker_cols = {
        3: (18, 18),
        4: (18, 19),
        5: (19, 21),
        6: (20, 22),
        7: (21, 23),
        8: (22, 24),
        9: (23, 25),
        10: (23, 25),
        11: (24, 26),
        12: (24, 26),
        13: (25, 27),
        14: (25, 27),
        15: (25, 27),
        16: (26, 28),
        17: (26, 28),
        18: (26, 28),
        19: (26, 28),
        20: (26, 28),
        21: (26, 28),
        22: (26, 28),
        23: (26, 28),
        24: (26, 28),
        25: (26, 28),
        26: (25, 27),
        27: (25, 27),
        28: (25, 27),
        29: (24, 26),
        30: (24, 26),
        31: (23, 25),
        32: (23, 25),
        33: (22, 24),
        34: (21, 23),
    }
    for x, (y0, y1) in rocker_cols.items():
        for y in range(y0, y1 + 1):
            if x in (13, 28) and y > y0:
                c = iv_sh  # carved collar ring under strut
            elif y == y0:
                c = iv_hi if x < 26 else iv_bri
            elif y == y1:
                c = iv_sh if x < 27 else iv_dk
            else:
                c = iv_lt if x < 24 else iv_md
            set_px(front_quill, x, y, c)

    front_plume_rows = {
        6: (43, 44, 44),
        7: (41, 45, 43),
        8: (39, 45, 42),
        9: (38, 45, 42),
        10: (37, 45, 41),
        11: (38, 44, 41),
        12: (36, 45, 40),
        13: (36, 45, 40),
        14: (35, 44, 39),
        15: (35, 42, 39),
        16: (35, 43, 38),
        17: (35, 43, 38),
        18: (35, 42, 37),
        19: (34, 41, 37),
        20: (34, 40, 36),
        21: (34, 38, 36),
        22: (34, 37, 35),
    }
    for y, (x0, x1, xr) in front_plume_rows.items():
        for x in range(x0, x1 + 1):
            if x == xr:
                c = iv_hi
            elif x == xr + 1:
                c = iv_md
            elif x < xr:
                if x == x0 or y <= 8:
                    c = iv_hi
                elif (x + y) % 3 == 0:
                    c = iv_md
                else:
                    c = iv_bri if x <= x0 + 1 else iv_lt
            else:
                if (x + y) % 3 == 0:
                    c = iv_dk if x >= x1 - 1 else iv_sh
                elif x == x1:
                    c = iv_sh
                else:
                    c = iv_lt if y < 13 else iv_md
            set_px(front_quill, x, y, c)

    add_outline_4(front_quill, iv_out)
    set_px(front_quill, 2, 17, iv_out)
    set_px(front_quill, 5, 20, iv_out)  # carved nib slit
    set_px(front_quill, 6, 21, iv_out)  # carved nib hole
    composite_binary(canvas, front_quill)

    return canvas


def draw_moon_pocket_watch() -> Image.Image:
    w, h = 32, 32
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    sh0 = RAMP["asphalt"][0]
    sh1 = RAMP["pavement"][0]

    br_out = RAMP["yellow"][0]
    br_dk = RAMP["straw"][1]
    br_sh = RAMP["yellow"][1]
    br_md = RAMP["yellow"][2]
    br_lt = RAMP["yellow"][3]
    br_bri = RAMP["yellow"][4]
    br_hi = RAMP["yellow"][5]

    bl_out = RAMP["blue"][0]
    bl_dk = RAMP["blue"][1]
    bl_md = RAMP["blue"][2]
    bl_lt = RAMP["blue"][3]
    bl_bri = RAMP["blue"][4]
    bl_hi = RAMP["blue"][5]

    # 1. Floor contact shadow
    hline(canvas, 6, 22, 30, sh1)
    hline(canvas, 4, 24, 29, sh1)
    hline(canvas, 8, 20, 29, sh0)
    hline(canvas, 5, 23, 28, sh0)
    hline(canvas, 26, 29, 23, sh1)

    # 2. Upright crescent-cut brass lid behind the dial
    lid = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(2, 14):
        for x in range(5, 24):
            nx = (x - 14.0) / 9.2
            ny = (y - 7.8) / 5.8
            if nx * nx + ny * ny <= 1.0:
                # 3/4 top rim thickness along upper arc + brushed concave inner face
                if y == 2 or (y == 3 and (x <= 8 or x >= 20)):
                    c = br_hi if x < 14 else (br_bri if x < 18 else br_lt)
                elif y == 3:
                    c = br_bri if x < 14 else br_lt
                elif y == 4 and 8 <= x <= 19:
                    c = br_sh
                else:
                    if x + y < 22:
                        c = br_lt
                    elif x + y == 23 or x + y == 24:
                        c = br_bri
                    elif x > 19:
                        c = br_sh
                    else:
                        c = br_md
                set_px(lid, x, y, c)

    add_outline_4(lid, br_out)

    # Explicit crescent-moon cutout pierced right through the upright brass lid
    crescent_hole = {
        4: (15, 16),
        5: (13, 15),
        6: (12, 14),
        7: (12, 14),
        8: (12, 14),
        9: (13, 15),
        10: (15, 16),
    }
    hole_pts: set[tuple[int, int]] = set()
    for y, (x0, x1) in crescent_hole.items():
        for x in range(x0, x1 + 1):
            hole_pts.add((x, y))
            lid.putpixel((x, y), (0, 0, 0, 0))

    for x, y in hole_pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in hole_pts and lid.getpixel((nx, ny))[3] == 255:
                set_px(lid, nx, ny, br_out)

    # Catch-light bevel along lower-left curve of the crescent cutout
    for x, y in ((10, 6), (10, 7), (10, 8), (11, 9), (14, 11), (15, 11)):
        set_px(lid, x, y, br_hi if y <= 8 else br_bri)

    composite_binary(canvas, lid)

    # 3. Side winding stem, knurled crown, and open pocket-watch bow ring
    crown = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(19, 22):
        set_px(crown, 25, y, br_lt if y == 19 else br_md)
        set_px(crown, 26, y, br_md if y < 21 else br_sh)
    for y in range(18, 23):
        c = br_hi if y == 18 else (br_bri if y == 19 else (br_lt if y == 20 else br_sh))
        set_px(crown, 27, y, c)
    # Bow ring extending to x=30 with open gap at (29, 20)
    for x, y in ((28, 18), (29, 18), (29, 19), (30, 19), (30, 20), (30, 21), (29, 21), (28, 22)):
        set_px(crown, x, y, br_bri if y <= 19 else br_md)
    add_outline_4(crown, br_out)
    crown.putpixel((29, 20), (0, 0, 0, 0))
    composite_binary(canvas, crown)

    # 4. Horizontal open watch body lying flat on floor (top bezel + blue dial + 4px front wall)
    body = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for x in range(3, 26):
        dx_norm = (x - 14.0) / 11.4
        if abs(dx_norm) > 1.0:
            continue
        span = math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
        y_top = int(round(18.5 - 4.7 * span))
        y_rim = int(round(18.5 + 4.7 * span))
        y_bot = int(round(22.3 + 4.7 * span))

        # Top plane: brass bezel around recessed blue dial
        for y in range(y_top, y_rim + 1):
            dial_nx = (x - 14.0) / 9.0
            dial_ny = (y - 18.6) / 3.5
            if dial_nx * dial_nx + dial_ny * dial_ny <= 1.0:
                # Blue dial shading with inner bezel overhang shadow
                if dial_ny < -0.62 or (dial_nx < -0.68 and dial_ny < 0.0):
                    c = bl_out
                elif dial_nx + dial_ny < -0.35:
                    c = bl_dk
                elif dial_nx + dial_ny < 0.45:
                    c = bl_md
                elif dial_nx + dial_ny < 0.95:
                    c = bl_lt
                else:
                    c = bl_bri
                set_px(body, x, y, c)
            else:
                # Polished brass bezel top plane
                if y == y_rim and 7 <= x <= 18:
                    c = br_hi if x <= 13 else br_bri
                elif x + y < 29:
                    c = br_hi if x < 12 else br_bri
                elif x < 18:
                    c = br_lt
                else:
                    c = br_md if y < 20 else br_sh
                set_px(body, x, y, c)

        # Cylindrical front brass case wall (3/4 front depth with vertical reeding)
        for y in range(y_rim + 1, y_bot + 1):
            if y == y_rim + 1:
                c = br_sh if x > 14 else br_md
            else:
                if x <= 5:
                    c = br_md if x == 3 else br_lt
                elif 6 <= x <= 9:
                    c = br_hi if x in (7, 8) and y < y_bot else br_bri
                elif 10 <= x <= 17:
                    c = br_lt if x % 2 == 0 else br_md
                elif 18 <= x <= 21:
                    c = br_md if x % 2 == 0 else br_sh
                else:
                    c = br_dk if x >= 24 else br_sh
            set_px(body, x, y, c)

    # Dial cardinal hour ticks
    set_px(body, 14, 16, bl_hi)
    set_px(body, 14, 21, bl_hi)
    set_px(body, 6, 18, bl_hi)
    set_px(body, 22, 18, bl_hi)

    # Two thick (2px) gold hands + dial drop shadow for crisp 1x readability
    hour_top = [(13, 18), (12, 18), (11, 17), (10, 17), (9, 16)]
    hour_bot = [(13, 19), (12, 19), (11, 18), (10, 18), (9, 17)]
    min_top = [(15, 18), (16, 18), (17, 19), (18, 19), (19, 19), (20, 20)]
    min_bot = [(15, 19), (16, 19), (17, 20), (18, 20), (19, 20), (20, 21)]

    for sx, sy in hour_bot + min_bot:
        if body.getpixel((sx, sy + 1))[3] == 255:
            set_px(body, sx, sy + 1, bl_out)

    for hx, hy in hour_bot:
        set_px(body, hx, hy, br_bri if hx >= 11 else br_lt)
    for hx, hy in hour_top:
        set_px(body, hx, hy, br_hi)

    for mx, my in min_bot:
        set_px(body, mx, my, br_lt if mx <= 18 else br_md)
    for mx, my in min_top:
        set_px(body, mx, my, br_hi if mx <= 17 else br_bri)

    # Central gold pivot pin
    set_px(body, 14, 18, br_hi)
    set_px(body, 14, 19, br_bri)
    set_px(body, 14, 20, br_sh)

    add_outline_4(body, br_out)

    # 3-knuckle brass barrel hinge uniting base and upright lid
    hline(body, 11, 17, 12, br_out)
    hline(body, 11, 17, 14, br_out)
    for x in range(11, 18):
        if x in (11, 17):
            set_px(body, x, 13, br_out)
        elif x in (12, 14, 16):
            set_px(body, x, 13, br_hi if x <= 14 else br_lt)
        else:
            set_px(body, x, 13, br_sh)

    composite_binary(canvas, body)
    return canvas


def draw_thunderbolt_bookend() -> Image.Image:
    w, h = 32, 32
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    sh0 = RAMP["asphalt"][0]
    sh1 = RAMP["pavement"][0]

    ir_out = RAMP["steel"][0]
    ir_dk = RAMP["steel"][1]
    ir_sh = RAMP["steel"][2]
    ir_md = RAMP["steel"][3]
    ir_lt = RAMP["steel"][4]
    ir_bri = RAMP["steel"][5]
    ir_hi = RAMP["steel"][6]

    yl_out = RAMP["yellow"][0]
    yl_dk = RAMP["yellow"][1]
    yl_sh = RAMP["yellow"][2]
    yl_md = RAMP["yellow"][3]
    yl_lt = RAMP["yellow"][4]
    yl_hi = RAMP["yellow"][5]

    bk_out = RAMP["navy"][0]
    bk_dk = RAMP["navy"][1]
    bk_md = RAMP["navy"][2]
    bk_lt = RAMP["navy"][3]
    bk_bri = RAMP["navy"][4]
    bk_hi = RAMP["navy"][5]

    pg_out = RAMP["cream"][0]
    pg_sh = RAMP["cream"][2]
    pg_md = RAMP["cream"][3]
    pg_lt = RAMP["cream"][4]
    pg_hi = RAMP["cream"][6]

    # 1. Ground contact shadow under L-base and book
    hline(canvas, 3, 28, 30, sh1)
    hline(canvas, 2, 29, 29, sh1)
    hline(canvas, 4, 27, 29, sh0)
    hline(canvas, 2, 28, 28, sh0)

    # 2. L-shaped forged iron base (vertical left upright + horizontal floor plate)
    iron = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Vertical arm 3/4 top plane (x=2..4, y=15..17)
    hline(iron, 2, 4, 15, ir_hi)
    hline(iron, 2, 4, 16, ir_lt)
    set_px(iron, 2, 16, ir_bri)
    hline(iron, 2, 4, 17, ir_hi)

    # Vertical arm front face (x=2..4, y=18..27)
    for y in range(18, 28):
        set_px(iron, 2, y, ir_lt if y < 23 else ir_md)
        set_px(iron, 3, y, ir_md if y < 23 else ir_sh)
        set_px(iron, 4, y, ir_sh if y < 24 else ir_dk)
    # Forged rivet on vertical arm
    set_px(iron, 3, 20, ir_hi)
    set_px(iron, 3, 21, ir_dk)

    # Horizontal floor plate 3/4 top plane (x=5..17, y=23..25)
    for y in range(23, 26):
        for x in range(5, 18):
            if y == 25:
                c = ir_bri if x < 12 else ir_lt
            elif 8 <= x <= 12:
                c = ir_dk if y == 23 else ir_sh  # cast shadow under bolt mount
            else:
                c = ir_lt if x < 9 else ir_md
            set_px(iron, x, y, c)
    set_px(iron, 6, 24, ir_hi)  # rivet on top plate

    # Horizontal plate front thickness edge continuous with vertical leg (x=2..17, y=26..27)
    for x in range(5, 18):
        set_px(iron, x, 26, ir_sh if x < 12 else ir_dk)
        set_px(iron, x, 27, ir_dk)
    set_px(iron, 15, 26, ir_lt)  # side rivet

    add_outline_4(iron, ir_out)
    hline(iron, 2, 4, 18, ir_dk)  # subtle crease below top bevel
    composite_binary(canvas, iron)

    # 3. One broad indigo hardcover book in strict 3/4 top-down view (x=17..30, y=2..28)
    book = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Top plane (y=3..8): back cover board, rounded spine cap, striped cream page block, front rim
    hline(book, 18, 24, 3, bk_hi)
    hline(book, 25, 29, 3, bk_bri)
    for y in range(4, 8):
        set_px(book, 18, y, bk_hi if y <= 5 else bk_bri)
        set_px(book, 19, y, bk_lt)
        for x in range(20, 30):
            if y in (5, 7):
                c = pg_hi if x < 28 else pg_lt
            elif y == 4:
                c = pg_lt if x < 29 else pg_md
            else:
                c = pg_md if x < 29 else pg_sh
            set_px(book, x, y, c)
    hline(book, 18, 24, 8, bk_hi)
    hline(book, 25, 28, 8, bk_bri)
    set_px(book, 29, 8, bk_lt)

    # Spine + broad indigo front cover + right fore-edge pages (y=9..27)
    for y in range(9, 28):
        # Rounded left spine (x=18..19) and spine hinge groove (x=20)
        if y in (11, 16, 22):
            set_px(book, 18, y, bk_hi)
            set_px(book, 19, y, bk_bri)
        elif y in (12, 17, 23):
            set_px(book, 18, y, bk_md)
            set_px(book, 19, y, bk_dk)
        else:
            set_px(book, 18, y, bk_bri if y < 17 else bk_lt)
            set_px(book, 19, y, bk_md if y < 20 else bk_dk)
        set_px(book, 20, y, bk_dk)

        # Broad indigo front cover (x=21..28)
        for x in range(21, 29):
            if x + y < 37:
                c = bk_lt
            elif x >= 26 and y >= 22:
                c = bk_dk
            else:
                c = bk_md
            set_px(book, x, y, c)

        # Right fore-edge cream page block sliver (x=29)
        if y < 27:
            set_px(book, 29, y, pg_md if y < 18 else pg_sh)
        else:
            set_px(book, 29, y, bk_dk)

    # Embossed decorative border & central diamond motif on the broad indigo cover
    hline(book, 22, 27, 11, bk_bri)
    hline(book, 22, 27, 25, bk_dk)
    hline(book, 22, 27, 24, bk_bri)
    vline(book, 22, 11, 24, bk_bri)
    vline(book, 27, 12, 24, bk_lt)
    for dx, dy, col in (
        (24, 16, bk_hi),
        (25, 16, bk_bri),
        (23, 17, bk_hi),
        (24, 17, bk_hi),
        (25, 17, bk_bri),
        (26, 17, bk_lt),
        (24, 18, bk_bri),
        (25, 18, bk_lt),
        (25, 19, bk_dk),
    ):
        set_px(book, dx, dy, col)

    add_outline_4(book, bk_out)
    # Use warm page-dark outline specifically on the exposed right page edge
    vline(book, 30, 4, 26, pg_out)
    composite_binary(canvas, book)

    # 4. Thick 3D yellow lightning bolt rising from iron base and bracing book with upper point
    bolt = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Row tuple: y -> (x_start, x_end, top_bevel_width)
    bolt_rows = {
        6: (15, 17, 3),
        7: (14, 17, 2),
        8: (13, 16, 2),
        9: (12, 15, 2),
        10: (11, 14, 2),
        11: (10, 13, 2),
        12: (9, 12, 2),
        13: (8, 14, 2),
        14: (7, 14, 2),
        15: (7, 14, 1),
        16: (11, 14, 1),
        17: (10, 13, 1),
        18: (10, 13, 1),
        19: (9, 12, 1),
        20: (9, 12, 1),
        21: (9, 11, 1),
        22: (8, 11, 1),
        23: (8, 11, 1),
    }
    for y, (x0, x1, bev) in bolt_rows.items():
        for x in range(x0, x1 + 1):
            if x < x0 + bev:
                c = yl_hi if y <= 18 else yl_lt
            elif y == 13 and x >= 13:
                # 3/4 top bevel plane on the jutting right zig-zag knee
                c = yl_hi
            elif y == 15 and x <= 10:
                # Lower front lip of the outer-left zig-zag knee
                c = yl_md if x <= 8 else yl_sh
            elif x == x1 and y >= 15:
                c = yl_sh if y < 22 else yl_dk
            elif y >= 22:
                c = yl_md if x <= x0 + 1 else yl_dk
            else:
                c = yl_lt if x <= x0 + bev else yl_md
            set_px(bolt, x, y, c)

    add_outline_4(bolt, yl_out)
    # Sharp upper point directly bracing the upper spine of the broad indigo book at x=17
    set_px(bolt, 17, 6, yl_hi)
    set_px(bolt, 17, 7, yl_lt)
    set_px(bolt, 17, 8, yl_out)

    composite_binary(canvas, bolt)
    # Subtle brace indentation shadow on the book spine right where the bolt point presses in
    set_px(canvas, 18, 6, bk_lt)
    set_px(canvas, 18, 7, bk_dk)

    return canvas


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-quill-rocking-cradle", (48, 32), draw_quill_rocking_cradle()),
        ("fa-moon-pocket-watch", (32, 32), draw_moon_pocket_watch()),
        ("fa-thunderbolt-bookend", (32, 32), draw_thunderbolt_bookend()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()