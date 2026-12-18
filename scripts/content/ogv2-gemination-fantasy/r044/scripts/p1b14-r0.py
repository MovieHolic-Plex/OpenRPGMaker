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


class SpriteCanvas:
    def __init__(self, width: int = 32, height: int = 32):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), color)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.img.getpixel((x, y))
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        self.draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected size (32, 32), got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_wool_wrapped_rocker() -> Image.Image:
    c = SpriteCanvas(32, 32)
    red = PAL["red"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    blue = PAL["blue"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft stepped contact shadow under rockers and suspended bucket
    c.hline(3, 9, 29, asphalt[1])
    c.hline(4, 8, 30, asphalt[1])
    c.hline(4, 8, 28, asphalt[0])
    c.hline(5, 7, 29, asphalt[0])

    c.hline(22, 28, 29, asphalt[1])
    c.hline(23, 27, 30, asphalt[1])
    c.hline(23, 27, 28, asphalt[0])
    c.hline(24, 26, 29, asphalt[0])

    c.hline(9, 22, 27, pavement[0])
    c.hline(10, 21, 28, pavement[0])
    c.hline(11, 20, 27, asphalt[0])

    # 2. Back rocker tails curving upward behind the pine bucket
    # Left back tail
    c.hline(1, 2, 18, red[0])
    c.px(1, 19, red[0])
    c.px(2, 19, red[4])
    c.px(3, 19, red[0])
    c.px(1, 20, red[0])
    c.px(2, 20, red[4])
    c.px(3, 20, red[3])
    c.px(4, 20, red[0])
    c.px(2, 21, red[0])
    c.px(3, 21, red[3])
    c.px(4, 21, red[2])
    c.px(2, 22, red[0])
    c.px(3, 22, red[3])
    c.px(4, 22, red[2])

    # Right back tail
    c.hline(29, 30, 18, red[0])
    c.px(28, 19, red[0])
    c.px(29, 19, red[3])
    c.px(30, 19, red[0])
    c.px(27, 20, red[0])
    c.px(28, 20, red[2])
    c.px(29, 20, red[3])
    c.px(30, 20, red[0])
    c.px(27, 21, red[1])
    c.px(28, 21, red[2])
    c.px(29, 21, red[0])
    c.px(27, 22, red[1])
    c.px(28, 22, red[2])
    c.px(29, 22, red[0])

    # 3. Open pine bucket exterior staves and curved bottom (x=6..25)
    bucket_bot = {
        7: 22, 8: 23, 9: 24, 10: 24, 11: 25, 12: 25,
        13: 26, 14: 26, 15: 26, 16: 26, 17: 26, 18: 26,
        19: 25, 20: 25, 21: 24, 22: 24, 23: 23, 24: 22,
    }
    seams = {10, 13, 16, 19, 22}
    for x in range(7, 25):
        yb = bucket_bot[x]
        y_start = 9 if x in (7, 24) else 13
        for y in range(y_start, yb + 1):
            if y == yb or x in (7, 24):
                col = cedar[0]
            elif x in seams:
                col = cedar[3] if x <= 13 else (cedar[2] if x <= 19 else cedar[1])
            else:
                if x <= 9:
                    col = cedar[6] if y <= 18 else cedar[5]
                elif x <= 12:
                    col = cedar[5] if y <= 21 else cedar[4]
                elif x <= 15:
                    col = cedar[5] if y <= 17 else cedar[4]
                elif x <= 18:
                    col = cedar[4] if y <= 20 else cedar[3]
                elif x <= 21:
                    col = cedar[3] if y <= 21 else cedar[2]
                else:
                    col = cedar[2] if y <= 19 else cedar[1]
                if y == yb - 1:
                    col = cedar[2] if x <= 15 else cedar[1]
            c.px(x, y, col)

        # Pine bucket horizontal wooden hoop band
        hy = yb - 4
        if x not in (7, 24):
            if x <= 11:
                h_top, h_bot = wood[5], wood[3]
            elif x <= 17:
                h_top, h_bot = wood[4], wood[2]
            else:
                h_top, h_bot = wood[3], wood[1]
            c.px(x, hy, h_top)
            c.px(x, hy + 1, h_bot)

    # Upper pine bucket side rim peeking around the fleece collar
    for y in range(8, 14):
        c.px(6, y, cedar[0])
        c.px(7, y, cedar[5] if y < 12 else cedar[4])
        c.px(24, y, cedar[3] if y < 12 else cedar[2])
        c.px(25, y, cedar[0])

    # 4. Thick cream fleece lining (top plane + scalloped cuff spilling over front)
    cx, cy = 15.5, 9.3
    fleece_pts = set()
    for y in range(3, 17):
        for x in range(7, 25):
            dx = (x - cx) / 8.9
            dy = (y - cy) / 5.7
            d = dx * dx + dy * dy
            # Add woolly scalloped puffs along top and front cuff
            puff = 0.09 * math.sin(x * 1.65 + (0.6 if y > 10 else 0.0))
            if d <= 1.0 + puff:
                fleece_pts.add((x, y))

    # Cast shadow on pine staves right below front fleece cuff
    for (x, y) in fleece_pts:
        if y >= 13 and (x, y + 1) not in fleece_pts and 7 < x < 24:
            c.px(x, y + 1, cedar[1] if x <= 17 else cedar[0])

    for (x, y) in sorted(fleece_pts):
        is_edge = any(
            (x + ox, y + oy) not in fleece_pts
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            c.px(x, y, cream[0])
        else:
            # Check if inside the recessed fleece-lined bucket cavity
            idx = (x - 15.5) / 6.2
            idy = (y - 9.2) / 3.4
            if idx * idx + idy * idy <= 1.0:
                # Interior cavity shaded deeper from top-left rim shadow
                if y <= 7 or x <= 11:
                    c.px(x, y, cream[2])
                elif y <= 9:
                    c.px(x, y, cream[3])
                else:
                    c.px(x, y, cream[4])
            else:
                # Plush outer wool roll shading + fleecy tuft dimples
                light = (15.5 - x) * 0.45 + (10.0 - y) * 0.75
                tuft = ((x * 3 + y * 5) % 7 == 0)
                if light > 3.2:
                    c.px(x, y, cream[5] if tuft else cream[6])
                elif light > 0.2:
                    c.px(x, y, cream[4] if tuft else cream[5])
                elif light > -3.0:
                    c.px(x, y, cream[3] if tuft else cream[4])
                else:
                    c.px(x, y, cream[2] if tuft else cream[3])

    # 5. Blue rolled blanket nestled inside the fleece-lined cavity
    # Cylindrical rolled body (x=14..21, y=6..11)
    c.hline(15, 19, 6, blue[0])
    c.hline(14, 18, 7, blue[5])
    c.px(19, 7, blue[4])
    c.px(20, 7, blue[0])

    c.hline(15, 17, 8, blue[4])
    c.px(18, 8, blue[2])  # blanket fold seam
    c.hline(19, 20, 8, blue[4])
    c.px(21, 8, blue[0])

    c.hline(15, 17, 9, blue[3])
    c.px(18, 9, blue[1])  # blanket fold seam
    c.hline(19, 20, 9, blue[3])
    c.px(21, 9, blue[0])

    c.hline(15, 19, 10, blue[2])
    c.px(20, 10, blue[1])
    c.px(21, 10, blue[0])

    c.hline(15, 20, 11, blue[0])

    # Rolled spiral cross-section end on front-left (x=10..15, y=7..12)
    c.hline(11, 14, 7, blue[0])

    c.px(10, 8, blue[0])
    c.hline(11, 12, 8, blue[5])
    c.px(13, 8, blue[4])
    c.px(14, 8, blue[2])
    c.px(15, 8, blue[0])

    c.px(10, 9, blue[0])
    c.px(11, 9, blue[4])
    c.px(12, 9, blue[1])  # inner spiral dark swirl
    c.px(13, 9, blue[1])
    c.px(14, 9, blue[4])
    c.px(15, 9, blue[3])

    c.px(10, 10, blue[0])
    c.px(11, 10, blue[3])
    c.px(12, 10, blue[1])
    c.px(13, 10, blue[5])  # bright center core of spiral
    c.px(14, 10, blue[2])
    c.px(15, 10, blue[0])

    c.px(10, 11, blue[0])
    c.px(11, 11, blue[2])
    c.hline(12, 13, 11, blue[3])
    c.px(14, 11, blue[1])
    c.px(15, 11, blue[0])

    c.hline(11, 14, 12, blue[0])

    # 6. Two Red Rocker Ends (left x=3..9, right x=22..28) clasping the pine bucket
    # Left upright post
    c.hline(4, 5, 7, red[0])
    for y in range(8, 24):
        c.px(3, y, red[0])
        c.px(4, y, red[5] if y <= 15 else red[4])
        c.px(5, y, red[4] if y <= 17 else red[3])
        c.px(6, y, red[0])
    # Decorative wood dowel pin on left rocker post
    c.px(4, 12, red[2])

    # Left curved rocker base runner & curled front toe
    c.px(2, 23, red[0])
    c.hline(3, 4, 23, red[4])
    c.px(5, 23, red[3])
    c.px(6, 23, red[0])

    c.px(2, 24, red[0])
    c.px(3, 24, red[4])
    c.hline(4, 5, 24, red[3])
    c.px(6, 24, red[0])
    c.hline(8, 9, 24, red[0])

    c.px(3, 25, red[0])
    c.px(4, 25, red[4])
    c.hline(5, 6, 25, red[3])
    c.px(7, 25, red[4])
    c.px(8, 25, red[5])
    c.px(9, 25, red[4])
    c.px(10, 25, red[0])

    c.px(3, 26, red[0])
    c.hline(4, 5, 26, red[3])
    c.hline(6, 8, 26, red[4])
    c.px(9, 26, red[2])
    c.px(10, 26, red[0])

    c.px(4, 27, red[0])
    c.hline(5, 8, 27, red[2])
    c.px(9, 27, red[0])

    c.hline(5, 8, 28, red[0])

    # Right upright post (shaded slightly darker on right side)
    c.hline(26, 27, 7, red[0])
    for y in range(8, 24):
        c.px(25, y, red[0])
        c.px(26, y, red[4] if y <= 11 else red[3])
        c.px(27, y, red[3] if y <= 11 else red[2])
        c.px(28, y, red[0])
    c.px(27, 12, red[1])

    # Right curved rocker base runner & curled front toe
    c.px(25, 23, red[0])
    c.px(26, 23, red[3])
    c.hline(27, 28, 23, red[2])
    c.px(29, 23, red[0])

    c.hline(22, 23, 24, red[0])
    c.px(25, 24, red[0])
    c.hline(26, 27, 24, red[2])
    c.px(28, 24, red[1])
    c.px(29, 24, red[0])

    c.px(21, 25, red[0])
    c.px(22, 25, red[4])
    c.px(23, 25, red[3])
    c.px(24, 25, red[3])
    c.hline(25, 26, 25, red[2])
    c.px(27, 25, red[1])
    c.px(28, 25, red[0])

    c.px(21, 26, red[0])
    c.px(22, 26, red[2])
    c.hline(23, 25, 26, red[2])
    c.hline(26, 27, 26, red[1])
    c.px(28, 26, red[0])

    c.px(22, 27, red[0])
    c.hline(23, 26, 27, red[1])
    c.px(27, 27, red[0])

    c.hline(23, 26, 28, red[0])

    return c.img


def draw_winter_cranberry_scoop() -> Image.Image:
    c = SpriteCanvas(32, 32)
    red = PAL["red"]
    maple = PAL["maple"]
    pink = PAL["pink"]
    asphalt = PAL["asphalt"]

    # 1. Stepped contact shadow under flat base and 4 blunt teeth
    c.rect(3, 26, 28, 27, asphalt[1])
    c.rect(4, 25, 27, 26, asphalt[0])
    for tx in (5, 11, 17, 23):
        c.hline(tx, tx + 3, 28, asphalt[0])
        c.hline(tx, tx + 3, 29, asphalt[1])
    for sx in (9, 15, 21):
        c.hline(sx, sx + 1, 26, asphalt[0])
        c.hline(sx, sx + 1, 27, asphalt[1])

    # 2. Broad red wooden flat base & interior basin
    c.rect(4, 10, 27, 24, maple[0])
    c.hline(4, 27, 23, red[2])
    c.hline(4, 27, 24, red[1])
    c.hline(3, 28, 25, red[0])

    # 3. Broad red wooden back hood top plane (y=4..11, x=4..27)
    c.hline(6, 25, 4, red[0])
    c.px(5, 5, red[0])
    c.px(26, 5, red[0])
    for y in range(5, 10):
        c.px(4, y, red[0])
        c.px(27, y, red[0])
        for x in range(5, 27):
            if y == 5 and 6 <= x <= 18:
                col = red[5]
            elif y == 7:
                # Wooden board join line across hood top
                col = red[3] if x <= 16 else red[2]
            else:
                if x <= 13:
                    col = red[5] if y == 6 else red[4]
                elif x <= 21:
                    col = red[4]
                else:
                    col = red[3]
            c.px(x, y, col)

    # Front lip bevel of hood roof + cast interior shadow
    for x in range(5, 27):
        c.px(x, 10, red[5] if x <= 14 else (red[4] if x <= 21 else red[3]))
        c.px(x, 11, red[0])

    # 4. Top red wooden D-grip handle mounted on hood roof (x=11..20, y=2..7)
    c.hline(12, 19, 2, red[0])
    c.px(11, 3, red[0])
    c.hline(12, 16, 3, red[5])
    c.hline(17, 19, 3, red[4])
    c.px(20, 3, red[0])

    c.px(11, 4, red[0])
    c.px(12, 4, red[4])
    c.hline(13, 18, 4, red[3])
    c.px(19, 4, red[2])
    c.px(20, 4, red[0])

    # Left and right handle mounting posts + gap underneath
    for y in (5, 6):
        c.px(11, y, red[0])
        c.px(12, y, red[4])
        c.px(13, y, red[0])
        c.px(18, y, red[0])
        c.px(19, y, red[3] if y == 5 else red[2])
        c.px(20, y, red[0])
    c.hline(14, 17, 5, red[0])
    c.hline(14, 17, 6, red[2])  # handle cast shadow on hood top
    c.hline(11, 13, 7, red[0])
    c.hline(18, 20, 7, red[0])

    # 5. Mound of glossy crimson berries heaped inside behind the front comb
    def draw_berry(bx: int, by: int, bright: bool = True) -> None:
        # 4x4 shaded spherical crimson berry
        pts = [
            (1, 0, maple[0]), (2, 0, maple[0]),
            (0, 1, maple[0]), (1, 1, pink[5] if bright else pink[4]), (2, 1, maple[3]), (3, 1, maple[1]),
            (0, 2, maple[2]), (1, 2, pink[2] if bright else maple[3]), (2, 2, maple[2]), (3, 2, maple[0]),
            (1, 3, maple[1]), (2, 3, maple[0]),
        ]
        for ox, oy, col in pts:
            c.px(bx + ox, by + oy, col)

    # Back-to-front berry clusters forming a central dome (highest around x=12..19, y=9)
    berries = [
        # Back high dome row
        (11, 9, True), (14, 9, True), (17, 9, False),
        (8, 10, True), (20, 10, False),
        (5, 11, True), (10, 11, True), (13, 11, True), (16, 11, True), (19, 11, False), (22, 11, False),
        # Mid mound row
        (6, 13, True), (9, 13, True), (12, 13, True), (15, 13, True), (18, 13, False), (21, 13, False), (23, 13, False),
        # Lower mound row
        (5, 15, True), (8, 15, True), (11, 15, True), (14, 15, True), (17, 15, True), (20, 15, False), (23, 15, False),
        # Front row pressed right behind the 4 comb teeth
        (6, 17, True), (9, 17, True), (12, 17, True), (15, 17, True), (18, 17, False), (21, 17, False), (23, 17, False),
        (7, 19, False), (10, 19, True), (13, 19, False), (16, 19, True), (19, 19, False), (22, 19, False),
    ]
    for bx, by, br in berries:
        draw_berry(bx, by, br)

    # 6. Sloped red wooden side cheeks resting solidly on flat base (x=2..4 and x=27..29)
    # Left cheek
    for y in range(6, 26):
        if y <= 10:
            c.px(3, y, red[0])
            c.px(4, y, red[5])
            c.px(5, y, red[0])
        elif y <= 18:
            c.px(2, y, red[0])
            c.px(3, y, red[5])
            c.px(4, y, red[4])
            c.px(5, y, red[0] if y <= 17 else maple[0])
        elif y < 25:
            # Vertical front cheek face resting on flat base
            c.px(2, y, red[0])
            c.px(3, y, red[4] if y <= 21 else red[3])
            c.px(4, y, red[0])
        else:
            c.hline(2, 4, 25, red[0])

    # Right cheek
    for y in range(6, 26):
        if y <= 10:
            c.px(26, y, red[0])
            c.px(27, y, red[3])
            c.px(28, y, red[0])
        elif y <= 18:
            c.px(26, y, red[0] if y <= 17 else maple[0])
            c.px(27, y, red[4] if y <= 14 else red[3])
            c.px(28, y, red[3] if y <= 14 else red[2])
            c.px(29, y, red[0])
        elif y < 25:
            c.px(27, y, red[0])
            c.px(28, y, red[2] if y <= 21 else red[1])
            c.px(29, y, red[0])
        else:
            c.hline(27, 29, 25, red[0])

    # 7. Comb of four blunt front teeth projecting forward at the bottom front
    teeth_x = [5, 11, 17, 23]
    for idx, tx in enumerate(teeth_x):
        top_hi = red[5] if idx <= 1 else red[4]
        top_mid = red[4] if idx <= 1 else red[3]
        nose_hi = red[5] if idx <= 2 else red[4]
        front_l = red[3] if idx <= 1 else red[2]
        front_r = red[2] if idx <= 1 else red[1]

        # Rounded-blunt comb root holding back the berries
        c.hline(tx + 1, tx + 2, 18, red[0])

        # Top wooden plane of tooth (y=19..24)
        for y in range(19, 25):
            c.px(tx, y, red[0])
            c.px(tx + 1, y, top_hi)
            c.px(tx + 2, y, top_mid)
            c.px(tx + 3, y, red[0])

        # Blunt front bevel highlight (y=25)
        c.px(tx, 25, red[0])
        c.px(tx + 1, 25, nose_hi)
        c.px(tx + 2, 25, top_hi)
        c.px(tx + 3, 25, red[0])

        # Blunt squared front end-grain face (y=26) + flat base outline (y=27)
        c.px(tx, 26, red[0])
        c.px(tx + 1, 26, front_l)
        c.px(tx + 2, 26, front_r)
        c.px(tx + 3, 26, red[0])
        c.hline(tx, tx + 3, 27, red[0])

    return c.img


def draw_frozen_copse_stool() -> Image.Image:
    c = SpriteCanvas(32, 32)
    glass = PAL["glass"]
    blue = PAL["blue"]
    white = PAL["white"]
    coolwhite = PAL["coolwhite"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    stone = PAL["stone"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft stepped contact shadows under the three tripod ice legs & stool center
    c.hline(10, 21, 26, pavement[0])
    c.hline(11, 20, 27, pavement[0])

    # Left leg contact shadow
    c.hline(4, 8, 26, asphalt[1])
    c.hline(4, 8, 27, asphalt[1])
    c.hline(5, 7, 26, asphalt[0])
    c.hline(5, 7, 27, asphalt[0])

    # Right leg contact shadow
    c.hline(23, 27, 26, asphalt[1])
    c.hline(23, 27, 27, asphalt[1])
    c.hline(24, 26, 26, asphalt[0])
    c.hline(24, 26, 27, asphalt[0])

    # Front-center leg contact shadow
    c.hline(13, 17, 29, asphalt[1])
    c.hline(14, 16, 30, asphalt[1])
    c.hline(14, 16, 29, asphalt[0])
    c.px(15, 30, asphalt[0])

    # 2. Three tapered blue ice legs
    # Left tapered ice leg (y=16..26, tapering 6px -> 5px -> 4px -> 3px -> 1px)
    left_rows = [
        (16, 6, [glass[0], glass[1], blue[1], glass[1], glass[1], glass[0]]),
        (17, 6, [glass[0], glass[2], blue[2], glass[2], glass[1], glass[0]]),
        (18, 6, [glass[0], glass[5], blue[4], glass[3], glass[0]]),
        (19, 5, [glass[0], glass[6], glass[4], blue[3], glass[0]]),
        (20, 5, [glass[0], glass[6], blue[4], glass[0]]),
        (21, 5, [glass[0], glass[5], glass[3], glass[0]]),
        (22, 5, [glass[0], glass[6], blue[3], glass[0]]),
        (23, 5, [glass[0], glass[5], glass[0]]),
        (24, 5, [glass[0], glass[4], glass[0]]),
        (25, 5, [glass[0], glass[3], glass[0]]),
        (26, 6, [glass[0]]),
    ]
    for y, x0, cols in left_rows:
        for i, col in enumerate(cols):
            c.px(x0 + i, y, col)

    # Right tapered ice leg (y=16..26, tapering 6px -> 5px -> 4px -> 3px -> 1px)
    right_rows = [
        (16, 20, [glass[0], glass[1], glass[1], blue[1], glass[1], glass[0]]),
        (17, 20, [glass[0], glass[1], glass[2], blue[2], glass[1], glass[0]]),
        (18, 21, [glass[0], glass[4], blue[3], glass[2], glass[0]]),
        (19, 22, [glass[0], glass[5], blue[3], glass[2], glass[0]]),
        (20, 23, [glass[0], glass[5], blue[3], glass[0]]),
        (21, 23, [glass[0], glass[4], glass[2], glass[0]]),
        (22, 23, [glass[0], glass[5], blue[2], glass[0]]),
        (23, 24, [glass[0], glass[4], glass[0]]),
        (24, 24, [glass[0], glass[3], glass[0]]),
        (25, 24, [glass[0], glass[2], glass[0]]),
        (26, 25, [glass[0]]),
    ]
    for y, x0, cols in right_rows:
        for i, col in enumerate(cols):
            c.px(x0 + i, y, col)

    # Front-center tapered ice leg (y=18..29, tapering 7px -> 5px -> 4px -> 3px -> 1px)
    center_rows = [
        (18, 12, [glass[0], glass[1], blue[2], glass[2], glass[1], glass[1], glass[0]]),
        (19, 12, [glass[0], glass[2], blue[3], glass[3], blue[2], glass[1], glass[0]]),
        (20, 13, [glass[0], glass[6], glass[4], blue[3], glass[0]]),
        (21, 13, [glass[0], glass[6], blue[4], glass[2], glass[0]]),
        (22, 13, [glass[0], glass[5], glass[4], blue[2], glass[0]]),
        (23, 13, [glass[0], glass[6], blue[3], glass[2], glass[0]]),
        (24, 14, [glass[0], glass[6], glass[3], glass[0]]),
        (25, 14, [glass[0], glass[5], blue[3], glass[0]]),
        (26, 14, [glass[0], glass[5], glass[0]]),
        (27, 14, [glass[0], glass[4], glass[0]]),
        (28, 14, [glass[0], glass[3], glass[0]]),
        (29, 15, [glass[0]]),
    ]
    for y, x0, cols in center_rows:
        for i, col in enumerate(cols):
            c.px(x0 + i, y, col)

    # 3. Thick white birch round seat (x=4..27, top ellipse cy=8.0, bottom cy=15.0)
    cx, top_cy, rx, ry = 15.5, 8.0, 11.6, 4.2
    thickness = 7

    # Cylindrical white birch bark side wall + dark rough bark upper/lower rims
    for x in range(4, 28):
        nx = (x - cx) / rx
        if abs(nx) <= 1.0:
            dy = ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_top = int(round(top_cy + dy))
            y_bot = y_top + thickness
            for y in range(y_top, y_bot + 1):
                if x in (4, 27) or y == y_bot:
                    col = darkwood[0]
                elif y == y_bot - 1:
                    # Dark lower bark rim
                    col = darkwood[1] if (x + y) % 3 != 0 else wood[2]
                elif y <= y_top + 1:
                    # Prominent dark bark rim directly beneath cut wood and snow overhang
                    if x <= 14:
                        col = wood[2] if (x % 2 == 0) else darkwood[1]
                    else:
                        col = darkwood[1] if y == y_top + 1 else wood[3]
                else:
                    # White birch bark shaded across cylindrical volume
                    if x <= 6:
                        col = white[3]
                    elif x <= 11:
                        col = white[6] if x >= 8 else white[5]
                    elif x <= 16:
                        col = white[5] if x <= 13 else white[4]
                    elif x <= 20:
                        col = white[3]
                    elif x <= 23:
                        col = white[2]
                    else:
                        col = white[1]
                c.px(x, y, col)

    # Characteristic horizontal dark birch lenticels and branch-scar knot on bark face
    c.hline(7, 9, 14, wood[1])
    c.px(8, 14, darkwood[1])

    c.hline(11, 14, 16, darkwood[1])
    c.px(12, 15, wood[2])
    c.px(13, 15, darkwood[1])
    c.px(15, 16, wood[1])

    c.hline(16, 18, 14, wood[1])
    c.hline(20, 22, 16, darkwood[1])
    c.px(19, 16, stone[1])
    c.hline(23, 25, 13, darkwood[1])

    # Top cut wood surface of the birch round with dark outer bark rim & growth rings
    for y in range(3, 14):
        for x in range(4, 28):
            dx = (x - cx) / rx
            dy = (y - top_cy) / ry
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d >= 0.80:
                    # Dark outer bark collar encircling the cut birch wood
                    if y <= 7:
                        c.px(x, y, darkwood[0])
                    else:
                        c.px(x, y, wood[2] if x <= 16 else darkwood[1])
                else:
                    # Pale cream cut birch heartwood with subtle concentric growth rings
                    ring_d = math.sqrt(d)
                    if 0.42 <= ring_d <= 0.52 or ring_d <= 0.16:
                        c.px(x, y, cream[3] if x <= 18 else cream[2])
                    else:
                        c.px(x, y, cream[5] if x <= 17 else cream[4])

    # 4. Patch of snow blanketing upper-left/top of seat, exposing dark bark rim & wood below
    snow_pts = set()
    for y in range(3, 15):
        for x in range(4, 25):
            # Base ellipse matching top of round, clipped diagonally on front-right
            dx = (x - 14.2) / 10.4
            dy = (y - 7.3) / 4.3
            d = dx * dx + dy * dy
            # Cut back on front-right so pale cut wood + dark bark rim remain exposed
            diag_cut = (x - 15) * 0.28 + (y - 9) * 0.55
            if d <= 1.0 and diag_cut <= 1.55:
                snow_pts.add((x, y))

    # Add two soft scalloped snow drips overhanging the front-left dark bark rim
    for x in range(8, 13):
        snow_pts.add((x, 12))
    for x in range(9, 12):
        snow_pts.add((x, 13))
    for x in range(14, 17):
        snow_pts.add((x, 11))

    # Crisp cast shadow from snow patch onto exposed cut birch wood and dark bark rim
    for (x, y) in snow_pts:
        if (x, y + 1) not in snow_pts:
            below = c.get(x, y + 1)
            if below in (cream[5], cream[4], cream[3]):
                c.px(x, y + 1, cream[2])
            elif below in (wood[2], wood[3], white[5], white[6], white[4]):
                c.px(x, y + 1, darkwood[1])

    for (x, y) in sorted(snow_pts):
        is_edge = any(
            (x + ox, y + oy) not in snow_pts
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            # Darkest shade of coolwhite ramp outlines the snow patch cleanly
            c.px(x, y, coolwhite[0])
        else:
            # Smooth top-left lit snow volume with bright sunlit peak
            has_bottom_border = (x, y + 2) not in snow_pts or (x + 1, y + 1) not in snow_pts
            if has_bottom_border and y >= 9:
                c.px(x, y, coolwhite[2] if x >= 15 else coolwhite[3])
            elif 7 <= x <= 14 and 4 <= y <= 6:
                c.px(x, y, white[6])
            elif x <= 16 and y <= 8:
                c.px(x, y, coolwhite[5])
            elif x <= 19 and y <= 10:
                c.px(x, y, coolwhite[4])
            else:
                c.px(x, y, coolwhite[3])

    return c.img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-wool-wrapped-rocker": draw_wool_wrapped_rocker(),
        "fa-winter-cranberry-scoop": draw_winter_cranberry_scoop(),
        "fa-frozen-copse-stool": draw_frozen_copse_stool(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()