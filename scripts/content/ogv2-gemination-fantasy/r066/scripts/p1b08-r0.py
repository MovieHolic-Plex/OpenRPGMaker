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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        pset(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        pset(img, x, y, color)


def rect_fill(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_hound_puppy_scale() -> Image.Image:
    """32x32: Empty wicker puppy basket across a squat iron scale,
    shallow oval opening above a large cream dial and two wide wooden feet."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = PAL["wood"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Contact shadow beneath the two wide wooden feet and low scale belly
    hline(img, 3, 13, 29, pave[0])
    hline(img, 4, 12, 30, pave[0])
    hline(img, 5, 11, 29, asph[0])

    hline(img, 18, 28, 29, pave[0])
    hline(img, 19, 27, 30, pave[0])
    hline(img, 20, 26, 29, asph[0])

    hline(img, 12, 19, 28, pave[0])
    hline(img, 13, 18, 29, pave[0])
    hline(img, 14, 17, 28, asph[0])

    # 2. Two wide wooden feet (3/4 view with distinct top plane and front wood grain)
    # Left wide wooden foot: x=3..12, y=25..29
    hline(img, 4, 11, 25, wood[0])
    hline(img, 5, 8, 25, wood[5])
    hline(img, 9, 10, 25, wood[4])
    pset(img, 4, 25, wood[0])
    pset(img, 11, 25, wood[0])

    pset(img, 3, 26, wood[0])
    hline(img, 4, 7, 26, wood[6])
    hline(img, 8, 10, 26, wood[5])
    pset(img, 11, 26, wood[3])
    pset(img, 12, 26, wood[0])

    pset(img, 3, 27, wood[0])
    hline(img, 4, 6, 27, wood[4])
    hline(img, 7, 8, 27, wood[3])
    hline(img, 9, 10, 27, wood[4])
    pset(img, 11, 27, wood[2])
    pset(img, 12, 27, wood[0])

    pset(img, 3, 28, wood[0])
    hline(img, 4, 5, 28, wood[3])
    hline(img, 6, 9, 28, wood[2])
    hline(img, 10, 11, 28, wood[1])
    pset(img, 12, 28, wood[0])

    hline(img, 4, 11, 29, wood[0])

    # Right wide wooden foot: x=19..28, y=25..29
    hline(img, 20, 27, 25, wood[0])
    hline(img, 21, 24, 25, wood[4])
    hline(img, 25, 26, 25, wood[3])
    pset(img, 20, 25, wood[0])
    pset(img, 27, 25, wood[0])

    pset(img, 19, 26, wood[0])
    hline(img, 20, 23, 26, wood[5])
    hline(img, 24, 26, 26, wood[4])
    pset(img, 27, 26, wood[2])
    pset(img, 28, 26, wood[0])

    pset(img, 19, 27, wood[0])
    hline(img, 20, 22, 27, wood[3])
    hline(img, 23, 25, 27, wood[2])
    hline(img, 26, 27, 27, wood[1])
    pset(img, 28, 27, wood[0])

    pset(img, 19, 28, wood[0])
    hline(img, 20, 22, 28, wood[2])
    hline(img, 23, 27, 28, wood[1])
    pset(img, 28, 28, wood[0])

    hline(img, 20, 27, 29, wood[0])

    # 3. Squat iron scale cradle & cast-iron housing (x=6..25, y=15..26)
    # Top iron cradle arms under basket
    pset(img, 5, 15, steel[0])
    hline(img, 6, 10, 15, steel[4])
    hline(img, 11, 20, 15, steel[2])
    hline(img, 21, 25, 15, steel[3])
    pset(img, 26, 15, steel[0])

    # Top shoulder ledge of squat iron body
    pset(img, 6, 16, steel[0])
    hline(img, 7, 11, 16, steel[5])
    hline(img, 12, 19, 16, steel[4])
    hline(img, 20, 24, 16, steel[3])
    pset(img, 25, 16, steel[0])

    # Front squat iron body
    for y in range(17, 26):
        pset(img, 6, y, steel[0])
        pset(img, 7, y, steel[4] if y < 23 else steel[3])
        for x in range(8, 24):
            if x < 12:
                c = steel[3] if y < 21 else steel[2]
            elif x < 20:
                c = steel[2]
            else:
                c = steel[2] if y < 20 else steel[1]
            pset(img, x, y, c)
        pset(img, 24, y, steel[1])
        pset(img, 25, y, steel[0])

    # Corner iron rivets
    pset(img, 8, 18, steel[6])
    pset(img, 8, 24, steel[5])
    pset(img, 23, 18, steel[4])
    pset(img, 23, 24, steel[3])

    # Bottom edge of iron housing resting onto the wooden feet
    hline(img, 7, 24, 26, steel[0])

    # 4. Large cream dial on front of iron scale (centered cx=15.5, cy=21.5)
    cx_d, cy_d = 15.5, 21.5
    for y in range(16, 28):
        for x in range(10, 22):
            dx = x - cx_d
            dy = y - cy_d
            r_sq = dx * dx + dy * dy
            if r_sq <= 33.5:
                if r_sq > 25.2:
                    pset(img, x, y, steel[0])
                elif r_sq > 18.2:
                    # Raised metallic bezel shaded top-left to bottom-right
                    if dx + dy < -1.5:
                        pset(img, x, y, steel[5])
                    elif dx + dy > 1.5:
                        pset(img, x, y, steel[1])
                    else:
                        pset(img, x, y, steel[3])
                else:
                    # Large cream dial face
                    if dy < -2.2 or (dx < -2.2 and dy < 0):
                        pset(img, x, y, cream[3])
                    elif dx + dy > 1.2:
                        pset(img, x, y, cream[6])
                    elif dx + dy > -1.2:
                        pset(img, x, y, cream[5])
                    else:
                        pset(img, x, y, cream[4])

    # Dial tick marks around inner perimeter
    for tx, ty, tc in [
        (15, 18, cream[0]),
        (16, 18, cream[0]),
        (13, 19, cream[1]),
        (18, 19, cream[1]),
        (12, 21, cream[0]),
        (19, 21, cream[0]),
        (12, 22, cream[1]),
        (19, 22, cream[1]),
        (13, 24, cream[1]),
        (18, 24, cream[1]),
    ]:
        pset(img, tx, ty, tc)

    # Dial center hub and pointer needle (resting near zero since basket is empty)
    pset(img, 15, 22, ink[0])
    pset(img, 16, 22, steel[2])
    pset(img, 15, 21, red[1])
    pset(img, 14, 20, red[1])
    pset(img, 14, 19, red[2])

    # 5. Empty wicker puppy basket sitting across the scale (y=2..15, x=1..30)
    # Braided wicker side loop handles
    for hy in range(6, 10):
        pset(img, 1, hy, straw[0])
        pset(img, 2, hy, straw[5] if hy < 8 else straw[3])
        pset(img, 29, hy, straw[2] if hy < 8 else straw[1])
        pset(img, 30, hy, straw[0])
    pset(img, 2, 5, straw[0])
    pset(img, 2, 10, straw[0])
    pset(img, 29, 5, straw[0])
    pset(img, 29, 10, straw[0])

    # Basket exterior woven front/side wall (y=8..15), tapering cleanly into scale cradle
    for y in range(8, 16):
        t = max(0.0, (y - 9) / 6.0)
        x_left = int(round(3 + 3.0 * t))
        x_right = int(round(28 - 3.0 * t))
        if y == 15:
            hline(img, x_left, x_right, y, straw[0])
            continue
        pset(img, x_left, y, straw[0])
        pset(img, x_right, y, straw[0])
        for x in range(x_left + 1, x_right):
            # Wicker basketweave alternating horizontal/vertical plaits
            weave_hi = ((x // 2) + y) % 2 == 0
            u = (x - x_left) / max(1, (x_right - x_left))
            if u < 0.32:
                c = straw[4] if weave_hi else cedar[4]
                if (x + y) % 4 == 0:
                    c = straw[5]
            elif u < 0.68:
                c = straw[3] if weave_hi else cedar[3]
                if not weave_hi and x % 2 == 0:
                    c = straw[2]
            else:
                c = straw[2] if weave_hi else cedar[2]
                if not weave_hi and x % 2 == 1:
                    c = straw[1]
            # Under-rim shadow crease
            if y == 11 or (y == 10 and (x < 7 or x > 24)):
                c = cedar[2] if u < 0.5 else straw[1]
            pset(img, x, y, c)

    # Shallow oval opening & thick braided wicker rim in 3/4 view (y=2..11, x=2..29)
    cx_b, cy_b = 15.5, 6.4
    rx_out, ry_out = 13.6, 4.4
    rx_in, ry_in = 11.0, 2.7
    for y in range(2, 12):
        for x in range(2, 30):
            dx = x - cx_b
            dy = y - cy_b
            d_out = (dx / rx_out) ** 2 + (dy / ry_out) ** 2
            d_in = (dx / rx_in) ** 2 + ((dy - 0.15) / ry_in) ** 2
            if d_out <= 1.0:
                if d_in <= 1.0:
                    # Empty shallow interior of wicker puppy basket
                    # Top-left/back inner wall sits in overhang shadow; right/lower floor catches light
                    if dy < -1.4:
                        pset(img, x, y, straw[0])
                    elif dy < -0.3 or dx < -5.0:
                        weave = ((x // 2) + y) % 2 == 0
                        pset(img, x, y, cedar[2] if weave else straw[1])
                    else:
                        # Visible flat woven floor of empty shallow basket
                        weave = ((x // 2) + y) % 2 == 0
                        if dx > 1.5 and dy > 0.2:
                            pset(img, x, y, straw[4] if weave else cedar[4])
                        else:
                            pset(img, x, y, straw[3] if weave else cedar[3])
                else:
                    # Rolled braided wicker rim around the oval opening
                    # Outer contour outline on upper/side perimeter; dark crease on lower front lip edge
                    d_edge = (dx / (rx_out - 0.95)) ** 2 + (dy / (ry_out - 0.85)) ** 2
                    if d_edge > 1.0 and dy <= 1.2:
                        pset(img, x, y, straw[0])
                    elif d_edge > 1.05 and dy > 1.2:
                        pset(img, x, y, cedar[1] if dx < 0 else straw[0])
                    else:
                        # Braided twist pattern along the rolled rim
                        braid = (x + y) % 3
                        if dy < 0 and dx < 4:
                            c = straw[5] if braid != 0 else cedar[5]
                        elif dy >= 0 and dx < 5:
                            c = straw[5] if braid == 1 else (straw[4] if braid == 2 else cedar[4])
                        elif dx < 9:
                            c = straw[4] if braid != 0 else cedar[3]
                        else:
                            c = straw[3] if braid != 0 else cedar[2]
                        pset(img, x, y, c)

    return img


def draw_lodge_saddlebag_stool() -> Image.Image:
    """32x32: Low riding stool with dipped chestnut leather seat and two broad
    saddle pockets whose triangular flaps hang outside its splayed legs."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cha = PAL["cha"]
    fwood = PAL["floorwood"]
    wood = PAL["wood"]
    soil = PAL["soil"]
    yellow = PAL["yellow"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Ground contact shadows under the four splayed legs and stool center
    hline(img, 9, 13, 25, pave[0])
    hline(img, 18, 22, 25, pave[0])
    hline(img, 5, 11, 28, pave[0])
    hline(img, 6, 10, 29, pave[0])
    hline(img, 6, 9, 28, asph[0])

    hline(img, 20, 26, 28, pave[0])
    hline(img, 21, 25, 29, pave[0])
    hline(img, 22, 25, 28, asph[0])

    hline(img, 11, 20, 27, pave[0])
    hline(img, 12, 19, 28, pave[0])

    # 2. Rear splayed wooden legs & rear stretcher (darker oak behind front frame)
    for y in range(14, 26):
        t = (y - 14) / 11.0
        lx = int(round(12.2 - 1.8 * t))
        rx = int(round(18.8 + 1.8 * t))
        pset(img, lx - 1, y, wood[0])
        pset(img, lx, y, soil[2] if y < 22 else wood[2])
        pset(img, lx + 1, y, wood[0])

        pset(img, rx - 1, y, wood[0])
        pset(img, rx, y, wood[2] if y < 21 else wood[1])
        pset(img, rx + 1, y, wood[0])
    hline(img, 9, 11, 25, wood[0])
    hline(img, 20, 22, 25, wood[0])
    # Rear crossbar
    hline(img, 11, 20, 19, wood[0])
    hline(img, 11, 20, 20, wood[2])

    # Under-seat wooden support rails
    hline(img, 8, 23, 14, wood[0])
    hline(img, 9, 22, 15, soil[2])
    hline(img, 9, 22, 16, wood[0])

    # 3. Front splayed wooden legs & front stretcher rung
    for y in range(14, 29):
        t = (y - 14) / 14.0
        lx = int(round(10.2 - 3.2 * t))
        rx = int(round(20.8 + 3.2 * t))
        if y == 28:
            hline(img, lx - 1, lx + 1, y, wood[0])
            hline(img, rx - 1, rx + 1, y, wood[0])
        else:
            # Left splayed leg (lit on left outer edge)
            pset(img, lx - 1, y, wood[0])
            pset(img, lx, y, soil[5])
            pset(img, lx + 1, y, soil[3])
            pset(img, lx + 2, y, wood[0])

            # Right splayed leg (lit on inner-left edge, shaded on outer-right)
            pset(img, rx - 2, y, wood[0])
            pset(img, rx - 1, y, soil[4])
            pset(img, rx, y, soil[2])
            pset(img, rx + 1, y, wood[0])

    # Sturdy front wooden stretcher connecting the front splayed legs
    hline(img, 9, 22, 21, wood[0])
    for x in range(9, 23):
        c = soil[4] if x < 15 else (soil[3] if x < 19 else soil[2])
        pset(img, x, 22, c)
    pset(img, 8, 22, wood[0])
    pset(img, 23, 22, wood[0])
    hline(img, 9, 22, 23, wood[0])

    # 4. Dipped chestnut leather seat in 3/4 view (x=6..25, y=5..16)
    # Concave curve dips 3px deeper in center than at raised left/right saddle bolsters
    for x in range(6, 26):
        u = abs(x - 15.5) / 9.5
        dip = int(round(3.0 * (1.0 - u * u)))
        y_back = 5 + dip
        y_front = 11 + dip
        y_bot = y_front + 2

        if x in (6, 25):
            vline(img, x, y_back, y_bot - 1, cha[0])
            continue

        pset(img, x, y_back, cha[0])
        for y in range(y_back + 1, y_front + 1):
            # Concave saddle shading: left bolster high & lit, left inner slope shaded,
            # right inner upward slope brightly catching top-left light
            if x <= 8:
                c = fwood[5] if y <= y_back + 2 else fwood[4]
            elif x <= 13:
                c = fwood[2] if x >= 10 else fwood[3]
                if y == y_front:
                    c = fwood[3]
            elif x <= 16:
                c = fwood[3] if y < y_front else fwood[4]
            elif x <= 21:
                c = fwood[5] if y < y_front else fwood[4]
                if 18 <= x <= 20 and y_back + 2 <= y <= y_back + 3:
                    c = cha[7]
            else:
                c = fwood[4] if x == 22 else fwood[3]
            pset(img, x, y, c)

        # Stitch dots along front leather welt
        if x % 3 == 1 and 8 <= x <= 23:
            pset(img, x, y_front, cha[6])

        # Front dipped thickness of leather sling
        pset(img, x, y_front + 1, fwood[2] if x < 17 else cha[2])
        pset(img, x, y_bot, cha[0])

    # Connecting leather saddle-straps draping outward from seat bolsters to pockets
    for x in range(3, 8):
        pset(img, x, 7, cha[0])
        pset(img, x, 8, fwood[5] if x < 6 else fwood[4])
    for x in range(24, 29):
        pset(img, x, 7, cha[0])
        pset(img, x, 8, fwood[4] if x < 26 else fwood[3])

    # 5. Two broad saddle pockets hanging outside the splayed legs, with triangular flaps
    def draw_saddle_pocket(x0: int, is_left: bool) -> None:
        # Pocket spans 7px wide: x0..x0+6 (left: 1..7 center 4; right: 24..30 center 27)
        xc = x0 + 3
        x1 = x0 + 6

        # Lower broad leather pouch body (y=9..21, rounded bottom y=22)
        for y in range(9, 22):
            pset(img, x0, y, cha[0])
            pset(img, x1, y, cha[0])
            for x in range(x0 + 1, x1):
                if is_left:
                    c = fwood[3] if x <= xc - 1 else (cha[3] if x <= xc + 1 else cha[2])
                else:
                    c = cha[3] if x <= xc - 1 else (cha[2] if x <= xc + 1 else cha[1])
                if y >= 20:
                    c = cha[2] if is_left and x < xc else cha[1]
                pset(img, x, y, c)
        hline(img, x0 + 1, x1 - 1, 22, cha[0])
        pset(img, x0 + 1, 21, cha[0])
        pset(img, x1 - 1, 21, cha[0])

        # Cast shadow on pouch directly underneath the triangular V-flap
        pset(img, x0 + 1, 13, cha[0])
        pset(img, x1 - 1, 13, cha[0])
        pset(img, x0 + 1, 14, cha[1])
        pset(img, x1 - 1, 14, cha[1])
        pset(img, x0 + 2, 15, cha[0])
        pset(img, x1 - 2, 15, cha[0])
        pset(img, x0 + 2, 16, cha[1])
        pset(img, x1 - 2, 16, cha[1])
        pset(img, xc - 1, 17, cha[0])
        pset(img, xc + 1, 17, cha[0])
        pset(img, xc, 18, cha[0])

        # Vertical billet strap and brass buckle below flap point
        pset(img, xc, 18, cha[1])
        pset(img, xc, 19, yellow[5] if is_left else yellow[4])
        pset(img, xc, 20, yellow[2] if is_left else yellow[1])
        pset(img, xc, 21, cha[1])

        # Triangular leather flap hanging down front of pocket (y=8..17, V-tip at xc, 17)
        hline(img, x0 + 1, x1 - 1, 8, cha[0])
        # Flap width steps: y=9..12 (width 7: x0..x1), y=13..14 (width 5), y=15..16 (width 3), y=17 (tip xc)
        flap_rows = [
            (9, x0, x1),
            (10, x0, x1),
            (11, x0, x1),
            (12, x0, x1),
            (13, x0 + 1, x1 - 1),
            (14, x0 + 1, x1 - 1),
            (15, x0 + 2, x1 - 2),
            (16, x0 + 2, x1 - 2),
            (17, xc, xc),
        ]
        for y, fl, fr in flap_rows:
            if fl == fr:
                pset(img, fl, y, cha[0])
            else:
                pset(img, fl, y, cha[0])
                pset(img, fr, y, cha[0])
                for x in range(fl + 1, fr):
                    if is_left:
                        if y <= 10:
                            c = cha[6] if x <= xc else fwood[5]
                        elif x < xc:
                            c = fwood[5]
                        elif x == xc:
                            c = fwood[4]
                        else:
                            c = fwood[3]
                    else:
                        if y <= 10:
                            c = fwood[5] if x <= xc else fwood[4]
                        elif x < xc:
                            c = fwood[4]
                        elif x == xc:
                            c = fwood[3]
                        else:
                            c = cha[3]
                    pset(img, x, y, c)
        # Bright leather tip pixel just inside the triangular apex
        pset(img, xc, 16, cha[6] if is_left else fwood[4])

    draw_saddle_pocket(1, is_left=True)
    draw_saddle_pocket(24, is_left=False)

    return img


def draw_maple_syrup_canteen() -> Image.Image:
    """32x32: Flattened amber glass jug standing on a broad heel, with five blunt
    maple-leaf lobes around its shoulders and a short open neck above the center."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    orange = PAL["orange"]
    yellow = PAL["yellow"]
    fwood = PAL["floorwood"]
    cream = PAL["cream"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # Centered at x=15 (spans x=2..28 across lobes, broad heel x=5..25)
    # 1. Soft opaque ground contact shadow under broad heel
    hline(img, 5, 25, 29, pave[0])
    hline(img, 7, 23, 30, pave[0])
    hline(img, 7, 23, 29, asph[0])

    # 2. Broad glass heel at base (x=5..25, y=25..29)
    # Top shelf of broad heel flaring outward from waist
    pset(img, 5, 25, fwood[0])
    hline(img, 6, 10, 25, orange[5])
    hline(img, 11, 16, 25, orange[4])
    hline(img, 17, 21, 25, orange[3])
    hline(img, 22, 24, 25, orange[2])
    pset(img, 25, 25, fwood[0])

    # Thick molded glass heel front & refracted golden base caustic
    for y in (26, 27):
        pset(img, 5, y, fwood[0])
        for x in range(6, 25):
            if y == 26:
                c = orange[3] if x < 12 else (orange[2] if x < 19 else orange[1])
            else:
                if 8 <= x <= 14:
                    c = yellow[4]
                elif 15 <= x <= 18:
                    c = orange[4]
                elif x < 8:
                    c = orange[2]
                else:
                    c = orange[1] if x < 22 else orange[0]
            pset(img, x, y, c)
        pset(img, 25, y, fwood[0])

    pset(img, 5, 28, fwood[0])
    pset(img, 6, 28, fwood[0])
    hline(img, 7, 15, 28, orange[2])
    hline(img, 16, 23, 28, orange[1])
    pset(img, 24, 28, fwood[0])
    pset(img, 25, 28, fwood[0])
    hline(img, 7, 23, 29, fwood[0])

    # 3. Flattened amber glass lower body (y=14..24, tapering slightly into waist at y=24)
    body_bounds = {
        14: (5, 25),
        15: (5, 25),
        16: (5, 25),
        17: (5, 25),
        18: (5, 25),
        19: (5, 25),
        20: (6, 24),
        21: (6, 24),
        22: (6, 24),
        23: (7, 23),
        24: (7, 23),
    }
    for y, (xl, xr) in body_bounds.items():
        pset(img, xl, y, fwood[0])
        pset(img, xr, y, fwood[0])
        for x in range(xl + 1, xr):
            # Translucent amber glass gradient with internal maple-gold liquid refraction
            if x == xl + 1:
                c = orange[3] if y < 22 else orange[2]
            elif x in (xl + 2, xl + 3) and 17 <= y <= 22:
                c = yellow[4] if x == xl + 2 else orange[4]
            else:
                diag = (x - 8) * 0.8 + (y - 16) * 0.5
                # Internal golden caustic glow in lower-center belly
                if 10 <= x <= 16 and 20 <= y <= 23 and (x - 13) ** 2 + (y - 21.5) ** 2 <= 9.5:
                    c = orange[4] if x <= 13 else orange[3]
                elif diag < 4.0:
                    c = orange[4]
                elif diag < 8.5:
                    c = orange[3]
                elif diag < 12.5:
                    c = orange[2]
                elif diag < 15.5:
                    c = orange[1]
                else:
                    c = orange[0]
            pset(img, x, y, c)
    # Specular glass highlight on lower left belly
    pset(img, 8, 18, cream[6])
    pset(img, 8, 19, yellow[5])

    # 4. Five blunt maple-leaf lobes around the shoulders (3/4 top-down mantle, y=6..18)
    # Lobes 1..5 arranged symmetrically around center x=15:
    #   Lobe 1: Far-left lower shoulder lobe (x=2..7, y=13..18)
    #   Lobe 2: Upper-left shoulder lobe (x=5..11, y=7..13)
    #   Lobe 3: Center shoulder lobe below/around neck (x=12..18, y=6..15)
    #   Lobe 4: Upper-right shoulder lobe (x=19..25, y=7..13)
    #   Lobe 5: Far-right lower shoulder lobe (x=23..28, y=13..18)

    # Draw Lobe 1 (far-left) & Lobe 5 (far-right) blunt wings
    wing_rows = [
        (13, 4, 7),
        (14, 3, 7),
        (15, 2, 7),
        (16, 2, 7),
        (17, 3, 6),
        (18, 4, 5),
    ]
    for y, wl, wr in wing_rows:
        # Left lobe 1
        for x in range(wl, wr + 1):
            if x == wl or (y == 13 and x <= 5) or (y == 18) or (y == 17 and x == 3):
                pset(img, x, y, fwood[0])
            elif y <= 15:
                pset(img, x, y, yellow[5] if x <= 4 else orange[5])
            elif y == 16:
                pset(img, x, y, orange[4] if x <= 4 else orange[3])
            else:
                pset(img, x, y, orange[2])
        # Right lobe 5 (mirror across x=15 -> 30 - x)
        rwl, rwr = 30 - wr, 30 - wl
        for x in range(rwl, rwr + 1):
            if x == rwr or (y == 13 and x >= 25) or (y == 18) or (y == 17 and x == 27):
                pset(img, x, y, fwood[0])
            elif y <= 15:
                pset(img, x, y, orange[4] if x <= 25 else orange[3])
            elif y == 16:
                pset(img, x, y, orange[2] if x <= 25 else orange[1])
            else:
                pset(img, x, y, orange[1])
    # Specular glint on Lobe 1 top plane and molded front overhang shadow
    pset(img, 4, 14, cream[6])
    hline(img, 4, 6, 17, orange[1])
    hline(img, 24, 26, 17, orange[0])

    # Draw Lobe 2 (upper-left) & Lobe 4 (upper-right) shoulder crowns
    upper_lobe_rows = [
        (7, 6, 9),
        (8, 5, 10),
        (9, 5, 11),
        (10, 5, 11),
        (11, 5, 11),
        (12, 6, 10),
        (13, 7, 10),
    ]
    for y, ul, ur in upper_lobe_rows:
        # Upper-left Lobe 2
        for x in range(ul, ur + 1):
            is_outer = (
                (y == 7)
                or (x == 5 and y <= 11)
                or (y == 8 and x in (5, 10))
                or (y == 12 and x == 6)
            )
            if is_outer:
                pset(img, x, y, fwood[0])
            elif y == 13:
                pset(img, x, y, orange[2])
            elif y == 12:
                pset(img, x, y, orange[4])
            else:
                pset(img, x, y, yellow[5] if x <= 8 and y <= 10 else orange[5])

        # Upper-right Lobe 4 (mirror 30 - x)
        rul, rur = 30 - ur, 30 - ul
        for x in range(rul, rur + 1):
            is_outer = (
                (y == 7)
                or (x == 25 and y <= 11)
                or (y == 8 and x in (20, 25))
                or (y == 12 and x == 24)
            )
            if is_outer:
                pset(img, x, y, fwood[0])
            elif y == 13:
                pset(img, x, y, orange[1])
            elif y == 12:
                pset(img, x, y, orange[2])
            else:
                pset(img, x, y, orange[4] if x <= 22 and y <= 10 else orange[3])

    pset(img, 7, 8, cream[6])
    pset(img, 7, 9, yellow[5])
    # Distinct V-notches (sinuses) between Lobe 1|2 and Lobe 4|5
    pset(img, 5, 12, fwood[0])
    pset(img, 6, 13, orange[1])
    pset(img, 25, 12, fwood[0])
    pset(img, 24, 13, orange[0])

    # Draw Lobe 3 (center blunt maple-leaf shoulder lobe around & below the central neck)
    center_lobe_rows = [
        (7, 12, 18),
        (8, 12, 18),
        (9, 12, 18),
        (10, 12, 18),
        (11, 12, 18),
        (12, 12, 18),
        (13, 12, 18),
        (14, 13, 17),
        (15, 14, 16),
    ]
    for y, cl, cr in center_lobe_rows:
        for x in range(cl, cr + 1):
            if y == 7:
                pset(img, x, y, fwood[0])
            elif y == 15:
                pset(img, x, y, orange[1])
            elif y == 14 and x in (cl, cr):
                pset(img, x, y, orange[1])
            elif y == 14:
                pset(img, x, y, orange[3])
            else:
                if x <= 14:
                    c = orange[5] if y <= 12 else orange[4]
                elif x <= 16:
                    c = orange[4]
                else:
                    c = orange[3]
                pset(img, x, y, c)

    # Specular highlight on Lobe 3 top plane & crisp radial glass flutes separating Lobe 2|3 and Lobe 3|4
    pset(img, 13, 10, yellow[5])
    pset(img, 14, 11, yellow[5])
    pset(img, 11, 8, fwood[0])
    vline(img, 11, 9, 12, orange[2])
    pset(img, 11, 13, orange[1])

    pset(img, 19, 8, fwood[0])
    vline(img, 19, 9, 12, orange[1])
    pset(img, 19, 13, orange[0])

    # 5. Short open neck above the center (centered at x=15, y=2..7)
    # Short glass neck cylinder seating into the center shoulder dome
    for y in (5, 6):
        pset(img, 13, y, fwood[0])
        pset(img, 14, y, orange[5] if y == 5 else orange[4])
        pset(img, 15, y, orange[3])
        pset(img, 16, y, orange[1])
        pset(img, 17, y, fwood[0])
    # Glass collar ring where short neck joins top shoulder plane
    pset(img, 13, 7, orange[2])
    pset(img, 14, 7, orange[3])
    pset(img, 15, 7, orange[2])
    pset(img, 16, 7, orange[1])
    pset(img, 17, 7, orange[0])

    # Flared open glass rim & dark hollow mouth opening (y=2..4, x=12..18)
    hline(img, 13, 17, 2, fwood[0])
    pset(img, 12, 3, fwood[0])
    pset(img, 13, 3, yellow[5])
    pset(img, 14, 3, fwood[0])
    pset(img, 15, 3, orange[0])
    pset(img, 16, 3, fwood[0])
    pset(img, 17, 3, orange[3])
    pset(img, 18, 3, fwood[0])

    pset(img, 12, 4, fwood[0])
    pset(img, 13, 4, cream[6])
    pset(img, 14, 4, yellow[5])
    pset(img, 15, 4, orange[5])
    pset(img, 16, 4, orange[4])
    pset(img, 17, 4, orange[2])
    pset(img, 18, 4, fwood[0])

    return img


def main() -> None:
    random.seed(1632)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-hound-puppy-scale": draw_hound_puppy_scale(),
        "fa-lodge-saddlebag-stool": draw_lodge_saddlebag_stool(),
        "fa-maple-syrup-canteen": draw_maple_syrup_canteen(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()