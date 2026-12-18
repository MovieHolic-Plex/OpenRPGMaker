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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in colors] for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for colors in PAL.values() for rgba in colors
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_frost_heaved_turf() -> Image.Image:
    """
    fa-frost-heaved-turf (32x16):
    A 3/4 top-down slab of grass turf lifted on the right side by upward-growing
    thin crystalline frost needles (needle ice), showing an exposed brown soil strip
    under the grass and sitting on frozen ground.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = PAL["foliage"]
    mid = PAL["midori"]
    soil = PAL["soil"]
    dwood = PAL["darkwood"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    gl = PAL["glass"]
    stone = PAL["stone"]

    # 1. Frozen ground base & contact shadow (y=12..15, x=1..30)
    draw.rectangle([5, 15, 27, 15], fill=soil[0])
    hspan(img, 10, 24, 15, dwood[0])
    draw.rectangle([2, 14, 29, 14], fill=soil[1])
    px(img, 2, 14, soil[0])
    px(img, 29, 14, soil[0])
    hspan(img, 9, 25, 14, soil[0])
    draw.rectangle([1, 13, 30, 13], fill=soil[2])
    px(img, 1, 13, soil[0])
    px(img, 30, 13, soil[0])
    px(img, 29, 13, soil[1])

    # Frost rime & pebbles on the frozen earth around the slab
    for fx, fy, fc in [
        (3, 14, stone[2]),
        (4, 13, cw[3]),
        (5, 14, soil[2]),
        (6, 13, gl[5]),
        (8, 14, soil[1]),
        (12, 14, cw[2]),
        (16, 14, soil[1]),
        (21, 14, cw[2]),
        (26, 14, soil[1]),
        (27, 13, cw[3]),
        (28, 13, soil[2]),
        (28, 14, stone[2]),
    ]:
        px(img, fx, fy, fc)

    # 2. Tilted 3/4 turf slab geometry (anchored left, lifted high on right)
    y_back = {
        2: 9, 3: 7, 4: 6, 5: 6, 6: 5, 7: 5, 8: 5, 9: 4, 10: 4, 11: 4,
        12: 3, 13: 3, 14: 3, 15: 2, 16: 2, 17: 2, 18: 1, 19: 1, 20: 1,
        21: 1, 22: 1, 23: 2, 24: 2, 25: 2, 26: 3, 27: 3,
    }
    y_front = {
        2: 11, 3: 11, 4: 10, 5: 10, 6: 10, 7: 9, 8: 9, 9: 9, 10: 8, 11: 8,
        12: 8, 13: 7, 14: 7, 15: 7, 16: 6, 17: 6, 18: 6, 19: 5, 20: 5,
        21: 5, 22: 5, 23: 5, 24: 4, 25: 4, 26: 4, 27: 4,
    }
    soil_thick = {
        2: 2, 3: 2, 4: 3, 5: 3, 6: 2, 7: 2, 8: 2, 9: 2, 10: 2, 11: 2,
        12: 2, 13: 2, 14: 3, 15: 2, 16: 2, 17: 2, 18: 2, 19: 2, 20: 3,
        21: 2, 22: 2, 23: 2, 24: 2, 25: 2, 26: 2, 27: 2,
    }

    # 3. Exposed brown soil cross-section directly beneath the lifted grass
    for x in range(2, 28):
        ys0 = y_front[x] + 1
        ys1 = y_front[x] + soil_thick[x]
        for y in range(ys0, ys1 + 1):
            if x in (2, 27):
                px(img, x, y, soil[0])
            elif x >= 22:
                # Shaded right face of lifted soil
                px(img, x, y, soil[1] if y == ys0 else soil[2])
            else:
                # Front-lit exposed brown soil with top lip shadow
                if y == ys0:
                    px(img, x, y, soil[1] if (x % 3 == 0) else soil[2])
                elif y == ys1 and soil_thick[x] == 3:
                    px(img, x, y, soil[2])
                else:
                    px(img, x, y, soil[4] if (x in (6, 10, 13, 16, 19, 21)) else soil[3])

    # Fine pale root threads & soil crumbs in the exposed earth strip
    for rx, ry, rc in [
        (7, 11, soil[5]),
        (11, 10, soil[5]),
        (15, 9, soil[4]),
        (17, 8, soil[5]),
        (20, 7, soil[5]),
        (23, 6, soil[3]),
    ]:
        px(img, rx, ry, rc)

    # 4. Thin 1px ice needles growing UPWARD from the frozen earth bed (x=8..27)
    # Continuous fibrous vertical crystal sheaf (no black tooth-gaps), with
    # bright 1px needles strictly separated so every bright shaft is 1px thin.
    bright_needles = {9, 11, 14, 16, 19, 21, 23, 25}
    mid_needles = {12, 18, 26}
    upward_overlap_cols = {11, 14, 19, 21, 23, 25}

    for x in range(8, 28):
        y_top = y_front[x] + soil_thick[x] + 1
        y_bot = 13 if x <= 24 else 12
        if y_top > y_bot:
            continue

        if x == 27:
            # Dark-ice right silhouette edge of the needle bundle
            for y in range(y_top, y_bot + 1):
                px(img, x, y, cw[0] if y < y_bot else gl[2])
        elif x in bright_needles:
            for y in range(y_top, y_bot + 1):
                if y == y_bot:
                    px(img, x, y, cw[3] if x < 23 else gl[5])
                elif y <= y_top + 1:
                    px(img, x, y, wh[6] if x < 23 else cw[5])
                else:
                    px(img, x, y, cw[5] if x < 23 else cw[4])
            # 1px sharp needle tip pointing UP across the lower edge of the brown soil
            if x in upward_overlap_cols:
                px(img, x, y_top - 1, wh[6] if x < 23 else cw[5])
        elif x in mid_needles:
            for y in range(y_top, y_bot + 1):
                if y == y_top:
                    px(img, x, y, cw[2])
                elif y == y_top + 1:
                    px(img, x, y, cw[4])
                else:
                    px(img, x, y, gl[5] if y == y_bot else cw[3])
        else:
            # Translucent blue-grey recessed ice fibers between bright 1px needles
            for y in range(y_top, y_bot + 1):
                if y == y_top:
                    px(img, x, y, gl[2] if x >= 22 else gl[3])
                elif y == y_bot:
                    px(img, x, y, gl[5] if (x % 2 == 0) else cw[2])
                else:
                    px(img, x, y, gl[4] if (y % 2 == 0) else cw[1])

    # Short foreground & side 1px frost needles sprouting straight UP from the frozen ground
    # Foreground upward spikes in front of the base
    px(img, 10, 13, cw[4])
    px(img, 10, 12, wh[6])
    px(img, 15, 14, gl[4])
    px(img, 15, 13, cw[5])
    px(img, 15, 12, wh[6])
    px(img, 20, 14, gl[4])
    px(img, 20, 13, cw[5])
    px(img, 20, 12, wh[6])

    # Freestanding upward 1px ice needle on the frozen ground to the right (x=28..29)
    px(img, 28, 9, cw[0])
    px(img, 28, 10, wh[6])
    px(img, 28, 11, cw[4])
    px(img, 28, 12, gl[4])
    px(img, 29, 10, cw[0])
    px(img, 29, 11, gl[2])
    px(img, 29, 12, gl[1])

    # 5. Grass top plane ( ~38% of object height in 3/4 view )
    for x in range(2, 28):
        yb = y_back[x]
        yf = y_front[x]
        for y in range(yb, yf + 1):
            if x == 2 or x == 27 or y == yb:
                px(img, x, y, fol[0])
            elif y == yf:
                # Front/right grass rim lip
                px(img, x, y, fol[1] if x >= 22 else fol[2])
            else:
                # Top-left lit grassy turf surface
                if x >= 23:
                    px(img, x, y, fol[3])
                elif y == yb + 1:
                    px(img, x, y, fol[5] if (x % 3 != 0) else fol[4])
                else:
                    px(img, x, y, fol[4] if ((x + y) % 2 == 0) else fol[3])

    # Shaggy grass blade tufts along the back ridge & bright top-left highlights
    for tx in (6, 10, 14, 18, 21):
        yb = y_back[tx]
        px(img, tx, yb - 1, fol[0])
        px(img, tx, yb, fol[5])

    for hx, hy, hc in [
        (5, 7, fol[5]),
        (7, 6, fol[6]),
        (8, 7, fol[5]),
        (11, 5, fol[6]),
        (12, 5, fol[5]),
        (15, 3, fol[6]),
        (16, 4, fol[5]),
        (19, 2, fol[6]),
        (20, 2, fol[5]),
        (21, 2, fol[6]),
        # Subtle frost rime crystals dusting the lifted turf edge
        (17, 3, mid[6]),
        (20, 3, mid[7]),
        (22, 2, mid[7]),
        (24, 3, mid[6]),
    ]:
        px(img, hx, hy, hc)

    # Overhanging 1px grass blades rooting into the top pixel of brown soil
    for gx in (5, 9, 13, 17, 21):
        px(img, gx, y_front[gx] + 1, fol[3] if gx < 20 else fol[2])

    return img


def draw_wild_giant_walnut() -> Image.Image:
    """
    fa-wild-giant-walnut (32x16):
    A giant wrinkled ochre-brown walnut lying on the forest floor in 3/4 view,
    cracked open along its middle seam into two unevenly parted, deeply grooved
    shell halves with a forked left apex, revealing the sculpted 4-lobed pale
    cream kernel inside a dark shell hollow, with a fallen green leaf beside it.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    cream = PAL["cream"]
    soil = PAL["soil"]
    fol = PAL["foliage"]
    moss = PAL["moss"]

    # 1. Forest floor contact shadow & subtle moss/humus crumbs (y=13..15)
    hspan(img, 6, 20, 15, dwood[0])
    px(img, 5, 15, soil[0])
    px(img, 21, 15, soil[0])
    hspan(img, 3, 28, 14, soil[0])
    hspan(img, 8, 18, 14, dwood[0])
    for fx, fy, fc in [
        (2, 13, soil[0]),
        (3, 13, moss[0]),
        (4, 14, moss[1]),
        (22, 13, soil[1]),
        (23, 13, soil[0]),
        (23, 14, moss[0]),
        (29, 13, soil[0]),
    ]:
        px(img, fx, fy, fc)

    # 2. Upper / Back walnut shell half (x=1..20, y=1..6)
    # Corrugated bumpy top outline + pinched left walnut apex (mucro) at (1, 5..6)
    upper_top = {
        1: 5, 2: 4, 3: 3, 4: 2, 5: 2, 6: 1, 7: 1, 8: 2, 9: 1, 10: 1,
        11: 1, 12: 2, 13: 1, 14: 1, 15: 2, 16: 1, 17: 2, 18: 2, 19: 3, 20: 4,
    }
    upper_seam = {
        1: 6, 2: 6, 3: 6, 4: 5, 5: 5, 6: 4, 7: 4, 8: 5, 9: 4, 10: 4,
        11: 4, 12: 5, 13: 4, 14: 4, 15: 4, 16: 4, 17: 5, 18: 5, 19: 6, 20: 6,
    }

    for x in range(1, 21):
        yt = upper_top[x]
        yb = upper_seam[x]
        for y in range(yt, yb + 1):
            if y == yt or x in (1, 20):
                px(img, x, y, wood[0])
            elif y == yb:
                # Sharp cracked woody seam rim along upper shell half
                px(img, x, y, cedar[5] if x < 14 else cedar[4])
            else:
                px(img, x, y, wood[5] if x < 15 else wood[4])

    # Pinched woody tip highlight & deep brain-like shell pits/ridges on upper half
    px(img, 2, 5, cedar[4])
    px(img, 3, 5, wood[4])
    for gx, gy, gc in [
        # Deep dark shell pits/grooves
        (4, 4, wood[1]),
        (5, 3, wood[1]),
        (7, 3, wood[2]),
        (8, 3, wood[1]),
        (10, 3, wood[1]),
        (11, 2, wood[2]),
        (13, 3, wood[1]),
        (14, 2, wood[1]),
        (16, 3, wood[1]),
        (17, 3, wood[2]),
        (18, 4, wood[1]),
        (19, 4, wood[2]),
        (19, 5, wood[2]),
        # High-contrast lit ochre ridges adjacent to pits
        (4, 3, cedar[4]),
        (6, 2, cedar[5]),
        (6, 3, cedar[4]),
        (7, 2, cedar[5]),
        (9, 2, cedar[5]),
        (9, 3, cedar[4]),
        (10, 2, cedar[4]),
        (12, 3, cedar[4]),
        (13, 2, cedar[5]),
        (15, 3, cedar[4]),
        (16, 2, wood[6]),
    ]:
        px(img, gx, gy, gc)

    # 3. Open cracked V-notch at left (x=1..2, y=7..8 stays transparent!) & dark inner shell cavity
    px(img, 3, 7, wood[0])
    px(img, 3, 8, wood[0])
    for x in range(4, 21):
        y0 = upper_seam[x] + 1 if x <= 20 else 6
        for y in range(y0, 10):
            px(img, x, y, dwood[0])
    px(img, 20, 7, wood[0])

    # 4. Pale curvy 4-lobed walnut kernel nestled inside the dark hollow cavity (x=5..18, y=5..9)
    # Left curvy butterfly hemisphere (x=5..11, y=5..9)
    kernel_pixels = [
        # Upper-left curvy lobe
        (6, 6, cream[4]), (7, 5, cream[5]), (8, 5, cream[6]), (9, 5, cream[6]),
        (10, 5, cream[5]), (11, 5, cream[3]),
        (7, 6, cream[6]), (8, 6, cream[5]), (9, 6, cream[2]), (10, 6, cream[4]), (11, 6, cream[3]),
        # Horizontal wavy brain sulcus / fold (y=7)
        (5, 7, cream[3]), (6, 7, cream[5]), (7, 7, cream[2]), (8, 7, cream[1]),
        (9, 7, cream[3]), (10, 7, cream[5]), (11, 7, cream[2]),
        # Lower-left curvy lobe
        (5, 8, cream[2]), (6, 8, cream[4]), (7, 8, cream[5]), (8, 8, cream[5]),
        (9, 8, cream[4]), (10, 8, cream[5]), (11, 8, cream[3]),
        (6, 9, cream[2]), (7, 9, cream[3]), (8, 9, cream[3]), (9, 9, cream[2]), (10, 9, cream[3]),
        # Central thin woody partition / septum (x=12)
        (12, 5, wood[1]), (12, 6, wood[3]), (12, 7, cedar[2]), (12, 8, wood[2]), (12, 9, wood[1]),
        # Upper-right curvy lobe (x=13..18)
        (13, 5, cream[4]), (14, 5, cream[5]), (15, 5, cream[6]), (16, 5, cream[4]),
        (13, 6, cream[5]), (14, 6, cream[2]), (15, 6, cream[5]), (16, 6, cream[5]), (17, 6, cream[3]),
        # Horizontal wavy brain sulcus / fold (y=7)
        (13, 7, cream[2]), (14, 7, cream[4]), (15, 7, cream[1]), (16, 7, cream[2]),
        (17, 7, cream[4]), (18, 7, cream[3]),
        # Lower-right curvy lobe
        (13, 8, cream[3]), (14, 8, cream[5]), (15, 8, cream[4]), (16, 8, cream[5]),
        (17, 8, cream[4]), (18, 8, cream[2]),
        (13, 9, cream[2]), (14, 9, cream[3]), (15, 9, cream[2]), (16, 9, cream[3]), (17, 9, cream[2]),
    ]
    for kx, ky, kc in kernel_pixels:
        px(img, kx, ky, kc)

    # 5. Lower / Front walnut shell half (x=2..22, y=8..14) - unevenly shifted right & dropped open
    lower_seam = {
        2: 9, 3: 9, 4: 9, 5: 9, 6: 10, 7: 10, 8: 10, 9: 10, 10: 10,
        11: 10, 12: 10, 13: 10, 14: 10, 15: 10, 16: 10, 17: 10, 18: 10,
        19: 9, 20: 8, 21: 8, 22: 8,
    }
    lower_bot = {
        2: 10, 3: 11, 4: 12, 5: 13, 6: 14, 7: 14, 8: 14, 9: 14, 10: 14,
        11: 14, 12: 13, 13: 14, 14: 14, 15: 14, 16: 14, 17: 14, 18: 14,
        19: 13, 20: 13, 21: 12, 22: 11,
    }

    for x in range(2, 23):
        yt = lower_seam[x]
        yb = lower_bot[x]
        for y in range(yt, yb + 1):
            if x in (2, 22) or y == yb:
                px(img, x, y, wood[0])
            elif y == yt:
                # Top-facing cracked woody shell wall thickness
                px(img, x, y, cedar[5] if x < 12 else (cedar[4] if x < 19 else cedar[3]))
            else:
                px(img, x, y, wood[4] if x < 16 else wood[3])

    # Cupped hollow pocket & rim detail on the unevenly extended right end of lower shell
    px(img, 3, 9, cedar[4])
    px(img, 3, 10, wood[4])
    px(img, 19, 8, dwood[0])
    px(img, 20, 9, cedar[3])
    px(img, 21, 9, wood[4])

    # Deep dark wrinkles, pits & ochre ridges across the front face of the lower shell (y=11..13)
    for lx, ly, lc in [
        # Deep dark convolutions/pits
        (5, 11, wood[1]),
        (6, 12, wood[1]),
        (8, 11, wood[2]),
        (9, 12, wood[1]),
        (10, 13, wood[2]),
        (11, 11, wood[1]),
        (12, 12, wood[1]),
        (14, 11, wood[1]),
        (15, 12, wood[1]),
        (16, 13, wood[2]),
        (17, 11, wood[1]),
        (18, 12, wood[1]),
        (19, 11, wood[2]),
        (20, 11, wood[1]),
        (21, 10, wood[2]),
        (21, 11, wood[1]),
        # Raised ochre-brown gnarly ridges
        (4, 10, cedar[4]),
        (4, 11, wood[5]),
        (5, 12, wood[5]),
        (6, 11, cedar[4]),
        (7, 11, cedar[4]),
        (7, 12, wood[5]),
        (7, 13, wood[3]),
        (8, 12, cedar[3]),
        (10, 11, cedar[4]),
        (10, 12, wood[5]),
        (12, 11, cedar[3]),
        (13, 11, cedar[4]),
        (13, 12, wood[5]),
        (13, 13, wood[3]),
        (15, 11, cedar[3]),
        (16, 11, wood[5]),
        (16, 12, wood[4]),
        (18, 11, wood[5]),
        (19, 12, wood[2]),
        (20, 12, wood[2]),
    ]:
        px(img, lx, ly, lc)

    # 6. Fallen green forest leaf beside the walnut on the right (x=23..30, y=8..13)
    leaf_pixels = [
        # Woody petiole / stem
        (23, 12, wood[1]), (24, 12, wood[3]),
        # Darkest foliage[0] outer leaf outline
        (26, 8, fol[0]), (27, 8, fol[0]), (28, 8, fol[0]),
        (25, 9, fol[0]), (29, 9, fol[0]), (30, 9, fol[0]),
        (24, 10, fol[0]), (30, 10, fol[0]),
        (24, 11, fol[0]), (30, 11, fol[0]),
        (29, 12, fol[0]),
        (25, 13, fol[0]), (26, 13, fol[0]), (27, 13, fol[0]), (28, 13, fol[0]),
        # Lit upper leaf half, central midrib vein (fol[6]), and shaded lower blade
        (26, 9, fol[5]), (27, 9, fol[6]), (28, 9, fol[5]),
        (25, 10, fol[5]), (26, 10, fol[4]), (27, 10, fol[5]), (28, 10, fol[6]), (29, 10, fol[4]),
        (25, 11, fol[6]), (26, 11, fol[6]), (27, 11, fol[3]), (28, 11, fol[3]), (29, 11, fol[2]),
        (25, 12, fol[3]), (26, 12, fol[2]), (27, 12, fol[2]), (28, 12, fol[1]),
    ]
    for fx, fy, fc in leaf_pixels:
        px(img, fx, fy, fc)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(1632)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-frost-heaved-turf": (draw_frost_heaved_turf(), (32, 16)),
        "fa-wild-giant-walnut": (draw_wild_giant_walnut(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        validate_sprite(img, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()