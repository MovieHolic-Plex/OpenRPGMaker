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
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_potion_tube_block() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = PAL["wood"]
    DW = PAL["darkwood"]
    G = PAL["glass"]
    CW = PAL["coolwhite"]
    R = PAL["red"]
    O = PAL["orange"]
    Y = PAL["yellow"]
    B = PAL["blue"]
    PK = PAL["pink"]
    INK = PAL["ink"]

    # Soft grounded contact shadow beneath the walnut block
    draw.rectangle([2, 29, 29, 29], fill=DW[0])
    draw.rectangle([4, 30, 27, 30], fill=INK[0])
    put(img, 2, 29, INK[0])
    put(img, 29, 29, INK[0])

    # Low walnut block with subtle 3/4 top-plane foreshortening (y=12..28, x=1..30)
    # Top plane back edge (y=12)
    draw.rectangle([3, 12, 28, 12], fill=W[0])

    # Top plane row y=13 (tapered x=2..29)
    put(img, 2, 13, W[0])
    put(img, 29, 13, W[0])
    for x in range(3, 29):
        if x < 12:
            c = W[5]
        elif x < 22:
            c = W[4]
        else:
            c = W[3]
        put(img, x, 13, c)

    # Top plane rows y=14..16 (full width x=1..30)
    for y in range(14, 17):
        put(img, 1, y, W[0])
        put(img, 30, y, W[0])
        for x in range(2, 30):
            if x < 11:
                c = W[5]
            elif x < 21:
                c = W[4]
            else:
                c = W[3]
            put(img, x, y, c)

    # Subtle walnut wood grain on top plane
    for gx, gy, gc in [
        (3, 14, W[6]), (4, 14, W[6]), (11, 13, W[4]), (12, 13, W[4]),
        (19, 16, W[3]), (20, 16, W[3]), (27, 15, W[2]), (28, 15, W[2]),
    ]:
        put(img, gx, gy, gc)

    # Front bevel of top plane (y=17) catching top-left light
    put(img, 1, 17, W[0])
    put(img, 30, 17, W[0])
    for x in range(2, 30):
        if x < 16:
            c = W[6]
        elif x < 25:
            c = W[5]
        else:
            c = W[4]
        put(img, x, 17, c)

    # Walnut front face (y=18..28, x=1..30)
    for y in range(18, 28):
        put(img, 1, y, W[0])
        put(img, 30, y, W[0])
    draw.rectangle([2, 28, 29, 28], fill=W[0])

    # Upper wood bridge rail (y=18)
    for x in range(2, 30):
        if x < 13:
            c = W[3]
        elif x < 23:
            c = W[2]
        else:
            c = W[1]
        put(img, x, 18, c)
    put(img, 3, 18, W[4])
    put(img, 4, 18, W[4])
    put(img, 11, 18, W[3])
    put(img, 19, 18, W[2])

    # Left and right front walnut posts (x=2..3 and x=28..29, y=19..27)
    for y in range(19, 28):
        put(img, 2, y, W[3] if y < 25 else W[2])
        put(img, 3, y, W[2])
        put(img, 28, y, W[2] if y < 23 else W[1])
        put(img, 29, y, W[1])
    put(img, 2, 20, W[4])
    put(img, 2, 23, W[4])
    put(img, 28, 21, W[3])

    # Lower front walnut base rail (y=27)
    for x in range(2, 30):
        if x < 14:
            c = W[2]
        elif x < 24:
            c = W[1]
        else:
            c = DW[2]
        put(img, x, 27, c)
    put(img, 5, 27, W[3])
    put(img, 6, 27, W[3])
    put(img, 14, 27, W[2])
    put(img, 15, 27, W[2])

    # One broad cutout in front (x=4..27, y=19..26)
    for y in range(19, 26):
        for x in range(4, 28):
            if y == 19:
                c = DW[0]
            elif x == 4:
                # Inner left wall faces away from top-left light
                c = DW[0]
            elif x == 27:
                # Inner right wall faces toward top-left light, showing wood depth
                c = W[3] if y < 24 else W[2]
            else:
                c = DW[1] if (x + y) % 5 != 0 else DW[2]
            put(img, x, y, c)

    # Cutout inner bottom sill/ledge (y=26, x=4..27) catching upward bounce light
    for x in range(4, 28):
        if x == 4:
            c = W[2]
        elif x < 18:
            c = W[4]
        else:
            c = W[3]
        put(img, x, 26, c)

    # Three thumb-thick (6px wide) glass tubes at staggered heights
    # (x0, y_top, kind)
    tubes = [
        (5, 4, "red"),
        (13, 1, "yellow"),
        (21, 6, "blue"),
    ]

    for x0, y_top, kind in tubes:
        # 3/4 oval glass mouth rim (3 rows tall)
        for dx in range(1, 5):
            put(img, x0 + dx, y_top, G[0])

        put(img, x0, y_top + 1, G[0])
        put(img, x0 + 1, y_top + 1, G[6])
        put(img, x0 + 2, y_top + 1, G[2])
        put(img, x0 + 3, y_top + 1, G[2])
        put(img, x0 + 4, y_top + 1, G[4])
        put(img, x0 + 5, y_top + 1, G[0])

        put(img, x0, y_top + 2, G[0])
        put(img, x0 + 1, y_top + 2, G[6])
        put(img, x0 + 2, y_top + 2, G[6])
        put(img, x0 + 3, y_top + 2, G[5])
        put(img, x0 + 4, y_top + 2, G[3])
        put(img, x0 + 5, y_top + 2, G[0])

        # Clear glass shaft poking out above the walnut block (y_top+3 .. 14)
        for y in range(y_top + 3, 15):
            put(img, x0, y, G[0])
            put(img, x0 + 1, y, CW[5] if y == y_top + 4 else G[6])
            put(img, x0 + 2, y, G[4])
            put(img, x0 + 3, y, G[3])
            put(img, x0 + 4, y, G[3] if y % 3 == 0 else G[2])
            put(img, x0 + 5, y, G[0])

        # Drilled socket hole on walnut top plane (y=14..16)
        if x0 - 1 >= 2:
            put(img, x0 - 1, 14, DW[1])
        if x0 + 6 <= 29:
            put(img, x0 + 6, 14, DW[1])
        put(img, x0, 15, W[0])
        put(img, x0 + 1, 15, G[6])
        put(img, x0 + 2, 15, G[4])
        put(img, x0 + 3, 15, G[3])
        put(img, x0 + 4, 15, G[2])
        put(img, x0 + 5, 15, W[0])
        for dx in range(1, 5):
            put(img, x0 + dx, 16, W[0])

        # Tube & colored liquid visible through the broad front cutout (y=19..26)
        if kind == "red":
            # Shadowed glass under rail at y=19
            put(img, x0, 19, G[0])
            put(img, x0 + 1, 19, G[4])
            put(img, x0 + 2, 19, G[2])
            put(img, x0 + 3, 19, G[1])
            put(img, x0 + 4, 19, G[1])
            put(img, x0 + 5, 19, G[0])
            # 3/4 meniscus at y=20
            put(img, x0, 20, R[0])
            put(img, x0 + 1, 20, R[5])
            put(img, x0 + 2, 20, R[5])
            put(img, x0 + 3, 20, R[4])
            put(img, x0 + 4, 20, R[3])
            put(img, x0 + 5, 20, R[0])
            # Glowing red potion column y=21..25
            for y in range(21, 26):
                put(img, x0, y, R[0])
                put(img, x0 + 1, y, PK[5] if y == 21 else R[5])
                put(img, x0 + 2, y, R[4])
                put(img, x0 + 3, y, R[3])
                put(img, x0 + 4, y, R[2])
                put(img, x0 + 5, y, R[0])
            # Rounded glass tube bottom resting in sill socket at y=26
            put(img, x0, 26, DW[1])
            put(img, x0 + 1, 26, R[1])
            put(img, x0 + 2, 26, R[2])
            put(img, x0 + 3, 26, R[1])
            put(img, x0 + 4, 26, R[0])
            put(img, x0 + 5, 26, DW[0])

        elif kind == "yellow":
            # Honey-yellow meniscus at y=19
            put(img, x0, 19, Y[0])
            put(img, x0 + 1, 19, Y[5])
            put(img, x0 + 2, 19, Y[5])
            put(img, x0 + 3, 19, Y[4])
            put(img, x0 + 4, 19, O[4])
            put(img, x0 + 5, 19, Y[0])
            # Honey-yellow potion column y=20..25
            for y in range(20, 26):
                put(img, x0, y, Y[0])
                put(img, x0 + 1, y, Y[5])
                put(img, x0 + 2, y, Y[4])
                put(img, x0 + 3, y, Y[3])
                put(img, x0 + 4, y, O[3] if y < 23 else Y[2])
                put(img, x0 + 5, y, Y[0])
            # Rounded bottom at y=26
            put(img, x0, 26, DW[1])
            put(img, x0 + 1, 26, Y[1])
            put(img, x0 + 2, 26, Y[2])
            put(img, x0 + 3, 26, Y[1])
            put(img, x0 + 4, 26, Y[0])
            put(img, x0 + 5, 26, DW[0])

        elif kind == "blue":
            # Shadowed glass under rail at y=19
            put(img, x0, 19, G[0])
            put(img, x0 + 1, 19, G[4])
            put(img, x0 + 2, 19, G[2])
            put(img, x0 + 3, 19, G[1])
            put(img, x0 + 4, 19, G[1])
            put(img, x0 + 5, 19, G[0])
            # 3/4 meniscus at y=20
            put(img, x0, 20, B[0])
            put(img, x0 + 1, 20, B[5])
            put(img, x0 + 2, 20, B[5])
            put(img, x0 + 3, 20, B[4])
            put(img, x0 + 4, 20, B[3])
            put(img, x0 + 5, 20, B[0])
            # Sapphire blue potion column y=21..25
            for y in range(21, 26):
                put(img, x0, y, B[0])
                put(img, x0 + 1, y, CW[5] if y == 21 else B[5])
                put(img, x0 + 2, y, B[4])
                put(img, x0 + 3, y, B[3])
                put(img, x0 + 4, y, B[2])
                put(img, x0 + 5, y, B[0])
            # Rounded bottom at y=26
            put(img, x0, 26, DW[1])
            put(img, x0 + 1, 26, B[1])
            put(img, x0 + 2, 26, B[2])
            put(img, x0 + 3, 26, B[1])
            put(img, x0 + 4, 26, B[0])
            put(img, x0 + 5, 26, DW[0])

    return img


def draw_ribbon_kelp_vat() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    CHA = PAL["cha"]
    FW = PAL["floorwood"]
    O = PAL["orange"]
    Y = PAL["yellow"]
    F = PAL["foliage"]
    INK = PAL["ink"]

    cx = 15.5

    # 1. Soft oval contact shadow under base (y=26..30)
    for y in range(26, 31):
        for x in range(2, 30):
            d = ((x - cx) / 12.6) ** 2 + ((y - 28.0) / 2.6) ** 2
            if d <= 1.0:
                put(img, x, y, INK[0] if d > 0.65 else CHA[0])

    # 2. Broad oval clay vat body swept from rim ellipse down to curved 3/4 base
    body_mask: set[tuple[int, int]] = set()
    steps = 60
    for i in range(steps + 1):
        t = i / steps
        cy_s = 8.4 + t * 15.1
        rx_s = 14.3 - (t ** 1.45) * 2.9 + math.sin(t * math.pi) * 0.45
        ry_s = 5.1 - t * 0.4
        for y in range(3, 30):
            for x in range(1, 31):
                if ((x - cx) / rx_s) ** 2 + ((y - cy_s) / ry_s) ** 2 <= 1.0:
                    body_mask.add((x, y))

    rim_mask: set[tuple[int, int]] = set()
    inner_mask: set[tuple[int, int]] = set()
    liq_mask: set[tuple[int, int]] = set()

    for y in range(2, 16):
        for x in range(0, 32):
            ro = ((x - cx) / 14.5) ** 2 + ((y - 8.3) / 5.2) ** 2
            if ro <= 1.0:
                rim_mask.add((x, y))
            ri = ((x - cx) / 11.6) ** 2 + ((y - 8.4) / 3.5) ** 2
            if ri <= 1.0:
                inner_mask.add((x, y))
            rl = ((x - cx) / 11.5) ** 2 + ((y - 9.5) / 3.3) ** 2
            if rl <= 1.0 and ri <= 1.0:
                liq_mask.add((x, y))

    full_vat = body_mask | rim_mask

    # Shade clay vat body
    for (x, y) in body_mask:
        is_outer = any(
            (x + dx, y + dy) not in full_vat
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            put(img, x, y, CHA[0])
            continue

        nx = (x - cx) / 14.2
        # Curved wheel-thrown clay groove following 3/4 ellipse curvature
        y_band = 21.0 - 2.6 * (1.0 - max(0.0, 1.0 - nx * nx) ** 0.5)
        band_diff = y - y_band

        if (x, y - 1) in rim_mask and (x, y) not in rim_mask:
            # Crisp overhang shadow directly beneath the ochre rim
            col = CHA[1] if nx < 0.45 else CHA[0]
        elif -0.55 <= band_diff < 0.45:
            # Incised potter's groove
            col = CHA[2] if nx < 0.2 else CHA[1]
        elif 0.45 <= band_diff < 1.45:
            # Lit lower ridge of groove
            if nx < -0.15:
                col = CHA[6]
            elif nx < 0.35:
                col = CHA[5]
            else:
                col = CHA[3]
        else:
            if -0.68 <= nx <= -0.22 and 14 <= y <= 19:
                col = CHA[6]
            elif nx < -0.05:
                col = CHA[5]
            elif nx < 0.35:
                col = CHA[4]
            elif nx < 0.68:
                col = CHA[3]
            else:
                col = CHA[2]
            if y >= 26 and col in (CHA[5], CHA[4]):
                col = CHA[3]
        put(img, x, y, col)

    # Subtle clay texture speckles
    for sx, sy, sc in [(6, 18, CHA[4]), (17, 17, CHA[5]), (22, 19, CHA[2]), (24, 23, CHA[1])]:
        if (sx, sy) in body_mask:
            put(img, sx, sy, sc)

    # 3. Broad ochre rim (y=3..13)
    ochre_ring = rim_mask - inner_mask
    for (x, y) in ochre_ring:
        touches_air = any(
            (x + dx, y + dy) not in full_vat
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        touches_front_body = (y > 8.3) and ((x, y + 1) not in rim_mask)
        touches_inner = any(
            (x + dx, y + dy) in inner_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        nx = (x - cx) / 14.5
        ny = (y - 8.3) / 5.2

        if touches_air:
            col = FW[0]
        elif touches_front_body:
            col = FW[0] if nx > 0.35 else FW[1]
        elif touches_inner:
            col = FW[1] if (nx < 0.1 and ny < 0.1) else FW[2]
        else:
            light = -0.65 * nx - 0.55 * ny
            if light > 0.42:
                col = Y[4]
            elif light > 0.14:
                col = FW[5]
            elif light > -0.18:
                col = FW[4]
            elif light > -0.45:
                col = FW[3]
            else:
                col = FW[2]
        put(img, x, y, col)

    # 4. Exposed inner back clay wall above amber liquid + glowing amber liquid
    for (x, y) in inner_mask - liq_mask:
        nx = (x - cx) / 11.6
        # Inside hollow vat: left inner wall is shaded, right inner wall catches top-left light
        if nx < -0.15:
            col = CHA[2]
        elif nx < 0.35:
            col = CHA[3]
        else:
            col = CHA[4]
        put(img, x, y, col)

    for (x, y) in liq_mask:
        rl = math.sqrt(((x - cx) / 11.5) ** 2 + ((y - 9.5) / 3.3) ** 2)
        nx = (x - cx) / 11.5
        if (x, y - 1) not in liq_mask:
            col = O[1] if nx < 0.1 else O[2]
        elif rl > 0.86:
            col = O[2] if nx < 0.25 else O[1]
        elif nx < -0.15:
            col = O[4]
        elif nx < 0.42:
            col = O[3]
        else:
            col = O[2]
        put(img, x, y, col)

    # Amber liquid surface shimmer & translucent golden glow
    for lx, ly, lc in [
        (7, 8, O[5]), (8, 8, Y[5]), (9, 8, O[5]),
        (13, 7, O[4]), (14, 7, O[5]), (15, 7, O[5]),
        (15, 10, O[5]), (16, 10, Y[5]), (17, 10, O[5]),
        (21, 10, O[4]), (22, 10, O[4]),
    ]:
        if (lx, ly) in liq_mask:
            put(img, lx, ly, lc)

    # 5. Kelp Ribbon 1: coiling half-submerged in the amber liquid on the right-center
    ribbon1_pixels = [
        (16, 9, O[1]),
        (17, 8, F[0]), (17, 9, F[1]), (17, 10, O[1]),
        (18, 7, F[0]), (18, 8, F[3]), (18, 9, F[2]), (18, 10, F[0]),
        (19, 7, F[0]), (19, 8, F[4]), (19, 9, F[2]), (19, 10, O[5]),
        (20, 7, F[0]), (20, 8, F[4]), (20, 9, F[1]), (20, 10, O[5]),
        (21, 7, F[0]), (21, 8, F[3]), (21, 9, F[1]), (21, 10, F[0]),
        (22, 8, F[0]), (22, 9, F[3]), (22, 10, F[1]),
        (23, 8, F[0]), (23, 9, F[2]), (23, 10, F[0]),
        (24, 9, F[1]), (24, 10, O[1]),
    ]
    for px, py, pc in ribbon1_pixels:
        put(img, px, py, pc)

    # 6. Kelp Ribbon 2: emerging from amber liquid, folded over the ochre rim,
    #    and trailing halfway down the front face of the clay vat (down to y=21..22)
    ribbon2_rows = {
        8:  [(9, O[1]), (10, F[1]), (11, F[1]), (12, O[5])],
        9:  [(9, F[0]), (10, F[2]), (11, F[2]), (12, F[1]), (13, F[0])],
        10: [(9, F[0]), (10, F[3]), (11, F[3]), (12, F[2]), (13, F[0])],
        # Fold cresting over the lit ochre rim (y=11..13)
        11: [(9, F[0]), (10, F[4]), (11, F[5]), (12, F[4]), (13, F[2]), (14, F[0])],
        12: [(9, F[0]), (10, F[4]), (11, F[4]), (12, F[3]), (13, F[2]), (14, F[0])],
        13: [(9, F[0]), (10, F[2]), (11, F[2]), (12, F[1]), (13, F[1]), (14, F[0]), (15, FW[1])],
        # Trailing wavy halfway down the front face (y=14..21) + cast shadow on clay wall
        14: [(8, F[0]), (9, F[3]), (10, F[3]), (11, F[2]), (12, F[1]), (13, F[0]), (14, CHA[1])],
        15: [(8, F[0]), (9, F[4]), (10, F[3]), (11, F[2]), (12, F[1]), (13, F[0]), (14, CHA[1])],
        16: [(8, F[0]), (9, F[3]), (10, F[3]), (11, F[2]), (12, F[0]), (13, CHA[1])],
        17: [(9, F[0]), (10, F[3]), (11, F[2]), (12, F[2]), (13, F[0]), (14, CHA[1])],
        18: [(9, F[0]), (10, F[4]), (11, F[3]), (12, F[2]), (13, F[0]), (14, CHA[1])],
        19: [(9, F[0]), (10, F[3]), (11, F[2]), (12, F[1]), (13, F[0]), (14, CHA[1])],
        20: [(9, F[0]), (10, F[2]), (11, F[2]), (12, F[0]), (13, CHA[1])],
        21: [(10, F[0]), (11, F[1]), (12, F[0]), (13, CHA[1])],
        22: [(10, F[0]), (11, F[0]), (12, CHA[1])],
    }
    for py, entries in ribbon2_rows.items():
        for px, pc in entries:
            put(img, px, py, pc)

    return img


def draw_split_saffron_crocus() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    T = {
        ".":  (0, 0, 0, 0),
        "V0": PAL["ink"][0],       # #1a1226 darkest violet outline & contact shadow
        "V1": PAL["ink"][1],       # #2b203f deep violet shadow
        "V2": PAL["ink"][2],       # #3d2f52 mid-dark violet
        "VP": PAL["rooftile"][1],  # #562945 warm deep plum inner throat
        "C1": PAL["concrete"][1],  # #544c68 mid violet
        "W0": PAL["white"][0],     # #6e6a84 soft lavender-violet
        "V4": PAL["navy"][4],      # #5a68a8 vibrant crocus violet
        "W1": PAL["white"][1],     # #9490a4 bright lavender
        "V5": PAL["navy"][5],      # #8690c4 luminous lilac-violet
        "W2": PAL["white"][2],     # #b4b0be pale lilac rim highlight
        "O0": PAL["orange"][0],    # #4a2028 darkest orange outline
        "O2": PAL["orange"][2],    # #a85420 deep saffron orange
        "O3": PAL["orange"][3],    # #d07a2c rich vivid orange
        "O4": PAL["orange"][4],    # #e8a448 bright vivid orange
        "O5": PAL["orange"][5],    # #f6cc7c glowing saffron-gold highlight
        "F0": PAL["foliage"][0],   # #0e2024 darkest green outline
        "F1": PAL["foliage"][1],   # #163428 deep green shadow
        "F2": PAL["foliage"][2],   # #204c2c dark tuft green
        "F3": PAL["foliage"][3],   # #2f6a36 mid green
        "F4": PAL["foliage"][4],   # #4b8c3c lit green blade
        "F5": PAL["foliage"][5],   # #73b83e bright green tip highlight
    }

    grid = [
        ".  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .",
        ".  .  .  .  .  V0 V0 V0 V0 V0 .  .  .  .  .  .",
        ".  .  .  .  V0 W2 W1 V5 W1 V4 V0 .  .  .  .  .",
        ".  .  V0 V0 W1 V4 C1 VP C1 V2 V2 V0 V0 .  .  .",
        ".  V0 W2 W1 C1 V1 VP O3 VP V1 W1 V4 V2 V0 .  .",
        ".  V0 W2 V5 W1 V2 VP O4 VP V1 W0 C1 V2 V0 .  .",
        ".  V0 W1 V4 W0 V1 O5 O3 O4 V1 C1 V2 V1 V0 .  .",
        ".  V0 W0 C1 V2 O5 O4 V1 O4 O3 V2 V1 V1 V0 .  .",
        ".  .  V0 C1 V2 O4 O3 V0 O3 O2 V1 V1 V0 .  .  .",
        ".  F0 .  V0 V1 O0 O0 V0 O0 O0 V1 V0 .  F0 .  .",
        ".  F0 F5 F0 V0 F4 F3 F3 F2 F1 V0 F0 F4 F0 .  .",
        ".  .  F0 F4 F3 F4 F4 F3 F2 F2 F3 F3 F1 F0 .  .",
        ".  F0 F5 F4 F3 F3 F2 F2 F1 F2 F2 F1 F3 F2 F0 .",
        ".  .  F0 F2 F2 F3 F2 F1 F1 F1 F2 F1 F1 F0 .  .",
        ".  .  .  F0 F0 F1 F0 F0 F0 F1 F0 F0 .  .  .  .",
        ".  .  .  .  V0 V0 V0 V0 V0 V0 V0 .  .  .  .  .",
    ]

    for y, row_str in enumerate(grid):
        tokens = row_str.split()
        if len(tokens) != 16:
            raise ValueError(f"Row {y} has {len(tokens)} tokens instead of 16")
        for x, tok in enumerate(tokens):
            col = T[tok]
            if col[3] == 255:
                put(img, x, y, col)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-potion-tube-block", (32, 32), draw_potion_tube_block()),
        ("fa-ribbon-kelp-vat", (32, 32), draw_ribbon_kelp_vat()),
        ("fa-split-saffron-crocus", (16, 16), draw_split_saffron_crocus()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()