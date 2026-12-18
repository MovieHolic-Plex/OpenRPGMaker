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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMP_RGBA: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(hx), 255) for hx in shades]
    for name, shades in PALETTE.items()
}

VALID_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(hx) for shades in PALETTE.values() for hx in shades
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMP_RGBA[ramp][idx]


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_folded_carpet() -> Image.Image:
    """48x16 px: Thick turquoise carpet half unrolled with dark spiral at near end and 3 gold tassels."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    rng = random.Random(101)

    # 1. Soft opaque contact shadow under tassels, flat rug, and thick roll
    hline(img, 3, 6, 14, c("pavement", 0))
    hline(img, 8, 31, 14, c("ink", 0))
    px(img, 7, 14, c("pavement", 0))
    hline(img, 33, 41, 15, c("ink", 0))
    px(img, 32, 15, c("pavement", 0))
    px(img, 42, 15, c("pavement", 0))
    px(img, 42, 14, c("ink", 0))
    px(img, 43, 14, c("pavement", 0))
    px(img, 44, 13, c("pavement", 0))
    px(img, 45, 12, c("pavement", 0))

    # 2. Three gold tassels spread along the left flat edge (x=7)
    # Top tassel (y=2..4, fanning slightly up-left)
    tassel_top = [
        (2, 2, c("yellow", 0)), (3, 2, c("yellow", 4)), (4, 2, c("yellow", 5)), (5, 2, c("yellow", 0)),
        (1, 3, c("yellow", 0)), (2, 3, c("yellow", 5)), (3, 3, c("yellow", 4)), (4, 3, c("yellow", 3)),
        (5, 3, c("yellow", 2)), (6, 3, c("yellow", 4)),
        (2, 4, c("yellow", 0)), (3, 4, c("yellow", 1)), (4, 4, c("yellow", 0)), (5, 4, c("yellow", 0)),
        (6, 4, c("yellow", 0)),
    ]
    # Middle tassel (y=7..9, extending 1px further left for organic spread)
    tassel_mid = [
        (1, 7, c("yellow", 0)), (2, 7, c("yellow", 5)), (3, 7, c("yellow", 4)), (4, 7, c("yellow", 5)),
        (5, 7, c("yellow", 3)), (6, 7, c("yellow", 0)),
        (1, 8, c("yellow", 0)), (2, 8, c("yellow", 3)), (3, 8, c("yellow", 4)), (4, 8, c("yellow", 3)),
        (5, 8, c("yellow", 2)), (6, 8, c("yellow", 4)),
        (2, 9, c("yellow", 0)), (3, 9, c("yellow", 1)), (4, 9, c("yellow", 1)), (5, 9, c("yellow", 0)),
        (6, 9, c("yellow", 0)),
    ]
    # Bottom tassel (y=11..13, fanning slightly down-left)
    tassel_bot = [
        (2, 11, c("yellow", 0)), (3, 11, c("yellow", 4)), (4, 11, c("yellow", 5)), (5, 11, c("yellow", 3)),
        (6, 11, c("yellow", 0)),
        (1, 12, c("yellow", 0)), (2, 12, c("yellow", 5)), (3, 12, c("yellow", 4)), (4, 12, c("yellow", 3)),
        (5, 12, c("yellow", 2)), (6, 12, c("yellow", 4)),
        (2, 13, c("yellow", 0)), (3, 13, c("yellow", 2)), (4, 13, c("yellow", 1)), (5, 13, c("yellow", 0)),
        (6, 13, c("yellow", 0)),
    ]
    for tx, ty, col in tassel_top + tassel_mid + tassel_bot:
        px(img, tx, ty, col)

    # 3. Half-unrolled flat turquoise carpet (x=7..31, y=2..13)
    # Far outline and left flat edge
    hline(img, 7, 30, 2, c("teal", 0))
    vline(img, 7, 3, 12, c("teal", 1))
    px(img, 7, 2, c("teal", 0))
    px(img, 7, 13, c("teal", 0))
    # Gold binding stitches where the 3 tassels anchor into the flat edge
    px(img, 7, 3, c("yellow", 3))
    px(img, 7, 8, c("yellow", 3))
    px(img, 7, 12, c("yellow", 2))

    # Top woven plane (x=8..30, y=3..11)
    for y in range(3, 12):
        for x in range(8, 31):
            if x == 30:
                col = c("teal", 1)  # Ambient occlusion against the thick roll
            elif x == 29:
                col = c("teal", 2)
            elif x <= 16 and y <= 6:
                col = c("teal", 4) if (x + y) % 3 != 0 else c("teal", 3)
            else:
                col = c("teal", 3) if rng.random() > 0.22 else c("teal", 2)
            px(img, x, y, col)

    # Top-left rim highlight & front plush turn highlight
    hline(img, 8, 22, 3, c("teal", 4))
    hline(img, 8, 13, 3, c("teal", 5))
    hline(img, 8, 28, 11, c("teal", 4))

    # Subtle woven gold-and-turquoise inner border on flat plane
    for x in range(9, 30):
        gold_top = c("yellow", 4) if x < 18 else (c("yellow", 3) if x < 27 else c("yellow", 2))
        gold_bot = c("yellow", 3) if x < 25 else c("yellow", 2)
        px(img, x, 4, gold_top if x % 2 == 1 else c("teal", 2))
        px(img, x, 10, gold_bot if x % 2 == 1 else c("teal", 2))
    for y in range(5, 10):
        px(img, 9, y, c("yellow", 3) if y % 2 == 0 else c("teal", 2))

    # Central woven diamond motif on flat turquoise plane
    diamond = [
        (19, 6, c("teal", 1)), (19, 8, c("teal", 1)),
        (17, 7, c("teal", 1)), (21, 7, c("teal", 1)),
        (18, 6, c("teal", 5)), (20, 6, c("teal", 4)),
        (18, 8, c("teal", 4)), (20, 8, c("teal", 2)),
        (18, 7, c("teal", 5)), (20, 7, c("teal", 5)),
        (19, 7, c("yellow", 4)),
        (13, 7, c("teal", 2)), (14, 7, c("teal", 5)),
        (24, 7, c("teal", 5)), (25, 7, c("teal", 2)),
    ]
    for dx, dy, col in diamond:
        px(img, dx, dy, col)

    # Thick front face of flat carpet (y=12..13, x=7..31)
    for x in range(8, 31):
        px(img, x, 12, c("teal", 2) if x % 3 != 0 else c("teal", 1))
    px(img, 7, 12, c("teal", 1))
    hline(img, 7, 31, 13, c("teal", 0))

    # 4. Thick rolled cylinder half (x=31..44, y=1..14)
    # Upper curved cylinder body receding back (y=1..5)
    hline(img, 33, 41, 1, c("teal", 0))
    cyl_rows = {
        2: "03455543220.",
        3: "04555543210.",
        4: "03455433210.",
        5: "034554332100",
    }
    teal_map = {
        "0": c("teal", 0),
        "1": c("teal", 1),
        "2": c("teal", 2),
        "3": c("teal", 3),
        "4": c("teal", 4),
        "5": c("teal", 5),
    }
    for y, pattern in cyl_rows.items():
        x_start = 32 if y == 2 else 31
        for i, ch in enumerate(pattern):
            if ch != ".":
                px(img, x_start + i, y, teal_map[ch])

    # Continuation of gold border band curving over the top of the cylinder
    px(img, 34, 3, c("yellow", 4))
    px(img, 36, 3, c("yellow", 4))
    px(img, 38, 3, c("yellow", 3))
    px(img, 40, 3, c("yellow", 2))
    px(img, 41, 4, c("yellow", 1))

    # Near end of the roll (y=6..14, x=31..44) with a crisp 2-turn dark spiral
    # Legend: X=teal[0] dark spiral/outline, I=ink[0] deepest spiral core,
    # 1..5=teal[1..5] turquoise layers
    spiral_end = {
        6:  "341111111112X.",
        7:  "X45544443332X.",
        8:  "X443XXXXXX332X",
        9:  "X43X454433X32X",
        10: "X33XXXXI33X32X",
        11: "X33344333X321X",
        12: "43XXXXXXXX32X.",
        13: "23333332221X..",
        14: "XXXXXXXXXXX...",
    }
    spiral_palette = {
        **teal_map,
        "X": c("teal", 0),
        "I": c("ink", 0),
    }
    for y, row_str in spiral_end.items():
        for i, ch in enumerate(row_str):
            if ch != ".":
                px(img, 31 + i, y, spiral_palette[ch])

    return img


def draw_sorcerer_hatbox() -> Image.Image:
    """32x32 px: Tall crooked violet hat in open round mustard hatbox with brim caught & striped lid."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Violet ramp crafted from true purple/violet palette entries (R > G and B > G)
    v_out = c("ink", 0)       # #1a1226
    v_shd = c("ink", 1)       # #2b203f
    v_plum = c("rooftile", 1) # #562945
    v_drk = c("ink", 2)       # #3d2f52
    v_mid = c("concrete", 1)  # #544c68
    v_lit = c("white", 0)     # #6e6a84
    v_hi = c("white", 1)      # #9490a4

    # 1. Ground contact shadows (opaque dark ramp shades)
    for y in range(27, 31):
        for x in range(3, 29):
            # Shadow under round box (cx=12.5, cy=28.0) and leaning lid (cx=21.5, cy=29.2)
            d_box = ((x - 12.5) / 10.2) ** 2 + ((y - 28.0) / 2.2) ** 2
            d_lid = ((x - 21.5) / 7.2) ** 2 + ((y - 29.2) / 1.8) ** 2
            d = min(d_box, d_lid)
            if d <= 0.72:
                px(img, x, y, c("ink", 0))
            elif d <= 1.0:
                px(img, x, y, c("pavement", 0))

    # 2. Open round mustard hatbox (x=2..23, y=13..28)
    cx_box = 12.5
    rx_box = 10.5
    ry_box = 3.2
    cy_top = 16.0
    cy_bot = 25.0

    # Mustard cylindrical body
    for x in range(2, 24):
        dx_norm = (x - cx_box) / rx_box
        if abs(dx_norm) > 1.0:
            continue
        arc_y = ry_box * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
        y_start = int(round(cy_top))
        y_end = int(round(cy_bot + arc_y))

        for y in range(y_start, y_end + 1):
            is_side_edge = (x == 2 or x == 23)
            is_bot_edge = (y >= y_end)
            if is_side_edge or is_bot_edge:
                col = c("yellow", 0)
            else:
                # Cylindrical top-left lighting across mustard body
                if x <= 4:
                    col = c("yellow", 3)
                elif x <= 6:
                    col = c("yellow", 5) if 19 <= y <= 24 else c("yellow", 4)
                elif x <= 9:
                    col = c("yellow", 4)
                elif x <= 14:
                    col = c("yellow", 3)
                elif x <= 18:
                    col = c("yellow", 2)
                else:
                    col = c("yellow", 1)

                # Subtle horizontal box band seam parallel to curved bottom
                band_y = int(round(cy_bot - 1.8 + arc_y))
                if y == band_y:
                    col = c("yellow", 2) if x <= 11 else c("yellow", 1)
            px(img, x, y, col)

    # Open elliptical mouth rim and hollow dark interior (y=13..19)
    for y in range(12, 21):
        for x in range(2, 24):
            dist_outer = ((x - cx_box) / rx_box) ** 2 + ((y - cy_top) / ry_box) ** 2
            dist_rim_in = ((x - cx_box) / (rx_box - 1.6)) ** 2 + ((y - cy_top) / (ry_box - 1.0)) ** 2
            if dist_outer <= 1.08:
                if dist_outer >= 0.80:
                    # Outer outline of top rim
                    if y >= cy_top + 0.5 and 4 <= x <= 21:
                        # Front rim lip highlight above cylinder wall
                        px(img, x, y, c("yellow", 0) if y >= cy_top + 2.3 else c("yellow", 4))
                    else:
                        px(img, x, y, c("yellow", 0))
                elif dist_rim_in >= 0.95:
                    # Mustard rim top thickness
                    if x <= 10:
                        px(img, x, y, c("yellow", 5) if y >= cy_top else c("yellow", 4))
                    elif x <= 16:
                        px(img, x, y, c("yellow", 3))
                    else:
                        px(img, x, y, c("yellow", 2))
                else:
                    # Dark open interior of the hatbox (remains clearly visible on the left!)
                    if y <= 14:
                        px(img, x, y, c("yellow", 0))
                    elif x <= 11 and y >= 15:
                        px(img, x, y, c("ink", 0))
                    else:
                        px(img, x, y, c("wood", 0))

    # Crisp front-left rim highlight arc so the open mouth reads unmistakably
    for x in range(4, 12):
        dx_norm = (x - cx_box) / rx_box
        rim_y = int(round(cy_top + ry_box * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))
        px(img, x, rim_y, c("yellow", 0))
        px(img, x, rim_y - 1, c("yellow", 5) if x <= 8 else c("yellow", 4))

    # Cast shadow on front of mustard hatbox directly beneath the caught hat brim
    for x in range(9, 21):
        px(img, x, 19, c("yellow", 0) if x >= 14 else c("yellow", 1))
        if 12 <= x <= 19:
            px(img, x, 20, c("yellow", 1))

    # 3. Tall crooked violet hat poking out with broad brim caught on the rim
    # Broad tilted brim caught across middle/right of the rim (x=7..27, y=10..18)
    # Tilted slightly down-right (+14 deg) so left open interior (x=4..8) stays exposed
    cos_a = math.cos(math.radians(-14.0))
    sin_a = math.sin(math.radians(-14.0))
    bx_c, by_c = 17.0, 14.4
    for y in range(10, 20):
        for x in range(7, 28):
            dx = x - bx_c
            dy = y - by_c
            rx_rot = dx * cos_a - dy * sin_a
            ry_rot = dx * sin_a + dy * cos_a
            # Slight wavy droop on the right overhang where brim catches & sags over rim
            wave = 0.5 * math.sin(rx_rot * 0.55)
            d_brim = (rx_rot / 10.2) ** 2 + ((ry_rot - wave) / 3.2) ** 2
            if d_brim <= 1.0:
                if d_brim >= 0.77 or x == 7 or x == 27:
                    col = v_out
                else:
                    if rx_rot < -3.5:
                        col = v_hi if ry_rot < 0.6 else v_lit
                    elif rx_rot < 1.5:
                        col = v_lit if ry_rot < 0.0 else v_mid
                    elif rx_rot < 5.5:
                        col = v_mid if ry_rot < -0.5 else v_drk
                    else:
                        col = v_plum if ry_rot < 0.3 else v_shd
                px(img, x, y, col)

    # Extra bright rim catch highlight where the left edge of the violet brim hooks on the box rim
    px(img, 8, 13, v_hi)
    px(img, 9, 14, v_hi)
    px(img, 10, 15, v_hi)
    px(img, 11, 16, v_lit)

    # Tall crooked conical violet crown rising from inside the brim (y=1..14)
    # Centerline bends left around y=8 then hooks crookedly over to right tip at (26, 6)
    cone_slices = [
        # (y, x_left, x_right)
        (14, 11, 21),
        (13, 11, 21),
        (12, 11, 20),
        (11, 11, 19),
        (10, 11, 19),
        (9,  11, 18),
        (8,  12, 19),
        (7,  12, 19),
        (6,  13, 20),
        (5,  13, 21),
        (4,  14, 24),
        (3,  15, 23),
        (2,  16, 21),
        (1,  17, 19),
    ]
    slice_dict = {row[0]: (row[1], row[2]) for row in cone_slices}
    for y, xl, xr in cone_slices:
        w = max(1, xr - xl)
        prev_span = slice_dict.get(y - 1)
        next_span = slice_dict.get(y + 1)
        for x in range(xl, xr + 1):
            is_top_bottom_outline = (
                y == 1
                or (prev_span is not None and (x < prev_span[0] or x > prev_span[1]))
                or (next_span is not None and y <= 5 and x > next_span[1] and x >= 21)
            )
            if x == xl or x == xr or is_top_bottom_outline:
                col = v_out
            else:
                t = (x - xl) / float(w)
                if t <= 0.24:
                    col = v_hi
                elif t <= 0.46:
                    col = v_lit
                elif t <= 0.68:
                    col = v_mid
                elif t <= 0.85:
                    col = v_drk
                else:
                    col = v_shd
            px(img, x, y, col)

    # Drooping crooked wizard hat tip curling down-right (x=22..26, y=4..6)
    tip_pixels = [
        (22, 4, v_mid), (23, 4, v_drk), (24, 4, v_out),
        (21, 5, v_plum), (22, 5, v_shd), (23, 5, v_drk), (24, 5, v_shd), (25, 5, v_out),
        (23, 6, v_out), (24, 6, v_out), (25, 6, v_shd), (26, 6, v_out),
        (25, 7, v_out),
    ]
    for tx, ty, col in tip_pixels:
        px(img, tx, ty, col)

    # Expressive wizard-hat wrinkle crease at mid-crown (y=8..9)
    px(img, 13, 9, v_plum)
    px(img, 14, 9, v_shd)
    px(img, 15, 9, v_plum)
    px(img, 16, 8, v_shd)
    px(img, 17, 8, v_out)
    px(img, 13, 8, v_hi)
    px(img, 14, 8, v_lit)

    # Sorcerer hatband & tiny gold buckle at base of crown (y=13..14)
    for x in range(12, 21):
        y_band = 14 if 13 <= x <= 18 else 13
        px(img, x, y_band, c("pink", 1) if x <= 16 else v_plum)
        px(img, x, y_band + 1, v_shd)
    # Small 2x2 gold buckle on the front-left of hatband
    px(img, 13, 13, c("yellow", 5))
    px(img, 14, 13, c("yellow", 4))
    px(img, 13, 14, c("yellow", 3))
    px(img, 14, 14, c("yellow", 2))

    # 4. Striped round lid leaning against the front-right of the hatbox (x=13..28, y=18..29)
    # Cast shadow from leaning lid onto the mustard box behind its left edge
    for y in range(20, 28):
        for x in range(12, 16):
            if ((x - 20.5) / 7.4) ** 2 + ((y - 24.0) / 5.6) ** 2 <= 1.15:
                if img.getpixel((x, y))[3] == 255 and y <= 27:
                    px(img, x, y, c("yellow", 0) if x >= 13 else c("yellow", 1))

    # Back mustard flange/rim of the leaning lid (centered slightly up-left of front face)
    flange_cx, flange_cy = 20.4, 23.6
    face_cx, face_cy = 21.4, 24.3
    rx_lid, ry_lid = 6.4, 5.1

    for y in range(18, 30):
        for x in range(13, 29):
            d_flange = ((x - flange_cx) / (rx_lid + 0.4)) ** 2 + ((y - flange_cy) / (ry_lid + 0.3)) ** 2
            d_face = ((x - face_cx) / rx_lid) ** 2 + ((y - face_cy) / ry_lid) ** 2
            if d_flange <= 1.0 and d_face > 0.92:
                if d_flange >= 0.76:
                    px(img, x, y, c("yellow", 0))
                else:
                    if (x - flange_cx) + (y - flange_cy) < -2.0:
                        px(img, x, y, c("yellow", 5))
                    elif (x - flange_cx) < 2.0:
                        px(img, x, y, c("yellow", 4))
                    else:
                        px(img, x, y, c("yellow", 2))

    # Front circular face of leaning lid with crisp alternating mustard & cream stripes
    for y in range(19, 30):
        for x in range(15, 29):
            d_face = ((x - face_cx) / rx_lid) ** 2 + ((y - face_cy) / ry_lid) ** 2
            if d_face <= 1.0:
                if d_face >= 0.78:
                    # Material-matched dark outline around lid face
                    px(img, x, y, c("yellow", 0))
                else:
                    # 2px-wide stripes angled slightly to match the leaning lid
                    stripe_val = (x * 3 + y - 58) // 6
                    light_bias = (x - face_cx) * 0.6 + (y - face_cy) * 0.8
                    if stripe_val % 2 == 0:
                        # Cream / ivory stripe
                        if light_bias < -2.2:
                            col = c("cream", 6)
                        elif light_bias < 1.8:
                            col = c("cream", 5)
                        else:
                            col = c("cream", 3)
                    else:
                        # Mustard stripe
                        if light_bias < -2.2:
                            col = c("yellow", 4)
                        elif light_bias < 1.8:
                            col = c("yellow", 3)
                        else:
                            col = c("yellow", 2)
                    px(img, x, y, col)

    return img


def draw_spellbook_stack() -> Image.Image:
    """32x32 px: 3 enormous crooked closed books, brass corner on blue top cover, alternating ivory page blocks."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow under crooked bottom book (y=28..30)
    hline(img, 4, 25, 29, c("ink", 0))
    px(img, 3, 29, c("pavement", 0))
    px(img, 26, 29, c("pavement", 0))
    hline(img, 6, 22, 30, c("ink", 0))
    px(img, 4, 30, c("pavement", 0))
    px(img, 5, 30, c("pavement", 0))
    px(img, 23, 30, c("pavement", 0))
    px(img, 24, 30, c("pavement", 0))

    # =========================================================================
    # BOOK 1 (Bottom): Enormous Mahogany Tome, shifted LEFT (x=2..27, y=19..28)
    # Spine on RIGHT (x=21..27); thick ivory page block juts out on LEFT (x=2..20)
    # =========================================================================
    # Top-left mahogany cover wedge visible where Book 1 sticks out left of Book 2
    draw.polygon([(3, 21), (7, 19), (11, 19), (10, 22), (3, 22)], fill=c("floorwood", 3))
    px(img, 3, 21, c("wood", 0))
    px(img, 4, 20, c("wood", 0))
    px(img, 5, 20, c("floorwood", 4))
    px(img, 6, 19, c("wood", 0))
    px(img, 4, 21, c("floorwood", 4))
    px(img, 5, 21, c("floorwood", 4))

    # Upper and lower mahogany hardcover board edges (sloping up 1px toward right)
    for x in range(3, 26):
        y_off = -1 if x >= 16 else 0
        px(img, x, 22 + y_off, c("floorwood", 2) if x < 14 else c("wood", 2))
        px(img, x, 28 + y_off, c("wood", 0))
        px(img, x, 27 + y_off, c("floorwood", 2) if x < 12 else c("wood", 2))

    # Thick ivory page block of Book 1 jutting out prominently on LEFT (x=2..20, y=22..27)
    for x in range(2, 21):
        y_top = 22 if x >= 16 else 23
        y_bot = 26 if x >= 16 else 27
        for y in range(y_top, y_bot + 1):
            if x == 2:
                # Stepped parchment outline jutting proud on the far left
                px(img, x, y, c("cream", 0))
            elif x <= 6:
                # Left-facing ivory page block end (lit brightly from top-left)
                if y == y_top:
                    col = c("cream", 4)
                elif (y + x) % 2 == 0:
                    col = c("cream", 6)
                else:
                    col = c("cream", 4)
                px(img, x, y, col)
            elif x == 7:
                # Crisp 3/4 vertical corner highlight of the thick ivory page block
                px(img, x, y, c("cream", 6) if y > y_top else c("cream", 4))
            else:
                # Front-facing ivory page block with horizontal page striations & top cast shadow
                if y == y_top:
                    col = c("cream", 1)
                elif y % 2 == 0:
                    col = c("cream", 5) if x < 14 else c("cream", 4)
                else:
                    col = c("cream", 3) if x < 16 else c("cream", 2)
                px(img, x, y, col)
    # Extra jutting parchment sheaf step on far-left at x=2..3
    px(img, 2, 22, c("cream", 0))
    px(img, 3, 22, c("cream", 5))
    px(img, 2, 28, c("wood", 0))

    # Rounded mahogany spine on RIGHT of Book 1 (x=21..27, y=20..27)
    for y in range(20, 28):
        for x in range(21, 28):
            if x == 27 and (y == 20 or y == 27):
                continue
            if x == 27 or y == 20 or y == 27 or (x == 26 and y in (20, 27)):
                col = c("wood", 0)
            elif x == 21:
                col = c("wood", 1)
            elif y in (22, 25) and 22 <= x <= 25:
                # Raised gold-tooled spine ribs
                col = c("yellow", 3) if x <= 23 else c("floorwood", 4)
            elif x <= 23:
                col = c("floorwood", 3)
            elif x <= 25:
                col = c("floorwood", 2)
            else:
                col = c("wood", 1)
            px(img, x, y, col)

    # =========================================================================
    # BOOK 2 (Middle): Enormous Crimson Tome, shifted RIGHT (x=6..30, y=11..22)
    # Spine on LEFT (x=6..11); thick ivory page block juts out on RIGHT (x=12..30)
    # =========================================================================
    # Right top crimson cover wedge peeking out from under Blue Top Book (x=23..29, y=11..15)
    draw.polygon([(23, 11), (27, 11), (29, 14), (29, 15), (23, 15)], fill=c("maple", 2))
    hline(img, 24, 27, 11, c("maple", 0))
    px(img, 28, 12, c("maple", 0))
    px(img, 29, 13, c("maple", 0))
    px(img, 29, 14, c("maple", 0))
    px(img, 25, 12, c("maple", 3))
    px(img, 26, 12, c("maple", 3))
    px(img, 26, 13, c("maple", 3))
    px(img, 27, 13, c("maple", 2))
    # Cast shadow on crimson cover right next to the overhanging blue spine
    vline(img, 24, 12, 14, c("maple", 1))

    # Rounded crimson leather spine on LEFT of Book 2 (x=6..11, y=14..21)
    for y in range(14, 22):
        for x in range(6, 12):
            if x == 6 and y in (14, 21):
                continue
            if x == 6 or y == 14 or y == 21 or (x == 7 and y in (14, 21)):
                col = c("maple", 0)
            elif x == 11:
                col = c("maple", 1)
            elif y in (16, 19) and 7 <= x <= 10:
                # Raised gold spine bands on crimson leather
                col = c("yellow", 4) if x <= 8 else c("yellow", 2)
            elif x <= 8:
                col = c("maple", 4)
            elif x == 9:
                col = c("maple", 3)
            else:
                col = c("maple", 2)
            px(img, x, y, col)

    # Crimson upper & lower hardcover board edges (x=12..29, crooked tilt down-right by 1px)
    for x in range(12, 30):
        y_off = 1 if x >= 21 else 0
        px(img, x, 15 + y_off - 1, c("maple", 3) if x < 22 else c("maple", 2))
        px(img, x, 21 + y_off, c("maple", 0))
        px(img, x, 20 + y_off, c("maple", 2) if x < 22 else c("maple", 1))

    # Thick ivory page block of Book 2 jutting out prominently on RIGHT (x=12..30, y=15..20)
    for x in range(12, 31):
        y_off = 1 if x >= 21 else 0
        y_top = 15 + y_off
        y_bot = 19 + y_off
        for y in range(y_top, y_bot + 1):
            if x == 30:
                # Outer right outline of jutting parchment sheaves
                px(img, x, y, c("cream", 0))
            elif x >= 25:
                # Right-facing end of jutting page block (shaded right plane)
                if y == y_top:
                    col = c("cream", 1)
                elif (y + x) % 2 == 0:
                    col = c("cream", 4) if x <= 27 else c("cream", 3)
                else:
                    col = c("cream", 2)
                px(img, x, y, col)
            elif x == 24:
                # 3/4 vertical page-block corner turning from front to right side
                px(img, x, y, c("cream", 5) if y > y_top else c("cream", 2))
            else:
                # Front-facing ivory page block with crisp parchment striations
                if y == y_top:
                    col = c("cream", 1)  # Overhang shadow from Top Blue Book
                elif y % 2 == 1:
                    col = c("cream", 5)
                else:
                    col = c("cream", 3)
                px(img, x, y, col)
    px(img, 29, 15, c("maple", 0))
    px(img, 30, 15, c("cream", 0))
    px(img, 30, 21, c("maple", 0))

    # =========================================================================
    # BOOK 3 (Top): Enormous Royal Blue Spellbook with Brass Corner (x=2..25, y=2..15)
    # Spine on RIGHT (x=20..25); thick ivory page block juts out on LEFT (x=2..20)
    # =========================================================================
    # Lower blue hardcover board resting atop Middle Book (y=14..15)
    for x in range(3, 21):
        y_bot = 14 if x >= 14 else 15
        px(img, x, y_bot, c("blue", 0))
        px(img, x, y_bot - 1, c("blue", 2) if x <= 10 else c("blue", 1))

    # Thick ivory page block of Book 3 jutting out on LEFT & Front (x=2..20, y=5..14)
    # Left-side parchment face receding backward under the crooked left edge of the blue cover
    for y in range(5, 15):
        x_cover_left = 3 + max(0, (10 - y) // 2)
        x_left_out = max(2, x_cover_left - 1)
        if y <= 14:
            px(img, x_left_out, y, c("cream", 0))
            for x in range(x_left_out + 1, x_cover_left + 2):
                if y <= 10 and x >= x_cover_left:
                    continue
                px(img, x, y, c("cream", 6) if y % 2 == 0 else c("cream", 4))

    # Front-facing ivory page block of Book 3 (x=3..20, y=10..14)
    for x in range(3, 21):
        y_top = 10 if x >= 14 else 11
        y_bot = 12 if x >= 14 else 13
        for y in range(y_top, y_bot + 1):
            if x == 3:
                px(img, x, y, c("cream", 6) if y % 2 == 0 else c("cream", 4))
            elif x == 4:
                # Bright vertical corner turning from left page block to front page block
                px(img, x, y, c("cream", 6))
            elif y == y_top:
                px(img, x, y, c("cream", 1))  # Shadow directly under blue front cover lip
            elif y % 2 == 0:
                px(img, x, y, c("cream", 6) if x <= 11 else c("cream", 5))
            else:
                px(img, x, y, c("cream", 4) if x <= 12 else c("cream", 3))
    # Ensure clean left parchment outline on jutting block
    vline(img, 2, 9, 14, c("cream", 0))
    px(img, 3, 15, c("blue", 0))

    # Rounded royal blue spine on RIGHT of Book 3 (x=20..25, y=2..14)
    spine_pts = [
        (22, 2), (24, 3), (25, 5), (25, 11), (23, 13), (21, 14), (20, 14), (20, 9), (22, 2)
    ]
    draw.polygon(spine_pts, fill=c("blue", 2))
    for y in range(2, 15):
        for x in range(20, 26):
            r, g, b, a = img.getpixel((x, y))
            if a == 255 and x >= 20:
                # Outline & cylindrical shading on blue spine
                if (x == 25 and 4 <= y <= 11) or (y == 2 and 22 <= x <= 23) or (x == 24 and y in (3, 12, 13)):
                    px(img, x, y, c("blue", 0))
                elif y == 14 and 20 <= x <= 22:
                    px(img, x, y, c("blue", 0))
                elif x == 24 and 4 <= y <= 11:
                    px(img, x, y, c("blue", 1))
                elif y in (6, 10) and 21 <= x <= 23:
                    # Raised arcane spine hubs with tiny gold glint
                    px(img, x, y, c("yellow", 3) if x == 22 else c("blue", 4))
                elif x <= 22 and y <= 9:
                    px(img, x, y, c("blue", 3))

    # Large crooked 3/4 Blue Top Cover Plane (y=2..10, ~32% of stack height)
    # Corners: Back-Left (6,3), Back-Right (23,2), Front-Right (20,9), Front-Left (3,10)
    top_cover_poly = [(6, 3), (23, 2), (20, 9), (3, 10)]
    draw.polygon(top_cover_poly, fill=c("blue", 3))

    # Shade and outline the blue top cover plane with top-left light
    for y in range(2, 11):
        # Compute left and right x boundaries of the skewed cover quad on this scanline
        xl = int(round(6.0 - (y - 3.0) * (3.0 / 7.0))) if y >= 3 else 15
        xr = int(round(23.0 - (y - 2.0) * (3.0 / 7.0)))
        xl = max(3, xl)
        xr = min(23, xr)
        for x in range(xl, xr + 1):
            if y == 2 or (y == 3 and x <= 14):
                col = c("blue", 0)
            elif x == xl:
                col = c("blue", 0)
            elif y == 3 or (y == 4 and x <= 15) or x == xl + 1:
                col = c("blue", 5) if x <= 12 else c("blue", 4)
            elif x >= xr - 1:
                col = c("blue", 2)
            elif (x + y) > 25:
                col = c("blue", 2)
            else:
                col = c("blue", 3)
            px(img, x, y, col)

    # Front thickness bevel of the heavy blue top cover board (sloping from y=10 at left to y=9 at right)
    for x in range(10, 21):
        y_front = 9 if x >= 14 else 10
        px(img, x, y_front, c("blue", 4) if x < 16 else c("blue", 3))
        px(img, x, y_front + 1, c("blue", 1))

    # Subtle embossed arcane diamond/border on the blue top cover so it stays unmistakably blue
    arcane_emboss = [
        (12, 5, c("blue", 4)), (13, 5, c("blue", 5)), (14, 5, c("blue", 4)), (15, 5, c("blue", 2)),
        (11, 6, c("blue", 5)), (13, 6, c("blue", 2)), (14, 6, c("blue", 4)), (16, 6, c("blue", 1)),
        (12, 7, c("blue", 2)), (13, 7, c("blue", 4)), (14, 7, c("blue", 2)), (15, 7, c("blue", 1)),
    ]
    for ax, ay, col in arcane_emboss:
        px(img, ax, ay, col)

    # Gleaming Brass Corner fitted onto the front-left corner of the blue top cover (x=3..10, y=6..11)
    brass_corner = [
        # Upper tip along left cover edge
        (4, 6, c("yellow", 0)), (5, 6, c("yellow", 3)), (6, 6, c("yellow", 0)),
        # Left wing & diagonal inner bevel
        (4, 7, c("yellow", 0)), (5, 7, c("yellow", 5)), (6, 7, c("yellow", 4)), (7, 7, c("yellow", 0)),
        (3, 8, c("yellow", 0)), (4, 8, c("yellow", 5)), (5, 8, c("yellow", 5)), (6, 8, c("yellow", 4)),
        (7, 8, c("yellow", 3)), (8, 8, c("yellow", 0)),
        # Corner plate body with dark brass rivet at (6, 9)
        (3, 9, c("yellow", 0)), (4, 9, c("yellow", 5)), (5, 9, c("yellow", 4)), (6, 9, c("yellow", 0)),
        (7, 9, c("yellow", 4)), (8, 9, c("yellow", 3)), (9, 9, c("yellow", 2)), (10, 9, c("yellow", 0)),
        # Front top edge of brass corner
        (3, 10, c("yellow", 0)), (4, 10, c("yellow", 4)), (5, 10, c("yellow", 3)), (6, 10, c("yellow", 3)),
        (7, 10, c("yellow", 3)), (8, 10, c("yellow", 2)), (9, 10, c("yellow", 2)), (10, 10, c("yellow", 0)),
        # Front vertical lip wrapping down over the blue board thickness
        (3, 11, c("yellow", 0)), (4, 11, c("yellow", 2)), (5, 11, c("yellow", 1)), (6, 11, c("yellow", 1)),
        (7, 11, c("yellow", 1)), (8, 11, c("yellow", 0)), (9, 11, c("yellow", 0)),
    ]
    for bx, by, col in brass_corner:
        px(img, bx, by, col)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-folded-carpet", (48, 16), draw_folded_carpet()),
        ("fa-sorcerer-hatbox", (32, 32), draw_sorcerer_hatbox()),
        ("fa-spellbook-stack", (32, 32), draw_spellbook_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()