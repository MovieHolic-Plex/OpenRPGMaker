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


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for ramp in RAMPS.values() for c in ramp
}


def set_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        set_px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        set_px(img, x, y, col)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def is_border_px(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def draw_anchor_rocking_bench() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    oak = RAMPS["floorwood"]
    iron = RAMPS["kuro"]
    ink = RAMPS["ink"]
    pav = RAMPS["pavement"]

    # 1. Soft opaque contact shadow under both curved anchor rockers
    hline(img, 7, 21, 28, pav[0])
    hline(img, 5, 22, 29, pav[0])
    hline(img, 8, 19, 30, pav[0])
    hline(img, 8, 19, 29, ink[0])

    hline(img, 26, 40, 28, pav[0])
    hline(img, 25, 42, 29, pav[0])
    hline(img, 28, 39, 30, pav[0])
    hline(img, 28, 39, 29, ink[0])

    hline(img, 22, 25, 29, pav[0])

    # 2. Recessed rear oak undercarriage stretcher for 3/4 depth
    fill_rect(img, 12, 20, 35, 21, oak[0])
    hline(img, 14, 33, 21, oak[1])

    # 3. Honey-oak bench (broad 3/4 top seat plane + front apron + oak bolsters)
    # Raised chamfered back rail (y=6..8)
    hline(img, 10, 37, 6, oak[0])
    set_px(img, 10, 7, oak[0])
    hline(img, 11, 27, 7, oak[5])
    hline(img, 28, 36, 7, oak[4])
    set_px(img, 37, 7, oak[0])

    set_px(img, 9, 8, oak[0])
    hline(img, 10, 21, 8, oak[3])
    hline(img, 22, 37, 8, oak[2])
    set_px(img, 38, 8, oak[0])

    # Side outlines of the broad honey-oak seat (x=9 and x=38)
    vline(img, 9, 8, 20, oak[0])
    vline(img, 38, 8, 20, oak[0])

    # Plank 1 (y=9..10)
    hline(img, 10, 22, 9, oak[5])
    hline(img, 23, 33, 9, oak[4])
    hline(img, 34, 37, 9, oak[3])
    hline(img, 10, 32, 10, oak[4])
    hline(img, 33, 37, 10, oak[3])
    hline(img, 16, 19, 10, oak[3])
    hline(img, 27, 29, 9, oak[3])
    set_px(img, 11, 10, oak[2])
    set_px(img, 36, 10, oak[2])

    # Plank seam 1 (y=11)
    hline(img, 10, 32, 11, oak[2])
    hline(img, 33, 37, 11, oak[1])
    set_px(img, 20, 11, oak[3])

    # Plank 2 (y=12..13)
    hline(img, 10, 19, 12, oak[5])
    hline(img, 20, 31, 12, oak[4])
    hline(img, 32, 37, 12, oak[3])
    hline(img, 10, 30, 13, oak[4])
    hline(img, 31, 37, 13, oak[3])
    hline(img, 22, 25, 13, oak[3])
    set_px(img, 23, 13, oak[2])
    set_px(img, 11, 13, oak[2])
    set_px(img, 36, 13, oak[2])

    # Plank seam 2 (y=14)
    hline(img, 10, 31, 14, oak[2])
    hline(img, 32, 37, 14, oak[1])
    set_px(img, 15, 14, oak[3])

    # Plank 3 + rounded front bullnose edge (y=15..16)
    hline(img, 10, 30, 15, oak[4])
    hline(img, 31, 37, 15, oak[3])
    set_px(img, 11, 15, oak[2])
    set_px(img, 36, 15, oak[2])

    hline(img, 10, 26, 16, oak[5])
    hline(img, 27, 34, 16, oak[4])
    hline(img, 35, 37, 16, oak[3])

    # Front apron / fascia (y=17..20)
    hline(img, 10, 23, 17, oak[2])
    hline(img, 24, 37, 17, oak[1])

    hline(img, 10, 21, 18, oak[3])
    hline(img, 22, 32, 18, oak[2])
    hline(img, 33, 37, 18, oak[1])
    hline(img, 14, 24, 18, oak[2])
    hline(img, 25, 33, 18, oak[1])

    hline(img, 10, 22, 19, oak[3])
    hline(img, 23, 33, 19, oak[2])
    hline(img, 34, 37, 19, oak[1])
    hline(img, 14, 21, 19, oak[4])

    hline(img, 9, 38, 20, oak[0])

    # Oak mounting bolsters connecting seat down to the iron anchor shanks
    fill_rect(img, 11, 20, 15, 21, oak[0])
    hline(img, 12, 14, 20, oak[3])
    hline(img, 12, 14, 21, oak[2])

    fill_rect(img, 32, 20, 36, 21, oak[0])
    hline(img, 33, 35, 20, oak[2])
    hline(img, 33, 35, 21, oak[1])

    # 4. Two black iron anchors lying on their sides as rockers beneath the bench
    def draw_sideways_anchor(is_right: bool) -> None:
        canonical_rows: dict[int, list[int]] = {
            5: [5, 6],
            6: [4, 5, 6, 7],
            7: [3, 4, 5, 6, 7],
            8: [2, 3, 4, 5, 6, 7, 8],
            9: [2, 3, 4, 5, 6, 7, 8],
            10: [1, 2, 3, 4, 5, 6, 7, 8, 9],
            11: [1, 2, 4, 5, 6, 8, 9],
            12: [1, 4, 5, 6, 9],
            13: [3, 4, 5, 6],
            14: [3, 4, 5, 6],
            15: [3, 4, 5, 6],
            16: [3, 4, 5, 6],
            17: [3, 4, 5, 6],
            18: [3, 4, 5, 6, 7, 17, 18],
            19: [4, 5, 6, 7, 16, 17, 18, 19],
            20: [4, 5, 6, 7, 8, 17, 18, 20, 21, 22],
            21: list(range(4, 19)) + [19, 20, 21, 22, 23],
            22: list(range(5, 19)) + [19, 20, 21, 22, 23],
            23: list(range(5, 19)) + [19, 20, 21, 22, 23],
            24: [5, 6, 7, 8, 9, 17, 18, 20, 21, 22],
            25: [6, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 19],
            26: list(range(7, 18)) + [17, 18],
            27: list(range(8, 17)),
            28: list(range(10, 16)),
        }

        mask: set[tuple[int, int]] = set()
        for y, lxs in canonical_rows.items():
            for lx in lxs:
                x = (47 - lx) if is_right else lx
                mask.add((x, y))

        for (x, y) in mask:
            lx = (47 - x) if is_right else x
            if is_border_px(mask, x, y):
                set_px(img, x, y, iron[0])
                continue

            # Interior shading with top-left light source
            if y <= 11:
                # Upturned broad barbed fluke (3/4 top bevel + front face)
                if not is_right:
                    if y <= 8 or x <= 4:
                        col = iron[5] if (y <= 7 and x <= 5) else iron[4]
                    else:
                        col = iron[3] if y <= 9 else iron[2]
                else:
                    if y <= 8 and x <= 42:
                        col = iron[5] if (y <= 7 and x <= 41) else iron[4]
                    elif x <= 42:
                        col = iron[3]
                    else:
                        col = iron[2]
            elif y <= 20 and lx <= 8:
                # Curved vertical upper iron arm
                if not is_right:
                    col = iron[4] if lx == 4 else iron[3]
                else:
                    col = iron[4] if lx == 5 else iron[2]
            elif 21 <= y <= 23 and 8 <= lx <= 17:
                # Horizontal iron shank beneath the seat
                col = iron[4] if not is_right else iron[3]
            elif lx >= 19:
                # Shackle ring interior before punching hollow center
                col = iron[4] if y <= 21 else iron[2]
            elif 17 <= lx <= 18:
                # Vertical cross-stock shaft
                col = iron[4] if y <= 21 else iron[2]
            else:
                # Curved lower rocker arm & lower fluke
                if y <= 25:
                    col = iron[4] if not is_right else iron[3]
                elif y == 26:
                    col = iron[3] if not is_right else iron[2]
                else:
                    col = iron[2] if not is_right else iron[1]
            set_px(img, x, y, col)

        # Refine shackle ring hollow center & top-left rim highlights
        hole_x = 47 - 21 if is_right else 21
        set_px(img, hole_x, 22, ink[0])
        set_px(img, hole_x - 1, 21, iron[5])
        set_px(img, hole_x, 21, iron[4])
        set_px(img, hole_x + 1, 22, iron[2])
        set_px(img, hole_x, 23, iron[1])

        # Cross-stock ball finial highlights
        stock_hi_x = (47 - 18) if is_right else 17
        set_px(img, stock_hi_x, 19, iron[5])
        set_px(img, stock_hi_x, 25, iron[3])

        # Crisp specular catchlights on upturned barbed flukes & lower rocker barb
        if not is_right:
            set_px(img, 5, 6, iron[6])
            set_px(img, 4, 7, iron[6])
            set_px(img, 3, 8, iron[5])
            set_px(img, 2, 10, iron[5])
            set_px(img, 7, 10, iron[4])
            set_px(img, 15, 25, iron[4])
        else:
            set_px(img, 41, 6, iron[6])
            set_px(img, 41, 7, iron[5])
            set_px(img, 40, 8, iron[5])
            set_px(img, 39, 10, iron[5])
            set_px(img, 44, 10, iron[3])
            set_px(img, 32, 25, iron[4])

        # Iron clamping bracket strapping bench bolster to anchor shank
        clamp_x0 = (47 - 14) if is_right else 12
        vline(img, clamp_x0, 20, 23, iron[0])
        vline(img, clamp_x0 + 1, 20, 23, iron[4] if not is_right else iron[3])
        set_px(img, clamp_x0 + 1, 21, iron[5])
        vline(img, clamp_x0 + 2, 20, 23, iron[0])

    draw_sideways_anchor(is_right=False)
    draw_sideways_anchor(is_right=True)

    return img


def draw_spyglass_log_stove() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    brass = RAMPS["yellow"]
    iron = RAMPS["kuro"]
    fire = RAMPS["orange"]
    red = RAMPS["red"]
    wood = RAMPS["wood"]
    ink = RAMPS["ink"]
    pav = RAMPS["pavement"]

    # 1. Opaque soft contact shadow on the floor
    hline(img, 6, 42, 28, pav[0])
    hline(img, 5, 43, 29, pav[0])
    hline(img, 14, 41, 30, pav[0])
    hline(img, 6, 9, 28, ink[0])
    hline(img, 15, 20, 29, ink[0])
    hline(img, 27, 32, 29, ink[0])
    hline(img, 36, 41, 29, ink[0])

    # 2. Rear iron stove legs (staggered behind front legs for 3/4 depth)
    for bx, by0, by1 in [(18, 23, 26), (30, 25, 28), (39, 25, 28)]:
        fill_rect(img, bx, by0, bx + 2, by1, iron[0])
        vline(img, bx + 1, by0 + 1, by1 - 1, iron[1])

    # Helper for curved horizontal 3/4 brass cylinder segments
    def draw_brass_tube(x0: int, x1: int, y0: int, y1: int, curve: float) -> None:
        h = y1 - y0
        for y in range(y0, y1 + 1):
            t = (y - y0) / float(h)
            dx = int(round(curve * math.sin(math.pi * t)))
            xs = x0 - dx
            xe = x1
            if y == y0 or y == y1:
                hline(img, xs, xe, y, brass[0])
                continue
            if t <= 0.23:
                col = brass[4]
            elif t <= 0.37:
                col = brass[5]
            elif t <= 0.58:
                col = brass[3]
            elif t <= 0.78:
                col = brass[2]
            else:
                col = brass[1]
            hline(img, xs, xe, y, col)
            # Reflected metallic bounce line on wide barrels
            if h >= 12 and abs(t - 0.84) < 0.06:
                hline(img, xs + 2, xe - 2, y, brass[2])
            set_px(img, xs, y, brass[0])
            set_px(img, xe, y, brass[0])

    # 3. Cylinder 1 (narrowest eyepiece end on the left: y=15..22)
    draw_brass_tube(5, 14, 15, 22, curve=1.0)
    # Eyepiece brass flange & dark iron draft-damper cap (x=2..5)
    draw_brass_tube(4, 5, 14, 23, curve=1.0)
    fill_rect(img, 2, 16, 3, 21, iron[0])
    vline(img, 3, 17, 20, iron[3])
    set_px(img, 3, 17, iron[5])
    set_px(img, 2, 18, brass[4])

    # 4. Cylinder 2 (middle wider brass cylinder: y=12..24)
    # Cast shadow from Cylinder 2 collar onto Cylinder 1
    vline(img, 12, 16, 21, brass[1])
    draw_brass_tube(15, 26, 12, 24, curve=1.2)
    # Stepped brass telescope collar ring
    draw_brass_tube(14, 15, 11, 25, curve=1.2)
    set_px(img, 14, 14, brass[5])
    set_px(img, 14, 19, brass[4])
    set_px(img, 14, 22, brass[1])

    # 5. Cylinder 3 (broadest main stove cylinder: y=8..26)
    vline(img, 24, 13, 23, brass[1])
    draw_brass_tube(27, 41, 8, 26, curve=1.8)
    # Thick riveted brass collar ring between Cylinder 2 and Cylinder 3
    draw_brass_tube(26, 28, 7, 27, curve=1.8)
    for ry, rc in [(10, brass[5]), (14, brass[5]), (19, brass[4]), (24, brass[2])]:
        set_px(img, 26, ry, rc)

    # Decorative brass seam band around Cylinder 3
    for y in range(9, 26):
        t = (y - 8) / 18.0
        bx = 35 - int(round(1.6 * math.sin(math.pi * t)))
        set_px(img, bx, y, brass[2] if t < 0.5 else brass[1])
        set_px(img, bx + 1, y, brass[4] if t < 0.45 else brass[3])

    # 6. Broad end 3/4 elliptical brass objective hood + glowing orange firebox
    cx_hood, cy_hood = 41.0, 17.0
    rx_hood, ry_hood = 4.6, 9.2
    hood_mask: set[tuple[int, int]] = set()
    for y in range(7, 28):
        for x in range(36, 47):
            val = ((x - cx_hood) / rx_hood) ** 2 + ((y - cy_hood) / ry_hood) ** 2
            if val <= 1.0:
                hood_mask.add((x, y))

    for (x, y) in hood_mask:
        if is_border_px(hood_mask, x, y):
            set_px(img, x, y, brass[0])
        else:
            if y <= 12:
                set_px(img, x, y, brass[5] if x <= 41 else brass[4])
            elif y <= 18:
                set_px(img, x, y, brass[4] if x <= 39 else brass[3])
            elif y <= 23:
                set_px(img, x, y, brass[2])
            else:
                set_px(img, x, y, brass[1])

    # Recessed orange firebox opening inside the broad end
    cx_fb, cy_fb = 41.3, 17.0
    rx_fb, ry_fb = 3.1, 7.1
    fb_mask: set[tuple[int, int]] = set()
    for y in range(9, 26):
        for x in range(38, 46):
            val = ((x - cx_fb) / rx_fb) ** 2 + ((y - cy_fb) / ry_fb) ** 2
            if val <= 1.0:
                fb_mask.add((x, y))

    for (x, y) in fb_mask:
        if is_border_px(fb_mask, x, y):
            # Inner firebox rim: dark char at top, warm firelight glint on lower brass lip
            set_px(img, x, y, fire[3] if y >= 23 else fire[0])
            continue
        # Layered roaring stove fire inside the broad spyglass chamber
        dist_core = math.hypot((x - 41.2) / 1.8, (y - 18.2) / 3.4)
        if y <= 12:
            set_px(img, x, y, fire[1] if x >= 41 else red[2])
        elif dist_core <= 0.65:
            set_px(img, x, y, fire[5])
        elif dist_core <= 1.05:
            set_px(img, x, y, fire[4])
        elif dist_core <= 1.45:
            set_px(img, x, y, fire[3])
        else:
            set_px(img, x, y, fire[2])

    # Dancing flame tongues & burning split logs + iron grate teeth at bottom of firebox
    set_px(img, 41, 13, fire[4])
    set_px(img, 40, 14, fire[4])
    set_px(img, 41, 15, fire[5])
    set_px(img, 42, 16, fire[5])

    # Charred log ends inside lower firebox
    set_px(img, 39, 21, wood[1])
    set_px(img, 40, 22, wood[0])
    set_px(img, 42, 22, wood[0])
    set_px(img, 43, 21, wood[1])
    set_px(img, 41, 22, fire[5])

    # Small black-iron firebox grate bars across lower lip
    hline(img, 39, 43, 23, iron[0])
    set_px(img, 40, 22, iron[1])
    set_px(img, 42, 22, iron[1])

    # 7. Short black-iron stovepipe mounted onto the 3/4 top plane of Cylinder 3
    # Elliptical mounting collar inset at y=10..12 (leaving y=8..9 brass top edge behind it)
    hline(img, 29, 35, 10, iron[0])
    hline(img, 28, 36, 11, iron[0])
    hline(img, 29, 35, 12, iron[0])
    hline(img, 29, 35, 11, iron[3])
    set_px(img, 29, 11, brass[4])
    set_px(img, 32, 11, brass[4])
    set_px(img, 35, 11, brass[3])

    # Vertical stovepipe shaft (x=29..35, y=3..10)
    pipe_cols = [iron[0], iron[4], iron[5], iron[3], iron[2], iron[1], iron[0]]
    for idx, px_x in enumerate(range(29, 36)):
        vline(img, px_x, 3, 10, pipe_cols[idx])
    # Crimped pipe joint band at y=7
    set_px(img, 30, 7, iron[5])
    set_px(img, 31, 7, iron[6])
    set_px(img, 32, 7, iron[4])
    set_px(img, 33, 7, iron[3])

    # 3/4 elliptical open flue rim at top of stovepipe (x=28..36, y=1..4)
    hline(img, 30, 34, 1, iron[0])
    hline(img, 28, 36, 2, iron[0])
    hline(img, 28, 36, 3, iron[0])
    hline(img, 30, 34, 4, iron[0])

    set_px(img, 29, 2, iron[6])
    set_px(img, 29, 3, iron[5])
    set_px(img, 30, 4, iron[5])
    hline(img, 31, 33, 4, iron[4])
    set_px(img, 34, 4, iron[3])
    set_px(img, 35, 2, iron[3])
    set_px(img, 35, 3, iron[4])

    # Dark flue hole interior with subtle ember glow
    hline(img, 30, 34, 2, iron[0])
    hline(img, 30, 34, 3, iron[1])
    set_px(img, 31, 2, iron[1])
    set_px(img, 32, 3, fire[1])

    # 8. Front black-iron stove claw feet
    def draw_front_foot(fx: int, fy0: int, fy1: int) -> None:
        fill_rect(img, fx, fy0, fx + 2, fy1, iron[0])
        vline(img, fx + 1, fy0 + 1, fy1 - 1, iron[4])
        set_px(img, fx + 1, fy0 + 1, iron[5])
        # Outward stove paw at bottom
        set_px(img, fx - 1, fy1 - 1, iron[0])
        set_px(img, fx - 1, fy1, iron[0])
        set_px(img, fx, fy1 - 1, iron[4])

    draw_front_foot(6, 21, 28)
    draw_front_foot(15, 23, 29)
    draw_front_foot(27, 25, 30)
    draw_front_foot(36, 25, 30)

    return img


def draw_tricorn_corner_shelf() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    walnut = RAMPS["wood"]
    hat = RAMPS["kuro"]
    ink = RAMPS["ink"]
    pav = RAMPS["pavement"]

    # 1. Soft opaque contact shadow on floor
    hline(img, 6, 25, 44, pav[0])
    hline(img, 3, 28, 45, pav[0])
    hline(img, 5, 26, 46, pav[0])
    hline(img, 10, 21, 44, ink[0])
    hline(img, 4, 9, 45, ink[0])
    hline(img, 22, 27, 45, ink[0])

    # 2. Triangular walnut corner shelf body (x=3..28, y=14..45)
    # Upper angled corner walls visible beneath the hat brim's left/right saddles
    for y in range(14, 18):
        hline(img, 3, 9, y, walnut[4])
        set_px(img, 3, y, walnut[0])
        set_px(img, 4, y, walnut[5])
        hline(img, 22, 28, y, walnut[2])
        set_px(img, 28, y, walnut[0])

    # Molded walnut cornice directly below the front tricorn brim (y=17..19)
    hline(img, 3, 28, 17, walnut[0])
    hline(img, 4, 15, 17, walnut[1])

    set_px(img, 3, 18, walnut[0])
    set_px(img, 4, 18, walnut[5])
    hline(img, 5, 11, 18, walnut[6])
    hline(img, 12, 17, 18, walnut[5])
    hline(img, 18, 23, 18, walnut[4])
    hline(img, 24, 27, 18, walnut[3])
    set_px(img, 28, 18, walnut[0])

    set_px(img, 3, 19, walnut[0])
    hline(img, 4, 15, 19, walnut[3])
    hline(img, 16, 27, 19, walnut[2])
    set_px(img, 28, 19, walnut[0])

    # Chamfered vertical corner stiles framing the triangular front face (y=20..43)
    for y in range(20, 44):
        set_px(img, 3, y, walnut[0])
        set_px(img, 4, y, walnut[6] if y <= 31 else walnut[5])
        set_px(img, 5, y, walnut[4] if (y % 7 != 0) else walnut[3])

        set_px(img, 26, y, walnut[3] if (y % 7 != 2) else walnut[2])
        set_px(img, 27, y, walnut[2])
        set_px(img, 28, y, walnut[0])

    # Two wide open 3D corner cubbies facing the room (x=6..25)
    def draw_open_corner_cubby(y_top: int, y_bot: int) -> None:
        for x in range(6, 26):
            if x <= 15:
                y_seam = y_bot - 1 - int(round((x - 6) * 3.0 / 9.0))
            else:
                y_seam = y_bot - 1 - int(round((25 - x) * 3.0 / 9.0))

            for y in range(y_top, y_bot + 1):
                if y == y_top:
                    col = walnut[0]
                elif y == y_top + 1:
                    col = walnut[0] if x >= 15 else walnut[1]
                elif y < y_seam:
                    # Two recessed diagonal walnut walls meeting at 90-deg corner (x=15..16)
                    if x == 6:
                        col = walnut[1]
                    elif x == 15:
                        col = walnut[0]
                    elif x == 16:
                        col = walnut[1]
                    elif x >= 24:
                        col = walnut[0]
                    elif x < 15:
                        col = walnut[1] if (y == y_top + 4) else walnut[2]
                    else:
                        col = walnut[1]
                elif y == y_seam:
                    col = walnut[1] if x < 16 else walnut[0]
                else:
                    # Visible 3/4 triangular shelf floor inside the open cubby
                    if x == 6 or x == 25:
                        col = walnut[2]
                    elif y == y_bot:
                        col = walnut[5] if x <= 16 else walnut[4]
                    elif y == y_bot - 1:
                        col = walnut[4] if x <= 18 else walnut[3]
                    else:
                        col = walnut[3] if x <= 16 else walnut[2]
                set_px(img, x, y, col)

    draw_open_corner_cubby(20, 29)

    # Middle horizontal walnut shelf divider (y=30..31)
    hline(img, 6, 11, 30, walnut[6])
    hline(img, 12, 17, 30, walnut[5])
    hline(img, 18, 23, 30, walnut[4])
    hline(img, 24, 26, 30, walnut[3])

    hline(img, 5, 16, 31, walnut[3])
    hline(img, 17, 26, 31, walnut[2])

    draw_open_corner_cubby(32, 41)

    # Bottom walnut plinth & carved bracket feet (y=42..45)
    set_px(img, 3, 42, walnut[0])
    hline(img, 4, 15, 42, walnut[5])
    hline(img, 16, 22, 42, walnut[4])
    hline(img, 23, 27, 42, walnut[3])
    set_px(img, 28, 42, walnut[0])

    set_px(img, 3, 43, walnut[0])
    hline(img, 4, 9, 43, walnut[3])
    hline(img, 10, 21, 43, walnut[0])
    hline(img, 22, 27, 43, walnut[2])
    set_px(img, 28, 43, walnut[0])

    # Left and right bracket feet (y=44..45)
    set_px(img, 3, 44, walnut[0])
    hline(img, 4, 7, 44, walnut[4])
    set_px(img, 8, 44, walnut[3])
    set_px(img, 9, 44, walnut[0])
    hline(img, 3, 8, 45, walnut[0])

    set_px(img, 22, 44, walnut[0])
    hline(img, 23, 27, 44, walnut[2])
    set_px(img, 28, 44, walnut[0])
    hline(img, 23, 28, 45, walnut[0])

    # 3. Black tricorn topper curling up at three points (x=1..30, y=2..17)
    # Layer A: Back-top curled point (x=15..16, y=2) & back-left/back-right saddle brims
    y_back_l = {
        1: 7, 2: 7, 3: 8, 4: 9, 5: 9, 6: 9, 7: 9, 8: 9,
        9: 8, 10: 7, 11: 6, 12: 5, 13: 4, 14: 3, 15: 2,
    }
    for x in range(1, 16):
        yt = y_back_l[x]
        yb = 14
        set_px(img, x, yt, hat[0])
        if yt + 1 <= yb:
            set_px(img, x, yt + 1, hat[6] if x >= 14 else hat[5])
        for y in range(yt + 2, yb + 1):
            set_px(img, x, y, hat[2] if y <= yt + 3 else hat[1])

    for x in range(16, 31):
        yt = y_back_l[31 - x]
        yb = 14
        set_px(img, x, yt, hat[0])
        if yt + 1 <= yb:
            set_px(img, x, yt + 1, hat[5] if x == 16 else hat[4])
        for y in range(yt + 2, yb + 1):
            set_px(img, x, y, hat[1])

    # Pinched crease inside the top-back curled point
    vline(img, 15, 4, 5, hat[1])
    vline(img, 16, 4, 5, hat[0])

    # Layer B: Rounded central hat crown dome (x=9..22, y=5..13)
    crown_top = {
        9: 9, 10: 7, 11: 6, 12: 6, 13: 5, 14: 5, 15: 5,
        16: 5, 17: 5, 18: 5, 19: 6, 20: 6, 21: 7, 22: 9,
    }
    for x, yt in crown_top.items():
        set_px(img, x, yt, hat[0])
        for y in range(yt + 1, 13):
            dx = (x - 13.0) / 4.5
            dy = (y - 7.2) / 3.0
            d = math.hypot(dx, dy)
            if d <= 0.45:
                col = hat[6]
            elif d <= 0.9:
                col = hat[5]
            elif d <= 1.45:
                col = hat[4]
            elif x <= 18 and y <= 10:
                col = hat[3]
            else:
                col = hat[2]
            set_px(img, x, y, col)
    set_px(img, 9, 10, hat[0])
    set_px(img, 22, 10, hat[0])

    # Layer C: Front upturned brim sweeping between curled front-left & front-right points
    front_span: dict[int, tuple[int, int]] = {
        1: (7, 13),
        2: (7, 15),
        3: (8, 16),
        4: (9, 16),
        5: (10, 17),
        6: (10, 17),
        7: (11, 17),
        8: (11, 17),
        9: (11, 17),
        10: (11, 17),
        11: (12, 17),
        12: (12, 17),
        13: (12, 17),
        14: (12, 17),
        15: (12, 17),
        16: (12, 17),
        17: (12, 17),
        18: (12, 17),
        19: (12, 17),
        20: (12, 17),
        21: (11, 17),
        22: (11, 17),
        23: (11, 17),
        24: (11, 17),
        25: (10, 17),
        26: (10, 17),
        27: (9, 16),
        28: (8, 16),
        29: (7, 15),
        30: (7, 13),
    }

    for x, (yt, yb) in front_span.items():
        if x == 1 or x == 30:
            vline(img, x, yt, yb, hat[0])
            continue
        set_px(img, x, yt, hat[0])
        set_px(img, x, yb, hat[0])

        # Curled upper brim roll highlight
        if x <= 3:
            roll_col = hat[6]
        elif x <= 16:
            roll_col = hat[5]
        elif x <= 27:
            roll_col = hat[4]
        else:
            roll_col = hat[5]
        set_px(img, x, yt + 1, roll_col)

        # Vertical curved front face of the upturned tricorn brim
        for y in range(yt + 2, yb):
            if x <= 5:
                body_col = hat[4] if y <= yt + 3 else hat[3]
            elif x <= 13:
                body_col = hat[3]
            elif x <= 21:
                body_col = hat[2]
            elif x <= 26:
                body_col = hat[1]
            else:
                body_col = hat[2]
            set_px(img, x, y, body_col)

    # Pinched fold creases inside the front-left & front-right curled points
    set_px(img, 3, 8, hat[0])
    set_px(img, 4, 9, hat[1])
    set_px(img, 28, 8, hat[0])
    set_px(img, 27, 9, hat[1])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) is not in palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-anchor-rocking-bench", (48, 32), draw_anchor_rocking_bench()),
        ("fa-spyglass-log-stove", (48, 32), draw_spyglass_log_stove()),
        ("fa-tricorn-corner-shelf", (32, 48), draw_tricorn_corner_shelf()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()