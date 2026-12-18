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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        pset(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        pset(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0) or (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"Illegal RGB {(r, g, b)} at ({x}, {y})")


def draw_berry_boot_jug() -> Image.Image:
    """32x32 boot-shaped stoneware pitcher with plum-glazed toe spout, wide open cuff, flat sole, loop handle."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    st = PAL["stone"]
    pk = PAL["pink"]
    sl = PAL["soil"]
    sh = PAL["asphalt"]

    # 1. Opaque soft contact shadow beneath the flat sole
    hline(img, 5, 23, 28, sh[1])
    hline(img, 3, 25, 29, sh[1])
    hline(img, 6, 22, 29, sh[0])
    hline(img, 6, 22, 30, sh[1])
    hline(img, 9, 19, 30, sh[0])

    # 2. Loop handle rising behind the heel (right side, x=23..29, y=5..21)
    # Top arch rising behind the cuff/heel
    hline(img, 25, 27, 5, st[0])
    pset(img, 24, 6, st[0])
    pset(img, 25, 6, st[6])
    pset(img, 26, 6, st[5])
    pset(img, 27, 6, st[4])
    pset(img, 28, 6, st[0])

    pset(img, 24, 7, st[5])
    pset(img, 25, 7, st[0])
    pset(img, 26, 7, st[0])
    pset(img, 27, 7, st[5])
    pset(img, 28, 7, st[3])
    pset(img, 29, 7, st[0])

    # Vertical handle strap with open loop space
    for y in range(8, 18):
        pset(img, 26, y, st[0])
        pset(img, 27, y, st[5] if y < 13 else st[4])
        pset(img, 28, y, st[3] if y < 14 else st[2])
        pset(img, 29, y, st[0])

    # Lower handle return joining behind the heel
    pset(img, 25, 18, st[0])
    pset(img, 26, 18, st[3])
    pset(img, 27, 18, st[2])
    pset(img, 28, 18, st[1])
    pset(img, 29, 18, st[0])

    pset(img, 24, 19, st[3])
    pset(img, 25, 19, st[3])
    pset(img, 26, 19, st[2])
    pset(img, 27, 19, st[1])
    pset(img, 28, 19, st[0])

    pset(img, 24, 20, st[2])
    pset(img, 25, 20, st[1])
    pset(img, 26, 20, st[1])
    pset(img, 27, 20, st[0])

    hline(img, 24, 26, 21, st[0])

    # 3. Boot body spans (shaft, ankle, instep, heel, and foot)
    body_spans = {
        9: (13, 23),
        10: (13, 23),
        11: (13, 23),
        12: (13, 23),
        13: (12, 23),
        14: (11, 23),
        15: (9, 24),
        16: (8, 24),
        17: (3, 24),
        18: (2, 24),
        19: (2, 24),
        20: (3, 24),
        21: (3, 24),
        22: (3, 24),
        23: (3, 24),
        24: (3, 24),
        25: (4, 24),
    }

    # Wavy hand-dipped plum-glaze boundary on the toe/instep
    glaze_end_x = {
        16: 6,
        17: 11,
        18: 13,
        19: 14,
        20: 13,
        21: 12,
        22: 13,
        23: 14,
        24: 13,
        25: 12,
    }

    for y, (x0, x1) in body_spans.items():
        gx = glaze_end_x.get(y, -1)
        for x in range(x0, x1 + 1):
            is_glaze = x <= gx
            # Determine boundary/outline pixels
            up_span = body_spans.get(y - 1)
            dn_span = body_spans.get(y + 1)
            is_left = x == x0
            is_right = x == x1
            is_top = (y > 9) and (up_span is None or x < up_span[0] or x > up_span[1])
            is_bot = (y < 25) and (dn_span is None or x < dn_span[0] or x > dn_span[1])

            if is_left or is_right or is_top or is_bot:
                pset(img, x, y, pk[0] if is_glaze else st[0])
                continue

            if is_glaze:
                # Glossy plum glaze shading (3/4 top-down instep dome + rounded toe)
                if y <= 19 and x <= 11:
                    col = pk[4] if x <= 8 else pk[3]
                elif y <= 21:
                    col = pk[3] if x <= 9 else pk[2]
                elif y <= 23:
                    col = pk[2] if x <= 9 else pk[1]
                else:
                    col = pk[1]
                # Subtle dark drip lip right at the glaze edge
                if x == gx and y >= 19:
                    col = pk[1] if y >= 22 else pk[2]
                pset(img, x, y, col)
            else:
                # Rustic stoneware shaft, instep top plane, and heel
                if y == 9:
                    # Shadow groove directly beneath rolled cuff collar
                    col = st[3] if x <= 16 else (st[2] if x <= 20 else st[1])
                elif y <= 18 and x <= (16 if y >= 15 else 15):
                    # Top-left lit shaft & 3/4 top-facing instep slope
                    col = st[6] if (x <= 15 and y >= 14) or x == 14 else st[5]
                elif x <= 18:
                    col = st[4] if y <= 22 else st[3]
                elif x <= 21:
                    col = st[3] if y <= 21 else st[2]
                else:
                    col = st[2] if y <= 17 else st[1]
                pset(img, x, y, col)

    # Rustic stoneware clay speckles
    for sx, sy, sc in [(16, 12, st[3]), (19, 14, st[2]), (15, 21, st[3]), (20, 22, st[1]), (17, 18, st[4])]:
        pset(img, sx, sy, sc)

    # 4. Upturned plum-glazed toe pouring spout (3/4 top-down open pour lip at x=2..6, y=15..19)
    hline(img, 4, 6, 15, pk[0])
    pset(img, 3, 16, pk[0])
    pset(img, 4, 16, pk[4])
    pset(img, 5, 16, pk[5])
    pset(img, 6, 16, pk[3])
    pset(img, 7, 16, pk[0])
    # Dark spout pour channel seen from 3/4 above
    pset(img, 3, 17, pk[5])
    pset(img, 4, 17, pk[0])
    pset(img, 5, 17, pk[0])
    pset(img, 6, 17, pk[4])
    pset(img, 3, 18, pk[4])
    pset(img, 4, 18, pk[0])
    pset(img, 5, 18, pk[3])
    # Glossy ceramic specular glint on the plum dome
    pset(img, 7, 18, pk[5])
    pset(img, 8, 18, pk[5])
    pset(img, 6, 19, pk[5])
    pset(img, 7, 19, pk[4])

    # 5. Wide open cuff at top of shaft (3/4 top-down ellipse, x=12..24, y=2..8)
    draw.rectangle([15, 2, 21, 2], fill=st[0])
    hline(img, 13, 23, 3, st[0])
    hline(img, 15, 18, 3, st[6])
    hline(img, 19, 21, 3, st[5])

    for y in range(4, 9):
        pset(img, 12, y, st[0])
        pset(img, 24, y, st[0])

    # Hollow cuff interior (inverted lighting inside pitcher mouth)
    for y in (4, 5, 6):
        pset(img, 13, y, st[6] if y < 6 else st[5])
        pset(img, 23, y, st[4] if y == 4 else st[3])
        for x in range(14, 23):
            if y == 6 and 15 <= x <= 21:
                col = st[0]
            elif x <= 16:
                col = st[0]
            elif x <= 19:
                col = st[1]
            else:
                col = st[2]
            pset(img, x, y, col)

    # Front rim & thick rolled cuff collar (y=7..8)
    for x in range(13, 24):
        if x <= 17:
            pset(img, x, 7, st[6])
            pset(img, x, 8, st[5])
        elif x <= 20:
            pset(img, x, 7, st[5])
            pset(img, x, 8, st[4])
        elif x <= 22:
            pset(img, x, 7, st[4])
            pset(img, x, 8, st[2])
        else:
            pset(img, x, 7, st[2])
            pset(img, x, 8, st[1])
    hline(img, 13, 23, 9, st[0])
    hline(img, 14, 17, 9, st[3])
    hline(img, 18, 21, 9, st[2])
    pset(img, 22, 9, st[1])

    # 6. Flat stoneware/clay boot sole (y=26..28)
    hline(img, 4, 24, 26, sl[0])
    for x in range(5, 24):
        if x <= 11:
            welt = sl[4] if x % 2 == 1 else sl[3]
            sole = sl[3]
        elif x <= 16:
            welt = sl[3] if x % 2 == 1 else sl[2]
            sole = sl[2]
        else:
            welt = sl[2]
            sole = sl[1]
        pset(img, x, 26, welt)
        pset(img, x, 27, sole)
    # Subtle heel-block seam while keeping sole flat
    pset(img, 16, 27, sl[0])
    pset(img, 4, 27, sl[0])
    pset(img, 24, 27, sl[0])
    hline(img, 5, 23, 28, sl[0])

    return img


def draw_hare_ear_chair() -> Image.Image:
    """32x32 folk chair: two tall paddle-ended planks with wide notch, square rush seat, four white-bark birch legs."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    cd = PAL["cedar"]
    sw = PAL["straw"]
    wh = PAL["white"]
    wd = PAL["wood"]
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadows under all four legs
    for sx0, sx1, sy in [(1, 6, 26), (25, 30, 26), (6, 11, 29), (20, 25, 29)]:
        hline(img, sx0, sx1, sy, sh[1])
        hline(img, sx0 + 1, sx1 - 1, sy, sh[0])
        hline(img, sx0 + 1, sx1 - 1, sy + 1, sh[1])
    # Subtle soft floor shadow bridge beneath chair
    hline(img, 7, 24, 27, sh[1])

    # Helper to draw a rough birch leg with white bark, lenticels, and knot bumps
    def draw_birch_leg(x_left: int, y_top: int, y_bot: int, splay_dir: int, lit_left: bool) -> None:
        for y in range(y_top, y_bot + 1):
            dx = splay_dir if (splay_dir != 0 and y >= 21) else 0
            xl = x_left + dx
            xr = xl + 3
            if y == y_top or y == y_bot:
                hline(img, xl, xr, y, wh[0])
                continue
            pset(img, xl, y, wh[0])
            pset(img, xr, y, wh[0])
            if y == y_bot - 1:
                # Hint of raw inner birch wood at cut foot bottom
                pset(img, xl + 1, y, cd[5] if lit_left else cd[4])
                pset(img, xl + 2, y, cd[3])
            else:
                c1 = wh[6] if lit_left else wh[4]
                c2 = wh[4] if lit_left else wh[2]
                if y < y_top + 2 and y_top < 20:
                    c1, c2 = wh[3], wh[1]
                pset(img, xl + 1, y, c1)
                pset(img, xl + 2, y, c2)

    # 2. Back two rough birch legs (y=16..26, splaying 1px outward below seat)
    draw_birch_leg(3, 16, 26, splay_dir=-1, lit_left=True)
    draw_birch_leg(25, 16, 26, splay_dir=1, lit_left=False)

    # Rough bark knots on outer back legs
    pset(img, 1, 22, wh[0])
    pset(img, 2, 22, wh[5])
    pset(img, 30, 21, wh[0])
    pset(img, 29, 21, wh[3])

    # Birch side stretcher rungs connecting back legs to front legs (y=23..24)
    for rx in (5, 6):
        pset(img, rx, 22, wh[0])
        pset(img, rx, 23, wh[4])
        pset(img, rx, 24, wh[0])
    for rx in (25, 26):
        pset(img, rx, 22, wh[0])
        pset(img, rx, 23, wh[2])
        pset(img, rx, 24, wh[0])

    # 3. Two tall paddle-ended planks ("hare ears") with a wide notch between them (y=1..15)
    left_plank_spans = {
        1: (6, 11),
        2: (5, 12),
        3: (4, 12),
        4: (4, 12),
        5: (4, 12),
        6: (4, 12),
        7: (4, 12),
        8: (5, 12),
        9: (6, 11),
        10: (7, 11),
        11: (7, 11),
        12: (7, 11),
        13: (7, 11),
        14: (6, 12),
    }

    for y, (lx0, lx1) in left_plank_spans.items():
        # Left paddle plank
        for x in range(lx0, lx1 + 1):
            if y == 1 or x == lx0 or x == lx1:
                pset(img, x, y, cd[0])
            elif y == 2:
                # 3/4 top-plane thickness bevel
                pset(img, x, y, cd[6] if x < lx1 - 1 else cd[5])
            elif y == 8 and x == lx0 + 1:
                pset(img, x, y, cd[0])
            else:
                if x <= lx0 + 2:
                    col = cd[5] if y <= 7 else cd[4]
                elif x <= lx1 - 2:
                    col = cd[4] if (x + y) % 5 != 0 else cd[3]
                else:
                    col = cd[2]
                pset(img, x, y, col)

        # Right paddle plank (mirrored across x=15.5 -> 31 - x, leaving 6-8px wide open notch)
        rx0, rx1 = 31 - lx1, 31 - lx0
        for x in range(rx0, rx1 + 1):
            if y == 1 or x == rx0 or x == rx1:
                pset(img, x, y, cd[0])
            elif y == 2:
                # 3/4 top-plane thickness bevel
                pset(img, x, y, cd[5] if x < rx1 - 1 else cd[4])
            elif y == 8 and x == rx1 - 1:
                pset(img, x, y, cd[0])
            else:
                if x <= rx0 + 2:
                    col = cd[4]
                elif x <= rx1 - 2:
                    col = cd[3] if (x + y) % 5 != 0 else cd[2]
                else:
                    col = cd[1]
                pset(img, x, y, col)

    # Wood grain streaks & dowel pegs on the two paddle planks
    vline(img, 8, 4, 7, cd[3])
    vline(img, 9, 9, 13, cd[3])
    vline(img, 22, 4, 7, cd[2])
    vline(img, 22, 9, 13, cd[2])
    pset(img, 7, 5, cd[6])
    pset(img, 21, 5, cd[5])

    # Back wooden crest/seat rail bridging the base of the wide notch at y=14..15
    hline(img, 12, 19, 13, cd[0])
    hline(img, 7, 24, 14, cd[4])
    hline(img, 12, 19, 14, cd[5])
    pset(img, 6, 14, cd[0])
    pset(img, 25, 14, cd[0])

    # 4. Square woven rush seat in 3/4 top-down perspective (x=6..25, y=15..23)
    hline(img, 6, 25, 15, sw[0])
    for y in range(16, 22):
        pset(img, 6, y, sw[0])
        pset(img, 25, y, sw[0])
        dy_top = y - 16
        dy_bot = 21 - y
        for x in range(7, 25):
            dx_left = (x - 7) // 3
            dx_right = (24 - x) // 3
            # 4-quadrant diagonal X rush weave
            if dx_left == dy_top or dx_right == dy_top or dx_left == dy_bot or dx_right == dy_bot:
                col = sw[5] if (x < 16 and y < 19) else sw[1]
            elif dy_top < dx_left and dy_top < dx_right:
                # Top quadrant (horizontal strands, brightest)
                col = sw[5] if (x + y) % 2 == 0 else sw[4]
            elif dy_bot < dx_left and dy_bot < dx_right:
                # Bottom quadrant (horizontal strands, mid-shaded)
                col = sw[3] if (x + y) % 2 == 0 else sw[2]
            elif x < 16:
                # Left quadrant (vertical strands, warm lit)
                col = sw[4] if y % 2 == 0 else sw[3]
            else:
                # Right quadrant (vertical strands, shaded)
                col = sw[2] if y % 2 == 0 else sw[1]
            pset(img, x, y, col)

    # Rolled woven rush front edge (y=22) + wooden under-rail (y=23..24)
    pset(img, 6, 22, sw[0])
    pset(img, 25, 22, sw[0])
    for x in range(7, 25):
        if x < 16:
            pset(img, x, 22, sw[4] if x % 2 == 0 else sw[2])
        else:
            pset(img, x, 22, sw[3] if x % 2 == 0 else sw[1])
    hline(img, 7, 24, 23, sw[0])
    hline(img, 10, 21, 23, cd[2])
    hline(img, 10, 21, 24, cd[0])

    # 5. Front two rough birch legs with white bark (x=7..10 and x=21..24, y=21..29)
    draw_birch_leg(7, 21, 29, splay_dir=0, lit_left=True)
    draw_birch_leg(21, 21, 29, splay_dir=0, lit_left=False)

    # Rough bark bumps on front legs
    pset(img, 6, 25, wh[0])
    pset(img, 7, 25, wh[5])
    pset(img, 25, 26, wh[0])
    pset(img, 24, 26, wh[2])

    # Dark horizontal birch bark lenticel marks across all four white-barked legs
    birch_marks = [
        (4, 18, wd[0]),
        (3, 21, wd[2]),
        (4, 24, wd[0]),
        (26, 19, wd[0]),
        (28, 22, wd[2]),
        (27, 24, wd[0]),
        (8, 23, wd[0]),
        (9, 25, wd[2]),
        (8, 27, wd[0]),
        (22, 23, wd[0]),
        (23, 25, wd[0]),
        (22, 27, wd[2]),
    ]
    for bx, by, bc in birch_marks:
        pset(img, bx, by, bc)

    return img


def draw_splitwood_drum() -> Image.Image:
    """48x16 hollow chestnut log on two low wooden feet, broad black playing slit across honey top, solid round end."""
    img = Image.new("RGBA", (48, 16), TRANSPARENT)

    wd = PAL["wood"]
    ch = PAL["cha"]
    dw = PAL["darkwood"]
    fw = PAL["floorwood"]
    yl = PAL["yellow"]
    cd = PAL["cedar"]
    ik = PAL["ink"]
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadows under the round end and two low wooden feet
    hline(img, 4, 12, 13, sh[1])
    hline(img, 11, 20, 14, sh[1])
    hline(img, 13, 18, 14, sh[0])
    hline(img, 12, 40, 15, sh[1])
    hline(img, 13, 19, 15, sh[0])
    hline(img, 32, 41, 14, sh[1])
    hline(img, 33, 38, 14, sh[0])
    hline(img, 32, 39, 15, sh[0])
    hline(img, 40, 44, 13, sh[1])

    # 2. Two low carved darkwood cradle feet (left foot x=13..18, right foot x=33..38, y=11..14)
    for fx in (13, 33):
        hline(img, fx, fx + 5, 14, dw[0])
        for y in (12, 13):
            pset(img, fx, y, dw[0])
            pset(img, fx + 1, y, dw[5] if y == 12 else dw[4])
            pset(img, fx + 2, y, dw[4])
            pset(img, fx + 3, y, dw[3])
            pset(img, fx + 4, y, dw[2] if y == 12 else dw[1])
            pset(img, fx + 5, y, dw[0])
        # Outer cradle horns hugging the log at y=11
        pset(img, fx - 1, 12, dw[0])
        pset(img, fx, 11, dw[0])
        pset(img, fx + 1, 11, dw[5])
        pset(img, fx + 4, 11, dw[2])
        pset(img, fx + 5, 11, dw[0])

    # 3. Hollow chestnut log barrel & honey-colored split top (x=11..45, y=1..12)
    barrel_spans = {
        1: (11, 42),
        2: (12, 43),
        3: (12, 44),
        4: (13, 45),
        5: (13, 45),
        6: (13, 45),
        7: (13, 45),
        8: (13, 45),
        9: (12, 45),
        10: (12, 44),
        11: (11, 43),
        12: (10, 42),
    }

    for y, (x0, x1) in barrel_spans.items():
        for x in range(x0, x1 + 1):
            if y == 1:
                # Top outline along split honey deck and right bark cap
                pset(img, x, y, fw[0] if x <= 41 else wd[0])
            elif y == 12:
                pset(img, x, y, wd[0])
            elif x == x1 or (y in (2, 3, 10, 11) and x >= x1 - 1 and (y == 2 or y == 11)):
                pset(img, x, y, wd[0])
            elif 2 <= y <= 6 and x <= 41:
                # Honey-colored split/planed top plane (~42% of log height)
                if y == 2:
                    col = yl[5] if x <= 28 else fw[5]
                elif y == 6:
                    # Bright front chamfer edge where split honey top meets dark chestnut bark
                    col = yl[5] if x <= 25 else (yl[4] if x <= 35 else fw[5])
                else:
                    if (x + y * 3) % 7 == 0:
                        col = fw[4]
                    elif x <= 26:
                        col = yl[4]
                    else:
                        col = fw[5]
                pset(img, x, y, col)
            else:
                # Rich chestnut-bark front cylinder & right rounded bark bulkhead
                if x >= 42:
                    # Curved right bark end cap
                    if y <= 4:
                        col = wd[4] if x == 42 else wd[3]
                    elif y <= 8:
                        col = wd[3] if x == 42 else wd[2]
                    else:
                        col = wd[1]
                elif y == 7:
                    # Rough split bark upper rim directly under honey top
                    col = wd[2] if x % 4 == 0 else (ch[5] if x <= 28 else wd[4])
                elif y == 8:
                    col = ch[5] if (x <= 24 and x % 5 != 0) else ch[4]
                elif y == 9:
                    col = wd[4] if (x + 2) % 6 != 0 else wd[3]
                elif y == 10:
                    col = wd[3] if x % 5 != 0 else wd[2]
                else:
                    col = wd[1]
                pset(img, x, y, col)

    # Chestnut bark furrow details across front face
    for bx, by, bc in [
        (17, 8, wd[3]),
        (18, 8, wd[3]),
        (23, 9, wd[2]),
        (24, 9, wd[2]),
        (25, 9, wd[2]),
        (30, 8, ch[3]),
        (31, 8, ch[3]),
        (35, 10, wd[1]),
        (36, 10, wd[1]),
        (20, 10, wd[2]),
        (28, 10, wd[2]),
    ]:
        pset(img, bx, by, bc)

    # 4. Broad black playing slit cut across the honey-colored top (x=15..40, y=3..5)
    # Recessed wood bevel framing the slit
    pset(img, 15, 3, fw[2])
    pset(img, 15, 4, fw[2])
    pset(img, 40, 3, fw[1])
    pset(img, 40, 4, fw[1])
    hline(img, 16, 39, 2, yl[5])

    # Broad dark hollow slit opening (using darkest non-black ramp shades darkwood[0] & ink[0])
    for x in range(16, 40):
        pset(img, x, 3, dw[0])
        pset(img, x, 4, dw[0] if x % 6 != 0 else ik[0])

    # Third slit row widening the resonant chambers with a central slit-drum striking tongue
    for x in range(17, 26):
        pset(img, x, 5, dw[0])
    for x in range(29, 39):
        pset(img, x, 5, dw[0])
    pset(img, 16, 5, fw[3])
    pset(img, 39, 5, fw[2])
    # Honey-wood resonant tongue tab at x=26..28, y=5
    pset(img, 26, 5, yl[5])
    pset(img, 27, 5, yl[5])
    pset(img, 28, 5, fw[4])

    # 5. Solid round end facing front-left (12x12 circular log cross-section at x=2..13, y=1..12)
    end_spans = {
        1: (5, 10),
        2: (4, 11),
        3: (3, 12),
        4: (2, 13),
        5: (2, 13),
        6: (2, 13),
        7: (2, 13),
        8: (2, 13),
        9: (2, 13),
        10: (3, 12),
        11: (4, 11),
        12: (5, 10),
    }
    cx, cy = 7.5, 6.5
    for y, (ex0, ex1) in end_spans.items():
        for x in range(ex0, ex1 + 1):
            dist = math.hypot(x - cx, y - cy)
            is_edge = (
                y in (1, 12)
                or x in (ex0, ex1)
                or (y in (2, 11) and x in (ex0 + 1, ex1 - 1) and dist > 5.2)
            )
            if is_edge:
                pset(img, x, y, wd[0])
            elif dist >= 4.4:
                # Outer chestnut bark ring encircling the solid round end
                pset(img, x, y, wd[4] if (x + y < 14) else wd[2])
            elif dist < 1.1:
                # Central heartwood pith
                pset(img, x, y, fw[1])
            elif dist < 2.2:
                # Inner heartwood ring
                pset(img, x, y, fw[4] if (x <= 7 and y <= 6) else fw[3])
            elif 2.7 <= dist <= 3.3:
                # Distinct concentric growth ring
                pset(img, x, y, fw[3] if (x <= 7 and y <= 6) else fw[2])
            else:
                # Outer honey sapwood face
                if x <= 8 and y <= 7:
                    col = yl[4] if dist < 3.6 else fw[5]
                else:
                    col = fw[4] if dist < 3.7 else cd[3]
                pset(img, x, y, col)

    # Radial wood check detail on solid round end
    pset(img, 8, 8, fw[2])
    pset(img, 9, 9, fw[2])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-berry-boot-jug", (32, 32), draw_berry_boot_jug()),
        ("fa-lodge-hare-ear-chair", (32, 32), draw_hare_ear_chair()),
        ("fa-lodge-splitwood-drum", (48, 16), draw_splitwood_drum()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()