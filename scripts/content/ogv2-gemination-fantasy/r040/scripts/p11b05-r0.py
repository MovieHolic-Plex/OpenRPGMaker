import os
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


ALLOWED_RGB = {hex_to_rgba(c)[:3] for shades in PALETTE.values() for c in shades}


def px(img: Image.Image, x: int, y: int, hex_color: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def hspan(img: Image.Image, x1: int, x2: int, y: int, hex_color: str) -> None:
    rgba = hex_to_rgba(hex_color)
    for x in range(x1, x2 + 1):
        if 0 <= x < img.width and 0 <= y < img.height:
            img.putpixel((x, y), rgba)


def draw_crumpet_back(img: Image.Image, x0: int, y0: int) -> None:
    """Draws a 7x4 foreshortened golden crumpet with holey top and toasted base."""
    Y = PALETTE["yellow"]
    O = PALETTE["orange"]

    # dy=0: top outline
    hspan(img, x0 + 1, x0 + 5, y0, Y[0])

    # dy=1: bright buttery-golden top with two distinct pores
    row1 = [Y[0], Y[5], Y[1], Y[5], Y[1], Y[4], Y[0]]
    for dx, col in enumerate(row1):
        px(img, x0 + dx, y0 + 1, col)

    # dy=2: golden top curving into warm toasted front edge with center pore
    row2 = [Y[0], Y[4], O[3], Y[1], Y[3], O[2], Y[0]]
    for dx, col in enumerate(row2):
        px(img, x0 + dx, y0 + 2, col)

    # dy=3: toasted bottom outline
    hspan(img, x0 + 1, x0 + 5, y0 + 3, Y[0])


def draw_crumpet_front(img: Image.Image, x0: int, y0: int) -> None:
    """Draws a 7x5 foreground golden crumpet with 3 top pores and thick toasted front wall."""
    Y = PALETTE["yellow"]
    O = PALETTE["orange"]

    # dy=0: top outline
    hspan(img, x0 + 1, x0 + 5, y0, Y[0])

    # dy=1: upper golden top with 2 pores
    row1 = [Y[0], Y[5], Y[1], Y[5], Y[1], Y[4], Y[0]]
    for dx, col in enumerate(row1):
        px(img, x0 + dx, y0 + 1, col)

    # dy=2: lower golden top with center pore
    row2 = [Y[0], Y[4], Y[5], Y[1], Y[4], Y[3], Y[0]]
    for dx, col in enumerate(row2):
        px(img, x0 + dx, y0 + 2, col)

    # dy=3: thick cooked golden-brown front face
    row3 = [Y[0], Y[3], O[3], O[3], O[2], Y[1], Y[0]]
    for dx, col in enumerate(row3):
        px(img, x0 + dx, y0 + 3, col)

    # dy=4: bottom outline
    hspan(img, x0 + 1, x0 + 5, y0 + 4, Y[0])


def make_fireside_crumpet_griddle() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    K = PALETTE["kuro"]
    INK = PALETTE["ink"]
    PAV = PALETTE["pavement"]
    ASP = PALETTE["asphalt"]

    # 1. Soft opaque contact shadows under the three legs and raised stand center
    hspan(img, 3, 7, 14, PAV[0])
    hspan(img, 4, 6, 15, PAV[0])
    px(img, 5, 15, INK[0])

    hspan(img, 11, 16, 15, PAV[0])
    hspan(img, 12, 15, 15, INK[0])

    hspan(img, 20, 24, 13, PAV[0])
    hspan(img, 21, 24, 14, PAV[0])
    hspan(img, 22, 23, 14, INK[0])

    # Subtle hearth shadow patch directly under griddle belly (leaving air gap at y=13)
    hspan(img, 8, 10, 14, ASP[1])
    hspan(img, 16, 19, 14, ASP[1])

    # 2. Three stubby iron legs of the stand
    # Front-left leg (x=3..6, y=10..14)
    for y in range(10, 14):
        px(img, 3, y, K[0])
        px(img, 4, y, K[4] if y < 12 else K[3])
        px(img, 5, y, K[2] if y < 13 else K[1])
        px(img, 6, y, K[0])
    hspan(img, 4, 5, 14, K[0])

    # Front-center leg (x=12..15, y=12..15)
    for y in range(12, 15):
        px(img, 12, y, K[0])
        px(img, 13, y, K[4] if y == 12 else K[3])
        px(img, 14, y, K[2] if y == 12 else K[1])
        px(img, 15, y, K[0])
    hspan(img, 13, 14, 15, K[0])

    # Back-right leg (x=21..24, y=10..13)
    for y in range(10, 13):
        px(img, 21, y, K[0])
        px(img, 22, y, K[3] if y == 10 else K[2])
        px(img, 23, y, K[1])
        px(img, 24, y, K[0])
    hspan(img, 22, 23, 13, K[0])

    # 3. Side projecting cast-iron loop handle (x=25..30, y=4..8)
    hspan(img, 25, 29, 4, K[0])
    hspan(img, 25, 28, 5, K[4])
    px(img, 29, 5, K[3])
    px(img, 30, 5, K[0])

    px(img, 25, 6, K[2])
    px(img, 26, 6, K[0])
    # (27,6) and (28,6) remain transparent (0,0,0,0) for the hollow loop hole
    px(img, 29, 6, K[3])
    px(img, 30, 6, K[0])

    hspan(img, 25, 28, 7, K[2])
    px(img, 27, 7, K[3])
    px(img, 29, 7, K[1])
    px(img, 30, 7, K[0])
    hspan(img, 25, 29, 8, K[0])

    # 4. Round flat black cast-iron griddle body (3/4 oval + thick front face)
    # Rowspans (x_left, x_right) for top oval plate (y=0..11)
    plate_spans = {
        0: (7, 19),
        1: (4, 22),
        2: (3, 23),
        3: (2, 24),
        4: (1, 25),
        5: (1, 25),
        6: (1, 25),
        7: (1, 25),
        8: (2, 24),
        9: (3, 23),
        10: (4, 22),
    }

    # Front thickness skirt below the plate rim (y=8..12)
    skirt_spans = {
        8: (1, 25),
        9: (2, 24),
        10: (3, 23),
        11: (4, 22),
        12: (7, 19),
    }
    for y, (x1, x2) in skirt_spans.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 12:
                px(img, x, y, K[0])
            elif x < 11:
                px(img, x, y, K[2])
            else:
                px(img, x, y, K[1])

    # Fill griddle top cooking surface and outer iron rim
    for y, (x1, x2) in plate_spans.items():
        for x in range(x1, x2 + 1):
            if y == 0:
                px(img, x, y, K[0])
                continue
            if x == x1 or (x == x2 and not (4 <= y <= 7)):
                px(img, x, y, K[0])
                continue

            # Inner raised cast-iron lip shading
            if y == 1:
                px(img, x, y, K[4] if x < 14 else K[3] if x < 19 else K[2])
            elif x == x1 + 1:
                px(img, x, y, K[5] if y <= 4 else K[4])
            elif x == x2 - 1:
                px(img, x, y, K[2] if y <= 5 else K[3])
            else:
                # Flat seasoned iron cooking surface with top-left light falloff
                d = (x - 4) + (y - 2) * 1.6
                if d < 7:
                    px(img, x, y, K[3])
                elif d < 17:
                    px(img, x, y, K[2])
                else:
                    px(img, x, y, K[1])

    # Small specular glint on upper-left iron rim
    draw.line([(5, 1), (7, 1)], fill=hex_to_rgba(K[5]))
    px(img, 3, 2, K[5])

    # 5. Contact sizzle shadows on the iron surface under the 4 crumpets
    hspan(img, 6, 11, 5, K[1])
    px(img, 11, 4, K[0])
    hspan(img, 15, 20, 5, K[1])
    px(img, 20, 4, K[0])

    # 6. Four round golden crumpets with porous holey tops cooking on the griddle
    draw_crumpet_back(img, 5, 1)
    draw_crumpet_back(img, 14, 1)
    draw_crumpet_front(img, 4, 6)
    draw_crumpet_front(img, 14, 6)

    # 7. Front raised cast-iron rim wrapping cleanly in front of the crumpets
    for x in range(5, 22):
        if x < 9:
            col = K[5]
        elif x < 14:
            col = K[4]
        elif x < 18:
            col = K[3]
        else:
            col = K[2]
        px(img, x, 11, col)
    px(img, 4, 10, K[4])
    px(img, 22, 10, K[2])

    return img


def make_brewers_malt_loaf() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    C = PALETTE["cedar"]
    DW = PALETTE["darkwood"]
    CHA = PALETTE["cha"]
    CRM = PALETTE["cream"]
    MAP = PALETTE["maple"]
    RT = PALETTE["rooftile"]
    INK = PALETTE["ink"]
    PAV = PALETTE["pavement"]

    # 1. Soft opaque contact shadow beneath the wooden board
    hspan(img, 5, 29, 15, PAV[0])
    hspan(img, 7, 27, 15, INK[0])
    hspan(img, 28, 30, 14, PAV[0])
    px(img, 29, 14, INK[0])
    hspan(img, 1, 3, 12, PAV[0])

    # 2. Wooden serving board (3/4 rounded rectangle + left paddle handle + front thickness)
    # Left short paddle handle (x=1..3, y=8..11)
    hspan(img, 1, 3, 8, C[0])
    px(img, 1, 9, C[0])
    px(img, 2, 9, C[6])
    px(img, 3, 9, C[5])
    px(img, 1, 10, C[0])
    px(img, 2, 10, C[1])
    px(img, 3, 10, C[4])
    px(img, 1, 11, C[0])
    hspan(img, 2, 3, 11, C[0])

    # Main board top surface (x=3..30, y=6..12)
    board_spans = {
        6: (5, 28),
        7: (4, 29),
        8: (3, 30),
        9: (3, 30),
        10: (3, 30),
        11: (3, 30),
        12: (4, 29),
    }
    for y, (x1, x2) in board_spans.items():
        for x in range(x1, x2 + 1):
            if y == 6 or x == x1 or x == x2:
                if not (x == 3 and y in (9, 10)):
                    px(img, x, y, C[0])
            else:
                if x < 10 and y < 10:
                    px(img, x, y, C[6])
                elif x < 22:
                    px(img, x, y, C[5])
                else:
                    px(img, x, y, C[4])

    # Subtle wood grain streaks on board top
    hspan(img, 4, 6, 9, C[4])
    hspan(img, 26, 28, 8, C[3])
    hspan(img, 27, 29, 10, C[3])

    # Front top bevel catchlight of wooden board (y=12)
    for x in range(5, 29):
        px(img, x, 12, C[6] if x < 14 else C[5] if x < 23 else C[4])

    # Board front vertical thickness (y=13) and bottom outline (y=14)
    px(img, 3, 12, C[0])
    px(img, 30, 12, C[0])
    px(img, 4, 13, C[0])
    for x in range(5, 29):
        px(img, x, 13, C[3] if x < 14 else C[2] if x < 23 else C[1])
    px(img, 29, 13, C[0])
    hspan(img, 5, 28, 14, C[0])

    # Cast shadow from malt loaf & leaning slice onto the wooden board surface
    hspan(img, 18, 28, 11, C[1])
    hspan(img, 21, 28, 12, C[2])
    hspan(img, 27, 28, 9, C[2])
    hspan(img, 27, 28, 10, C[1])

    # 3. Dark brown rectangular malt loaf in 3/4 top-down view (x=6..20, y=1..11)
    # 3a. Glossy arched top plane (y=1..5) receding 2px up-right
    hspan(img, 8, 19, 1, DW[0])
    top_rows = {
        2: (7, 19),
        3: (6, 18),
        4: (6, 17),
        5: (6, 17),
    }
    for y, (x1, x2) in top_rows.items():
        for x in range(x1, x2 + 1):
            if x == x1:
                px(img, x, y, DW[0])
            elif y == 2:
                px(img, x, y, DW[5] if x < 15 else DW[4])
            elif y == 3:
                px(img, x, y, CHA[4] if x < 14 else DW[4])
            elif y == 4:
                px(img, x, y, DW[5] if x < 13 else DW[3])
            else:
                # Front brow ridge between top plane and front vertical wall
                px(img, x, y, CHA[3] if x < 12 else DW[4] if x < 16 else DW[3])

    # Diagonal score creases across top crust + sticky wet glaze specular highlights
    px(img, 11, 2, DW[3])
    px(img, 10, 3, DW[2])
    px(img, 10, 4, DW[3])

    px(img, 15, 2, DW[3])
    px(img, 14, 3, DW[2])
    px(img, 14, 4, DW[2])

    # Bright glossy malt glaze highlights along upper-left crown
    px(img, 8, 2, CHA[6])
    px(img, 9, 2, CRM[6])
    px(img, 10, 2, CHA[7])
    px(img, 12, 2, CRM[6])
    px(img, 13, 2, CHA[7])
    px(img, 16, 2, CHA[6])
    px(img, 8, 3, CHA[7])
    px(img, 9, 3, CHA[6])
    px(img, 12, 3, CHA[6])
    px(img, 7, 4, CHA[5])
    px(img, 8, 4, CHA[6])

    # 3b. Front baked side wall of the rectangular loaf (x=6..17, y=6..11)
    for y in range(6, 11):
        px(img, 6, y, DW[0])
        for x in range(7, 17):
            if y == 6:
                col = DW[4] if x < 12 else DW[3]
            elif y in (7, 8):
                col = DW[4] if x < 10 else DW[3] if x < 14 else DW[2]
            elif y == 9:
                col = DW[3] if x < 10 else DW[2] if x < 14 else DW[1]
            else:
                col = DW[2] if x < 11 else DW[1]
            px(img, x, y, col)
    # Subtle baked side crease texture on loaf front
    draw.line([(10, 6), (10, 9)], fill=hex_to_rgba(DW[2]))
    draw.line([(14, 6), (14, 9)], fill=hex_to_rgba(DW[1]))
    px(img, 8, 7, DW[5])
    px(img, 12, 7, DW[4])
    hspan(img, 7, 17, 11, DW[0])

    # 3c. Exposed cut right end of the main loaf (x=17..20, y=2..10)
    for y in range(5, 11):
        px(img, 17, y, DW[2] if y < 8 else DW[1])
    for y in range(2, 10):
        px(img, 18, y, CHA[4] if y < 6 else CHA[3] if y < 8 else CHA[2])
        if y < 9:
            px(img, 19, y, CHA[3] if y < 5 else CHA[2])
    px(img, 20, 2, DW[0])
    px(img, 20, 3, DW[0])
    # Raisin peeking out on the loaf's cut face
    px(img, 18, 4, MAP[0])

    # 4. One thick slice cut and leaning against the loaf, showing raisins (x=19..27, y=4..11)
    # Top arched crust of the leaning slice
    hspan(img, 20, 23, 4, DW[0])
    px(img, 19, 5, DW[0])
    px(img, 20, 5, DW[4])
    px(img, 21, 5, CHA[6])  # glossy top-crust glint on slice
    px(img, 22, 5, DW[4])
    px(img, 23, 5, DW[3])
    px(img, 24, 5, DW[0])

    # Tilted leaning slice rows: (y, x_back_crust, x_crumb_start, x_crumb_end, x_right_outline)
    slice_rows = [
        (6, None, 20, 24, 25),
        (7, 19, 21, 25, 26),
        (8, 19, 21, 25, 26),
        (9, 20, 22, 26, 27),
        (10, 20, 22, 26, 27),
    ]
    for y, x_back, xc1, xc2, x_out in slice_rows:
        if x_back is not None:
            px(img, x_back, y, DW[1])
        px(img, xc1 - 1, y, DW[0])
        for x in range(xc1, xc2 + 1):
            if (x - xc1) + (y - 6) <= 2:
                col = CHA[6]
            elif (x - xc1) + (y - 6) <= 5:
                col = CHA[5]
            else:
                col = CHA[4]
            px(img, x, y, col)
        px(img, x_out, y, DW[0])

    # Bottom crust outline of the leaning slice resting on the board
    hspan(img, 21, 27, 11, DW[0])

    # Distinct plump dark raisins embedded inside the golden-malt crumb face
    px(img, 21, 6, MAP[0])
    px(img, 21, 7, CHA[4])

    px(img, 24, 7, RT[0])

    px(img, 22, 8, MAP[0])
    px(img, 22, 9, CHA[4])

    px(img, 25, 9, MAP[0])
    px(img, 25, 10, CHA[3])

    return img


def validate_sprite(sprite_id: str, img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-fireside-crumpet-griddle": (make_fireside_crumpet_griddle(), (32, 16)),
        "fa-brewers-malt-loaf": (make_brewers_malt_loaf(), (32, 16)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(sprite_id, img, size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()