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


C = {name: [hex_to_rgba(col) for col in ramp] for name, ramp in PALETTE.items()}
ALLOWED_RGB = {
    (int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16))
    for ramp in PALETTE.values()
    for col in ramp
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_willow_bark_curls() -> Image.Image:
    """32x16: Small bundle of long curled strips of brown willow bark tied with twine, lying on its side."""
    random.seed(101)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = C["wood"]
    darkwood = C["darkwood"]
    cedar = C["cedar"]
    cream = C["cream"]
    cha = C["cha"]
    straw = C["straw"]
    ink = C["ink"]
    pavement = C["pavement"]

    # 1. Soft opaque contact shadow under the horizontal bundle (indented at cinched waist)
    hspan(img, 3, 27, 13, pavement[0])
    hspan(img, 5, 13, 13, ink[0])
    hspan(img, 18, 25, 13, ink[0])
    hspan(img, 4, 13, 14, pavement[0])
    hspan(img, 18, 26, 14, pavement[0])
    hspan(img, 6, 12, 14, ink[0])
    hspan(img, 19, 24, 14, ink[0])

    # 2. Strip A: Back-top curled willow bark strip (y=1..5, x=3..28)
    hspan(img, 5, 12, 1, wood[0])
    hspan(img, 19, 25, 1, wood[0])
    put(img, 3, 2, wood[0])
    put(img, 4, 2, wood[0])
    hspan(img, 13, 18, 2, wood[0])
    put(img, 26, 2, wood[0])
    put(img, 27, 2, wood[0])

    # Lit top surface of back-top bark strip
    hspan(img, 5, 12, 2, wood[5])
    hspan(img, 6, 9, 2, wood[6])
    put(img, 11, 2, cha[5])
    hspan(img, 19, 25, 2, wood[5])
    hspan(img, 22, 24, 2, wood[4])
    put(img, 25, 2, cedar[5])

    # Strip A row y=3: left rolled tube opening + bark ridge + right flared inner wood tip
    put(img, 3, 3, wood[0])
    put(img, 4, 3, cream[5])
    put(img, 5, 3, cream[4])
    hspan(img, 6, 13, 3, wood[4])
    put(img, 8, 3, wood[5])
    put(img, 10, 3, wood[3])
    put(img, 12, 3, cha[4])
    hspan(img, 18, 25, 3, wood[4])
    put(img, 20, 3, wood[3])
    put(img, 23, 3, wood[3])
    put(img, 26, 3, cream[4])
    put(img, 27, 3, cedar[5])
    put(img, 28, 3, wood[0])

    # Strip A row y=4: hollow left scroll core & crevice above Strip B
    put(img, 3, 4, wood[0])
    put(img, 4, 4, darkwood[0])
    put(img, 5, 4, cedar[5])
    hspan(img, 6, 25, 4, wood[2])
    put(img, 26, 4, cedar[4])
    put(img, 27, 4, cream[3])
    put(img, 28, 4, wood[0])

    # 3. Strip B: Upper-front hero curled bark strip (y=4..8, x=1..30)
    # Left 3D rolled tube opening (x=1..5, y=4..8)
    put(img, 2, 4, wood[0])
    put(img, 3, 4, wood[3])
    put(img, 4, 4, wood[4])

    put(img, 1, 5, wood[0])
    put(img, 2, 5, cream[5])
    put(img, 3, 5, cream[6])
    put(img, 4, 5, cedar[5])
    put(img, 5, 5, wood[5])

    put(img, 1, 6, wood[0])
    put(img, 2, 6, cream[4])
    put(img, 3, 6, darkwood[0])
    put(img, 4, 6, cream[4])
    put(img, 5, 6, wood[4])

    put(img, 1, 7, darkwood[0])
    put(img, 2, 7, cedar[4])
    put(img, 3, 7, cream[3])
    put(img, 4, 7, wood[2])
    put(img, 5, 7, wood[2])

    put(img, 2, 8, darkwood[0])
    put(img, 3, 8, wood[0])

    # Pale inner wood curl edge peeking along Strip B's upper seam
    for x in (7, 8, 9, 10, 11, 20, 21, 22, 23):
        put(img, x, 4, cedar[6] if x < 12 else cedar[5])
    put(img, 8, 4, cream[4])
    put(img, 9, 4, cream[5])
    put(img, 21, 4, cream[4])

    # Cylindrical bark body of Strip B
    hspan(img, 6, 13, 5, wood[5])
    hspan(img, 7, 10, 5, wood[6])
    put(img, 12, 5, cha[5])
    hspan(img, 18, 25, 5, wood[5])
    hspan(img, 22, 25, 5, wood[4])

    hspan(img, 6, 13, 6, wood[4])
    for x in (8, 11, 13):
        put(img, x, 6, wood[3])
    put(img, 9, 6, cha[5])
    hspan(img, 18, 25, 6, wood[4])
    for x in (19, 21, 24):
        put(img, x, 6, wood[3])

    hspan(img, 6, 13, 7, wood[2])
    put(img, 7, 7, wood[3])
    put(img, 10, 7, wood[1])
    hspan(img, 18, 25, 7, wood[2])
    put(img, 22, 7, wood[1])

    # Right flared open curl end of Strip B (x=26..30, y=5..8)
    put(img, 26, 5, cedar[5])
    put(img, 27, 5, cream[5])
    put(img, 28, 5, cream[4])
    put(img, 29, 5, wood[0])

    put(img, 26, 6, wood[4])
    put(img, 27, 6, cream[4])
    put(img, 28, 6, cedar[5])
    put(img, 29, 6, cedar[4])
    put(img, 30, 6, wood[0])

    put(img, 26, 7, wood[3])
    put(img, 27, 7, wood[3])
    put(img, 28, 7, wood[2])
    put(img, 29, 7, wood[2])
    put(img, 30, 7, wood[0])

    hspan(img, 27, 29, 8, wood[0])

    # 4. Strip C: Middle tucked strip showing pale inner wood curl edge along crevice (y=8..10)
    hspan(img, 6, 25, 8, darkwood[1])
    for x in (7, 8, 9, 10, 11, 12, 19, 20, 21, 22, 23, 24):
        put(img, x, 8, cream[4] if x in (8, 9, 10, 20, 21) else cedar[5])
    put(img, 25, 8, cedar[4])
    put(img, 26, 8, cream[4])
    put(img, 27, 8, wood[0])

    # 5. Strip D: Lower-front curled bark strip (y=8..13, x=2..27)
    # Left 3D rolled tube opening (x=2..6, y=8..12)
    put(img, 4, 8, wood[0])
    put(img, 5, 8, wood[2])

    put(img, 2, 9, darkwood[0])
    put(img, 3, 9, cream[4])
    put(img, 4, 9, cream[5])
    put(img, 5, 9, cedar[4])
    put(img, 6, 9, wood[4])

    put(img, 2, 10, darkwood[0])
    put(img, 3, 10, cedar[4])
    put(img, 4, 10, darkwood[0])
    put(img, 5, 10, cream[3])
    put(img, 6, 10, wood[3])

    put(img, 2, 11, darkwood[0])
    put(img, 3, 11, wood[2])
    put(img, 4, 11, cedar[4])
    put(img, 5, 11, wood[2])
    put(img, 6, 11, wood[2])

    hspan(img, 3, 5, 12, darkwood[0])

    # Lower bark cylinder body (cinched 1px upward at waist x=14..17)
    hspan(img, 7, 13, 9, wood[4])
    put(img, 8, 9, wood[5])
    put(img, 11, 9, wood[3])
    hspan(img, 18, 25, 9, wood[3])
    put(img, 19, 9, wood[4])
    put(img, 26, 9, cedar[4])
    put(img, 27, 9, darkwood[0])

    hspan(img, 7, 13, 10, wood[3])
    put(img, 9, 10, darkwood[3])
    put(img, 12, 10, darkwood[3])
    hspan(img, 18, 24, 10, wood[3])
    put(img, 21, 10, darkwood[3])
    put(img, 24, 10, wood[2])
    put(img, 25, 10, cream[3])
    put(img, 26, 10, cedar[4])
    put(img, 27, 10, darkwood[0])

    hspan(img, 7, 13, 11, wood[2])
    put(img, 10, 11, darkwood[2])
    hspan(img, 18, 24, 11, darkwood[3])
    put(img, 20, 11, wood[2])
    put(img, 25, 11, wood[2])
    put(img, 26, 11, darkwood[2])
    put(img, 27, 11, darkwood[0])

    hspan(img, 6, 13, 12, darkwood[1])
    hspan(img, 18, 24, 12, darkwood[1])
    put(img, 25, 12, darkwood[0])
    put(img, 26, 12, darkwood[0])

    # Bottom outline of lower bark strip on left & right lobes
    draw.line([(6, 13), (13, 13)], fill=darkwood[0])
    draw.line([(18, 13), (24, 13)], fill=darkwood[0])

    # 6. Twine binding around the middle (curving 1px right across front cylinder)
    put(img, 13, 2, straw[0])
    put(img, 14, 2, straw[5])
    put(img, 15, 2, straw[4])
    put(img, 16, 2, straw[0])

    put(img, 14, 3, straw[0])
    put(img, 15, 3, straw[5])
    put(img, 16, 3, straw[4])
    put(img, 17, 3, straw[0])

    for y in range(4, 10):
        put(img, 14, y, straw[0])
        c1 = straw[5] if y <= 5 else (straw[4] if y <= 7 else straw[3])
        c2 = straw[4] if (y % 2 == 1 and y <= 7) else (straw[3] if y <= 6 else straw[2])
        put(img, 15, y, c1)
        put(img, 16, y, c2)
        put(img, 17, y, straw[0])

    put(img, 14, 10, straw[0])
    put(img, 15, 10, straw[3])
    put(img, 16, 10, straw[2])
    put(img, 17, 10, straw[0])

    put(img, 13, 11, straw[0])
    put(img, 14, 11, straw[2])
    put(img, 15, 11, straw[1])
    put(img, 16, 11, straw[0])

    put(img, 14, 12, straw[0])
    put(img, 15, 12, straw[0])

    # Twine knot and two short tied cord tails on upper-front
    put(img, 16, 5, straw[5])
    put(img, 17, 5, straw[4])
    put(img, 18, 4, straw[4])
    put(img, 18, 5, straw[0])
    put(img, 17, 6, straw[3])
    put(img, 18, 6, straw[4])
    put(img, 19, 7, straw[3])
    put(img, 18, 7, straw[0])

    return img


def draw_walnut_half(img: Image.Image, x0: int, y0: int, shade_shift: int = 0) -> None:
    """7x5 halved walnut showing its two-lobed pale wrinkled inside and brown shell cup."""
    wood = C["wood"]
    darkwood = C["darkwood"]
    cedar = C["cedar"]
    cream = C["cream"]
    cha = C["cha"]

    hi = cream[6] if shade_shift == 0 else cream[5]
    lit = cream[5] if shade_shift == 0 else cream[4]
    mid = cream[4] if shade_shift == 0 else cream[3]
    shd = cream[3] if shade_shift == 0 else cream[2]
    wrinkle = cream[1]
    notch = cedar[3]
    septum = cha[2]

    # Row 0: curved upper brown shell rim
    put(img, x0 + 1, y0, wood[1])
    put(img, x0 + 2, y0, cha[3])
    put(img, x0 + 3, y0, cha[2])
    put(img, x0 + 4, y0, cha[3])
    put(img, x0 + 5, y0, darkwood[1])

    # Row 1: upper dual lobes of walnut meat + central notch
    put(img, x0, y0 + 1, wood[1])
    put(img, x0 + 1, y0 + 1, hi)
    put(img, x0 + 2, y0 + 1, lit)
    put(img, x0 + 3, y0 + 1, notch)
    put(img, x0 + 4, y0 + 1, lit)
    put(img, x0 + 5, y0 + 1, mid)
    put(img, x0 + 6, y0 + 1, darkwood[1])

    # Row 2: wrinkled kernel folds around central septum
    put(img, x0, y0 + 2, wood[1])
    put(img, x0 + 1, y0 + 2, lit)
    put(img, x0 + 2, y0 + 2, wrinkle)
    put(img, x0 + 3, y0 + 2, septum)
    put(img, x0 + 4, y0 + 2, wrinkle)
    put(img, x0 + 5, y0 + 2, mid)
    put(img, x0 + 6, y0 + 2, darkwood[1])

    # Row 3: lower dual lobes of walnut meat
    put(img, x0, y0 + 3, darkwood[1])
    put(img, x0 + 1, y0 + 3, mid)
    put(img, x0 + 2, y0 + 3, lit)
    put(img, x0 + 3, y0 + 3, notch)
    put(img, x0 + 4, y0 + 3, mid)
    put(img, x0 + 5, y0 + 3, shd)
    put(img, x0 + 6, y0 + 3, darkwood[0])

    # Row 4: rounded 3D outer shell cup below cut face
    put(img, x0 + 1, y0 + 4, darkwood[1])
    put(img, x0 + 2, y0 + 4, wood[2])
    put(img, x0 + 3, y0 + 4, darkwood[1])
    put(img, x0 + 4, y0 + 4, wood[1])
    put(img, x0 + 5, y0 + 4, darkwood[0])


def draw_split_walnut_dye_hopper() -> Image.Image:
    """32x32: Wooden hopper box with sloped top opening filled with halved walnuts and brown dye stain at spout."""
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = C["wood"]
    darkwood = C["darkwood"]
    cedar = C["cedar"]
    cha = C["cha"]
    steel = C["steel"]
    ink = C["ink"]
    pavement = C["pavement"]
    cream = C["cream"]

    # 1. Grounded opaque contact shadow under legs, frame, and spout drip
    draw.rectangle([3, 28, 28, 29], fill=pavement[0])
    draw.rectangle([4, 27, 27, 28], fill=ink[0])
    hspan(img, 12, 19, 29, ink[0])
    hspan(img, 13, 18, 30, pavement[0])

    # 2. Recessed wooden cross-brace under the tapered hopper belly (y=25..26)
    hspan(img, 7, 24, 25, wood[1])
    hspan(img, 7, 24, 26, wood[0])

    # 3. Sturdy corner posts / legs (x=3..6 on left, x=25..28 on right, y=14..28)
    for y in range(14, 28):
        # Left post (top-left lit)
        put(img, 3, y, wood[0])
        put(img, 4, y, wood[5] if y < 23 else wood[4])
        put(img, 5, y, wood[4] if y < 23 else wood[3])
        put(img, 6, y, wood[1] if y < 24 else wood[0])
        # Right post (shaded)
        put(img, 25, y, wood[1] if y < 24 else wood[0])
        put(img, 26, y, wood[3] if y < 23 else wood[2])
        put(img, 27, y, wood[2] if y < 23 else wood[1])
        put(img, 28, y, wood[0])

    hspan(img, 4, 6, 28, wood[0])
    hspan(img, 25, 27, 28, wood[0])

    # Metal corner rivets on upper posts
    put(img, 4, 16, steel[4])
    put(img, 5, 16, steel[1])
    put(img, 26, 16, steel[3])
    put(img, 27, 16, steel[1])

    # 4. Front face of hopper box: upper wooden plank + tapered funnel belly (x=7..24, y=14..24)
    hspan(img, 4, 27, 14, wood[1])  # shadow under overhanging top rim

    # Plank 1 (y=15..18)
    for x in range(7, 25):
        put(img, x, 15, wood[5] if x < 15 else (wood[4] if x < 21 else wood[3]))
        put(img, x, 16, wood[4] if x < 16 else (wood[3] if x < 22 else wood[2]))
        put(img, x, 17, wood[4] if x < 13 else (wood[3] if x < 20 else wood[2]))
        put(img, x, 18, wood[1])
    put(img, 9, 16, wood[5])
    put(img, 10, 16, wood[5])
    put(img, 19, 17, wood[2])

    # Plank 2 & sloped funnel walls converging toward central spout (y=19..24)
    funnel_rows = [
        (19, 7, 24),
        (20, 7, 24),
        (21, 8, 23),
        (22, 9, 22),
        (23, 10, 21),
        (24, 11, 20),
    ]
    for y, lx, rx in funnel_rows:
        for x in range(lx, rx + 1):
            if y == 21:
                col = wood[1]
            elif y <= 20:
                col = wood[4] if x < 14 else (wood[3] if x < 20 else wood[2])
            else:
                col = wood[3] if x < 15 else wood[2]
            put(img, x, y, col)
        if lx > 7:
            put(img, lx - 1, y, wood[0])
            put(img, rx + 1, y, wood[0])
    hspan(img, 11, 20, 25, wood[0])

    # 5. Sloped top opening of the wooden hopper (y=2..13, flaring from x=4..27 at high back to x=3..28 at lower front)
    # Back rim (high edge of sloped opening)
    hspan(img, 4, 27, 2, wood[0])
    for x in range(6, 26):
        put(img, x, 3, cedar[6] if x < 12 else (cedar[5] if x < 19 else cedar[4]))
        put(img, x, 4, wood[2])

    # Interior dark bed of walnut husks and sloped side hopper boards (x=5..26, y=4..12)
    draw.rectangle([5, 4, 26, 12], fill=darkwood[1])
    for y in range(4, 13):
        # Left side rail & shaded inner hopper cheek
        if y <= 5:
            put(img, 4, y, wood[0])
            put(img, 5, y, cedar[5])
            put(img, 6, y, wood[2])
        else:
            put(img, 3, y, wood[0])
            put(img, 4, y, cedar[5] if y < 10 else cedar[4])
            put(img, 5, y, wood[2])

        # Right side rail & top-left-lit inner sloped hopper board
        if y <= 5:
            put(img, 25, y, wood[4])
            put(img, 26, y, cedar[4])
            put(img, 27, y, wood[0])
        else:
            put(img, 26, y, wood[4])
            put(img, 27, y, cedar[4] if y < 10 else cedar[3])
            put(img, 28, y, wood[0])

    # Dark crushed husk/shell texture in corners & crevices of hopper bed
    for hx, hy, hc in [
        (6, 9, cha[3]), (7, 9, cha[4]), (6, 10, cha[2]), (7, 10, wood[3]),
        (6, 11, darkwood[2]), (7, 11, darkwood[0]),
        (14, 7, cha[3]), (15, 8, darkwood[0]), (15, 9, cha[2]), (15, 10, darkwood[2]),
        (23, 9, cha[4]), (24, 9, cream[4]), (25, 9, cha[2]),
        (23, 10, cream[3]), (24, 10, cha[3]), (25, 10, wood[2]),
        (23, 11, cha[2]), (24, 11, darkwood[2]), (25, 11, darkwood[1]),
    ]:
        put(img, hx, hy, hc)

    # 6. Five distinct halved walnuts heaped inside the opening, showing wrinkled cream insides
    draw_walnut_half(img, 5, 4, shade_shift=0)   # Back-left
    draw_walnut_half(img, 12, 3, shade_shift=0)  # Back-center (heaped 1px higher)
    draw_walnut_half(img, 19, 4, shade_shift=1)  # Back-right
    draw_walnut_half(img, 8, 8, shade_shift=0)   # Front-left
    draw_walnut_half(img, 16, 8, shade_shift=1)  # Front-right

    # Front lip of sloped top opening (y=13, x=3..28) framing the bottom of the walnut heap
    for x in range(5, 27):
        if img.getpixel((x, 12)) == darkwood[1]:
            put(img, x, 12, wood[1])
        put(img, x, 13, cedar[5] if x < 14 else (cedar[4] if x < 21 else cedar[3]))

    # Iron corner brackets on the 4 corners of the hopper top opening
    # Back-left
    put(img, 4, 2, steel[0])
    put(img, 5, 2, steel[0])
    put(img, 4, 3, steel[0])
    put(img, 5, 3, steel[5])
    put(img, 5, 4, steel[3])
    # Back-right
    put(img, 26, 2, steel[0])
    put(img, 27, 2, steel[0])
    put(img, 26, 3, steel[4])
    put(img, 27, 3, steel[0])
    put(img, 26, 4, steel[2])
    # Front-left
    put(img, 3, 12, steel[0])
    put(img, 4, 12, steel[4])
    put(img, 3, 13, steel[0])
    put(img, 4, 13, steel[5])
    put(img, 5, 13, steel[3])
    # Front-right
    put(img, 27, 12, steel[3])
    put(img, 28, 12, steel[0])
    put(img, 26, 13, steel[2])
    put(img, 27, 13, steel[3])
    put(img, 28, 13, steel[0])

    # 7. Lower central spout & brown walnut dye stain (x=11..20, y=20..29)
    # Brown dye staining the hopper wood planks around the spout
    for sx, sy, sc in [
        (12, 21, cha[2]), (11, 22, cha[3]), (12, 22, darkwood[2]),
        (11, 23, cha[2]), (12, 23, darkwood[1]), (12, 24, darkwood[1]),
        (19, 21, darkwood[3]), (19, 22, darkwood[2]), (20, 22, cha[2]),
        (19, 23, darkwood[1]), (20, 23, darkwood[2]), (19, 24, darkwood[1]),
    ]:
        put(img, sx, sy, sc)

    # Protruding wooden spout chute (x=13..18, y=20..26)
    hspan(img, 13, 18, 20, wood[0])
    put(img, 13, 21, wood[0])
    put(img, 14, 21, cedar[5])
    put(img, 15, 21, cedar[4])
    put(img, 16, 21, cedar[4])
    put(img, 17, 21, wood[3])
    put(img, 18, 21, wood[0])

    # Open spout trough walls & dark hollow mouth coated in walnut dye
    for y in (22, 23, 24):
        put(img, 13, y, cedar[4] if y == 22 else (wood[3] if y == 23 else cha[2]))
        put(img, 18, y, wood[2] if y == 22 else darkwood[1])
    hspan(img, 14, 17, 22, darkwood[0])
    put(img, 14, 23, darkwood[0])
    put(img, 15, 23, darkwood[1])
    put(img, 16, 23, cha[1])
    put(img, 17, 23, darkwood[0])

    put(img, 14, 24, darkwood[1])
    put(img, 15, 24, cha[2])
    put(img, 16, 24, cha[1])
    put(img, 17, 24, darkwood[1])

    # Dye-stained lower spout lip, hanging dye drop, and small brown stain puddle below
    put(img, 13, 25, darkwood[0])
    put(img, 14, 25, darkwood[1])
    put(img, 15, 25, cha[4])  # subtle wet dye highlight
    put(img, 16, 25, cha[2])
    put(img, 17, 25, darkwood[1])
    put(img, 18, 25, darkwood[0])

    put(img, 14, 26, darkwood[0])
    put(img, 15, 26, cha[2])
    put(img, 16, 26, darkwood[1])
    put(img, 17, 26, darkwood[0])

    # Dripping dye bead & small stain pool under spout
    put(img, 15, 27, cha[3])
    put(img, 16, 27, darkwood[1])

    put(img, 13, 28, darkwood[1])
    put(img, 14, 28, cha[2])
    put(img, 15, 28, cha[4])
    put(img, 16, 28, cha[2])
    put(img, 17, 28, darkwood[1])
    put(img, 18, 28, darkwood[0])

    put(img, 14, 29, darkwood[0])
    put(img, 15, 29, darkwood[1])
    put(img, 16, 29, darkwood[1])
    put(img, 17, 29, darkwood[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-willow-bark-curls", (32, 16), draw_willow_bark_curls()),
        ("fa-split-walnut-dye-hopper", (32, 32), draw_split_walnut_dye_hopper()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()