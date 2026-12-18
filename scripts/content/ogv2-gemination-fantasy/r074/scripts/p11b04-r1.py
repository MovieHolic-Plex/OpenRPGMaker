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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in locked palette"
                )


def draw_crab_claw_chair():
    """
    fa-harbor-crab-claw-chair (32x32):
    3/4 front-angled teak wooden armchair with 4 straight wooden legs, side stretcher,
    straight low teak backrest with clear gap beneath it, square woven cane seat,
    and two armrests carved like oversized red wooden crab claws resting on wooden arm posts.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    fwood = PAL["floorwood"]
    straw = PAL["straw"]
    red = PAL["red"]
    sh_dark = PAL["asphalt"][1]
    sh_soft = PAL["pavement"][1]

    # 1. Ground contact shadow pools around and softly bridging the 4 chair feet
    hline(img, 8, 13, 26, sh_soft)
    hline(img, 8, 13, 27, sh_soft)
    hline(img, 9, 12, 26, sh_dark)

    hline(img, 22, 28, 27, sh_soft)
    hline(img, 23, 28, 28, sh_soft)
    hline(img, 23, 27, 27, sh_dark)

    hline(img, 3, 11, 29, sh_soft)
    hline(img, 4, 10, 30, sh_soft)
    hline(img, 4, 9, 29, sh_dark)

    hline(img, 16, 24, 30, sh_soft)
    hline(img, 17, 23, 31, sh_soft)
    hline(img, 17, 22, 30, sh_dark)

    # Subtle floor shadow links connecting feet footprints
    hline(img, 10, 17, 29, sh_soft)
    hline(img, 21, 24, 28, sh_soft)

    # 2. Back-left post (y=1..12) and back-left leg under seat (y=21..26)
    hline(img, 9, 11, 1, wood[0])
    px(img, 9, 2, wood[0])
    px(img, 10, 2, cedar[5])
    px(img, 11, 2, wood[0])
    for y in range(3, 13):
        px(img, 9, y, wood[0])
        px(img, 10, y, cedar[4])
        px(img, 11, y, wood[0])

    for y in range(21, 26):
        px(img, 9, y, wood[0])
        px(img, 10, y, wood[2])
        px(img, 11, y, wood[1])
        px(img, 12, y, wood[0])
    hline(img, 9, 12, 26, wood[0])

    # 3. Back-right post & continuous back-right leg (y=3..27)
    hline(img, 24, 27, 3, wood[0])
    px(img, 24, 4, wood[0])
    px(img, 25, 4, cedar[5])
    px(img, 26, 4, cedar[4])
    px(img, 27, 4, wood[0])
    for y in range(5, 27):
        px(img, 24, y, wood[0])
        px(img, 25, y, fwood[3] if y <= 15 else wood[4])
        px(img, 26, y, wood[3] if y <= 15 else wood[2])
        px(img, 27, y, wood[0])
    hline(img, 24, 27, 27, wood[0])

    # 4. Wooden side stretcher rails between front and back legs
    for idx, x in enumerate((21, 22, 23, 24)):
        ys = 26 - (idx + 1) // 2
        px(img, x, ys - 1, wood[0])
        px(img, x, ys, wood[3])
        px(img, x, ys + 1, wood[0])

    px(img, 8, 24, wood[0])
    px(img, 9, 24, wood[2])
    px(img, 8, 25, wood[2])
    px(img, 8, 26, wood[0])

    # 5. Straight low teak backrest rail (x=11..24), leaving clear 3px open gap beneath it
    for x in range(11, 25):
        yt = 2 + (x - 11) // 7  # gentle 3/4 front angle: y=2 on left, y=3 on right
        px(img, x, yt, wood[0])
        px(img, x, yt + 1, cedar[6] if x <= 14 else cedar[5])  # visible 3/4 top plane
        px(img, x, yt + 2, cedar[3])
        groove = x in (14, 18, 21)
        px(img, x, yt + 3, wood[3] if groove else fwood[4])
        px(img, x, yt + 4, wood[2] if groove else fwood[3])
        px(img, x, yt + 5, wood[4])
        px(img, x, yt + 6, wood[0])  # bottom edge at y=8..9; y=9..12 stays open gap!

    # Re-close post inner vertical borders next to backrest plank ends
    vline(img, 11, 3, 7, wood[3])
    vline(img, 24, 4, 9, wood[0])

    # 6. Square woven cane seat framed in teak wood (3/4 parallelogram rasterization)
    # Corners: BL=(9,12), BR=(25,14), FL=(5,19), FR=(21,21)
    col_max_y = {}
    for y in range(11, 23):
        for x in range(4, 27):
            dx = x - 9.0
            dy = y - 12.0
            v = (dy - dx / 8.0) * (14.0 / 15.0)
            u = dx + (4.0 / 7.0) * v
            if -0.45 <= u <= 16.45 and -0.45 <= v <= 7.45:
                if u < 0.55 or u > 15.45 or v < 0.55 or v > 6.45:
                    col = wood[0]
                elif v < 1.65 or u < 1.75:
                    col = cedar[4]
                elif v > 5.35 or u > 14.25:
                    col = fwood[3]
                else:
                    # Woven rattan / cane checkerboard inside the wooden seat frame
                    if v < 2.45 or u < 2.55:
                        col = straw[1] if (x + y) % 2 else straw[2]
                    else:
                        if (x + y) % 2 == 0:
                            col = straw[5] if u < 10.5 else straw[4]
                        else:
                            col = straw[2] if u < 10.5 else straw[1]
                px(img, x, y, col)
                if x not in col_max_y or y > col_max_y[x]:
                    col_max_y[x] = y

    # Front teak seat apron (x=5..21) and right-side shaded teak seat apron (x=22..25)
    for x in range(5, 22):
        yb = col_max_y[x]
        edge = x in (5, 21)
        px(img, x, yb + 1, wood[0] if edge else fwood[3])
        px(img, x, yb + 2, wood[0] if edge else wood[4])
        px(img, x, yb + 3, wood[0])

    for x in range(22, 26):
        if x in col_max_y:
            yb = col_max_y[x]
            px(img, x, yb + 1, wood[3])
            px(img, x, yb + 2, wood[2])
            px(img, x, yb + 3, wood[0])

    # 7. Front wooden chair legs and vertical wooden armrest support posts
    # Front-left leg (x=5..8, y=20..29) + upper arm support post (y=17..19)
    for y in range(17, 29):
        px(img, 5, y, wood[0])
        px(img, 6, y, cedar[4])
        px(img, 7, y, fwood[3] if y <= 23 else wood[3])
        px(img, 8, y, wood[0])
    hline(img, 5, 8, 29, wood[0])

    # Front-right leg (x=18..21, y=22..30) + upper arm support post (y=19..21)
    for y in range(19, 30):
        px(img, 18, y, wood[0])
        px(img, 19, y, fwood[3])
        px(img, 20, y, wood[3] if y <= 24 else wood[2])
        px(img, 21, y, wood[0])
    hline(img, 18, 21, 30, wood[0])

    # 8. Two oversized carved red wooden crab-claw armrests curving around the cane seat
    # Left carved red claw armrest (x=1..10, y=8..17), resting on wooden post at y=18..19
    left_claw = [
        ".....0000.",  # y=8  (joins BL wooden post x=9..10)
        "...0055430",  # y=9
        "..05544430",  # y=10
        ".055440430",  # y=11 (splits into outer pincer & inner thumb)
        "055430.040",  # y=12
        "054430.030",  # y=13
        "044430..00",  # y=14 (inner thumb tip + open pincer cleft)
        "03444000..",  # y=15 (big outer claw hooks inward)
        ".02344310.",  # y=16 (carved lower bevel & opposing pincer tip)
        "..0000000.",  # y=17
    ]
    for dy, row in enumerate(left_claw):
        y = 8 + dy
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, 1 + dx, y, red[int(ch)])

    # Right carved red claw armrest (x=19..30, y=10..19), resting on wooden post at y=20..21
    right_claw = [
        ".....0000...",  # y=10 (joins BR wooden post x=24..27)
        "....054430..",  # y=11
        "...05444430.",  # y=12
        "..0443044420",  # y=13 (splits into inner thumb & outer pincer)
        ".04320.04430",  # y=14
        ".0320..04430",  # y=15
        "..00...04430",  # y=16 (inner thumb tip + open pincer cleft)
        "..0000044320",  # y=17
        ".03444332210",  # y=18 (big outer claw hooks left over FR wooden post)
        "..000000000.",  # y=19
    ]
    for dy, row in enumerate(right_claw):
        y = 10 + dy
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, 19 + dx, y, red[int(ch)])

    _ = draw
    return img


def draw_shell_plate_stack():
    """
    fa-shell-plate-stack (32x16):
    Neat 3/4 side-angled stack of four flat scallop-shaped pink glazed ceramic platters
    nesting on a golden bed of straw, with a narrow hinge & spreading fan on top,
    straight geometric radiating porcelain ridges, and four countable offset scalloped
    front lips.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pink = PAL["pink"]
    white = PAL["white"]
    straw = PAL["straw"]
    sh_dark = PAL["asphalt"][1]
    sh_soft = PAL["pavement"][1]

    # 1. Opaque ground contact shadow under the straw bed
    hline(img, 5, 27, 15, sh_soft)
    hline(img, 8, 24, 15, sh_dark)
    px(img, 4, 14, sh_soft)
    px(img, 28, 14, sh_soft)

    # 2. Bed of golden straw cradling the stacked platters (x=1..30, y=8..14)
    straw_spans = {
        8: [(2, 5), (26, 29)],
        9: [(1, 7), (25, 30)],
        10: [(2, 8), (24, 29)],
        11: [(1, 30)],
        12: [(2, 30)],
        13: [(3, 29)],
        14: [(5, 27)],
    }
    straw_mask = set()
    for y, spans in straw_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                straw_mask.add((x, y))

    for (x, y) in straw_mask:
        is_edge = any(
            (nx, ny) not in straw_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            px(img, x, y, straw[0])
        else:
            # Criss-crossing straight golden straw stalks shaded from top-left to right
            pat = (x + 2 * y) % 5
            pat2 = (x - 2 * y) % 4
            if x < 16:
                if pat in (0, 1):
                    col = straw[5] if pat2 != 0 else straw[4]
                elif pat in (2, 3):
                    col = straw[4] if pat2 != 1 else straw[3]
                else:
                    col = straw[2]
            else:
                if pat == 0:
                    col = straw[4]
                elif pat in (1, 2):
                    col = straw[3]
                elif pat == 3:
                    col = straw[2]
                else:
                    col = straw[1]
            px(img, x, y, col)

    # Extra crisp golden wisp highlights inside left/right straw tips
    for wx, wy, wc in (
        (3, 9, straw[5]),
        (4, 9, straw[4]),
        (2, 11, straw[5]),
        (3, 11, straw[4]),
        (3, 12, straw[5]),
        (27, 9, straw[3]),
        (28, 10, straw[4]),
        (29, 11, straw[3]),
        (28, 12, straw[3]),
    ):
        px(img, wx, wy, wc)

    # 3. Four flat scallop-shaped ceramic plates stacked at a 3/4 side-angle
    # Narrow flat hinge at top flaring linearly into a 21px wide 5-lobed scallop fan
    top_y_rel = [4, 3, 3, 2, 2, 2, 1, 0, 0, 0, 0, 0, 0, 0, 1, 2, 2, 2, 3, 3, 4]
    lip_y_rel = [4, 5, 5, 5, 4, 5, 6, 6, 5, 6, 6, 6, 5, 6, 6, 5, 4, 5, 5, 5, 4]

    # Paint bottom-to-top: Plate 4 (p=3) -> Plate 3 (p=2) -> Plate 2 (p=1) -> Plate 1 (p=0)
    for p in (3, 2, 1, 0):
        x_off = 4 + p
        y_off = 2 * p

        for dx in range(21):
            x = x_off + dx
            yt = top_y_rel[dx] + y_off
            yl = lip_y_rel[dx] + y_off

            # Top/side fan outline
            px(img, x, yt, pink[0])

            # Interior ceramic plate body (visible on Plate 1 and right-angled rims of 2..4)
            for y in range(yt + 1, yl):
                base_col = pink[4] if dx < 16 else pink[3]
                if p > 0 and dx >= 18:
                    base_col = pink[3] if p == 1 else pink[2]
                px(img, x, y, base_col)

            # Scalloped front ceramic lip (5 distinct convex lobes + 4 notches)
            if dx in (0, 20):
                px(img, x, yl, pink[0])
            elif dx in (4, 8, 12, 16):
                # Indented scallop notches between lobes
                px(img, x, yl, pink[3] if dx <= 12 else pink[2])
            elif dx in (2, 6, 10):
                # Specular porcelain lobe crests (lit top-left/front)
                spec = white[6] if p <= 1 else (white[5] if p == 2 else pink[5])
                px(img, x, yl, spec)
            elif dx in (1, 3, 5, 7, 9, 11):
                px(img, x, yl, pink[5] if p <= 2 else pink[4])
            elif dx == 14:
                px(img, x, yl, pink[5] if p <= 1 else pink[4])
            elif dx in (13, 15, 18):
                px(img, x, yl, pink[4])
            else:
                px(img, x, yl, pink[3])

            # Crisp dark underside separation shadow / bottom outline beneath each plate lip
            if p == 3:
                px(img, x, yl + 1, pink[0])
            else:
                crease = (
                    pink[0]
                    if (dx in (0, 1, 2, 3, 18, 19, 20) or dx not in (4, 8, 12, 16))
                    else pink[1]
                )
                px(img, x, yl + 1, crease)

    # 4. Top plate (Plate 1, x_off=4, y_off=0): hinge highlight & straight radiating ridges
    # Glossy porcelain hinge bar with flat scallop auricle ears
    for x in range(11, 18):
        px(img, x, 1, white[6] if x <= 14 else pink[5])
    # Distinct auricle ear corners at (10,1) and (18,1) outlined cleanly
    px(img, 9, 1, pink[0])
    px(img, 10, 1, white[5])
    px(img, 18, 1, pink[4])
    px(img, 19, 1, pink[0])

    # 4 straight radial flute valleys leading from hinge directly into the 4 rim notches
    flute_pixels = [
        (11, 2), (10, 3), (9, 3), (8, 3),     # Ray to Notch 1 (x=8)
        (13, 2), (12, 3), (12, 4),            # Ray to Notch 2 (x=12)
        (15, 2), (16, 3), (16, 4),            # Ray to Notch 3 (x=16)
        (17, 2), (18, 3), (19, 3), (20, 3),   # Ray to Notch 4 (x=20)
    ]
    for fx, fy in flute_pixels:
        px(img, fx, fy, pink[3])

    # 5 straight bright porcelain radial ribs fanning out to the 5 scallop lobes
    rib_pixels = [
        # Rib 1 -> Lobe 1 (x=5..7)
        (10, 2, white[5]), (8, 2, pink[0]), (7, 3, white[5]), (6, 4, white[6]), (7, 4, pink[5]),
        # Rib 2 -> Lobe 2 (x=9..11)
        (12, 2, white[6]), (11, 3, white[6]), (10, 4, white[5]), (11, 4, pink[5]), (10, 5, pink[5]),
        # Rib 3 -> Lobe 3 (x=13..15)
        (14, 2, white[6]), (14, 3, white[6]), (14, 4, white[5]), (13, 4, pink[5]), (14, 5, white[5]),
        # Rib 4 -> Lobe 4 (x=17..19)
        (16, 2, white[5]), (17, 3, pink[5]), (18, 4, white[5]), (17, 4, pink[5]), (18, 5, pink[5]),
        # Rib 5 -> Lobe 5 (x=21..23)
        (18, 2, pink[5]), (20, 2, pink[0]), (21, 3, pink[5]), (21, 4, pink[5]), (22, 4, pink[5]),
    ]
    for rx, ry, rcol in rib_pixels:
        px(img, rx, ry, rcol)

    # Tiny foreground straw tips nesting around bottom-left and bottom-right edges of Plate 4
    px(img, 5, 12, straw[0])
    px(img, 4, 12, straw[5])
    px(img, 5, 13, straw[4])
    px(img, 28, 12, straw[0])
    px(img, 28, 13, straw[3])

    _ = draw
    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-crab-claw-chair", (32, 32), draw_crab_claw_chair()),
        ("fa-shell-plate-stack", (32, 16), draw_shell_plate_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()