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
VALID_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def draw_marine_salvage_magnet() -> Image.Image:
    """32x32: Thick red horseshoe magnet lying on the quay, two squared silver ends
    facing forward and a squat iron lifting lug on the rear curve."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    red = PAL["red"]
    steel = PAL["steel"]
    iron = PAL["ibushi"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadows on the quay floor (shifted slightly bottom-right)
    hline(img, 5, 12, 29, ink[0])
    hline(img, 6, 11, 30, asphalt[1])
    hline(img, 21, 28, 29, ink[0])
    hline(img, 22, 27, 30, asphalt[1])
    # Shadow under inner arch curve and right outer flank
    hline(img, 12, 19, 18, ink[0])
    hline(img, 11, 20, 19, asphalt[1])
    vline(img, 30, 16, 21, asphalt[1])
    vline(img, 29, 21, 23, ink[0])

    # 2. Define 2D top-plane footprint of the thick horseshoe lying flat
    # Rows y=5..17: red horseshoe arch and curved arms
    # Rows y=18..22: squared silver pole ends (x=4..11 and x=20..27)
    top_mat: list[list[str | None]] = [[None] * 32 for _ in range(32)]

    arch_rows = {
        5: [(11, 20)],
        6: [(8, 23)],
        7: [(6, 25)],
        8: [(5, 26)],
        9: [(4, 27)],
        10: [(3, 28)],
        11: [(3, 28)],
        12: [(2, 12), (19, 29)],
        13: [(2, 10), (21, 29)],
        14: [(2, 9), (22, 29)],
        15: [(3, 10), (21, 28)],
        16: [(3, 10), (21, 28)],
        17: [(4, 11), (20, 27)],
    }
    for y, spans in arch_rows.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                top_mat[y][x] = "red"

    for y in range(18, 23):
        for x0, x1 in ((4, 11), (20, 27)):
            for x in range(x0, x1 + 1):
                top_mat[y][x] = "silver"

    # 3. Extrude vertical front/side walls downward by H=6 px for 3/4 top-down depth
    H = 6
    cell_type: list[list[str | None]] = [[None] * 32 for _ in range(32)]
    wall_depth: list[list[int]] = [[0] * 32 for _ in range(32)]

    for y in range(32):
        for x in range(32):
            if top_mat[y][x] is not None:
                cell_type[y][x] = f"top_{top_mat[y][x]}"
            else:
                for dy in range(1, H + 1):
                    if y - dy >= 0 and top_mat[y - dy][x] is not None:
                        cell_type[y][x] = f"wall_{top_mat[y - dy][x]}"
                        wall_depth[y][x] = dy
                        break

    def same_group(y: int, x: int, grp: str) -> bool:
        if 0 <= x < 32 and 0 <= y < 32 and cell_type[y][x] is not None:
            return cell_type[y][x].endswith(grp)
        return False

    # 4. Render red painted horseshoe body (top plane + curved inner/outer walls)
    for y in range(32):
        for x in range(32):
            ct = cell_type[y][x]
            if ct not in ("top_red", "wall_red"):
                continue

            is_border = not (
                same_group(y - 1, x, "red")
                and same_group(y + 1, x, "red")
                and (same_group(y, x - 1, "red") or same_group(y, x - 1, "silver"))
                and (same_group(y, x + 1, "red") or same_group(y, x + 1, "silver"))
            )
            # Keep seam at y=17 against silver top interior instead of full outline
            if y == 17 and 5 <= x <= 10 or (y == 17 and 21 <= x <= 26):
                is_border = False

            if is_border and not (ct == "top_red" and cell_type[y + 1][x] == "wall_red" and same_group(y - 1, x, "red") and same_group(y, x - 1, "red") and same_group(y, x + 1, "red")):
                put(img, x, y, red[0])
                continue

            if ct == "top_red":
                # Top plane shading: top-left lit, slight falloff toward right
                dist_tl = (x - 6) * 0.55 + (y - 6) * 0.75
                if dist_tl < 5.5:
                    col = red[4]
                elif x >= 25 or (x >= 23 and y >= 14):
                    col = red[2]
                else:
                    col = red[3]

                # Bevel highlight along upper-left arch & inner right arm edge facing top-left light
                if (y == 6 and 9 <= x <= 16) or (y == 7 and 7 <= x <= 10) or (y in (8, 9) and 5 <= x <= 7):
                    col = red[5]
                elif x == 4 and 10 <= y <= 15:
                    col = red[4]
                elif (x == 22 and 13 <= y <= 15) or (x == 21 and y == 16):
                    col = red[4]

                # Crisp lip highlight right above the inner arch drop-off
                if cell_type[y + 1][x] == "wall_red":
                    col = red[4] if x <= 17 else red[3]

                put(img, x, y, col)
            else:
                # Vertical front/flank walls of the red horseshoe
                dy = wall_depth[y][x]
                if x <= 4:
                    # Outer left curved flank catches glancing top-left light
                    col = red[2] if dy <= 3 else red[1]
                elif x >= 27:
                    # Outer right flank in deep shade
                    col = red[1]
                else:
                    # Inner arch front-facing curve: darker under lip, soft gradient
                    if dy == 1:
                        col = red[1]
                    elif x >= 16:
                        col = red[2] if dy <= 4 else red[1]
                    else:
                        col = red[1]
                put(img, x, y, col)

    # Small weathered salvage paint chips on red top plane exposing steel
    put(img, 7, 12, steel[4])
    put(img, 8, 12, red[4])
    put(img, 24, 11, steel[3])
    put(img, 25, 11, red[1])

    # 5. Render the two squared silver pole ends (x=4..11 and x=20..27, y=18..28)
    for px0, px1, is_left_pole in ((4, 11, True), (20, 27, False)):
        # Outer material outline in steel[0]
        draw.rectangle([px0, 18, px1, 28], outline=steel[0])

        # Top plane of squared silver pole (y=18..22, interior x=px0+1..px1-1)
        # Seam bevel against red paint at y=18
        hline(img, px0 + 1, px1 - 1, 18, steel[2])
        for y in range(19, 22):
            for x in range(px0 + 1, px1):
                rel_x = x - (px0 + 1)
                if is_left_pole:
                    col = steel[6] if (rel_x <= 2 and y == 19) else (steel[5] if rel_x <= 4 else steel[4])
                else:
                    col = steel[5] if rel_x <= 3 else steel[4]
                put(img, x, y, col)

        # Crisp front-top machined edge ridge at y=22
        for x in range(px0 + 1, px1):
            rel_x = x - (px0 + 1)
            put(img, x, 22, steel[6] if rel_x <= (3 if is_left_pole else 2) else steel[5])

        # Squared front face of silver pole (y=23..27, interior x=px0+1..px1-1)
        for y in range(23, 28):
            for x in range(px0 + 1, px1):
                rel_x = x - (px0 + 1)
                rel_y = y - 23
                diag = rel_x + rel_y
                if diag in (2, 3):
                    col = steel[5] if is_left_pole else steel[4]
                elif diag in (1, 4):
                    col = steel[4] if is_left_pole else steel[3]
                elif rel_x >= 4 or rel_y >= 4:
                    col = steel[2]
                else:
                    col = steel[3]
                put(img, x, y, col)

        # Machined recessed core mark / bolt dimple on front face
        put(img, px0 + 3, 25, steel[1])
        put(img, px0 + 4, 25, steel[2])
        put(img, px0 + 4, 26, steel[5])

    # 6. Squat iron lifting lug bolted onto the rear curve (x=12..19, y=1..6)
    # Flange base sitting on rear arch
    hline(img, 13, 18, 6, iron[0])
    put(img, 12, 5, iron[0])
    put(img, 19, 5, iron[0])
    hline(img, 13, 15, 5, iron[3])
    hline(img, 16, 18, 5, iron[2])
    # Flange rivets
    put(img, 13, 5, iron[5])
    put(img, 18, 5, iron[4])

    # Squat D-ear lug body (y=1..4)
    hline(img, 14, 17, 1, iron[0])
    put(img, 13, 2, iron[0])
    put(img, 14, 2, iron[5])
    put(img, 15, 2, iron[5])
    put(img, 16, 2, iron[4])
    put(img, 17, 2, iron[3])
    put(img, 18, 2, iron[0])

    put(img, 13, 3, iron[0])
    put(img, 14, 3, iron[4])
    # Squat eye hole in center of lug
    put(img, 15, 3, iron[0])
    put(img, 16, 3, ink[0])
    put(img, 17, 3, iron[2])
    put(img, 18, 3, iron[0])

    put(img, 12, 4, iron[0])
    put(img, 13, 4, iron[3])
    put(img, 14, 4, iron[3])
    put(img, 15, 4, iron[1])
    put(img, 16, 4, iron[2])
    put(img, 17, 4, iron[2])
    put(img, 18, 4, iron[1])
    put(img, 19, 4, iron[0])

    return img


def draw_slipway_roller() -> Image.Image:
    """48x16: Broad tar-black roller spanning two low oak bearing blocks,
    with a worn stripe along its crown and square iron bolts on the blocks' front faces."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Opaque ground contact shadow under blocks and beneath suspended roller
    hline(img, 2, 10, 15, ink[0])
    hline(img, 39, 47, 15, ink[0])
    hline(img, 10, 38, 13, ink[0])
    hline(img, 10, 38, 14, asphalt[1])
    hline(img, 13, 35, 14, ink[0])

    # 2. Two low oak bearing blocks (left: x=1..9, right: x=38..46, y=5..14)
    for bx0, bx1, is_left in ((1, 9, True), (38, 46, False)):
        draw.rectangle([bx0, 5, bx1, 14], outline=wood[0])

        # Top plane of low oak block (y=6..8, 4px top zone including top outline)
        for x in range(bx0 + 1, bx1):
            rel_x = x - (bx0 + 1)
            put(img, x, 6, wood[6] if rel_x <= 3 else wood[5])
            put(img, x, 7, wood[5] if rel_x <= 4 else wood[4])
            # Front-top oak bevel ridge at y=8
            put(img, x, 8, wood[6] if rel_x <= 4 else wood[5])

        # Front face of oak block (y=9..13, 6px front zone including bottom outline)
        for y in range(9, 14):
            for x in range(bx0 + 1, bx1):
                rel_x = x - (bx0 + 1)
                if y == 13 or rel_x == 6:
                    col = wood[2]
                elif (y == 9 and rel_x <= 3) or (y == 11 and 1 <= rel_x <= 5):
                    col = wood[4]
                else:
                    col = wood[3]
                put(img, x, y, col)

        # Iron axle trunnion resting in recessed bearing saddle on block top plane
        if is_left:
            ax0, ax1 = 5, 9
            vline(img, 4, 6, 8, steel[0])
        else:
            ax0, ax1 = 38, 42
            vline(img, 43, 6, 8, steel[0])

        hline(img, ax0, ax1, 5, steel[0])
        hline(img, ax0, ax1, 6, steel[5] if is_left else steel[4])
        hline(img, ax0, ax1, 7, steel[3] if is_left else steel[2])
        hline(img, ax0, ax1, 8, steel[0])

        # Two square 2x2 iron bolts on each oak block's front face
        bolt_xs = (bx0 + 2, bx0 + 5)
        for bolt_x in bolt_xs:
            put(img, bolt_x, 10, steel[5])
            put(img, bolt_x + 1, 10, steel[3])
            put(img, bolt_x, 11, steel[2])
            put(img, bolt_x + 1, 11, steel[0])
            # Crisp 1px shadow cast onto oak below each square bolt
            put(img, bolt_x, 12, wood[1])
            put(img, bolt_x + 1, 12, wood[1])

    # 3. Broad tar-black cylindrical roller (x=10..37, y=1..12)
    # Rounded end outlines at x=10 and x=37
    vline(img, 10, 2, 11, kuro[0])
    vline(img, 37, 2, 11, kuro[0])
    hline(img, 11, 36, 1, kuro[0])
    hline(img, 11, 36, 12, kuro[0])

    # End bevel columns (x=11 lit left chamfer, x=36 shaded right chamfer)
    for y in range(2, 12):
        if y in (3, 4, 5):
            put(img, 11, y, kuro[4])
            put(img, 36, y, kuro[2])
        elif y <= 7:
            put(img, 11, y, kuro[3])
            put(img, 36, y, kuro[1])
        else:
            put(img, 11, y, kuro[1])
            put(img, 36, y, kuro[0])

    # Main tar-black cylinder surface (x=12..35, y=2..11) + worn stripe along crown (y=3..5)
    rng = random.Random(107)
    for x in range(12, 36):
        # Upper back turn (y=2)
        put(img, x, 2, kuro[3] if x <= 23 else kuro[2])

        # Worn stripe along the roller's top crown (y=3..5)
        center_wear = 15 <= x <= 32
        heavy_wear = 18 <= x <= 29

        # Upper scuffed edge of crown stripe (y=3)
        if heavy_wear and (x % 3 != 0):
            c3 = kuro[5]
        elif center_wear or (x % 2 == 0):
            c3 = kuro[4]
        else:
            c3 = kuro[3]
        put(img, x, 3, c3)

        # Core worn stripe along the crown (y=4)
        if heavy_wear:
            c4 = kuro[7] if x in (19, 22, 23, 26) else kuro[6]
        elif center_wear:
            c4 = kuro[6] if (x % 2 == 0) else kuro[5]
        else:
            c4 = kuro[5] if x <= 20 else kuro[4]
        put(img, x, 4, c4)

        # Lower scuffed edge of crown stripe (y=5)
        if heavy_wear and (x % 4 != 1):
            c5 = kuro[5] if (x % 2 == 0) else kuro[4]
        elif center_wear and (x % 3 != 2):
            c5 = kuro[4]
        else:
            c5 = kuro[3]
        put(img, x, 5, c5)

        # Tar-black front/lower belly with subtle textured sheen and cylindrical shading
        put(img, x, 6, kuro[3] if (x <= 28 and rng.random() > 0.25) else kuro[2])
        put(img, x, 7, kuro[2] if (x <= 22 or rng.random() > 0.4) else kuro[1])
        put(img, x, 8, kuro[2] if (x <= 17 and rng.random() > 0.5) else kuro[1])
        put(img, x, 9, kuro[1])
        put(img, x, 10, kuro[0] if x >= 18 else kuro[1])
        # Subtle bounce-light rim at y=11 above bottom outline
        put(img, x, 11, kuro[1])

    return img


def draw_tarred_rope_fender() -> Image.Image:
    """32x16: Fat ochre rope fender lying on its side, with a blunt tapered nose,
    a stout spliced loop at the other end and broad diagonal braids across its belly."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    ochre = PAL["yellow"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow underneath loop, fat belly, and tapered nose
    hline(img, 3, 8, 13, ink[0])
    hline(img, 9, 25, 14, ink[0])
    hline(img, 11, 23, 15, asphalt[1])
    hline(img, 26, 29, 13, ink[0])
    hline(img, 28, 30, 12, asphalt[1])

    # 2. Stout spliced rope loop on left end (x=1..6, y=4..12) in 3/4 view
    loop_bounds = {
        1: (6, 10),
        2: (5, 11),
        3: (4, 12),
        4: (4, 12),
        5: (4, 12),
        6: (4, 12),
    }
    for x, (y0, y1) in loop_bounds.items():
        for y in range(y0, y1 + 1):
            # Open 2x2 eye in the center of the stout spliced loop
            if x in (4, 5) and y in (7, 8):
                continue
            # Outer & inner loop outlines in darkest ochre shade
            if (
                x == 1
                or y == y0
                or y == y1
                or (x in (4, 5) and y in (6, 9))
                or (y in (7, 8) and x in (3, 6))
            ):
                put(img, x, y, ochre[0])
            else:
                # 3D rope loop shading + twisted strand creases
                if y == 5:
                    col = ochre[4] if x in (3, 4) else (ochre[2] if x == 5 else ochre[3])
                elif x == 2:
                    col = ochre[4] if y <= 7 else (ochre[3] if y == 8 else (ochre[2] if y == 9 else ochre[1]))
                elif y == 6:
                    col = ochre[3] if x == 3 else ochre[2]
                elif y == 9:
                    col = ochre[3] if x == 3 else ochre[2]
                elif y == 10:
                    col = ochre[3] if x in (4, 5) else ochre[2]
                else:
                    col = ochre[1]
                put(img, x, y, col)

    # 3. Stout tarred throat seizing / splice collar (x=7..8, y=3..12)
    for x in (7, 8):
        put(img, x, 3, wood[0])
        put(img, x, 12, wood[0])
        for y in range(4, 12):
            if y <= 5:
                col = wood[5] if x == 7 else wood[4]
            elif y <= 7:
                col = wood[4] if x == 7 else wood[3]
            elif y <= 9:
                col = wood[2] if x == 7 else wood[3]
            else:
                col = wood[1]
            put(img, x, y, col)
    # Corded twist crease between the two seizing wraps
    put(img, 7, 6, wood[2])
    put(img, 8, 5, wood[2])
    put(img, 7, 9, wood[1])

    # 4. Fat ochre belly with broad diagonal braids (x=9..24)
    base_light_by_y = {
        2: 3,
        3: 4,
        4: 4,
        5: 4,
        6: 3,
        7: 3,
        8: 2,
        9: 2,
        10: 1,
        11: 1,
        12: 1,
    }

    for x in range(9, 25):
        y_top = 1 if 11 <= x <= 22 else 2
        y_bot = 13
        put(img, x, y_top, ochre[0])
        put(img, x, y_bot, ochre[0])

        for y in range(y_top + 1, y_bot):
            base = base_light_by_y[y]
            # Slight right-side cylindrical light falloff
            if x >= 22 and base >= 3:
                base -= 1

            # Broad 4px-pitch diagonal braids wrapping over the fat belly
            # Warp y slightly on top plane so braids curve naturally in 3/4 view
            y_warp = y if y >= 5 else (y - 1)
            d = (x - y_warp) % 4
            cross_tuck = ((x + y_warp) % 4 == 0)

            if d == 0:
                # Deep crease separating broad diagonal braids
                idx = max(0, base - 2)
            elif d == 1:
                # Top-left lit crest of each broad braid strand
                if cross_tuck:
                    idx = max(1, base - 1)
                else:
                    idx = min(5, base + (1 if (y in (3, 4) and 11 <= x <= 19) else 0))
            elif d == 2:
                # Plump middle crown of each broad braid strand
                if cross_tuck:
                    idx = max(1, base - 1)
                else:
                    idx = base
            else:
                # Shaded lower-right edge of each broad braid strand
                idx = max(0 if y >= 11 else 1, base - 1)

            col = ochre[idx]
            # Subtle tar-rubbed lower belly flecks in the deepest braid crevices
            if y >= 11 and d == 0 and (x % 3 == 0):
                col = wood[1]
            put(img, x, y, col)

    # 5. Blunt tapered nose on right end (x=25..30)
    nose_bounds = {
        25: (2, 12),
        26: (3, 12),
        27: (3, 11),
        28: (4, 11),
        29: (4, 10),
        30: (5, 9),
    }
    for x, (y0, y1) in nose_bounds.items():
        if x == 30:
            # Blunt vertical end cap outline
            vline(img, 30, y0, y1, ochre[0])
            continue

        put(img, x, y0, ochre[0])
        put(img, x, y1, ochre[0])

        for y in range(y0 + 1, y1):
            rel_top = y - y0
            rel_bot = y1 - y
            if x == 25:
                # Woven crown transition ring where belly braids cinch into nose
                if rel_top <= 2:
                    col = ochre[4] if (y % 2 == 1) else ochre[3]
                elif rel_bot <= 2:
                    col = ochre[1]
                else:
                    col = ochre[3] if (y % 2 == 0) else ochre[2]
            elif x in (26, 27):
                # Converging ochre strands along tapered nose cone
                if rel_top == 1:
                    col = ochre[4] if x == 26 else ochre[3]
                elif rel_top == 2:
                    col = ochre[3]
                elif rel_bot == 1:
                    col = ochre[1]
                else:
                    col = ochre[2] if (x + y) % 2 == 0 else ochre[3]
            else:
                # Blunt tar-scuffed ochre tip (x=28..29)
                if rel_top == 1:
                    col = ochre[3] if x == 28 else ochre[2]
                elif rel_bot == 1:
                    col = wood[1]
                else:
                    col = ochre[2] if (x == 28 and rel_top == 2) else (wood[2] if x == 29 else ochre[1])
            put(img, x, y, col)

    return img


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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-marine-salvage-magnet", (32, 32), draw_marine_salvage_magnet()),
        ("fa-slipway-roller", (48, 16), draw_slipway_roller()),
        ("fa-tarred-rope-fender", (32, 16), draw_tarred_rope_fender()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()