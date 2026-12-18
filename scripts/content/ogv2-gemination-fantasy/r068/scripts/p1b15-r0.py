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


PAL = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for colors in PAL.values()
    for rgba in colors
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def fill_rect(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_porthole_biscuit_oven() -> Image.Image:
    """32x32 squat blue iron oven on four feet, short elbow flue on flat top,
    round brass window framing a golden loaf in front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    tile = PAL["tile"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    red = PAL["red"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    kuro = PAL["kuro"]

    # 1. Soft opaque contact shadow under oven and feet
    hline(img, 5, 26, 27, ink[1])
    hline(img, 3, 28, 28, ink[1])
    hline(img, 6, 25, 28, ink[0])
    hline(img, 3, 28, 29, ink[1])
    hline(img, 5, 26, 29, ink[0])
    hline(img, 4, 9, 30, ink[1])
    hline(img, 10, 21, 30, ink[1])
    hline(img, 22, 27, 30, ink[1])

    # 2. Rear cast-iron feet (visible on sides in 3/4 view)
    # Rear-left foot
    fill_rect(img, 2, 21, 4, 25, blue[0])
    put(img, 3, 22, blue[3])
    put(img, 3, 23, blue[2])
    put(img, 3, 24, blue[1])
    # Rear-right foot
    fill_rect(img, 27, 21, 29, 25, blue[0])
    put(img, 28, 22, blue[2])
    put(img, 28, 23, blue[1])
    put(img, 28, 24, blue[1])

    # 3. Squat blue iron oven body (y=6..26, x=3..28)
    # Flat top plane (y=6..13 -> 8px of 21px body height = 38%)
    hline(img, 5, 26, 6, blue[0])
    hline(img, 4, 27, 7, blue[0])
    hline(img, 5, 16, 7, blue[5])
    hline(img, 17, 26, 7, blue[4])

    for y in range(8, 13):
        put(img, 3, y, blue[0])
        put(img, 4, y, blue[5])
        for x in range(5, 27):
            if x < 16 - (y - 8):
                put(img, x, y, blue[4])
            elif x < 23:
                put(img, x, y, blue[3])
            else:
                put(img, x, y, tile[3])
        put(img, 27, y, blue[2])
        put(img, 28, y, blue[0])

    # Subtle recessed top plate detail and rivets on flat top
    hline(img, 7, 16, 9, blue[5])
    put(img, 6, 8, blue[5])
    put(img, 6, 11, blue[3])
    put(img, 25, 11, blue[2])
    # Cast shadow on flat top from elbow flue
    hline(img, 22, 26, 10, blue[2])
    hline(img, 21, 25, 11, blue[2])

    # Front overhanging bevel of flat top (y=13) & under-lip shadow seam (y=14)
    put(img, 3, 13, blue[0])
    hline(img, 4, 15, 13, blue[5])
    hline(img, 16, 23, 13, blue[4])
    hline(img, 24, 27, 13, blue[3])
    put(img, 28, 13, blue[0])

    put(img, 3, 14, blue[0])
    hline(img, 4, 18, 14, blue[1])
    hline(img, 19, 27, 14, blue[0])
    put(img, 28, 14, blue[0])

    # Front face of oven (y=15..26)
    for y in range(15, 25):
        put(img, 3, y, blue[0])
        put(img, 4, y, blue[4])
        put(img, 5, y, blue[3])
        for x in range(6, 26):
            if x <= 13:
                put(img, x, y, blue[3] if y < 20 else blue[2])
            elif x <= 21:
                put(img, x, y, blue[2])
            else:
                put(img, x, y, blue[1])
        put(img, 26, y, blue[1])
        put(img, 27, y, blue[1])
        put(img, 28, y, blue[0])

    # Molded base trim (y=25..26)
    put(img, 3, 25, blue[0])
    hline(img, 4, 12, 25, blue[3])
    hline(img, 13, 21, 25, blue[2])
    hline(img, 22, 27, 25, blue[1])
    put(img, 28, 25, blue[0])
    hline(img, 4, 27, 26, blue[0])

    # Front door panel frame & iron hinges / brass latch
    vline(img, 7, 16, 24, blue[1])
    vline(img, 24, 16, 24, blue[0])
    # Hinges on left
    for hy in (17, 22):
        fill_rect(img, 5, hy, 7, hy + 1, steel[0])
        put(img, 6, hy, steel[4])
        put(img, 6, hy + 1, steel[2])
    # Latch handle on right
    fill_rect(img, 22, 19, 25, 21, steel[0])
    put(img, 23, 20, steel[3])
    put(img, 24, 20, yellow[4])
    put(img, 24, 19, yellow[5])

    # 4. Front cast-iron feet (y=25..29)
    # Front-left foot
    fill_rect(img, 4, 26, 8, 29, blue[0])
    vline(img, 5, 26, 28, blue[4])
    vline(img, 6, 26, 28, blue[3])
    vline(img, 7, 26, 28, blue[2])
    put(img, 4, 29, blue[0])
    # Front-right foot
    fill_rect(img, 23, 26, 27, 29, blue[0])
    vline(img, 24, 26, 28, blue[3])
    vline(img, 25, 26, 28, blue[2])
    vline(img, 26, 26, 28, blue[1])

    # 5. Round brass porthole window framing a golden loaf (center 15.5, 19.5)
    cx, cy = 15.5, 19.5
    for y in range(14, 26):
        for x in range(10, 22):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if 4.7 <= dist <= 5.85:
                # Darkest brass ramp outline
                put(img, x, y, yellow[0])
            elif 3.45 <= dist < 4.7:
                # Round brass bezel shaded from top-left
                angle_score = dx + dy
                if angle_score < -3.0:
                    put(img, x, y, yellow[5])
                elif angle_score < -0.5:
                    put(img, x, y, yellow[4])
                elif angle_score < 2.2:
                    put(img, x, y, yellow[3])
                elif angle_score < 4.2:
                    put(img, x, y, yellow[2])
                else:
                    put(img, x, y, yellow[1])
            elif dist < 3.45:
                # Warm dark glowing oven interior behind porthole glass
                if y <= 17:
                    put(img, x, y, orange[0])
                elif y == 18:
                    put(img, x, y, red[1])
                else:
                    put(img, x, y, orange[1])

    # Brass bezel rivets
    put(img, 12, 16, yellow[5])
    put(img, 19, 16, yellow[4])
    put(img, 12, 23, yellow[3])
    put(img, 19, 23, yellow[1])

    # Golden loaf framed inside the porthole window (x=12..19, y=18..22)
    hline(img, 14, 17, 18, orange[4])
    put(img, 14, 18, yellow[4])
    put(img, 15, 18, yellow[5])

    hline(img, 13, 18, 19, orange[4])
    put(img, 13, 19, yellow[5])
    put(img, 14, 19, orange[5])
    put(img, 16, 19, orange[3])  # Crust score slash
    put(img, 18, 19, orange[3])

    hline(img, 13, 18, 20, orange[3])
    put(img, 13, 20, orange[5])
    put(img, 14, 20, orange[4])
    put(img, 18, 20, orange[2])

    hline(img, 13, 18, 21, orange[2])
    put(img, 13, 21, orange[3])
    put(img, 14, 21, orange[3])
    put(img, 18, 21, orange[1])

    hline(img, 14, 17, 22, orange[1])

    # Crisp porthole glass reflection glint at top-left of pane
    put(img, 13, 17, cream[5])
    put(img, 14, 17, cream[4])

    # 6. Short elbow flue on flat top (x=18..28, y=1..10)
    # Bolted base flange on top slab
    hline(img, 19, 23, 10, steel[0])
    hline(img, 18, 24, 9, steel[0])
    put(img, 19, 9, steel[4])
    put(img, 20, 9, steel[3])
    put(img, 21, 9, steel[3])
    put(img, 22, 9, steel[2])
    put(img, 23, 9, steel[1])

    # Vertical lower pipe section (y=4..8, x=19..23)
    for y in range(4, 9):
        put(img, 19, y, steel[0])
        put(img, 20, y, steel[5] if y < 6 else steel[4])
        put(img, 21, y, steel[3])
        put(img, 22, y, steel[2])
        put(img, 23, y, steel[0])

    # 90-degree elbow bend turning right (x=19..27, y=1..6)
    hline(img, 21, 26, 1, steel[0])
    put(img, 20, 2, steel[0])
    hline(img, 21, 25, 2, steel[5])
    put(img, 19, 3, steel[0])
    put(img, 20, 3, steel[5])
    hline(img, 21, 25, 3, steel[4])
    hline(img, 21, 25, 4, steel[3])
    hline(img, 22, 25, 5, steel[2])
    hline(img, 23, 26, 6, steel[0])

    # Mitered elbow joint crease
    put(img, 22, 2, steel[3])
    put(img, 21, 3, steel[2])
    put(img, 22, 4, steel[1])

    # Open flue mouth facing right-front (x=25..28, y=1..6)
    vline(img, 28, 2, 5, steel[0])
    put(img, 27, 1, steel[0])
    put(img, 27, 6, steel[0])
    vline(img, 25, 2, 5, steel[3])
    put(img, 26, 2, steel[4])
    put(img, 26, 5, steel[2])
    # Dark hollow flue interior
    for y in range(2, 6):
        put(img, 27, y, kuro[0])
    put(img, 26, 3, kuro[0])
    put(img, 26, 4, kuro[0])

    return img


def _draw_green_bottle_left(img: Image.Image, bx: int, by: int) -> None:
    """Draws a broad green bottle tilted neck-down to bottom-right onto a peg,
    with its flat circular glass bottom facing up (3/4 top-down view)."""
    g = PAL["green"]
    m = PAL["midori"]
    moss = PAL["moss"]

    rows = [
        # dy=0: top outline of upturned flat bottom
        (2, [g[0], g[0], g[0], g[0], g[0], g[0]]),
        # dy=1: upper rim of upturned flat glass bottom
        (1, [g[0], g[5], g[5], g[4], g[4], g[4], g[3], g[3], g[0]]),
        # dy=2: flat/recessed glass bottom center facing up
        (0, [g[0], g[5], g[4], g[2], g[2], g[2], g[2], g[3], g[3], g[0]]),
        # dy=3: front thick glass rim of upturned bottom
        (0, [g[0], g[5], g[4], g[4], g[4], g[3], g[3], g[2], g[2], g[0]]),
        # dy=4: upper broad cylinder body just under base bevel
        (0, [g[0], g[4], g[5], g[4], g[3], g[2], g[2], g[2], g[1], g[0]]),
        # dy=5: broad green glass cylinder with specular highlight
        (0, [g[0], g[4], m[7], g[5], g[3], g[3], g[2], g[2], g[1], g[1], g[0]]),
        # dy=6: broad green glass cylinder
        (1, [g[0], g[4], g[5], g[4], g[3], g[2], g[2], g[1], g[1], g[0]]),
        # dy=7: lower cylinder into broad shoulder
        (1, [g[0], g[3], g[4], g[3], g[3], g[2], g[2], g[1], g[1], g[0]]),
        # dy=8: tapering broad shoulder
        (2, [g[0], g[3], g[4], g[3], g[2], moss[2], g[1], g[1], g[0]]),
        # dy=9: shoulder tapering into neck (peg visible inside glass)
        (3, [g[0], g[0], g[3], g[3], moss[2], g[1], g[1], g[0]]),
        # dy=10: narrow bottle neck on peg
        (5, [g[0], g[0], g[3], moss[3], g[2], g[0]]),
        # dy=11: flared bottle mouth lip resting on angled peg
        (7, [g[0], g[4], g[2], g[0]]),
    ]
    for dy, (dx_start, pixels) in enumerate(rows):
        for i, col in enumerate(pixels):
            put(img, bx + dx_start + i, by + dy, col)


def _draw_green_bottle_right(img: Image.Image, bx: int, by: int) -> None:
    """Draws a broad green bottle tilted neck-down to bottom-left onto a peg,
    with its flat glass bottom facing up and top-left lighting."""
    g = PAL["green"]
    m = PAL["midori"]
    moss = PAL["moss"]

    rows = [
        # dy=0: top outline of upturned flat bottom
        (3, [g[0], g[0], g[0], g[0], g[0], g[0]]),
        # dy=1: upper rim of upturned flat glass bottom (lit top-left)
        (2, [g[0], g[5], g[5], g[4], g[4], g[4], g[3], g[2], g[0]]),
        # dy=2: flat/recessed glass bottom center facing up
        (1, [g[0], g[5], g[4], g[2], g[2], g[2], g[2], g[3], g[2], g[0]]),
        # dy=3: front thick glass rim of upturned bottom
        (1, [g[0], g[4], g[4], g[4], g[3], g[3], g[3], g[2], g[1], g[0]]),
        # dy=4: upper broad cylinder body just under base bevel
        (1, [g[0], g[4], g[5], g[3], g[2], g[2], g[2], g[1], g[1], g[0]]),
        # dy=5: broad green glass cylinder (top-left lit)
        (0, [g[0], g[4], m[7], g[5], g[3], g[3], g[2], g[2], g[1], g[1], g[0]]),
        # dy=6: broad green glass cylinder
        (0, [g[0], g[4], g[5], g[3], g[3], g[2], g[2], g[1], g[1], g[0]]),
        # dy=7: lower cylinder into broad shoulder
        (0, [g[0], g[3], g[4], g[3], g[3], g[2], g[2], g[1], g[1], g[0]]),
        # dy=8: tapering broad shoulder
        (0, [g[0], g[3], g[4], moss[2], g[2], g[2], g[1], g[1], g[0]]),
        # dy=9: shoulder tapering into neck
        (0, [g[0], g[3], moss[3], g[2], g[2], g[1], g[0], g[0]]),
        # dy=10: narrow bottle neck on peg
        (0, [g[0], g[3], moss[2], g[2], g[0], g[0]]),
        # dy=11: flared bottle mouth lip resting on angled peg
        (0, [g[0], g[4], g[2], g[0]]),
    ]
    for dy, (dx_start, pixels) in enumerate(rows):
        for i, col in enumerate(pixels):
            put(img, bx + dx_start + i, by + dy, col)


def draw_harbor_bottle_drying_tree() -> Image.Image:
    """32x48 four broad green bottles neck-down on angled pegs around a white
    wooden post, flat glass bottoms facing up above a dark drip tray."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ink = PAL["ink"]
    kuro = PAL["kuro"]
    glass = PAL["glass"]
    white = PAL["white"]
    cedar = PAL["cedar"]

    # 1. Contact shadow beneath dark drip tray (y=43..46)
    for y in range(43, 47):
        for x in range(3, 29):
            nx = (x - 15.5) / 13.0
            ny = (y - 44.2) / 2.3
            d = math.hypot(nx, ny)
            if d <= 0.78:
                put(img, x, y, ink[0])
            elif d <= 1.0:
                put(img, x, y, ink[1])

    # 2. Dark drip tray at base (3/4 top-down open dark basin, x=2..29, y=34..45)
    # Front vertical basin wall (y=38..45)
    for y in range(38, 46):
        for x in range(2, 30):
            nx = (x - 15.5) / 13.8
            # Bottom curve of front rim wall centered at y=41.2
            ny_bot = (y - 41.2) / 4.2
            if math.hypot(nx, ny_bot) <= 1.0:
                if math.hypot(nx, ny_bot) >= 0.90 or x in (2, 29) or y == 45:
                    put(img, x, y, kuro[0])
                elif x < 10:
                    put(img, x, y, kuro[3])
                elif x < 19:
                    put(img, x, y, kuro[2])
                else:
                    put(img, x, y, kuro[1])

    # Top elliptical rim and dark interior basin floor (center 15.5, 38.2)
    for y in range(34, 43):
        for x in range(2, 30):
            nx = (x - 15.5) / 13.8
            ny = (y - 38.2) / 4.2
            d = math.hypot(nx, ny)
            if 0.84 <= d <= 1.0:
                if d >= 0.93:
                    put(img, x, y, kuro[0])
                elif x + y < 52:
                    put(img, x, y, kuro[5])
                else:
                    put(img, x, y, kuro[3])
            elif d < 0.84:
                # Dark wet interior floor of drip tray
                if ny < -0.45:
                    put(img, x, y, kuro[0])  # Cast shadow inside back rim
                elif x < 15:
                    put(img, x, y, kuro[1])
                else:
                    put(img, x, y, kuro[2] if ny > 0.2 else kuro[1])

    # Tiny drained water droplets/puddles inside dark drip tray
    put(img, 7, 38, glass[2])
    put(img, 8, 38, glass[4])
    put(img, 9, 39, glass[1])
    put(img, 22, 39, glass[2])
    put(img, 23, 39, glass[3])
    put(img, 11, 40, glass[2])

    # 3. Upper angled wooden pegs (emerging from back-sides of white post)
    # Upper-left peg (from post x=13, y=20 up-left to x=9, y=16)
    for i in range(4):
        put(img, 13 - i, 19 - i, cedar[5])
        put(img, 13 - i, 20 - i, cedar[3])
        put(img, 13 - i, 21 - i, cedar[0])
        put(img, 13 - i, 18 - i, cedar[0])
    # Upper-right peg (from post x=18, y=20 up-right to x=22, y=16)
    for i in range(4):
        put(img, 18 + i, 19 - i, cedar[5])
        put(img, 18 + i, 20 - i, cedar[3])
        put(img, 18 + i, 21 - i, cedar[0])
        put(img, 18 + i, 18 - i, cedar[0])

    # 4. Central white wooden post rising from drip tray (x=13..18, y=3..40)
    # Sturdy base collar sitting inside drip tray (x=12..19, y=37..40)
    fill_rect(img, 12, 38, 19, 40, white[0])
    hline(img, 13, 15, 38, white[5])
    hline(img, 16, 18, 38, white[3])
    hline(img, 13, 15, 39, white[4])
    hline(img, 16, 18, 39, white[2])
    # Shadow around post base in tray
    hline(img, 12, 20, 40, kuro[0])

    # Vertical post shaft (y=7..38)
    for y in range(7, 39):
        put(img, 13, y, white[0])
        put(img, 14, y, white[6])
        put(img, 15, y, white[5])
        put(img, 16, y, white[4])
        put(img, 17, y, white[2])
        put(img, 18, y, white[0])

    # Subtle vertical wood grain ticks on white post
    for gy in (11, 12, 23, 24, 35):
        put(img, 15, gy, white[3])
    for gy in (16, 17, 28, 29):
        put(img, 16, gy, white[3])

    # 3/4 top-down flat top plane of white wooden post (y=3..6, x=13..18)
    hline(img, 14, 17, 3, white[0])
    put(img, 13, 4, white[0])
    hline(img, 14, 17, 4, white[6])
    put(img, 18, 4, white[0])

    put(img, 13, 5, white[0])
    hline(img, 14, 16, 5, white[6])
    put(img, 17, 5, white[5])
    put(img, 18, 5, white[0])

    put(img, 13, 6, white[0])
    hline(img, 14, 16, 6, white[5])
    put(img, 17, 6, white[3])
    put(img, 18, 6, white[0])

    # 5. Upper two broad green bottles sitting neck-down on upper pegs
    _draw_green_bottle_left(img, bx=1, by=7)
    _draw_green_bottle_right(img, bx=20, by=7)

    # 6. Lower angled wooden pegs (mounted on front-sides of white post)
    # Lower-left peg (from post x=14, y=33 up-left to x=10, y=29)
    put(img, 14, 33, cedar[0])
    put(img, 14, 34, cedar[0])
    for i in range(5):
        put(img, 14 - i, 32 - i, cedar[5])
        put(img, 14 - i, 33 - i, cedar[3])
        put(img, 14 - i, 34 - i, cedar[0])
        put(img, 14 - i, 31 - i, cedar[0])

    # Lower-right peg (from post x=17, y=33 up-right to x=21, y=29)
    put(img, 17, 33, cedar[0])
    put(img, 17, 34, cedar[0])
    for i in range(5):
        put(img, 17 + i, 32 - i, cedar[5])
        put(img, 17 + i, 33 - i, cedar[3])
        put(img, 17 + i, 34 - i, cedar[0])
        put(img, 17 + i, 31 - i, cedar[0])

    # 7. Lower two broad green bottles sitting neck-down on lower pegs
    _draw_green_bottle_left(img, bx=1, by=20)
    _draw_green_bottle_right(img, bx=20, by=20)

    return img


def draw_ferry_paddle_coffinless_case() -> Image.Image:
    """48x16 long navy leather case lying open at one end, two broad yellow
    paddle blades protruding side by side, brass carrying grip on front edge."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    navy = PAL["navy"]
    yellow = PAL["yellow"]
    cedar = PAL["cedar"]

    # 1. Soft contact shadow along ground plane (y=13..14)
    hline(img, 2, 29, 13, ink[0])
    hline(img, 3, 28, 14, ink[1])
    hline(img, 11, 17, 14, ink[0])  # Under protruding brass grip
    hline(img, 30, 44, 13, ink[1])
    hline(img, 32, 43, 14, ink[1])
    hline(img, 34, 42, 14, ink[0])

    # 2. Long navy leather case (x=1..28, y=2..12), open at right end (x=25..29)
    # Unfastened leather closure tab folded back at open right end (x=23..26, y=1..2)
    hline(img, 23, 26, 1, navy[0])
    put(img, 23, 2, navy[3])
    put(img, 24, 2, yellow[4])  # Brass snap stud on open tab
    put(img, 25, 2, navy[4])
    put(img, 26, 2, navy[0])

    # Top plane of navy leather case (y=2..6 -> 5px of 11px height = 45%)
    hline(img, 3, 22, 2, navy[0])
    put(img, 27, 2, navy[0])

    put(img, 2, 3, navy[0])
    hline(img, 3, 15, 3, navy[5])
    hline(img, 16, 25, 3, navy[4])

    for y in (4, 5):
        put(img, 1, y, navy[0])
        put(img, 2, y, navy[5] if y == 4 else navy[4])
        for x in range(3, 25):
            # Subtle leather pebble sheen
            if (x + y) % 5 == 0 and x < 18:
                put(img, x, y, navy[4])
            else:
                put(img, x, y, navy[3])

    # Stitched front-top leather piping seam (y=6)
    put(img, 1, 6, navy[0])
    for x in range(2, 25):
        if x % 3 == 0:
            put(img, x, 6, navy[3])
        elif x < 18:
            put(img, x, 6, navy[5])
        else:
            put(img, x, 6, navy[4])

    # Front vertical face of navy leather case (y=7..12)
    for y in range(7, 12):
        put(img, 1, y, navy[0])
        put(img, 2, y, navy[3] if y < 9 else navy[2])
        for x in range(3, 25):
            if y == 7:
                put(img, x, y, navy[2])
            elif y <= 9:
                put(img, x, y, navy[2] if x < 17 else navy[1])
            else:
                put(img, x, y, navy[1])
    put(img, 1, 11, navy[0])
    put(img, 2, 12, navy[0])
    hline(img, 3, 26, 12, navy[0])

    # Two buckled leather reinforcement straps wrapping case (x=6..7 and x=20..21)
    for sx in (6, 20):
        # Strap across top plane
        for y in range(3, 6):
            put(img, sx - 1, y, navy[2])
            put(img, sx, y, navy[5])
            put(img, sx + 1, y, navy[4])
        put(img, sx, 6, navy[5])
        put(img, sx + 1, 6, navy[4])
        # Strap down front face
        for y in range(7, 12):
            put(img, sx - 1, y, navy[0])
            put(img, sx, y, navy[3] if y < 10 else navy[2])
            put(img, sx + 1, y, navy[2] if y < 10 else navy[1])
        # Small brass strap buckle on front face
        put(img, sx, 8, yellow[5])
        put(img, sx + 1, 8, yellow[3])
        put(img, sx, 9, yellow[3])
        put(img, sx + 1, 9, yellow[1])

    # Open right end of case: thick leather mouth collar & dark hollow interior
    vline(img, 25, 3, 11, navy[4])
    put(img, 25, 3, navy[5])
    put(img, 25, 10, navy[2])
    put(img, 25, 11, navy[1])
    vline(img, 26, 3, 11, navy[1])
    # Dark open mouth cavity (x=26..29, y=3..11)
    fill_rect(img, 26, 3, 28, 11, navy[0])
    fill_rect(img, 27, 4, 29, 10, ink[0])
    put(img, 28, 2, navy[0])
    put(img, 28, 12, navy[0])

    # 3. Two broad yellow paddle blades protruding side by side from open end
    # --- Back paddle (further back in 3/4 view: y=1..6, x=27..46) ---
    # Short paddle shaft emerging from top-back of open case cavity
    hline(img, 27, 30, 3, cedar[5])
    hline(img, 27, 30, 4, cedar[3])
    hline(img, 27, 30, 5, cedar[1])
    hline(img, 28, 30, 2, cedar[0])

    # Broad yellow back blade (x=31..46, y=1..6)
    hline(img, 33, 44, 1, yellow[0])
    put(img, 31, 2, yellow[0])
    put(img, 32, 2, yellow[0])
    hline(img, 33, 44, 2, yellow[5])
    put(img, 45, 2, yellow[0])

    put(img, 30, 3, yellow[0])
    hline(img, 31, 43, 3, yellow[4])
    put(img, 44, 3, yellow[3])
    put(img, 45, 3, yellow[3])
    put(img, 46, 3, yellow[0])

    # Sculpted central spine ridge on back blade (y=4)
    hline(img, 31, 39, 4, yellow[5])
    hline(img, 40, 44, 4, yellow[4])
    put(img, 45, 4, yellow[3])
    put(img, 46, 4, yellow[0])

    hline(img, 31, 39, 5, yellow[2])
    hline(img, 40, 44, 5, yellow[3])
    put(img, 45, 5, yellow[2])
    put(img, 46, 5, yellow[0])

    hline(img, 32, 45, 6, yellow[1])
    put(img, 46, 6, yellow[0])

    # --- Front paddle (closer in 3/4 view: y=6..13, x=27..45) ---
    # Short paddle shaft emerging from lower-front of open case cavity
    hline(img, 27, 30, 8, cedar[0])
    hline(img, 27, 30, 9, cedar[5])
    hline(img, 27, 30, 10, cedar[3])
    hline(img, 27, 30, 11, cedar[0])

    # Broad yellow front blade (x=30..45, y=6..13)
    hline(img, 33, 43, 6, yellow[0])

    put(img, 31, 7, yellow[0])
    put(img, 32, 7, yellow[0])
    hline(img, 33, 43, 7, yellow[5])
    put(img, 44, 7, yellow[0])

    put(img, 30, 8, yellow[0])
    hline(img, 31, 42, 8, yellow[4])
    put(img, 43, 8, yellow[4])
    put(img, 44, 8, yellow[3])
    put(img, 45, 8, yellow[0])

    # Raised central spine ridge on front blade (y=9..10)
    put(img, 30, 9, yellow[0])
    hline(img, 31, 39, 9, yellow[5])
    hline(img, 40, 43, 9, yellow[4])
    put(img, 44, 9, yellow[3])
    put(img, 45, 9, yellow[0])

    put(img, 30, 10, yellow[0])
    hline(img, 31, 39, 10, yellow[2])
    hline(img, 40, 43, 10, yellow[3])
    put(img, 44, 10, yellow[2])
    put(img, 45, 10, yellow[0])

    put(img, 30, 11, yellow[0])
    put(img, 31, 11, yellow[3])
    hline(img, 32, 42, 11, yellow[3])
    put(img, 43, 11, yellow[2])
    put(img, 44, 11, yellow[2])
    put(img, 45, 11, yellow[0])

    # Front 3D thickness bevel (y=12) and dark brass/yellow ramp outline (y=13)
    put(img, 31, 12, yellow[0])
    put(img, 32, 12, yellow[0])
    hline(img, 33, 43, 12, yellow[1])
    put(img, 44, 12, yellow[0])

    hline(img, 33, 43, 13, yellow[0])

    # 4. Brass carrying grip on front edge of navy case (x=10..17, y=8..13)
    # Left & right brass mounting plates
    fill_rect(img, 10, 8, 12, 11, yellow[0])
    put(img, 11, 9, yellow[5])
    put(img, 11, 10, yellow[3])

    fill_rect(img, 15, 8, 17, 11, yellow[0])
    put(img, 16, 9, yellow[4])
    put(img, 16, 10, yellow[2])

    # Dark finger gap behind handle loop
    hline(img, 12, 15, 10, navy[0])

    # Protruding brass handle bar (y=11..13)
    put(img, 10, 11, yellow[0])
    hline(img, 11, 14, 11, yellow[5])
    hline(img, 15, 16, 11, yellow[4])
    put(img, 17, 11, yellow[0])

    put(img, 10, 12, yellow[0])
    hline(img, 11, 13, 12, yellow[3])
    hline(img, 14, 15, 12, yellow[2])
    put(img, 16, 12, yellow[1])
    put(img, 17, 12, yellow[0])

    hline(img, 11, 16, 13, yellow[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-porthole-biscuit-oven", (32, 32), draw_porthole_biscuit_oven()),
        ("fa-harbor-bottle-drying-tree", (32, 48), draw_harbor_bottle_drying_tree()),
        ("fa-ferry-paddle-coffinless-case", (48, 16), draw_ferry_paddle_coffinless_case()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()