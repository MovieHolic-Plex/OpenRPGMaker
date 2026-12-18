import os
import sys
from PIL import Image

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


def set_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        set_px(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        set_px(img, x, y, col)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            set_px(img, x, y, col)


def drum_bounds(y: int) -> tuple[int, int]:
    if y in (11, 26):
        return (5, 26)
    if y in (12, 25):
        return (4, 27)
    if y in (13, 14, 23, 24):
        return (3, 28)
    return (2, 29)


def draw_drum_map_case() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    straw = PAL["straw"]
    red = PAL["red"]
    blue = PAL["blue"]
    green = PAL["green"]
    pink = PAL["pink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow on the floor (shifted slightly bottom-right for top-left light)
    hline(img, 5, 27, 27, asphalt[1])
    hline(img, 4, 28, 28, asphalt[1])
    hline(img, 6, 26, 28, asphalt[0])
    hline(img, 5, 28, 29, asphalt[1])
    hline(img, 7, 25, 29, asphalt[0])
    hline(img, 6, 11, 30, asphalt[1])
    hline(img, 21, 26, 30, asphalt[1])

    # 2. Stubby carved wooden cradle feet supporting the curved drum belly
    # Left cradle foot (x=6..10, y=26..29)
    hline(img, 6, 10, 29, darkwood[0])
    vline(img, 6, 26, 28, darkwood[0])
    vline(img, 10, 26, 28, darkwood[0])
    set_px(img, 7, 27, wood[4])
    set_px(img, 8, 27, wood[3])
    set_px(img, 9, 27, wood[2])
    set_px(img, 7, 28, wood[3])
    set_px(img, 8, 28, wood[2])
    set_px(img, 9, 28, wood[1])

    # Right cradle foot (x=21..25, y=26..29)
    hline(img, 21, 25, 29, darkwood[0])
    vline(img, 21, 26, 28, darkwood[0])
    vline(img, 25, 26, 28, darkwood[0])
    set_px(img, 22, 27, wood[3])
    set_px(img, 23, 27, wood[2])
    set_px(img, 24, 27, wood[1])
    set_px(img, 22, 28, wood[2])
    set_px(img, 23, 28, wood[1])
    set_px(img, 24, 28, wood[1])

    # 3. Hinged curved wooden lid swung open on top at the back (x=5..26, y=3..11)
    hline(img, 8, 23, 3, wood[0])
    hline(img, 6, 7, 4, wood[0])
    hline(img, 8, 13, 4, cedar[5])
    hline(img, 16, 23, 4, cedar[4])
    hline(img, 24, 25, 4, wood[0])

    set_px(img, 5, 5, wood[0])
    hline(img, 6, 7, 5, cedar[4])
    hline(img, 8, 23, 5, wood[1])
    hline(img, 24, 25, 5, wood[3])
    set_px(img, 26, 5, wood[0])

    for y in range(6, 12):
        set_px(img, 5, y, wood[0])
        set_px(img, 26, y, wood[0])
        set_px(img, 6, y, cedar[4] if y <= 8 else wood[4])
        set_px(img, 25, y, wood[3] if y <= 8 else wood[2])
        for x in range(7, 25):
            if y in (6, 7):
                col = wood[3] if x <= 14 else wood[2]
            elif y == 8:
                col = wood[1]
            elif y in (9, 10):
                col = wood[2] if x <= 13 else wood[1]
            else:
                col = darkwood[1]
            set_px(img, x, y, col)

    # Brass latch clasp at top-center of open lid (x=13..14, y=3..5, aligned with front lock)
    hline(img, 13, 14, 3, yellow[0])
    set_px(img, 13, 4, yellow[5])
    set_px(img, 14, 4, yellow[4])
    set_px(img, 13, 5, yellow[3])
    set_px(img, 14, 5, yellow[2])

    # 4. Main horizontal cylindrical wooden drum body (y=11..26, x=2..29)
    wood_ramp = [
        wood[0],   # 0
        wood[1],   # 1
        wood[2],   # 2
        wood[3],   # 3
        wood[4],   # 4
        wood[5],   # 5
        cedar[4],  # 6
        cedar[5],  # 7
        cedar[6],  # 8
    ]

    row_base_idx = {
        11: 0,
        12: 7,
        13: 7,
        14: 8,
        15: 7,
        16: 3,  # horizontal stave seam
        17: 6,
        18: 6,
        19: 5,
        20: 2,  # horizontal stave seam
        21: 4,
        22: 4,
        23: 1,  # horizontal stave seam
        24: 2,
        25: 1,
        26: 0,
    }

    for y in range(11, 27):
        xl, xr = drum_bounds(y)
        for x in range(xl, xr + 1):
            if y in (11, 26) or x in (xl, xr):
                set_px(img, x, y, wood[0])
                continue
            idx = row_base_idx[y]
            if x >= 21 and idx > 1:
                idx -= 1
            elif x <= 9 and y in (12, 13, 17, 21) and idx < 8:
                idx += 1
            # Subtle wood grain texture variations along planks
            if y == 18 and x in (11, 12, 19, 20):
                idx = max(1, idx - 1)
            elif y == 21 and x in (12, 13):
                idx = min(8, idx + 1)
            elif y == 22 and x in (17, 18):
                idx = max(1, idx - 1)
            set_px(img, x, y, wood_ramp[idx])

    # Curved brass end-hoops wrapping the left and right cylindrical drum shoulders
    for y in range(11, 27):
        if 15 <= y <= 22:
            lh_x1, lh_x2 = 4, 5
            rh_x1, rh_x2 = 26, 27
        else:
            lh_x1, lh_x2 = 5, 6
            rh_x1, rh_x2 = 25, 26

        if y in (11, 26):
            b_left = b_right = yellow[0]
        elif y in (12, 13):
            b_left, b_right = yellow[5], yellow[4]
        elif y in (14, 15):
            b_left, b_right = yellow[4], yellow[3]
        elif 16 <= y <= 19:
            b_left, b_right = yellow[3], yellow[2]
        elif 20 <= y <= 22:
            b_left, b_right = yellow[2], yellow[1]
        else:
            b_left, b_right = yellow[1], yellow[1]

        set_px(img, lh_x1, y, b_left)
        set_px(img, lh_x2, y, b_right)

        # Right hoop is shaded 1 step darker (light from top-left)
        rb_left = yellow[0] if y in (11, 26) else (yellow[4] if y in (12, 13) else (yellow[3] if y in (14, 15) else (yellow[2] if y <= 19 else yellow[1])))
        rb_right = yellow[0] if y in (11, 26) else (yellow[3] if y in (12, 13) else (yellow[2] if y <= 17 else yellow[1]))
        set_px(img, rh_x1, y, rb_left)
        set_px(img, rh_x2, y, rb_right)

    # Small brass rivets on end-hoops
    set_px(img, 4, 16, yellow[5])
    set_px(img, 5, 21, yellow[3])
    set_px(img, 26, 16, yellow[4])
    set_px(img, 27, 21, yellow[2])

    # Curved inner brass bands wrapping the lower front drum belly (y=17..26)
    for y in range(17, 27):
        lx = 9 if 19 <= y <= 23 else 10
        rx = 22 if 19 <= y <= 23 else 21
        if y == 26:
            lc = rc = yellow[0]
        elif y <= 18:
            lc, rc = yellow[4], yellow[3]
        elif y <= 21:
            lc, rc = yellow[3], yellow[2]
        elif y <= 23:
            lc, rc = yellow[2], yellow[1]
        else:
            lc, rc = yellow[1], yellow[1]
        set_px(img, lx, y, lc)
        set_px(img, rx, y, rc)

    # 5. Open top cavity of the drum (x=6..25, y=12..16)
    for y in range(12, 17):
        for x in range(6, 25):
            col = darkwood[1] if y == 14 else darkwood[0]
            set_px(img, x, y, col)
        # Lit curved cut wall thickness on the right side of the top opening
        set_px(img, 25, y, cedar[5] if y <= 13 else cedar[4])
        # Shaded inner cut edge on the left side of the top opening
        if y <= 14:
            set_px(img, 6, y, wood[2])

    # Two brass hinges bridging the open back lid and the drum's back rim (unobstructed!)
    # Left hinge (x=6..7, y=10..12)
    set_px(img, 6, 10, yellow[3])
    set_px(img, 7, 10, yellow[2])
    set_px(img, 6, 11, yellow[5])
    set_px(img, 7, 11, yellow[4])
    set_px(img, 6, 12, yellow[2])
    set_px(img, 7, 12, yellow[1])

    # Right hinge (x=24..25, y=10..12)
    set_px(img, 24, 10, yellow[2])
    set_px(img, 25, 10, yellow[1])
    set_px(img, 24, 11, yellow[4])
    set_px(img, 25, 11, yellow[3])
    set_px(img, 24, 12, yellow[1])
    set_px(img, 25, 12, yellow[0])

    # 6. Several rolled parchment maps sticking out upward from inside, tied with ribbons
    # Scroll 2 (drawn first as recessed midground scroll: x=11..15, y=7..16, kinari parchment, royal blue ribbon)
    hline(img, 12, 14, 7, kinari[0])
    set_px(img, 11, 8, kinari[0])
    set_px(img, 12, 8, kinari[5])
    set_px(img, 13, 8, kinari[2])
    set_px(img, 14, 8, kinari[3])
    set_px(img, 15, 8, kinari[0])
    for y in range(9, 17):
        set_px(img, 11, y, kinari[0])
        set_px(img, 15, y, kinari[0])
        if y == 16:
            set_px(img, 12, y, kinari[2])
            set_px(img, 13, y, kinari[1])
            set_px(img, 14, y, kinari[1])
        elif y >= 14:
            set_px(img, 12, y, kinari[4])
            set_px(img, 13, y, kinari[3])
            set_px(img, 14, y, kinari[1])
        else:
            set_px(img, 12, y, kinari[5])
            set_px(img, 13, y, kinari[4])
            set_px(img, 14, y, kinari[2])
    # Royal blue ribbon tied around Scroll 2 (y=11..12) + hanging ribbon tail
    set_px(img, 11, 11, blue[0])
    set_px(img, 12, 11, blue[4])
    set_px(img, 13, 11, blue[5])
    set_px(img, 14, 11, blue[3])
    set_px(img, 15, 11, blue[0])
    set_px(img, 11, 12, blue[0])
    set_px(img, 12, 12, blue[3])
    set_px(img, 13, 12, blue[3])
    set_px(img, 14, 12, blue[2])
    set_px(img, 15, 12, blue[0])
    set_px(img, 13, 13, blue[2])
    set_px(img, 14, 13, blue[1])

    # Scroll 1 (left foreground scroll, fanning slightly left at top: y=2..16, cream parchment, crimson red ribbon)
    # Telescoped hand-rolled parchment top (y=2..4, x=7..11)
    hline(img, 8, 9, 2, cream[0])
    set_px(img, 7, 3, cream[0])
    set_px(img, 8, 3, cream[6])
    set_px(img, 9, 3, cream[4])
    set_px(img, 10, 3, cream[0])
    set_px(img, 7, 4, cream[0])
    set_px(img, 8, 4, cream[6])
    set_px(img, 9, 4, cream[5])
    set_px(img, 10, 4, cream[3])
    set_px(img, 11, 4, cream[0])
    # Upper shaft (y=5..9, x=7..11)
    for y in range(5, 10):
        set_px(img, 7, y, cream[0])
        set_px(img, 8, y, cream[6])
        set_px(img, 9, y, cream[3] if y == 6 else cream[5])
        set_px(img, 10, y, cream[3])
        set_px(img, 11, y, cream[0])
    # Lower shaft descending into drum (y=10..16, x=8..12)
    for y in range(10, 17):
        set_px(img, 8, y, cream[0])
        set_px(img, 12, y, cream[0])
        if y == 16:
            set_px(img, 9, y, cream[2])
            set_px(img, 10, y, cream[2])
            set_px(img, 11, y, cream[1])
        elif y >= 14:
            set_px(img, 9, y, cream[5])
            set_px(img, 10, y, cream[4])
            set_px(img, 11, y, cream[2])
        else:
            set_px(img, 9, y, cream[6])
            set_px(img, 10, y, cream[5])
            set_px(img, 11, y, cream[3])
    # Crimson red ribbon cinching the lean at y=8..9 + knot & tails at y=10..11
    set_px(img, 7, 8, red[0])
    set_px(img, 8, 8, red[4])
    set_px(img, 9, 8, red[5])
    set_px(img, 10, 8, red[3])
    set_px(img, 11, 8, red[0])
    set_px(img, 7, 9, red[0])
    set_px(img, 8, 9, red[3])
    set_px(img, 9, 9, red[4])
    set_px(img, 10, 9, red[2])
    set_px(img, 11, 9, red[0])
    set_px(img, 9, 10, red[3])
    set_px(img, 11, 10, red[2])
    set_px(img, 9, 11, red[2])

    # Scroll 4 (right scroll, fanning slightly right at top: y=5..16, straw antique chart paper, plum-rose ribbon)
    hline(img, 21, 23, 5, straw[0])
    set_px(img, 20, 6, straw[0])
    set_px(img, 21, 6, straw[5])
    set_px(img, 22, 6, straw[3])
    set_px(img, 23, 6, straw[4])
    set_px(img, 24, 6, straw[0])
    for y in range(7, 10):
        set_px(img, 20, y, straw[0])
        set_px(img, 21, y, straw[5])
        set_px(img, 22, y, straw[4])
        set_px(img, 23, y, straw[2])
        set_px(img, 24, y, straw[0])
    for y in range(10, 17):
        set_px(img, 19, y, straw[0])
        set_px(img, 23, y, straw[0])
        if y == 16:
            set_px(img, 20, y, straw[2])
            set_px(img, 21, y, straw[1])
            set_px(img, 22, y, straw[1])
        elif y >= 14:
            set_px(img, 20, y, straw[4])
            set_px(img, 21, y, straw[3])
            set_px(img, 22, y, straw[1])
        else:
            set_px(img, 20, y, straw[5])
            set_px(img, 21, y, straw[4])
            set_px(img, 22, y, straw[2])
    # Plum-rose ribbon tied around Scroll 4 (y=10..11) + bow tails
    set_px(img, 19, 10, pink[0])
    set_px(img, 20, 10, pink[4])
    set_px(img, 21, 10, pink[5])
    set_px(img, 22, 10, pink[3])
    set_px(img, 23, 10, pink[0])
    set_px(img, 19, 11, pink[0])
    set_px(img, 20, 11, pink[3])
    set_px(img, 21, 11, pink[3])
    set_px(img, 22, 11, pink[1])
    set_px(img, 23, 11, pink[0])
    set_px(img, 20, 12, pink[3])
    set_px(img, 22, 12, pink[1])

    # Scroll 3 (tallest foreground hero scroll: x=15..19, y=1..16, bright cream parchment, emerald green ribbon)
    hline(img, 16, 18, 1, cream[0])
    set_px(img, 15, 2, cream[0])
    set_px(img, 16, 2, cream[6])
    set_px(img, 17, 2, cream[3])
    set_px(img, 18, 2, cream[4])
    set_px(img, 19, 2, cream[0])
    set_px(img, 15, 3, cream[0])
    set_px(img, 16, 3, cream[6])
    set_px(img, 17, 3, cream[6])
    set_px(img, 18, 3, cream[5])
    set_px(img, 19, 3, cream[0])
    for y in range(4, 17):
        set_px(img, 15, y, cream[0])
        set_px(img, 19, y, cream[0])
        if y == 16:
            set_px(img, 16, y, cream[3])
            set_px(img, 17, y, cream[2])
            set_px(img, 18, y, cream[1])
        elif y >= 14:
            set_px(img, 16, y, cream[5])
            set_px(img, 17, y, cream[4])
            set_px(img, 18, y, cream[2])
        else:
            set_px(img, 16, y, cream[6])
            # Subtle rolled sheet flap line on parchment
            set_px(img, 17, y, cream[3] if y in (5, 6, 12) else cream[5])
            set_px(img, 18, y, cream[3])
    # Emerald green ribbon tied around Scroll 3 (y=8..9) + knot & V-tails
    set_px(img, 15, 8, green[0])
    set_px(img, 16, 8, green[4])
    set_px(img, 17, 8, green[5])
    set_px(img, 18, 8, green[3])
    set_px(img, 19, 8, green[0])
    set_px(img, 15, 9, green[0])
    set_px(img, 16, 9, green[3])
    set_px(img, 17, 9, green[4])
    set_px(img, 18, 9, green[2])
    set_px(img, 19, 9, green[0])
    set_px(img, 16, 10, green[3])
    set_px(img, 18, 10, green[2])
    set_px(img, 16, 11, green[2])

    # 7. Foreground front cut lip of the wooden drum & shield-shaped brass keyhole lock plate
    set_px(img, 6, 16, cedar[5])
    set_px(img, 7, 16, cedar[5])
    set_px(img, 24, 16, cedar[4])
    set_px(img, 25, 16, cedar[4])

    set_px(img, 6, 17, wood[4])
    hline(img, 7, 10, 17, cedar[6])
    hline(img, 11, 12, 17, cedar[5])
    hline(img, 17, 21, 17, cedar[5])
    hline(img, 22, 24, 17, cedar[4])
    set_px(img, 25, 17, wood[3])

    # Shield-shaped brass escutcheon lock plate (x=13..16, y=17..20, aligned under lid clasp x=13..14)
    set_px(img, 13, 17, yellow[5])
    set_px(img, 14, 17, yellow[5])
    set_px(img, 15, 17, yellow[4])
    set_px(img, 16, 17, yellow[3])

    set_px(img, 13, 18, yellow[4])
    set_px(img, 14, 18, yellow[0])  # keyhole top
    set_px(img, 15, 18, yellow[3])
    set_px(img, 16, 18, yellow[2])

    set_px(img, 13, 19, yellow[0])
    set_px(img, 14, 19, yellow[0])  # keyhole slot
    set_px(img, 15, 19, yellow[2])
    set_px(img, 16, 19, yellow[0])

    set_px(img, 14, 20, yellow[0])
    set_px(img, 15, 20, yellow[0])

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in the locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_drum_map_case()
    verify_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-library-drum-map-case.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()