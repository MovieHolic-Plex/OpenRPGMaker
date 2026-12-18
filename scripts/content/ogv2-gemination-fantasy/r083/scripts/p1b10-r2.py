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


def parse_hex(h: str) -> tuple[int, int, int, int]:
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [parse_hex(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vspan(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def draw_bell_pepper(img: Image.Image, x0: int, stem_tilt: int) -> None:
    YEL = PAL["yellow"]
    FOL = PAL["foliage"]

    hspan(img, x0 + 1, x0 + 3, 3, YEL[0])
    hspan(img, x0 + 6, x0 + 8, 3, YEL[0])

    vspan(img, x0, 4, 9, YEL[0])
    vspan(img, x0 + 9, 4, 9, YEL[0])

    px(img, x0 + 1, 4, YEL[5])
    px(img, x0 + 2, 4, YEL[5])
    px(img, x0 + 3, 4, YEL[4])
    px(img, x0 + 4, 4, FOL[2])
    px(img, x0 + 5, 4, FOL[3])
    px(img, x0 + 6, 4, FOL[1])
    px(img, x0 + 7, 4, YEL[4])
    px(img, x0 + 8, 4, YEL[3])

    px(img, x0 + 1, 5, YEL[5])
    px(img, x0 + 2, 5, YEL[5])
    px(img, x0 + 3, 5, YEL[3])
    px(img, x0 + 4, 5, YEL[5])
    px(img, x0 + 5, 5, YEL[4])
    px(img, x0 + 6, 5, YEL[2])
    px(img, x0 + 7, 5, YEL[4])
    px(img, x0 + 8, 5, YEL[3])

    for y in range(6, 10):
        px(img, x0 + 1, y, YEL[5] if y == 6 else (YEL[4] if y < 9 else YEL[3]))
        px(img, x0 + 2, y, YEL[4] if y < 9 else YEL[2])
        px(img, x0 + 3, y, YEL[2] if y < 8 else YEL[1])
        px(img, x0 + 4, y, YEL[5] if y == 6 else (YEL[4] if y < 9 else YEL[2]))
        px(img, x0 + 5, y, YEL[4] if y < 8 else (YEL[3] if y == 8 else YEL[2]))
        px(img, x0 + 6, y, YEL[1])
        px(img, x0 + 7, y, YEL[3] if y < 8 else (YEL[2] if y == 8 else YEL[1]))
        px(img, x0 + 8, y, YEL[2] if y < 8 else YEL[1])

    if stem_tilt < 0:
        px(img, x0 + 3, 3, FOL[0])
        px(img, x0 + 4, 3, FOL[3])
        px(img, x0 + 5, 3, FOL[4])
        px(img, x0 + 6, 3, FOL[0])

        px(img, x0 + 2, 2, FOL[0])
        px(img, x0 + 3, 2, FOL[4])
        px(img, x0 + 4, 2, FOL[3])
        px(img, x0 + 5, 2, FOL[4])
        px(img, x0 + 6, 2, FOL[0])

        px(img, x0 + 2, 1, FOL[0])
        px(img, x0 + 3, 1, FOL[5])
        px(img, x0 + 4, 1, FOL[5])
        px(img, x0 + 5, 1, FOL[3])
        px(img, x0 + 6, 1, FOL[0])

        hspan(img, x0 + 3, x0 + 5, 0, FOL[0])
    else:
        px(img, x0 + 3, 3, FOL[0])
        px(img, x0 + 4, 3, FOL[4])
        px(img, x0 + 5, 3, FOL[3])
        px(img, x0 + 6, 3, FOL[0])

        px(img, x0 + 3, 2, FOL[0])
        px(img, x0 + 4, 2, FOL[5])
        px(img, x0 + 5, 2, FOL[3])
        px(img, x0 + 6, 2, FOL[4])
        px(img, x0 + 7, 2, FOL[0])

        px(img, x0 + 3, 1, FOL[0])
        px(img, x0 + 4, 1, FOL[5])
        px(img, x0 + 5, 1, FOL[5])
        px(img, x0 + 6, 1, FOL[4])
        px(img, x0 + 7, 1, FOL[0])

        hspan(img, x0 + 4, x0 + 6, 0, FOL[0])


def make_bell_pepper_harvest_sled() -> Image.Image:
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    GRN = PAL["green"]
    WOD = PAL["wood"]
    PAV = PAL["pavement"]

    hspan(img, 3, 39, 15, PAV[0])
    px(img, 2, 15, PAV[1])
    hspan(img, 40, 41, 15, PAV[1])
    hspan(img, 40, 42, 14, PAV[1])
    hspan(img, 37, 39, 12, PAV[1])

    far_runner = [
        (35, 7, GRN[0]), (35, 8, GRN[2]), (35, 9, GRN[0]),
        (36, 7, GRN[0]), (36, 8, GRN[2]), (36, 9, GRN[0]),
        (37, 6, GRN[0]), (37, 7, GRN[3]), (37, 8, GRN[2]), (37, 9, GRN[0]),
        (38, 6, GRN[0]), (38, 7, GRN[3]), (38, 8, GRN[1]), (38, 9, GRN[0]),
        (39, 5, GRN[0]), (39, 6, GRN[3]), (39, 7, GRN[2]), (39, 8, GRN[0]),
        (40, 5, GRN[0]), (40, 6, GRN[4]), (40, 7, GRN[2]), (40, 8, GRN[0]),
        (41, 4, GRN[0]), (41, 5, GRN[4]), (41, 6, GRN[2]), (41, 7, GRN[0]),
        (42, 3, GRN[0]), (42, 4, GRN[4]), (42, 5, GRN[2]), (42, 6, GRN[0]),
        (43, 3, GRN[0]), (43, 4, GRN[3]), (43, 5, GRN[0]),
    ]
    for x, y, c in far_runner:
        px(img, x, y, c)

    draw.polygon([(3, 7), (35, 7), (38, 10), (1, 10)], fill=GRN[3])
    hspan(img, 3, 35, 7, GRN[0])
    for d in range(4):
        px(img, 35 + d, 7 + d, GRN[0])
    px(img, 3, 7, GRN[0])
    px(img, 2, 8, GRN[0])
    px(img, 2, 9, GRN[0])
    px(img, 1, 10, GRN[0])

    hspan(img, 3, 35, 8, GRN[3])
    hspan(img, 32, 35, 8, GRN[4])
    px(img, 33, 8, WOD[4])
    hspan(img, 2, 4, 9, GRN[4])
    hspan(img, 5, 32, 9, WOD[1])
    hspan(img, 33, 36, 9, GRN[4])
    px(img, 34, 9, GRN[2])
    px(img, 35, 9, WOD[4])

    draw_bell_pepper(img, 3, -1)
    draw_bell_pepper(img, 13, 1)
    draw_bell_pepper(img, 23, -1)

    px(img, 1, 10, GRN[0])
    for x in range(2, 38):
        if x in (10, 19, 28, 35):
            px(img, x, 10, GRN[1])
        elif x < 18:
            px(img, x, 10, GRN[5] if x % 9 in (2, 3) else GRN[4])
        else:
            px(img, x, 10, GRN[4] if x < 33 else GRN[3])
    px(img, 38, 10, GRN[0])

    px(img, 1, 11, GRN[0])
    for x in range(2, 38):
        if x in (10, 19, 28, 35):
            px(img, x, 11, GRN[1])
        elif x in (4, 14, 24, 34):
            px(img, x, 11, WOD[2])
        else:
            px(img, x, 11, GRN[3] if x < 21 else GRN[2])
    px(img, 38, 11, GRN[0])

    hspan(img, 2, 37, 12, GRN[0])
    for sx in (3, 13, 23, 34):
        px(img, sx, 12, WOD[4])
        px(img, sx + 1, 12, WOD[2])
        px(img, sx + 2, 12, GRN[0])

    px(img, 1, 12, GRN[0])
    px(img, 2, 12, GRN[3])
    px(img, 1, 13, GRN[0])
    for x in range(2, 39):
        px(img, x, 13, GRN[4] if x < 24 else GRN[3])
        px(img, x, 14, GRN[0])
    for sx in (4, 14, 24, 35):
        px(img, sx, 13, WOD[3])

    near_upturn = [
        (39, 12, GRN[0]), (39, 13, GRN[4]), (39, 14, GRN[0]),
        (40, 12, GRN[0]), (40, 13, GRN[4]), (40, 14, GRN[0]),
        (41, 11, GRN[0]), (41, 12, GRN[4]), (41, 13, GRN[2]), (41, 14, GRN[0]),
        (42, 11, GRN[0]), (42, 12, GRN[4]), (42, 13, GRN[2]), (42, 14, GRN[0]),
        (43, 10, GRN[0]), (43, 11, GRN[5]), (43, 12, GRN[3]), (43, 13, GRN[0]),
        (44, 9, GRN[0]), (44, 10, GRN[5]), (44, 11, GRN[3]), (44, 12, GRN[0]),
        (45, 7, GRN[0]), (45, 8, GRN[5]), (45, 9, GRN[3]), (45, 10, GRN[0]),
        (46, 7, GRN[0]), (46, 8, GRN[4]), (46, 9, GRN[0]),
    ]
    for x, y, c in near_upturn:
        px(img, x, y, c)

    return img


def stamp_grid(
    img: Image.Image,
    x0: int,
    y0: int,
    rows: list[str],
    lut: dict[str, tuple[int, int, int, int]],
    flip_x: bool = False,
) -> None:
    for dy in range(len(rows)):
        row = rows[dy]
        chars = row[::-1] if flip_x else row
        for dx in range(len(chars)):
            ch = chars[dx]
            if ch != "." and ch in lut:
                px(img, x0 + dx, y0 + dy, lut[ch])


def draw_grape_bunch(img: Image.Image, x0: int, y0: int, shaded_side: bool = False) -> None:
    PNK = PAL["pink"]
    ROF = PAL["rooftile"]
    INK = PAL["ink"]
    FOL = PAL["foliage"]

    px(img, x0 + 3, y0, FOL[3])
    px(img, x0 + 4, y0, FOL[1])

    bunch_rows = [
        ".000000.",
        "03203210",
        "021221r0",
        "00320210",
        "032132r0",
        "021r21i0",
        ".0321r0.",
        ".021210.",
        "..0210..",
        "...00...",
    ]
    lut = {
        "0": PNK[0],
        "i": INK[1],
        "r": ROF[1],
        "1": PNK[1],
        "2": PNK[2],
        "3": PNK[2] if shaded_side else PNK[3],
    }
    stamp_grid(img, x0, y0 + 1, bunch_rows, lut, flip_x=False)
    if not shaded_side:
        px(img, x0 + 1, y0 + 2, PNK[3])
        px(img, x0 + 4, y0 + 2, PNK[3])
    else:
        px(img, x0 + 1, y0 + 2, PNK[3])


def make_trellis_free_grape_stump() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    WOD = PAL["wood"]
    FOL = PAL["foliage"]
    PAV = PAL["pavement"]

    hspan(img, 7, 24, 27, PAV[1])
    hspan(img, 5, 26, 28, PAV[1])
    hspan(img, 7, 24, 28, PAV[0])
    hspan(img, 6, 25, 29, PAV[1])
    hspan(img, 8, 23, 29, PAV[0])
    hspan(img, 10, 21, 30, PAV[1])

    trunk_rows = [
        "...00000........00000...",
        "..05544300....00443320..",
        ".0543345430000443322110.",
        ".0321124554443432111100.",
        "..00000245432342100000..",
        ".......0454233210.......",
        ".......0453233210.......",
        ".......0543223210.......",
        ".......0542133210.......",
        ".......0442343110.......",
        "......045423321120......",
        "......045322321210......",
        ".....04543213212110.....",
        "...004543212431122100...",
        "..05443210244210132210..",
        ".0432100.045310..002110.",
        ".00000...03210.....0000.",
        "..........000...........",
    ]
    wood_lut = {
        "0": WOD[0],
        "1": WOD[1],
        "2": WOD[2],
        "3": WOD[3],
        "4": WOD[4],
        "5": WOD[5],
    }
    stamp_grid(img, 4, 12, trunk_rows, wood_lut)

    px(img, 17, 26, WOD[3])
    px(img, 18, 26, WOD[2])
    px(img, 17, 27, WOD[0])
    px(img, 18, 27, WOD[3])
    px(img, 19, 27, WOD[1])
    px(img, 20, 27, WOD[0])
    hspan(img, 18, 19, 28, WOD[0])

    draw_grape_bunch(img, 4, 14, shaded_side=False)
    draw_grape_bunch(img, 20, 14, shaded_side=True)

    leaf_upright = [
        "...00..00...",
        "..04400330..",
        "004543432200",
        "045654543210",
        ".0045643200.",
        ".0454633210.",
        "..00343200..",
        "....0210....",
    ]
    leaf_angled = [
        "..00..00..",
        ".05500430.",
        "0565454320",
        "0554643200",
        ".005463210",
        ".04534320.",
        "..003200..",
        "....00....",
    ]

    dark_leaf_lut = {
        "0": FOL[0],
        "1": FOL[1],
        "2": FOL[1],
        "3": FOL[2],
        "4": FOL[3],
        "5": FOL[4],
        "6": FOL[5],
    }
    mid_leaf_lut = {
        "0": FOL[0],
        "1": FOL[1],
        "2": FOL[2],
        "3": FOL[3],
        "4": FOL[4],
        "5": FOL[5],
        "6": FOL[6],
    }
    bright_leaf_lut = {
        "0": FOL[0],
        "1": FOL[2],
        "2": FOL[2],
        "3": FOL[4],
        "4": FOL[5],
        "5": FOL[5],
        "6": FOL[6],
    }

    stamp_grid(img, 3, 2, leaf_angled, dark_leaf_lut, flip_x=False)
    stamp_grid(img, 19, 2, leaf_angled, dark_leaf_lut, flip_x=True)
    stamp_grid(img, 10, 1, leaf_upright, mid_leaf_lut, flip_x=False)

    stamp_grid(img, 1, 5, leaf_angled, bright_leaf_lut, flip_x=False)
    stamp_grid(img, 21, 5, leaf_angled, mid_leaf_lut, flip_x=True)

    stamp_grid(img, 6, 4, leaf_upright, bright_leaf_lut, flip_x=False)
    stamp_grid(img, 14, 4, leaf_upright, mid_leaf_lut, flip_x=True)
    stamp_grid(img, 10, 3, leaf_angled, bright_leaf_lut, flip_x=False)

    return img


def make_pea_shell_birdbath() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    GRN = PAL["green"]
    BLU = PAL["blue"]
    CWH = PAL["coolwhite"]
    PAV = PAL["pavement"]

    hspan(img, 6, 25, 27, PAV[1])
    hspan(img, 7, 24, 27, PAV[0])
    hspan(img, 5, 26, 28, PAV[1])
    hspan(img, 7, 13, 28, PAV[0])
    hspan(img, 18, 24, 28, PAV[0])
    hspan(img, 7, 12, 29, PAV[1])
    hspan(img, 19, 24, 29, PAV[1])

    vspan(img, 7, 24, 27, GRN[0])
    vspan(img, 12, 24, 27, GRN[0])
    hspan(img, 8, 11, 28, GRN[0])
    for y in range(25, 28):
        px(img, 8, y, GRN[5] if y == 25 else GRN[4])
        px(img, 9, y, GRN[4] if y == 25 else GRN[3])
        px(img, 10, y, GRN[2])
        px(img, 11, y, GRN[1])

    vspan(img, 19, 24, 27, GRN[0])
    vspan(img, 24, 24, 27, GRN[0])
    hspan(img, 20, 23, 28, GRN[0])
    for y in range(25, 28):
        px(img, 20, y, GRN[4] if y == 25 else GRN[3])
        px(img, 21, y, GRN[3] if y == 25 else GRN[2])
        px(img, 22, y, GRN[2] if y == 25 else GRN[1])
        px(img, 23, y, GRN[1])

    y_lip = {
        5: 13, 6: 12, 7: 12, 8: 13,
        9: 14, 10: 14,
        11: 13, 12: 12, 13: 12, 14: 13,
        15: 14, 16: 14,
        17: 13, 18: 12, 19: 12, 20: 13,
        21: 14, 22: 14,
        23: 13, 24: 12, 25: 12, 26: 13,
    }
    y_bot = {
        5: 20, 6: 22, 7: 23, 8: 23,
        9: 24, 10: 24, 11: 24, 12: 24, 13: 24, 14: 24, 15: 24, 16: 24,
        17: 24, 18: 24, 19: 24, 20: 24, 21: 24, 22: 24,
        23: 23, 24: 23, 25: 22, 26: 20,
    }

    for x in range(5, 27):
        yl = y_lip[x]
        yb = y_bot[x]

        y_back = 6 if x in (5, 26) else 7
        px(img, x, y_back, GRN[0])
        px(img, x, y_back + 1, GRN[5] if x < 18 else GRN[4])

        for yw in range(y_back + 2, 10):
            inner_c = GRN[2] if x < 11 else (GRN[3] if x < 20 else GRN[4])
            px(img, x, yw, inner_c)

        for y in range(10, yl):
            if y == 10:
                wc = BLU[2] if x < 10 else (BLU[3] if x < 20 else BLU[4])
            elif y == 11:
                wc = BLU[3] if x < 8 else (BLU[4] if x < 21 else BLU[5])
            else:
                wc = BLU[4] if x < 12 else BLU[5]
            px(img, x, y, wc)

        px(img, x, yl, GRN[1] if x < 21 else GRN[0])
        px(img, x, yl + 1, GRN[5] if x < 21 else GRN[4])

        is_crest = x in (6, 7, 12, 13, 18, 19, 24, 25)
        is_dip = x in (9, 10, 15, 16, 21, 22)
        if is_crest:
            px(img, x, yl + 2, GRN[4] if x < 20 else GRN[3])
        elif is_dip:
            px(img, x, yl + 2, GRN[2] if x < 20 else GRN[1])
        else:
            px(img, x, yl + 2, GRN[3] if x < 20 else GRN[2])

        px(img, x, yl + 3, GRN[2] if x < 17 else GRN[1])

        for y in range(yl + 4, yb):
            if y == yb - 1:
                bc = GRN[1]
            elif y == yb - 2:
                bc = GRN[2] if x < 20 else GRN[1]
            else:
                if is_dip:
                    bc = GRN[2] if x < 17 else GRN[1]
                elif is_crest:
                    if x < 14 and y == yl + 4:
                        bc = GRN[5]
                    elif x < 20:
                        bc = GRN[4] if y <= yl + 5 else GRN[3]
                    else:
                        bc = GRN[3] if y <= yl + 5 else GRN[2]
                else:
                    bc = GRN[3] if x < 18 else GRN[2]
            px(img, x, y, bc)

        if x in (8, 9, 10, 11, 20, 21, 22, 23):
            px(img, x, yb, GRN[1])
        else:
            px(img, x, yb, GRN[0])

    hspan(img, 7, 9, 8, CWH[5])
    px(img, 6, 13, CWH[5])
    px(img, 12, 13, CWH[5])
    px(img, 18, 13, CWH[5])
    px(img, 7, 17, CWH[4])
    px(img, 13, 17, CWH[4])

    hspan(img, 18, 20, 10, BLU[5])
    hspan(img, 16, 19, 11, CWH[4])
    hspan(img, 9, 11, 11, CWH[4])
    px(img, 22, 12, CWH[4])

    left_tip = [
        (1, 5, GRN[0]), (1, 6, GRN[0]), (1, 7, GRN[0]), (1, 8, GRN[0]),
        (2, 5, GRN[0]), (2, 6, GRN[5]), (2, 7, CWH[5]), (2, 8, GRN[4]), (2, 9, GRN[3]), (2, 10, GRN[2]), (2, 11, GRN[0]),
        (3, 6, GRN[0]), (3, 7, GRN[5]), (3, 8, GRN[5]), (3, 9, GRN[4]), (3, 10, GRN[4]), (3, 11, GRN[3]), (3, 12, GRN[3]), (3, 13, GRN[2]), (3, 14, GRN[0]),
        (4, 6, GRN[0]), (4, 7, GRN[5]), (4, 8, GRN[4]), (4, 9, GRN[2]), (4, 10, GRN[2]), (4, 11, GRN[1]),
        (4, 12, GRN[5]), (4, 13, GRN[4]), (4, 14, GRN[4]), (4, 15, GRN[3]), (4, 16, GRN[2]), (4, 17, GRN[1]), (4, 18, GRN[0]),
    ]
    for x, y, c in left_tip:
        px(img, x, y, c)

    right_tip = [
        (27, 6, GRN[0]), (27, 7, GRN[4]), (27, 8, GRN[4]), (27, 9, GRN[3]), (27, 10, GRN[3]), (27, 11, GRN[1]),
        (27, 12, GRN[4]), (27, 13, GRN[3]), (27, 14, GRN[2]), (27, 15, GRN[2]), (27, 16, GRN[1]), (27, 17, GRN[1]), (27, 18, GRN[0]),
        (28, 6, GRN[0]), (28, 7, GRN[4]), (28, 8, GRN[3]), (28, 9, GRN[3]), (28, 10, GRN[2]), (28, 11, GRN[2]), (28, 12, GRN[1]), (28, 13, GRN[1]), (28, 14, GRN[0]),
        (29, 5, GRN[0]), (29, 6, GRN[4]), (29, 7, GRN[3]), (29, 8, GRN[2]), (29, 9, GRN[2]), (29, 10, GRN[1]), (29, 11, GRN[0]),
        (30, 5, GRN[0]), (30, 6, GRN[0]), (30, 7, GRN[0]), (30, 8, GRN[0]),
    ]
    for x, y, c in right_tip:
        px(img, x, y, c)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(sprite_name + ": RGBA required")
    if img.size != expected_size:
        raise ValueError(sprite_name + ": exact size required")

    w, h = expected_size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(sprite_name + ": binary alpha required")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(sprite_name + ": palette RGB required")
    if opaque_count == 0:
        raise ValueError(sprite_name + ": non-empty sprite required")


def main() -> None:
    random.seed(16034)
    if len(sys.argv) < 2:
        raise ValueError("Output folder argument required")

    out_folder = pathlib.Path(sys.argv[1])
    out_folder.mkdir(parents=True, exist_ok=True)

    sprites = [
        ("fa-bell-pepper-harvest-sled", (48, 16), make_bell_pepper_harvest_sled()),
        ("fa-trellis-free-grape-stump", (32, 32), make_trellis_free_grape_stump()),
        ("fa-pea-shell-birdbath", (32, 32), make_pea_shell_birdbath()),
    ]

    for sprite_name, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_name)
        img.save(out_folder / (sprite_name + ".png"))


if __name__ == "__main__":
    main()