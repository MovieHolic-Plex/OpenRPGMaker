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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(px, w: int, h: int, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w: int, h: int, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, col)


def vline(px, w: int, h: int, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(px, w, h, x, y, col)


def rect_fill(px, w: int, h: int, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(px, w, h, x, y, col)


def draw_sea_chest_bunk() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    blue = PAL["blue"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    red = PAL["red"]
    kuro = PAL["kuro"]

    # 1. Soft opaque contact shadow under the long sea chest
    hline(px, w, h, 4, 43, 30, kuro[0])
    put(px, w, h, 3, 30, kuro[1])
    put(px, w, h, 44, 30, kuro[1])
    put(px, w, h, 2, 29, kuro[1])
    put(px, w, h, 45, 29, kuro[1])

    # 2. Long blue sea chest base (lid overhang x:2..45 y:18..20, chest body x:3..44 y:21..29)
    # Lid lip
    hline(px, w, h, 2, 45, 18, blue[0])
    hline(px, w, h, 3, 24, 18, blue[5])
    hline(px, w, h, 25, 44, 18, blue[4])
    put(px, w, h, 2, 19, blue[0])
    hline(px, w, h, 3, 18, 19, blue[4])
    hline(px, w, h, 19, 34, 19, blue[3])
    hline(px, w, h, 35, 44, 19, blue[2])
    put(px, w, h, 45, 19, blue[0])
    hline(px, w, h, 2, 45, 20, blue[0])

    # Chest front body (y:21..29)
    for y in range(21, 29):
        put(px, w, h, 3, y, blue[0])
        put(px, w, h, 44, y, blue[0])
    hline(px, w, h, 3, 44, 29, blue[0])

    # Shadow right under lid overhang
    hline(px, w, h, 4, 27, 21, blue[1])
    hline(px, w, h, 28, 43, 21, blue[0])

    # Upper blue plank (y:22..24)
    for y in range(22, 25):
        for x in range(4, 44):
            if x <= 5:
                c = blue[4]
            elif x <= 19:
                c = blue[4] if (y == 22 and x < 14) else blue[3]
            elif x <= 34:
                c = blue[3] if y < 24 else blue[2]
            elif x <= 41:
                c = blue[2]
            else:
                c = blue[1]
            put(px, w, h, x, y, c)

    # Plank horizontal seam (y:25)
    hline(px, w, h, 4, 29, 25, blue[1])
    hline(px, w, h, 30, 43, 25, blue[0])

    # Lower blue plank & base plinth (y:26..28)
    for y in range(26, 29):
        for x in range(4, 44):
            if y == 28:
                c = blue[2] if x < 22 else blue[1]
            elif x <= 5:
                c = blue[3]
            elif x <= 20:
                c = blue[3] if y == 26 else blue[2]
            elif x <= 35:
                c = blue[2]
            else:
                c = blue[1]
            put(px, w, h, x, y, c)

    # Center brass lock escutcheon on sea chest front
    rect_fill(px, w, h, 22, 19, 25, 22, yellow[0])
    put(px, w, h, 23, 19, yellow[5])
    put(px, w, h, 24, 19, yellow[4])
    put(px, w, h, 23, 20, yellow[0])  # keyhole
    put(px, w, h, 24, 20, yellow[3])
    put(px, w, h, 23, 21, yellow[3])
    put(px, w, h, 24, 21, yellow[2])

    # Twin brass carrying handles exposed along the front
    for hx, bright in ((10, True), (30, False)):
        # Cast shadow on blue chest under handle loop
        hline(px, w, h, hx + 1, hx + 6, 27, blue[0])
        # Mounting brackets (hx+1..hx+2 and hx+5..hx+6, y:22..23)
        rect_fill(px, w, h, hx, 22, hx + 2, 23, yellow[0])
        rect_fill(px, w, h, hx + 5, 22, hx + 7, 23, yellow[0])
        put(px, w, h, hx + 1, 22, yellow[5] if bright else yellow[4])
        put(px, w, h, hx + 2, 22, yellow[3])
        put(px, w, h, hx + 1, 23, yellow[3])
        put(px, w, h, hx + 5, 22, yellow[4])
        put(px, w, h, hx + 6, 22, yellow[2])
        put(px, w, h, hx + 6, 23, yellow[2])

        # U-shaped brass bail handle
        put(px, w, h, hx, 24, yellow[0])
        put(px, w, h, hx, 25, yellow[0])
        put(px, w, h, hx + 1, 24, yellow[4])
        put(px, w, h, hx + 1, 25, yellow[5])

        put(px, w, h, hx + 7, 24, yellow[0])
        put(px, w, h, hx + 7, 25, yellow[0])
        put(px, w, h, hx + 6, 24, yellow[3])
        put(px, w, h, hx + 6, 25, yellow[3])

        # Recessed shadow inside bail loop
        hline(px, w, h, hx + 2, hx + 5, 23, blue[1])
        hline(px, w, h, hx + 2, hx + 5, 24, blue[0])

        # Bottom horizontal grip bar
        put(px, w, h, hx + 2, 25, yellow[5])
        put(px, w, h, hx + 3, 25, yellow[4])
        put(px, w, h, hx + 4, 25, yellow[4])
        put(px, w, h, hx + 5, 25, yellow[3])
        hline(px, w, h, hx + 1, hx + 6, 26, yellow[0])

    # 3. Striped mattress resting on the chest top between the two teak ends (x:9..38, y:5..17)
    red_cols = {13, 14, 18, 19, 23, 24, 28, 29, 33, 34}
    for x in range(9, 39):
        is_red = x in red_cols
        ramp = red if is_red else cream
        # Back top outline
        put(px, w, h, x, 5, ramp[0])
        # Top plane (y:6..12) + front crown ridge (y:13) -> 9px deep visible top surface
        for y in range(6, 14):
            if x == 9:
                c = ramp[2]
            elif x == 10:
                c = ramp[3] if not is_red else ramp[2]
            elif x == 38:
                c = ramp[3] if not is_red else ramp[2]
            elif y == 6:
                c = ramp[4] if (not is_red and x < 28) else (ramp[3] if not is_red else ramp[2])
            elif y == 13:
                # Crown piping highlight between top plane and front mattress face
                if is_red:
                    c = ramp[4] if x < 26 else ramp[3]
                else:
                    c = ramp[6] if x < 28 else ramp[5]
            else:
                if is_red:
                    c = ramp[4] if (x < 25 and y <= 10) else (ramp[3] if x < 30 else ramp[2])
                else:
                    c = ramp[6] if (x < 24 and y <= 10) else (ramp[5] if x < 32 else ramp[4])
            put(px, w, h, x, y, c)

        # Front vertical rolled face of mattress (y:14..16)
        for y in range(14, 17):
            if x == 9:
                c = ramp[1]
            elif y == 14:
                c = (ramp[3] if x < 27 else ramp[2]) if is_red else (ramp[4] if x < 27 else ramp[3])
            elif y == 15:
                c = (ramp[2] if x < 27 else ramp[1]) if is_red else (ramp[3] if x < 27 else ramp[2])
            else:
                c = ramp[1] if is_red else (ramp[2] if x < 27 else ramp[1])
            put(px, w, h, x, y, c)

        # Bottom mattress seam resting on chest lid
        put(px, w, h, x, 17, ramp[0])

    # Subtle quilted button tufts on mattress top plane
    for tx in (16, 21, 26, 31):
        put(px, w, h, tx, 9, cream[3])
        put(px, w, h, tx, 10, cream[6])

    # 4. Two raised teak ends (left x:3..8 y:2..17, right x:39..44 y:2..17)
    for side, x0 in (("left", 3), ("right", 39)):
        x1 = x0 + 5
        # Material outline (cha[0]) with 1px chamfered top post corners
        hline(px, w, h, x0 + 1, x1 - 1, 2, cha[0])
        vline(px, w, h, x0, 3, 17, cha[0])
        vline(px, w, h, x1, 3, 17, cha[0])
        hline(px, w, h, x0, x1, 17, cha[0])

        is_left = side == "left"
        # Top plane of raised teak end (y:3..10): back post cap, recessed top rail, front post cap
        for y in range(3, 11):
            for dx in range(1, 5):
                x = x0 + dx
                if y in (5, 8):
                    # Joinery groove between corner posts and center rail
                    c = cha[4] if (is_left and dx <= 2) else cha[3]
                elif y in (3, 9) and dx == 1:
                    c = cha[7] if is_left else cha[6]
                elif y in (3, 9, 10):
                    c = cha[6] if (is_left or dx <= 2) else cha[5]
                else:
                    if is_left:
                        c = cha[6] if dx <= 2 else cha[5]
                    else:
                        c = cha[5] if dx <= 2 else cha[4]
                put(px, w, h, x, y, c)

        # Front vertical face of teak end post/panel (y:11..16)
        hline(px, w, h, x0 + 1, x1 - 1, 11, cha[2] if is_left else cha[1])
        for y in range(12, 16):
            for dx in range(1, 5):
                x = x0 + dx
                if is_left:
                    c = cha[5] if dx == 1 else (cha[4] if dx <= 3 else cha[3])
                else:
                    c = cha[4] if dx == 1 else (cha[3] if dx <= 3 else cha[2])
                put(px, w, h, x, y, c)
        # Wood grain accent
        put(px, w, h, x0 + 2, 14, cha[3] if is_left else cha[2])
        hline(px, w, h, x0 + 1, x1 - 1, 16, cha[2] if is_left else cha[1])

    return img


def draw_pirate_coat_screen() -> Image.Image:
    w, h = 48, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cha = PAL["cha"]
    cream = PAL["cream"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    kuro = PAL["kuro"]

    # 1. Soft contact shadows under splayed feet and hinged U-shaped footprint
    rect_fill(px, w, h, 2, 44, 8, 46, kuro[0])
    put(px, w, h, 2, 44, kuro[1])
    put(px, w, h, 8, 46, kuro[1])

    rect_fill(px, w, h, 39, 44, 45, 46, kuro[0])
    put(px, w, h, 45, 44, kuro[1])
    put(px, w, h, 39, 46, kuro[1])

    rect_fill(px, w, h, 13, 39, 18, 41, kuro[0])
    rect_fill(px, w, h, 29, 39, 34, 41, kuro[0])

    hline(px, w, h, 16, 31, 37, kuro[0])
    hline(px, w, h, 17, 30, 38, kuro[1])
    for x in range(6, 15):
        sy = 37 + (15 - x) // 2
        put(px, w, h, x, sy, kuro[0])
        put(px, w, h, x, sy + 1, kuro[1])
    for x in range(33, 42):
        sy = 37 + (x - 32) // 2
        put(px, w, h, x, sy, kuro[0])
        put(px, w, h, x, sy + 1, kuro[1])

    # 2. Rear heel hints of splayed teak feet (sticking slightly behind hinge posts)
    rect_fill(px, w, h, 14, 34, 17, 36, cha[0])
    rect_fill(px, w, h, 30, 34, 33, 36, cha[0])

    # 3. Middle sailcloth panel (x:15..32, y:5..36)
    rect_fill(px, w, h, 15, 5, 32, 36, cha[0])
    # Top teak rail (3/4 top surface y:6..7, front y:8)
    hline(px, w, h, 16, 24, 6, cha[6])
    hline(px, w, h, 25, 31, 6, cha[5])
    hline(px, w, h, 16, 24, 7, cha[5])
    hline(px, w, h, 25, 31, 7, cha[4])
    hline(px, w, h, 16, 31, 8, cha[3])
    # Left & right vertical stiles
    vline(px, w, h, 16, 6, 35, cha[4])
    vline(px, w, h, 31, 6, 35, cha[3])
    # Bottom teak rail (3/4 top ledge y:33, front y:34..35)
    hline(px, w, h, 16, 24, 33, cha[5])
    hline(px, w, h, 25, 31, 33, cha[4])
    hline(px, w, h, 16, 24, 34, cha[4])
    hline(px, w, h, 25, 31, 34, cha[3])
    hline(px, w, h, 16, 31, 35, cha[2])

    # Middle sailcloth inset (x:17..30, y:9..32)
    hline(px, w, h, 17, 30, 9, cream[0])
    for y in range(10, 33):
        for x in range(17, 31):
            c = cream[5] if x < 24 else cream[4]
            if x == 23:
                c = cream[3]  # vertical sail stitch seam
            put(px, w, h, x, y, c)
    # Corner sail grommets visible near bottom
    put(px, w, h, 18, 31, cream[1])
    put(px, w, h, 29, 31, cream[1])

    # 4. Left angled sailcloth panel (x:4..14, forward-angled wing for 3/4 depth)
    for x in range(4, 15):
        dy = (15 - x) // 2
        yt = 5 + dy
        yb = 36 + dy
        if x == 4:
            vline(px, w, h, x, yt + 1, yb, cha[0])
        elif x == 5:
            # 3/4 visible outer-left thickness of teak stile
            put(px, w, h, x, yt, cha[0])
            vline(px, w, h, x, yt + 1, yt + 12, cha[6])
            vline(px, w, h, x, yt + 13, yb - 1, cha[5])
            put(px, w, h, x, yb, cha[0])
        elif x == 6:
            put(px, w, h, x, yt, cha[0])
            put(px, w, h, x, yt + 1, cha[7])
            put(px, w, h, x, yt + 2, cha[6])
            vline(px, w, h, x, yt + 3, yb - 1, cha[4])
            put(px, w, h, x, yb, cha[0])
        elif x == 14:
            put(px, w, h, x, yt, cha[0])
            put(px, w, h, x, yt + 1, cha[6])
            put(px, w, h, x, yt + 2, cha[5])
            vline(px, w, h, x, yt + 3, yb - 1, cha[3])
            put(px, w, h, x, yb, cha[0])
        else:
            # Top teak rail (yt..yt+4)
            put(px, w, h, x, yt, cha[0])
            put(px, w, h, x, yt + 1, cha[7] if x <= 9 else cha[6])
            put(px, w, h, x, yt + 2, cha[6] if x <= 10 else cha[5])
            put(px, w, h, x, yt + 3, cha[4])
            put(px, w, h, x, yt + 4, cream[0])

            # Sailcloth canvas (yt+5..yb-4)
            for y in range(yt + 5, yb - 3):
                if y == yt + 5:
                    c = cream[2]
                elif y == yt + 15:
                    c = cream[2]  # reef-band stitch line
                elif y == yt + 16:
                    c = cream[6]
                elif x == 7:
                    c = cream[3]
                elif x == 10:
                    c = cream[3]  # vertical panel seam
                else:
                    c = cream[6] if (x <= 10 and y < yt + 15) else (cream[5] if y < yt + 21 else cream[4])
                put(px, w, h, x, y, c)

            # Sail grommets
            if x in (8, 12):
                put(px, w, h, x, yt + 7, cream[1])
                put(px, w, h, x, yb - 5, cream[1])

            # Bottom teak rail (yb-3..yb)
            put(px, w, h, x, yb - 3, cha[5])
            put(px, w, h, x, yb - 2, cha[4])
            put(px, w, h, x, yb - 1, cha[3])
            put(px, w, h, x, yb, cha[0])

    # 5. Right angled sailcloth panel (x:33..43, forward-angled wing shaded slightly darker)
    for x in range(33, 44):
        dy = (x - 32) // 2
        yt = 5 + dy
        yb = 36 + dy
        if x == 43:
            vline(px, w, h, x, yt + 1, yb, cha[0])
        elif x == 42:
            put(px, w, h, x, yt, cha[0])
            put(px, w, h, x, yt + 1, cha[5])
            vline(px, w, h, x, yt + 2, yb - 1, cha[2])
            put(px, w, h, x, yb, cha[0])
        elif x == 41:
            put(px, w, h, x, yt, cha[0])
            put(px, w, h, x, yt + 1, cha[5])
            put(px, w, h, x, yt + 2, cha[4])
            vline(px, w, h, x, yt + 3, yb - 1, cha[3])
            put(px, w, h, x, yb, cha[0])
        elif x == 33:
            put(px, w, h, x, yt, cha[0])
            put(px, w, h, x, yt + 1, cha[5])
            put(px, w, h, x, yt + 2, cha[4])
            vline(px, w, h, x, yt + 3, yb - 1, cha[4])
            put(px, w, h, x, yb, cha[0])
        else:
            # Top teak rail
            put(px, w, h, x, yt, cha[0])
            put(px, w, h, x, yt + 1, cha[5])
            put(px, w, h, x, yt + 2, cha[4])
            put(px, w, h, x, yt + 3, cha[3])
            put(px, w, h, x, yt + 4, cream[0])

            # Sailcloth canvas
            for y in range(yt + 5, yb - 3):
                if y == yt + 5:
                    c = cream[1]
                elif y == yt + 15:
                    c = cream[2]
                elif y == yt + 16:
                    c = cream[5]
                elif x == 34:
                    c = cream[2]
                elif x == 37:
                    c = cream[2]
                else:
                    c = cream[5] if (x <= 36 and y < yt + 15) else (cream[4] if y < yt + 21 else cream[3])
                put(px, w, h, x, y, c)

            if x in (35, 39):
                put(px, w, h, x, yt + 7, cream[1])
                put(px, w, h, x, yb - 5, cream[1])

            # Bottom teak rail
            put(px, w, h, x, yb - 3, cha[4])
            put(px, w, h, x, yb - 2, cha[3])
            put(px, w, h, x, yb - 1, cha[2])
            put(px, w, h, x, yb, cha[0])

    # 6. Splayed teak feet in foreground (4 flared deck shoes with 3/4 top bevels)
    # Outer-left splayed foot (flares down-left x:2..7, y:41..45)
    rect_fill(px, w, h, 3, 41, 7, 45, cha[0])
    vline(px, w, h, 2, 42, 44, cha[0])
    hline(px, w, h, 3, 6, 42, cha[6])
    hline(px, w, h, 3, 6, 43, cha[5])
    put(px, w, h, 3, 42, cha[7])
    hline(px, w, h, 3, 6, 44, cha[3])

    # Left-hinge splayed foot (x:13..17, y:36..40)
    rect_fill(px, w, h, 13, 36, 17, 40, cha[0])
    hline(px, w, h, 14, 16, 37, cha[6])
    hline(px, w, h, 14, 16, 38, cha[5])
    hline(px, w, h, 14, 16, 39, cha[3])

    # Right-hinge splayed foot (x:30..34, y:36..40)
    rect_fill(px, w, h, 30, 36, 34, 40, cha[0])
    hline(px, w, h, 31, 33, 37, cha[5])
    hline(px, w, h, 31, 33, 38, cha[4])
    hline(px, w, h, 31, 33, 39, cha[2])

    # Outer-right splayed foot (flares down-right x:40..45, y:41..45)
    rect_fill(px, w, h, 40, 41, 44, 45, cha[0])
    vline(px, w, h, 45, 42, 44, cha[0])
    hline(px, w, h, 41, 44, 42, cha[5])
    hline(px, w, h, 41, 44, 43, cha[4])
    hline(px, w, h, 41, 44, 44, cha[2])

    # 7. Brass butterfly hinges joining the 3 panels (upper & lower pairs)
    for hx in (14, 31):
        for hy in (13, 28):
            rect_fill(px, w, h, hx, hy, hx + 2, hy + 2, yellow[0])
            put(px, w, h, hx, hy + 1, yellow[5] if hx == 14 else yellow[4])
            put(px, w, h, hx + 1, hy + 1, yellow[4] if hx == 14 else yellow[3])
            put(px, w, h, hx + 2, hy + 1, yellow[3] if hx == 14 else yellow[2])

    # 8. Broad crimson captain's coat folded over the middle panel
    # Cast shadow on middle sailcloth below the coat hem
    hline(px, w, h, 17, 30, 28, cream[1])
    hline(px, w, h, 18, 29, 29, cream[2])

    # Top folded 3/4 plane of the broad coat draped over middle bar (x:17..30, y:3..10)
    hline(px, w, h, 18, 29, 3, red[0])
    put(px, w, h, 17, 4, red[0])
    hline(px, w, h, 18, 24, 4, red[4])
    hline(px, w, h, 25, 29, 4, red[3])
    put(px, w, h, 30, 4, red[0])

    for y in range(5, 11):
        put(px, w, h, 17, y, red[0])
        put(px, w, h, 30, y, red[0])
        for x in range(18, 30):
            if y <= 6:
                c = red[5] if (x <= 21 and y == 5) else (red[4] if x <= 25 else red[3])
            elif y == 7:
                # Folded lapel / collar crease across top plane
                c = red[2] if 19 <= x <= 25 else (red[4] if x < 19 else red[3])
            elif y in (8, 9):
                # Front fold crest catching top-left light
                c = red[4] if x <= 24 else red[3]
            else:
                c = red[3] if x <= 24 else red[2]
            put(px, w, h, x, y, c)

    # Gold collar trim peek on top fold
    put(px, w, h, 20, 6, yellow[5])
    put(px, w, h, 21, 6, yellow[4])
    put(px, w, h, 22, 6, yellow[3])

    # Front hanging skirt/body of crimson coat (x:17..30, flaring to x:16 at y:21..26)
    for y in range(11, 27):
        xl = 16 if y >= 21 else 17
        put(px, w, h, xl, y, red[0])
        put(px, w, h, 30, y, red[0])
        for x in range(xl + 1, 30):
            if x == 18:
                c = red[4] if y < 23 else red[3]
            elif x in (19, 20):
                c = red[3]
            elif x == 21:
                c = red[1]  # deep cloth fold
            elif x == 22:
                c = red[3]  # button placket edge
            elif x == 23:
                c = red[1]  # center overlap seam
            else:
                # Shaded right half behind foreground sleeve
                c = red[2] if x <= 26 else red[1]
            put(px, w, h, x, y, c)

    # Split tailored captain's coat hem (y:26..27)
    hline(px, w, h, 16, 22, 27, red[0])
    put(px, w, h, 23, 25, red[0])
    put(px, w, h, 23, 26, cream[1])  # tail split notch
    hline(px, w, h, 24, 30, 27, red[0])

    # Small brass/gold buttons along coat front placket (x=22)
    for by in (12, 15, 18, 21, 24):
        put(px, w, h, 22, by, yellow[4])

    # Foreground right sleeve + ONE gold cuff visible in front (x:23..30, y:10..22)
    for y in range(10, 17):
        put(px, w, h, 24, y, red[0])  # sleeve shadow edge separating it from chest
        put(px, w, h, 25, y, red[4])
        put(px, w, h, 26, y, red[3])
        put(px, w, h, 27, y, red[3] if y < 14 else red[2])
        put(px, w, h, 28, y, red[2])
        put(px, w, h, 29, y, red[1])
        put(px, w, h, 30, y, red[0])

    # Prominent upturned wide gold captain's cuff (x:23..30, y:17..22)
    rect_fill(px, w, h, 23, 17, 30, 22, yellow[0])
    # Top turned-back gold cuff lip
    put(px, w, h, 24, 18, yellow[5])
    put(px, w, h, 25, 18, yellow[5])
    put(px, w, h, 26, 18, yellow[4])
    put(px, w, h, 27, 18, yellow[4])
    put(px, w, h, 28, 18, yellow[3])
    put(px, w, h, 29, 18, yellow[2])
    # Gold brocade cuff body
    for y in (19, 20):
        put(px, w, h, 24, y, yellow[4])
        put(px, w, h, 25, y, yellow[4] if y == 19 else yellow[3])
        put(px, w, h, 26, y, yellow[3])
        put(px, w, h, 27, y, yellow[3])
        put(px, w, h, 28, y, yellow[2])
        put(px, w, h, 29, y, yellow[1])
    # Gleaming cuff buttons
    put(px, w, h, 25, 19, yellow[5])
    put(px, w, h, 25, 20, yellow[1])
    put(px, w, h, 27, 19, yellow[5])
    put(px, w, h, 27, 20, yellow[1])
    # Lower cuff rim & dark inner sleeve opening
    put(px, w, h, 24, 21, yellow[3])
    hline(px, w, h, 25, 28, 21, red[0])
    put(px, w, h, 29, 21, yellow[2])
    # Cast shadow under the gold cuff onto the crimson coat skirt
    hline(px, w, h, 24, 29, 23, red[0])

    return img


def draw_ships_wheel_churn() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    blue = PAL["blue"]
    wood = PAL["wood"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    glass = PAL["glass"]
    kuro = PAL["kuro"]

    # 1. Soft opaque contact shadow under the skids and tub
    hline(px, w, h, 4, 21, 30, kuro[0])
    put(px, w, h, 3, 30, kuro[1])
    put(px, w, h, 22, 30, kuro[1])
    hline(px, w, h, 3, 22, 29, kuro[0])
    put(px, w, h, 2, 29, kuro[1])
    put(px, w, h, 23, 29, kuro[1])

    # 2. Short wooden skids under the tub (left x:3..8, right x:16..21, cross-tie x:9..15)
    rect_fill(px, w, h, 8, 27, 16, 28, wood[0])
    hline(px, w, h, 9, 15, 27, wood[2])

    # Left short skid (3/4 top bevel y:27, front end-grain y:28)
    rect_fill(px, w, h, 3, 26, 8, 29, wood[0])
    put(px, w, h, 4, 27, wood[6])
    hline(px, w, h, 5, 6, 27, wood[5])
    put(px, w, h, 7, 27, wood[4])
    hline(px, w, h, 4, 5, 28, wood[4])
    hline(px, w, h, 6, 7, 28, wood[3])

    # Right short skid
    rect_fill(px, w, h, 16, 26, 21, 29, wood[0])
    put(px, w, h, 17, 27, wood[5])
    hline(px, w, h, 18, 19, 27, wood[4])
    put(px, w, h, 20, 27, wood[3])
    hline(px, w, h, 17, 18, 28, wood[3])
    hline(px, w, h, 19, 20, 28, wood[2])

    # 3. Blue wooden stave ice-cream tub (top ellipse center=(12, 8), rx=10, ry=4.5; front staves y:9..27)
    for y in range(8, 28):
        if y <= 16:
            xl, xr = 2, 22
        elif y <= 24:
            xl, xr = 3, 21
        elif y == 25:
            xl, xr = 4, 20
        elif y == 26:
            xl, xr = 6, 18
        else:
            hline(px, w, h, 6, 18, 27, blue[0])
            continue

        put(px, w, h, xl, y, blue[0])
        put(px, w, h, xr, y, blue[0])
        if y == 25:
            put(px, w, h, 5, y, blue[0])
            put(px, w, h, 19, y, blue[0])

        for x in range(xl + 1, xr):
            if y == 25 and x in (5, 19):
                continue
            # Cylindrical top-left lighting across vertical wooden staves
            if x <= 4:
                idx = 3
            elif x <= 8:
                idx = 5 if (x in (6, 7) and y < 20) else 4
            elif x <= 13:
                idx = 3
            elif x <= 17:
                idx = 2
            else:
                idx = 1
            # Vertical stave grooves
            if x in (6, 10, 14, 18):
                idx = max(1, idx - 1)
            if y == 26:
                idx = max(1, idx - 1)
            put(px, w, h, x, y, blue[idx])

    # Two curved steel hoops around the blue tub
    for hy_base, xl, xr in ((15, 2, 22), (22, 3, 21)):
        for x in range(xl, xr + 1):
            curve = -1 if (x <= xl + 2 or x >= xr - 2) else 0
            hy = hy_base + curve
            if x in (xl, xr):
                put(px, w, h, x, hy, steel[0])
                put(px, w, h, x, hy + 1, steel[0])
            else:
                if x <= 5:
                    top_c = steel[4]
                elif x <= 10:
                    top_c = steel[5]
                elif x <= 15:
                    top_c = steel[4]
                elif x <= 18:
                    top_c = steel[3]
                else:
                    top_c = steel[2]
                put(px, w, h, x, hy, top_c)
                put(px, w, h, x, hy + 1, steel[1] if x < 14 else steel[0])
        # Hoop rivets
        put(px, w, h, 8, hy_base, steel[6])
        put(px, w, h, 15, hy_base, steel[5])

    # 3/4 Top plane of the blue tub (y:3..12, x:2..22): wooden rim, packed crushed ice, central canister
    for y in range(3, 13):
        for x in range(2, 23):
            dx = (x - 12.0) / 10.0
            dy = (y - 7.5) / 4.5
            d = dx * dx + dy * dy
            if d <= 1.06:
                if d >= 0.80:
                    # Outer outline of top ellipse
                    c = blue[0]
                elif d >= 0.52:
                    # Top wooden stave rim thickness
                    if x < 11 and y <= 8:
                        c = blue[5]
                    elif x < 16:
                        c = blue[4]
                    else:
                        c = blue[3]
                elif d >= 0.42:
                    # Inner tub rim wall
                    c = blue[1] if y < 7 else blue[2]
                else:
                    # Crushed ice & salt moat packed inside tub
                    checker = (x * 3 + y * 5) % 5
                    if checker == 0:
                        c = coolwhite[5]
                    elif checker == 1:
                        c = glass[6]
                    elif checker == 2:
                        c = coolwhite[4]
                    elif checker == 3:
                        c = glass[5]
                    else:
                        c = coolwhite[2]
                put(px, w, h, x, y, c)

    # Central metal freezer canister lid inside the ice moat (x:9..15, y:6..10)
    for y in range(6, 11):
        for x in range(9, 16):
            dx = (x - 12.0) / 3.2
            dy = (y - 8.0) / 2.1
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d >= 0.62:
                    put(px, w, h, x, y, steel[0])
                else:
                    put(px, w, h, x, y, steel[6] if (x <= 11 and y <= 8) else (steel[5] if x <= 13 else steel[3]))

    # 4. Brass crossbar spanning the tub top + central dasher turret + right crank bracket
    # Left rim clasp (x:2..3, y:6..9)
    rect_fill(px, w, h, 2, 6, 3, 9, yellow[0])
    put(px, w, h, 2, 7, yellow[4])
    put(px, w, h, 3, 7, yellow[5])
    put(px, w, h, 2, 8, yellow[3])

    # Horizontal brass crossbar across tub center (x:3..22, y:6..8)
    hline(px, w, h, 3, 22, 6, yellow[0])
    hline(px, w, h, 3, 10, 7, yellow[5])
    hline(px, w, h, 11, 17, 7, yellow[4])
    hline(px, w, h, 18, 21, 7, yellow[3])
    hline(px, w, h, 4, 14, 8, yellow[2])
    hline(px, w, h, 15, 21, 8, yellow[0])

    # Central brass gear turret over canister (x:10..14, y:5..9)
    rect_fill(px, w, h, 10, 5, 14, 9, yellow[0])
    put(px, w, h, 11, 6, yellow[5])
    put(px, w, h, 12, 6, yellow[4])
    put(px, w, h, 13, 6, yellow[3])
    put(px, w, h, 11, 7, yellow[5])
    put(px, w, h, 12, 7, yellow[4])
    put(px, w, h, 13, 7, yellow[2])
    put(px, w, h, 11, 8, yellow[3])
    put(px, w, h, 12, 8, yellow[2])
    put(px, w, h, 13, 8, yellow[1])

    # Right-side brass gear housing & crank axle feeding into ship's wheel hub at (24, 13)
    rect_fill(px, w, h, 21, 7, 23, 13, yellow[0])
    put(px, w, h, 21, 7, yellow[4])
    put(px, w, h, 22, 8, yellow[4])
    put(px, w, h, 22, 9, yellow[3])
    put(px, w, h, 22, 10, yellow[3])
    put(px, w, h, 22, 11, yellow[2])
    put(px, w, h, 22, 12, yellow[3])
    put(px, w, h, 23, 12, yellow[4])

    # Subtle cast shadow from the upright ship's wheel onto the right wall of the blue tub
    for sy in range(11, 20):
        for sx in range(18, 22):
            cur = px[sx, sy]
            if cur in (blue[1], blue[2], blue[3]):
                put(px, w, h, sx, sy, blue[0] if cur == blue[1] else blue[1])

    # 5. Small upright wooden ship's wheel serving as the side crank (centered at cx=24, cy=13)
    wheel_rows = [
        "......O......",  # dy = -7 (y = 6)
        ".....OLO.....",  # dy = -6
        "..OLOLMMOMO..",  # dy = -5
        "..OMLOMOMDO..",  # dy = -4
        "..OLM.M.DDO..",  # dy = -3
        ".OLO.MMM.ODO.",  # dy = -2
        ".OL..bBb..DO.",  # dy = -1
        "OLMMMBBbDDDDO",  # dy =  0 (y = 13)
        ".OM..bbO..SO.",  # dy = +1
        ".OMO.DDS.OSO.",  # dy = +2
        "..OMD.D.SSO..",  # dy = +3
        "..ODDOD.SSO..",  # dy = +4  (keep clean inner outline)
        "..ODODSSOSO..",  # dy = +5
        ".....OSO.....",  # dy = +6
        "......O......",  # dy = +7 (y = 20)
    ]
    # Fix exact symmetry on dy = +4 inner rim pixel (+1, +4) -> 'O'
    wheel_rows[11] = "..ODDODOSSO.."

    cx, cy = 24, 13
    sym_map = {
        "O": cha[0],
        "L": cha[6],
        "M": cha[5],
        "D": cha[3],
        "S": cha[2],
        "B": yellow[5],
        "b": yellow[3],
    }
    for r_idx, row in enumerate(wheel_rows):
        y = cy - 7 + r_idx
        for c_idx, ch in enumerate(row):
            if ch == ".":
                continue
            x = cx - 6 + c_idx
            col = sym_map[ch]
            # Extra top-left specular gleam on top & west pegs and hub center
            if (r_idx == 1 and c_idx == 6) or (r_idx == 7 and c_idx == 1):
                col = cha[7]
            elif r_idx == 7 and c_idx == 6:
                col = yellow[5]
            elif r_idx == 6 and c_idx == 6:
                col = yellow[4]
            put(px, w, h, x, y, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    random.seed(16)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sea-chest-bunk", (48, 32), draw_sea_chest_bunk()),
        ("fa-pirate-coat-screen", (48, 48), draw_pirate_coat_screen()),
        ("fa-ships-wheel-churn", (32, 32), draw_ships_wheel_churn()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()