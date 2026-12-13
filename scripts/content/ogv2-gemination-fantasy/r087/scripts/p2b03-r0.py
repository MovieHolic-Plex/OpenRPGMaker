import math
import os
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


VALID_RGBS = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def draw_square_purple_bottle(img: Image.Image, x0: int) -> None:
    # 10px wide square bottle: x0 .. x0+9
    # Squat cork at y=2..5 (6px wide: x0+2..x0+7)
    c_out = C("cedar", 0)
    hspan(img, x0 + 3, x0 + 6, 2, c_out)
    put(img, x0 + 2, 3, c_out)
    put(img, x0 + 3, 3, C("cedar", 6))
    put(img, x0 + 4, 3, C("cedar", 6))
    put(img, x0 + 5, 3, C("cedar", 5))
    put(img, x0 + 6, 3, C("cedar", 4))
    put(img, x0 + 7, 3, c_out)

    put(img, x0 + 2, 4, c_out)
    put(img, x0 + 3, 4, C("cedar", 5))
    put(img, x0 + 4, 4, C("cedar", 4))
    put(img, x0 + 5, 4, C("cedar", 3))
    put(img, x0 + 6, 4, C("cedar", 2))
    put(img, x0 + 7, 4, c_out)

    put(img, x0 + 2, 5, c_out)
    put(img, x0 + 3, 5, C("cedar", 4))
    put(img, x0 + 4, 5, C("cedar", 2))
    put(img, x0 + 5, 5, C("cedar", 3))
    put(img, x0 + 6, 5, C("cedar", 1))
    put(img, x0 + 7, 5, c_out)

    # Glass mouth rim & short neck collar (y=6..7)
    g_out = C("ink", 0)
    put(img, x0 + 1, 6, g_out)
    put(img, x0 + 2, 6, C("white", 4))
    put(img, x0 + 3, 6, C("white", 2))
    put(img, x0 + 4, 6, C("white", 1))
    put(img, x0 + 5, 6, C("concrete", 2))
    put(img, x0 + 6, 6, C("concrete", 1))
    put(img, x0 + 7, 6, C("ink", 2))
    put(img, x0 + 8, 6, g_out)

    put(img, x0 + 2, 7, g_out)
    put(img, x0 + 3, 7, C("white", 2))
    put(img, x0 + 4, 7, C("pink", 2))
    put(img, x0 + 5, 7, C("rooftile", 1))
    put(img, x0 + 6, 7, C("ink", 1))
    put(img, x0 + 7, 7, g_out)

    # Square 3/4 top shoulder plane (y=8..11)
    put(img, x0 + 1, 8, g_out)
    put(img, x0 + 2, 8, g_out)
    hspan(img, x0 + 3, x0 + 6, 8, C("ink", 1))
    put(img, x0 + 7, 8, g_out)
    put(img, x0 + 8, 8, g_out)

    shoulder_rows = [
        # y=9
        [g_out, C("white", 4), C("white", 2), C("pink", 3), C("pink", 2), C("pink", 2), C("concrete", 1), C("ink", 2), C("ink", 1), g_out],
        # y=10
        [g_out, C("pink", 3), C("pink", 2), C("pink", 2), C("navy", 4), C("pink", 1), C("rooftile", 1), C("concrete", 0), C("ink", 1), g_out],
        # y=11: crisp horizontal front bevel of square shoulder
        [g_out, C("white", 5), C("white", 3), C("pink", 4), C("pink", 3), C("pink", 2), C("concrete", 2), C("concrete", 1), C("ink", 2), g_out],
    ]
    for dy, row in enumerate(shoulder_rows):
        for dx, col in enumerate(row):
            put(img, x0 + dx, 9 + dy, col)

    # Square vertical purple bottle body (y=12..26)
    # Front flat face x0+1..x0+6, square corner ridge x0+6, shaded right plane x0+7..x0+8
    for y in range(12, 27):
        put(img, x0, y, g_out)
        # Left glass corner highlight
        if y <= 14:
            put(img, x0 + 1, y, C("white", 3))
        elif y <= 20:
            put(img, x0 + 1, y, C("pink", 3))
        else:
            put(img, x0 + 1, y, C("white", 1))

        # Front purple berry juice body
        put(img, x0 + 2, y, C("pink", 2) if y < 23 else C("pink", 1))
        if y in (13, 14, 19, 20):
            put(img, x0 + 3, y, C("white", 1))
        else:
            put(img, x0 + 3, y, C("pink", 2) if y < 18 else C("pink", 1))

        put(img, x0 + 4, y, C("pink", 1) if y < 21 else C("rooftile", 1))
        put(img, x0 + 5, y, C("rooftile", 1) if y < 23 else C("ink", 2))
        # Front-right square vertical bevel edge
        put(img, x0 + 6, y, C("concrete", 1) if y < 20 else C("concrete", 0))
        # Shaded right square side plane
        put(img, x0 + 7, y, C("ink", 2))
        put(img, x0 + 8, y, C("ink", 1))
        put(img, x0 + 9, y, g_out)


def make_berry_jugs() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque contact shadow
    hspan(img, 4, 27, 29, C("pavement", 0))
    hspan(img, 6, 25, 30, C("pavement", 0))
    hspan(img, 8, 23, 29, C("asphalt", 0))

    # Willow carrier back rim & dark interior cavity (behind bottles)
    w_out = C("straw", 0)
    draw.rectangle([3, 13, 28, 26], fill=C("wood", 0), outline=w_out)
    hspan(img, 4, 27, 13, w_out)
    hspan(img, 4, 27, 14, C("straw", 2))
    hspan(img, 4, 27, 15, C("wood", 1))

    # Two square purple juice bottles (left x=5..14, right x=17..26)
    draw_square_purple_bottle(img, 5)
    draw_square_purple_bottle(img, 17)

    # Central willow divider top peeking at y=14..15 between the two bottles, dark recess below
    for y in (14, 15):
        put(img, 15, y, C("straw", 3) if y == 14 else C("straw", 2))
        put(img, 16, y, C("straw", 2) if y == 14 else C("straw", 1))
    for y in range(18, 27):
        put(img, 15, y, C("wood", 1) if y % 2 == 0 else C("straw", 0))
        put(img, 16, y, C("wood", 0))

    # Carrier 3/4 side rim walls wrapping back on left (x=3..4) and right (x=27..28)
    for y in range(13, 17):
        put(img, 3, y, w_out)
        put(img, 4, y, C("straw", 4) if y < 15 else C("straw", 3))
        put(img, 27, y, C("straw", 2) if y < 15 else C("straw", 1))
        put(img, 28, y, w_out)

    # Braided top front rim of low willow carrier (y=16..17, x=3..28)
    put(img, 3, 16, w_out)
    put(img, 28, 16, w_out)
    put(img, 3, 17, w_out)
    put(img, 28, 17, w_out)
    for x in range(4, 28):
        if x < 16:
            c_top = C("straw", 5) if (x // 2) % 2 == 0 else C("straw", 4)
            c_bot = C("straw", 3) if ((x + 1) // 2) % 2 == 0 else C("straw", 1)
        else:
            c_top = C("straw", 4) if (x // 2) % 2 == 0 else C("straw", 3)
            c_bot = C("straw", 2) if ((x + 1) // 2) % 2 == 0 else C("straw", 1)
        put(img, x, 16, c_top)
        put(img, x, 17, c_bot)

    # Small braided side ear handles (x=1..2 and x=29..30, y=17..21)
    put(img, 2, 17, w_out)
    put(img, 29, 17, w_out)
    for y in range(18, 21):
        put(img, 1, y, w_out)
        put(img, 2, y, C("straw", 4) if y == 18 else C("straw", 3))
        put(img, 29, y, C("straw", 2) if y == 18 else C("straw", 1))
        put(img, 30, y, w_out)
    put(img, 2, 21, w_out)
    put(img, 29, 21, w_out)

    # Front willow weave (y=18..26) with a broad diamond opening centered at (15.5, 22)
    for y in range(18, 27):
        dy = abs(y - 22)  # 0..4
        hw = 9 - 2 * dy   # 9, 7, 5, 3, 1 -> 18px wide broad diamond at y=22
        open_l = 16 - hw
        open_r = 15 + hw

        # Left woven willow panel (x = 3 .. open_l - 1)
        for x in range(3, open_l):
            if x == 3 or x == open_l - 1:
                put(img, x, y, w_out)
            elif x == open_l - 2:
                # Braided diamond inner trim
                put(img, x, y, C("straw", 5) if y > 22 else C("straw", 4))
            else:
                weave = (x + y) % 3
                if weave == 0:
                    put(img, x, y, C("straw", 4))
                elif weave == 1:
                    put(img, x, y, C("straw", 3))
                else:
                    put(img, x, y, C("straw", 2))

        # Right woven willow panel (x = open_r + 1 .. 28)
        for x in range(open_r + 1, 29):
            if x == 28 or x == open_r + 1:
                put(img, x, y, w_out)
            elif x == open_r + 2:
                # Upward-facing lower-right diamond trim catches top-left light
                put(img, x, y, C("straw", 4) if y > 22 else C("straw", 2))
            else:
                weave = (x - y) % 3
                if weave == 0:
                    put(img, x, y, C("straw", 3))
                elif weave == 1:
                    put(img, x, y, C("straw", 2))
                else:
                    put(img, x, y, C("straw", 1))

        # Subtle cast shadow from upper diamond rim onto bottles inside
        if y <= 22:
            for sx in (open_l, min(open_r, open_l + 1)):
                if sx not in (14, 15, 16, 17):
                    put(img, sx, y, C("ink", 1))
            for sx in (max(open_l, open_r - 1), open_r):
                if sx not in (14, 15, 16, 17):
                    put(img, sx, y, C("ink", 1))

    # Braided willow base rim (y=27..28)
    put(img, 3, 27, w_out)
    put(img, 28, 27, w_out)
    for x in range(4, 28):
        if x < 16:
            put(img, x, 27, C("straw", 3) if x % 2 == 0 else C("straw", 2))
        else:
            put(img, x, 27, C("straw", 2) if x % 2 == 0 else C("straw", 1))
    hspan(img, 4, 27, 28, w_out)

    return img


def paint_grid(
    img: Image.Image,
    x0: int,
    y0: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, x0 + dx, y0 + dy, cmap[ch])


def make_peach_slipper_bin() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Soft opaque contact shadow
    hspan(img, 5, 26, 28, C("pavement", 0))
    hspan(img, 7, 24, 29, C("pavement", 0))
    hspan(img, 9, 22, 28, C("asphalt", 0))

    w_out = C("straw", 0)

    # Shallow basket back rim & dark woven interior cavity (ellipse x=1..30, y=11..20)
    for y in range(11, 22):
        for x in range(1, 31):
            nx = (x - 15.5) / 14.8
            ny = (y - 16.0) / 5.2
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.74:
                    put(img, x, y, w_out if d >= 0.88 else C("straw", 2))
                else:
                    # Shaded woven interior where heels rest
                    if (x + y) % 3 == 0:
                        put(img, x, y, C("cha", 2))
                    elif y < 15:
                        put(img, x, y, C("wood", 1))
                    else:
                        put(img, x, y, C("wood", 2))

    # Peach silk slipper palette map
    smap = {
        "O": C("aka", 1),     # dark plum-brown silk outline
        "D": C("aka", 3),     # deep rosy-peach shadow & toe curl crease
        "M": C("aka", 5),     # mid-dark peach silk
        "P": C("red", 5),     # vibrant ripe peach silk (#ee9a6a)
        "L": C("aka", 6),     # warm golden-peach lit silk
        "B": C("aka", 7),     # bright pale peach silk sheen
        "W": C("kinari", 5),  # silk specular highlight & collar piping
        "0": C("aka", 0),     # deep toe-throat cavity shadow
        "1": C("aka", 2),     # shaded inner foot wall
        "2": C("cream", 2),   # shaded silk insole
        "3": C("cream", 4),   # lit padded heel insole
    }

    # Left slipper (9x15 at x=3..11, y=5..19): upturned toe curls slightly up-left
    left_slipper = [
        "..OOO....",
        ".OWBLO...",
        ".OBPMO...",
        ".OLDMDO..",
        "OLBWBPMO.",
        "OBWBPPPMO",
        "OBPPPMMDO",
        "OLPPMMDDO",
        "OPBWWBMDO",
        "OPW001BDO",
        "OLW012BDO",
        "OLB123MDO",
        "OMB132MDO",
        ".OMP2MDO.",
        "..OD3DO..",
    ]

    # Right slipper (9x15 at x=20..28, y=5..19): upturned toe curls slightly up-right
    right_slipper = [
        "....OOO..",
        "...OWBLO.",
        "...OBPMO.",
        "..OLDMDO.",
        ".OLBWBPDO",
        "OLBWPPMDO",
        "OBPPPMMDO",
        "OLPPMMDDO",
        "OPBWWBMDO",
        "OPW001BDO",
        "OLW012BDO",
        "OLB123MDO",
        "OMB132MDO",
        ".OMP2MDO.",
        "..OD2DO..",
    ]

    # Center slipper (10x17 at x=11..20, y=3..19): plump hero slipper, upturned toe curling up-forward
    center_slipper = [
        "...OOOO...",
        "..OWWBLO..",
        "..OBBPMO..",
        ".OLDDMMDO.",
        "OLBWWBPMDO",
        "OBWWBPPPMO",
        "OBPPPPPMDO",
        "OLPPPMMMDO",
        "OPBWWWWBDO",
        "OPW0001BDO",
        "OLW0012BDO",
        "OLB1123MDO",
        "OLB1233MDO",
        "OMB1332MDO",
        ".OMP22MDO.",
        ".OMPPPMDO.",
        "..ODDDDO..",
    ]

    paint_grid(img, 3, 5, left_slipper, smap)
    paint_grid(img, 20, 5, right_slipper, smap)
    paint_grid(img, 11, 3, center_slipper, smap)

    # Shallow basket front woven body & chunky front braided rim (overlaps tucked slipper heels)
    rim_y_by_x = {}
    for x in range(1, 31):
        nx = (x - 15.5) / 14.8
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        rim_top = int(round(14.5 + 3.6 * arc))  # y=15 at ends -> y=18 across center front
        rim_y_by_x[x] = rim_top

    # Shallow woven basket front wall below braided rim (tapers to y=27)
    for y in range(17, 28):
        t = max(0.0, (y - 17) / 10.0)
        x_left = int(round(1 + 4.2 * (t ** 1.3)))
        x_right = 31 - x_left
        for x in range(x_left, x_right + 1):
            rtop = rim_y_by_x.get(x, 15)
            if y <= rtop + 2:
                continue
            if x == x_left or x == x_right or y == 27:
                put(img, x, y, w_out)
            elif y == rtop + 3:
                # Cast shadow directly beneath overhanging braided rim
                put(img, x, y, C("straw", 1) if x < 20 else w_out)
            else:
                # Staggered shallow wicker weave
                brick = ((x + (y % 2) * 2) // 3 + y) % 2
                if x < 11:
                    put(img, x, y, C("straw", 4) if brick == 0 else C("straw", 3))
                elif x < 21:
                    put(img, x, y, C("straw", 3) if brick == 0 else C("straw", 2))
                else:
                    put(img, x, y, C("straw", 2) if brick == 0 else C("straw", 1))

    # Chunky 3px front braided rim sweeping across front
    for x in range(1, 31):
        rtop = rim_y_by_x[x]
        if x in (1, 30):
            for ry in range(rtop - 1, rtop + 3):
                put(img, x, ry, w_out)
            continue

        # Dark top outline of front braided rim cleanly separates rim from peach slippers
        put(img, x, rtop, w_out)

        # Two braided chevron rows (rtop+1, rtop+2)
        phase = (x // 2) % 2
        if x < 12:
            c1 = C("straw", 5) if phase == 0 else C("straw", 4)
            c2 = C("straw", 4) if phase == 1 else C("straw", 2)
        elif x < 22:
            c1 = C("straw", 5) if phase == 0 else C("straw", 3)
            c2 = C("straw", 3) if phase == 1 else C("straw", 1)
        else:
            c1 = C("straw", 3) if phase == 0 else C("straw", 2)
            c2 = C("straw", 2) if phase == 1 else C("straw", 1)

        put(img, x, rtop + 1, c1)
        put(img, x, rtop + 2, c2)
        if x in (2, 29):
            put(img, x, rtop + 3, w_out)

    return img


def make_sun_dried_tomatoes() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Soft opaque contact shadow under low round cane tray
    hspan(img, 6, 25, 15, C("pavement", 0))
    hspan(img, 9, 22, 15, C("asphalt", 0))
    hspan(img, 3, 28, 14, C("pavement", 0))

    w_out = C("straw", 0)

    # Low round cane tray (3/4 ellipse top plane x=1..30, y=1..12 + 2px front cane lip y=12..14)
    for y in range(1, 15):
        for x in range(1, 31):
            nx = (x - 15.5) / 14.6
            # Lower front lip thickness shifts ellipse down by 1.8px
            ny_top = (y - 6.7) / 5.7
            ny_bot = (y - 8.3) / 5.9
            d_top = nx * nx + ny_top * ny_top
            d_bot = nx * nx + ny_bot * ny_bot

            if d_top <= 1.0:
                if d_top >= 0.84:
                    put(img, x, y, w_out)
                elif d_top >= 0.62:
                    # Bound cane rim with periodic dark lashing wraps
                    wrap = (x + y) % 4 == 0
                    if x + y < 20:
                        put(img, x, y, C("straw", 3) if wrap else C("straw", 5))
                    elif x < 22:
                        put(img, x, y, C("straw", 2) if wrap else C("straw", 4))
                    else:
                        put(img, x, y, C("straw", 1) if wrap else C("straw", 3))
                else:
                    # Woven cane interior floor
                    if (x + y) % 2 == 0:
                        put(img, x, y, C("straw", 2) if x < 18 else C("straw", 1))
                    else:
                        put(img, x, y, C("cedar", 3) if x < 16 else C("cedar", 2))
            elif y >= 8 and d_bot <= 1.0:
                # Low front vertical cane tray edge
                if d_bot >= 0.83:
                    put(img, x, y, w_out)
                else:
                    if x < 11:
                        put(img, x, y, C("straw", 3))
                    elif x < 21:
                        put(img, x, y, C("straw", 2))
                    else:
                        put(img, x, y, C("straw", 1))

    # Sun-dried tomato half palette map: puckered ruby edges + pale 5-point star core
    tmap = {
        "O": C("red", 0),     # dark crimson-plum tomato skin outline (#3a1030)
        "K": C("red", 1),     # dark seed pockets & deep radial pucker creases (#641a30)
        "R": C("red", 2),     # deep sun-dried tomato flesh (#8e2a30)
        "B": C("red", 3),     # rich red tomato flesh (#b84434)
        "L": C("red", 4),     # lit raised puckered rim fold (#d86a44)
        "H": C("red", 5),     # bright top-left puckered curl highlight (#ee9a6a)
        "P": C("cream", 4),   # pale star ray outer tip (#e4d6a8)
        "S": C("cream", 5),   # pale star ray (#f2e8c4)
        "C": C("cream", 6),   # bright pale star center (#faf3dc)
    }

    # 9x7 tomato half variants (5 puckered rim lobes around a 5-pointed pale star core)
    tomato_9x7_a = [
        "..KHKLO..",
        ".KHLRLBO.",
        "KHBKSKBRO",
        "KRPSCSPLO",
        "KLKSKSKBO",
        ".OLRLBKO.",
        "..OKOKO..",
    ]

    tomato_9x7_b = [
        "..KLKHO..",
        ".KLHRBLO.",
        "KLBKSKBRO",
        "KBPSCSPRO",
        "KHKSKSKBO",
        ".OBLRBLO.",
        "..OKOKO..",
    ]

    # 10x7 center tomato half (x=11..20, y=1..7)
    tomato_10x7 = [
        "..KHKLRO..",
        ".KHLRLBLO.",
        "KHBKSKBLRO",
        "KRPSCSPBRO",
        "KLKSKSKLBO",
        ".OLRLBKRO.",
        "..OKOKOO..",
    ]

    # Back 3 large tomato halves (left x=2..10 y=2..8, center x=11..20 y=1..7, right x=21..29 y=2..8)
    paint_grid(img, 2, 2, tomato_9x7_a, tmap)
    paint_grid(img, 11, 1, tomato_10x7, tmap)
    paint_grid(img, 21, 2, tomato_9x7_b, tmap)

    # Subtle contact shadow behind front 2 tomatoes
    hspan(img, 8, 14, 13, C("wood", 1))
    hspan(img, 17, 23, 13, C("wood", 1))

    # Front 2 large tomato halves (front-left x=7..15 y=6..12, front-right x=16..24 y=6..12)
    paint_grid(img, 7, 6, tomato_9x7_b, tmap)
    paint_grid(img, 16, 6, tomato_9x7_a, tmap)

    # Restore front cane tray rim edge kissing the lower base of front tomatoes at y=13..14
    for x in range(8, 24):
        wrap = x % 4 == 0
        if x < 16:
            put(img, x, 13, C("straw", 2) if wrap else C("straw", 3))
        else:
            put(img, x, 13, C("straw", 1) if wrap else C("straw", 2))
        put(img, x, 14, w_out)

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-rhubarb-free-berry-jugs", (32, 32), make_berry_jugs()),
        ("fa-market-peach-slipper-bin", (32, 32), make_peach_slipper_bin()),
        ("fa-market-sun-dried-tomatoes", (32, 16), make_sun_dried_tomatoes()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, sprite_id, size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()