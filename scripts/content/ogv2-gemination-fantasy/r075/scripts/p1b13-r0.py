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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgba(c)[:3] for shades in PALETTE.values() for c in shades
}


def put_px(img: Image.Image, x: int, y: int, hex_color: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, hex_color: str) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=hex_to_rgba(hex_color))


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def draw_tavern_beanbag_toss() -> Image.Image:
    """32x32: Sloping red plank board on short rear feet, large round hole near raised end, square ochre beanbag at its foot."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    R = PALETTE["red"]
    W = PALETTE["wood"]
    Y = PALETTE["yellow"]
    INK = PALETTE["ink"]
    PAV = PALETTE["pavement"]

    # 1. Contact shadows on floor
    # Far (north-west) rear foot contact shadow
    for sx in range(3, 7):
        put_px(img, sx, 23, INK[0] if 3 <= sx <= 5 else PAV[0])
    put_px(img, 2, 23, PAV[0])
    put_px(img, 4, 24, PAV[0])

    # Near (south-west) rear foot contact shadow
    for sx in range(6, 12):
        put_px(img, sx, 27, INK[0] if 7 <= sx <= 10 else PAV[0])
    for sx in range(7, 11):
        put_px(img, sx, 28, PAV[0])

    # Board foot & beanbag contact shadow on lower-right
    for sx in range(18, 30):
        put_px(img, sx, 26, PAV[0])
    for sx in range(19, 30):
        put_px(img, sx, 27, INK[0] if 20 <= sx <= 28 else PAV[0])
    for sx in range(21, 30):
        put_px(img, sx, 28, INK[0] if 22 <= sx <= 28 else PAV[0])
    for sx in range(22, 29):
        put_px(img, sx, 29, PAV[0])

    # 2. Short rear feet under raised left end (staggered in 3/4 depth)
    # Back-left rear foot (x=3..5, y=17..23, shaded behind)
    for fy in range(17, 23):
        put_px(img, 3, fy, W[0])
        put_px(img, 4, fy, W[3] if fy >= 19 else W[2])
        put_px(img, 5, fy, W[1] if fy == 18 else W[0])
    for fx in range(3, 6):
        put_px(img, fx, 23, W[0])

    # Front-left rear foot (x=7..10, y=19..27, foreground lit left edge)
    for fy in range(19, 27):
        put_px(img, 7, fy, W[0])
        if fy <= 20:
            put_px(img, 8, fy, W[3])
            put_px(img, 9, fy, W[2])
        else:
            put_px(img, 8, fy, W[5] if fy <= 23 else W[4])
            put_px(img, 9, fy, W[3] if fy <= 24 else W[2])
        put_px(img, 10, fy, W[0])
    for fx in range(7, 11):
        put_px(img, fx, 27, W[0])

    # Small wooden cross-brace shadow under raised frame between feet
    for bx in range(5, 8):
        put_px(img, bx, 19, W[1])
        put_px(img, bx, 20, W[0])

    # 3. Sloping red plank board (x=2..24, raised on left, sloping down to right foot)
    def yt_at(x: int) -> int:
        return 3 + round((x - 2) * 8 / 22)

    for x in range(2, 25):
        yt = yt_at(x)
        apron_h = 3 if x <= 19 else 2

        if x == 2:
            # Left raised end vertical edge
            for y in range(yt, yt + 13 + apron_h):
                put_px(img, x, y, R[0])
            continue
        if x == 24:
            # Right foot vertical edge
            for y in range(yt, yt + 13 + apron_h):
                put_px(img, x, y, R[0])
            continue

        # Top edge outline
        put_px(img, x, yt, R[0])

        # 3 lengthwise planks on top surface (yt+1 .. yt+11)
        for dy in range(1, 12):
            y = yt + dy
            if x == 3:
                # Top-left raised end bevel highlight
                col = R[5] if dy in (1, 2, 5, 9) else R[4]
            elif dy == 4 or dy == 8:
                # Plank seams
                col = R[1] if x < 20 else R[0]
            elif dy in (1, 5, 9):
                # Upper catch-light edge of each plank
                if dy == 1:
                    col = R[5] if x < 14 else R[4]
                elif dy == 5:
                    col = R[4] if x < 16 else R[3]
                else:
                    col = R[4] if x < 12 else R[3]
            elif dy == 11:
                # Front top lip bevel before front face
                col = R[4] if x < 13 else R[3]
            else:
                # Plank body shading from top-left light to lower-right
                shade = (x - 3) * 0.08 + dy * 0.09
                if shade < 1.05:
                    col = R[4]
                elif shade < 2.05:
                    col = R[3]
                else:
                    col = R[2]
            put_px(img, x, y, col)

        # Subtle wood grain streaks & plank dowel pins
        if x in (14, 15, 16) and (yt + 2) < 32:
            put_px(img, x, yt + 2, R[3])
        if x in (16, 17, 18):
            put_px(img, x, yt + 6, R[2])
        if x in (4, 22):
            for peg_dy in (2, 6, 10):
                put_px(img, x, yt + peg_dy, R[1])

        # Corner crease between top deck and front vertical apron
        put_px(img, x, yt + 12, R[1] if x < 19 else R[0])

        # Front vertical plank thickness / apron
        for ady in range(1, apron_h):
            ay = yt + 12 + ady
            if ady == 1:
                acol = R[2] if x < 14 else R[1]
            else:
                acol = R[1]
            put_px(img, x, ay, acol)

        # Bottom outline of front apron
        put_px(img, x, yt + 12 + apron_h, R[0])

    # 4. Large round hole near the raised end
    hx = 9.5
    rx_h, ry_h = 3.6, 2.95

    def hole_d2(px: float, py: float) -> float:
        hy = 8.7 + (px - 2.0) * (8.0 / 22.0)
        return ((px - hx) / rx_h) ** 2 + ((py - hy) / ry_h) ** 2

    for x in range(5, 15):
        hy_cur = 8.7 + (x - 2.0) * (8.0 / 22.0)
        for y in range(6, 17):
            d2 = hole_d2(x, y)
            if d2 < 0.96:
                # Inside hole: upper 2px crescent shows cut plank thickness, lower shows dark void
                if hole_d2(x, y - 1) >= 0.96:
                    put_px(img, x, y, R[1] if x <= 9 else R[2])
                elif hole_d2(x, y - 2) >= 0.96:
                    put_px(img, x, y, W[1] if x <= 9 else W[2])
                else:
                    put_px(img, x, y, INK[0] if d2 < 0.65 else W[0])
            elif d2 < 1.42:
                # Crisp rim outline on upper-left, bright catch-light on lower-right lip
                if (x - hx) * 0.7 + (y - hy_cur) < 0.25:
                    put_px(img, x, y, R[0])
                else:
                    put_px(img, x, y, R[5] if x <= 11 else R[4])

    # 5. Square ochre beanbag at its foot (x=21..29, y=21..28)
    # Pinched square cushion silhouette in 3/4 view
    for bx in range(21, 30):
        put_px(img, bx, 21, Y[0])
    for by in range(22, 28):
        put_px(img, 21, by, Y[0])
        put_px(img, 29, by, Y[0])
    for bx in range(22, 29):
        put_px(img, bx, 28, Y[0])

    # Top square fabric face (x=22..28, y=22..25)
    for by in range(22, 26):
        for bx in range(22, 29):
            if by == 22:
                col = Y[5] if bx in (22, 23) else (Y[4] if bx <= 26 else Y[3])
            elif by == 23:
                if bx == 25:
                    col = Y[2]  # subtle center bean dimple
                elif bx <= 24:
                    col = Y[4]
                else:
                    col = Y[3]
            elif by == 24:
                col = Y[4] if bx == 22 else (Y[3] if bx <= 26 else Y[2])
            else:
                col = Y[3] if bx <= 25 else Y[2]
            put_px(img, bx, by, col)

    # Pinched corner stitch highlights
    put_px(img, 21, 21, Y[0])
    put_px(img, 22, 22, Y[5])
    put_px(img, 28, 22, Y[4])
    put_px(img, 22, 25, Y[4])

    # Plump front seam & shaded bottom thickness (y=26..27)
    for bx in range(22, 29):
        # Stitched side seam at y=26
        put_px(img, bx, 26, Y[1] if bx % 2 == 1 else Y[2])
        # Shaded lower belly at y=27
        put_px(img, bx, 27, Y[1])
    put_px(img, 28, 25, Y[1])

    return img


def draw_malted_bread_hamper() -> Image.Image:
    """32x32: Three-lobed willow hamper holding one round malt loaf in each lobe, deep gaps between flour-dusted domes."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(107)
    S = PALETTE["straw"]
    M = PALETTE["floorwood"]
    DW = PALETTE["darkwood"]
    C = PALETTE["cream"]
    INK = PALETTE["ink"]
    PAV = PALETTE["pavement"]

    # Lobe centers: Back-Left (A), Back-Right (B), Front-Center (C)
    lobes_basket = [
        (9.2, 9.8, 6.6, 4.9),   # Back-Left outer willow rim
        (21.8, 9.8, 6.6, 4.9),  # Back-Right outer willow rim
        (15.5, 15.6, 7.2, 5.1), # Front-Center outer willow rim
    ]
    loaves = [
        (9.3, 9.2, 4.95, 3.95),  # Back-Left malt loaf dome
        (21.7, 9.2, 4.95, 3.95), # Back-Right malt loaf dome
        (15.5, 14.9, 5.35, 4.15),# Front-Center malt loaf dome
    ]

    # 1. Contact shadows under the three lobes
    for sx in range(4, 11):
        put_px(img, sx, 23, INK[0] if 5 <= sx <= 9 else PAV[0])
    for sx in range(5, 10):
        put_px(img, sx, 24, PAV[0])

    for sx in range(21, 28):
        put_px(img, sx, 23, INK[0] if 22 <= sx <= 26 else PAV[0])
    for sx in range(22, 27):
        put_px(img, sx, 24, PAV[0])

    for sx in range(9, 23):
        put_px(img, sx, 29, INK[0] if 10 <= sx <= 21 else PAV[0])
    for sx in range(11, 21):
        put_px(img, sx, 30, PAV[0])

    # 2. Back braided willow rims for Left and Right lobes + dark interior pocket
    for y in range(4, 18):
        for x in range(2, 30):
            d_bl = ((x - 9.2) / 6.6) ** 2 + ((y - 9.8) / 4.9) ** 2
            d_br = ((x - 21.8) / 6.6) ** 2 + ((y - 9.8) / 4.9) ** 2
            d_fc = ((x - 15.5) / 7.2) ** 2 + ((y - 15.6) / 5.1) ** 2
            d_min = min(d_bl, d_br, d_fc)
            if d_min <= 1.0:
                if d_min >= 0.77:
                    put_px(img, x, y, S[0])
                elif d_min >= 0.56:
                    # Braided top rim beads
                    braid = (x + y) % 3
                    if x < 13:
                        col = S[5] if braid == 0 else (S[4] if braid == 1 else S[3])
                    elif x <= 18:
                        col = S[3] if braid == 0 else S[2]
                    else:
                        col = S[4] if braid == 0 else (S[3] if braid == 1 else S[2])
                    put_px(img, x, y, col)
                else:
                    # Deep dark interior hollow of hamper
                    put_px(img, x, y, DW[0])

    # 3. Left & Right lobes' woven willow front walls (y=10..23)
    # Left lobe wall (x=3..9)
    for x in range(3, 10):
        y_top = 10 + int(max(0.0, (5.5 - abs(x - 6.0)) * 0.45))
        if x <= 4:
            y_top = 10 + (4 - x)
        y_bot = 22 if x in (4, 9) else (20 if x == 3 else 23)
        for y in range(y_top, y_bot + 1):
            if x == 3 or y == y_bot:
                put_px(img, x, y, S[0])
            elif x == 9:
                # Deep vertical cleft joining front lobe
                put_px(img, x, y, S[0] if y >= 15 else S[1])
            elif y <= y_top + 1:
                # Braided side-front rim
                put_px(img, x, y, S[5] if (x + y) % 2 == 0 else S[4])
            elif y == y_top + 2:
                put_px(img, x, y, S[1])
            elif y == y_bot - 1:
                put_px(img, x, y, S[3] if x <= 6 else S[2])
            else:
                # Over-under willow wicker weave
                row = (y - 13)
                stake = (x + (row // 2)) % 3 == 0
                if row % 2 == 0:
                    col = S[2] if stake else (S[4] if x <= 6 else S[3])
                else:
                    col = S[1] if stake else (S[3] if x <= 6 else S[2])
                put_px(img, x, y, col)

    # Right lobe wall (x=22..28, shaded right side)
    for x in range(22, 29):
        y_top = 10 + int(max(0.0, (5.5 - abs(x - 25.0)) * 0.45))
        if x >= 27:
            y_top = 10 + (x - 27)
        y_bot = 22 if x in (22, 27) else (20 if x == 28 else 23)
        for y in range(y_top, y_bot + 1):
            if x == 28 or y == y_bot:
                put_px(img, x, y, S[0])
            elif x == 22:
                put_px(img, x, y, S[0] if y >= 15 else S[1])
            elif y <= y_top + 1:
                put_px(img, x, y, S[4] if (x + y) % 2 == 0 else S[3])
            elif y == y_top + 2:
                put_px(img, x, y, S[1])
            elif y == y_bot - 1:
                put_px(img, x, y, S[2] if x <= 25 else S[1])
            else:
                row = (y - 13)
                stake = (x + (row // 2)) % 3 == 0
                if row % 2 == 0:
                    col = S[1] if stake else (S[3] if x <= 25 else S[2])
                else:
                    col = S[1] if stake else S[2]
                put_px(img, x, y, col)

    # 4. Three round flour-dusted malt loaves with deep Y-shaped gaps between domes
    for y in range(5, 20):
        for x in range(4, 28):
            dists = []
            for idx, (lx, ly, lrx, lry) in enumerate(loaves):
                d = math.sqrt(((x - lx) / lrx) ** 2 + ((y - ly) / lry) ** 2)
                dists.append((d, idx))
            dists.sort(key=lambda t: t[0])
            d1, idx1 = dists[0]
            d2, _ = dists[1]

            if d1 > 1.0:
                continue

            # Carve deep dark gaps between adjacent domes
            if d2 - d1 < 0.11:
                put_px(img, x, y, DW[0])
                continue
            if d2 - d1 < 0.20:
                put_px(img, x, y, M[0] if d1 < 0.85 else DW[0])
                continue

            lx, ly, lrx, lry = loaves[idx1]
            nx = (x - lx) / lrx
            ny = (y - ly) / lry

            # Outer outline of dome
            if d1 >= 0.87:
                put_px(img, x, y, DW[0] if (nx > 0.35 or ny > 0.45) else M[0])
                continue

            # Baker's slash score mark across top center of each dome
            on_slash = abs((nx * 0.75 + ny * 0.85) + 0.05) < 0.13 and (-0.38 <= (nx - ny) <= 0.35)

            # Flour-dusted crown centered slightly toward top-left of each dome
            flour_r = math.sqrt((nx + 0.10) ** 2 + (ny + 0.16) ** 2)
            dust_speck = (flour_r < 0.68) and (rng.random() < 0.52)

            if on_slash:
                put_px(img, x, y, M[3] if nx < 0 else M[2])
            elif flour_r < 0.50 or dust_speck:
                # Sifted cream/white flour dusting shaded with top-left light
                f_light = -nx * 0.55 - ny * 0.65
                if f_light > 0.22:
                    put_px(img, x, y, C[6])
                elif f_light > -0.08:
                    put_px(img, x, y, C[5])
                elif f_light > -0.32:
                    put_px(img, x, y, C[4])
                else:
                    put_px(img, x, y, C[3])
            else:
                # Rich glossy malted brown bread crust
                nz = math.sqrt(max(0.0, 1.0 - d1 * d1))
                light = (-0.52 * nx - 0.58 * ny + 0.62 * nz)
                if idx1 == 1:
                    light -= 0.07  # right lobe receives slightly less top-left light
                if light > 0.62:
                    put_px(img, x, y, M[4])
                elif light > 0.38:
                    put_px(img, x, y, M[3])
                elif light > 0.14:
                    put_px(img, x, y, M[2])
                else:
                    put_px(img, x, y, M[1])

    # Reinforce the deep central trefoil pocket & top V-notch gap
    for gy in range(6, 12):
        for gx in (15, 16):
            if gy <= 7:
                put_px(img, gx, gy, S[0] if gy == 6 else DW[0])
            else:
                put_px(img, gx, gy, DW[0])

    # 5. Front-Center lobe braided willow rim & woven basket wall (x=8..23, y=15..28)
    for x in range(8, 24):
        dx = abs(x - 15.5)
        # Front rim arches smoothly forward/downward in 3/4 view
        y_rim = int(round(18.6 - 0.045 * (dx * dx)))
        y_bot = int(round(28.3 - 0.085 * (dx * dx)))

        if x in (8, 23):
            for y in range(max(15, y_rim), y_bot + 1):
                put_px(img, x, y, S[0])
            continue

        # Top rim shadow crease against front loaf base
        put_px(img, x, y_rim - 1, S[0] if dx > 5.5 else S[1])

        # Chunky 2px braided willow rim
        for ry_off in (0, 1):
            ry = y_rim + ry_off
            braid = (x + ry_off) % 3
            if x <= 15:
                col = S[5] if braid == 0 else (S[4] if braid == 1 else S[3])
            elif x <= 19:
                col = S[4] if braid == 0 else (S[3] if braid == 1 else S[2])
            else:
                col = S[3] if braid == 0 else S[2]
            put_px(img, x, ry, col)

        # Under-rim shadow line
        put_px(img, x, y_rim + 2, S[1])

        # Woven willow front wall below rim
        for y in range(y_rim + 3, y_bot):
            if y == y_bot - 1:
                # Braided foot ring
                put_px(img, x, y, S[3] if x <= 15 else (S[2] if x <= 19 else S[1]))
            else:
                row = y - 19
                stake = (x + (row // 2)) % 3 == 0
                if x <= 14:
                    col = S[2] if stake else (S[4] if row % 2 == 0 else S[3])
                    if x in (10, 11, 12) and row % 2 == 0 and not stake:
                        col = S[5]
                elif x <= 18:
                    col = S[1] if stake else (S[3] if row % 2 == 0 else S[2])
                else:
                    col = S[1] if stake else (S[2] if row % 2 == 0 else S[1])
                put_px(img, x, y, col)

        # Bottom outline of front lobe
        put_px(img, x, y_bot, S[0])

    return img


def draw_barrel_lid_washstand() -> Image.Image:
    """32x32: Circular oak cask lid on splayed legs around recessed cream washbowl, broad blue towel over forward rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PALETTE["wood"]
    CED = PALETTE["cedar"]
    DW = PALETTE["darkwood"]
    C = PALETTE["cream"]
    B = PALETTE["blue"]
    INK = PALETTE["ink"]
    PAV = PALETTE["pavement"]

    # 1. Contact shadows under the four splayed legs
    # Rear-left & rear-right foot shadows (y=25)
    for sx in range(6, 10):
        put_px(img, sx, 25, INK[0] if sx in (7, 8) else PAV[0])
    for sx in range(22, 26):
        put_px(img, sx, 25, INK[0] if sx in (23, 24) else PAV[0])

    # Front-left & front-right foot shadows (y=28..29)
    for sx in range(2, 7):
        put_px(img, sx, 29, INK[0] if 3 <= sx <= 5 else PAV[0])
    put_px(img, 6, 28, PAV[0])

    for sx in range(25, 30):
        put_px(img, sx, 29, INK[0] if 26 <= sx <= 28 else PAV[0])
    put_px(img, 29, 28, PAV[0])

    # 2. Rear splayed legs (darkwood for depth separation)
    for y in range(18, 25):
        t = (y - 18) / 6.0
        # Rear-left leg splaying slightly left
        lx = int(round(9.2 - 1.5 * t))
        put_px(img, lx - 1, y, DW[0])
        put_px(img, lx, y, DW[3] if y >= 20 else DW[2])
        put_px(img, lx + 1, y, DW[0])

        # Rear-right leg splaying slightly right
        rx = int(round(21.8 + 1.5 * t))
        put_px(img, rx - 1, y, DW[0])
        put_px(img, rx, y, DW[2] if y >= 20 else DW[1])
        put_px(img, rx + 1, y, DW[0])

    put_px(img, 7, 24, DW[0])
    put_px(img, 8, 24, DW[0])
    put_px(img, 23, 24, DW[0])
    put_px(img, 24, 24, DW[0])

    # Subtle under-lid cross stretcher tucked in shadow
    for sx in range(7, 25):
        put_px(img, sx, 19, DW[1])
        put_px(img, sx, 20, DW[0])

    # 3. Front splayed oak legs (y=17..28)
    for y in range(17, 29):
        t = (y - 17) / 11.0
        # Front-left splayed leg: x_center 7.2 -> 4.0
        fl_c = 7.2 - 3.2 * t
        fl_x0 = int(math.floor(fl_c - 1.5))
        for k in range(4):
            px = fl_x0 + k
            if y == 28:
                if 1 <= k <= 2 or px in (3, 4, 5):
                    put_px(img, px, y, W[0])
                continue
            if k == 0 or k == 3:
                put_px(img, px, y, W[0])
            elif k == 1:
                put_px(img, px, y, W[5] if 20 <= y <= 25 else W[4])
            else:
                put_px(img, px, y, W[3] if y <= 24 else W[2])

        # Front-right splayed leg: x_center 23.8 -> 27.0
        fr_c = 23.8 + 3.2 * t
        fr_x0 = int(math.floor(fr_c - 1.5))
        for k in range(4):
            px = fr_x0 + k
            if y == 28:
                if 1 <= k <= 2 or px in (26, 27, 28):
                    put_px(img, px, y, W[0])
                continue
            if k == 0 or k == 3:
                put_px(img, px, y, W[0])
            elif k == 1:
                put_px(img, px, y, W[4] if 21 <= y <= 25 else W[3])
            else:
                put_px(img, px, y, W[2] if y <= 23 else W[1])

    # Clean foot caps at y=28
    for px in (3, 4, 5):
        put_px(img, px, 28, W[0])
    for px in (26, 27, 28):
        put_px(img, px, 28, W[0])

    # 4. Circular oak cask lid (cx=15.5, cy=9.8, rx=12.5, ry=6.0) + 3px coopered front stave rim
    cx, cy, rx, ry = 15.5, 9.8, 12.5, 6.0

    # Front thickness of the circular cask lid (drawn first so top ellipse sits cleanly above)
    for x in range(3, 29):
        dx_n = (x - cx) / rx
        if abs(dx_n) > 1.0:
            continue
        y_front = cy + ry * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))
        y_start = int(round(y_front))
        y_end = int(round(y_front + 3.0))
        for y in range(y_start, y_end + 1):
            if x in (3, 28) or y == y_end:
                put_px(img, x, y, W[0])
            else:
                # Vertical stave joints every 5px
                is_joint = x in (7, 12, 19, 24)
                if is_joint:
                    put_px(img, x, y, W[1] if x < 18 else W[0])
                elif x < 10:
                    put_px(img, x, y, W[4] if y == y_start + 1 else W[3])
                elif x < 19:
                    put_px(img, x, y, W[3] if y == y_start + 1 else W[2])
                else:
                    put_px(img, x, y, W[2] if y == y_start + 1 else W[1])

    # Top plane of circular oak cask lid
    for y in range(3, 17):
        for x in range(3, 29):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r = math.sqrt(nx * nx + ny * ny)
            if r > 1.0:
                continue

            if r >= 0.91:
                # Outer dark wood outline
                put_px(img, x, y, W[0])
            elif r >= 0.74:
                # Raised coopered oak chime ring around perimeter of cask lid
                ang_light = -0.6 * nx - 0.7 * ny
                if (x in (7, 15, 23) and ny > 0.4) or (x in (8, 16, 23) and ny < -0.4):
                    col = W[2]  # cooper's chime stave joint
                elif ang_light > 0.35:
                    col = CED[4] if ang_light > 0.62 else W[6]
                elif ang_light > 0.0:
                    col = W[5]
                elif ang_light > -0.35:
                    col = W[4]
                else:
                    col = W[3]
                put_px(img, x, y, col)
            elif r >= 0.68:
                # Inner bevel step inside raised chime
                ang_light = -0.6 * nx - 0.7 * ny
                put_px(img, x, y, W[2] if ang_light > 0.0 else W[5])
            else:
                # Horizontal oak cask head planks
                if y in (7, 10, 13):
                    put_px(img, x, y, W[2] if x < 17 else W[1])
                else:
                    plank_light = -0.45 * nx - 0.35 * ny
                    if plank_light > 0.20:
                        col = W[6] if y in (6, 8) and x < 11 else W[5]
                    elif plank_light > -0.15:
                        col = W[4]
                    else:
                        col = W[3]
                    put_px(img, x, y, col)

    # 5. Recessed cream washbowl (cx=15.5, cy=9.5, rx=7.5, ry=3.8)
    bcx, bcy, brx, bry = 15.5, 9.5, 7.5, 3.8
    for y in range(5, 14):
        for x in range(8, 24):
            bnx = (x - bcx) / brx
            bny = (y - bcy) / bry
            br = math.sqrt(bnx * bnx + bny * bny)
            if br > 1.0:
                continue

            if br >= 0.87:
                # Outer ceramic seating seam into oak lid
                put_px(img, x, y, C[0])
            elif br >= 0.69:
                # Rolled cream ceramic lip resting on oak lid (convex rim lighting)
                rim_light = -0.6 * bnx - 0.7 * bny
                if rim_light > 0.25:
                    put_px(img, x, y, C[6])
                elif rim_light > -0.15:
                    put_px(img, x, y, C[5])
                else:
                    put_px(img, x, y, C[4])
            elif br >= 0.60 and (-0.55 * bnx - 0.75 * bny > 0.10):
                # Sharp inner shadow drop-off under top-left ceramic lip
                put_px(img, x, y, C[1])
            else:
                # Concave basin interior (inverted lighting: top-left shaded, bottom-right bright)
                in_u = bnx / 0.69
                in_v = bny / 0.69
                concave_lit = 0.55 * in_u + 0.68 * in_v
                if concave_lit < -0.42:
                    col = C[1]
                elif concave_lit < -0.12:
                    col = C[2]
                elif concave_lit < 0.18:
                    col = C[3]
                elif concave_lit < 0.46:
                    col = C[4]
                elif concave_lit < 0.72:
                    col = C[5]
                else:
                    col = C[6]
                put_px(img, x, y, col)

    # 6. Broad blue towel folded over the forward rim (x=10..21, y=14..26)
    # Top edge outline across forward oak deck just in front of washbowl
    for tx in range(11, 21):
        put_px(img, tx, 14, B[0])

    # Top folded cloth surface lying over the oak rim (y=15..16)
    put_px(img, 10, 15, B[0])
    put_px(img, 21, 15, B[0])
    for tx in range(11, 21):
        put_px(img, tx, 15, B[4] if tx <= 16 else B[3])

    # Rounded bright crest where towel folds down over the forward edge (y=16)
    put_px(img, 10, 16, B[0])
    put_px(img, 21, 16, B[0])
    for tx in range(11, 21):
        if tx <= 15:
            put_px(img, tx, 16, B[5])
        elif tx <= 19:
            put_px(img, tx, 16, B[4])
        else:
            put_px(img, tx, 16, B[3])

    # Broad hanging front drape with vertical cloth pleats & jacquard border stripe (y=17..23)
    pleat_map = {
        11: B[4],
        12: B[4],
        13: B[3],
        14: B[2],  # left pleat crease
        15: B[4],
        16: B[4],
        17: B[3],
        18: B[2],  # right pleat crease
        19: B[3],
        20: B[1],  # shaded right fold turn
    }
    stripe_map = {
        11: B[5],
        12: B[5],
        13: B[4],
        14: B[3],
        15: B[5],
        16: B[5],
        17: B[4],
        18: B[3],
        19: B[4],
        20: B[2],
    }

    for ty in range(17, 24):
        put_px(img, 10, ty, B[0])
        put_px(img, 21, ty, B[0])
        for tx in range(11, 21):
            if ty == 22:
                col = stripe_map[tx]
            else:
                col = pleat_map[tx]
                if ty == 17 and tx in (11, 12, 15):
                    col = B[5]
                elif ty >= 21 and col == B[4] and tx == 16:
                    col = B[3]
            put_px(img, tx, ty, col)

    # Subtle cast shadow of towel onto oak stave rim on the right (x=22, y=16..18)
    for sy in range(16, 19):
        put_px(img, 22, sy, W[1] if sy < 18 else W[0])

    # Wavy front hem (y=24) + darker rear folded towel layer peeking underneath (y=25..26)
    put_px(img, 10, 24, B[0])
    put_px(img, 21, 24, B[0])
    for tx in range(11, 21):
        if tx in (14, 18):
            # Pleat valleys tuck 1px higher
            put_px(img, tx, 23, B[0])
            put_px(img, tx, 24, B[1])
        else:
            put_px(img, tx, 24, B[0])

    # Rear layer of folded towel peeking 1px below front hem
    put_px(img, 11, 25, B[0])
    put_px(img, 20, 25, B[0])
    for tx in range(12, 20):
        put_px(img, tx, 25, B[1] if tx not in (14, 18) else B[0])
    for tx in range(12, 20):
        if tx not in (14, 18):
            put_px(img, tx, 26, B[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-tavern-beanbag-toss": draw_tavern_beanbag_toss(),
        "fa-malted-bread-hamper": draw_malted_bread_hamper(),
        "fa-barrel-lid-washstand": draw_barrel_lid_washstand(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()