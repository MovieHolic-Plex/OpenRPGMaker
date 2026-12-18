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


def hex_to_rgba(h: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PAL = {
    name: [hex_to_rgba(c) for c in colors]
    for name, colors in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if not (0 <= x < w and 0 <= y < h):
        raise IndexError(f"Pixel ({x}, {y}) out of bounds for {w}x{h}")
    img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(
    img: Image.Image,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    color: tuple[int, int, int, int],
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_blanket_seat_chest() -> Image.Image:
    """48x32 px: A pine chest doubles as a settle, with a high scalloped back,
    a red plaid seat lid and a large black latch centered below it."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    c0, c1, c2, c3, c4, c5, c6 = PAL["cedar"]
    r0, r1, r2, r3, r4, r5 = PAL["red"]
    m0, m1 = PAL["maple"][0], PAL["maple"][1]
    a6 = PAL["aka"][6]
    k0, k1, k2, k3, k4 = PAL["kuro"][0], PAL["kuro"][1], PAL["kuro"][2], PAL["kuro"][3], PAL["kuro"][4]
    sh0 = PAL["ink"][0]
    sh1 = PAL["pavement"][0]

    # 1. Soft opaque ground contact shadow
    hline(img, 4, 45, 30, sh1)
    hline(img, 5, 43, 30, sh0)
    hline(img, 9, 38, 29, sh0)
    vline(img, 45, 22, 29, sh1)
    px(img, 44, 29, sh0)

    # 2. High scalloped pine backrest (x=3..44, y=1..12)
    # Left finial post (x=3..6, y=2..11)
    hline(img, 4, 5, 2, c0)
    px(img, 3, 3, c0)
    px(img, 4, 3, c6)
    px(img, 5, 3, c5)
    px(img, 6, 3, c0)
    for y in range(4, 12):
        px(img, 3, y, c0)
        px(img, 4, y, c5 if y < 8 else c4)
        px(img, 5, y, c4 if y < 9 else c3)
        px(img, 6, y, c1)

    # Right finial post (x=41..44, y=2..11)
    hline(img, 42, 43, 2, c0)
    px(img, 41, 3, c0)
    px(img, 42, 3, c5)
    px(img, 43, 3, c4)
    px(img, 44, 3, c0)
    for y in range(4, 12):
        px(img, 41, y, c1)
        px(img, 42, y, c4 if y < 7 else c3)
        px(img, 43, y, c2)
        px(img, 44, y, c0)

    # Scalloped profile across x=7..40 (34 columns: left wave, dip, tall center wave, dip, right wave)
    scallop_tops = (
        [4, 3, 2, 2, 2, 2, 2, 3, 3, 4]
        + [4]
        + [3, 2, 2, 1, 1, 1, 1, 1, 1, 2, 2, 3]
        + [4]
        + [4, 3, 3, 2, 2, 2, 2, 2, 3, 4]
    )
    plank_grooves = {11, 17, 23, 30, 36}

    for idx, x in enumerate(range(7, 41)):
        ty = scallop_tops[idx]
        px(img, x, ty, c0)

        # 2px top thickness plane of carved scalloped rail
        top_shade = c6 if x < 28 else c5
        if x in (16, 17, 29, 30, 39, 40):
            top_shade = c5 if x < 25 else c4
        px(img, x, ty + 1, top_shade)
        px(img, x, ty + 2, c5 if top_shade == c6 else c4)

        # Front upper bevel ridge separating top plane from front planked backrest
        px(img, x, ty + 3, c3 if x < 31 else c2)

        # Vertical planked front face of backrest down to y=11
        for y in range(ty + 4, 12):
            if x in plank_grooves:
                col = c2 if y < 10 else c1
            elif (x - 1) in plank_grooves:
                col = c5 if x < 30 else c4
            else:
                col = c4 if x < 30 else c3
                if (x + y * 3) % 11 == 0 and rng.random() < 0.65:
                    col = c5 if col == c4 else c2
            if y == 11:
                col = c2 if x not in plank_grooves else c1
            px(img, x, y, col)

    # 3. Settle side armrests / wings framing the seat (3/4 top planes + front knuckles)
    # Left armrest (x=2..5, y=8..18)
    hline(img, 2, 5, 8, c0)
    for y in range(9, 16):
        px(img, 2, y, c0)
        px(img, 3, y, c6 if y < 13 else c5)
        px(img, 4, y, c5 if y < 14 else c4)
        px(img, 5, y, c0)
    hline(img, 3, 4, 15, c3)
    for y in range(16, 19):
        px(img, 2, y, c0)
        px(img, 3, y, c4 if y < 18 else c0)
        px(img, 4, y, c3 if y < 18 else c0)
        px(img, 5, y, c0)

    # Right armrest (x=42..45, y=8..18)
    hline(img, 42, 45, 8, c0)
    for y in range(9, 16):
        px(img, 42, y, c0)
        px(img, 43, y, c5 if y < 12 else c4)
        px(img, 44, y, c4 if y < 12 else c3)
        px(img, 45, y, c0)
    hline(img, 43, 44, 15, c2)
    for y in range(16, 19):
        px(img, 42, y, c0)
        px(img, 43, y, c3 if y < 18 else c0)
        px(img, 44, y, c2 if y < 18 else c0)
        px(img, 45, y, c0)

    # 4. Red plaid seat lid (3/4 top surface y=11..18, overhanging front lip y=18..20)
    hline(img, 5, 42, 11, r0)
    for y in range(12, 19):
        x_left = 5 if y < 18 else 4
        x_right = 42 if y < 18 else 43
        px(img, x_left, y, r0)
        px(img, x_right, y, r0)

        # Foreshortened horizontal tartan bands (2px bright, 2px dark)
        bright_h = ((y - 12) % 4) in (0, 1)
        for x in range(x_left + 1, x_right):
            # Vertical tartan bands (3px bright, 3px dark)
            v_mod = (x - 6) % 6
            bright_v = v_mod in (0, 1, 2)

            if bright_h and bright_v:
                col = r4 if (x < 28 and y < 17) else r3
                if y == 18 and v_mod == 1 and x < 34:
                    col = r5
            elif bright_h ^ bright_v:
                col = r2 if x < 37 else r1
                if y == 12:
                    col = r1
            else:
                col = m0 if (x + y) % 2 == 0 else m1
                if v_mod == 4 and (y - 12) % 4 == 3 and (x // 6) % 2 == 0:
                    col = a6

            # Subtle cushion shadow right next to backrest & right armrest
            if y == 12 and col in (r3, r4):
                col = r2
            if x >= 40 and col == r3:
                col = r2
            px(img, x, y, col)

    # Front overhanging vertical lip of plaid lid (y=19) and bottom outline (y=20)
    px(img, 4, 19, r0)
    px(img, 43, 19, r0)
    for x in range(5, 43):
        v_mod = (x - 6) % 6
        if v_mod in (0, 1, 2):
            col = r3 if x < 24 else r2
        else:
            col = r1 if v_mod != 4 else m0
        px(img, x, 19, col)
    hline(img, 4, 43, 20, r0)

    # 5. Pine chest front body below lid (x=3..44, y=21..29)
    vline(img, 3, 19, 29, c0)
    vline(img, 44, 19, 29, c0)

    # Deep overhang shadow immediately below plaid seat lid
    hline(img, 4, 43, 21, c1)

    # Main chest front stiles & rails (y=22..27)
    rect(img, 4, 22, 23, 27, c4)
    rect(img, 24, 22, 43, 27, c3)
    vline(img, 4, 22, 27, c5)
    vline(img, 42, 22, 27, c2)
    vline(img, 43, 22, 27, c2)

    # Left recessed pine panel (x=8..18, y=22..26)
    hline(img, 8, 18, 22, c2)
    vline(img, 8, 22, 26, c2)
    hline(img, 9, 18, 26, c5)
    vline(img, 18, 23, 26, c5)
    rect(img, 9, 23, 17, 25, c4)
    hline(img, 11, 15, 24, c5)
    px(img, 10, 25, c3)

    # Right recessed pine panel (x=29..39, y=22..26)
    hline(img, 29, 39, 22, c2)
    vline(img, 29, 22, 26, c2)
    hline(img, 30, 39, 26, c4)
    vline(img, 39, 23, 26, c4)
    rect(img, 30, 23, 38, 25, c3)
    hline(img, 32, 36, 24, c4)
    px(img, 37, 25, c2)

    # Baseboard rail & bracket feet (y=27..29)
    hline(img, 4, 25, 27, c5)
    hline(img, 26, 42, 27, c4)
    hline(img, 9, 38, 28, c0)
    # Left bracket foot (x=3..9, y=28..29)
    hline(img, 4, 8, 28, c4)
    px(img, 8, 28, c3)
    px(img, 9, 28, c0)
    hline(img, 3, 8, 29, c0)
    # Right bracket foot (x=38..44, y=28..29)
    px(img, 38, 28, c0)
    hline(img, 39, 43, 28, c2)
    hline(img, 39, 44, 29, c0)

    # 6. Large black wrought-iron latch centered below the seat lid (x=20..27, y=18..26)
    # Cast shadow on chest wood to right/bottom of iron plate
    vline(img, 28, 21, 25, c1)
    hline(img, 22, 26, 27, c2)

    # Upper hinge strap on lid lip (x=21..26, y=18..20)
    hline(img, 22, 25, 18, k0)
    px(img, 21, 19, k0)
    px(img, 22, 19, k4)
    px(img, 23, 19, k3)
    px(img, 24, 19, k2)
    px(img, 25, 19, k1)
    px(img, 26, 19, k0)

    # Large shield/escutcheon latch plate (x=20..27, y=20..26)
    rect(img, 20, 20, 27, 25, k0)
    rect(img, 21, 21, 26, 24, k1)
    hline(img, 21, 26, 25, k0)
    hline(img, 21, 26, 26, k0)
    # Chamfer bottom corners of iron plate
    px(img, 20, 25, c4)
    px(img, 27, 25, c2)
    px(img, 21, 26, c4)
    px(img, 26, 26, c3)
    hline(img, 22, 25, 25, k1)

    # Top/left bevel and iron corner rivets on backplate
    vline(img, 21, 21, 24, k2)
    px(img, 21, 21, k3)
    px(img, 26, 21, k2)

    # Central heavy hinged hasp bar & staple keyhole
    vline(img, 23, 20, 23, k3)
    vline(img, 24, 20, 23, k2)
    px(img, 23, 20, k4)
    px(img, 23, 22, k4)
    px(img, 23, 24, k0)
    px(img, 24, 24, k0)
    px(img, 23, 25, k3)
    px(img, 24, 25, k2)

    return img


def draw_whittled_duck_statue() -> Image.Image:
    """32x16 px: A faceted mallard statue sits on an integral rectangular wood plinth,
    its bottle-green head and upturned tail cut in broad flat planes."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    w0, w1, w2, w3, w4, w5, w6 = PAL["cedar"]
    b0, _, b2, b3, b4, b5, _, _ = PAL["cha"]
    cr3, cr5, cr6 = PAL["cream"][3], PAL["cream"][5], PAL["cream"][6]
    g0, g1, g2, g3, g4, _ = PAL["green"]
    y0, y1, _, y3, y4, _ = PAL["yellow"]
    sh0 = PAL["ink"][0]
    sh1 = PAL["pavement"][0]

    # 1. Soft ground contact shadow (y=15 and right edge x=30)
    hline(img, 3, 30, 15, sh1)
    hline(img, 4, 29, 15, sh0)
    vline(img, 30, 12, 14, sh1)

    # 2. Integral rectangular wood plinth in 3/4 top-down view (x=3..29, y=9..14)
    # Top outline & side outlines
    hline(img, 3, 29, 9, w0)
    vline(img, 3, 9, 14, w0)
    vline(img, 29, 9, 14, w0)
    hline(img, 3, 29, 14, w0)

    # Plinth top rectangular plane (y=10..11, 3px deep with top ridge)
    hline(img, 4, 18, 10, w5)
    hline(img, 19, 28, 10, w4)
    hline(img, 4, 15, 11, w6)
    hline(img, 16, 23, 11, w5)
    hline(img, 24, 28, 11, w3)
    # Cast shadow of upturned tail across right end of plinth top deck
    hline(img, 23, 27, 10, w2)
    hline(img, 25, 28, 11, w2)

    # Plinth front chiseled face (y=12..13) in three broad whittled bevel facets
    hline(img, 4, 11, 12, w4)
    hline(img, 4, 11, 13, w3)
    hline(img, 12, 21, 12, w3)
    hline(img, 12, 15, 12, w4)
    hline(img, 12, 21, 13, w2)
    hline(img, 22, 28, 12, w2)
    hline(img, 22, 28, 13, w1)

    # 3. Faceted mallard body, back, folded wing, breast & upturned tail
    # Broad flat top plane of duck's back (x=12..22, y=4..6)
    hline(img, 12, 22, 4, w0)
    hline(img, 12, 18, 5, w6)
    hline(img, 19, 22, 5, w5)
    hline(img, 12, 17, 6, w5)
    hline(img, 18, 22, 6, w4)

    # Sharp planar ridge and folded wing / flank planes (x=12..23, y=7..10)
    hline(img, 13, 18, 7, w6)
    hline(img, 19, 22, 7, w4)
    hline(img, 13, 18, 8, w4)
    hline(img, 19, 22, 8, w3)
    hline(img, 12, 17, 9, w3)
    hline(img, 18, 22, 9, w2)
    # Integral carved wood union where duck body merges into plinth top deck (y=10)
    hline(img, 11, 16, 10, w3)
    hline(img, 17, 23, 10, w2)

    # Upturned tail cut in two bold contrasting geometric flat planes (x=22..29, y=1..9)
    # Outline of upturned angular tail wedge
    px(img, 22, 4, w0)
    px(img, 23, 3, w0)
    px(img, 24, 2, w0)
    hline(img, 25, 27, 1, w0)
    px(img, 28, 2, w0)
    px(img, 29, 3, w0)
    px(img, 29, 4, w0)
    px(img, 28, 5, w0)
    px(img, 28, 6, w0)
    px(img, 27, 7, w0)
    px(img, 26, 8, w0)
    px(img, 25, 9, w0)

    # Upper-left lit flat tail plane
    px(img, 25, 2, cr5)
    px(img, 26, 2, cr5)
    px(img, 27, 2, w6)
    px(img, 24, 3, w6)
    px(img, 25, 3, cr5)
    px(img, 26, 3, w6)
    px(img, 23, 4, w6)
    px(img, 24, 4, w6)
    px(img, 25, 4, w5)
    px(img, 22, 5, w5)
    px(img, 23, 5, w6)
    px(img, 24, 5, w5)

    # Lower-right shaded flat undertail plane
    px(img, 27, 3, w3)
    px(img, 28, 3, w2)
    px(img, 26, 4, w3)
    px(img, 27, 4, w2)
    px(img, 28, 4, w2)
    px(img, 25, 5, w3)
    px(img, 26, 5, w2)
    px(img, 27, 5, w1)
    hline(img, 23, 24, 6, w3)
    px(img, 25, 6, w2)
    hline(img, 26, 27, 6, w1)
    hline(img, 23, 24, 7, w2)
    hline(img, 25, 26, 7, w1)
    px(img, 23, 8, w2)
    hline(img, 24, 25, 8, w1)
    px(img, 23, 9, w2)
    px(img, 24, 9, w1)

    # Faceted chestnut breast (x=6..12, y=7..10)
    px(img, 6, 7, b0)
    px(img, 7, 7, b5)
    hline(img, 8, 9, 7, b4)
    hline(img, 10, 12, 7, b3)

    px(img, 6, 8, b0)
    hline(img, 7, 8, 8, b4)
    hline(img, 9, 10, 8, b3)
    hline(img, 11, 12, 8, b2)

    px(img, 7, 9, b0)
    hline(img, 8, 9, 9, b3)
    hline(img, 10, 11, 9, b2)

    px(img, 8, 10, w0)
    hline(img, 9, 10, 10, b2)

    # Crisp mallard white/cream neck-ring facet (x=6..11, y=6)
    px(img, 6, 6, b0)
    px(img, 7, 6, cr6)
    hline(img, 8, 9, 6, cr5)
    px(img, 10, 6, cr3)
    px(img, 11, 6, w0)

    # Bottle-green head cut in broad flat geometric planes (x=5..11, y=1..5)
    hline(img, 6, 10, 1, g0)

    px(img, 5, 2, g0)
    hline(img, 6, 7, 2, g4)
    hline(img, 8, 9, 2, g3)
    px(img, 10, 2, g2)
    px(img, 11, 2, g0)

    px(img, 5, 3, g3)
    px(img, 6, 3, g4)
    px(img, 7, 3, g0)  # carved eye
    px(img, 8, 3, g3)
    px(img, 9, 3, g2)
    px(img, 10, 3, g1)
    px(img, 11, 3, g0)

    hline(img, 6, 8, 4, g2)
    hline(img, 9, 10, 4, g1)
    px(img, 11, 4, g0)

    px(img, 6, 5, g0)
    px(img, 7, 5, g2)
    hline(img, 8, 10, 5, g1)
    px(img, 11, 5, g0)

    # Whittled yellow-ochre bill (x=1..5, y=3..5)
    hline(img, 2, 4, 3, y0)
    px(img, 1, 4, y0)
    px(img, 2, 4, y4)
    hline(img, 3, 5, 4, y3)
    hline(img, 2, 3, 5, y0)
    hline(img, 4, 5, 5, y1)

    return img


def draw_split_pack_frame() -> Image.Image:
    """32x32 px: An empty ashwood pack frame leans back on its projecting load shelf,
    exposing two broad leather shoulder loops against three pale crossbars."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    a0, a1, a2, a3, a4, a5, a6 = PAL["cream"]
    l0, l1, l2, l3, l4, l5, l6 = PAL["wood"]
    s1, s3, s4, s5 = PAL["steel"][1], PAL["steel"][3], PAL["steel"][4], PAL["steel"][5]
    br4 = PAL["yellow"][4]
    sh0 = PAL["ink"][0]
    sh1 = PAL["pavement"][0]

    # 1. Floor contact shadow under front feet and rear projecting load shelf (y=23..30)
    hline(img, 7, 25, 23, sh1)
    hline(img, 8, 24, 24, sh0)
    for y in range(25, 29):
        px(img, 6, y, sh1)
        px(img, 25, y, sh1)
        for sx in (9, 13, 14, 17, 18, 22):
            px(img, sx, y, sh0)
    hline(img, 4, 28, 29, sh1)
    hline(img, 4, 8, 30, sh0)
    hline(img, 24, 28, 30, sh0)
    px(img, 3, 30, sh1)
    px(img, 29, 30, sh1)

    # 2. Projecting horizontal ashwood load shelf extending backward on floor (x=6..25, y=21..28)
    # Rear horizontal shelf rail (furthest back, supporting the backward lean)
    hline(img, 7, 24, 21, a0)
    hline(img, 8, 16, 22, a5)
    hline(img, 17, 23, 22, a4)
    px(img, 7, 22, a0)
    px(img, 24, 22, a0)
    hline(img, 7, 24, 23, a0)
    for sx in (10, 11, 15, 16, 20, 21):
        px(img, sx, 23, a3)

    # Left & right projecting shelf side-arms connecting rear rail (y=22) to front uprights (y=28)
    for y in range(22, 29):
        px(img, 6, y, a0)
        px(img, 7, y, a5 if y < 26 else a4)
        px(img, 8, y, a0)

        px(img, 23, y, a0)
        px(img, 24, y, a4 if y < 26 else a3)
        px(img, 25, y, a0)

    # Three longitudinal ashwood shelf slats forming the horizontal load deck (y=23..27)
    slats = [(10, 12, a5, a4), (15, 16, a5, a3), (19, 21, a4, a3)]
    for x1, x2, col_l, col_r in slats:
        for y in range(23, 28):
            for x in range(x1, x2 + 1):
                px(img, x, y, col_l if x == x1 else col_r)
        vline(img, x1 - 1, 24, 27, a0)
        vline(img, x2 + 1, 24, 27, a0)

    # Front shelf tie-bar & iron L-bracket gussets joining shelf into lower posts (y=27..28)
    hline(img, 7, 24, 27, a4)
    hline(img, 17, 24, 27, a3)
    hline(img, 7, 24, 28, a0)
    # Iron shelf corner stays
    px(img, 8, 26, s3)
    px(img, 8, 27, s1)
    px(img, 23, 26, s3)
    px(img, 23, 27, s1)

    # 3. Two tall leaning ashwood side uprights (stepping slightly inward as they lean back y=29->1)
    # Top end-grain 3/4 planes of both posts (y=1..2)
    hline(img, 5, 8, 1, a0)
    px(img, 5, 2, a0)
    px(img, 6, 2, a6)
    px(img, 7, 2, a5)
    px(img, 8, 2, a0)

    hline(img, 23, 26, 1, a0)
    px(img, 23, 2, a0)
    px(img, 24, 2, a5)
    px(img, 25, 2, a4)
    px(img, 26, 2, a0)

    for y in range(3, 30):
        if y < 10:
            lx1, lx2 = 5, 8
            rx1, rx2 = 23, 26
        elif y < 20:
            lx1, lx2 = 4, 8
            rx1, rx2 = 23, 27
        else:
            lx1, lx2 = 3, 7
            rx1, rx2 = 24, 28

        # Left upright
        if y == 29:
            hline(img, lx1, lx2, y, a0)
        else:
            px(img, lx1, y, a0)
            px(img, lx2, y, a0)
            for x in range(lx1 + 1, lx2):
                px(img, x, y, a5 if x == lx1 + 1 else a4)

        # Right upright
        if y == 29:
            hline(img, rx1, rx2, y, a0)
        else:
            px(img, rx1, y, a0)
            px(img, rx2, y, a0)
            for x in range(rx1 + 1, rx2):
                px(img, x, y, a4 if x == rx1 + 1 else a3)

    # 4. Three pale ashwood crossbars with 3/4 top planes & open transparent gaps between them
    crossbars = [
        (4, 27, 3),   # Top pale crossbar: y=3..7
        (3, 28, 10),  # Middle pale crossbar: y=10..14
        (3, 28, 17),  # Bottom pale crossbar: y=17..21
    ]
    for x1, x2, ty in crossbars:
        # Top outline
        hline(img, x1, x2, ty, a0)
        # 3/4 top thickness plane (brightest pale ash catching overhead light)
        px(img, x1, ty + 1, a0)
        px(img, x2, ty + 1, a0)
        for x in range(x1 + 1, x2):
            px(img, x, ty + 1, a6 if x < 18 else a5)
        # Broad front-tilted face (2 rows)
        for dy in (2, 3):
            y = ty + dy
            px(img, x1, y, a0)
            px(img, x2, y, a0)
            for x in range(x1 + 1, x2):
                if x < 16:
                    col = a5 if dy == 2 else a4
                elif x < 24:
                    col = a4
                else:
                    col = a3 if dy == 2 else a2
                # Subtle pale wood grain
                if (x + ty) % 7 == 0 and dy == 3 and col in (a4, a5):
                    col = a3
                px(img, x, y, col)
        # Mortise lashing/pegs over upright joints
        px(img, x1 + 2, ty + 2, a2)
        px(img, x2 - 2, ty + 2, a1)
        # Bottom outline
        hline(img, x1, x2, ty + 4, a0)

    # 5. Cast shadows from the two raised leather loops onto the pale ashwood crossbars
    for ty in (3, 10, 17):
        for y in (ty + 1, ty + 2, ty + 3):
            if ty == 3 and y == ty + 1:
                continue
            px(img, 13, y, a2 if y == ty + 1 else a1)
            px(img, 24 if ty == 3 else 25, y, a2 if y == ty + 1 else a1)

    # 6. Inner dark return straps of the 3D leather shoulder loops (visible behind front arch)
    for y in range(7, 19):
        # Left loop inner return (x=12, outlined at x=13 in open gaps)
        px(img, 12, y, l1 if y < 14 else l2)
        if y in (8, 9, 15, 16):
            px(img, 13, y, l0)
        # Right loop inner return (x=19, outlined at x=18 in open gaps)
        px(img, 19, y, l1 if y < 14 else l2)
        if y in (8, 9, 15, 16):
            px(img, 18, y, l0)

    # 7. Two broad leather shoulder loops arching forward over the three pale crossbars (y=5..20)
    def draw_leather_loop(anchor_x: int, bow_dir: int) -> None:
        # anchor_x is left edge of 5px-wide strap at top/bottom mounts (8 for left, 19 for right)
        for y in range(5, 21):
            if y in (5, 6, 19, 20):
                sx = anchor_x
            elif y in (7, 8, 17, 18):
                sx = anchor_x + (bow_dir if y in (8, 17) else 0)
            else:
                sx = anchor_x + bow_dir

            if y == 5 or y == 20:
                hline(img, sx + 1, sx + 3, y, l0)
                continue

            px(img, sx, y, l0)
            px(img, sx + 4, y, l0)

            for dx in (1, 2, 3):
                x = sx + dx
                if y <= 8:
                    # Upper shoulder arch catching top-left light (visible top plane of loop!)
                    col = l6 if (dx == 1 and y in (7, 8)) else l5
                    if dx == 3 and y == 6:
                        col = l4
                elif y <= 14:
                    # Broad mid-front curved strap face
                    if dx == 1:
                        col = l5
                    elif dx == 2:
                        col = l4
                    else:
                        col = l3
                elif y <= 17:
                    # Lower curve turning away from overhead light
                    col = l4 if dx == 1 else (l3 if dx == 2 else l2)
                else:
                    # Bottom cinch strap
                    col = l3 if dx == 1 else l2
                px(img, x, y, col)

        # Top brass mounting rivet & bottom steel cinch buckle
        px(img, anchor_x + 2, 6, br4)
        px(img, anchor_x + 2, 18, s5)
        px(img, anchor_x + 3, 18, s4)

    draw_leather_loop(anchor_x=8, bow_dir=-1)
    draw_leather_loop(anchor_x=19, bow_dir=1)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-blanket-seat-chest", (48, 32), draw_blanket_seat_chest()),
        ("fa-lodge-whittled-duck-statue", (32, 16), draw_whittled_duck_statue()),
        ("fa-lodge-split-pack-frame", (32, 32), draw_split_pack_frame()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()