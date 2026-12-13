import math
import os
import random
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


ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for ramp in PALETTE.values()
    for c in ramp
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hline(img: Image.Image, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, rgba)


def vline(img: Image.Image, x: int, y0: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, rgba)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, rgba)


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
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_strapped_banquet_platters() -> Image.Image:
    """
    32x16 px in strict 3/4 top-down perspective:
    A stack of four broad oval silver-blue banquet platters standing on edge
    with their four stepped rims clearly exposed across the top plane, resting
    in a woven straw shoe cradle at the base, and bound vertically with two
    leather straps featuring gleaming brass buckles across the front.
    """
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the platter bundle & straw cradle
    hline(img, 5, 26, 15, c("asphalt", 0))
    put(img, 4, 15, c("asphalt", 1))
    put(img, 27, 15, c("asphalt", 1))
    put(img, 3, 14, c("asphalt", 1))
    put(img, 28, 14, c("asphalt", 1))

    # Helper to rasterize a broad super-elliptical oval platter back-to-front
    def draw_platter(cx: float, cy: float, rx: float, ry: float, is_front: bool) -> None:
        inside = set()
        for y in range(h):
            for x in range(w):
                dx = abs(x - cx) / rx
                dy = abs(y - cy) / ry
                if (dx ** 2.2) + (dy ** 2.0) <= 1.0:
                    inside.add((x, y))

        for (x, y) in inside:
            is_border = any(
                (nx, ny) not in inside
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            if is_border:
                # Material-specific dark cool silver-blue outline
                if y >= cy + 1.5 and x > cx:
                    put(img, x, y, c("steel", 0))
                else:
                    put(img, x, y, c("tile", 0))
            else:
                # Rim & body shading with top-left light source
                if not is_front:
                    # Stepped upper rims of rear platters 1..3
                    if x < 12:
                        put(img, x, y, c("coolwhite", 5))
                    elif x < 18:
                        put(img, x, y, c("coolwhite", 4))
                    elif x < 23:
                        put(img, x, y, c("tile", 6))
                    else:
                        put(img, x, y, c("tile", 4))
                else:
                    # Front platter broad raised rim + glazed silver-blue trim
                    if y <= 7:
                        if x < 15:
                            put(img, x, y, c("coolwhite", 5))
                        elif x < 21:
                            put(img, x, y, c("coolwhite", 4))
                        else:
                            put(img, x, y, c("tile", 5))
                    elif y >= 13:
                        if x < 13:
                            put(img, x, y, c("coolwhite", 3))
                        elif x < 21:
                            put(img, x, y, c("tile", 4))
                        else:
                            put(img, x, y, c("tile", 2))
                    else:
                        if x < 8:
                            put(img, x, y, c("coolwhite", 4))
                        elif x < 16:
                            put(img, x, y, c("coolwhite", 3))
                        elif x < 23:
                            put(img, x, y, c("tile", 5))
                        else:
                            put(img, x, y, c("tile", 3))

    # 2. Draw four stacked oval platters stepping forward (y=0, y=2, y=4, y=6)
    draw_platter(15.5, 5.5, 12.0, 5.8, is_front=False)   # Platter 1 (back, top y=0)
    draw_platter(15.5, 7.3, 12.6, 5.6, is_front=False)   # Platter 2 (top y=2)
    draw_platter(15.5, 9.0, 13.2, 5.3, is_front=False)   # Platter 3 (top y=4)
    draw_platter(15.5, 10.3, 13.8, 4.6, is_front=True)   # Platter 4 (front, top y=6)

    # 3. Recessed concave dish well on the front platter (x=6..25, y=8..12)
    for y in range(8, 13):
        for x in range(6, 26):
            dx = abs(x - 15.5) / 9.6
            dy = abs(y - 10.2) / 2.35
            if (dx ** 2.1) + (dy ** 2.0) <= 1.0:
                if y == 8:
                    # Concave inner upper step shadow under top-left light + blue glaze accent
                    put(img, x, y, c("blue", 2) if x < 17 else c("tile", 2))
                elif y == 12:
                    # Lower inner rim lip catching top-left light
                    put(img, x, y, c("coolwhite", 4) if x < 19 else c("tile", 5))
                else:
                    # Concave metallic silver-blue dish center
                    if x < 9:
                        put(img, x, y, c("tile", 3))
                    elif x < 15:
                        put(img, x, y, c("coolwhite", 3))
                    elif x < 20:
                        put(img, x, y, c("tile", 6))
                    else:
                        put(img, x, y, c("tile", 4))

    # Crisp diagonal metallic specular gleam across the front platter well
    for sx, sy in ((13, 9), (14, 9), (14, 10), (15, 10), (15, 11), (16, 11)):
        put(img, sx, sy, c("coolwhite", 5))
    for sx, sy in ((12, 9), (13, 10), (14, 11)):
        put(img, sx, sy, c("white", 6))

    # 4. Low woven straw shoe / cradle cupping the bottom edge (y=12..14)
    hline(img, 4, 27, 14, c("straw", 0))
    for x in range(4, 28):
        weave_hi = ((x % 2) == 0)
        if x < 15:
            put(img, x, 13, c("straw", 5) if weave_hi else c("straw", 3))
        elif x < 23:
            put(img, x, 13, c("straw", 4) if weave_hi else c("straw", 2))
        else:
            put(img, x, 13, c("straw", 2) if weave_hi else c("straw", 1))
    # Upturned woven straw shoe cheeks cradling the left & right platter ends
    put(img, 3, 13, c("straw", 0))
    put(img, 2, 12, c("straw", 0))
    put(img, 3, 12, c("straw", 4))
    put(img, 4, 12, c("straw", 5))
    put(img, 5, 12, c("straw", 3))
    put(img, 6, 12, c("straw", 4))

    put(img, 28, 13, c("straw", 0))
    put(img, 29, 12, c("straw", 0))
    put(img, 28, 12, c("straw", 1))
    put(img, 27, 12, c("straw", 2))
    put(img, 26, 12, c("straw", 3))
    put(img, 25, 12, c("straw", 2))

    # 5. Two vertical wrap-around leather straps with gleaming brass buckles
    for sx in (8, 21):
        # Wrap over the 4 stepped top rims (y=1..5) showing 3D step creases
        for y in range(1, 6):
            put(img, sx, y, c("wood", 0))
            put(img, sx + 2, y, c("wood", 0))
            if y in (1, 3, 5):
                put(img, sx + 1, y, c("floorwood", 5))
            else:
                put(img, sx + 1, y, c("floorwood", 2))

        # Front vertical strap run (y=6..14)
        for y in range(6, 15):
            put(img, sx, y, c("floorwood", 0))
            put(img, sx + 2, y, c("wood", 0))
            if y == 6:
                put(img, sx + 1, y, c("floorwood", 4))
            elif y == 7:
                put(img, sx + 1, y, c("floorwood", 3))
            elif y in (11, 12):
                put(img, sx + 1, y, c("floorwood", 2))
            elif y == 13:
                put(img, sx + 1, y, c("floorwood", 1))
            elif y == 14:
                put(img, sx + 1, y, c("wood", 0))

        # 3x3 gleaming brass buckle on the front face (y=8..10)
        put(img, sx, 8, c("yellow", 5))
        put(img, sx + 1, 8, c("yellow", 5))
        put(img, sx + 2, 8, c("yellow", 3))

        put(img, sx, 9, c("yellow", 4))
        put(img, sx + 1, 9, c("floorwood", 0))  # dark leather center inside buckle frame
        put(img, sx + 2, 9, c("yellow", 2))

        put(img, sx, 10, c("yellow", 4))
        put(img, sx + 1, 10, c("yellow", 5))    # bright buckle tongue pin
        put(img, sx + 2, 10, c("yellow", 1))

        # Subtle buckle cast shadow at y=11
        put(img, sx + 1, 11, c("yellow", 0))

    return img


def draw_brass_speaking_tube() -> Image.Image:
    """
    32x32 px in strict 3/4 top-down perspective:
    A straight vertical machined brass speaking pipe fixed with two steel
    mounting brackets to a thick 3D oak wooden wall plank rising from a low
    oak plinth foot, ending at the top in an upward-tilted flared brass bell
    mouthpiece with an open circular hinged brass cap on the upper-right rim.
    """
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(42)

    # 1. Ground contact shadow under the low oak foot
    hline(img, 5, 24, 30, c("asphalt", 0))
    put(img, 4, 30, c("asphalt", 1))
    put(img, 25, 30, c("asphalt", 1))
    put(img, 26, 29, c("asphalt", 1))

    # 2. Thick 3D Wooden Wall Plank (x=5..23, y=2..24)
    # Top plane of wooden wall timber (y=2..6, clearly visible 3/4 top surface)
    hline(img, 6, 22, 2, c("wood", 0))
    for y in range(3, 6):
        put(img, 5, y, c("wood", 0))
        for x in range(6, 22):
            if x in (11, 17):
                put(img, x, y, c("wood", 4))  # plank join seams across top plane
            elif x < 12:
                put(img, x, y, c("cedar", 5))
            elif x < 18:
                put(img, x, y, c("cedar", 4))
            else:
                put(img, x, y, c("wood", 6))
        put(img, 22, y, c("wood", 3))
        put(img, 23, y, c("wood", 0))

    # Crisp front-top bevel edge of the wooden wall plank (y=6)
    put(img, 5, 6, c("wood", 0))
    for x in range(6, 22):
        if x in (11, 17):
            put(img, x, 6, c("wood", 5))
        elif x < 14:
            put(img, x, 6, c("cedar", 6))
        elif x < 19:
            put(img, x, 6, c("cedar", 5))
        else:
            put(img, x, 6, c("wood", 6))
    put(img, 22, 6, c("wood", 2))
    put(img, 23, 6, c("wood", 0))

    # Front vertical face (x=6..20, y=7..24) + right thickness face (x=21..23)
    for y in range(7, 25):
        put(img, 5, y, c("wood", 0))
        for x in range(6, 21):
            if x in (11, 17):
                put(img, x, y, c("wood", 1))  # vertical tongue-and-groove plank seams
            else:
                grain = rng.randint(0, 4)
                if x < 11:
                    shade = 6 if (y < 12 and grain == 0) else (4 if grain == 1 else 5)
                elif x < 17:
                    shade = 5 if (y < 11 and grain == 0) else (3 if grain == 1 else 4)
                else:
                    shade = 4 if (y < 11 and grain == 0) else (2 if grain == 1 else 3)
                put(img, x, y, c("wood", shade))
        put(img, 21, y, c("wood", 2))
        put(img, 22, y, c("wood", 2) if y < 14 else c("wood", 1))
        put(img, 23, y, c("wood", 0))

    # Iron corner wall-mounting bolts on the wooden backboard
    for bx, by in ((7, 8), (19, 8), (7, 23), (19, 23)):
        put(img, bx, by, c("steel", 1))
        put(img, bx, by - 1, c("steel", 4))

    # 3. Low Oak Plinth / Foot jutting forward at the base (x=3..25, y=24..29)
    # Top shelf plane of oak foot (y=24..26)
    hline(img, 4, 5, 24, c("wood", 0))
    hline(img, 6, 21, 24, c("wood", 2))
    hline(img, 22, 24, 24, c("wood", 0))

    for y in (25, 26):
        put(img, 3, y, c("wood", 0))
        for x in range(4, 24):
            if y == 25:
                col = c("cedar", 5) if x < 11 else (c("wood", 6) if x < 19 else c("wood", 5))
            else:
                col = c("cedar", 6) if x < 12 else (c("cedar", 4) if x < 19 else c("wood", 4))
            put(img, x, y, col)
        put(img, 24, y, c("wood", 1))
        put(img, 25, y, c("wood", 0))

    # Front & right vertical faces of oak foot (y=27..29)
    for y in (27, 28):
        put(img, 3, y, c("wood", 0))
        for x in range(4, 23):
            if y == 27:
                put(img, x, y, c("wood", 4) if x < 14 else c("wood", 3))
            else:
                put(img, x, y, c("wood", 3) if x < 13 else c("wood", 2))
        put(img, 23, y, c("wood", 2))
        put(img, 24, y, c("wood", 1))
        put(img, 25, y, c("wood", 0))
    hline(img, 4, 24, 29, c("wood", 0))

    # 4. Cast shadows of bell & vertical pipe onto the wooden plank & oak foot
    for y in range(11, 15):
        for x in range(10, 21):
            if x not in (11, 17):
                put(img, x, y, c("wood", 2) if x < 16 else c("wood", 1))
    for y in range(14, 25):
        put(img, 17, y, c("wood", 1))
        put(img, 18, y, c("wood", 2))
    hline(img, 16, 19, 25, c("wood", 3))

    # 5. Bolted Brass Base Flange on the oak foot top plane (x=9..18, y=24..26)
    hline(img, 10, 17, 24, c("yellow", 0))
    put(img, 9, 25, c("yellow", 0))
    put(img, 10, 25, c("yellow", 4))
    put(img, 11, 25, c("yellow", 5))
    put(img, 12, 25, c("yellow", 5))
    put(img, 13, 25, c("yellow", 4))
    put(img, 14, 25, c("yellow", 3))
    put(img, 15, 25, c("orange", 2))
    put(img, 16, 25, c("orange", 2))
    put(img, 17, 25, c("orange", 1))
    put(img, 18, 25, c("orange", 0))
    hline(img, 10, 14, 26, c("yellow", 0))
    hline(img, 15, 17, 26, c("orange", 0))

    # 6. Straight Vertical Brass Pipe (x=11..16, y=13..25)
    for y in range(13, 26):
        put(img, 11, y, c("yellow", 0))
        put(img, 12, y, c("yellow", 3))
        put(img, 13, y, c("yellow", 5))
        put(img, 14, y, c("yellow", 4))
        put(img, 15, y, c("orange", 2))
        put(img, 16, y, c("orange", 0))

    # 7. Two Steel Mounting Brackets clamping the vertical pipe to the plank
    for by in (15, 20):
        # Left mounting ear with screw head
        put(img, 7, by, c("steel", 0))
        hline(img, 8, 10, by, c("steel", 4))
        put(img, 7, by + 1, c("steel", 0))
        put(img, 8, by + 1, c("steel", 6))  # bright screw head
        hline(img, 9, 10, by + 1, c("steel", 3))
        hline(img, 7, 10, by + 2, c("steel", 0))

        # Right mounting ear with screw head
        hline(img, 17, 19, by, c("steel", 3))
        put(img, 20, by, c("steel", 0))
        hline(img, 17, 18, by + 1, c("steel", 2))
        put(img, 19, by + 1, c("steel", 5))  # screw head
        put(img, 20, by + 1, c("steel", 0))
        hline(img, 17, 20, by + 2, c("steel", 0))

        # Center curved clamp band arching 1px upward over the cylindrical pipe
        put(img, 11, by - 1, c("steel", 0))
        put(img, 12, by - 1, c("steel", 5))
        put(img, 13, by - 1, c("steel", 5))
        put(img, 14, by - 1, c("steel", 4))
        put(img, 15, by - 1, c("steel", 2))
        put(img, 16, by - 1, c("steel", 0))

        put(img, 11, by, c("steel", 1))
        put(img, 12, by, c("steel", 5))
        put(img, 13, by, c("steel", 6))
        put(img, 14, by, c("steel", 4))
        put(img, 15, by, c("steel", 2))
        put(img, 16, by, c("steel", 0))

        hline(img, 11, 16, by + 1, c("steel", 0))

        # 1px bracket shadow cast onto the brass pipe below
        put(img, 12, by + 2, c("yellow", 2))
        put(img, 13, by + 2, c("yellow", 3))
        put(img, 14, by + 2, c("yellow", 2))
        put(img, 15, by + 2, c("orange", 1))

    # 8. Flared Brass Bell Mouthpiece at top of pipe (x=7..20, y=5..13)
    # Machined neck collar ring (y=13)
    put(img, 10, 13, c("yellow", 0))
    put(img, 11, 13, c("yellow", 4))
    put(img, 12, 13, c("yellow", 5))
    put(img, 13, 13, c("yellow", 5))
    put(img, 14, 13, c("yellow", 3))
    put(img, 15, 13, c("orange", 2))
    put(img, 16, 13, c("orange", 1))
    put(img, 17, 13, c("orange", 0))

    # Conical flared under-bowl (y=11..12)
    put(img, 9, 12, c("yellow", 0))
    hline(img, 10, 11, 12, c("yellow", 4))
    put(img, 12, 12, c("yellow", 5))
    hline(img, 13, 14, 12, c("yellow", 3))
    hline(img, 15, 16, 12, c("orange", 2))
    put(img, 17, 12, c("orange", 1))
    put(img, 18, 12, c("orange", 0))

    put(img, 8, 11, c("yellow", 0))
    hline(img, 9, 10, 11, c("yellow", 4))
    hline(img, 11, 12, 11, c("yellow", 5))
    hline(img, 13, 14, 11, c("yellow", 3))
    hline(img, 15, 16, 11, c("orange", 2))
    hline(img, 17, 18, 11, c("orange", 1))
    put(img, 19, 11, c("orange", 0))

    # Tilted 3/4 oval rolled brass mouth rim & deep hollow acoustic bore (y=5..10)
    hline(img, 10, 17, 5, c("yellow", 0))

    hline(img, 8, 9, 6, c("yellow", 0))
    hline(img, 10, 13, 6, c("yellow", 5))
    hline(img, 14, 16, 6, c("yellow", 4))
    put(img, 17, 6, c("yellow", 3))
    hline(img, 18, 19, 6, c("yellow", 0))

    put(img, 7, 7, c("yellow", 0))
    hline(img, 8, 9, 7, c("yellow", 5))
    hline(img, 10, 11, 7, c("orange", 1))
    hline(img, 12, 15, 7, c("ink", 0))       # deep dark acoustic mouth interior
    hline(img, 16, 17, 7, c("orange", 1))
    hline(img, 18, 19, 7, c("yellow", 3))
    put(img, 20, 7, c("orange", 0))

    put(img, 7, 8, c("yellow", 0))
    put(img, 8, 8, c("yellow", 5))
    put(img, 9, 8, c("yellow", 3))
    put(img, 10, 8, c("orange", 0))
    hline(img, 11, 15, 8, c("ink", 0))       # deep dark acoustic bore throat
    hline(img, 16, 17, 8, c("orange", 1))
    put(img, 18, 8, c("yellow", 2))
    put(img, 19, 8, c("yellow", 3))
    put(img, 20, 8, c("orange", 0))

    put(img, 7, 9, c("yellow", 0))
    hline(img, 8, 9, 9, c("yellow", 4))
    hline(img, 10, 11, 9, c("yellow", 5))
    hline(img, 12, 15, 9, c("orange", 0))
    hline(img, 16, 17, 9, c("yellow", 4))
    put(img, 18, 9, c("yellow", 3))
    put(img, 19, 9, c("orange", 2))
    put(img, 20, 9, c("orange", 0))

    hline(img, 8, 9, 10, c("yellow", 0))
    hline(img, 10, 13, 10, c("yellow", 5))
    hline(img, 14, 16, 10, c("yellow", 4))
    hline(img, 17, 18, 10, c("orange", 2))
    put(img, 19, 10, c("orange", 0))

    # 9. Mechanical Hinge & Flipped-Open Circular Brass Cap (x=19..28, y=3..8)
    # Hinge knuckle & bright pivot pin attaching cap to upper-right bell rim
    put(img, 19, 6, c("steel", 2))
    put(img, 20, 6, c("steel", 6))
    put(img, 20, 7, c("steel", 1))
    put(img, 21, 7, c("steel", 3))

    # Open circular domed brass lid with lift-tab projecting cleanly to the right
    hline(img, 23, 26, 3, c("yellow", 0))

    put(img, 22, 4, c("yellow", 0))
    hline(img, 23, 25, 4, c("yellow", 5))
    put(img, 26, 4, c("yellow", 4))
    put(img, 27, 4, c("yellow", 0))
    put(img, 28, 4, c("yellow", 5))          # brass lift-tab / finial tip

    put(img, 21, 5, c("yellow", 0))
    hline(img, 22, 24, 5, c("yellow", 5))
    hline(img, 25, 26, 5, c("yellow", 4))
    put(img, 27, 5, c("yellow", 3))
    put(img, 28, 5, c("orange", 0))

    put(img, 21, 6, c("steel", 2))
    hline(img, 22, 23, 6, c("yellow", 4))
    hline(img, 24, 25, 6, c("yellow", 3))
    hline(img, 26, 27, 6, c("orange", 2))
    put(img, 28, 6, c("orange", 0))

    put(img, 22, 7, c("yellow", 0))
    hline(img, 23, 24, 7, c("orange", 2))
    hline(img, 25, 26, 7, c("orange", 1))
    put(img, 27, 7, c("orange", 0))

    hline(img, 23, 26, 8, c("orange", 0))

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-strapped-banquet-platters", (32, 16), draw_strapped_banquet_platters()),
        ("fa-brass-speaking-tube", (32, 32), draw_brass_speaking_tube()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()