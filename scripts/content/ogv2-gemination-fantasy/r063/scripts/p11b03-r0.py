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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for cols in PALETTE.values() for c in cols
}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        set_px(img, x, y, color)


def rect_fill(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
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
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_hanging_slipper(img: Image.Image, ox: int, oy: int) -> None:
    """Draws a 5x8 dainty pink ballet slipper hanging toe-down at (ox..ox+4, oy..oy+7)."""
    p = RAMPS["pink"]
    # Heel top
    set_px(img, ox + 1, oy + 0, p[0])
    set_px(img, ox + 2, oy + 0, p[4])
    set_px(img, ox + 3, oy + 0, p[0])

    # Upper foot opening (dark hollow inside)
    row_1 = [p[0], p[5], p[1], p[3], p[0]]
    row_2 = [p[0], p[4], p[0], p[2], p[0]]
    # Crossed elastic ribbon across opening
    row_3 = [p[0], p[4], p[5], p[1], p[0]]
    # Satin pink vamp & toe box lit from top-left
    row_4 = [p[0], p[5], p[4], p[3], p[0]]
    row_5 = [p[0], p[5], p[4], p[3], p[0]]
    row_6 = [p[0], p[4], p[3], p[2], p[0]]

    for dy, row in enumerate([row_1, row_2, row_3, row_4, row_5, row_6], start=1):
        for dx, col in enumerate(row):
            set_px(img, ox + dx, oy + dy, col)

    # Flat blunt pointe-shoe toe bottom outline
    hspan(img, ox + 1, ox + 3, oy + 7, p[0])


def draw_birch_ballet_slipper_chair() -> Image.Image:
    """
    fa-birch-ballet-slipper-chair (32x32):
    Small chair in 3/4 top-down view with a pale white-birch frame, curved open-spindle
    backrest, plump pink seat cushion, four distinct legs, and a pair of pink ballet
    slippers with ribbons hanging from the backrest.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    birch = RAMPS["cream"]
    pink = RAMPS["pink"]
    ink = RAMPS["ink"]

    # 1. Opaque contact shadows under the four feet
    # Back-left foot shadow
    hspan(img, 7, 9, 27, ink[0])
    set_px(img, 6, 27, ink[2])
    set_px(img, 10, 27, ink[2])
    # Back-right foot shadow
    hspan(img, 17, 19, 27, ink[0])
    set_px(img, 16, 27, ink[2])
    set_px(img, 20, 27, ink[2])
    # Front-left foot shadow
    hspan(img, 2, 4, 30, ink[0])
    set_px(img, 1, 30, ink[2])
    set_px(img, 5, 30, ink[1])
    set_px(img, 5, 29, ink[2])
    # Front-right foot shadow
    hspan(img, 22, 24, 30, ink[0])
    set_px(img, 21, 30, ink[2])
    set_px(img, 25, 30, ink[1])
    set_px(img, 25, 29, ink[2])

    # 2. Four distinct white-birch legs (3/4 depth: back legs end at y=26, front legs at y=29)
    # Back-left leg (x=7..9, y=23..26)
    vspan(img, 7, 23, 26, birch[0])
    vspan(img, 8, 23, 25, birch[3])
    set_px(img, 8, 23, birch[1])  # shadow under apron
    set_px(img, 8, 26, birch[0])
    vspan(img, 9, 23, 26, birch[0])

    # Back-right leg (x=17..19, y=23..26)
    vspan(img, 17, 23, 26, birch[0])
    vspan(img, 18, 23, 25, birch[2])
    set_px(img, 18, 23, birch[1])
    set_px(img, 18, 26, birch[0])
    vspan(img, 19, 23, 26, birch[0])

    # Front-left leg (x=2..4, y=23..29)
    vspan(img, 2, 23, 29, birch[0])
    vspan(img, 3, 23, 28, birch[6])
    set_px(img, 3, 23, birch[4])
    set_px(img, 3, 26, birch[1])  # birch bark lenticel
    set_px(img, 3, 29, birch[0])
    vspan(img, 4, 23, 29, birch[0])

    # Front-right leg (x=22..24, y=23..29)
    vspan(img, 22, 23, 29, birch[0])
    vspan(img, 23, 23, 28, birch[4])
    set_px(img, 23, 23, birch[3])
    set_px(img, 23, 27, birch[1])  # birch bark lenticel
    set_px(img, 23, 29, birch[0])
    vspan(img, 24, 23, 29, birch[0])

    # 3. Curved white-birch backrest with open vertical spindles (x=4..22, y=2..12)
    # Arched top rail
    hspan(img, 9, 17, 2, birch[0])

    hspan(img, 7, 8, 3, birch[0])
    hspan(img, 9, 15, 3, birch[6])
    hspan(img, 16, 17, 3, birch[5])
    hspan(img, 18, 19, 3, birch[0])

    hspan(img, 5, 6, 4, birch[0])
    hspan(img, 7, 13, 4, birch[6])
    hspan(img, 14, 18, 4, birch[5])
    set_px(img, 12, 4, birch[1])  # birch bark lenticel
    hspan(img, 19, 20, 4, birch[4])
    set_px(img, 21, 4, birch[0])

    set_px(img, 4, 5, birch[0])
    hspan(img, 5, 6, 5, birch[6])
    hspan(img, 7, 8, 5, birch[5])
    hspan(img, 9, 17, 5, birch[0])  # bottom arch edge
    hspan(img, 18, 21, 5, birch[4])
    set_px(img, 22, 5, birch[0])

    set_px(img, 4, 6, birch[0])
    hspan(img, 5, 6, 6, birch[5])
    hspan(img, 7, 8, 6, birch[0])
    # Top of spindles
    set_px(img, 9, 6, birch[0])
    set_px(img, 10, 6, birch[5])
    set_px(img, 11, 6, birch[0])
    set_px(img, 15, 6, birch[0])
    set_px(img, 16, 6, birch[4])
    set_px(img, 17, 6, birch[0])
    hspan(img, 18, 19, 6, birch[0])
    hspan(img, 20, 21, 6, birch[4])
    set_px(img, 22, 6, birch[0])

    # Vertical backrest posts & spindles (y=7..10) with transparent cutout windows
    for y in range(7, 11):
        # Left post (x=4..6)
        set_px(img, 4, y, birch[0])
        set_px(img, 5, y, birch[6] if y < 9 else birch[5])
        set_px(img, 6, y, birch[0])
        # Left spindle (x=9..11)
        set_px(img, 9, y, birch[0])
        set_px(img, 10, y, birch[5])
        set_px(img, 11, y, birch[0])
        # Right spindle (x=15..17)
        set_px(img, 15, y, birch[0])
        set_px(img, 16, y, birch[4])
        set_px(img, 17, y, birch[0])
        # Right post (x=20..22)
        set_px(img, 20, y, birch[0])
        set_px(img, 21, y, birch[4])
        set_px(img, 22, y, birch[0])
    set_px(img, 5, 9, birch[1])   # bark fleck
    set_px(img, 21, 8, birch[1])  # bark fleck

    # Lower horizontal backrest rail (y=11..12) enclosing the cutout windows cleanly
    set_px(img, 4, 11, birch[0])
    set_px(img, 5, 11, birch[5])
    hspan(img, 6, 9, 11, birch[0])
    set_px(img, 10, 11, birch[5])
    hspan(img, 11, 15, 11, birch[0])
    set_px(img, 16, 11, birch[4])
    hspan(img, 17, 20, 11, birch[0])
    set_px(img, 21, 11, birch[4])
    set_px(img, 22, 11, birch[0])

    set_px(img, 4, 12, birch[0])
    hspan(img, 5, 13, 12, birch[5])
    hspan(img, 14, 21, 12, birch[4])
    set_px(img, 22, 12, birch[0])

    # 4. Plump pink seat cushion in 3/4 top-down perspective (y=13..20)
    # Back outline against backrest
    hspan(img, 4, 22, 13, pink[0])

    # Top plane of seat widening toward viewer
    row_bounds = [
        (14, 4, 22),
        (15, 3, 23),
        (16, 3, 23),
        (17, 2, 24),
        (18, 2, 24),
    ]
    for y, x0, x1 in row_bounds:
        set_px(img, x0, y, pink[0])
        set_px(img, x1, y, pink[0])
        for x in range(x0 + 1, x1):
            if y == 14:
                col = pink[4] if x < 16 else pink[3]
            elif y in (15, 16):
                col = pink[5] if x < 11 else (pink[4] if x < 19 else pink[3])
            elif y == 17:
                # Top-front rounded highlight bolster
                col = pink[5] if x < 16 else pink[4]
            else:  # y == 18
                col = pink[4] if x < 15 else pink[3]
            set_px(img, x, y, col)

    # Subtle upholstery tuft dimples on cushion top plane
    set_px(img, 9, 16, pink[2])
    set_px(img, 10, 16, pink[5])
    set_px(img, 16, 16, pink[2])
    set_px(img, 17, 16, pink[5])

    # Front thickness of pink cushion (y=19) & bottom seam (y=20)
    set_px(img, 2, 19, pink[0])
    hspan(img, 3, 13, 19, pink[3])
    hspan(img, 14, 20, 19, pink[2])
    hspan(img, 21, 23, 19, pink[1])
    set_px(img, 24, 19, pink[0])

    hspan(img, 2, 24, 20, pink[0])

    # 5. Pale birch wooden seat apron (y=21..22)
    set_px(img, 2, 21, birch[0])
    hspan(img, 3, 12, 21, birch[5])
    set_px(img, 8, 21, birch[1])  # bark lenticel
    hspan(img, 13, 19, 21, birch[4])
    hspan(img, 20, 23, 21, birch[2])
    set_px(img, 24, 21, birch[0])
    hspan(img, 2, 24, 22, birch[0])

    # 6. Pair of pink ballet slippers with ribbons hanging from top-right of backrest
    # Ribbon bow tied onto top-right backrest curve (x=18..24, y=3..5)
    hspan(img, 18, 24, 3, pink[0])
    set_px(img, 18, 4, pink[0])
    set_px(img, 19, 4, pink[5])
    set_px(img, 20, 4, pink[4])
    set_px(img, 21, 4, pink[5])
    set_px(img, 22, 4, pink[4])
    set_px(img, 23, 4, pink[5])
    set_px(img, 24, 4, pink[0])
    hspan(img, 18, 20, 5, pink[0])
    set_px(img, 21, 5, pink[3])
    set_px(img, 22, 5, pink[0])
    set_px(img, 23, 5, pink[4])  # Ribbon 1 strand dropping to Slipper 1
    set_px(img, 24, 5, pink[0])
    set_px(img, 21, 6, pink[0])

    # Ribbon 2 arching over to Slipper 2 (fully outlined in pink[0])
    set_px(img, 25, 4, pink[0])
    set_px(img, 25, 5, pink[4])
    hspan(img, 26, 27, 5, pink[0])
    set_px(img, 25, 6, pink[0])
    set_px(img, 26, 6, pink[5])
    set_px(img, 27, 6, pink[4])
    set_px(img, 28, 6, pink[0])
    set_px(img, 26, 7, pink[0])
    set_px(img, 27, 7, pink[3])
    set_px(img, 28, 7, pink[4])
    set_px(img, 29, 7, pink[0])

    # Slipper 1 (x=22..26, y=6..13) & Slipper 2 (x=26..30, y=8..15)
    draw_hanging_slipper(img, 22, 6)
    draw_hanging_slipper(img, 26, 8)

    return img


def draw_cherrywood_puppet_chest() -> Image.Image:
    """
    fa-cherrywood-puppet-chest (32x32):
    Low cherrywood toy chest in strict 3/4 top-down view with its lid securely closed,
    carved cherry handles on both sides, and a central brass latch; nothing visible inside.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cherry = RAMPS["aka"]
    brass = RAMPS["yellow"]
    red = RAMPS["red"]
    leaf = RAMPS["foliage"]
    ink = RAMPS["ink"]

    # 1. Opaque contact shadow beneath chest feet & scalloped skirt
    hspan(img, 5, 26, 28, ink[1])
    hspan(img, 10, 21, 27, ink[0])  # deep shadow under scalloped cutout
    hspan(img, 10, 21, 28, ink[1])
    hspan(img, 4, 10, 29, ink[0])
    set_px(img, 4, 29, ink[2])
    hspan(img, 11, 20, 29, ink[2])
    hspan(img, 21, 27, 29, ink[0])
    set_px(img, 27, 29, ink[2])

    # 2. Closed Cherrywood Lid (x=5..26, y=4..15; top plane y=4..13 is ~40% of chest height)
    hspan(img, 6, 25, 4, cherry[0])  # back top outline with 1px chamfered corners

    # Top-back bevel (y=5)
    set_px(img, 5, 5, cherry[0])
    hspan(img, 6, 20, 5, cherry[6])
    hspan(img, 21, 25, 5, cherry[5])
    set_px(img, 26, 5, cherry[0])

    # Lid top plane (y=6..12) with framed cherrywood planks
    for y in range(6, 13):
        set_px(img, 5, y, cherry[0])
        set_px(img, 26, y, cherry[0])
        # Left & right outer lid rails
        set_px(img, 6, y, cherry[6])
        set_px(img, 7, y, cherry[5])
        set_px(img, 24, y, cherry[4])
        set_px(img, 25, y, cherry[3])

        if y == 6:
            hspan(img, 8, 23, y, cherry[3])  # upper panel groove
        elif y == 12:
            hspan(img, 8, 19, y, cherry[6])  # lower panel catch-light
            hspan(img, 20, 23, y, cherry[5])
        else:
            set_px(img, 8, y, cherry[3])   # left panel groove
            set_px(img, 23, y, cherry[5])  # right panel catch-light
            for x in range(9, 23):
                if y == 9:
                    col = cherry[3]  # horizontal lid plank seam
                elif y == 10 and x < 17:
                    col = cherry[6]  # highlight below plank seam
                else:
                    col = cherry[5] if (x + y < 27) else cherry[4]
                set_px(img, x, y, col)

    # Subtle cherrywood grain streaks on top lid
    hspan(img, 11, 14, 7, cherry[6])
    hspan(img, 17, 20, 11, cherry[3])

    # Front corner bevel & front lip of closed lid (y=13..14)
    set_px(img, 5, 13, cherry[0])
    hspan(img, 6, 18, 13, cherry[6])
    hspan(img, 19, 25, 13, cherry[5])
    set_px(img, 26, 13, cherry[0])

    set_px(img, 5, 14, cherry[0])
    hspan(img, 6, 15, 14, cherry[4])
    hspan(img, 16, 25, 14, cherry[3])
    set_px(img, 26, 14, cherry[0])

    # Tightly closed lid seam (y=15)
    hspan(img, 5, 26, 15, cherry[0])

    # 3. Cherrywood Chest Front Body (x=6..25, y=16..24)
    # 1px cast shadow directly beneath overhanging lid
    set_px(img, 6, 16, cherry[0])
    hspan(img, 7, 24, 16, cherry[1])
    set_px(img, 25, 16, cherry[0])

    for y in range(17, 25):
        set_px(img, 6, y, cherry[0])
        set_px(img, 25, y, cherry[0])
        # Corner stiles (top-left lit, right shaded)
        set_px(img, 7, y, cherry[4])
        set_px(img, 8, y, cherry[3])
        set_px(img, 23, y, cherry[2])
        set_px(img, 24, y, cherry[1])

        if y == 17:
            hspan(img, 9, 22, y, cherry[2])  # recessed panel top shadow
        elif y == 24:
            hspan(img, 9, 17, y, cherry[4])  # recessed panel bottom bevel
            hspan(img, 18, 22, y, cherry[3])
        else:
            set_px(img, 9, y, cherry[2])
            set_px(img, 22, y, cherry[3])
            for x in range(10, 22):
                if y == 20:
                    col = cherry[1]  # horizontal front plank joint
                elif y == 21 and x < 17:
                    col = cherry[4]
                else:
                    col = cherry[3] if x < 18 else cherry[2]
                set_px(img, x, y, col)

    # 4. Molded Toy-Chest Base & Bracket Feet (x=5..26, y=25..28)
    set_px(img, 5, 25, cherry[0])
    hspan(img, 6, 15, 25, cherry[5])
    hspan(img, 16, 21, 25, cherry[4])
    hspan(img, 22, 25, 25, cherry[3])
    set_px(img, 26, 25, cherry[0])

    set_px(img, 5, 26, cherry[0])
    hspan(img, 6, 10, 26, cherry[3])
    hspan(img, 11, 20, 26, cherry[0])  # scalloped base arch outline
    hspan(img, 21, 25, 26, cherry[2])
    set_px(img, 26, 26, cherry[0])

    # Left bracket foot (x=5..10, y=27..28)
    set_px(img, 5, 27, cherry[0])
    hspan(img, 6, 8, 27, cherry[3])
    set_px(img, 9, 27, cherry[2])
    set_px(img, 10, 27, cherry[0])
    hspan(img, 5, 9, 28, cherry[0])

    # Right bracket foot (x=21..26, y=27..28)
    set_px(img, 21, 27, cherry[0])
    hspan(img, 22, 24, 27, cherry[2])
    set_px(img, 25, 27, cherry[1])
    set_px(img, 26, 27, cherry[0])
    hspan(img, 22, 26, 28, cherry[0])

    # 5. Central Brass Latch clasping the closed lid shut (x=13..18, y=12..20)
    hspan(img, 14, 17, 12, brass[0])
    set_px(img, 14, 13, brass[0])
    set_px(img, 15, 13, brass[5])
    set_px(img, 16, 13, brass[4])
    set_px(img, 17, 13, brass[0])

    latch_rows = [
        (14, [brass[0], brass[5], brass[4], brass[3], brass[2], brass[0]]),
        (15, [brass[0], brass[4], brass[1], brass[1], brass[2], brass[0]]),
        (16, [brass[0], brass[4], brass[3], brass[3], brass[2], brass[0]]),
        (17, [brass[0], brass[3], brass[0], brass[0], brass[2], brass[0]]),
        (18, [brass[0], brass[3], brass[0], brass[1], brass[1], brass[0]]),
        (19, [brass[0], brass[2], brass[3], brass[2], brass[1], brass[0]]),
    ]
    for y, cols in latch_rows:
        for dx, col in enumerate(cols):
            set_px(img, 13 + dx, y, col)
    hspan(img, 14, 17, 20, brass[0])

    # 6. Carved Cherry Handles on Both Sides (twin carved cherries + leaf mount)
    # --- Left carved cherry handle (x=1..6, y=15..23) ---
    # Carved green leaf & stem mount
    hspan(img, 3, 5, 15, leaf[0])
    set_px(img, 2, 16, leaf[0])
    set_px(img, 3, 16, leaf[5])
    set_px(img, 4, 16, leaf[4])
    set_px(img, 5, 16, leaf[2])
    set_px(img, 6, 16, leaf[0])
    set_px(img, 5, 17, leaf[4])
    set_px(img, 6, 17, leaf[0])

    # Lower-inner cherry (x=3..6, y=19..23)
    hspan(img, 4, 5, 19, red[0])
    for dy, cols in enumerate(
        [
            [red[0], red[4], red[3], red[0]],
            [red[0], red[3], red[2], red[0]],
            [red[0], red[2], red[1], red[0]],
        ],
        start=20,
    ):
        for dx, col in enumerate(cols):
            set_px(img, 3 + dx, dy, col)
    hspan(img, 4, 5, 23, red[0])

    # Upper-outer cherry pull (x=1..5, y=17..21)
    hspan(img, 2, 4, 17, red[0])
    for dy, cols in enumerate(
        [
            [red[0], red[5], red[4], red[3], red[0]],
            [red[0], red[4], red[3], red[2], red[0]],
            [red[0], red[3], red[2], red[1], red[0]],
        ],
        start=18,
    ):
        for dx, col in enumerate(cols):
            set_px(img, 1 + dx, dy, col)
    hspan(img, 2, 4, 21, red[0])

    # --- Right carved cherry handle (x=25..30, y=15..23, lit from top-left) ---
    # Carved green leaf & stem mount
    hspan(img, 26, 28, 15, leaf[0])
    set_px(img, 25, 16, leaf[0])
    set_px(img, 26, 16, leaf[5])
    set_px(img, 27, 16, leaf[4])
    set_px(img, 28, 16, leaf[2])
    set_px(img, 29, 16, leaf[0])
    set_px(img, 25, 17, leaf[0])
    set_px(img, 26, 17, leaf[4])

    # Lower-inner cherry (x=25..28, y=19..23)
    hspan(img, 26, 27, 19, red[0])
    for dy, cols in enumerate(
        [
            [red[0], red[3], red[2], red[0]],
            [red[0], red[2], red[1], red[0]],
            [red[0], red[1], red[1], red[0]],
        ],
        start=20,
    ):
        for dx, col in enumerate(cols):
            set_px(img, 25 + dx, dy, col)
    hspan(img, 26, 27, 23, red[0])

    # Upper-outer cherry pull (x=26..30, y=17..21)
    hspan(img, 27, 29, 17, red[0])
    for dy, cols in enumerate(
        [
            [red[0], red[5], red[3], red[2], red[0]],
            [red[0], red[4], red[3], red[1], red[0]],
            [red[0], red[2], red[1], red[1], red[0]],
        ],
        start=18,
    ):
        for dx, col in enumerate(cols):
            set_px(img, 26 + dx, dy, col)
    hspan(img, 27, 29, 21, red[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-birch-ballet-slipper-chair": draw_birch_ballet_slipper_chair(),
        "fa-cherrywood-puppet-chest": draw_cherrywood_puppet_chest(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()