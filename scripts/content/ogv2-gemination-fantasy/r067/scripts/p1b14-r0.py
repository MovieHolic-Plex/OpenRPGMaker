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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def draw_rice_scoop_font() -> Image.Image:
    """32x32: Oversized square bronze grain scoop on a short stone foot,
    open top full of turquoise water, thick handle projecting to one side."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cha = PAL["cha"]
    teal = PAL["teal"]
    stone = PAL["stone"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft stepped opaque ground contact shadow
    for y in range(28, 31):
        for x in range(3, 24):
            d_out = ((x - 13.0) / 10.2) ** 2 + ((y - 29.0) / 1.8) ** 2
            d_in = ((x - 12.8) / 8.6) ** 2 + ((y - 28.8) / 1.3) ** 2
            if d_in <= 1.0:
                px(img, x, y, ink[0])
            elif d_out <= 1.0:
                px(img, x, y, pave[0])

    # 2. Short carved stone foot (x=4..20, y=25..29)
    # Recessed neck under scoop overhang
    px(img, 5, 25, stone[0])
    px(img, 19, 25, stone[0])
    for x in range(6, 19):
        px(img, x, 25, stone[1] if x >= 11 else stone[2])

    # Flared stone plinth top bevel (y=26)
    px(img, 4, 26, stone[0])
    px(img, 20, 26, stone[0])
    for x in range(5, 20):
        if x <= 7:
            c = stone[5]
        elif x <= 11:
            c = stone[4]
        elif x <= 15:
            c = stone[3]
        else:
            c = stone[2]
        px(img, x, 26, c)

    # Stone plinth front face with twin carved feet & center low arch (y=27..28)
    for y in (27, 28):
        px(img, 4, y, stone[0])
        px(img, 20, y, stone[0])
        # Left foot block
        for x in range(5, 10):
            if x == 9:
                c = stone[2] if y == 27 else stone[1]
            elif x <= 6 and y == 27:
                c = stone[5]
            elif y == 27:
                c = stone[4]
            else:
                c = stone[3]
            px(img, x, y, c)
        # Center recessed arch
        for x in range(10, 15):
            px(img, x, y, stone[2] if y == 27 else stone[0])
        # Right foot block
        for x in range(15, 20):
            if x == 15:
                c = stone[1]
            elif y == 27 and x <= 17:
                c = stone[3]
            elif y == 27:
                c = stone[2]
            else:
                c = stone[1]
            px(img, x, y, c)

    # Bottom outline of stone feet (y=29)
    hline(img, 4, 9, 29, stone[0])
    hline(img, 10, 14, 29, ink[0])
    hline(img, 15, 20, 29, stone[0])

    # 3. Thick projecting bronze handle on right side (x=21..30, y=10..18)
    # Mounting collar against right scoop wall (x=21..23, y=10..18)
    hline(img, 22, 23, 10, cha[0])
    hline(img, 22, 23, 18, cha[0])
    for x in (22, 23):
        px(img, x, 11, cha[6] if x == 22 else cha[5])
        px(img, x, 12, cha[5])
        px(img, x, 13, cha[4])
        px(img, x, 14, cha[3])
        px(img, x, 15, cha[3])
        px(img, x, 16, cha[2])
        px(img, x, 17, cha[1])

    # Stout square-section bronze handle shaft (x=24..27, y=11..17)
    hline(img, 24, 27, 11, cha[0])
    hline(img, 24, 27, 17, cha[0])
    for x in range(24, 28):
        px(img, x, 12, cha[6] if x <= 25 else cha[5])  # top plane
        px(img, x, 13, cha[5] if x <= 26 else cha[4])  # top plane
        px(img, x, 14, cha[6] if x == 24 else cha[4])  # front bevel ridge
        px(img, x, 15, cha[3])                         # front face
        px(img, x, 16, cha[2] if x <= 25 else cha[1])  # underside bevel

    # Flared bronze end-cap pommel (x=28..30, y=10..18)
    hline(img, 28, 29, 10, cha[0])
    hline(img, 28, 29, 18, cha[0])
    vline(img, 30, 11, 17, cha[0])
    for x in (28, 29):
        px(img, x, 11, cha[6] if x == 28 else cha[5])
        px(img, x, 12, cha[7] if x == 28 else cha[5])
        px(img, x, 13, cha[5] if x == 28 else cha[4])
        px(img, x, 14, cha[4] if x == 28 else cha[3])
        px(img, x, 15, cha[3])
        px(img, x, 16, cha[2])
        px(img, x, 17, cha[1])

    # 4. Oversized square bronze grain scoop (x=2..22, y=3..24)
    # 3/4 Top plane (y=3..14): slight perspective flare from x=3..21 at back to x=2..22 at front
    hline(img, 3, 21, 3, cha[0])
    for y in range(4, 15):
        lx = 3 if y <= 5 else 2
        rx = 21 if y <= 5 else 22
        px(img, lx, y, cha[0])
        if not (11 <= y <= 17 and rx == 22):
            px(img, rx, y, cha[0])
        else:
            # Contoured bronze joint shadow where thick handle meets scoop wall
            px(img, rx, y, cha[2] if y <= 13 else cha[1])

        for x in range(lx + 1, rx):
            if y == 4:
                c = cha[6] if x <= 11 else cha[5]
                px(img, x, y, c)
            elif y == 13:
                c = cha[6] if x <= 10 else (cha[5] if x <= 17 else cha[4])
                px(img, x, y, c)
            elif y == 14:
                c = cha[7] if x <= 7 else (cha[6] if x <= 15 else cha[5])
                px(img, x, y, c)
            else:
                # y in 5..12: side bronze walls vs open turquoise water basin (x=5..19)
                if x < 5:
                    px(img, x, y, cha[6] if x == 3 else cha[5])
                elif x > 19:
                    px(img, x, y, cha[5] if x == 20 else cha[4])

    # Top corner bracket gleams / bronze rivets
    px(img, 4, 4, cha[7])
    px(img, 5, 4, cha[7])
    px(img, 3, 6, cha[7])
    px(img, 3, 13, cha[7])
    px(img, 20, 4, cha[6])
    px(img, 21, 13, cha[6])

    # Open top basin full of turquoise water (x=5..19, y=5..12)
    for y in range(5, 13):
        for x in range(5, 20):
            if y == 5:
                c = teal[0] if x <= 8 else (teal[1] if x <= 16 else teal[2])
            elif x == 5:
                c = teal[1] if y <= 9 else teal[2]
            else:
                d = (x - 6) + (y - 6) * 1.4
                if d < 4.5:
                    c = teal[2]
                elif d < 11.5:
                    c = teal[3]
                else:
                    c = teal[4]
                if x == 19 and y <= 10:
                    c = teal[2] if y <= 7 else teal[3]
                elif y == 12 and 9 <= x <= 17:
                    c = teal[5] if 12 <= x <= 15 else teal[4]
            px(img, x, y, c)

    # Concentric water ripple & surface glints
    for rx_p, ry_p in [(9, 7), (10, 7), (14, 7), (15, 7), (8, 8), (8, 9), (16, 8), (16, 9), (13, 9)]:
        px(img, rx_p, ry_p, teal[4])
    for rx_p, ry_p in [(10, 10), (11, 10), (13, 10), (14, 10), (11, 8), (12, 8)]:
        px(img, rx_p, ry_p, teal[5])

    # Front face of bronze grain scoop (y=15..24, slight downward scoop taper)
    for y in range(15, 24):
        lx = 2 if y <= 18 else 3
        rx = 22 if y <= 18 else 21
        px(img, lx, y, cha[0])
        if y <= 17 and rx == 22:
            px(img, rx, y, cha[1])
        else:
            px(img, rx, y, cha[0])

        for x in range(lx + 1, rx):
            if y == 15:
                # Overhanging bronze lip front face
                c = cha[5] if x <= 9 else (cha[4] if x <= 16 else cha[3])
            elif y == 16:
                # Lip cast shadow
                c = cha[2] if x <= 11 else cha[1]
            elif y == 23:
                # Lower bronze base bevel
                c = cha[3] if x <= 10 else (cha[2] if x <= 16 else cha[1])
            else:
                # y in 17..22: reinforced corner straps + central bronze panel
                if x <= lx + 2:
                    c = cha[6] if x == lx + 1 else cha[5]
                elif x >= rx - 2:
                    c = cha[3] if x == rx - 2 else cha[2]
                else:
                    c = cha[5] if x <= 8 else (cha[4] if x <= 13 else (cha[3] if x <= 16 else cha[2]))
            px(img, x, y, c)

    # Bottom outline of bronze scoop (y=24)
    hline(img, 3, 21, 24, cha[0])

    # Corner strap rivets on front face
    for ry_r, lx_r, rx_r in [(18, 4, 20), (21, 5, 19)]:
        px(img, lx_r, ry_r, cha[7])
        px(img, lx_r, ry_r + 1, cha[3])
        px(img, rx_r, ry_r, cha[5])
        px(img, rx_r, ry_r + 1, cha[1])

    # Embossed ceremonial measure cartouche on front panel (x=9..15, y=18..21)
    hline(img, 9, 14, 18, cha[6])
    vline(img, 9, 18, 20, cha[6])
    hline(img, 10, 15, 21, cha[2])
    vline(img, 15, 19, 21, cha[2])
    rect(img, 10, 19, 14, 20, cha[3])
    px(img, 11, 19, cha[5])
    px(img, 13, 19, cha[5])
    px(img, 12, 20, cha[5])

    return img


def draw_braided_reed_bell() -> Image.Image:
    """32x32: Bell woven from golden reeds resting on its wide flared mouth,
    stout braided loop at crown, red cloth band around lower rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    yel = PAL["yellow"]
    red = PAL["red"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow under wide flared elliptical mouth
    for y in range(25, 31):
        for x in range(3, 30):
            d_out = ((x - 16.0) / 13.4) ** 2 + ((y - 27.4) / 3.1) ** 2
            d_in = ((x - 15.8) / 12.0) ** 2 + ((y - 27.2) / 2.4) ** 2
            if d_in <= 1.0:
                px(img, x, y, ink[0])
            elif d_out <= 1.0:
                px(img, x, y, pave[0])

    # Bell horizontal span by row y (symmetric around cx=15.5)
    def row_bounds(y: int) -> tuple[int, int]:
        if y == 7:
            return (12, 19)
        if y == 8:
            return (10, 21)
        if y == 9:
            return (9, 22)
        if 10 <= y <= 12:
            return (8, 23)
        if 13 <= y <= 15:
            return (7, 24)
        if 16 <= y <= 17:
            return (6, 25)
        if 18 <= y <= 19:
            return (5, 26)
        if 20 <= y <= 21:
            return (4, 27)
        return (3, 28)

    def curve_offset(x: int) -> int:
        nx = (x - 15.5) / 12.8
        return int(round(3.7 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    def bot_y(x: int) -> int:
        return 25 + curve_offset(x)

    # Pre-collect bell body pixels
    bell_pixels: set[tuple[int, int]] = set()
    for x in range(3, 29):
        by = bot_y(x)
        for y in range(7, by + 1):
            lx, rx = row_bounds(y)
            if lx <= x <= rx:
                bell_pixels.add((x, y))

    # 2. Render bell crown, woven golden reed body, red cloth band, and flared reed mouth
    for x, y in sorted(bell_pixels, key=lambda p: (p[1], p[0])):
        by = bot_y(x)
        lx, rx = row_bounds(y)
        is_boundary = (
            (x - 1, y) not in bell_pixels
            or (x + 1, y) not in bell_pixels
            or (x, y - 1) not in bell_pixels
            or (x, y + 1) not in bell_pixels
        )

        # Zone A: Red cloth band around the lower rim (4px tall, following 3/4 flare curve)
        if by - 6 <= y <= by - 3:
            if (x - 1, y) not in bell_pixels or (x + 1, y) not in bell_pixels:
                px(img, x, y, red[0])
            else:
                u = (x - 3.0) / 25.0
                if u < 0.08:
                    s = 3
                elif u < 0.44:
                    s = 4
                elif u < 0.68:
                    s = 3
                elif u < 0.86:
                    s = 2
                else:
                    s = 1

                if y == by - 6:
                    s = min(5, s + 1) if u < 0.72 else s
                elif y == by - 3:
                    s = max(1, s - 1)

                # Wrapped cloth overlap fold & tuck on left-front
                if x == 10 and y in (by - 5, by - 4):
                    s = 5
                elif x == 11 and y == by - 5:
                    s = 5
                elif x == 12 and y in (by - 5, by - 4):
                    s = 1

                px(img, x, y, red[s])
            continue

        # Zone B: Rolled golden-reed lower mouth lip resting on ground (by-2 .. by)
        if y >= by - 2:
            if is_boundary or y == by:
                px(img, x, y, yel[0])
            else:
                u = (x - 3.0) / 25.0
                twist = (x + y) % 3
                if u < 0.45:
                    s = 5 if twist == 0 else 4
                elif u < 0.72:
                    s = 4 if twist == 0 else 3
                else:
                    s = 2 if twist == 0 else 1
                px(img, x, y, yel[s])
            continue

        # Zone C: Golden-reed outer outline
        if is_boundary:
            px(img, x, y, yel[0])
            continue

        # Zone D: 3/4 Top Crown Plane (oval woven cap y=7..14)
        rc = math.sqrt(((x - 15.5) / 7.3) ** 2 + ((y - 10.5) / 3.4) ** 2)
        if rc <= 1.0:
            u_c = (x - 8.0) / 15.0
            if rc >= 0.80:
                # Raised braided crown rim
                s = 5 if u_c < 0.48 else (4 if u_c < 0.72 else 2)
            elif rc >= 0.42:
                spoke = int((math.atan2(y - 10.5, x - 15.5) + math.pi) * 3.5) % 2
                base_s = 4 if u_c < 0.50 else (3 if u_c < 0.78 else 2)
                s = min(5, base_s + spoke) if u_c < 0.65 else max(1, base_s - (1 - spoke))
            else:
                s = 3 if u_c < 0.55 else 2
            px(img, x, y, yel[s])
            continue

        # Zone E: Main woven golden-reed bell body (over-under plaiting texture)
        u = (x - lx) / max(1.0, float(rx - lx))
        if u < 0.12:
            s = 3
        elif u < 0.42:
            s = 4
        elif u < 0.66:
            s = 3
        elif u < 0.84:
            s = 2
        else:
            s = 1

        yc = y - curve_offset(x)
        course = yc // 2
        in_c = yc % 2
        bx = x + (course % 2) * 2
        in_b = bx % 3

        if in_c == 0 and in_b in (0, 1) and 0.10 <= u <= 0.70:
            s = min(5, s + 1)
        elif in_c == 1 and in_b == 2:
            s = max(1, s - 1)

        # Crisp shadow under the 3/4 crown rim
        rc_above = math.sqrt(((x - 15.5) / 7.3) ** 2 + ((y - 1 - 10.5) / 3.4) ** 2)
        if rc_above <= 1.0 and y >= 11:
            s = max(1, s - 1)

        px(img, x, y, yel[s])

    # 3. Stout braided loop at the crown (x=10..21, y=2..11) with open center arch
    # Outer & inner loop outlines (yel[0])
    hline(img, 13, 18, 2, yel[0])
    for x in (11, 12, 19, 20):
        px(img, x, 3, yel[0])
    for y in range(4, 9):
        px(img, 10, y, yel[0])
        px(img, 21, y, yel[0])
    hline(img, 14, 17, 5, yel[0])
    for y in range(6, 9):
        px(img, 13, y, yel[0])
        px(img, 18, y, yel[0])

    # Stout braided rope interior pixels
    braid_coords: list[tuple[int, int]] = []
    for x in range(13, 19):
        braid_coords.append((x, 3))
    for x in range(11, 21):
        braid_coords.append((x, 4))
    for x in (11, 12, 13, 18, 19, 20):
        braid_coords.append((x, 5))
    for y in range(6, 11):
        for x in (11, 12, 19, 20):
            braid_coords.append((x, y))

    for x, y in braid_coords:
        twist = (x + y) % 2
        if x <= 16:
            if y == 3 or (y == 4 and x <= 15):
                s = 5 if twist == 0 else 4
            else:
                s = 4 if twist == 0 else 3
        else:
            s = 4 if (twist == 0 and y <= 5) else (3 if twist == 0 else 2)
        px(img, x, y, yel[s])

    # Anchor bindings planting the stout braided loop into the 3/4 crown plane
    for x in (10, 13, 18, 21):
        px(img, x, 9, yel[1])
        px(img, x, 10, yel[1])
    for x in (11, 12, 19, 20):
        px(img, x, 11, yel[1])

    return img


def draw_wheel(img: Image.Image, cx: int, cy: int, is_far: bool = False) -> None:
    """Draws a 13x13 spoked cart wheel in 3/4 view with wood rim, red felloe accent, and brass hub."""
    wood = PAL["wood"]
    red = PAL["red"]
    yel = PAL["yellow"]

    # 1px 3/4 tire thickness on back-right rim
    for dy in range(-6, 6):
        for dx in range(-4, 8):
            dt = math.hypot(dx - 1.0, dy + 0.3)
            if 5.1 <= dt <= 6.3 and dx >= 1:
                px(img, cx + dx, cy + dy, wood[0] if dt >= 5.5 else wood[1])

    for dy in range(-6, 7):
        for dx in range(-6, 7):
            dist = math.hypot(dx, dy)
            if dist > 6.35:
                continue
            x, y = cx + dx, cy + dy
            lit = -dx - dy

            if dist >= 5.15:
                px(img, x, y, wood[0])
            elif dist >= 4.30:
                if is_far:
                    c = wood[4] if lit >= 2 else (wood[3] if lit >= -2 else wood[2])
                else:
                    c = wood[6] if lit >= 4 else (wood[5] if lit >= 0 else (wood[4] if lit >= -3 else wood[2]))
                px(img, x, y, c)
            elif dist >= 3.65:
                # Red lacquered inner felloe ring
                if is_far:
                    c = red[3] if lit >= 1 else (red[2] if lit >= -2 else red[1])
                else:
                    c = red[4] if lit >= 2 else (red[3] if lit >= -2 else red[2])
                px(img, x, y, c)
            elif dist <= 1.85:
                # Brass-capped center axle hub
                if dist <= 1.15:
                    if is_far:
                        c = yel[4] if lit >= 0 else yel[2]
                    else:
                        c = yel[5] if lit >= 1 else (yel[4] if lit >= -1 else yel[3])
                    px(img, x, y, c)
                else:
                    px(img, x, y, wood[1] if lit < 0 else wood[2])
            else:
                # 8 wooden spokes; leave inter-spoke gaps open so background/cart shows through
                if dx == 0 or dy == 0 or abs(dx) == abs(dy):
                    if is_far:
                        c = wood[3] if lit >= 0 else wood[2]
                    else:
                        c = wood[5] if lit >= 1 else (wood[4] if lit >= -2 else wood[3])
                    px(img, x, y, c)


def draw_offering_teapot_cart() -> Image.Image:
    """48x32: Broad white porcelain teapot on a low red two-wheel cart,
    curved spout extending over the drawbar, lid rising behind the front wheel."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wh = PAL["white"]
    red = PAL["red"]
    yel = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadows (far wheel, low cart underside, and front wheel)
    for y in range(20, 23):
        for x in range(32, 44):
            d = ((x - 37.5) / 5.5) ** 2 + ((y - 21.2) / 1.4) ** 2
            if d <= 0.55:
                px(img, x, y, ink[0])
            elif d <= 1.0:
                px(img, x, y, pave[0])

    for y in range(25, 31):
        for x in range(14, 40):
            # Ambient contact shadow beneath low cart chassis + front wheel base
            d_cart = ((x - 26.5) / 12.2) ** 2 + ((y - 26.2) / 1.8) ** 2
            d_fw_out = ((x - 25.0) / 7.2) ** 2 + ((y - 29.0) / 1.8) ** 2
            d_fw_in = ((x - 25.0) / 5.4) ** 2 + ((y - 29.0) / 1.2) ** 2
            if d_fw_in <= 1.0 or (y == 25 and 16 <= x <= 37):
                px(img, x, y, ink[0])
            elif d_fw_out <= 1.0 or d_cart <= 1.0:
                px(img, x, y, pave[0])

    # 2. Far wheel peeking clearly above/right of the low red cart bed (cx=37, cy=15)
    draw_wheel(img, 37, 15, is_far=True)

    # 3. Low red cart platform & two-shaft drawbar (cabinet 3/4 depth: dx=+6, dy=-6)
    # Far drawbar shaft (x=8..19, y=14..17)
    hline(img, 8, 19, 14, red[0])
    hline(img, 8, 19, 15, red[4])
    hline(img, 8, 19, 16, red[2])
    hline(img, 8, 18, 17, red[0])

    # Front drawbar yoke bar connecting (2, 21) to (8, 15)
    for i in range(7):
        bx, by = 2 + i, 21 - i
        px(img, bx - 1, by, red[0])
        px(img, bx, by - 1, red[0])
        px(img, bx, by, red[5])
        px(img, bx + 1, by, red[3])
        px(img, bx + 1, by + 1, red[1])
        px(img, bx + 2, by + 1, red[0])

    # Near drawbar shaft (x=2..13, y=20..23)
    px(img, 1, 21, red[0])
    px(img, 1, 22, red[0])
    hline(img, 2, 13, 20, red[0])
    for x in range(2, 14):
        px(img, x, 21, yel[4] if x == 2 else (red[5] if x <= 7 else red[4]))
        px(img, x, 22, red[3] if x <= 8 else red[2])
    hline(img, 2, 13, 23, red[0])

    # Low red cart bed top deck plane (y=15..20, front x=13..39 -> back x=19..45)
    hline(img, 19, 45, 15, red[0])
    for y in range(16, 21):
        t = 21 - y
        xl = 13 + t
        xr = 39 + t
        px(img, xl, y, red[0])
        px(img, xl + 1, y, red[5])
        for x in range(xl + 2, xr - 1):
            if y in (17, 19):
                c = red[3]
            elif x <= xl + 8:
                c = red[5]
            else:
                c = red[4]
            px(img, x, y, c)
        px(img, xr - 1, y, red[3])
        px(img, xr, y, red[0])

    # Cart front vertical rail face (x=13..39, y=21..24)
    for x in range(13, 40):
        if x in (13, 39):
            for y in range(21, 25):
                px(img, x, y, red[0])
        else:
            px(img, x, 21, red[5] if x <= 24 else red[4])
            px(img, x, 22, yel[4] if x in (15, 37) else (red[3] if x <= 28 else red[2]))
            px(img, x, 23, red[2] if x <= 22 else red[1])
            px(img, x, 24, red[0])

    # Cart right-end depth face connecting (39, 21..24) to (45, 15..18)
    for t in range(1, 7):
        rx_c = 39 + t
        ry_t = 21 - t
        if t == 6:
            vline(img, rx_c, ry_t, ry_t + 3, red[0])
        else:
            px(img, rx_c, ry_t, red[3])
            px(img, rx_c, ry_t + 1, red[2])
            px(img, rx_c, ry_t + 2, red[1])
            px(img, rx_c, ry_t + 3, red[0])

    # 4. Recessed teapot cradle ring shadow on the red cart deck
    for y in range(18, 21):
        for x in range(15, 34):
            d = ((x - 23.8) / 9.0) ** 2 + ((y - 19.0) / 1.6) ** 2
            if d <= 1.0:
                px(img, x, y, red[0] if y == 20 else red[1])

    # 5. Broad white porcelain teapot body, rear ear handle, and curved spout
    # Compact upper-right porcelain ear handle (x=33..36, y=7..12, clear of far wheel hub)
    for hx, hy in [(33, 7), (34, 7), (35, 7), (36, 8), (36, 9), (36, 10), (35, 11), (34, 12)]:
        px(img, hx, hy, wh[0])
    for hx, hy, hc in [
        (33, 8, wh[5]), (34, 8, wh[5]), (35, 8, wh[4]),
        (35, 9, wh[3]), (35, 10, wh[2]), (34, 11, wh[2]),
    ]:
        px(img, hx, hy, hc)
    px(img, 34, 9, wh[0])
    px(img, 34, 10, wh[0])

    # Broad white porcelain teapot body (cx=23.5, cy=13.4, rx=10.7, ry=7.1 -> x=13..34, y=6..20)
    pot_pixels: set[tuple[int, int]] = set()
    for y in range(6, 21):
        for x in range(13, 35):
            nx = (x - 23.5) / 10.7
            ny = (y - 13.4) / 7.2
            if nx * nx + ny * ny <= 1.0:
                pot_pixels.add((x, y))

    for x, y in pot_pixels:
        is_edge = (
            (x - 1, y) not in pot_pixels
            or (x + 1, y) not in pot_pixels
            or (x, y - 1) not in pot_pixels
            or (x, y + 1) not in pot_pixels
        )
        if is_edge:
            px(img, x, y, wh[0])
        else:
            nx = (x - 23.5) / 10.7
            ny = (y - 13.4) / 7.2
            r2 = min(1.0, nx * nx + ny * ny)
            sz = math.sqrt(max(0.0, 1.0 - r2))
            lit = nx * (-0.48) + ny * (-0.58) + sz * 0.66

            if lit > 0.78:
                c = wh[6]
            elif lit > 0.54:
                c = wh[5]
            elif lit > 0.28:
                c = wh[4]
            elif lit > 0.03:
                c = wh[3]
            elif lit > -0.24:
                c = wh[2]
            else:
                # Subtle glossy ceramic reflected bounce near lower-right curve
                c = wh[2] if (r2 > 0.76 and nx > 0.25 and ny > 0.20) else wh[1]

            # Subtle 3/4 shoulder glaze ridge separating broad top plane from front belly
            rs = ((x - 23.5) / 8.2) ** 2 + ((y - 9.8) / 3.0) ** 2
            if y >= 10 and 0.90 <= rs <= 1.12:
                c = wh[6] if x <= 21 else (wh[5] if x <= 26 else wh[3])
            elif y >= 9 and 0.74 <= rs < 0.90 and 17 <= x <= 29:
                c = wh[3] if x <= 23 else wh[2]

            px(img, x, y, c)

    # Curved white porcelain spout extending left over the drawbar (x=5..15, y=9..17)
    spout_map: dict[tuple[int, int], float] = {}
    steps = 80
    for i in range(steps + 1):
        t = i / float(steps)
        mt = 1.0 - t
        # Cubic Bezier from left teapot belly (14.5, 15.2) curving up-left over drawbar to (6.7, 9.9)
        cx_s = (mt ** 3) * 14.5 + 3 * (mt ** 2) * t * 10.6 + 3 * mt * (t ** 2) * 8.4 + (t ** 3) * 6.7
        cy_s = (mt ** 3) * 15.2 + 3 * (mt ** 2) * t * 16.0 + 3 * mt * (t ** 2) * 12.6 + (t ** 3) * 9.9
        rad = 2.35 * (1.0 - 0.43 * t)

        # Approximate normal pointing toward top-left of spout tube
        tx = 3 * (mt ** 2) * (-3.9) + 6 * mt * t * (-2.2) + 3 * (t ** 2) * (-1.7)
        ty = 3 * (mt ** 2) * (0.8) + 6 * mt * t * (-3.4) + 3 * (t ** 2) * (-2.7)
        tlen = max(1e-5, math.hypot(tx, ty))
        # Upward-left unit normal
        nx_u, ny_u = ty / tlen, -tx / tlen
        if ny_u > 0:
            nx_u, ny_u = -nx_u, -ny_u

        for yy in range(int(cy_s - rad - 1), int(cy_s + rad + 2)):
            for xx in range(int(cx_s - rad - 1), int(cx_s + rad + 2)):
                dd = math.hypot(xx - cx_s, yy - cy_s)
                if dd <= rad:
                    proj = ((xx - cx_s) * nx_u + (yy - cy_s) * ny_u) / max(0.5, rad)
                    if (xx, yy) not in spout_map or proj > spout_map[(xx, yy)]:
                        spout_map[(xx, yy)] = proj

    spout_set = set(spout_map.keys())
    pot_interior = {
        p for p in pot_pixels
        if (p[0] - 1, p[1]) in pot_pixels
        and (p[0] + 1, p[1]) in pot_pixels
        and (p[0], p[1] - 1) in pot_pixels
        and (p[0], p[1] + 1) in pot_pixels
    }

    for (x, y), proj in spout_map.items():
        is_spout_edge = any(
            nb not in spout_set and nb not in pot_interior
            for nb in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        )
        if is_spout_edge and x <= 13:
            px(img, x, y, wh[0])
        else:
            if proj > 0.35:
                c = wh[6] if 7 <= x <= 11 else wh[5]
            elif proj > -0.15:
                c = wh[4] if x >= 12 else wh[5]
            elif proj > -0.55:
                c = wh[3]
            else:
                c = wh[2]
            px(img, x, y, c)

    # Crisp spout mouth opening & root contour crease
    px(img, 6, 10, wh[0])
    px(img, 7, 9, wh[6])
    px(img, 13, 17, wh[2])
    px(img, 14, 17, wh[3])

    # 6. Domed white porcelain lid & round finial knob rising behind the front wheel (cx=24, y=2..9)
    # Recessed lid seat collar (x=19..29, y=6..9)
    for y in range(5, 10):
        for x in range(19, 30):
            r_seat = ((x - 24.0) / 5.3) ** 2 + ((y - 7.4) / 2.1) ** 2
            if 0.72 <= r_seat <= 1.05 and y >= 7:
                px(img, x, y, wh[0] if y == 9 or x in (19, 29) else wh[1])

    # Domed porcelain lid cap (x=19..29, y=4..8)
    lid_pixels: set[tuple[int, int]] = set()
    for y in range(4, 9):
        for x in range(19, 30):
            if ((x - 24.0) / 4.8) ** 2 + ((y - 6.6) / 2.3) ** 2 <= 1.0:
                lid_pixels.add((x, y))

    for x, y in lid_pixels:
        is_top_outline = (
            y <= 6
            and (
                (x - 1, y) not in lid_pixels
                or (x + 1, y) not in lid_pixels
                or (x, y - 1) not in lid_pixels
            )
        )
        if is_top_outline:
            px(img, x, y, wh[0])
        elif y == 8 and ((x - 1, y) not in lid_pixels or (x + 1, y) not in lid_pixels):
            px(img, x, y, wh[0])
        else:
            if x <= 22 and y <= 6:
                c = wh[6]
            elif x <= 25 and y <= 7:
                c = wh[5]
            elif x <= 27:
                c = wh[4] if y <= 6 else wh[3]
            else:
                c = wh[2]
            px(img, x, y, c)

    # Porcelain lid finial knob rising at apex (x=22..26, y=2..5)
    hline(img, 23, 25, 2, wh[0])
    px(img, 22, 3, wh[0])
    px(img, 23, 3, wh[6])
    px(img, 24, 3, wh[5])
    px(img, 25, 3, wh[3])
    px(img, 26, 3, wh[0])
    px(img, 22, 4, wh[0])
    px(img, 23, 4, wh[5])
    px(img, 24, 4, wh[4])
    px(img, 25, 4, wh[2])
    px(img, 26, 4, wh[0])
    px(img, 23, 5, wh[3])
    px(img, 24, 5, wh[2])
    px(img, 25, 5, wh[1])

    # 7. Front wheel in foreground (cx=25, cy=23 -> x=19..31, y=17..29)
    # Subtle wheel shadow cast onto red cart rail right behind it
    for y in range(21, 24):
        for x in range(25, 33):
            px(img, x, y, red[1] if y < 23 else red[0])

    draw_wheel(img, 25, 23, is_far=False)

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: pure black #000000 forbidden at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-rice-scoop-font", (32, 32), draw_rice_scoop_font()),
        ("fa-braided-reed-bell", (32, 32), draw_braided_reed_bell()),
        ("fa-offering-teapot-cart", (48, 32), draw_offering_teapot_cart()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()