import os
import sys
from PIL import Image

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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for shades in C.values() for (r, g, b, _) in shades}


def put(px, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < 32 and 0 <= y < 16:
        px[x, y] = color


def hline(px, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, x, y, color)


def draw_row_seq(px, x0: int, y: int, colors: list[tuple[int, int, int, int]]) -> None:
    for i, col in enumerate(colors):
        put(px, x0 + i, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def build_sugarcane_bundle() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    fol = C["foliage"]
    mos = C["moss"]
    grn = C["green"]
    yel = C["yellow"]
    strw = C["straw"]
    crm = C["cream"]
    wd = C["wood"]
    ced = C["cedar"]
    ink = C["ink"]
    asp = C["asphalt"]

    # Ground contact shadow (opaque dark ramp pixels)
    hline(px, 3, 21, 14, ink[0])
    hline(px, 22, 27, 14, asp[0])
    put(px, 2, 13, asp[0])

    # Bundle top and bottom outlines
    hline(px, 3, 22, 2, fol[0])
    hline(px, 3, 22, 13, fol[0])

    # Stalk 1 (top-back stalk on 3/4 top plane, y = 3..4)
    put(px, 2, 3, fol[0])
    put(px, 2, 4, fol[0])
    put(px, 3, 3, crm[6])
    put(px, 3, 4, crm[4])
    put(px, 4, 3, strw[4])
    put(px, 4, 4, mos[4])
    for x in range(5, 22):
        put(px, x, 3, fol[6] if x % 2 == 0 else mos[5])
        put(px, x, 4, fol[5] if x % 3 != 0 else mos[4])
    for nx in (6, 12, 15, 20):
        put(px, nx, 3, crm[5])
        put(px, nx, 4, strw[2])
        put(px, nx + 1, 3, fol[5])
        put(px, nx + 1, 4, fol[3])

    # Groove between Stalk 1 and Stalk 2 (y = 5)
    put(px, 2, 5, fol[0])
    put(px, 3, 5, mos[1])
    put(px, 4, 5, crm[3])  # Tucked inner stalk cut face
    for x in range(5, 22):
        put(px, x, 5, fol[2] if x % 2 == 0 else mos[1])

    # Stalk 2 (top-front sun-catching stalk on 3/4 top plane, y = 6..7)
    put(px, 1, 6, fol[0])
    put(px, 1, 7, fol[0])
    put(px, 2, 6, crm[6])
    put(px, 2, 7, crm[4])
    put(px, 3, 6, yel[5])
    put(px, 3, 7, strw[3])
    for x in range(4, 22):
        put(px, x, 6, yel[4] if x % 3 == 1 else fol[6])
        put(px, x, 7, fol[5] if x % 2 == 0 else mos[4])
    for nx in (5, 11, 14, 20):
        put(px, nx, 6, crm[6])
        put(px, nx, 7, strw[2])
        put(px, nx + 1, 6, fol[5])
        put(px, nx + 1, 7, fol[3])

    # Shadow groove separating top plane from front vertical face (y = 8)
    put(px, 1, 8, fol[0])
    put(px, 2, 8, mos[1])
    put(px, 3, 8, crm[2])  # Tucked middle stalk cut face
    for x in range(4, 22):
        put(px, x, 8, fol[1])

    # Stalk 3 (upper front face stalk, y = 9..10)
    put(px, 1, 9, fol[0])
    put(px, 1, 10, fol[0])
    put(px, 2, 9, crm[5])
    put(px, 2, 10, crm[3])
    put(px, 3, 9, strw[4])
    put(px, 3, 10, mos[2])
    for x in range(4, 22):
        put(px, x, 9, fol[4] if x % 2 == 0 else mos[3])
        put(px, x, 10, fol[3] if x % 3 != 0 else mos[2])
    for nx in (5, 11, 15, 20):
        put(px, nx, 9, strw[4])
        put(px, nx, 10, strw[1])
        put(px, nx + 1, 10, fol[2])

    # Stalk 4 (shaded bottom front stalk, y = 11..12)
    put(px, 2, 11, fol[0])
    put(px, 2, 12, fol[0])
    put(px, 3, 11, crm[3])
    put(px, 3, 12, crm[1])
    put(px, 4, 11, mos[2])
    put(px, 4, 12, fol[2])
    for x in range(5, 22):
        put(px, x, 11, fol[1])
        put(px, x, 12, fol[2] if x % 2 == 0 else mos[1])
    for nx in (6, 12, 15, 20):
        put(px, nx, 12, strw[1])
        put(px, nx + 1, 12, fol[1])

    # Splayed leafy green tips fanning out at right end (x = 20..30, y = 1..13)
    # Blade 1 (upper arch to (29, 2))
    hline(px, 24, 28, 1, fol[0])
    hline(px, 20, 23, 2, fol[0])
    draw_row_seq(px, 24, 2, [fol[6], fol[6], fol[6], fol[5], fol[0], fol[0]])
    draw_row_seq(px, 21, 3, [fol[5], fol[6], fol[6], fol[4], fol[0], fol[0], fol[0]])

    # Blade 2 (long upper-mid sword leaf to (30, 5))
    draw_row_seq(px, 21, 4, [fol[4], fol[3], fol[3], fol[0], fol[0], fol[0], fol[0], fol[0], fol[0]])
    draw_row_seq(px, 21, 5, [fol[5], fol[6], fol[6], fol[6], fol[5], fol[5], fol[5], fol[4], fol[0], fol[0]])
    draw_row_seq(px, 21, 6, [fol[5], fol[4], fol[4], fol[4], fol[4], fol[0], fol[0], fol[0]])

    # Blade 3 (center-right hero blade arching to (30, 9))
    draw_row_seq(px, 21, 7, [fol[3], fol[5], fol[5], fol[5], fol[0], fol[0], fol[0]])
    draw_row_seq(px, 21, 8, [fol[4], fol[5], fol[6], fol[6], fol[5], fol[5], fol[5], fol[0], fol[0]])
    draw_row_seq(px, 21, 9, [fol[3], fol[3], fol[4], fol[4], fol[5], fol[5], fol[4], fol[4], fol[0], fol[0]])
    draw_row_seq(px, 21, 10, [grn[4], grn[4], fol[5], fol[5], fol[0], fol[0], fol[0], fol[0]])

    # Blade 4 & tucked lower sheath drooping to (28, 12)
    draw_row_seq(px, 21, 11, [fol[3], fol[4], fol[4], fol[5], fol[5], fol[0], fol[0]])
    draw_row_seq(px, 20, 12, [fol[2], fol[2], fol[3], fol[3], fol[4], fol[4], fol[3], fol[0], fol[0]])
    hline(px, 20, 26, 13, fol[0])

    # Two tying ropes wrapping tightly around the bundle (x = 8..9 and x = 17..18)
    for rx in (8, 17):
        # Cinch contact shadow beside the rope
        for ry in (3, 4, 6, 7):
            put(px, rx + 2, ry, fol[4])
        for ry in (9, 10, 12):
            put(px, rx + 2, ry, fol[2])
        put(px, rx - 1, 5, fol[0])
        put(px, rx - 1, 8, fol[0])
        put(px, rx - 1, 11, fol[0])

        # Rope outlines top & bottom
        put(px, rx, 2, wd[0])
        put(px, rx + 1, 2, wd[0])
        put(px, rx, 13, wd[0])
        put(px, rx + 1, 13, wd[0])

        # Twisted rope strands on top plane
        put(px, rx, 3, ced[5])
        put(px, rx + 1, 3, ced[4])
        put(px, rx, 4, ced[4])
        put(px, rx + 1, 4, ced[3])

        # Tied knot on top-front edge (y = 5..6)
        put(px, rx - 1, 5, ced[4])
        put(px, rx, 5, ced[6])
        put(px, rx + 1, 5, ced[3])
        put(px, rx - 1, 6, wd[4])
        put(px, rx, 6, ced[4])
        put(px, rx + 1, 6, wd[3])
        put(px, rx - 1, 7, wd[1])

        # Twisted rope strands down shaded front face
        put(px, rx, 7, ced[3])
        put(px, rx + 1, 7, wd[3])
        put(px, rx, 8, ced[4])
        put(px, rx + 1, 8, wd[4])
        put(px, rx, 9, ced[3])
        put(px, rx + 1, 9, wd[3])
        put(px, rx, 10, wd[4])
        put(px, rx + 1, 10, wd[2])
        put(px, rx, 11, wd[3])
        put(px, rx + 1, 11, wd[2])
        put(px, rx, 12, wd[2])
        put(px, rx + 1, 12, wd[1])

    return img


def build_galley_breadfruit() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    fol = C["foliage"]
    yel = C["yellow"]
    strw = C["straw"]
    crm = C["cream"]
    wd = C["wood"]
    ced = C["cedar"]
    ink = C["ink"]
    asp = C["asphalt"]

    # Ground contact shadow underneath wooden tray
    put(px, 2, 14, asp[0])
    hline(px, 3, 28, 14, ink[0])
    put(px, 29, 14, asp[0])

    # Shallow wooden tray: back rim & recessed interior (3/4 top-down view)
    hline(px, 3, 28, 3, wd[0])
    put(px, 2, 4, wd[0])
    hline(px, 3, 18, 4, ced[3])
    hline(px, 19, 28, 4, wd[5])
    put(px, 29, 4, wd[0])

    for y in range(5, 10):
        hline(px, 3, 28, y, wd[1] if y == 5 else wd[2])
        put(px, 3, y, wd[1])
        put(px, 28, y, wd[3])  # Right inner tray wall catching top-left light

    # Left and right side rims of shallow tray
    for y in range(5, 13):
        put(px, 1, y, wd[0])
        put(px, 30, y, wd[0])
    for y in range(5, 10):
        put(px, 2, y, ced[3] if y == 7 else ced[5])
        put(px, 29, y, ced[3] if y < 8 else wd[5])

    # Whole Breadfruit #1 (left round bumpy green breadfruit, x = 3..12, y = 1..9)
    put(px, 5, 1, wd[0])  # Woody stem stub
    hline(px, 6, 9, 1, fol[0])
    draw_row_seq(px, 4, 2, [fol[0], ced[4], wd[4], fol[6], fol[6], fol[5], fol[0]])
    draw_row_seq(px, 3, 3, [fol[0], fol[6], fol[5], fol[6], fol[5], fol[4], fol[5], fol[3], fol[0]])
    draw_row_seq(px, 3, 4, [fol[0], fol[5], fol[6], fol[4], fol[5], fol[4], fol[3], fol[4], fol[2], fol[0]])
    draw_row_seq(px, 3, 5, [fol[0], fol[5], fol[4], fol[5], fol[4], fol[3], fol[4], fol[2], fol[2], fol[0]])
    draw_row_seq(px, 3, 6, [fol[0], fol[4], fol[5], fol[3], fol[4], fol[3], fol[2], fol[3], fol[1], fol[0]])
    draw_row_seq(px, 3, 7, [fol[0], fol[3], fol[4], fol[3], fol[2], fol[3], fol[2], fol[1], fol[1], fol[0]])
    draw_row_seq(px, 4, 8, [fol[0], fol[2], fol[3], fol[2], fol[2], fol[1], fol[1], fol[0]])
    draw_row_seq(px, 5, 9, [fol[0], fol[1], fol[2], fol[1], fol[1], fol[0]])

    # Whole Breadfruit #2 (back-right round bumpy green breadfruit, x = 19..28, y = 1..9)
    hline(px, 22, 25, 1, fol[0])
    put(px, 26, 1, wd[0])  # Woody stem stub
    draw_row_seq(px, 20, 2, [fol[0], fol[6], fol[6], fol[5], fol[4], wd[4], ced[3], fol[0]])
    draw_row_seq(px, 19, 3, [fol[0], fol[5], fol[6], fol[5], fol[6], fol[4], fol[5], fol[3], fol[2], fol[0]])
    draw_row_seq(px, 19, 4, [fol[0], fol[6], fol[5], fol[4], fol[5], fol[4], fol[3], fol[4], fol[2], fol[0]])
    draw_row_seq(px, 19, 5, [fol[0], fol[5], fol[4], fol[5], fol[4], fol[3], fol[4], fol[2], fol[2], fol[0]])
    draw_row_seq(px, 19, 6, [fol[0], fol[4], fol[5], fol[3], fol[4], fol[3], fol[2], fol[3], fol[1], fol[0]])
    draw_row_seq(px, 19, 7, [fol[0], fol[3], fol[4], fol[3], fol[2], fol[3], fol[2], fol[1], fol[1], fol[0]])
    draw_row_seq(px, 20, 8, [fol[0], fol[2], fol[3], fol[2], fol[2], fol[1], fol[1], fol[0]])
    draw_row_seq(px, 21, 9, [fol[0], fol[1], fol[2], fol[1], fol[1], fol[0]])

    # Cut-Open Breadfruit #3 (foreground center, pale-yellow flesh + bumpy green bowl, x = 10..21, y = 3..9)
    hline(px, 12, 19, 3, fol[0])
    draw_row_seq(
        px, 11, 4,
        [fol[0], fol[5], crm[6], crm[6], yel[5], yel[5], yel[5], crm[5], fol[4], fol[0]],
    )
    draw_row_seq(
        px, 10, 5,
        [fol[0], fol[5], crm[6], yel[5], yel[5], yel[3], strw[3], yel[5], yel[4], crm[4], fol[4], fol[0]],
    )
    draw_row_seq(
        px, 10, 6,
        [fol[0], fol[4], yel[5], yel[5], yel[4], strw[3], strw[2], yel[4], crm[4], crm[3], fol[3], fol[0]],
    )
    draw_row_seq(
        px, 10, 7,
        [fol[0], fol[4], fol[5], yel[4], yel[4], crm[4], crm[4], strw[4], crm[3], fol[3], fol[2], fol[0]],
    )
    draw_row_seq(
        px, 11, 8,
        [fol[0], fol[4], fol[5], fol[3], fol[4], fol[3], fol[4], fol[2], fol[2], fol[0]],
    )
    draw_row_seq(
        px, 12, 9,
        [fol[0], fol[2], fol[3], fol[2], fol[1], fol[2], fol[1], fol[0]],
    )

    # Shallow wooden tray front rim top plane (y = 10) and front plank face (y = 11..13)
    draw_row_seq(
        px, 2, 10,
        [
            ced[5], ced[3], ced[5], ced[5], ced[4], ced[4], ced[4], ced[4],
            ced[5], ced[5], ced[5], ced[4], ced[4], ced[4], ced[4], ced[4],
            ced[4], ced[4], ced[4], ced[4], ced[3], ced[3], ced[3], ced[3],
            ced[3], wd[5], wd[4], wd[5],
        ],
    )
    draw_row_seq(
        px, 2, 11,
        [
            wd[5], wd[1], wd[5], wd[5], wd[4], wd[4], ced[2], wd[4],
            wd[5], wd[4], wd[4], ced[2], ced[2], wd[3], wd[4], wd[4],
            ced[2], wd[4], wd[3], wd[3], wd[4], wd[3], wd[3], wd[2],
            wd[3], wd[3], wd[1], wd[2],
        ],
    )
    draw_row_seq(
        px, 2, 12,
        [
            wd[3], wd[3], wd[3], wd[2], wd[3], wd[3], wd[2], wd[3],
            wd[3], wd[2], wd[2], wd[3], wd[2], wd[2], wd[2], wd[3],
            wd[2], wd[2], wd[2], wd[2], wd[2], wd[1], wd[2], wd[2],
            wd[1], wd[2], wd[1], wd[1],
        ],
    )
    hline(px, 2, 29, 13, wd[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-sugarcane-bundle": (build_sugarcane_bundle(), (32, 16)),
        "fa-galley-breadfruit": (build_galley_breadfruit(), (32, 16)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()